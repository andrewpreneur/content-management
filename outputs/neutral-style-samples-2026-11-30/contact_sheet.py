import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
keys = sys.argv[1].split(','); out = sys.argv[2]
OLD = 'https://rchfmtgkfnnyzpbmyxrm.supabase.co/storage/v1/object/public/library/style/editing/{}.mp4'
times = [0.1, 2.0, 7.0, 11.0, 16.0]; W, H = 180, 320
def grab(src, t, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'scale={W}:{H}', dst], check=True)
rows = []
for k in keys:
    for label, src in (('old', OLD.format(k)), ('NEW', f'up/{k}.mp4')):
        rows.append((f'{k} {label}', [src, k, label]))
sheet = Image.new('RGB', (110 + W * len(times), H * len(rows)), 'white'); d = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
except Exception: font = None
for r, (lab, (src, k, l)) in enumerate(rows):
    d.text((8, r * H + H // 2 - 10), lab, fill='black', font=font)
    for c, t in enumerate(times):
        grab(src, t, 'g.jpg'); sheet.paste(Image.open('g.jpg'), (110 + c * W, r * H))
sheet.save(out, quality=82); print(out, sheet.size)
