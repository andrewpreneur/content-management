#!/usr/bin/env python3
"""Pick the best stills of a person from a video (Dec 1, Andrew: "go frame by frame to find the perfect still: no motion blur,
clear pose, flattering, eyes open, variety from the last one with hands, expression, eyes").

  python3 tools/frame_picker.py VIDEO OUT_DIR [--n 8] [--fps 4] [--min-gap 2.5] [--vision]

Every frame at --fps: face (OpenCV YuNet, 5 landmarks), sharpness of the face (Laplacian variance, size-normalised), motion vs
the frame before (blur risk), eyes-open score (contrast inside each eye box: an open eye shows dark iris on light sclera),
face size and position. Frames failing the gates (no face, blurry, moving, eyes shut) are dropped; the rest are ranked, then
picked greedily for VARIETY (time gap + different head turn / mouth / hand-in-frame). With --vision the shortlist (3x n) is
sent to the platform AI (cron task aiVision) to drop unflattering ones. Writes OUT_DIR/still_XX.jpg (full resolution) and
stills.json [{file, t, scores}].
"""
import argparse, json, os, subprocess, sys
from pathlib import Path
import numpy as np, cv2

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))


def detector():
    from ref_analyze import face  # makes sure the YuNet model is downloaded
    m = Path.home() / ".cache/ycs/yunet.onnx"
    if not m.exists(): face(np.zeros((320, 320, 3), np.uint8))
    return cv2.FaceDetectorYN.create(str(m), "", (320, 320), 0.75)


def eye_open(gray, cx, cy, fw):
    w, h = int(fw * 0.22), int(fw * 0.11)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    box = gray[max(0, y0):y0 + h, max(0, x0):x0 + w]
    if box.size < 30: return 0.0
    lo, mid = np.percentile(box, 8), np.median(box)
    return float((mid - lo) / (mid + 1))      # open eye: dark iris against skin/sclera → high contrast


def scan(video, fps):
    det = detector(); cap = cv2.VideoCapture(str(video)); src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(src_fps / fps)); i = 0; prev = None; rows = []
    while True:
        ok = cap.grab()
        if not ok: break
        if i % step == 0:
            ok, f = cap.retrieve()
            if not ok: break
            small = cv2.resize(f, (540, int(f.shape[0] * 540 / f.shape[1]))); g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            motion = float(np.mean(cv2.absdiff(g, prev))) if prev is not None else 0.0; prev = g
            det.setInputSize((small.shape[1], small.shape[0])); _, faces = det.detect(small)
            if faces is not None and len(faces):
                x, y, w, h, rex, rey, lex, ley, nx, ny, mrx, mry, mlx, mly, sc = max(faces, key=lambda b: b[2] * b[3])
                x0, y0 = max(0, int(x)), max(0, int(y)); crop = g[y0:int(y + h), x0:int(x + w)]
                sharp = float(cv2.Laplacian(crop, cv2.CV_64F).var()) if crop.size else 0.0
                eyes = min(eye_open(g, rex, rey, w), eye_open(g, lex, ley, w))
                yaw = float((nx - (rex + lex) / 2) / max(1.0, w))          # head turn
                mouth = float(np.hypot(mlx - mrx, mly - mry) / max(1.0, w))  # smile / talking width
                rows.append({"t": round(i / src_fps, 2), "sharp": sharp, "motion": motion, "eyes": eyes, "face_h": float(h / small.shape[0]),
                             "face_y": float((y + h / 2) / small.shape[0]), "yaw": yaw, "mouth": mouth, "score_det": float(sc)})
        i += 1
    cap.release()
    return rows


def pick(rows, n, gap):
    if not rows: return []
    sh = np.array([r["sharp"] for r in rows]); ey = np.array([r["eyes"] for r in rows]); mo = np.array([r["motion"] for r in rows])
    ok = [r for r in rows if r["sharp"] >= np.percentile(sh, 40) and r["eyes"] >= np.percentile(ey, 45) and r["motion"] <= np.percentile(mo, 60) and r["face_h"] > 0.12]
    z = lambda v, a: (v - a.mean()) / (a.std() + 1e-6)
    for r in ok: r["score"] = round(float(z(r["sharp"], sh) + 1.3 * z(r["eyes"], ey) - 0.6 * z(r["motion"], mo)), 3)
    ok.sort(key=lambda r: -r["score"]); chosen = []
    for r in ok:
        if any(abs(r["t"] - c["t"]) < gap for c in chosen): continue
        if any(abs(r["yaw"] - c["yaw"]) < 0.03 and abs(r["mouth"] - c["mouth"]) < 0.03 for c in chosen): continue   # too similar a pose
        chosen.append(r)
        if len(chosen) >= n: break
    return chosen


def save(video, picks, out):
    out.mkdir(parents=True, exist_ok=True); res = []
    for k, r in enumerate(sorted(picks, key=lambda r: r["t"]), 1):
        f = out / f"still_{k:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(r["t"]), "-i", str(video), "-frames:v", "1", "-q:v", "2", str(f)], check=True)
        res.append({"file": f.name, **r})
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--fps", type=float, default=4); ap.add_argument("--min-gap", type=float, default=2.5); ap.add_argument("--vision", action="store_true")
    a = ap.parse_args(); out = Path(a.out)
    rows = scan(a.video, a.fps)
    picks = pick(rows, a.n * (3 if a.vision else 1), a.min_gap)
    res = save(a.video, picks, out)
    if a.vision and res:
        from base64 import b64encode
        sys.path.insert(0, str(Path(os.environ.get("YCS_SCRATCH", "."))))
        try:
            import ycs_internal  # optional helper exposing cron(task, body) for the platform's internal tasks
            imgs = []
            for r in res:
                im = cv2.imread(str(out / r["file"])); im = cv2.resize(im, (384, int(im.shape[0] * 384 / im.shape[1])))
                imgs.append(b64encode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()).decode())
            v = ycs_internal.cron({"task": "aiVision", "images": imgs, "prompt": f"These are {len(imgs)} stills of the same person from a talking video, numbered 1..{len(imgs)} in order. Pick the {a.n} best for social posts: eyes open, sharp, flattering expression, natural pose, and VARIETY between them (different expressions, hands, angles). Reject half-closed eyes, odd mouth shapes, motion blur. JSON {{\"keep\":[numbers], \"why\":{{\"n\":\"reason\"}}}}"})
            keep = set(int(x) for x in (v.get("keep") or []))
            if keep:
                for k, r in enumerate(res, 1):
                    if k not in keep: (out / r["file"]).unlink(missing_ok=True)
                why = v.get("why") or {}
                res = [{**r, "why": why.get(str(k))} for k, r in enumerate(res, 1) if k in keep]
        except Exception as e:
            print("vision check skipped:", e, file=sys.stderr)
    (out / "stills.json").write_text(json.dumps(res, indent=1)); print(json.dumps({"stills": len(res), "scanned": len(rows)}))


if __name__ == "__main__":
    main()
