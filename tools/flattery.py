#!/usr/bin/env python3
"""Flattery: only flattering stills of a real person (Dec 1, Andrew: "one eye half open and one half closed is a bad personal shot.
Check eye position, mouth position, blinking, posing, anything embarrassing, and motion blur, to find a better shot").

Every sampled frame gets a face check (MediaPipe Face Landmarker blendshapes + head pose) and hard GATES — fail any and the
frame is out, however sharp it is:
  eyes      both eyes open (blink < 0.28 each) AND even (|left - right| < 0.12) AND not squinting hard
  gaze      not rolled up / down or far to the side (eye look < 0.6), not rolled up / down
  mouth     closed-ish or a real smile: jawOpen < 0.22, or smile > 0.45 with jaw < 0.45; no mid-word shapes
            (funnel / pucker / roll < 0.35, mouth pressed < 0.6)
  brows     not mid-frown / mid-raise extreme (browDown < 0.55, browInnerUp < 0.6)
  pose      head yaw < 35° (three-quarter view is fine), pitch < 18°, roll < 16°
  hands     no hand over the face; arm raised above the head counts as an awkward pose
  blur      face sharpness ≥ the clip's 45th percentile, motion vs previous frame ≤ 60th percentile
  framing   face fully inside the frame and ≥ 9% of frame height
Then ranked (sharpness, eye openness, smile, centred, calm motion) and picked for VARIETY (different time, head turn,
expression, hands visible vs not). --vision asks the platform AI for a last "would this person be happy with this photo?" pass.

  python3 tools/flattery.py VIDEO OUT_DIR [--n 6] [--fps 4] [--gap 2.5] [--vision] [--sheet]
  python3 tools/flattery.py --check IMAGE ...           # score existing stills (exit 1 if any fails)
Writes OUT_DIR/still_XX.jpg (full resolution), flattery.json (scores + why) and, with --sheet, sheet.jpg (picked vs rejected).
Use it before ANY still of a person goes into a carousel, thumbnail, story or end card.
"""
import argparse, json, math, os, subprocess, sys
from pathlib import Path
import numpy as np, cv2

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))
from frame_map import _model  # model download + cache

GATES = {"blink": 0.28, "asym": 0.12, "squint": 0.65, "look": 0.6, "jaw": 0.22, "smile_ok": 0.45, "jaw_smile": 0.45, "shape": 0.35,
         "press": 0.6, "brow_down": 0.55, "brow_up": 0.6, "yaw": 35, "pitch": 18, "roll": 16, "face_h": 0.09}


def landmarker(video=True):
    from frame_map import _preload_egl; _preload_egl()
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision as v
    mode = v.RunningMode.VIDEO if video else v.RunningMode.IMAGE
    face = v.FaceLandmarker.create_from_options(v.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=_model("face_landmarker.task")),
               running_mode=mode, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True))
    hands = v.HandLandmarker.create_from_options(v.HandLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=_model("hand_landmarker.task")),
               running_mode=mode, num_hands=2))
    return face, hands


def angles(m):
    """Yaw / pitch / roll in degrees from the 4x4 facial transformation matrix."""
    R = np.array(m)[:3, :3]
    yaw = math.degrees(math.atan2(-R[2, 0], math.hypot(R[2, 1], R[2, 2])))
    pitch = math.degrees(math.atan2(R[2, 1], R[2, 2])); roll = math.degrees(math.atan2(R[1, 0], R[0, 0]))
    return yaw, pitch, roll


