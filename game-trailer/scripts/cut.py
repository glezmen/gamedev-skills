#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow"]
# ///
"""Cut a trailer from an edit list (JSON), with every cut on the measured bars of the music.

    cut.py edit.json               the film
    cut.py edit.json --draft       half size and fast, for judging the edit
    cut.py edit.json --plan        only print the shots, their times and who is on screen how long

Edit list: see references/editing.md. Paths are relative to the edit list. Each cut is placed on a whole frame counted
from the start of the film, so that rounding never adds up and the last cut is as exact as the first.
"""
import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    sys.exit("Pillow is needed: use 'uv run cut.py ...' or 'python3 -m pip install pillow'")

FONTS = [("/System/Library/Fonts/Avenir Next Condensed.ttc", 8), ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0),
         ("C:/Windows/Fonts/arialbd.ttf", 0), ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0)]
CLEAR = (120, 288, 888, 1248)  # of 1080x1920: not covered by the apps' own texts and buttons, see references/platforms.md


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{cmd[0]} failed:\n{r.stderr[-2000:]}")
    return r.stdout + r.stderr


def probe(path):
    if not Path(path).exists():
        sys.exit(f"missing file: {path}")
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).split("\n\n")[0])
    video = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    rate = video["avg_frame_rate"].split("/") if video else ["0", "1"]
    return {"seconds": float(d["format"]["duration"]), "fps": int(rate[0]) / max(1, int(rate[1])),
            "size": (video["width"], video["height"]) if video else None,
            "sound": any(s["codec_type"] == "audio" for s in d["streams"])}


