#!/usr/bin/env python3
"""Find usable B-roll in a creator's clips: for each clip, the tallest horizontal band with NO burned-in text (OCR over 6
frames, montage_quote.text_mask) and no face filling it, so the format engine can show it inset / split-screen / as quick cuts
without old captions and without blur removal.

  python3 tools/broll_scan.py OUT.json clip1.mp4 clip2.mp4 ... [--min 0.34]
→ [{"path", "band": [y0, y1] (fractions of height), "s": 0.3, "e": duration-0.3, "text": bool}]
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))


def dur(p):
    return float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)], capture_output=True, text=True).stdout)["format"]["duration"])


def band(path, min_h=0.34):
    import montage_quote as mq
    m = mq.text_mask(path)                       # 1080x1920 mask of text seen in 6 frames
    rows = m.any(axis=1); H = len(rows)
    sf = mq.H                                    # safe: ignore the Reels dead zones as candidate edges
    best, cur = (0, 0), None
    for y in range(H + 1):
        free = y < H and not rows[y]
        if free and cur is None: cur = y
        if (not free or y == H) and cur is not None:
            if y - cur > best[1] - best[0]: best = (cur, y)
            cur = None
    y0, y1 = best
    if (y1 - y0) / H < min_h: return None, bool(rows.any())
    return [round(y0 / H + 0.01, 3), round(y1 / H - 0.01, 3)], bool(rows.any())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("clips", nargs="+"); ap.add_argument("--min", type=float, default=0.34)
    a = ap.parse_args(); res = []
    for c in a.clips:
        b, has_text = band(c, a.min)
        if b: d = dur(c); res.append({"path": str(Path(c).resolve()), "band": b, "s": 0.3, "e": round(d - 0.3, 2), "text": has_text})
        print(c, b, file=sys.stderr)
    Path(a.out).write_text(json.dumps(res, indent=1))