def score(bgr, face, hands, t_ms=None, prev=None):
    import mediapipe as mp
    H, W = bgr.shape[:2]; img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    fr = face.detect_for_video(img, int(t_ms)) if t_ms is not None else face.detect(img)
    hr = hands.detect_for_video(img, int(t_ms)) if t_ms is not None else hands.detect(img)
    g = cv2.cvtColor(cv2.resize(bgr, (270, int(H * 270 / W))), cv2.COLOR_BGR2GRAY)
    motion = float(np.mean(cv2.absdiff(g, prev))) if prev is not None and prev.shape == g.shape else 0.0
    if not fr.face_landmarks: return {"ok": False, "why": ["no face"], "motion": motion}, g
    lm = fr.face_landmarks[0]; pts = np.array([(p.x * W, p.y * H) for p in lm])
    x0, y0 = pts.min(0); x1, y1 = pts.max(0)
    bs = {c.category_name: c.score for c in fr.face_blendshapes[0]}
    yaw, pitch, roll = angles(fr.facial_transformation_matrixes[0]) if fr.facial_transformation_matrixes else (0, 0, 0)
    crop = cv2.cvtColor(bgr[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)], cv2.COLOR_BGR2GRAY)
    sharp = float(cv2.Laplacian(cv2.resize(crop, (256, 256)), cv2.CV_64F).var()) if crop.size else 0.0
    bl, br = bs.get("eyeBlinkLeft", 0), bs.get("eyeBlinkRight", 0)
    look = max(bs.get(k, 0) for k in ("eyeLookOutLeft", "eyeLookOutRight", "eyeLookInLeft", "eyeLookInRight", "eyeLookUpLeft", "eyeLookUpRight", "eyeLookDownLeft", "eyeLookDownRight"))
    smile = (bs.get("mouthSmileLeft", 0) + bs.get("mouthSmileRight", 0)) / 2; jaw = bs.get("jawOpen", 0)
    shape = max(bs.get("mouthFunnel", 0), bs.get("mouthPucker", 0), bs.get("mouthRollLower", 0), bs.get("mouthRollUpper", 0))
    s = {"blinkL": round(bl, 3), "blinkR": round(br, 3), "squint": round(max(bs.get("eyeSquintLeft", 0), bs.get("eyeSquintRight", 0)), 3), "look": round(look, 3),
         "jaw": round(jaw, 3), "smile": round(smile, 3), "shape": round(shape, 3), "press": round(max(bs.get("mouthPressLeft", 0), bs.get("mouthPressRight", 0)), 3),
         "browDown": round(max(bs.get("browDownLeft", 0), bs.get("browDownRight", 0)), 3), "browUp": round(bs.get("browInnerUp", 0), 3),
         "yaw": round(yaw, 1), "pitch": round(pitch, 1), "roll": round(roll, 1), "sharp": round(sharp, 1), "motion": round(motion, 2),
         "face": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], "face_h": round((y1 - y0) / H, 3), "cx": round((x0 + x1) / 2 / W, 3)}
    hb = []
    for h in hr.hand_landmarks or []:
        hp = np.array([(p.x * W, p.y * H) for p in h]); hb.append([float(hp[:, 0].min()), float(hp[:, 1].min()), float(hp[:, 0].max()), float(hp[:, 1].max())])
    s["hands"] = len(hb)
    G = GATES; why = []
    if max(bl, br) > G["blink"]: why.append("eyes not fully open")
    if abs(bl - br) > G["asym"]: why.append("one eye more closed than the other")
    if s["squint"] > G["squint"]: why.append("squinting")
    if look > G["look"]: why.append("looking away / eyes rolled")
    if not (jaw < G["jaw"] or (smile > G["smile_ok"] and jaw < G["jaw_smile"])): why.append("mouth mid-word")
    if shape > G["shape"] or s["press"] > G["press"]: why.append("odd mouth shape")
    if s["browDown"] > G["brow_down"] or s["browUp"] > G["brow_up"]: why.append("extreme brows")
    if abs(yaw) > G["yaw"] or abs(pitch) > G["pitch"] or abs(roll) > G["roll"]: why.append("head turned / tilted too far")
    for (a, b_, c, d) in hb:
        if not (c < x0 or a > x1 or d < y0 or b_ > y1): why.append("hand over face"); break
        if d < y0 + (y1 - y0) * 0.2 and (c - a) > 0: why.append("arm raised above the head (awkward pose)"); break
    if x0 < 2 or y0 < 2 or x1 > W - 2 or y1 > H - 2: why.append("face cut off by the frame")
    if s["face_h"] < G["face_h"]: why.append("face too small")
    s["ok"] = not why; s["why"] = why
    return s, g


def scan(video, fps):
    face, hands = landmarker(True); cap = cv2.VideoCapture(str(video)); src = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(src / fps)); i = 0; prev = None; rows = []
    while True:
        ok = cap.grab()
        if not ok: break
        if i % step == 0:
            ok, f = cap.retrieve()
            if not ok: break
            s, prev = score(f, face, hands, i * 1000 / src, prev); s["t"] = round(i / src, 2); rows.append(s)
        i += 1
    cap.release(); face.close(); hands.close()
    return rows


def pick(rows, n, gap):
    good = [r for r in rows if r.get("ok")]
    if not good: return [], rows
    sh = np.array([r["sharp"] for r in rows if "sharp" in r]); mo = np.array([r["motion"] for r in rows])
    s45, m60 = np.percentile(sh, 45), np.percentile(mo, 60)
    for r in good:
        if r["sharp"] < s45: r["ok"] = False; r["why"].append("soft / motion blur")
        if r["motion"] > m60: r["ok"] = False; r["why"].append("moving (blur risk)")
    good = [r for r in good if r["ok"]]
    z = lambda v, a: (v - a.mean()) / (a.std() + 1e-6)
    for r in good:
        r["score"] = round(float(z(r["sharp"], sh) + 1.5 * (1 - max(r["blinkL"], r["blinkR"])) + 0.8 * r["smile"] - 0.5 * z(r["motion"], mo)
                                 - 0.02 * abs(r["yaw"]) - 1.5 * abs(r["cx"] - 0.5)), 3)
    good.sort(key=lambda r: -r["score"]); chosen = []
    for r in good:
        if any(abs(r["t"] - c["t"]) < gap for c in chosen): continue
        if any(abs(r["yaw"] - c["yaw"]) < 4 and abs(r["smile"] - c["smile"]) < 0.15 and r["hands"] == c["hands"] for c in chosen): continue
        chosen.append(r)
        if len(chosen) >= n: break
    return chosen, rows


