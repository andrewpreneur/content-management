"""plan.json → /dev/shm/pod2/m/base.mp4 (3840x2160, silent): each bite cropped on its speaker from the 4K source with a slow
push-in (and a punch at slam words), dark cinematic grade; then a blurred wide shot under the title card."""
import json, subprocess, sys
P = json.load(open('plan.json')); SRC = '/dev/shm/pod2/pod2.mp4'; OUT = '/dev/shm/pod2/m'; G = 0.16
GRADE = "eq=contrast=1.10:saturation=0.82:brightness=-0.03,colorbalance=rs=-0.03:bs=0.04:rh=0.03:bh=-0.02,vignette=PI/4.5,noise=alls=5:allf=t"
segs = []
def enc(i, ss, dur, vf):
    out = f'{OUT}/seg{i:02d}.mp4'
    import os
    if os.path.exists(out) and '--redo' not in sys.argv: segs.append(out); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-an', '-vf', vf, '-r', '30',
                    '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
    segs.append(out)
for i, b in enumerate(P['bites']):
    dur = b['dur'] + G
    fx, fy, fh = b['face']
    cw = 1920 if b['frame'] == 'tight' else 2700; ch = round(cw * 9 / 16)
    px = 0.40 if b['who'] == 'A' else 0.60; py = 0.40 if b['frame'] == 'tight' else 0.36
    x = min(max(0, fx - px * cw), 3840 - cw); y = min(max(0, fy - py * ch), 2160 - ch)
    # where the face sits inside the crop (keeps it still while the picture pushes in)
    ax = (fx - x) / cw; ay = (fy - y) / ch
    punch = ''
    if b.get('slam_at'):
        ts = next(s for w, s, e in b['words'] if w.lower().startswith(b['slam_at'])) - b['at']
        punch = f'+0.07*gte(t,{ts:.2f})'
    k = f'(1+0.045*t/{dur:.2f}{punch})'
    vf = (f"crop={cw}:{ch}:{x:.0f}:{y:.0f},scale=w='trunc(3840*{k}/2)*2':h='trunc(2160*{k}/2)*2':eval=frame,"
          f"crop=3840:2160:x='(iw-3840)*{ax:.3f}':y='(ih-2160)*{ay:.3f}',{GRADE}")
    enc(i, b['src'][0], dur, vf); print('bite', i, b['who'], b['frame'], f'{dur:.2f}s', flush=True)
# title card: the two of them, wide, slowly pushing in and going soft
tdur = P['total'] - (P['end'] + G)
enc(99, 14.0, tdur, f"scale=w='trunc(3840*(1+0.05*t/{tdur:.2f})/2)*2':h=-2:eval=frame,crop=3840:2160,gblur=sigma=9:steps=2,{GRADE}")
open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/base.mp4'], check=True)
print('base ->', f'{OUT}/base.mp4')
