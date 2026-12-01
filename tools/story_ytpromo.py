#!/usr/bin/env python3
"""YouTube promo story (2 frames, 1080x1920) for a new long-form video — the same template as the app's Stories page
(src/lib/storyRender.ts "cover" + "thumb"), drawn with PIL so it can run without a browser.

  python3 tools/story_ytpromo.py --video-id ID --title "..." --thumb URL --out DIR [--hook "..."] [--color "#4f46e5"]
Writes DIR/story-1.jpg (NEW VIDEO + hook over the blurred thumbnail) and DIR/story-2.jpg (WATCH NOW + the thumbnail + title).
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


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--video-id', required=True); ap.add_argument('--title', required=True); ap.add_argument('--thumb', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--hook'); ap.add_argument('--color', default='#ffffff'); ap.add_argument('--ink', default='#0b0b0f')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    th = Image.open(io.BytesIO(urllib.request.urlopen(a.thumb, timeout=30).read())).convert('RGB')
    # 1: cover
    im = backdrop(th); d = ImageDraw.Draw(im); pill(d, 'NEW VIDEO', 80, 300, a.color, a.ink)
    end = block(d, a.hook or a.title, font(112), 80, 430, W - 160, 6, shadow=True)
    if a.hook: block(d, a.title, font(52, False), 80, end + 40, W - 160, 4, fill=(255, 255, 255, 215))
    im.convert('RGB').save(out / 'story-1.jpg', quality=92)
    # 2: the thumbnail, big, + WATCH NOW
    im = backdrop(th); d = ImageDraw.Draw(im); tw, thh = W - 120, int((W - 120) * 9 / 16)
    m = Image.new('L', (tw, thh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw, thh), radius=36, fill=255)
    im.paste(cover(th, tw, thh), (60, 560), m); pill(d, 'WATCH NOW', 60, 420, a.color, a.ink)
    block(d, a.title, font(72), 60, 560 + thh + 60, W - 120, 4)
    d.text((60, H - 330), f'youtu.be/{a.video_id}', font=font(40, False), fill=(255, 255, 255, 200))
    im.convert('RGB').save(out / 'story-2.jpg', quality=92)
    print(out / 'story-1.jpg', out / 'story-2.jpg')


if __name__ == '__main__':
    main()