def vision_check(paths, n):
    sys.path.insert(0, os.environ.get("YCS_SCRATCH", "."))
    try:
        import ycs_internal
    except Exception: return None
    from base64 import b64encode
    imgs = []
    for p in paths:
        im = cv2.imread(str(p)); im = cv2.resize(im, (384, int(im.shape[0] * 384 / im.shape[1])))
        imgs.append(b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tobytes()).decode())
    prompt = (f"{len(imgs)} candidate photos of the same person for their own social posts, numbered 1..{len(imgs)}. Be strict, like a "
              "photographer protecting the client: reject any with an eye half closed or uneven eyes, mid-word mouth, awkward arm or hand, "
              "unflattering angle (double chin, nostrils), motion blur, or an expression they would be embarrassed by. Keep at most "
              f"{n}, varied. JSON {{\"keep\":[numbers], \"why\":{{\"n\":\"reason\"}}}}")
    try: return ycs_internal.cron({"task": "aiVision", "images": imgs, "prompt": prompt})
    except Exception as e: print("vision skipped:", e, file=sys.stderr); return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video", nargs="?"); ap.add_argument("out", nargs="?"); ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--fps", type=float, default=4); ap.add_argument("--gap", type=float, default=2.5); ap.add_argument("--vision", action="store_true")
    ap.add_argument("--sheet", action="store_true"); ap.add_argument("--check", nargs="+")
    a = ap.parse_args()
    if a.check:
        face, hands = landmarker(False); bad = 0
        for p in a.check:
            s, _ = score(cv2.imread(p), face, hands); bad += not s["ok"]; print(p, "OK" if s["ok"] else "REJECT: " + "; ".join(s["why"]))
        sys.exit(1 if bad else 0)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    chosen, rows = pick(scan(a.video, a.fps), a.n * (2 if a.vision else 1), a.gap)
    files = []
    for k, r in enumerate(sorted(chosen, key=lambda r: r["t"]), 1):
        f = out / f"still_{k:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(r["t"]), "-i", str(a.video), "-frames:v", "1", "-q:v", "2", str(f)], check=True)
        r["file"] = f.name; files.append(f)
    if a.vision and files:
        v = vision_check(files, a.n)
        keep = set(int(x) for x in ((v or {}).get("keep") or []))
        if keep:
            why = (v or {}).get("why") or {}
            for k, (f, r) in enumerate(zip(files, sorted(chosen, key=lambda r: r["t"])), 1):
                r["vision"] = why.get(str(k))
                if k not in keep: f.unlink(missing_ok=True); r["ok"] = False; r["why"].append("vision: " + str(why.get(str(k), "rejected")))
            chosen = [r for r in chosen if r["ok"]]
    if a.sheet:
        from PIL import Image, ImageDraw
        tiles = []
        for r in sorted(chosen, key=lambda r: r["t"]):
            p = out / r["file"]
            if p.exists(): im = Image.open(p).convert("RGB"); im.thumbnail((240, 420)); tiles.append((im, "KEEP"))
        rej = [r for r in rows if not r.get("ok") and r.get("why") and r.get("face")][:: max(1, len(rows) // 6)][:6]
        cap = cv2.VideoCapture(str(a.video))
        for r in rej:
            cap.set(cv2.CAP_PROP_POS_MSEC, r["t"] * 1000); ok, f = cap.read()
            if ok: im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); im.thumbnail((240, 420)); tiles.append((im, r["why"][0]))
        cap.release()
        if tiles:
            S = Image.new("RGB", (240 * min(6, len(tiles)), 450 * math.ceil(len(tiles) / 6)), "white"); d = ImageDraw.Draw(S)
            for i, (im, lab) in enumerate(tiles):
                x, y = (i % 6) * 240, (i // 6) * 450; S.paste(im, (x, y)); d.text((x + 6, y + 424), lab[:34], fill=(0, 120, 0) if lab == "KEEP" else (190, 0, 0))
            S.save(out / "sheet.jpg")
    (out / "flattery.json").write_text(json.dumps({"kept": [r for r in chosen], "checked": len(rows), "passed_gates": sum(1 for r in rows if r.get("ok"))}, indent=1))
    print(json.dumps({"kept": len(chosen), "checked": len(rows)}))


if __name__ == "__main__":
    main()
