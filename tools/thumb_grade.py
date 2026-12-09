#!/usr/bin/env python3
"""Face grade + ranking for YouTube thumbnails (Andrew, Dec 9: "the contrast on the image of our face, the glow, the
brightness; the actual editing of the face doesn't look great"). Deterministic code, no image model.

  python3 tools/thumb_grade.py measure  <img>... [--seg] [--json out.json]     # face/background numbers per image
  python3 tools/thumb_grade.py profile  --out docs/thumbnail-grade-profile.json --cat tutorial <imgs> --cat podcast <imgs>
  python3 tools/thumb_grade.py grade    <cutout.png|photo.jpg> --out graded.png [--cat tutorial] [--rim "#d6e8ff"] [--json]
  python3 tools/thumb_grade.py hs       --work W <short ids...> [--cat tutorial]  # grade W/hs/<id>.png in place (keeps .orig.png)
  python3 tools/thumb_grade.py regrade  <thumb.jpg>... --out DIR [--cat tutorial] # existing flat thumbnail: cut out, grade, glow
  python3 tools/thumb_grade.py qa       --work W [--cat tutorial]              # W/grade_qa.json: face numbers vs targets, pass/fail
  python3 tools/thumb_grade.py judge-request --work W --refs id1,id2,id3      # W/thumbcheck.json body for <report url>&thumbcheck=1
  python3 tools/thumb_grade.py rank     --work W [--keep 4]                    # W/ranked/1.jpg.. + W/ranked_sheet.jpg + W/ranked.json

What `grade` does to a person cut-out, in order (targets come from docs/thumbnail-grade-profile.json, measured on the
reference thumbnails that perform, per category):
  1. clean edges: choke the alpha 1 px, kill the faint fringe, feather 0.8 px, replace edge colours with the person's own
     colours (no halo of the old background)
  2. exposure: tone curve on the person + a soft "dodge" on the face so the face's mean L* hits the target; highlights
     roll off instead of clipping; black point set so shadows have punch
  3. local contrast: CLAHE on L*, then clarity (mid-tone high-pass), both sized to the gap to the target
  4. colour: chroma toward the target saturation, skin protected (half strength on skin), a little warmth on skin
  5. eyes brighter and crisper, teeth whiter (only when the mouth is open)
  6. sharpen: unsharp mask on L*
  7. rim light along the cut-out edge (cool white, stronger on one side)
Then the composite (`place`, used by regrade and thumb_compose's CSS): outer glow behind the person, soft drop shadow,
background darkened toward the edges (vignette) so the face is the brightest, sharpest thing in the frame.

Needs: numpy, Pillow, opencv-python-headless (pip install opencv-python-headless). Cut-outs of flat images use rembg
(pip install "rembg[cpu]", model u2net_human_seg) when the input has no transparency.
"""
import base64, glob, json, math, os, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "docs/thumbnail-grade-profile.json"
W0, H0 = 1280, 720
KEYS = ["face_L", "face_contrast", "face_detail", "face_sharp", "face_sat", "face_chroma", "face_warm", "face_hi", "face_pct", "face_h_pct",
        "bg_L", "sep", "rim", "person_pct", "L_mean", "L_std", "L_p5", "L_p95", "sat", "colorful", "edges"]


def _cv():
    import cv2
    return cv2


# ---------------------------------------------------------------- measuring
_CASC = {}


def _cascade(name):
    cv2 = _cv()
    if name not in _CASC:
        _CASC[name] = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, name))
    return _CASC[name]


def _skin_ratio(rgb, box):
    cv2 = _cv()
    x, y, w, h = box
    c = rgb[y + int(h * .2):y + int(h * .85), x + int(w * .2):x + int(w * .8)]
    if c.size == 0:
        return 0.0
    lab = cv2.cvtColor(c.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    hue = (np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) + 360) % 360
    C = np.hypot(lab[..., 1], lab[..., 2])
    return float(((hue > 15) & (hue < 85) & (C > 7) & (C < 55) & (lab[..., 0] > 18) & (lab[..., 0] < 96)).mean())


