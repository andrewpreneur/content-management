"""Where each speaker's face is during their bite (4K pixels): YuNet on 3 frames per bite, leftmost face = Andrew, rightmost = Blake."""
import json, subprocess, numpy as np, cv2
from pathlib import Path
SRC = '/dev/shm/pod2/pod2.mp4'; m = Path.home() / '.cache/ycs/yunet.onnx'
if not m.exists(): subprocess.run(['curl', '-sSL', '-m', '60', '-o', str(m), 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'], check=True)
det = cv2.FaceDetectorYN.create(str(m), '', (1920, 1080), 0.6)
B = json.load(open('bites.json'))
for b in B:
    pts = []
    for k in (0.2, 0.5, 0.8):
        t = b['t0'] + (b['t1'] - b['t0']) * k
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        img = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)
        _, d = det.detect(img)
        if d is None: continue
        fs = sorted([(x + w / 2, y + h / 2, h) for x, y, w, h in [r[:4] for r in d] if h > 40], key=lambda f: f[0])
        if not fs: continue
        f = fs[0] if b['who'] == 'A' else fs[-1]
        if (b['who'] == 'A') == (f[0] < 960): pts.append(f)
    if pts:
        a = np.median(np.array(pts), axis=0); b['face'] = [round(a[0] * 2), round(a[1] * 2), round(a[2] * 2)]
    print(b['who'], b['t0'], b.get('face'))
json.dump(B, open('bites.json', 'w'), indent=1)