class Edit:
    def __init__(self, path):
        self.dir = Path(path).resolve().parent
        e = self.e = json.loads(Path(path).read_text())
        self.w, self.h = e.get("size", [1920, 1080])
        self.fps = e.get("fps", 60)
        self.music = e.get("music")
        self.start = (self.music or {}).get("from", 0.0)
        beats = json.loads(self.path(e["beats"]).read_text()) if "beats" in e else {"bars": [], "beats": [], "final_hit": None}
        self.track_bars = [t - self.start for t in beats["bars"]]  # in film time; those before the film are negative
        self.bars = [t for t in self.track_bars if t > -0.01]
        self.meter = beats.get("meter", 4)
        self.final = beats["final_hit"] - self.start if beats["final_hit"] else None
        self.length = e.get("length") or (probe(self.path(self.music["file"]))["seconds"] - self.start if self.music else None)
        if "final_hit" in e:
            self.final = self.named(e["final_hit"])
        self.shots = self.place()
        self.length = self.shots[-1]["t1"]

    def path(self, p):
        return Path(p) if Path(p).is_absolute() else self.dir / p

    def bar_time(self, x):
        """The time of a bar line, also between two of them (0.5 = middle of the bar)."""
        b = self.bars
        if len(b) < 2:
            sys.exit("'bars' and 'beats' need the file written by beats.py: add \"beats\": \"<file>.json\"")
        i = min(max(int(x), 0), len(b) - 2)
        return b[i] + (x - i) * (b[i + 1] - b[i])

    def bar_of(self, t):
        b = self.bars
        if len(b) < 2:
            return 0.0  # bar_time() says what is missing
        i = max([k for k, v in enumerate(b) if v <= t + 0.02] or [0])
        i = min(i, len(b) - 2)
        return i + (t - b[i]) / (b[i + 1] - b[i])

    def named(self, v):
        """A time of the film: seconds, "bar 12.5" and "track 87.3" as beats.py counts them, or a name."""
        if not isinstance(v, str):
            return float(v)
        kind, _, number = v.partition(" ")
        try:
            if kind == "track":
                return float(number) - self.start
            if kind == "bar" and len(self.track_bars) > 1:
                x = float(number) - 1
                i = min(max(int(x), 0), len(self.track_bars) - 2)
                return self.track_bars[i] + (x - i) * (self.track_bars[i + 1] - self.track_bars[i])
        except ValueError:
            pass
        t = {"first_bar": next((b for b in self.bars if b > 0.4), None), "final_hit": self.final, "end": self.length}.get(v)
        if t is None:
            sys.exit(f"unknown time {v!r}: use seconds of the film, \"bar 12\", \"track 87.3\", first_bar, final_hit or end (bars need \"beats\")")
        return t

    def place(self):
        shots, t, clips = [], 0.0, self.path(self.e.get("clips", "."))
        for n, s in enumerate(self.e["shots"], 1):
            s = dict(s, n=n, file=self.path(clips / s["clip"]))
            if "to" in s:
                end = self.named(s["to"])
            elif "seconds" in s:
                end = t + s["seconds"]
            elif "bars" in s or "beats" in s:
                end = self.bar_time(self.bar_of(t) + s.get("bars", 0) + s.get("beats", 0) / self.meter)
            else:
                sys.exit(f"shot {n}: give its length as bars, beats, seconds or to")
            f0, f1 = round(t * self.fps), round(end * self.fps)
            if f1 <= f0:
                sys.exit(f"shot {n} ({s['clip']}) would end at {end:.2f} s, before it starts at {t:.2f} s")
            s["info"] = probe(s["file"])
            dur = (f1 - f0) / self.fps
            if "moment" in s:  # this second of the clip falls on that time of the film
                s["in"] = s["moment"] - (self.named(s.get("at", t)) - f0 / self.fps)
            s["in"] = s.get("in", 0.0)
            if s["in"] < -0.001 or s["in"] + dur > s["info"]["seconds"] + 0.02:
                sys.exit(f"shot {n} ({s['clip']}): needs {s['in']:.2f} to {s['in'] + dur:.2f} s, the clip has {s['info']['seconds']:.2f} s")
            s.update(t0=f0 / self.fps, t1=f1 / self.fps, frames=f1 - f0)
            shots.append(s)
            t = end
        return shots

    def plan(self):
        who, previous = defaultdict(lambda: [0, 0.0]), None
        for s in self.shots:
            notes = []
            if s.get("subject"):
                who[s["subject"]][0] += 1
                who[s["subject"]][1] += s["t1"] - s["t0"]
                if s["subject"] == previous:
                    notes.append("SAME SUBJECT TWICE IN A ROW")
            previous = s.get("subject")
            if s["info"]["fps"] < self.fps - 0.5:
                notes.append(f"CLIP HAS {s['info']['fps']:.0f} FPS")
            k = max(self.w / s["info"]["size"][0], self.h / s["info"]["size"][1])
            if k > 1.05:
                notes.append(f"ENLARGED {k:.1f}x")
            print(f"{s['n']:3}  {s['t0']:6.2f} +{s['t1'] - s['t0']:.2f}  {s['clip']} @{s['in']:.2f}  {s.get('subject', '')}{'  hud' if s.get('hud') else ''}  {'; '.join(notes)}".rstrip())
        for name, (n, sec) in sorted(who.items(), key=lambda kv: -kv[1][1]):
            print(f"     {name}: {n} shots, {sec:.1f} s")
        times = [sec for _, sec in who.values()]
        if len(times) > 2 and max(times) > 2 * sum(times) / len(times):
            print("     UNEVEN: one subject has more than twice its share of the time")
        if self.fps > 31 and all(s["info"]["fps"] < 31 for s in self.shots):
            print("     All clips have 30 fps or less: set \"fps\": 30, or record them again at 60")
        print(f"     {self.length:.2f} s, {len(self.shots)} shots, {sum(bool(s.get('hud')) for s in self.shots)} with HUD")


def font(edit, size):
    own = edit.e.get("font")
    for path, index in ([(edit.path(own), 0)] if own else []) + FONTS:
        if Path(path).exists():
            return ImageFont.truetype(str(path), size, index=index)
    sys.exit("no font found: set \"font\" in the edit list to a .ttf file, best the game's own")