def find_face(rgb):
    """Largest face box (x, y, w, h) in an RGB uint8 image, or None. Frontal and profile detectors (both directions);
    a box only counts when most of its centre is skin (no faces found in UI cards or text)."""
    cv2 = _cv()
    g = cv2.equalizeHist(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    mn = max(40, int(min(g.shape) * 0.07))
    cands = []
    for casc, flip in (("haarcascade_frontalface_default.xml", False), ("haarcascade_frontalface_alt2.xml", False),
                       ("haarcascade_profileface.xml", False), ("haarcascade_profileface.xml", True)):
        img = np.ascontiguousarray(g[:, ::-1]) if flip else g
        for (x, y, w, h) in _cascade(casc).detectMultiScale(img, 1.08, 6, minSize=(mn, mn)):
            if flip:
                x = g.shape[1] - x - w
            box = (int(x), int(y), int(w), int(h))
            if _skin_ratio(rgb, box) >= 0.35:
                cands.append(box)
    return max(cands, key=lambda b: b[2] * b[3]) if cands else None


def _lab(rgb):
    cv2 = _cv()
    lab = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    return lab  # L 0-100, a/b about -127..127


_SEG = None


def person_mask(rgb):
    """0-1 float mask of the people in a flat image (rembg u2net_human_seg). None when rembg isn't installed."""
    global _SEG
    try:
        from rembg import new_session, remove
    except Exception:
        return None
    if _SEG is None:
        _SEG = new_session("u2net_human_seg")
    m = remove(Image.fromarray(rgb), session=_SEG, only_mask=True)
    return np.asarray(m.convert("L").resize((rgb.shape[1], rgb.shape[0])), np.float32) / 255


def measure_rgb(rgb, seg=False, mask=None):
    cv2 = _cv()
    lab = _lab(rgb)
    L = lab[..., 0]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    S = hsv[..., 1] / 255
    out = {"L_mean": float(L.mean()), "L_std": float(L.std()), "L_p5": float(np.percentile(L, 5)), "L_p95": float(np.percentile(L, 95)),
           "sat": float(S.mean())}
    r, g, b = [rgb[..., i].astype(np.float32) for i in range(3)]
    rg, yb = r - g, 0.5 * (r + g) - b
    out["colorful"] = float(math.hypot(rg.std(), yb.std()) + 0.3 * math.hypot(rg.mean(), yb.mean()))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    out["edges"] = float((cv2.Canny(gray, 80, 180) > 0).mean())
    f = find_face(rgb)
    out["face"] = f
    if f:
        x, y, w, h = f
        # the skin: central 70% of the box (no hair, no background)
        cx0, cy0, cx1, cy1 = x + int(w * .15), y + int(h * .12), x + int(w * .85), y + int(h * .92)
        fL = L[cy0:cy1, cx0:cx1]
        out["face_L"] = float(fL.mean())
        out["face_contrast"] = float(fL.std())
        sig = max(2.0, w / 40)
        out["face_detail"] = float(np.abs(fL - cv2.GaussianBlur(fL, (0, 0), sig)).mean())
        crop = cv2.resize(gray[y:y + h, x:x + w], (256, 256), interpolation=cv2.INTER_AREA)
        out["face_sharp"] = float(cv2.Laplacian(crop, cv2.CV_32F).var())
        out["face_sat"] = float(S[cy0:cy1, cx0:cx1].mean())
        out["face_warm"] = float(lab[cy0:cy1, cx0:cx1, 2].mean())
        out["face_chroma"] = float(np.hypot(lab[cy0:cy1, cx0:cx1, 1], lab[cy0:cy1, cx0:cx1, 2]).mean())
        out["face_hi"] = float(np.percentile(L[y:y + h, x:x + w], 97))
        out["face_pct"] = float(w * h / (rgb.shape[0] * rgb.shape[1]) * 100)
        out["face_h_pct"] = float(h / rgb.shape[0] * 100)
        out["face_cx"] = float((x + w / 2) / rgb.shape[1])
    if seg or mask is not None:
        m = mask if mask is not None else person_mask(rgb)
        if m is not None and m.mean() > 0.01:
            hard = m > 0.5
            out["person_pct"] = float(hard.mean() * 100)
            bgm = m < 0.1
            out["bg_L"] = float(L[bgm].mean()) if bgm.any() else None
            if out.get("face_L") is not None and out["bg_L"] is not None:
                out["sep"] = out["face_L"] - out["bg_L"]
            k = max(3, int(rgb.shape[1] / 200))
            hm = hard.astype(np.uint8)
            e1 = cv2.erode(hm, np.ones((k, k), np.uint8))
            e2 = cv2.erode(hm, np.ones((k * 4, k * 4), np.uint8))
            band, inner = (hm - e1) > 0, (e1 - e2) > 0
            if band.any() and inner.any():
                out["rim"] = float(L[band].mean() - L[inner].mean())
    return out


def load_rgb(path, size=(W0, H0)):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (0, 0, 0, 255))
        im = Image.alpha_composite(bg, im)
    im = im.convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im)


def measure(path, seg=False):
    return {"file": os.path.basename(path), **measure_rgb(load_rgb(path), seg=seg)}


def _r(d):
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}


def profile(groups, out):
    """groups: {category: [paths]} → {category: {metric: {p25, med, p75}}, n}."""
    prof = {"_about": "Measured on reference thumbnails that perform (thumb_assets references: research + picked). "
                      "Targets for tools/thumb_grade.py grade/qa. L* 0-100; sat 0-1; face_sharp = Laplacian variance of the face at 256x256; "
                      "face_detail = mean |L - blur(L)|; sep = face L* - background L*; rim = edge band L* - inner band L*.",
            "categories": {}}
    for cat, paths in groups.items():
        rows = [measure(p, seg=True) for p in paths]
        rows = [r for r in rows if r.get("face_L") is not None]
        stats = {}
        for k in KEYS:
            v = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
            if v:
                stats[k] = {"p25": round(float(np.percentile(v, 25)), 3), "med": round(float(np.median(v)), 3), "p75": round(float(np.percentile(v, 75)), 3)}
        prof["categories"][cat] = {"n": len(rows), "files": [r["file"] for r in rows], "stats": stats}
    Path(out).write_text(json.dumps(prof, indent=1))
    return prof


