#!/usr/bin/env python3
"""LinkedIn post image (Dec 1, Andrew: "just a photo added to the approval card"): 1080x1350, the post's hook line big on white,
a flattering photo of the person (tools/flattery.py stills, cropped clear of burned-in captions) at the bottom, name line, one
accent bar. python3 tools/linkedin_image.py --text "hook" --photo still.jpg --out out.jpg [--crop x0,y0,x1,y1] [--name "..."]"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
F = Path(__file__).resolve().parent / 'fonts'
W, H = 1080, 1350
INK, ACCENT = (17, 17, 17), (255, 214, 10)

def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--text', required=True); ap.add_argument('--photo', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--crop', default='0.22,0.0,0.62,0.80'); ap.add_argument('--name', default='Andrew George · Andrewpreneurship')
    a = ap.parse_args()
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    # headline: largest size (≤ 4 lines) that fits
    for size in (92, 84, 76, 68, 60, 54):
        f = ImageFont.truetype(str(F / 'InterDisplay-Bold.ttf'), size); lines = wrap(d, a.text, f, W - 160)
        if len(lines) <= 4: break
    lines = lines[:4]; y = 110
    d.rectangle((80, y, 80 + 120, y + 14), fill=ACCENT); y += 60
    for ln in lines: d.text((80, y), ln, font=f, fill=INK); y += int(size * 1.12)
    # photo: crop clear of captions/overlays, fill the bottom part
    p = Image.open(a.photo).convert('RGB'); x0, y0, x1, y1 = [float(v) for v in a.crop.split(',')]
    p = p.crop((int(p.width * x0), int(p.height * y0), int(p.width * x1), int(p.height * y1)))
    top = max(y + 50, 640); ph = H - top - 120
    p = ImageOps.fit(p, (W - 160, ph), centering=(0.5, 0.3))
    m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width, p.height), radius=28, fill=255)
    im.paste(p, (80, top), m)
    d.text((80, H - 90), a.name, font=ImageFont.truetype(str(F / 'InterDisplay-SemiBold.ttf'), 34), fill=(90, 90, 90))
    im.save(a.out, quality=92)

if __name__ == '__main__':
    main()
