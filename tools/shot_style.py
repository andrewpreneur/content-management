#!/usr/bin/env python3
"""Selfie or tripod? (Andrew, Dec 4.) Measures how much the BACKGROUND moves and saves frames to count hands.

  python3 tools/shot_style.py video.mp4 --out shot/    → prints JSON {motion, frames:[...jpg], seconds}

Rule (decided by the app, `shotStyle` in shotstylepure.ts, from motion + hands counted on the frames by a vision model):
  both hands visible → tripod (a moving background then just means someone else holds the camera);
  one or no hands + moving background → selfie (the creator holds the phone);
  one or no hands + a background that never moves → tripod (phone on a stand).
Motion = median frame-to-frame shift of the picture's EDGES (left/right strips and the top band, where the background is, not the person),
in % of the frame width per second, from phase correlation on small grey frames. A locked tripod is ~0-0.3; handheld selfies ~1-6+."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

W, H = 180, 320   # small grey frames (9:16); landscape sources are scaled the same way, fine for a shift measure

def frames(src, fps=6, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", src] + (["-t", str(dur)] if dur else []) + \
          ["-vf", f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=disable,format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H)
    return np.frombuffer(raw[: n * W * H], np.uint8).reshape(n, H, W).astype(np.float32)

def shift(a, b):
    """Translation between two patches by phase correlation → (dy, dx) in pixels."""
    A, B = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean())
    R = A * np.conj(B); R /= np.abs(R) + 1e-6
    c = np.abs(np.fft.ifft2(R)); y, x = np.unravel_index(np.argmax(c), c.shape)
    if y > a.shape[0] // 2: y -= a.shape[0]
    if x > a.shape[1] // 2: x -= a.shape[1]
    return float(y), float(x)

def edge_motion(F, fps):
    """Median shift of the left strip, right strip and top band (background), as % of frame width per second."""
    if len(F) < 3: return 0.0
    sw, th = W // 5, H // 6
    per = []
    for i in range(1, len(F)):
        a, b = F[i - 1], F[i]
        moves = []
        for sl in [(slice(th, H - th), slice(0, sw)), (slice(th, H - th), slice(W - sw, W)), (slice(0, th), slice(sw, W - sw))]:
            dy, dx = shift(a[sl], b[sl]); moves.append((dy * dy + dx * dx) ** 0.5)
        per.append(sorted(moves)[1])   # middle of the three: the person's arm crossing one strip doesn't count
    return round(float(np.median(per)) * fps / W * 100, 2)

def main():
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("--out", default="shot"); a.add_argument("--frames", type=int, default=6)
    o = a.parse_args()
    dur = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", o.src]))["format"]["duration"])
    look = min(dur, 40.0)
    F = frames(o.src, 6, 0.0, look)
    motion = edge_motion(F, 6)
    out = Path(o.out); out.mkdir(parents=True, exist_ok=True); pics = []
    for i in range(o.frames):    # evenly spread stills for the hand count (whole frame, small JPEG)
        t = dur * (i + 0.5) / o.frames; p = out / f"frame{i + 1}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", o.src, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", str(p)], check=True)
        pics.append(str(p))
    print(json.dumps({"motion": motion, "frames": pics, "seconds": round(dur, 2)}))

if __name__ == "__main__":
    sys.exit(main())