def targets(cat="tutorial", path=None):
    p = json.loads(Path(path or PROFILE).read_text())["categories"]
    c = p.get(cat) or p.get("tutorial") or next(iter(p.values()))
    return {k: v["med"] for k, v in c["stats"].items()}, c["stats"]


# ---------------------------------------------------------------- grading
def refine_alpha(rgb, a):
    """Clean cut-out edges: choke 1 px, drop the faint fringe, feather, and decontaminate edge colours (no halo)."""
    cv2 = _cv()
    a = np.clip((a - 0.08) / 0.84, 0, 1)
    a = cv2.erode(a, np.ones((3, 3), np.uint8), iterations=1)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    solid = (a > 0.97).astype(np.float32)
    num = cv2.GaussianBlur(rgb * solid[..., None], (0, 0), 5)
    den = cv2.GaussianBlur(solid, (0, 0), 5)[..., None]
    fill = num / np.maximum(den, 1e-4)
    w = (np.clip((0.97 - a) / 0.6, 0, 1)[..., None]) * (den > 0.02)
    return rgb * (1 - w) + fill * w, a


def _ellipse(shape, box, grow=1.0, soft=0.5):
    cv2 = _cv()
    h, w = shape
    x, y, bw, bh = box
    m = np.zeros((h, w), np.float32)
    cv2.ellipse(m, (int(x + bw / 2), int(y + bh / 2)), (max(1, int(bw * grow / 2)), max(1, int(bh * grow / 2))), 0, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), max(1.0, bw * soft / 2))


def _face_on(rgb, a):
    """Face box on a cut-out: find it on the person over mid grey (detectors dislike black backgrounds)."""
    comp = (rgb * a[..., None] + 0.45 * (1 - a[..., None])) * 255
    s = 900 / max(rgb.shape[:2])
    small = _cv().resize(comp.astype(np.uint8), (int(rgb.shape[1] * s), int(rgb.shape[0] * s)))
    f = find_face(small)
    return tuple(int(v / s) for v in f) if f else None


def _face_stats(lab, box, face_h=345):
    """Face numbers at THUMBNAIL scale (the face resized so its box is face_h px tall, ~48% of 720 like the references),
    so a 1400 px cut-out and a 1280x720 thumbnail are measured the same way."""
    cv2 = _cv()
    x, y, w, h = box
    s = face_h / max(h, 1)
    crop = lab[max(0, y):y + h, max(0, x):x + w]
    crop = cv2.resize(crop, (max(8, int(crop.shape[1] * s)), max(8, int(crop.shape[0] * s))), interpolation=cv2.INTER_AREA)
    ch, cw = crop.shape[:2]
    sk = crop[int(ch * .12):int(ch * .92), int(cw * .15):int(cw * .85)]
    L = sk[..., 0]
    return {"face_L": float(L.mean()), "face_contrast": float(L.std()),
            "face_detail": float(np.abs(L - cv2.GaussianBlur(L, (0, 0), max(2.0, cw / 40))).mean()),
            "face_chroma": float(np.hypot(sk[..., 1], sk[..., 2]).mean()), "face_warm": float(sk[..., 2].mean()),
            "face_sharp": float(cv2.Laplacian(cv2.resize(crop[..., 0], (256, 256), interpolation=cv2.INTER_AREA) * 2.55, cv2.CV_32F).var())}


