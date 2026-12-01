#!/usr/bin/env python3
"""Side-by-side check of made carousels against the style library (docs/carousel-styles/refs): one row per style,
3 references (left) | our slides (right). Look at it before shipping.  python3 tools/carousel_compare.py MADE_DIR OUT.jpg"""
import sys, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
REFS = Path(__file__).resolve().parent.parent / "docs/carousel-styles/refs"
made = Path(sys.argv[1]); styles = sorted({p.name.rsplit("-", 1)[0] for p in made.glob("*-[0-9][0-9].jpg")})
tw, th = 216, 270; rows = []
for s in styles:
    refs = sorted(REFS.glob(f"{s}-*.jpg"))[:3]; ours = sorted(made.glob(f"{s}-[0-9][0-9].jpg"))[:4]
    row = Image.new("RGB", (tw * 7 + 20, th + 30), "white"); d = ImageDraw.Draw(row); d.text((6, 4), f"{s}: library (left) | ours (right)", fill=(0, 0, 0))
    for k, p in enumerate(refs): row.paste(Image.open(p).convert("RGB").resize((tw, th)), (k * tw, 30))
    for k, p in enumerate(ours): row.paste(Image.open(p).convert("RGB").resize((tw, th)), (3 * tw + 20 + k * tw, 30))
    rows.append(row)
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), "white"); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(sys.argv[2], quality=85); print(sys.argv[2], len(rows), "styles")
