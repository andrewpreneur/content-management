#!/usr/bin/env python3
"""House carousel styles (docs/carousel-styles) rendered from a job, 1080x1350, crisp text (TrueType at full size, no
upscaling, no text removal). Photos must be clean stills (tools/frame_picker.py), never frames with burned-in text.

  python3 tools/carousel_styles.py --job job.json --out DIR [--only split-screen,magazine-cover]
job.json = {
  "brand": {"name": "LEAD GETTER", "accent": "#F6E7A6", "ink": "#1C1816", "paper": "#F6F1E8",
            "sans": "InterDisplay-SemiBold.ttf", "sans_bold": "InterDisplay-Bold.ttf", "serif": "InstrumentSerif-Regular.ttf",
            "serif_italic": "InstrumentSerif-Italic.ttf", "condensed": "BarlowCondensed-SemiBold.ttf"},
  "photos": ["stills/still_01.jpg", ...],
  "lines": ["Worship the gifter,\\nnot the gift.", ...],          # one per slide (minimal-text, text-on-photo, magazine)
  "pairs": [["top line", "bottom line"], ...],                     # split-screen: one per slide
  "versus": [["It's mine", "It's a gift"], ...],                   # this-vs-that (first = cover "A vs B")
  "thumb": [["WORSHIP THE GIFTER,", "NOT THE GIFT"], ...],         # youtube-thumbnail headlines (line 2 in accent)
  "ask": "save this for the days you need it"
}
Writes DIR/<style>-NN.jpg and DIR/carousels.json [{style, files}]. Compare every result with refs in docs/carousel-styles/refs
before shipping (tools/carousel_compare.py makes the side-by-side sheet).
"""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

TOOLS = Path(__file__).resolve().parent; FONTS = TOOLS / "fonts"; sys.path.insert(0, str(TOOLS))
W, H = 1080, 1350


def F(name, size): return ImageFont.truetype(str(FONTS / name), size)
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def draw_lines(d, text, font, cx, y, fill, spacing=12, shadow=0, anchor="center"):
    for i, line in enumerate(text.split("\n")):
        w = d.textlength(line, font=font); x = cx - w / 2 if anchor == "center" else cx
        yy = y + i * (font.size + spacing)
        if shadow:
            for r in range(shadow, 0, -1): d.text((x, yy + r), line, font=font, fill=(0, 0, 0, 40 + 20 * (shadow - r)))
        d.text((x, yy), line, font=font, fill=fill)
    return y + len(text.split("\n")) * (font.size + spacing)


def fit_font(d, text, name, size, max_w):
    while size > 20 and max(d.textlength(l, font=F(name, size)) for l in text.split("\n")) > max_w: size -= 2
    return F(name, size)


def photo(p, w=W, h=H, focus=(0.5, 0.35)):
    return ImageOps.fit(Image.open(p).convert("RGB"), (w, h), method=Image.LANCZOS, centering=focus)


def gradient(h, start, end_alpha=235, top=False):
    g = Image.new("L", (1, h))
    for y in range(h):
        v = (y - start) / max(1, h - start) if not top else (start - y) / max(1, start)
        g.putpixel((0, y), int(end_alpha * max(0.0, min(1.0, v)) ** 1.3))
    return g.resize((W, h))


_FACES = {}
def face_box(path, w=W, h=H):
    """Face box of a photo after the same ImageOps.fit crop (frame_map), cached; None if no face."""
    if path in _FACES: return _FACES[path]
    try:
        import frame_map
        im = photo(path, w, h); tmp = Path("/tmp") / f"_cs_{abs(hash(path))}.jpg"; im.save(tmp)
        fm = frame_map.analyze(str(tmp), preset="carousel"); tmp.unlink(missing_ok=True)
        f = fm["frames"][0]["faces"]; _FACES[path] = f[0]["box"] if f else None
    except Exception: _FACES[path] = None
    return _FACES[path]


def text_y(path, block_h, prefer):
    """Top or bottom text band that does not cover the face (falls back to the other side)."""
    fb = face_box(path); top, bot = int(H * 0.08), int(H * 0.92) - block_h
    if prefer == "center": return (H - block_h) // 2 if not fb or fb[1] > H * 0.55 or fb[1] + fb[3] < H * 0.35 else (top if fb[1] > H * 0.4 else bot)
    want = top if prefer == "top" else bot
    if fb and not (want + block_h < fb[1] - 20 or want > fb[1] + fb[3] + 20): want = bot if want == top else top
    return want