def grade(rgba, cat="tutorial", rim="#d6e8ff", rim_side="right", strength=1.0, tgt=None, face_hint=None):
    """Grade a person cut-out (RGBA uint8). Returns (RGBA uint8, report {before, after, steps})."""
    cv2 = _cv()
    T, _ = tgt or targets(cat)
    rgb = rgba[..., :3].astype(np.float32) / 255
    a = rgba[..., 3].astype(np.float32) / 255
    rgb, a = refine_alpha(rgb, a)
    box = _face_on(rgb, a) or face_hint  # profiles/turned heads: the measured box from docs/thumbnail-hosts.json
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    L = lab[..., 0]
    person = a > 0.5
    rep = {"face": box, "steps": []}
    if box:
        rep["before"] = _face_stats(lab, box)
    fw = box[2] if box else max(60, rgb.shape[1] // 6)

    # 1. black point + exposure curve on the person, then a face dodge to the target
    lo = float(np.percentile(L[person], 0.8)) if person.any() else 0
    bp = max(0.0, lo - 2)
    L = np.clip((L - bp) / (100 - bp) * 100, 0, 100)
    if box:
        cur = _face_stats(np.dstack([L, lab[..., 1], lab[..., 2]]), box)["face_L"]
        tgtL = T.get("face_L", 62)
        g = math.log(max(tgtL, 5) / 100) / math.log(max(min(cur, 98), 5) / 100)
        g = min(1.25, max(0.62, 1 + (g - 1) * 0.6 * strength))
        L = 100 * (L / 100) ** g
        cur2 = _face_stats(np.dstack([L, lab[..., 1], lab[..., 2]]), box)["face_L"]
        dodge = float(np.clip(tgtL - cur2, -8, 14)) * strength
        fm = _ellipse(L.shape, (box[0], box[1] - box[3] * .05, box[2], box[3] * 1.15), grow=1.25, soft=0.55)
        L = L + fm * dodge
        rep["steps"].append(f"black point {bp:.1f}, gamma {g:.2f}, face dodge {dodge:+.1f} L*")
    # highlight shoulder: roll off above 90 instead of clipping
    L = np.where(L > 90, 90 + (L - 90) * 0.55, L)

    # 2. local contrast: CLAHE then clarity, sized to the gap to the target
    if box:
        st = _face_stats(np.dstack([L, lab[..., 1], lab[..., 2]]), box)
        gap = max(0.0, T.get("face_detail", st["face_detail"]) / max(st["face_detail"], 0.05) - 1)
    else:
        gap = 0.3
    clip = 1.3 + min(1.2, gap * 1.5)
    cl = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(np.clip(L * 2.55, 0, 255).astype(np.uint8)).astype(np.float32) / 2.55
    mix = min(0.55, 0.25 + gap * 0.4) * strength
    L = L * (1 - mix) + cl * mix
    sig = max(3.0, fw / 14)
    mid = 1 - np.abs(L - 52) / 52
    amt = min(0.6, 0.2 + gap * 0.6) * strength
    A0, B0 = lab[..., 1], lab[..., 2]
    skin0 = cv2.GaussianBlur((((np.degrees(np.arctan2(B0, A0)) + 360) % 360 > 20) & ((np.degrees(np.arctan2(B0, A0)) + 360) % 360 < 75)
                              & (np.hypot(A0, B0) > 8)).astype(np.float32), (0, 0), 3)
    # structure, not grit: big radius, mid-tones only, 40% less on skin
    L = L + amt * (L - cv2.GaussianBlur(L, (0, 0), sig)) * np.clip(mid, 0.15, 1) * (1 - 0.4 * skin0)
    rep["steps"].append(f"CLAHE clip {clip:.1f} mix {mix:.2f}, clarity {amt:.2f} at {sig:.0f}px")

    # 3. colour: chroma toward the target, skin at half strength; a touch of warmth on skin
    A, B = lab[..., 1], lab[..., 2]
    # lifting L* with the same chroma reads as pale/ashy: give back colour in proportion to the lift (skin mostly)
    lift = np.clip((L + 1) / (lab[..., 0] + 1), 0.8, 1.6) ** 0.7
    A, B = A * lift, B * lift
    C = np.hypot(A, B)
    hue = (np.degrees(np.arctan2(B, A)) + 360) % 360
    skin = ((hue > 20) & (hue < 75) & (C > 8) & (C < 45)).astype(np.float32)
    skin = cv2.GaussianBlur(skin, (0, 0), 2)
    if box:
        fs = _face_stats(lab, box)["face_chroma"]
        sat_t = T.get("face_chroma", None)
        s = 1.12 if sat_t is None else float(np.clip(sat_t / max(fs, 1), 0.92, 1.3))
    else:
        s = 1.1
    s = 1 + (s - 1) * strength
    k = 1 + (s - 1) * (1 - 0.5 * skin)
    A, B = A * k, B * k
    warm = float(np.clip(T.get("face_warm", 0) - (rep.get("before", {}).get("face_warm", 0)), -3, 3)) * 0.6 * strength if box else 0
    A = A + skin * warm * 0.4
    B = B + skin * warm * 0.6
    rep["steps"].append(f"chroma x{s:.2f} (skin x{1 + (s - 1) * .5:.2f}), skin warmth {warm:+.1f} b*")

    # 4. eyes + teeth
    if box:
        x, y, w, h = box
        top = L[y:y + int(h * .6), x:x + w]
        g8 = np.clip(top * 2.55, 0, 255).astype(np.uint8)
        eyes = _cascade("haarcascade_eye.xml").detectMultiScale(g8, 1.08, 5, minSize=(max(8, w // 12), max(8, w // 12)))
        eyes = sorted(eyes, key=lambda e: -e[2] * e[3])[:2]
        for (ex, ey, ew, eh) in eyes:
            m = _ellipse(L.shape, (x + ex + ew * .1, y + ey + eh * .25, ew * .8, eh * .5), grow=1.0, soft=0.35)
            Lb = cv2.GaussianBlur(L, (0, 0), 1.2)
            L = L + m * (6 * strength + 0.6 * (L - Lb)) * (L > 18)
        mouth = (slice(y + int(h * .66), y + int(h * .9)), slice(x + int(w * .3), x + int(w * .7)))
        mL, mC = L[mouth], np.hypot(A[mouth], B[mouth])
        skC = float(np.median(np.hypot(A, B)[y + int(h * .3):y + int(h * .6), x + int(w * .2):x + int(w * .8)]))
        # teeth = clearly brighter AND much less coloured than the skin around them, inside the mouth only
        teeth = ((mL > np.percentile(mL, 60) + 8) & (mC < skC * 0.55)).astype(np.float32)
        teeth = _cv().morphologyEx(teeth, _cv().MORPH_OPEN, np.ones((3, 3), np.uint8))
        if 0.03 < teeth.mean() < 0.35:
            tm = np.zeros_like(L)
            tm[mouth] = cv2.GaussianBlur(teeth, (0, 0), 1.5)
            L = L + tm * 5 * strength
            B = B - tm * np.clip(B, 0, None) * 0.5
            A = A - tm * A * 0.3
        rep["steps"].append(f"eyes brightened ({len(eyes)} found), teeth {'whitened' if 0.03 < teeth.mean() < 0.35 else 'not visible'}")

    # 5. sharpen (unsharp on L*)
    L = L + 0.45 * strength * (L - cv2.GaussianBlur(L, (0, 0), 1.0))
    L = np.clip(L, 0, 100)
    lab2 = np.dstack([L, np.clip(A, -127, 127), np.clip(B, -127, 127)]).astype(np.float32)
    rgb = np.clip(cv2.cvtColor(lab2, cv2.COLOR_LAB2RGB), 0, 1)
    rep["steps"].append("unsharp 0.45 @ 1.0px")

    # 6. rim light along the edge, stronger on one side
    rgb = rim_light(rgb, a, rim, rim_side, 0.5 * strength)
    rep["steps"].append(f"rim light {rim} ({rim_side} side stronger)")
    if box:
        rep["after"] = _face_stats(cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_RGB2LAB), box)
    out = np.dstack([rgb * 255, a * 255]).round().clip(0, 255).astype(np.uint8)
    return out, rep


def _hex(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def rim_light(rgb, a, color="#d6e8ff", side="right", amount=0.75):
    cv2 = _cv()
    k = max(3, int(max(a.shape) / 320)) | 1
    inner = cv2.erode(a, np.ones((k, k), np.uint8))
    band = np.clip(a - inner, 0, 1)
    band = cv2.GaussianBlur(band, (0, 0), k * 0.8) * a
    band = band / max(band.max(), 1e-4)
    gx = cv2.Sobel(cv2.GaussianBlur(a, (0, 0), k * 2), cv2.CV_32F, 1, 0, ksize=3)
    right = np.clip(-gx * 50, 0, 1)  # edge facing right (alpha falls off to the right)
    left = np.clip(gx * 50, 0, 1)
    sidew = (0.2 + 0.8 * (right if side == "right" else left)) if side in ("left", "right") else 1.0
    lit = band * sidew * amount
    col = _hex(color)
    return 1 - (1 - rgb) * (1 - lit[..., None] * col)


def place(bg, person, x, y, glow="#6fb0ff", glow_amt=0.55, shadow=0.5, vignette=0.45):
    """Composite a graded person (RGBA uint8, already scaled) onto bg (RGB uint8) at (x, y): background vignette,
    outer glow behind the person, soft drop shadow, then the person."""
    cv2 = _cv()
    H, W = bg.shape[:2]
    b = bg.astype(np.float32) / 255
    if vignette:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / math.sqrt(2)
        b = b * (1 - vignette * np.clip(d - 0.25, 0, 1) ** 1.4)[..., None]
    a = np.zeros((H, W), np.float32)
    ph, pw = person.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + pw), min(H, y + ph)
    if x1 <= x0 or y1 <= y0:
        return bg
    a[y0:y1, x0:x1] = person[y0 - y:y1 - y, x0 - x:x1 - x, 3].astype(np.float32) / 255
    p = np.zeros((H, W, 3), np.float32)
    p[y0:y1, x0:x1] = person[y0 - y:y1 - y, x0 - x:x1 - x, :3].astype(np.float32) / 255
    if shadow:
        sh = np.roll(np.roll(a, int(W * .012), 1), int(H * .02), 0)
        sh = cv2.GaussianBlur(sh, (0, 0), W * .018) * shadow
        b = b * (1 - sh[..., None])
    if glow_amt:
        gl = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), np.uint8)), (0, 0), W * .035)
        gl = gl / max(gl.max(), 1e-4) * glow_amt * (1 - a)
        b = 1 - (1 - b) * (1 - gl[..., None] * _hex(glow))
    out = b * (1 - a[..., None]) + p * a[..., None]
    return (out * 255).round().clip(0, 255).astype(np.uint8)


