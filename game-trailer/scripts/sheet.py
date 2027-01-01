#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow"]
# ///
"""See what is in recorded clips, and find the exact second of an event.

    sheet.py clips/library --out sheets                     every clip is one row of eight pictures with their seconds
    sheet.py clip.mp4 --from 4 --to 6 --out sheets          ten pictures per second of this part, to read "moment" from

The printed "changes" are the seconds at which the picture changes most (an explosion, a ring flown through, a camera
cut). They are good places to look at, not a judgment.
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("numpy and Pillow are needed: use 'uv run sheet.py ...' or 'python3 -m pip install numpy pillow'")

ENDINGS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}


def about(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    if not d.get("streams"):
        return None
    v = d["streams"][0]
    a, b = (int(n) for n in v["avg_frame_rate"].split("/"))
    return {"w": v["width"], "h": v["height"], "fps": a / b if b else 0.0, "seconds": float(d["format"]["duration"])}


def frames(path, i, width, start=0.0, length=None):
    """All frames of a part as small pictures, decoded once: many single grabs would take ten times as long."""
    height, rate = round(width * i["h"] / i["w"] / 2) * 2, i["fps"]
    length = length or i["seconds"]
    thin = length * rate > 2400
    rate = 2400 / length if thin else rate
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", str(path), "-an", "-vf",
                          (f"fps={rate:.4f}," if thin else "") + f"scale={width}:{height},format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3), rate


def at(f, rate, t):
    return Image.fromarray(f[min(len(f) - 1, max(0, round(t * rate)))])


def changes(f, rate, count=3):
    if len(f) < 3:
        return []
    g = f[:, ::4, ::4].mean(3)
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    found = []
    for i in np.argsort(-d):
        if d[i] < 3 * np.median(d) + 1 or len(found) == count:
            break
        if all(abs(i - j) > 0.4 * rate for j in found):
            found.append(int(i))
    return [round((i + 1) / rate, 2) for i in sorted(found)]


def row(job, width, count=8):
    path, i = job
    f, rate = frames(path, i, width)
    if not len(f):
        return None
    times = [i["seconds"] * (k + 0.5) / count for k in range(count)]
    return changes(f, rate), [(at(f, rate, t), f"{t:.1f}") for t in times]


def draw(rows, out, width, cols):
    """rows: (title, [(picture, label)])"""
    height = max(p.height for _, pics in rows for p, _ in pics)
    lines = [(title if k == 0 else "", pics[k:k + cols]) for title, pics in rows for k in range(0, len(pics), cols)]
    im = Image.new("RGB", (cols * (width + 4), len(lines) * (height + 24)), (20, 20, 24))
    d, f = ImageDraw.Draw(im), ImageFont.load_default(13)
    for y, (title, pics) in enumerate(lines):
        for x, (p, label) in enumerate(pics):
            at = (x * (width + 4), y * (height + 24) + 20)
            im.paste(p, at)
            d.text((at[0] + 4, at[1] + 2), label, fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((4, y * (height + 24) + 3), title, fill=(255, 205, 90), font=f)
    im.save(out, quality=88)
    print(f"wrote {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clips", nargs="+", help="clips or folders with clips")
    p.add_argument("--from", dest="start", type=float, help="first second, for a close look at one clip")
    p.add_argument("--to", dest="stop", type=float)
    p.add_argument("--step", type=float, default=0.1, help="seconds between two pictures of the close look")
    p.add_argument("--out", default="sheets", help="folder for the pictures")
    a = p.parse_args()
    files = [f for c in map(Path, a.clips) for f in (sorted(q for q in c.iterdir() if q.suffix.lower() in ENDINGS) if c.is_dir() else [c])]
    infos = [(f, about(f) if f.is_file() else None) for f in files]
    for f, i in infos:
        if not i:
            print(f"no video: {f}", file=sys.stderr)
    infos = [(f, i) for f, i in infos if i]
    if not infos:
        sys.exit("no clips found")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    close = a.start is not None or a.stop is not None
    tall = all(i["h"] > i["w"] for _, i in infos)
    if close:
        width = 130 if tall else 300
        for f, i in infos:
            t0, t1 = a.start or 0.0, min(a.stop or i["seconds"], i["seconds"])
            if t1 <= t0:
                sys.exit(f"{f.name} has only {i['seconds']:.2f} s")
            count = min(80, int((t1 - t0) / a.step + 1.001))
            part, rate = frames(f, i, width, t0, t1 - t0 + 0.1)
            pics = [(at(part, rate, k * a.step), f"{t0 + k * a.step:.2f}") for k in range(count) if k * a.step * rate < len(part)]
            draw([(f.name, pics)], out / f"{f.stem}-{t0:g}-{t1:g}.jpg", width, 10 if tall else 5)
        return
    with ThreadPoolExecutor(2) as pool:
        found = list(pool.map(lambda job: row(job, 110 if tall else 200), infos))
    rows = []
    for (f, i), r in zip(infos, found):
        title = f"{f.name}   {i['seconds']:.1f} s, {i['w']}x{i['h']}, {i['fps']:.0f} fps   changes: {', '.join(map(str, r[0])) or 'none'}" if r else f"{f.name}: cannot be read"
        print(title)
        if r:
            rows.append((title, r[1]))
    for k in range(0, len(rows), 10):
        draw(rows[k:k + 10], out / f"clips-{k // 10 + 1}.jpg", 110 if tall else 200, 8)


if __name__ == "__main__":
    main()
