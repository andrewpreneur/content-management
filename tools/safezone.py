#!/usr/bin/env python3
"""Platform safe zones (Dec 1, Andrew: "nothing goes into the dead zone"; reference: Instagram Reels 9:16 diagram).

Reels / TikTok / Shorts 1080x1920:
  - top 220 px: dead (account name, audio, close button)
  - bottom 450 px: dead (caption, username, audio row)
  - sides: keep 35 px in from each edge
  - right action column (like / comment / share): 100 px wide, from about y = 1220 down to the bottom dead zone
Every tool that puts text, graphics or a subject crop on a vertical video checks against this (`check`, `inside`,
`clamp`), and frame_map.py uses it to find where text can go without covering the speaker's face, mouth or hands.

  python3 tools/safezone.py --draw OUT.png [--w 1080 --h 1920]       # draw the zones (for checking a frame by eye)
  python3 tools/safezone.py --check '[[x,y,w,h], ...]'               # list boxes that touch a dead zone
"""
import argparse, json

REELS = {"w": 1080, "h": 1920, "top": 220, "bottom": 450, "side": 35, "right_col": 100, "right_col_from": 1220}
# carousels / feed images (4:5): Instagram crops nothing, but the grid shows the centre 3:4, keep text 60 px in
FEED_45 = {"w": 1080, "h": 1350, "top": 60, "bottom": 60, "side": 60, "right_col": 0, "right_col_from": 1350}
PRESETS = {"reels": REELS, "shorts": REELS, "tiktok": REELS, "feed": FEED_45, "carousel": FEED_45}


def spec(preset="reels", w=None, h=None):
    s = dict(PRESETS[preset]); w = w or s["w"]; h = h or s["h"]
    k, kx = h / s["h"], w / s["w"]
    return {"w": w, "h": h, "top": round(s["top"] * k), "bottom": round(s["bottom"] * k), "side": round(s["side"] * kx),
            "right_col": round(s["right_col"] * kx), "right_col_from": round(s["right_col_from"] * k)}


def safe_rect(preset="reels", w=None, h=None):
    """The big safe rectangle (x, y, w, h). Below right_col_from the right edge also loses right_col."""
    s = spec(preset, w, h)
    return (s["side"], s["top"], s["w"] - 2 * s["side"], s["h"] - s["top"] - s["bottom"])


def dead_boxes(preset="reels", w=None, h=None):
    s = spec(preset, w, h); W, H = s["w"], s["h"]
    out = [(0, 0, W, s["top"]), (0, H - s["bottom"], W, s["bottom"]), (0, 0, s["side"], H), (W - s["side"], 0, s["side"], H)]
    if s["right_col"]: out.append((W - s["side"] - s["right_col"], s["right_col_from"], s["right_col"] + s["side"], H - s["right_col_from"]))
    return out


def overlap(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    return max(0, min(ax + aw, bx + bw) - max(ax, bx)) * max(0, min(ay + ah, by + bh) - max(ay, by))


def check(boxes, preset="reels", w=None, h=None):
    """Boxes (x, y, w, h) that touch a dead zone: [{box, dead, px}]."""
    bad = []
    for b in boxes:
        for d in dead_boxes(preset, w, h):
            px = overlap(b, d)
            if px: bad.append({"box": list(b), "dead": list(d), "px": px})
    return bad


def inside(box, preset="reels", w=None, h=None):
    return not check([box], preset, w, h)


def clamp(box, preset="reels", w=None, h=None):
    """Move (not resize) a box so it sits in the safe area; shrink only if it can't fit."""
    s = spec(preset, w, h); x, y, bw, bh = box
    sx, sy, sw, sh = safe_rect(preset, w, h)
    bw, bh = min(bw, sw), min(bh, sh)
    x = min(max(x, sx), sx + sw - bw); y = min(max(y, sy), sy + sh - bh)
    if s["right_col"] and y + bh > s["right_col_from"] and x + bw > s["w"] - s["side"] - s["right_col"]:
        x = max(sx, s["w"] - s["side"] - s["right_col"] - bw)
        if x + bw > s["w"] - s["side"] - s["right_col"]: y = max(sy, s["right_col_from"] - bh)
    return (int(x), int(y), int(bw), int(bh))


def draw(path, preset="reels", w=None, h=None, base=None):
    from PIL import Image, ImageDraw
    s = spec(preset, w, h)
    im = Image.open(base).convert("RGB").resize((s["w"], s["h"])) if base else Image.new("RGB", (s["w"], s["h"]), (40, 40, 40))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for b in dead_boxes(preset, w, h): d.rectangle([b[0], b[1], b[0] + b[2], b[1] + b[3]], fill=(255, 40, 40, 90))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); im.save(path); return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="reels"); ap.add_argument("--w", type=int); ap.add_argument("--h", type=int)
    ap.add_argument("--draw"); ap.add_argument("--base"); ap.add_argument("--check")
    a = ap.parse_args()
    if a.draw: print(draw(a.draw, a.preset, a.w, a.h, a.base))
    if a.check: print(json.dumps(check([tuple(b) for b in json.loads(a.check)], a.preset, a.w, a.h)))
    if not (a.draw or a.check): print(json.dumps({"spec": spec(a.preset, a.w, a.h), "safe": safe_rect(a.preset, a.w, a.h)}))
