#!/usr/bin/env python3
"""Find usable B-roll in a creator's clips: for each clip, the tallest horizontal band with NO burned-in text (OCR over 6
frames, montage_quote.text_mask) and no face filling it, so the format engine can show it inset / split-screen / as quick cuts
without old captions and without blur removal.

  python3 tools/broll_scan.py OUT.json clip1.mp4 clip2.mp4 ... [--min 0.34]
→ [{"path", "band": [y0, y1], "windows": [[s, e]] (subject seen + inside the band), "track": [[t, cx, cy, h]] (subject centre
   per frame, smoothed: the crop FOLLOWS it), "text": bool}]. Clips with no usable stretch are skipped.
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


def track(path, fps=5.0):
    """Where the subject is, frame by frame: face centre when a face is seen, else the person's box centre (frame_map),
    as [[t, cx, cy, h]] in 0..1 of the frame, gaps filled, smoothed (0.6 s window) so a crop can follow without jitter."""
    import frame_map
    fm = frame_map.analyze(path, fps=fps); W, H = fm["w"], fm["h"]; rows = []
    for f in fm["frames"]:
        if f["faces"]:     # a real subject = a visible FACE (an arm or a backpack is not a subject)
            x, y, w, h = f["faces"][0]["box"]; rows.append([f["t"], (x + w / 2) / W, (y + h / 2) / H, h / H])
        else: rows.append([f["t"], None, None, 0])
    xs = [r for r in rows if r[1] is not None]
    if not xs: return []
    last = xs[0]
    for r in rows:
        if r[1] is None: r[1], r[2], r[3] = last[1], last[2], 0
        else: last = r
    k = max(1, int(fps * 0.3)); out = []
    for i, r in enumerate(rows):
        win = rows[max(0, i - k): i + k + 1]
        out.append([r[0], round(sum(w[1] for w in win) / len(win), 4), round(sum(w[2] for w in win) / len(win), 4), round(r[3], 4)])
    return out


def good_windows(tr, band, min_len=2.0):
    """Stretches where a subject is seen and sits inside the text-free band (so a tracked crop keeps them in frame)."""
    out, start = [], None
    for t, cx, cy, h in tr + [[1e9, None, None, 0]]:
        ok = h > 0.06 and cy is not None and band[0] + 0.05 < cy < band[1] - 0.05
        if ok and start is None: start = t
        if not ok and start is not None:
            if t - start >= min_len: out.append([round(start, 2), round(t, 2)])
            start = None
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("clips", nargs="+"); ap.add_argument("--min", type=float, default=0.34)
    a = ap.parse_args(); res = []
    for c in a.clips:
        b, has_text = band(c, a.min)
        if b:
            d = dur(c); tr = track(c); win = good_windows(tr, b)
            if not win: print(c, "no stretch with the subject inside the clean band: skipped", file=sys.stderr); continue
            res.append({"path": str(Path(c).resolve()), "band": b, "s": win[0][0], "e": win[0][1], "windows": win, "track": tr, "text": has_text})
        print(c, b, file=sys.stderr)
    Path(a.out).write_text(json.dumps(res, indent=1))