def text_picture(edit, text, size, y, name):
    """Heavy type with a dark outline: readable on any picture, without a box over the game."""
    im = Image.new("RGBA", (edit.w, edit.h), (0, 0, 0, 0))
    left, right = (CLEAR[0] * edit.w / 1080, CLEAR[2] * edit.w / 1080) if edit.h > edit.w else (edit.w * 0.08, edit.w * 0.92)
    d = ImageDraw.Draw(im)
    while True:
        f, edge = font(edit, size), max(2, size // 12)
        box = d.multiline_textbbox((0, 0), text, font=f, stroke_width=edge, align="center", spacing=size // 6)
        if box[2] - box[0] <= right - left or size < 20:
            break
        size -= 2
    at = ((left + right - box[2] - box[0]) / 2, y * edit.h - (box[1] + box[3]) / 2)
    top, bottom = at[1] + box[1], at[1] + box[3]
    if edit.h > edit.w and (top < CLEAR[1] * edit.h / 1920 or bottom > CLEAR[3] * edit.h / 1920):
        print(f"WARNING: {text!r} stands where the apps put their own texts and buttons", file=sys.stderr)
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).multiline_text((at[0], at[1] + size * 0.05), text, font=f, fill=(0, 0, 0, 170), stroke_width=edge, stroke_fill=(0, 0, 0, 170), align="center", spacing=size // 6)
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(size / 14)))
    ImageDraw.Draw(im).multiline_text(at, text, font=f, fill=(255, 255, 255, 255), stroke_width=edge, stroke_fill=(10, 14, 24, 255), align="center", spacing=size // 6)
    im.save(name)
    return name


def overlays(edit, tmp):
    """Pictures laid over the film: (file, from, to, fade in)."""
    found, base, tall = [], min(edit.w, edit.h), edit.h > edit.w
    for i, t in enumerate(edit.e.get("texts", [])):
        a = edit.shots[t["shots"][0] - 1]["t0"] if "shots" in t else edit.named(t["from"])
        b = edit.shots[t["shots"][-1] - 1]["t1"] if "shots" in t else edit.named(t["to"])
        pic = text_picture(edit, t["text"], t.get("size", round(base * (0.1 if tall else 0.075))), t.get("y", 0.22 if tall else 0.82), f"{tmp}/text{i}.png")
        found.append((pic, a + 0.06, b - 0.04, 0.1))
    end = edit.e.get("end")
    if end:
        a = edit.named(end.get("from", "final_hit"))
        if end.get("dim"):
            Image.new("RGBA", (edit.w, edit.h), (0, 0, 0, round(255 * end["dim"]))).save(f"{tmp}/dim.png")
            found.append((f"{tmp}/dim.png", a, edit.length, 0.2))
        y = end.get("y", 0.3 if tall else 0.25)
        if end.get("logo"):
            logo = Image.open(edit.path(end["logo"])).convert("RGBA")
            w = round(edit.w * end.get("width", 0.7 if tall else 0.36))
            logo = logo.resize((w, round(logo.height * w / logo.width)), Image.LANCZOS)
            im = Image.new("RGBA", (edit.w, edit.h), (0, 0, 0, 0))
            middle = (CLEAR[0] + CLEAR[2]) / 2160 * edit.w if tall else edit.w / 2
            im.paste(logo, (round(middle - w / 2), round(y * edit.h - logo.height / 2)), logo)
            im.save(f"{tmp}/logo.png")
            found.append((f"{tmp}/logo.png", a, edit.length, 0.12))
            y += logo.height / 2 / edit.h + (0.05 if tall else 0.07)
        if end.get("text"):
            found.append((text_picture(edit, end["text"], end.get("size", round(base * 0.07)), y, f"{tmp}/call.png"), a + 0.15, edit.length, 0.12))
    return found


def sound(edit, tmp):
    """Music and the clips' own sound in one file, at the wanted loudness."""
    inputs, parts, names = [], [], []
    if edit.music:
        m = edit.music
        fade = max(m.get("fade_out", 0), 0.02)  # never a click at the end
        inputs += ["-ss", edit.start, "-t", edit.length, "-i", edit.path(m["file"])]
        out = (",afade=t=in:d=0.01" if edit.start > 0 else "") + f",afade=t=out:st={edit.length - fade}:d={fade}"
        parts.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={m.get('gain_db', 0)}dB{out}[m]")
        names.append("[m]")
    if "game_sound_db" in edit.e:
        for s in edit.shots:
            beside = s["file"].with_suffix(".wav")
            source = beside if beside.exists() else s["file"] if s["info"]["sound"] else None
            if not source or s.get("mute"):
                continue
            k, dur = len(names), s["t1"] - s["t0"]
            inputs += ["-ss", f"{s['in']:.4f}", "-t", f"{dur:.4f}", "-i", source]
            parts.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={edit.e['game_sound_db'] + s.get('gain_db', 0)}dB,"
                         f"afade=t=in:d=0.01,afade=t=out:st={max(0, dur - 0.02):.4f}:d=0.02,adelay={round(s['t0'] * 1000)}:all=1[s{k}]")
            names.append(f"[s{k}]")
    if not names:
        return None
    mix = f"{tmp}/mix.wav"
    parts.append(f"{''.join(names)}amix=inputs={len(names)}:normalize=0:duration=longest,apad,atrim=0:{edit.length:.4f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(parts), "-map", "[a]", "-c:a", "pcm_f32le", mix])
    target, gain = edit.e.get("lufs", -14), 0.0
    for _ in range(4):  # the limiter takes away a little loudness, so measure again behind it
        chain = f"volume={gain:.2f}dB,alimiter=level=0:limit=0.82:attack=3:release=60"
        now = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", run(["ffmpeg", "-hide_banner", "-nostats", "-i", mix, "-af", chain + ",ebur128", "-f", "null", "-"]))[-1])
        if abs(now - target) < 0.2 or now < -60:
            break
        gain += target - now
    run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", chain, "-ar", "48000", "-c:a", "pcm_s16le", f"{tmp}/sound.wav"])
    return f"{tmp}/sound.wav"


def make(edit, draft):
    out = edit.path(edit.e["out"])
    if draft:
        out = out.with_name(out.stem + "-draft.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        inputs, parts = [], []
        for i, s in enumerate(edit.shots):
            inputs += ["-ss", f"{s['in']:.4f}", "-t", f"{s['frames'] / edit.fps + 0.2:.4f}", "-i", s["file"]]
            x = s.get("focus", 0.5)  # which part stays when a wide clip fills a tall film: 0 left, 1 right
            parts.append(f"[{i}:v]scale={edit.w}:{edit.h}:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,"
                         f"crop={edit.w}:{edit.h}:(iw-ow)*{x}:(ih-oh)/2,setsar=1,fps={edit.fps},tpad=stop_mode=clone:stop_duration=0.1,"
                         f"trim=end_frame={s['frames']},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
        n = len(edit.shots)
        parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[b0]")
        layers = overlays(edit, tmp)
        for j, (pic, a, b, fade) in enumerate(layers):
            inputs += ["-loop", "1", "-framerate", edit.fps, "-t", f"{edit.length:.4f}", "-i", pic]
            off = f",fade=t=out:st={b - 0.12:.3f}:d=0.12:alpha=1" if b < edit.length - 0.1 else ""
            parts.append(f"[{n + j}:v]format=rgba,fade=t=in:st={a:.3f}:d={fade}:alpha=1{off},scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o{j}]")
            parts.append(f"[b{j}][o{j}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[b{j + 1}]")
        parts.append(f"[b{len(layers)}]" + (f"scale={edit.w // 4 * 2}:{edit.h // 4 * 2}," if draft else "") + "format=yuv420p[v]")
        track = sound(edit, tmp)
        k = n + len(layers)
        cmd = ["ffmpeg", "-y", "-v", "error", *inputs] + (["-i", track] if track else [])
        cmd += ["-filter_complex", ";".join(parts), "-map", "[v]"] + (["-map", f"{k}:a", "-c:a", "aac", "-b:a", "320k"] if track else [])
        cmd += ["-r", edit.fps, "-c:v", "libx264", "-profile:v", "high", "-bf", "2", "-g", round(edit.fps / 2)]
        cmd += ["-preset", "veryfast", "-crf", "26"] if draft else ["-preset", "slow", "-crf", edit.e.get("crf", 16)]
        cmd += ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-frames:v", edit.shots[-1]["t1"] and round(edit.length * edit.fps), "-movflags", "+faststart", out]
        run(cmd)
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB). Now check it:")
    beats = f" --beats {shlex.quote(str(edit.path(edit.e['beats'])))} --music-from {edit.start:g}" if "beats" in edit.e else ""
    print(f"  python3 {shlex.quote(str(Path(__file__).with_name('check.py')))} {shlex.quote(str(out))} --for {'shorts' if edit.h > edit.w else 'steam'}{beats}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("edit")
    p.add_argument("--draft", action="store_true", help="half size, fast")
    p.add_argument("--plan", action="store_true", help="print the plan and stop")
    a = p.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg and ffprobe are needed")
    edit = Edit(a.edit)
    edit.plan()
    if not a.plan:
        make(edit, a.draft)


if __name__ == "__main__":
    main()
