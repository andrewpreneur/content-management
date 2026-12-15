#!/usr/bin/env python3
"""Contact sheet of a whole video at 2 frames per second, each frame stamped with its time (Dec 15, Andrew: look at every second).
usage: python3 tools/frame_sheet.py VIDEO.mp4 sheet.png [--fps 2] [--cols 10] [--width 180]"""
import argparse, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--fps", type=float, default=2); ap.add_argument("--cols", type=int, default=10); ap.add_argument("--width", type=int, default=180)
a = ap.parse_args()
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout)
n = int(d * a.fps) + 1; rows = (n + a.cols - 1) // a.cols
vf = (f"fps={a.fps},scale={a.width}:-2,drawtext=text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.7,"
      f"tile={a.cols}x{rows}:padding=2:margin=2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", vf, "-frames:v", "1", a.out], check=True)
print(f"{a.out}: {n} frames, {a.cols}x{rows}")
