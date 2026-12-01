#!/usr/bin/env python3
"""Frame map: look at a video (or image) frame by frame and find WHERE things are (Dec 1, Andrew: "outline and detect where
the different elements are: the subject, the background, the eyes, the mouth, the hands ... so nothing goes over them and
nothing goes into the dead zone").

Per sampled frame (MediaPipe Tasks, models cached in ~/.cache/ycs/mp):
  face     box of the face, eyes (each box + open 0..1 from blink blendshapes), mouth box + open 0..1 (jawOpen)
  hands    one box per visible hand
  person   box of the person (selfie segmenter mask), share of the frame they fill, and the background share
  sharp    Laplacian sharpness of the face (motion blur check), motion vs the frame before
Then over the whole clip: `keep_clear` = boxes that text/graphics must not cover (face incl. eyes + mouth, hands, padded),
`text_slots` = where captions / headlines CAN go: inside the platform safe zone (safezone.py) and off keep_clear.

  python3 tools/frame_map.py VIDEO_OR_IMAGE OUT.json [--fps 2] [--preset reels] [--debug DIR]
  python3 tools/frame_map.py VIDEO OUT.json --check overlays.json   # [{t0,t1,box:[x,y,w,h],what}] → problems
In code:  fm = frame_map.analyze(path); frame_map.place(fm, h=220, t0=0, t1=4, prefer="top") → (x, y, w, h)
Every edit tool (brand_captions, format_engine, carousel_styles, montage_quote) places text with place() and runs check()
before it renders; every agent on any machine should do the same.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, cv2

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))
import safezone

MP = Path.home() / ".cache/ycs/mp"
URLS = {"face_landmarker.task": "face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
        "hand_landmarker.task": "hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
        "selfie_multiclass_256x256.tflite": "image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"}
LEFT_EYE = [33, 133, 159, 145, 160, 144, 158, 153]; RIGHT_EYE = [362, 263, 386, 374, 385, 380, 387, 373]
MOUTH = [61, 291, 0, 17, 13, 14, 78, 308, 81, 311, 178, 402]


def _model(name):
    p = MP / name
    if not p.exists():
        import urllib.request; MP.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/" + URLS[name], p)
    return str(p)


def _preload_egl():
    """MediaPipe needs libEGL / libGLESv2. Without root, one_to_fifty_setup.sh unpacks them into ~/.local/ycs-egl: load them first."""
    import ctypes, ctypes.util, glob
    if ctypes.util.find_library("EGL"): return
    base = Path.home() / ".local/ycs-egl"
    for name in ("libGLdispatch.so.0", "libgbm.so.1", "libglapi.so.0", "libEGL_mesa.so.0", "libEGL.so.1", "libGLESv2.so.2"):
        for f in glob.glob(str(base / "**" / name), recursive=True):
            try: ctypes.CDLL(f, mode=ctypes.RTLD_GLOBAL)
            except OSError: pass
            break


class Mapper:
    def __init__(self, video=True):
        _preload_egl()
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision as v
        mode = v.RunningMode.VIDEO if video else v.RunningMode.IMAGE
        self.v, self.video = v, video
        self.face = v.FaceLandmarker.create_from_options(v.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=_model("face_landmarker.task")),
                                                                                 running_mode=mode, num_faces=2, output_face_blendshapes=True))
        self.hands = v.HandLandmarker.create_from_options(v.HandLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=_model("hand_landmarker.task")),
                                                                                  running_mode=mode, num_hands=2))
        self.seg = v.ImageSegmenter.create_from_options(v.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=_model("selfie_multiclass_256x256.tflite")),
                                                                                running_mode=mode, output_category_mask=True))
        self.prev = None

    def close(self):
        for x in (self.face, self.hands, self.seg): x.close()

    def frame(self, bgr, t_ms=0):
        import mediapipe as mp
        H, W = bgr.shape[:2]; rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        call = (lambda m: m.detect_for_video(img, int(t_ms))) if self.video else (lambda m: m.detect(img))
        call_s = (lambda: self.seg.segment_for_video(img, int(t_ms))) if self.video else (lambda: self.seg.segment(img))
        box = lambda pts: [int(min(p[0] for p in pts)), int(min(p[1] for p in pts)), int(max(p[0] for p in pts) - min(p[0] for p in pts)), int(max(p[1] for p in pts) - min(p[1] for p in pts))]
        out = {"faces": [], "hands": [], "person": None}
        fr = call(self.face)
        for i, lm in enumerate(fr.face_landmarks or []):
            pts = [(p.x * W, p.y * H) for p in lm]
            bs = {c.category_name: c.score for c in (fr.face_blendshapes[i] if fr.face_blendshapes else [])}
            f = {"box": box(pts), "eyeL": box([pts[k] for k in LEFT_EYE]), "eyeR": box([pts[k] for k in RIGHT_EYE]), "mouth": box([pts[k] for k in MOUTH]),
                 "eyesOpen": round(1 - max(bs.get("eyeBlinkLeft", 0), bs.get("eyeBlinkRight", 0)), 3), "mouthOpen": round(bs.get("jawOpen", 0), 3),
                 "smile": round((bs.get("mouthSmileLeft", 0) + bs.get("mouthSmileRight", 0)) / 2, 3)}
            x, y, w, h = f["box"]; crop = cv2.cvtColor(bgr[max(0, y):y + h, max(0, x):x + w], cv2.COLOR_BGR2GRAY)
            f["sharp"] = round(float(cv2.Laplacian(crop, cv2.CV_64F).var()), 1) if crop.size else 0.0
            out["faces"].append(f)
        out["faces"].sort(key=lambda f: -f["box"][2] * f["box"][3])
        hr = call(self.hands)
        for lm in hr.hand_landmarks or []: out["hands"].append({"box": box([(p.x * W, p.y * H) for p in lm])})
        mask = call_s().category_mask.numpy_view()            # 0 = background, 1.. = hair/body/face/clothes/others
        person = cv2.resize((mask > 0).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
        if person.any():
            ys, xs = np.nonzero(person)
            out["person"] = {"box": [int(xs.min()), int(ys.min()), int(xs.max() - xs.min()), int(ys.max() - ys.min())], "share": round(float(person.mean()), 3)}
        out["background"] = round(1 - (out["person"]["share"] if out["person"] else 0), 3)
        g = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (270, int(H * 270 / W)))
        out["motion"] = round(float(np.mean(cv2.absdiff(g, self.prev))), 2) if self.prev is not None and self.prev.shape == g.shape else 0.0
        self.prev = g
        return out


def pad(b, p, W, H):
    x, y, w, h = b; return [max(0, x - p), max(0, y - p), min(W, x + w + p) - max(0, x - p), min(H, y + h + p) - max(0, y - p)]


def analyze(path, fps=2.0, preset="reels"):
    path = str(path); is_img = Path(path).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    m = Mapper(video=not is_img); frames = []
    if is_img:
        im = cv2.imread(path); H, W = im.shape[:2]; frames.append({"t": 0.0, **m.frame(im)})
    else:
        cap = cv2.VideoCapture(path); src = cap.get(cv2.CAP_PROP_FPS) or 30; step = max(1, round(src / fps)); i = 0; W = H = None
        while True:
            ok = cap.grab()
            if not ok: break
            if i % step == 0:
                ok, f = cap.retrieve()
                if not ok: break
                H, W = f.shape[:2]; frames.append({"t": round(i / src, 2), **m.frame(f, i * 1000 / src)})
            i += 1
        cap.release()
    m.close()
    return {"src": path, "w": W, "h": H, "preset": preset, "fps": fps, "frames": frames, "safe": safezone.spec(preset, W, H)}


def keep_clear(fm, t0=0.0, t1=1e9, face_pad=0.08, hand_pad=0.03):
    """Union-style list of boxes (face incl. eyes/mouth, hands) seen between t0 and t1, padded."""
    W, H = fm["w"], fm["h"]; out = []
    for f in fm["frames"]:
        if not (t0 <= f["t"] <= t1): continue
        for fc in f["faces"][:1]: out.append(pad(fc["box"], int(W * face_pad), W, H))
        for h in f["hands"]: out.append(pad(h["box"], int(W * hand_pad), W, H))
    return out


def place(fm, h, t0=0.0, t1=1e9, w=None, prefer="top", step=10, avoid=()):
    """Best (x, y, w, h) for a text block of height h: inside the safe zone, covering the least face/hands.
    prefer = top | middle | bottom | below_face | above_face."""
    W, H = fm["w"], fm["h"]; sx, sy, sw, sh = safezone.safe_rect(fm["preset"], W, H); w = min(w or sw, sw); x = sx + (sw - w) // 2
    kc = keep_clear(fm, t0, t1); hard = [tuple(a) for a in avoid]     # avoid = other text already on screen (never overlap it)
    faces = [f["faces"][0]["box"] for f in fm["frames"] if t0 <= f["t"] <= t1 and f["faces"]]
    fy = int(np.median([b[1] for b in faces])) if faces else H // 3; fb = int(np.median([b[1] + b[3] for b in faces])) if faces else H // 2
    target = {"top": sy, "middle": sy + (sh - h) // 2, "bottom": sy + sh - h, "below_face": fb + 30, "above_face": fy - h - 30}.get(prefer, sy)
    best = None
    for y in range(sy, sy + sh - h + 1, step):
        box = (x, y, w, h)
        if not safezone.inside(box, fm["preset"], W, H): box = safezone.clamp(box, fm["preset"], W, H)
        cover = sum(safezone.overlap(box, k) for k in kc)
        clash = sum(safezone.overlap(box, a) for a in hard)
        score = clash * 1000 + cover * 10 + abs(y - target)
        if best is None or score < best[0]: best = (score, box, cover)
    return {"box": list(best[1]), "covers_px": best[2]}


def check(fm, overlays):
    """overlays [{t0, t1, box, what}] → problems (dead zone, over face/eyes/mouth/hands)."""
    W, H = fm["w"], fm["h"]; probs = []
    for o in overlays:
        b = tuple(o["box"])
        for d in safezone.check([b], fm["preset"], W, H): probs.append({**o, "problem": "dead zone", "px": d["px"]})
        for f in fm["frames"]:
            if not (o.get("t0", 0) <= f["t"] <= o.get("t1", 1e9)): continue
            for fc in f["faces"][:1]:
                for part in ("eyeL", "eyeR", "mouth"):
                    if safezone.overlap(b, fc[part]): probs.append({**o, "problem": f"covers {part}", "t": f["t"]}); break
            for hd in f["hands"]:
                if safezone.overlap(b, hd["box"]) > 0.3 * hd["box"][2] * hd["box"][3]: probs.append({**o, "problem": "covers hand", "t": f["t"]})
    seen, uniq = set(), []
    for p in probs:
        k = (p.get("what"), p["problem"])
        if k not in seen: seen.add(k); uniq.append(p)
    return uniq


def debug(fm, src, out_dir, n=6):
    """Draw what was found (face green, eyes/mouth yellow, hands blue, person white, dead zone red) on n frames."""
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True); is_img = Path(src).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    picks = fm["frames"][:: max(1, len(fm["frames"]) // n)][:n]; files = []
    cap = None if is_img else cv2.VideoCapture(str(src))
    for f in picks:
        if is_img: im = cv2.imread(str(src))
        else: cap.set(cv2.CAP_PROP_POS_MSEC, f["t"] * 1000); ok, im = cap.read()
        ov = im.copy()
        for d in safezone.dead_boxes(fm["preset"], fm["w"], fm["h"]): cv2.rectangle(ov, (d[0], d[1]), (d[0] + d[2], d[1] + d[3]), (40, 40, 230), -1)
        im = cv2.addWeighted(ov, 0.35, im, 0.65, 0)
        R = lambda b, c, t=3: cv2.rectangle(im, (b[0], b[1]), (b[0] + b[2], b[1] + b[3]), c, t)
        if f["person"]: R(f["person"]["box"], (255, 255, 255), 2)
        for fc in f["faces"][:1]:
            R(fc["box"], (60, 200, 60)); R(fc["eyeL"], (0, 220, 255)); R(fc["eyeR"], (0, 220, 255)); R(fc["mouth"], (0, 220, 255))
            cv2.putText(im, f"eyes {fc['eyesOpen']:.2f} mouth {fc['mouthOpen']:.2f}", (fc["box"][0], max(30, fc["box"][1] - 12)), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (60, 200, 60), 2)
        for h in f["hands"]: R(h["box"], (230, 120, 30))
        p = out / f"map_{f['t']:06.2f}.jpg"; cv2.imwrite(str(p), cv2.resize(im, (im.shape[1] // 2, im.shape[0] // 2))); files.append(str(p))
    if cap: cap.release()
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--fps", type=float, default=2)
    ap.add_argument("--preset", default="reels"); ap.add_argument("--debug"); ap.add_argument("--check")
    a = ap.parse_args(); fm = analyze(a.src, a.fps, a.preset); Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(fm))
    res = {"frames": len(fm["frames"]), "with_face": sum(1 for f in fm["frames"] if f["faces"]), "with_hands": sum(1 for f in fm["frames"] if f["hands"]),
           "top_slot": place(fm, 260, prefer="top"), "caption_slot": place(fm, 160, prefer="below_face")}
    if a.check: res["problems"] = check(fm, json.loads(Path(a.check).read_text()))
    if a.debug: res["debug"] = debug(fm, a.src, a.debug)
    print(json.dumps(res, indent=1))
