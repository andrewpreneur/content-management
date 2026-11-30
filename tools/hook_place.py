#!/usr/bin/env python3
"""Where should the opening headline go so it never sits on Andrew's face or on the captions?

Ported from OpenShorts hook_placement.py (github.com/mutonby/openshorts, MIT core, commit 2bf1608; vendored in
vendor/openshorts/): the pure scoring part. Every possible height inside the platform-safe area is scored by how much
face it would cover (averaged over sampled frames), caption bands are forbidden, and ties go to the recipe's own spot.
If it still covers a face it tries smaller text (100 %, 85 %, 72 %). Face boxes come from OUR tools/face_zone.py.

  python3 tools/hook_place.py FACES.json [--box-w 0.86 --box-h 0.12] [--preferred 0.11] [--captions-y 0.70] [--crop X,Y,W,H]

FACES.json: tools/face_zone.py output {"W","H","head":[x0,y0,x1,y1]} (pixels, already widened to hair and chin),
            or {"frames": [[[x0,y0,x1,y1], ...], ...]} with face boxes as 0-1 fractions per sampled frame.
--box-w/--box-h  headline block size as a fraction of the 1080x1920 frame (measure it from the rendered text).
--preferred      the recipe's headline position (recipe_run.py default headline.y = 0.11).
--captions-y     the recipe's caption position (captions.y); a band around it is kept clear.
--crop           if the 9:16 output is a crop of the source, the crop rectangle in source pixels, so boxes map into it.
Prints {"y", "scale", "face_cost"}: y is the top of the headline block (fraction). y = null means nothing fits; keep the recipe spot.
"""
import argparse, json

TOP_MARGIN, BOTTOM_UI = 0.06, 0.80        # platform UI at the top (tabs) and bottom (caption + username)
MOVE_PENALTY, STEP, GOOD_ENOUGH = 0.05, 0.005, 0.08
SHRINK_SCALES = (1.0, 0.85, 0.72)


def head_box(face):
    """Grow a brows-to-chin face box to the whole head (for detectors that don't, e.g. MediaPipe)."""
    x0, y0, x1, y1 = face; w, h = x1 - x0, y1 - y0
    return (x0 - 0.15 * w, y0 - 0.6 * h, x1 + 0.15 * w, y1 + 0.2 * h)


def covered(rect, box):
    ix = min(rect[2], box[2]) - max(rect[0], box[0]); iy = min(rect[3], box[3]) - max(rect[1], box[1])
    if ix <= 0 or iy <= 0: return 0.0
    area = (box[2] - box[0]) * (box[3] - box[1])
    return ix * iy / area if area > 0 else 0.0


def face_cost(rect, frames, grow):
    if not frames: return 0.0
    return sum(sum(covered(rect, head_box(f) if grow else f) for f in fr or []) for fr in frames) / len(frames)


def candidates(box_h, bands):
    out, n = [], int(round((BOTTOM_UI - box_h - TOP_MARGIN) / STEP))
    for i in range(n + 1):
        y = round(TOP_MARGIN + i * STEP, 4)
        if not any(y < b1 and y + box_h > b0 for b0, b1 in bands): out.append(y)
    return out


def choose_y(box_w, box_h, frames, bands, preferred, grow):
    x0 = (1 - box_w) / 2; best = (None, float("inf"))
    for y in candidates(box_h, bands):
        score = face_cost((x0, y, x0 + box_w, y + box_h), frames, grow) + MOVE_PENALTY * abs(y - preferred)
        if score < best[1] - 1e-9: best = (y, score)
    if best[0] is None: return best
    y = best[0]
    return y, face_cost((x0, y, x0 + box_w, y + box_h), frames, grow)


def best_scale(box_w, box_h, frames, bands, preferred, grow):
    tried = []
    for sc in SHRINK_SCALES:
        y, cost = choose_y(box_w * sc, box_h * sc, frames, bands, preferred, grow)
        if y is not None and cost <= GOOD_ENOUGH: return sc, y, cost
        tried.append((cost, -sc, y))
    fits = [t for t in tried if t[2] is not None]
    if not fits: return SHRINK_SCALES[0], None, float("inf")
    cost, nsc, y = min(fits)
    return -nsc, y, cost


def load_frames(path, crop):
    d = json.load(open(path))
    if "frames" in d: return d["frames"], True
    W, H = d["W"], d["H"]; x0, y0, x1, y1 = d["head"]
    cx, cy, cw, ch = crop or (0, 0, W, H)
    box = ((x0 - cx) / cw, (y0 - cy) / ch, (x1 - cx) / cw, (y1 - cy) / ch)
    return [[box]], False  # face_zone's box is already the whole head over the whole clip


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("faces"); ap.add_argument("--box-w", type=float, default=0.86); ap.add_argument("--box-h", type=float, default=0.12)
    ap.add_argument("--preferred", type=float, default=0.11); ap.add_argument("--captions-y", type=float, default=0.70)
    ap.add_argument("--caption-band", type=float, default=0.14, help="height kept clear around captions-y")
    ap.add_argument("--crop", help="X,Y,W,H of the 9:16 crop in source pixels")
    a = ap.parse_args()
    crop = tuple(float(v) for v in a.crop.split(",")) if a.crop else None
    frames, grow = load_frames(a.faces, crop)
    bands = [(a.captions_y - a.caption_band / 2, a.captions_y + a.caption_band / 2)] if a.captions_y >= 0 else []
    sc, y, cost = best_scale(a.box_w, a.box_h, frames, bands, a.preferred, grow)
    print(json.dumps({"y": y, "scale": sc, "face_cost": None if y is None else round(cost, 3)}))


if __name__ == "__main__":
    main()
