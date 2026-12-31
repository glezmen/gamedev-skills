#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow"]
# ///
"""Find flicker, popping and frozen frames in a short burst of game frames.

Input:  a folder of images (sorted by the numbers in their names) or a video file (needs ffmpeg).
Output: report.json, contact.png, flicker.png and region-N.png in the output folder.

Flicker means that a pixel gets brighter in one frame and darker in the next, or the other way round, several times.
Ordinary motion changes a pixel in one direction for a while, so it scores low.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("numpy and Pillow are needed: use 'uv run burst.py ...' or 'python3 -m pip install numpy pillow'")

IMAGES = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tga"}
CELL = 8  # analysis cell, in pixels of the scaled-down picture


def natural(path):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", path.name)]


def frames_from_video(video, folder, args):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed for videos; alternatively give a folder of images")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(args.start), "-i", str(video), "-t", str(args.duration)]
    # Every frame as it is stored: resampling would add or drop frames and distort the result.
    cmd += ["-vf", f"fps={args.fps}"] if args.fps else ["-fps_mode", "passthrough"]
    run = subprocess.run(cmd + [str(folder / "f%05d.png")], capture_output=True, text=True)
    if run.returncode:
        sys.exit("ffmpeg failed: " + run.stderr.strip())
    return sorted(folder.glob("*.png"), key=natural)


def load(paths, crop):
    pictures, size = [], None
    for path in paths:
        with Image.open(path) as im:
            im = im.convert("RGB")
        if crop:
            x, y, w, h = crop
            if x < 0 or y < 0 or w < 1 or h < 1 or x + w > im.width or y + h > im.height:
                sys.exit(f"--crop does not fit into the picture ({im.width}x{im.height})")
            im = im.crop((x, y, x + w, y + h))
        size = size or im.size
        if im.size != size:
            sys.exit(f"{path.name} is {im.size}, the first frame is {size}: all frames must have the same size")
        pictures.append(im)
    return pictures


def luminance(im, width):
    scale = min(1.0, width / im.width)
    if scale < 1:
        im = im.resize((round(im.width * scale), max(1, round(im.height * scale))), Image.Resampling.BOX)
    return np.asarray(im.convert("L"), dtype=np.float32), scale


def find_regions(mask, score):
    """Connected groups of marked cells, strongest first."""
    seen, groups = np.zeros_like(mask), []
    for start in zip(*np.nonzero(mask)):
        if seen[start]:
            continue
        seen[start], stack, cells = True, [start], []
        while stack:
            r, c = stack.pop()
            cells.append((r, c))
            for r2 in range(max(0, r - 1), min(mask.shape[0], r + 2)):
                for c2 in range(max(0, c - 1), min(mask.shape[1], c + 2)):
                    if mask[r2, c2] and not seen[r2, c2]:
                        seen[r2, c2] = True
                        stack.append((r2, c2))
        rows, cols = zip(*cells)
        groups.append({"box": (min(cols), min(rows), max(cols) + 1, max(rows) + 1),
                       "strength": float(sum(score[cell] for cell in cells))})
    return sorted(groups, key=lambda g: -g["strength"])


def ranges(numbers):
    """[1, 2, 3, 7] -> "1-3, 7", so that long lists stay readable."""
    parts = []
    for n in numbers:
        if parts and n == parts[-1][1] + 1:
            parts[-1][1] = n
        else:
            parts.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in parts)


def contact_sheet(pictures, path, marked, limit=60):
    step = -(-len(pictures) // limit)
    chosen = list(range(0, len(pictures), step))
    columns = min(len(chosen), 6)
    w = min(320, pictures[0].width)
    h = max(1, round(pictures[0].height * w / pictures[0].width))
    sheet = Image.new("RGB", (columns * w, -(-len(chosen) // columns) * h))
    draw = ImageDraw.Draw(sheet)
    for n, i in enumerate(chosen):
        x, y = n % columns * w, n // columns * h
        sheet.paste(pictures[i].resize((w, h)), (x, y))
        draw.rectangle((x, y, x + 34, y + 13), fill="red" if i in marked else "black")
        draw.text((x + 3, y + 1), str(i), fill="white")
    sheet.save(path)
    return step


def region_strip(pictures, box, first, path, count=8):
    x0, y0, x1, y1 = box
    margin = max(8, (x1 - x0) // 4, (y1 - y0) // 4)
    im = pictures[0]
    area = (max(0, x0 - margin), max(0, y0 - margin), min(im.width, x1 + margin), min(im.height, y1 + margin))
    w, h = area[2] - area[0], area[3] - area[1]
    zoom = min(8, 320 / max(w, h))
    size = (max(1, round(w * zoom)), max(1, round(h * zoom)))
    chosen = range(first, min(len(pictures), first + count))
    strip = Image.new("RGB", (4 * (size[0] + 4), -(-len(chosen) // 4) * (size[1] + 18)), "black")
    draw = ImageDraw.Draw(strip)
    for n, i in enumerate(chosen):
        x, y = n % 4 * (size[0] + 4), n // 4 * (size[1] + 18)
        draw.text((x + 2, y + 2), f"frame {i}", fill="white")
        resample = Image.Resampling.NEAREST if zoom > 1 else Image.Resampling.BOX
        strip.paste(pictures[i].crop(area).resize(size, resample), (x, y + 16))
    strip.save(path)


def analyze(pictures, args, out):
    grays, scale = [], 1.0
    for im in pictures:
        gray, scale = luminance(im, args.width)
        grays.append(gray)
    stack = np.stack(grays)
    diff = np.diff(stack, axis=0)

    # A reversal: two neighboring steps with opposite signs, both above the threshold.
    a, b = diff[:-1], diff[1:]
    swing = np.where(a * b < 0, np.minimum(np.abs(a), np.abs(b)), 0)
    swing[swing < args.threshold] = 0
    reversals = (swing > 0).sum(axis=0)
    needed = max(3, round(len(pictures) * 0.08))
    strength = np.where(reversals >= needed, swing.sum(axis=0) / max(1, len(swing)), 0)

    rows, cols = -(-strength.shape[0] // CELL), -(-strength.shape[1] // CELL)
    padded = np.zeros((rows * CELL, cols * CELL), np.float32)
    padded[:strength.shape[0], :strength.shape[1]] = strength
    cells = padded.reshape(rows, CELL, cols, CELL)
    score = cells.mean(axis=(1, 3))
    mask = (cells > 0).sum(axis=(1, 3)) >= 3  # single pixels are noise
    groups = find_regions(mask, score)

    offset = (args.crop[0], args.crop[1]) if args.crop else (0, 0)
    regions = []
    for n, group in enumerate(groups[:args.regions], 1):
        c0, r0, c1, r1 = (v * CELL for v in group["box"])
        activity = swing[:, r0:r1, c0:c1].sum(axis=(1, 2))
        window = min(6, len(activity))
        first = int(np.argmax(np.convolve(activity, np.ones(window), "valid")))
        box = [round(c0 / scale), round(r0 / scale),
               min(pictures[0].width, round(c1 / scale)), min(pictures[0].height, round(r1 / scale))]
        region_strip(pictures, box, first, out / f"region-{n}.png")
        regions.append({"picture": f"region-{n}.png", "x": box[0] + offset[0], "y": box[1] + offset[1],
                        "w": box[2] - box[0], "h": box[3] - box[1],
                        "strength": round(group["strength"], 1), "most_active_from_frame": first,
                        "reversals_max": int(reversals[r0:r1, c0:c1].max())})

    change = np.abs(diff).mean(axis=(1, 2))
    typical = float(np.median(change))
    jumps = [i + 1 for i, v in enumerate(change) if v > max(4 * typical, 1.0)]
    frozen = [i + 1 for i in range(len(pictures) - 1)
              if np.array_equal(np.asarray(pictures[i]), np.asarray(pictures[i + 1]))]
    mean = stack.mean(axis=(1, 2))
    steps = np.diff(mean)
    pumping = int(((steps[:-1] * steps[1:] < 0) & (np.minimum(abs(steps[:-1]), abs(steps[1:])) > 1)).sum())

    base = pictures[0].convert("L").convert("RGB").resize((stack.shape[2], stack.shape[1]))
    heat = np.clip(strength / max(1e-6, float(strength.max())), 0, 1)[..., None] ** 0.5
    mixed = np.asarray(base, np.float32) * 0.5 * (1 - heat) + np.array([255, 40, 0], np.float32) * heat
    Image.fromarray(mixed.astype(np.uint8)).save(out / "flicker.png")
    step = contact_sheet(pictures, out / "contact.png", set(jumps))

    return {
        "frames": len(pictures), "size": list(pictures[0].size), "analyzed_width": stack.shape[2],
        "threshold": args.threshold,
        "flicker": {"area_percent": round(float((strength > 0).mean() * 100), 2),
                    "regions_found": len(groups), "regions": regions},
        "jumps_at_frames": jumps,
        "same_as_previous_frame": {"count": len(frozen), "frames": ranges(frozen)},
        "brightness": {"min": round(float(mean.min()), 1), "max": round(float(mean.max()), 1), "reversals": pumping},
        "change_per_frame": [round(float(v), 2) for v in change],
        "contact_sheet_shows_every_nth_frame": step,
    }


def notes(report):
    n, result = report["frames"], []
    if report["brightness"]["max"] < 3:
        result.append("The picture is black in all frames: probably captured too early or without a graphics device.")
    same = report["same_as_previous_frame"]["count"]
    if same == n - 1:
        result.append("All frames are identical: right for a paused game, otherwise the game or the capture stands still.")
    elif same > n * 0.2:
        result.append("Many frames repeat: the capture is faster than the game, or the game stutters. "
                      "Flicker may be underestimated.")
    if report["brightness"]["reversals"] >= 3:
        result.append("The brightness of the whole picture swings: look at exposure, a flickering light or a full-screen effect.")
    if report["flicker"]["area_percent"] > 30:
        result.append("Flicker nearly everywhere: probably camera movement, grain or a full-screen effect. "
                      "Hold the camera still or raise --threshold.")
    return result


def crop_box(text):
    try:
        values = tuple(int(v) for v in text.split(","))
        if len(values) == 4:
            return values
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected x,y,w,h")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path, help="folder of frames, or a video")
    parser.add_argument("--out", type=Path, required=True, help="output folder")
    parser.add_argument("--start", type=float, default=0, help="video: first second (default 0)")
    parser.add_argument("--duration", type=float, default=1, help="video: length in seconds (default 1)")
    parser.add_argument("--fps", type=float, help="video: resample to this rate (default: every stored frame)")
    parser.add_argument("--crop", type=crop_box, help="look only at x,y,w,h")
    parser.add_argument("--threshold", type=float, default=10, help="smallest brightness step of 255 that counts (default 10)")
    parser.add_argument("--width", type=int, default=960, help="analyze at this width (default 960; larger finds finer flicker)")
    parser.add_argument("--regions", type=int, default=4, help="how many regions to enlarge (default 4)")
    parser.add_argument("--max-frames", type=int, default=240, help="upper limit, protects the memory (default 240)")
    args = parser.parse_args()

    if not args.input.exists():
        sys.exit(f"not found: {args.input}")
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("region-*.png"):  # left over from an earlier run
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        if args.input.is_dir():
            paths = sorted((p for p in args.input.iterdir() if p.suffix.lower() in IMAGES), key=natural)
        else:
            paths = frames_from_video(args.input, Path(tmp), args)
        if len(paths) < 3:
            sys.exit(f"at least 3 frames are needed, found {len(paths)}")
        skipped = max(0, len(paths) - args.max_frames)
        pictures = load(paths[:args.max_frames], args.crop)
    report = analyze(pictures, args, args.out)
    report["notes"] = notes(report)
    if skipped:
        report["notes"].append(f"{skipped} frames at the end were not looked at (--max-frames).")
    (args.out / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "change_per_frame"}, indent=2))


if __name__ == "__main__":
    main()
