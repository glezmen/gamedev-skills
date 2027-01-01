#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow"]
# ///
"""Check a finished game video before anyone uploads it, and make pictures of it to look at.

    check.py film.mp4 --for steam [--beats track.beats.json [--music-from 0]] [--out folder]

--music-from is the "from" of the music in the edit list; without it a film that starts inside its track seems off the beat.

--for: steam, youtube, shorts, tiktok, reels, x. Prints OK / LOOK / BAD lines; BAD ends with exit code 1.

Pictures in the output folder:
  shots-1.jpg … beginning, middle and end of every shot with its number and time: variety, repeated subjects, wrong
                pictures, and whether the event of the shot is really seen before the cut
  opening.jpg   the first five seconds: is it the game, is something happening, without sound?
  micro.jpg     six moments spread over the film: roughly what Steam's six-second micro trailer shows
  clear.jpg     tall films only: what the apps' own texts and buttons cover is dimmed
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("numpy and Pillow are needed: use 'uv run check.py ...' or 'python3 -m pip install numpy pillow'")

# shape, largest size of the short side, seconds (least, most), lowest total kbit/s
RULES = {
    "steam": ("16:9", 1080, (10, 180), 5000), "youtube": ("16:9", 2160, (10, 600), 8000), "shorts": ("9:16", 1080, (5, 180), 8000),
    "tiktok": ("9:16", 1080, (5, 600), 5000), "reels": ("9:16", 1080, (5, 180), 5000), "x": ("any", 1080, (1, 140), 5000),
}
CLEAR = (120, 288, 888, 1248)
bad = False


def say(level, text):
    global bad
    bad |= level == "BAD"
    print(f"{level:4}  {text}")


def run(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True)


def small_frames(path, w=96, h=96):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf", f"scale={w}:{h}:flags=area,format=gray", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)


def find_cuts(f):
    """Frames where the picture changes far more than around them, and becomes another picture: a flash, an explosion or a ring flown
    through is no cut. A guess from the pictures: about one real cut in a hundred between two very similar places is missed."""
    d = np.abs(np.diff(f, axis=0)).mean((1, 2))

    def tiles(p):  # 12 x 12 small squares, each around its own mean
        t = p.reshape(12, 8, 12, 8).swapaxes(1, 2).reshape(144, 64).astype(np.float32)
        return t - t.mean(1, keepdims=True), t.std(1)

    def other(a, b):
        tone = np.abs(np.bincount(a.ravel() // 16, minlength=16) - np.bincount(b.ravel() // 16, minlength=16)).sum() / a.size
        (x, sx), (y, sy) = tiles(a), tiles(b)
        detail = np.maximum(sx, sy) > 3
        same = (x * y).mean(1)[detail] > 0.7 * np.maximum(sx * sy, 1e-3)[detail]
        if tone < 0.6 and same.size > 5 and same.mean() > 0.27:
            return False  # the place stays, something big appeared or vanished in front of it
        return tone > 0.2 or np.corrcoef(a.ravel(), b.ravel())[0, 1] < 0.25

    cuts = []
    for i, v in enumerate(d):
        near = np.concatenate([d[max(0, i - 8):i], d[i + 1:i + 9]])
        if v > 9 and v > 3.0 * np.median(near) + 2 and v >= d[max(0, i - 3):i + 4].max() and other(f[i], f[i + 1]):
            cuts.append(i + 1)
    return cuts, d


def grab(path, t, width):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe",
                        "-c:v", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(r)).convert("RGB") if r else None


def sheet(path, times, out, labels, tall, dim=False, width=None, cols=None):
    width, cols = width or (200 if tall else 380), cols or (8 if tall else 4)
    with ThreadPoolExecutor(4) as pool:
        pics = list(zip(pool.map(lambda t: grab(path, t, width), times), labels))
    pics = [(p, l) for p, l in pics if p]
    if not pics:
        return
    w, h = pics[0][0].size
    rows = -(-len(pics) // cols)
    im = Image.new("RGB", (min(cols, len(pics)) * (w + 6), rows * (h + 26)), (20, 20, 24))
    d = ImageDraw.Draw(im)
    for n, (p, label) in enumerate(pics):
        if dim:
            k = w / 1080
            box = tuple(round(v * k) for v in CLEAR)
            dark = Image.eval(p, lambda v: v // 3)
            dark.paste(p.crop(box), box[:2])
            p = dark
        x, y = n % cols * (w + 6), n // cols * (h + 26)
        im.paste(p, (x, y + 20))
        d.text((x + 4, y + 2), label, fill=(240, 240, 240), font=ImageFont.load_default(14))
    im.save(out, quality=88)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("--for", dest="place", choices=RULES, required=True)
    p.add_argument("--beats", help="the .json written by beats.py for the film's music")
    p.add_argument("--music-from", type=float, default=0, help="second of the music at which the film starts")
    p.add_argument("--out", help="folder for the pictures (default: <film>-check)")
    a = p.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg and ffprobe are needed")
    if not Path(a.film).is_file():
        sys.exit(f"no such file: {a.film}")
    out = Path(a.out or Path(a.film).with_suffix("").name + "-check")
    out.mkdir(parents=True, exist_ok=True)
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.film]).stdout)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    s = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit("no picture in this file")
    shape, short, (least, most), kbit = RULES[a.place]
    w, h, seconds = v["width"], v["height"], float(info["format"]["duration"])
    fps = eval_rate(v["avg_frame_rate"])

    # ---- the file
    ratio = {"16:9": 16 / 9, "9:16": 9 / 16}.get(shape, w / h)
    say("OK" if abs(w / h - ratio) < 0.01 and min(w, h) <= short else "BAD", f"{w}x{h} ({a.place} wants {shape}, up to {short} on the short side)")
    if min(w, h) < min(short, 1080):
        say("LOOK", "smaller than 1080: fine for a draft, not for an upload")
    say("OK" if any(abs(fps - f) < 0.02 for f in (29.97, 30, 59.94, 60)) else "LOOK", f"{fps:.2f} frames per second")
    say("OK" if least <= seconds <= most else "LOOK", f"{seconds:.1f} s long")
    say("OK" if v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" else "LOOK", f"{v['codec_name']} {v['pix_fmt']} (h264 yuv420p plays everywhere)")
    say("OK" if v.get("color_range") == "tv" and v.get("color_space") == "bt709" else "LOOK",
        f"color range {v.get('color_range', 'not marked')}, matrix {v.get('color_space', 'not marked')} (tv and bt709 avoid washed-out or too dark pictures)")
    rate = int(info["format"]["bit_rate"]) / 1000
    say("OK" if rate >= kbit else "LOOK", f"{rate / 1000:.1f} Mbit/s (at least {kbit / 1000:g} here: every platform compresses it once more)")
    with open(a.film, "rb") as f:
        head = f.read(4_000_000)
    say("OK" if b"moov" in head and (b"mdat" not in head or head.find(b"moov") < head.find(b"mdat")) else "LOOK", "starts playing before it is fully loaded (faststart)")

    # ---- the picture
    pool = ThreadPoolExecutor(1)
    log = pool.submit(lambda: run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.film, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr)
    f = small_frames(a.film)
    cuts, d = find_cuts(f)
    starts = [0] + cuts
    lengths = np.diff(starts + [len(f)]) / fps
    say("OK", f"{len(starts)} shots found, {lengths.min():.1f} to {lengths.max():.1f} s, median {np.median(lengths):.1f} s: {', '.join(f'{c / fps:.2f}' for c in cuts[:60])}")
    same = d < 0.02
    if same.mean() > 0.3:
        say("LOOK", f"{same.mean():.0%} of the frames repeat the one before: footage recorded at a lower rate than the film's {fps:.0f}")
    still = max((len(r) for r in re.findall("1+", "".join("1" if x else "0" for x in same))), default=0) / fps
    if still > 0.4:
        say("LOOK", f"the picture stands still for {still:.1f} s")
    for name, part in (("start", f[:max(1, int(0.3 * fps))]), ("end", f[-max(1, int(0.3 * fps)):])):
        say("OK" if part.mean() > 12 else "LOOK", f"{name}: " + ("bright" if part.mean() > 12 else "black or nearly black"))
    dark = [n + 1 for n, (i, j) in enumerate(zip(starts, starts[1:] + [len(f)])) if 1 < f[i:j].mean() < 32]
    if dark:
        say("LOOK", f"very dark shots: {dark}. On a phone in daylight nothing is left of them")

    # ---- the sound
    if not s:
        say("LOOK", "no sound")
    else:
        log = log.result()
        loud, peak = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)[-1])
        say("OK" if -16 <= loud <= -12 else "LOOK", f"loudness {loud:.1f} LUFS (about -14 is usual)")
        say("OK" if peak <= -0.9 else "LOOK", f"highest peak {peak:.1f} dBTP (-1 or lower, or compression distorts it)")
        tail = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.film, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        tail = tail[:int(seconds * 8000)][-800:-240]  # from 0.10 to 0.03 s before the end
        ring = 20 * np.log10(np.sqrt((tail ** 2).mean()) + 1e-6) if len(tail) else -120
        if ring > loud - 12:
            say("LOOK", f"the sound is cut off at the end ({ring:.0f} dB): let the film end where the track ends, or give the music a fade_out")
        say("OK" if s["sample_rate"] in ("44100", "48000") else "BAD", f"{s['codec_name']} {s['sample_rate']} Hz, {s['channels']} channels")
    if a.beats:
        b = json.loads(Path(a.beats).read_text())
        grid = np.array(b["beats"]) - a.music_from
        off = [(c / fps, float((c / fps) - grid[np.abs(grid - c / fps).argmin()])) for c in cuts if grid[0] - 0.3 < c / fps < grid[-1] + 0.3]
        late = [(t, o) for t, o in off if abs(o) > 0.045]
        say("OK" if not late else "LOOK", f"{len(off) - len(late)} of {len(off)} cuts on a beat" + (": off are " + ", ".join(f"{t:.2f} s ({o * 1000:+.0f} ms)" for t, o in late) if late else ""))

    # ---- pictures to look at
    tall = h > w
    ends = starts[1:] + [len(f)]
    for old in out.glob("shots-*.jpg"):
        old.unlink()
    rows = [(n, i, j) for n, (i, j) in enumerate(zip(starts, ends), 1)]
    for part in range(0, len(rows), 24):
        some = rows[part:part + 24]
        sheet(a.film, [t / fps for _, i, j in some for t in (i + 1, (i + j) / 2, max(i, j - 2))], out / f"shots-{part // 24 + 1}.jpg",
              [text for n, i, j in some for text in (f"{n}: {i / fps:.2f} s", "", f"to {j / fps:.2f} s")], tall, width=130 if tall else 250, cols=12 if tall else 6)
    early = [0, 0.5, 1, 1.5, 2, 3, 4, 5]
    sheet(a.film, early, out / "opening.jpg", [f"{t:g} s" for t in early], tall)
    micro = [seconds * (k + 0.5) / 6 for k in range(6)]
    sheet(a.film, micro, out / "micro.jpg", [f"{t:.1f} s" for t in micro], tall)
    if tall:
        sheet(a.film, [seconds * (k + 0.5) / 16 for k in range(16)], out / "clear.jpg", [""] * 16, tall, dim=True)
    print(f"Now look at the pictures in {out}/ : a file without BAD lines can still be a boring film.")
    sys.exit(1 if bad else 0)


def eval_rate(text):
    a, b = (int(x) for x in text.split("/"))
    return a / b if b else 0.0


if __name__ == "__main__":
    main()
