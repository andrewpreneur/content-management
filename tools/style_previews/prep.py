"""Prepare neutral sample frames for the styles-gallery previews. Sources: Mixkit free stock (Mixkit licence), downloaded at
run time and never committed: presenter on chroma 28287, open office 918, skyscraper 40701.
Usage: python3 prep.py SRC_DIR OUT_DIR  (SRC_DIR is filled with the clips if they are missing)
Writes frames at 12 fps, 4 s (48 frames):
  v/plate_###.jpg  540x960  presenter keyed over softly blurred office
  v/person_###.png 540x960  presenter alone (alpha)
  v/bg_###.jpg     540x960  office alone (blurred)
  v/city_###.jpg   540x960  skyscraper b-roll
  h/plate_###.jpg  640x360  landscape plate, h/person_###.png, h/bg_###.jpg (office sharp), h/city_###.jpg
"""
import sys, os, subprocess, urllib.request, numpy as np, cv2
S = sys.argv[1]; OUT = sys.argv[2]
CLIPS = (28287, 918, 40701)
os.makedirs(S, exist_ok=True)
for c in CLIPS:
    if not os.path.exists(f"{S}/{c}.mp4"):
        urllib.request.urlretrieve(f"https://assets.mixkit.co/videos/{c}/{c}-720.mp4", f"{S}/{c}.mp4")
N, FPS = 48, 12
def frames(path, start, n=N, fps=FPS):
    cap = cv2.VideoCapture(path); src = cap.get(cv2.CAP_PROP_FPS)
    out = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round((start + i / fps) * src)))
        ok, f = cap.read(); out.append(f)
    return out
def cover(img, w, h):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih)
    r = cv2.resize(img, (int(iw * s + .5), int(ih * s + .5)), interpolation=cv2.INTER_AREA)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]
def key(f):
    f = f.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    d = g - np.maximum(r, b)
    a = 1 - np.clip((d - 25) / 45, 0, 1)
    a = cv2.GaussianBlur(a, (3, 3), 0)
    g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 4)
    f[..., 1] = g2
    return np.clip(f, 0, 255).astype(np.uint8), a
for d in ("v", "h"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
P = frames(f"{S}/28287.mp4", 2.0); O = frames(f"{S}/918.mp4", 1.0); C = frames(f"{S}/40701.mp4", 1.0)
for i in range(N):
    rgb, a = key(P[i])
    # vertical: crop presenter region x 330..1030 (700 wide), place at bottom, 540 wide
    pr, pa = rgb[:, 330:1030], a[:, 330:1030]
    s = 540 / 700; ph = int(720 * s)
    pr = cv2.resize(pr, (540, ph), interpolation=cv2.INTER_AREA); pa = cv2.resize(pa, (540, ph), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((960, 540, 3), np.uint8); alpha = np.zeros((960, 540), np.float32)
    canvas[960 - ph:] = pr; alpha[960 - ph:] = pa
    bg = cv2.GaussianBlur(cover(O[i], 540, 960), (0, 0), 3)
    bg = cv2.convertScaleAbs(bg, alpha=0.92, beta=-6)
    plate = (canvas * alpha[..., None] + bg * (1 - alpha[..., None])).astype(np.uint8)
    cv2.imwrite(f"{OUT}/v/plate_{i:03d}.jpg", plate, [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(f"{OUT}/v/bg_{i:03d}.jpg", bg, [cv2.IMWRITE_JPEG_QUALITY, 85])
    cv2.imwrite(f"{OUT}/v/person_{i:03d}.png", np.dstack([canvas, (alpha * 255).astype(np.uint8)]))
    cv2.imwrite(f"{OUT}/v/city_{i:03d}.jpg", cover(C[i], 540, 960), [cv2.IMWRITE_JPEG_QUALITY, 85])
    # landscape 640x360: person full height-ish centred
    s2 = 340 / 720; pw2 = int(900 * s2)
    pr2 = cv2.resize(rgb[:, 230:1130], (pw2, 340), interpolation=cv2.INTER_AREA); pa2 = cv2.resize(a[:, 230:1130], (pw2, 340), interpolation=cv2.INTER_AREA)
    c2 = np.zeros((360, 640, 3), np.uint8); a2 = np.zeros((360, 640), np.float32)
    x0 = (640 - pw2) // 2 + 70
    c2[20:, x0:x0 + pw2] = pr2; a2[20:, x0:x0 + pw2] = pa2
    bg2 = cover(O[i], 640, 360)
    bgb = cv2.GaussianBlur(bg2, (0, 0), 2)
    plate2 = (c2 * a2[..., None] + bgb * (1 - a2[..., None])).astype(np.uint8)
    cv2.imwrite(f"{OUT}/h/plate_{i:03d}.jpg", plate2, [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(f"{OUT}/h/bg_{i:03d}.jpg", bg2, [cv2.IMWRITE_JPEG_QUALITY, 85])
    cv2.imwrite(f"{OUT}/h/person_{i:03d}.png", np.dstack([c2, (a2 * 255).astype(np.uint8)]))
    cv2.imwrite(f"{OUT}/h/city_{i:03d}.jpg", cover(C[i], 640, 360), [cv2.IMWRITE_JPEG_QUALITY, 85])
print("ok")
