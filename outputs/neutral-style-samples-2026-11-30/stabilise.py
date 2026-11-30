"""Build the neutral source: Mixkit #2948 (1080p) -> track the right speaker's face (template match), smooth,
lock it at (1715,360) with a 1.15 zoom, then play forward-back-forward to 522 frames (21.77 s @ 23.976).
  python3 stabilise.py 2948-1080.mp4 /home/user/work/neutral/src.mp4"""
import sys, subprocess, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
def track(cx, cy, w, h):
    pos = [(cx, cy)]; tpl = G[0][cy - h // 2:cy + h // 2, cx - w // 2:cx + w // 2]
    for i in range(1, len(G)):
        px, py = pos[-1]; R = 60
        x0, y0 = max(0, px - w // 2 - R), max(0, py - h // 2 - R); x1, y1 = min(1920, px + w // 2 + R), min(1080, py + h // 2 + R)
        _, _, _, ml = cv2.minMaxLoc(cv2.matchTemplate(G[i][y0:y1, x0:x1], tpl, cv2.TM_CCOEFF_NORMED))
        nx, ny = x0 + ml[0] + w // 2, y0 + ml[1] + h // 2; pos.append((nx, ny))
        if i % 6 == 0:
            t = G[i][max(0, ny - h // 2):max(0, ny - h // 2) + h, max(0, nx - w // 2):max(0, nx - w // 2) + w]
            if t.shape == tpl.shape: tpl = t
    return pos
P = np.array(track(1720, 360, 200, 240), float); k = 21
pad = np.pad(P, ((k // 2, k // 2), (0, 0)), mode='edge'); S = np.stack([np.convolve(pad[:, i], np.ones(k) / k, 'valid') for i in range(2)], 1)
z, q = 1.15, (1715, 360); OUT = []
for i, f in enumerate(F):
    px, py = min(max(S[i][0], 1500), 1736), S[i][1]
    OUT.append(cv2.warpAffine(f, np.array([[z, 0, q[0] - z * px], [0, z, q[1] - z * py]]), (1920, 1080), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
n = len(OUT); seq = list(range(n)) + list(range(n - 2, 0, -1))
while len(seq) < 522: seq.append(seq[len(seq) - (2 * n - 2)])
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24000/1001', '-i', '-',
                      '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for j in seq: p.stdin.write(OUT[j].tobytes())
p.stdin.close(); p.wait()
