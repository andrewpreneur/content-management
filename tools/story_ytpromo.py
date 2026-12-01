#!/usr/bin/env python3
"""YouTube promo story (2 frames, 1080x1920) for a new long-form video — the same template as the app's Stories page
(src/lib/storyRender.ts "cover" + "thumb"), drawn with PIL so it can run without a browser.

  python3 tools/story_ytpromo.py --video-id ID --title "..." --thumb URL --out DIR [--hook "..."] [--color "#4f46e5"]
Writes DIR/story-1.jpg (Andrew, Dec 1): a lifestyle photo behind everything (--photo), the headline at the top in a black box with
white text or a white box with black text (--style), the video's thumbnail in the middle with a white frame and play button, and
room under it for the link sticker.
The link sticker (https://youtu.be/ID) is added by hand when it posts: Instagram doesn't allow link stickers through the API.
"""
import argparse, io, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

FONTS = Path(__file__).resolve().parent / 'fonts'
W, H = 1080, 1920


def font(size, bold=True):
    return ImageFont.truetype(str(FONTS / ('InterDisplay-Bold.ttf' if bold else 'InterDisplay-SemiBold.ttf')), size)


def cover(im, w, h):
    r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))


def wrap(d, text, f, width, max_lines):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    if len(lines) > max_lines: lines = lines[:max_lines]; lines[-1] = lines[-1].rstrip('.,') + '…'
    return lines


def block(d, text, f, x, y, width, max_lines, fill=(255, 255, 255), shadow=False):
    lh = int(f.size * 1.12)
    for ln in wrap(d, text, f, width, max_lines):
        if shadow: d.text((x + 3, y + 5), ln, font=f, fill=(0, 0, 0, 150))
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y


def pill(d, text, x, y, color, ink):
    f = font(40); tw = d.textlength(text, font=f); d.rounded_rectangle((x, y, x + tw + 64, y + 76), radius=38, fill=color); d.text((x + 32, y + 14), text, font=f, fill=ink)


def backdrop(th):
    bg = cover(th, W + 160, H + 160).filter(ImageFilter.GaussianBlur(48)); bg = ImageEnhance.Brightness(bg).enhance(0.55)
    return bg.crop((80, 80, 80 + W, 80 + H)).convert('RGBA')


def headline_box(im, text, y, style):
    """Headline at the top: white text on a black box, or black text on a white box (Andrew, Dec 1)."""
    d = ImageDraw.Draw(im); f = font(78); lines = wrap(d, text, f, W - 240, 3); lh = int(f.size * 1.14)
    bw = int(max(d.textlength(l, font=f) for l in lines)) + 96; bh = lh * len(lines) + 70; x = (W - bw) // 2
    box, ink = ((10, 10, 12, 240), (255, 255, 255)) if style == 'black' else ((255, 255, 255, 245), (10, 10, 12))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).rounded_rectangle((x, y, x + bw, y + bh), radius=26, fill=box)
    im.alpha_composite(layer); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        d.text(((W - d.textlength(l, font=f)) // 2, y + 35 + k * lh), l, font=f, fill=ink)
    return y + bh


def centered_thumb(im, th, y):
    """The thumbnail in the middle: white frame, shadow, play button."""
    tw = 900; thh = int(tw * 9 / 16); x = (W - tw) // 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x - 4, y + 18, x + tw + 4, y + thh + 30), radius=40, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    ImageDraw.Draw(im).rounded_rectangle((x - 10, y - 10, x + tw + 10, y + thh + 10), radius=40, fill=(255, 255, 255, 255))
    m = Image.new('L', (tw, thh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw, thh), radius=32, fill=255)
    im.paste(cover(th, tw, thh), (x, y), m)
    d = ImageDraw.Draw(im); cx, cy = W // 2, y + thh // 2
    d.rounded_rectangle((cx - 70, cy - 50, cx + 70, cy + 50), radius=26, fill=(255, 0, 0, 235))
    d.polygon([(cx - 20, cy - 26), (cx - 20, cy + 26), (cx + 30, cy)], fill=(255, 255, 255))
    return y + thh + 10


def face_box(im):
    """Largest face in the background photo (x0, y0, x1, y1) in story pixels, or None. OpenCV's bundled detector: no download."""
    try:
        import cv2, numpy as np
        g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2GRAY)
        det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        fs = det.detectMultiScale(g, 1.1, 5, minSize=(90, 90))
        if not len(fs): return None
        x, y, w, h = max(fs, key=lambda f: f[2] * f[3]); return (x, y, x + w, y + h)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--video-id', required=True); ap.add_argument('--title', required=True); ap.add_argument('--thumb', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--hook', help='the headline (≤ 10 words, why watch); defaults to the title')
    ap.add_argument('--photo', help='lifestyle photo (path or URL) behind everything; flattering only (tools/flattery)')
    ap.add_argument('--style', choices=['black', 'white'], default='black', help='headline box: black box + white text, or white box + black text')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    get = lambda src: Image.open(io.BytesIO(urllib.request.urlopen(src, timeout=30).read()) if str(src).startswith('http') else src).convert('RGB')
    th = get(a.thumb)
    if a.photo:   # lifestyle photo, slightly darkened so the white frame and headline pop
        im = ImageEnhance.Brightness(cover(get(a.photo), W, H)).enhance(0.82).convert('RGBA')
    else:
        im = backdrop(th)
    # top 250 px stay calm for Instagram's bar; headline, then the thumbnail; the band under it is for the link sticker
    # never cover the person's face: if the thumbnail would sit on it, it goes under the face (or the face goes above the headline)
    fb = face_box(im) if a.photo else None
    end_guess = 300 + 300; thh = int(900 * 9 / 16)
    ty = max(end_guess + 70, 640)
    if fb and fb[1] < ty + thh and fb[3] > ty - 40:
        ty = min(int(fb[3]) + 50, H - 380 - thh - 140)
    end = headline_box(im, a.hook or a.title, 300 if not fb or fb[1] > 520 or ty > fb[3] else max(120 + 130, 300), a.style)
    tb = centered_thumb(im, th, max(ty, end + 70))
    d = ImageDraw.Draw(im); f = font(40, False); cap = 'NEW VIDEO · LINK BELOW'
    tw_ = d.textlength(cap, font=f); d.rounded_rectangle(((W - tw_) // 2 - 30, tb + 50, (W + tw_) // 2 + 30, tb + 116), radius=33, fill=(0, 0, 0, 170))
    d.text(((W - tw_) // 2, tb + 62), cap, font=f, fill=(255, 255, 255))
    im.convert('RGB').save(out / 'story-1.jpg', quality=92)
    print(out / 'story-1.jpg', f'link sticker: https://youtu.be/{a.video_id} (add it in the gap under the thumbnail)')


if __name__ == '__main__':
    main()
