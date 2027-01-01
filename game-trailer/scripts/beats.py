#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow"]
# ///
"""Measure a music track for cutting: beats, bar lines, accents, loud and quiet parts, the final hit.

Input:  any audio or video file ffmpeg can read.
Output: <out>.json for cut.py and check.py, and <out>.png, a picture of the track with its bars.
        --click <file.wav> also writes the track with a click on every beat (higher on bar lines), for a human to hear.

The beats are measured, not computed from a tempo, so a track that drifts stays in time. Which beat begins a bar is a
guess: the report says how sure it is. If the click track disagrees with the ear, use --shift 1, 2 or 3.
"""
import argparse
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("numpy and Pillow are needed: use 'uv run beats.py ...' or 'python3 -m pip install numpy pillow'")

RATE, HOP, WIN = 22050, 256, 2048
FPS = RATE / HOP
EARLY = 0.034  # the loudness of a window rises this long before the sound that causes it (measured on clicks)


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True)
    if raw.returncode or not raw.stdout:
        sys.exit(f"ffmpeg cannot read the sound of {path}: {raw.stderr.decode(errors='replace').strip()[:300]}")
    return np.frombuffer(raw.stdout, np.float32)


def spectrum(x):
    """Loudness of 48 bands over time, in dB; the time of frame i is i * HOP / RATE."""
    x = np.pad(x, WIN // 2)
    n = 1 + (len(x) - WIN) // HOP
    window = np.hanning(WIN).astype(np.float32)
    edges = np.unique(np.round(np.geomspace(30, 10000, 49) * WIN / RATE).astype(int))
    bands = np.empty((n, len(edges) - 1), np.float32)
    for a in range(0, n, 2048):
        at = np.arange(a, min(n, a + 2048))[:, None] * HOP + np.arange(WIN)
        power = np.abs(np.fft.rfft(x[at] * window)) ** 2
        bands[a:a + 2048] = np.stack([power[:, lo:max(hi, lo + 1)].mean(1) for lo, hi in zip(edges, edges[1:])], 1)
    db = 10 * np.log10(bands + 1e-10)
    return np.maximum(db, db.max() - 80), edges[:-1] * RATE / WIN


def onsets(db):
    """How much gets louder in each frame."""
    rise = np.maximum(0, db[2:] - db[:-2]).mean(1)
    rise = np.concatenate([[0], rise, [0]])
    k = int(FPS)  # one second: what counts is standing out from the neighborhood
    return np.maximum(0, rise - np.convolve(rise, np.ones(k) / k, "same"))


def tempo(env, low, high):
    x = env - env.mean()
    size = 2 ** int(np.ceil(np.log2(2 * len(x))))
    ac = np.fft.irfft(np.abs(np.fft.rfft(x, size)) ** 2)[:len(x)]
    lags = np.arange(int(FPS * 60 / high), int(FPS * 60 / low) + 1)
    lags = lags[2 * lags + 1 < len(ac)]
    if not len(lags):
        sys.exit("the track is too short to measure a tempo")
    score = ac[lags] + 0.5 * np.maximum.reduce([ac[2 * lags - 1], ac[2 * lags], ac[2 * lags + 1]])
    score *= np.exp(-0.5 * (np.log2(60 * FPS / lags / 120) / 0.9) ** 2)
    i = int(score.argmax())
    lag = float(lags[i])
    if 0 < i < len(lags) - 1:
        a, b, c = score[i - 1:i + 2]
        lag += 0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c else 0
    return lag


def track(env, lag):
    """Beat frames: the path through the strong onsets whose steps stay close to the tempo (Ellis 2007)."""
    e = np.convolve(env / (env.std() + 1e-9), np.hanning(7) / np.hanning(7).sum(), "same")
    steps = np.arange(-int(round(2 * lag)), -int(round(lag / 2)) + 1)
    cost = -100 * np.log(-steps / lag) ** 2
    total, back = e.copy(), np.full(len(e), -1)
    for i in range(len(e)):
        prev = i + steps
        ok = prev >= 0
        if ok.any():
            s = total[prev[ok]] + cost[ok]
            j = int(s.argmax())
            if s[j] > 0:
                total[i], back[i] = e[i] + s[j], prev[ok][j]
    tail = len(e) - int(2 * lag)
    beats = [tail + int(total[tail:].argmax())]
    while back[beats[-1]] >= 0:
        beats.append(back[beats[-1]])
    beats = np.array(beats[::-1], float)
    for n, b in enumerate(beats):  # the exact top of each onset, between the frames
        i = int(b)
        if 0 < i < len(e) - 1:
            a, m, c = e[i - 1:i + 2]
            if a - 2 * m + c < 0:
                beats[n] += float(np.clip(0.5 * (a - c) / (a - 2 * m + c), -0.5, 0.5))
    loud = e[beats.astype(int)] > 0.3
    first, last = np.flatnonzero(loud)[[0, -1]] if loud.any() else (0, len(beats) - 1)
    return beats[first:last + 1]


def downbeat(beats, db, hz, meter):
    """Which of the first beats begins a bar: there the bass hits and the harmony changes."""
    bass = np.maximum(0, np.diff(db[:, hz < 160].mean(1), prepend=db[0, hz < 160].mean()))
    at = np.round(beats).astype(int)
    hit = np.array([bass[max(0, i - 3):i + 4].sum() for i in at])
    middle = [db[a:b].mean(0) for a, b in zip(at, np.append(at[1:], min(len(db), at[-1] + int(np.diff(at).mean()))))]
    change = np.array([0] + [np.abs(b - a).mean() for a, b in zip(middle, middle[1:])])
    score = hit / (hit.std() + 1e-9) + change / (change.std() + 1e-9)
    by_phase = np.array([score[p::meter].mean() for p in range(meter)])
    best = np.sort(by_phase)
    return int(by_phase.argmax()), float((best[-1] - best[-2]) / (score.std() + 1e-9)) if meter > 1 else 1.0


def picture(path, x, out, bars, accents, final, levels):
    w, h = 1800, 360
    im = Image.new("RGB", (w, h), (18, 20, 26))
    d = ImageDraw.Draw(im)
    seconds = len(x) / RATE
    px = lambda t: t / seconds * (w - 1)
    for i, t in enumerate(bars):
        end = bars[i + 1] if i + 1 < len(bars) else seconds
        shade = int(30 + 60 * max(0, min(1, 1 + levels[i] / 20)))
        d.rectangle((px(t), 40, px(end), h - 30), fill=(18, shade // 2, shade))
    peaks = np.array([np.abs(c).max() if len(c) else 0 for c in np.array_split(x, w)])
    for i, p in enumerate(peaks / (peaks.max() + 1e-9)):
        d.line((i, 185 - p * 130, i, 185 + p * 130), fill=(120, 170, 220))
    for i, t in enumerate(bars):
        d.line((px(t), 40, px(t), h - 30), fill=(90, 90, 100))
        if i % 2 == 0:
            d.text((px(t) + 2, h - 26), f"{i + 1}", fill=(200, 200, 200))
    for a in accents:
        d.polygon([(px(a["time"]) - 6, 26), (px(a["time"]) + 6, 26), (px(a["time"]), 38)], fill=(255, 190, 40))
    d.line((px(final), 20, px(final), h - 30), fill=(255, 80, 60), width=3)
    d.text((8, 6), f"{Path(path).name}   bar numbers below, accents yellow, final hit red, brighter = louder", fill=(230, 230, 230))
    im.save(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("track")
    p.add_argument("--out", help="output name without ending (default: <track>.beats in the current folder)")
    p.add_argument("--meter", type=int, default=4, help="beats per bar (default 4; a waltz has 3)")
    p.add_argument("--bpm", type=float, help="tempo, if the measured one is half or double the right one")
    p.add_argument("--shift", type=int, default=0, help="move the bar lines by this many beats")
    p.add_argument("--click", help="write the track with clicks to this .wav file (written, never played)")
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed")
    x = decode(a.track)
    seconds = len(x) / RATE
    if seconds < 5:
        sys.exit("the track is shorter than 5 seconds")
    db, hz = spectrum(x)
    env = onsets(db)
    low, high = (a.bpm * 0.96, a.bpm * 1.04) if a.bpm else (60, 190)
    lag = tempo(env, low, high)
    e, n = env - env.mean(), int(round(lag))
    steady = max(float((e[:-k] * e[k:]).sum() / ((e * e).sum() + 1e-9)) for k in (n - 1, n, n + 1))
    frames = track(env, lag)
    if steady < 0.15 or len(frames) < 2 * a.meter:
        sys.exit("no steady beat found: choose another track, or place the cuts by hand with \"seconds\"")
    phase, sure = downbeat(frames, db, hz, a.meter)
    phase = (phase + a.shift) % a.meter
    beats = frames / FPS + EARLY
    bars = beats[phase::a.meter]

    power = np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)])
    def level(t0, t1):
        i, j = (min(len(x), int(max(0, t) * RATE)) for t in (t0, t1))
        return 10 * np.log10((power[j] - power[i]) / max(1, j - i) + 1e-10)
    ends = np.append(bars[1:], seconds)
    levels = np.array([level(s, e) for s, e in zip(bars, ends)])
    levels -= levels.max()

    top = max(level(t, t + 0.35) for t in beats)
    weight = np.array([env[max(0, int(f) - 3):int(f) + 5].max() for f in frames])
    weight = weight / (weight.max() + 1e-9) * np.array([np.clip(1 + (level(t, t + 0.35) - top) / 15, 0, 1) for t in beats])
    picked = []
    for i in (int(n) for n in np.argsort(-weight)):
        if beats[i] > 0.5 and all(abs(beats[i] - beats[j]) > 2 * np.diff(beats).mean() for j in picked):
            picked.append(i)
        if len(picked) == min(16, max(4, int(seconds / 5))):
            break
    accents = [{"time": round(float(beats[i]), 3), "bar": round(float(np.interp(beats[i], bars, np.arange(1, len(bars) + 1))), 2),
                "weight": round(float(weight[i]), 2)} for i in sorted(picked)]
    last = [(float(t), level(t, t + 0.35)) for t in bars[-8:] if t + 0.35 < seconds] or [(float(bars[-1]), 0.0)]
    final = [t for t, v in last if v > max(v for _, v in last) - 4][-1]  # after it the track only fades

    out = Path(a.out or Path(a.track).stem + ".beats")
    out.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "track": str(Path(a.track).resolve()), "seconds": round(seconds, 3),
        "bpm": round(60 / float(np.median(np.diff(beats))), 2), "meter": a.meter,
        "bar_line_confidence": "good" if sure > 0.5 else "fair" if sure > 0.2 else "poor: listen to the click track",
        "beats": [round(float(t), 3) for t in beats], "bars": [round(float(t), 3) for t in bars],
        "bar_level_db": [round(float(v), 1) for v in levels], "accents": accents, "final_hit": round(final, 3),
    }
    Path(f"{out}.json").write_text(json.dumps(data, indent=1))
    picture(a.track, x, f"{out}.png", bars, accents, final, levels)
    if a.click:
        y = x * 0.6 / (np.abs(x).max() + 1e-9)
        for n, t in enumerate(beats):
            i, tone = int(t * RATE), np.arange(int(0.03 * RATE)) / RATE
            c = 0.4 * np.sin(2 * np.pi * (1760 if (n - phase) % a.meter == 0 else 880) * tone) * np.exp(-tone * 120)
            m = min(len(c), len(y) - i)
            y[i:i + m] += c[:m]
        with wave.open(a.click, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"{seconds:.1f} s, {data['bpm']} bpm, {len(bars)} bars of about {np.diff(bars).mean():.2f} s, bar lines: {data['bar_line_confidence']}")
    print("bar lines at", ", ".join(f"{t:.2f}" for t in data["bars"][:4]), f"… s; final hit at {final:.2f} s (bar {int(np.abs(bars - final).argmin()) + 1}), the track ends {seconds - final:.1f} s later")
    print("accents:", ", ".join(f"{v['time']:.2f} s (bar {v['bar']:g})" for v in accents))
    print(f"wrote {out}.json and {out}.png" + (f" and {a.click}" if a.click else ""))


if __name__ == "__main__":
    main()