def cutout(path):
    """RGBA uint8 of a person: the file's own transparency, else rembg."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        arr = np.asarray(im)
        if (arr[..., 3] < 250).mean() > 0.02:
            return arr
    rgb = np.asarray(im.convert("RGB"))
    m = person_mask(rgb)
    if m is None:
        sys.exit("no transparency and rembg isn't installed: pip install 'rembg[cpu]'")
    return np.dstack([rgb, (m * 255).astype(np.uint8)])


def people_only(m):
    """Drop what the segmenter wrongly calls 'person' in a flat thumbnail (headline letters, icons): keep only blobs that
    are big (>= 2.5% of the frame) and tall (>= 18% of the height)."""
    cv2 = _cv()
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), 8)
    H, W = m.shape
    keep = np.zeros_like(m, dtype=bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 0.025 * H * W and st[i, cv2.CC_STAT_HEIGHT] >= 0.18 * H:
            keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    return m * keep


def regrade(path, cat="tutorial", tgt=None):
    """An existing flat thumbnail: cut the person out, grade, put back with glow + shadow + vignette. → (before, after) RGB."""
    rgb = load_rgb(path)
    m = person_mask(rgb)
    if m is None:
        sys.exit("regrade needs rembg: pip install 'rembg[cpu]'")
    m = people_only(m)
    person, rep = grade(np.dstack([rgb, (m * 255).astype(np.uint8)]), cat=cat, tgt=tgt)
    # fill the person's hole in the background with a blurred copy so the glow has something to sit on
    bg = rgb.copy()
    out = place(bg, person, 0, 0, glow="#eef4ff", glow_amt=0.3, shadow=0, vignette=0)  # flat image: headline/graphics are in the bg, never darken or tint them
    return rgb, out, rep


# ---------------------------------------------------------------- QA + ranking
def face_qa(m, cat="tutorial", prof=None):
    """Face numbers of a finished thumbnail vs the reference targets. Rejects faces below the references' lower quartile
    on exposure, local contrast or sharpness, and faces too small to read on a phone."""
    _, st = prof or targets(cat)
    why, parts = [], []
    if m.get("face_L") is None:
        return {"pass": False, "score": 0.0, "why": ["no face found (too small, turned away, or covered)"]}

    def band(k, low_ok=0.9):
        s = st.get(k)
        if not s or m.get(k) is None:
            return 1.0
        lo = s["p25"] * low_ok if s["p25"] > 0 else s["p25"] - 3
        if m[k] >= s["med"]:
            return 1.0
        return float(np.clip((m[k] - lo) / max(s["med"] - lo, 1e-3), 0, 1))

    for k, label, floor in (("face_L", "face too dark", 0.95), ("face_detail", "face flat (local contrast)", 0.85),
                            ("face_sharp", "face soft", 0.7), ("face_h_pct", "face too small", 0.8)):
        s = st.get(k)
        sc = band(k)
        parts.append(sc)
        if s and m.get(k) is not None and m[k] < s["p25"] * floor:
            why.append(f"{label}: {m[k]:.1f} vs refs p25 {s['p25']:.1f} / median {s['med']:.1f}")
    s = st.get("face_L")
    if s and m["face_L"] > s["p75"] + 12:
        why.append(f"face blown out: L* {m['face_L']:.1f} vs refs p75 {s['p75']:.1f}")
        parts.append(0.5)
    score = round(float(np.mean(parts)) * 10, 2)
    return {"pass": not why, "score": score, "why": why}


def rank_rows(rows, keep=4):
    """rows: [{key, face:{pass,score}, judge: 0-10 or None, vidiq: 0-100 or None}] → sorted with `total` (0-10).
    Weights: pairwise judge 50%, face numbers 30%, vidIQ 20% (when there is no vidIQ score its weight goes to the judge;
    when there is no judge either, face numbers only). Face-QA failures always sink below passes."""
    out = []
    for r in rows:
        f = (r.get("face") or {}).get("score", 0) or 0
        j, v = r.get("judge"), r.get("vidiq")
        if j is not None and v is not None:
            t = 0.5 * j + 0.3 * f + 0.2 * (v / 10)
        elif j is not None:
            t = 0.7 * j + 0.3 * f
        elif v is not None:
            t = 0.6 * f + 0.4 * (v / 10)
        else:
            t = f
        out.append({**r, "total": round(t, 2)})
    out.sort(key=lambda r: (not (r.get("face") or {}).get("pass", False), -r["total"]))
    for i, r in enumerate(out):
        r["rank"] = i + 1
        r["kept"] = i < keep and (r.get("face") or {}).get("pass", False)
    return out


def _font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def numbered_sheet(items, out, cols=2, w=640, h=360):
    """items: [(path, label)] → one sheet, big numbers in the corner (for texting: "reply 2")."""
    rows = (len(items) + cols - 1) // cols
    S = Image.new("RGB", (cols * (w + 12) + 12, rows * (h + 46) + 12), "white")
    d = ImageDraw.Draw(S)
    for i, (p, label) in enumerate(items):
        x, y = 12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 46)
        S.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        d.rounded_rectangle((x + 10, y + h - 70, x + 70, y + h - 10), 12, fill="#FFE600", outline="black", width=3)
        d.text((x + 40, y + h - 40), str(i + 1), fill="black", font=_font(40), anchor="mm")
        d.text((x, y + h + 8), label[:90], fill="black", font=_font(16))
    S.save(out, quality=90)
    return out


def ba_sheet(pairs, out, w=640, h=360):
    """Before | after rows with the face numbers under each."""
    S = Image.new("RGB", (2 * w + 36, len(pairs) * (h + 70) + 12), "white")
    d = ImageDraw.Draw(S)
    f = _font(15)
    for i, (b, a, tb, ta) in enumerate(pairs):
        y = 12 + i * (h + 70)
        S.paste(Image.fromarray(b).resize((w, h), Image.LANCZOS), (12, y))
        S.paste(Image.fromarray(a).resize((w, h), Image.LANCZOS), (24 + w, y))
        for j, (x, lab_, t) in enumerate(((12, "BEFORE", tb), (24 + w, "AFTER", ta))):
            parts = t.split(" · ")
            d.text((x, y + h + 6), f"{lab_}  " + " · ".join(parts[:3]), fill="black", font=f)
            d.text((x, y + h + 26), " · ".join(parts[3:]), fill="black", font=f)
    S.save(out, quality=88)
    return out


def _fmt(m):
    if m.get("face_L") is None:
        return "no face found"
    return (f"face L* {m['face_L']:.0f} · contrast {m['face_contrast']:.1f} · detail {m['face_detail']:.2f} · sharp {m['face_sharp']:.0f} · "
            f"sat {m['face_sat']:.2f}" + (f" · sep {m['sep']:.0f}" if m.get("sep") is not None else "") + (f" · rim {m['rim']:+.1f}" if m.get("rim") is not None else ""))


def _host_box(hid):
    """Face box from docs/thumbnail-hosts.json (cx = face centre x, top = head top, hh = head top → chin)."""
    try:
        for k, v in json.loads((ROOT / "docs/thumbnail-hosts.json").read_text()).items():
            if v.get("short", k[:8]) == hid:
                hh = v["hh"]
                return (int(v["cx"] - hh * .36), int(v["top"] + hh * .22), int(hh * .72), int(hh * .78))
    except Exception:
        return None
    return None


# ---------------------------------------------------------------- CLI
def _arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    cat = _arg(a, "--cat", "tutorial")
    if cmd == "measure":
        files = [x for x in a[1:] if not x.startswith("--") and x != _arg(a, "--json")]
        rows = [_r(measure(f, seg="--seg" in a)) for f in files]
        if _arg(a, "--json"):
            Path(_arg(a, "--json")).write_text(json.dumps(rows, indent=1))
        for r in rows:
            print(r["file"], _fmt(r))
    elif cmd == "profile":
        groups, cur = {}, None
        it = iter(a[1:])
        for x in it:
            if x == "--cat":
                cur = next(it)
                groups[cur] = []
            elif x == "--out":
                next(it)
            elif cur:
                groups[cur].append(x)
        p = profile(groups, _arg(a, "--out", str(PROFILE)))
        print(json.dumps({k: v["n"] for k, v in p["categories"].items()}))
    elif cmd == "grade":
        src = a[1]
        out, rep = grade(cutout(src), cat=cat, rim=_arg(a, "--rim", "#d6e8ff"), rim_side=_arg(a, "--side", "right"))
        Image.fromarray(out, "RGBA").save(_arg(a, "--out", "graded.png"))
        print(json.dumps(rep, indent=1) if "--json" in a else "\n".join(rep["steps"]))
    elif cmd == "hs":
        D = _arg(a, "--work")
        ids = [x for x in a[1:] if not x.startswith("--") and x not in (D, cat)]
        log = {}
        for hid in ids:
            src = f"{D}/hs/{hid}.orig.png"
            if not os.path.exists(src):
                os.rename(f"{D}/hs/{hid}.png", src)
            hint = _host_box(hid)
            out, rep = grade(cutout(src), cat=cat, rim=_arg(a, "--rim", "#d6e8ff"), rim_side=_arg(a, "--side", "right"), face_hint=hint)
            Image.fromarray(out, "RGBA").save(f"{D}/hs/{hid}.png")
            log[hid] = rep
            print("graded", hid, "·", "; ".join(rep["steps"]))
        prev = json.loads(Path(f"{D}/grade_log.json").read_text()) if os.path.exists(f"{D}/grade_log.json") else {}
        Path(f"{D}/grade_log.json").write_text(json.dumps({**prev, **log}, indent=1, default=str))
    elif cmd == "regrade":
        outd = _arg(a, "--out", "regrade")
        os.makedirs(outd, exist_ok=True)
        pairs, log = [], {}
        for f in [x for x in a[1:] if not x.startswith("--") and x not in (outd, cat)]:
            b, af, rep = regrade(f, cat=cat)
            name = Path(f).stem
            Image.fromarray(af).save(f"{outd}/{name}.jpg", quality=92)
            mb, ma = measure_rgb(b, seg=True), measure_rgb(af, seg=True)
            log[name] = {"before": _r({k: v for k, v in mb.items() if k != 'face'}), "after": _r({k: v for k, v in ma.items() if k != 'face'}), "steps": rep["steps"]}
            pairs.append((b, af, _fmt(mb), _fmt(ma)))
            print(name, "\n  before", _fmt(mb), "\n  after ", _fmt(ma))
        Path(f"{outd}/regrade.json").write_text(json.dumps(log, indent=1))
        ba_sheet(pairs, f"{outd}/before_after.jpg")
        print(f"{outd}/before_after.jpg")
    elif cmd == "qa":
        D = _arg(a, "--work")
        prof = targets(cat)
        res = {}
        for f in sorted(glob.glob(f"{D}/jpg/*.jpg")):
            m = measure_rgb(load_rgb(f), seg=True)
            res[Path(f).stem] = {"face": face_qa(m, cat, prof), "numbers": _r({k: v for k, v in m.items() if k != "face"})}
            print(Path(f).stem, res[Path(f).stem]["face"])
        Path(f"{D}/grade_qa.json").write_text(json.dumps(res, indent=1))
    elif cmd == "judge-request":
        D = _arg(a, "--work")
        refs = [x for x in (_arg(a, "--refs", "") or "").split(",") if x]
        qa = json.loads(Path(f"{D}/grade_qa.json").read_text()) if os.path.exists(f"{D}/grade_qa.json") else {}
        concepts = {c["key"]: c for c in json.loads(Path(f"{D}/concepts.json").read_text())} if os.path.exists(f"{D}/concepts.json") else {}
        body = {"title": _arg(a, "--title", ""), "rank": True, "references": refs, "thumbnails": []}
        for f in sorted(glob.glob(f"{D}/jpg/*.jpg")):
            k = Path(f).stem
            body["thumbnails"].append({"key": k, "ref": concepts.get(k, {}).get("ref"), "face": (qa.get(k) or {}).get("numbers"),
                                       "base64": base64.b64encode(open(f, "rb").read()).decode()})
        Path(f"{D}/thumbcheck.json").write_text(json.dumps(body))
        print(f"{D}/thumbcheck.json: POST it to <report url>&thumbcheck=1 (header x-ycs-run-key); save the answer as {D}/judge.json")
    elif cmd == "rank":
        D = _arg(a, "--work")
        keep = int(_arg(a, "--keep", "4"))
        qa = json.loads(Path(f"{D}/grade_qa.json").read_text())
        judge = json.loads(Path(f"{D}/judge.json").read_text()) if os.path.exists(f"{D}/judge.json") else {}
        # judge.json = the &thumbcheck=1 answer ({thumbnails:[{key, rank:{winRate}}]}) or a plain {key: 0-10}
        jmap = {}
        if isinstance(judge, dict) and isinstance(judge.get("thumbnails"), list):
            for t in judge["thumbnails"]:
                if t.get("key") and (t.get("rank") or {}).get("winRate") is not None:
                    jmap[t["key"]] = t["rank"]["winRate"] * 10
                if t.get("key") and (t.get("vidiq") or {}).get("score") is not None:
                    jmap.setdefault("_vidiq", {})[t["key"]] = t["vidiq"]["score"]
        else:
            jmap = {k: float(v) for k, v in judge.items() if isinstance(v, (int, float))}
        vid = json.loads(Path(f"{D}/vidiq.json").read_text()) if os.path.exists(f"{D}/vidiq.json") else jmap.pop("_vidiq", {})
        jmap.pop("_vidiq", None)
        rows = rank_rows([{"key": k, "face": v["face"], "judge": jmap.get(k), "vidiq": vid.get(k)} for k, v in qa.items()], keep=keep)
        os.makedirs(f"{D}/ranked", exist_ok=True)
        kept = [r for r in rows if r["kept"]]
        for i, r in enumerate(kept):
            Image.open(f"{D}/jpg/{r['key']}.jpg").save(f"{D}/ranked/{i + 1}.jpg", quality=92)
        Path(f"{D}/ranked.json").write_text(json.dumps(rows, indent=1))
        if kept:
            numbered_sheet([(f"{D}/ranked/{i + 1}.jpg", f"{r['key']} · total {r['total']} · judge {r.get('judge')} · face {r['face']['score']}"
                             + (f" · vidIQ {r['vidiq']}" if r.get("vidiq") is not None else "")) for i, r in enumerate(kept)], f"{D}/ranked_sheet.jpg")
        for r in rows:
            print(r["rank"], r["key"], r["total"], "kept" if r["kept"] else "", r["face"]["why"])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