def minimal_text(job, out):
    b = job["brand"]; files = []
    for i, t in enumerate(job["lines"], 1):
        im = Image.new("RGB", (W, H), rgb(b["paper"])); d = ImageDraw.Draw(im)
        f = fit_font(d, t, b["serif"], 92, W - 200); n = len(t.split("\n"))
        draw_lines(d, t, f, W / 2, H / 2 - n * (f.size + 14) / 2, rgb(b["ink"]), 14)
        sm = F(b["sans"], 28)
        if i == len(job["lines"]) and job.get("ask"): draw_lines(d, job["ask"], sm, W / 2, H - 150, (120, 112, 104))
        else: d.text((W - 96, H - 84), f"{i}/{len(job['lines'])}", font=sm, fill=(150, 142, 134))
        files.append(save(im, out, "minimal-text", i))
    return files


def text_on_photo(job, out):
    b = job["brand"]; files = []; ph = job["photos"]; lay = job.get("layout", "top"); box = job.get("box")
    for i, t in enumerate(job["lines"], 1):
        p = ph[(i - 1) % len(ph)]; im = photo(p).convert("RGBA"); d = ImageDraw.Draw(im)
        f = fit_font(d, t, b["sans"], 58, W - 200); n = len(t.split("\n")); bh = n * (f.size + 10) + (60 if box else 0)
        y = text_y(p, bh, lay)
        if box:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            tw = max(d.textlength(l, font=f) for l in t.split("\n"))
            od.rectangle([W / 2 - tw / 2 - 36, y, W / 2 + tw / 2 + 36, y + bh], fill=rgb(box) + (255,))
            ov = ov.rotate(-2.5, resample=Image.BICUBIC, center=(W / 2, y + bh / 2)); im.alpha_composite(ov)
            draw_lines(ImageDraw.Draw(im), t, f, W / 2, y + 30, rgb(b["ink"]), 10)
        else:
            g = gradient(H, int(H * 0.42), 120, top=True) if y < H / 2 else gradient(H, int(H * 0.55), 170)
            im.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), (0, 0, 0)).split(), g)))
            draw_lines(ImageDraw.Draw(im), t, f, W / 2, y, (255, 255, 255), 10, shadow=4)
        files.append(save(im, out, "text-on-photo", i))
    return files


def split_screen(job, out):
    b = job["brand"]; files = []; ph = job["photos"]; f = F(b["sans"], 40)
    for i, (top, bot) in enumerate(job["pairs"], 1):
        im = Image.new("RGBA", (W, H))
        for k, (line, p) in enumerate(((top, ph[(2 * i - 2) % len(ph)]), (bot, ph[(2 * i - 1) % len(ph)]))):
            half = photo(p, W, H // 2, (0.5, 0.3)).convert("RGBA"); d = ImageDraw.Draw(half)
            ff = fit_font(d, line, b["sans"], 40, W - 140)
            if job.get("box"):
                tw = max(d.textlength(l, font=ff) for l in line.split("\n")); ty = H // 2 - 130
                d.rectangle([W / 2 - tw / 2 - 28, ty - 14, W / 2 + tw / 2 + 28, ty + ff.size + 22], fill=rgb(job["box"]))
                draw_lines(d, line, ff, W / 2, ty, rgb(b["ink"]), 8)
            else: draw_lines(d, line, ff, W / 2, H // 2 - 110, (255, 255, 255), 8, shadow=4)
            im.alpha_composite(half, (0, k * (H // 2)))
        ImageDraw.Draw(im).rectangle([0, H // 2 - 4, W, H // 2 + 4], fill=rgb(b.get("accent", "#FFFFFF")) if b.get("paper", "#000")[1] in "0123" else rgb(b["paper"]))
        files.append(save(im, out, "split-screen", i))
    return files


def magazine_cover(job, out):
    b = job["brand"]; files = []; ph = job["photos"]
    kick = job.get("kickers") or ["FAITH & BUSINESS", "THE REMINDER", "THE FOUNDATION", "THE QUESTION", "THE PRACTICE"]
    for i, t in enumerate(job["lines"][:5], 1):
        im = photo(ph[(i - 1) % len(ph)], focus=(0.5, 0.25)).convert("RGBA")
        tint = rgb(b["paper"]) if job.get("layout") == "bottom" else (10, 10, 12)
        im.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), tint).split(), gradient(H, int(H * 0.45), 245))))
        d = ImageDraw.Draw(im)
        d.text((72, 64), b["name"], font=F(b["sans_bold"], 34), fill=(255, 255, 255))
        d.line([(72, 112), (W - 72, 112)], fill=(255, 255, 255, 160), width=2)
        light = job.get("layout") == "bottom"
        d.text((72, int(H * 0.66)), kick[(i - 1) % len(kick)], font=F(b["sans_bold"], 28), fill=rgb(b["ink"]) if light else rgb(b["accent"]))
        f = fit_font(d, t, b["serif"], 96, W - 150); y = int(H * 0.66) + 52
        centered = job.get("layout") == "center"
        for line in t.split("\n"):
            x = (W - d.textlength(line, font=f)) / 2 if centered else 68
            d.text((x, y), line, font=f, fill=rgb(b["ink"]) if light else (255, 255, 255)); y += f.size + 6
        files.append(save(im, out, "magazine-cover", i))
    return files


def youtube_thumbnail(job, out):
    b = job["brand"]; files = []; ph = job["photos"]
    for i, (l1, l2) in enumerate(job["thumb"], 1):
        im = photo(ph[(i - 1) % len(ph)], focus=(0.5, 0.2)).convert("RGBA")
        im.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), (0, 0, 0)).split(), gradient(H, int(H * 0.40), 240))))
        d = ImageDraw.Draw(im); f1 = fit_font(d, l1, b["condensed"], 128, W - 110); f2 = fit_font(d, l2, b["condensed"], 128, W - 110)
        y = text_y(ph[(i - 1) % len(ph)], f1.size + f2.size + 10, "bottom"); draw_lines(d, l1, f1, W / 2, y, (255, 255, 255), 0); l2c = rgb(b["paper"]) if job.get("box") else rgb(b["accent"])
        if job.get("layout") == "center": l2c = (255, 255, 255)
        draw_lines(d, l2, f2, W / 2, y + f1.size + 4, l2c, 0)
        if i == 1:
            d.line([(W / 2 - 130, H - 112), (W / 2 + 130, H - 112)], fill=(255, 255, 255), width=2)
            draw_lines(d, "SWIPE FOR MORE", F(b["sans"], 30), W / 2, H - 96, (235, 235, 235))
        files.append(save(im, out, "youtube-thumbnail", i))
    return files


def this_vs_that(job, out):
    b = job["brand"]; files = []; ink = rgb(b["ink"]); red = rgb(b.get("accent2", "#9A6B43")) if b["paper"].upper() != "#0B0B0B" else (255, 255, 255)
    for i, (a, c) in enumerate(job["versus"], 1):
        im = Image.new("RGB", (W, H), rgb(b["paper"])); d = ImageDraw.Draw(im)
        if i == 1:
            fa = fit_font(d, a.upper(), b["condensed"], 190, W - 110)
            draw_lines(d, a.upper(), fa, W / 2, 300, ink, 0); draw_lines(d, "vs", F(b["serif_italic"], 150), W / 2, 300 + fa.size + 40, red)
            draw_lines(d, c.upper(), fit_font(d, c.upper(), b["condensed"], 190, W - 110), W / 2, 300 + fa.size + 230, red, 0)
        else:
            fa = fit_font(d, a.upper(), b["condensed"], 130, W - 130); y = 380
            draw_lines(d, a.upper(), fa, W / 2, y, (150, 140, 130), 0)
            tw = d.textlength(a.upper(), font=fa); d.line([(W / 2 - tw / 2, y + fa.size * 0.55), (W / 2 + tw / 2, y + fa.size * 0.55)], fill=red, width=9)
            draw_lines(d, "↓", F(b["sans"], 96), W / 2, 580, (150, 140, 130))
            draw_lines(d, c.upper(), fit_font(d, c.upper(), b["condensed"], 176, W - 110), W / 2, 730, ink, 0)
        d.text((W - 96, H - 84), f"{i}/{len(job['versus'])}", font=F(b["sans"], 28), fill=(150, 142, 134))
        files.append(save(im, out, "this-vs-that", i))
    return files


VARIANT = ""
def save(im, out, style, i):
    p = out / f"{style}{('-' + VARIANT) if VARIANT else ''}-{i:02d}.jpg"; im.convert("RGB").save(p, quality=94, subsampling=0); return p.name


STYLES = {"minimal-text": minimal_text, "text-on-photo": text_on_photo, "split-screen": split_screen, "magazine-cover": magazine_cover,
          "youtube-thumbnail": youtube_thumbnail, "this-vs-that": this_vs_that}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--job", required=True); ap.add_argument("--out", required=True); ap.add_argument("--only")
    ap.add_argument("--variant", help="name in job['variants']: brand overrides + layout/box, e.g. {'tan': {'paper': '#D8B48F', 'layout': 'bottom', 'box': '#D8B48F'}}")
    a = ap.parse_args(); job = json.loads(Path(a.job).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.variant:
        global VARIANT; VARIANT = a.variant; var = job.get("variants", {}).get(a.variant, {})
        job["brand"] = {**job["brand"], **{k: v for k, v in var.items() if k not in ("layout", "box")}}
        for k in ("layout", "box"):
            if k in var: job[k] = var[k]
    base = Path(a.job).parent; job["photos"] = [str((base / p) if not Path(p).is_absolute() else p) for p in job.get("photos", [])]
    want = a.only.split(",") if a.only else list(STYLES)
    res = [{"style": s, "files": STYLES[s](job, out)} for s in want if s in STYLES]
    (out / f"carousels{('-' + VARIANT) if VARIANT else ''}.json").write_text(json.dumps(res, indent=1)); print(json.dumps({s["style"]: len(s["files"]) for s in res}))


if __name__ == "__main__":
    main()
