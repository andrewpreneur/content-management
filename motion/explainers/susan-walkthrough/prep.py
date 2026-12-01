#!/usr/bin/env python3
"""Build the kit for the walkthrough page from spec.py + the kit's screenshots.
  python3 prep.py SHOTS_DIR            → kit/shots/*.jpg (1440x900, chrome cropped, PII blurred), kit/beats.json, lines/cNN.json
Every screenshot becomes 1440x900: 1440x900 shots as they are; 1024x768 browser captures lose the browser bar (top 88 px) and are
scaled x1.40625 (the bottom ~40 px, the chat bubble, falls off). Boxes follow the same transform.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent)); import spec

HERE = Path(__file__).parent; SRC = Path(sys.argv[1])
(HERE / 'kit/shots').mkdir(parents=True, exist_ok=True); (HERE / 'lines').mkdir(exist_ok=True)
W, H = 1440, 900


done = {}
def shot(name):
    if name in done: return done[name]
    im0 = Image.open(SRC / name).convert('RGB')
    for b in spec.BLUR.get(name, []):       # blur in original pixels first
        x, y, w, h = b; reg = im0.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(7)); im0.paste(reg, (x, y))
    im, tf = geom_from(im0, name)
    out = name.rsplit('.', 1)[0] + '.jpg'; im.save(HERE / 'kit/shots' / out, quality=93)
    done[name] = (out, tf); return done[name]


def geom_from(im, name):
    if im.size == (W, H): return im, (lambda b: b)
    k = W / 1024
    return (im.crop((0, 88, 1024, 88 + 640)).resize((W, H), Image.LANCZOS),
            (lambda b: [round(b[0] * k), round((b[1] - 88) * k), round(b[2] * k), round(b[3] * k)]))


beats, chapters = [], []
for ci, (title, rows) in enumerate(spec.CHAPTERS, 1):
    lines = {}
    chapters.append({'n': ci, 'title': title, 'keys': [r[0] for r in rows]})
    for r in rows:
        key, text, name, box = r[:4]; extra = r[4] if len(r) > 4 else {}
        lines[key] = text
        b = {'key': key, 'chapter': ci, **extra}
        if name:
            f, tf = shot(name); b['shot'] = f
            if box: b['target'] = tf(box)
            if 'drag' in extra: b['drag'] = tf([extra['drag'][0], extra['drag'][1], 0, 0])[:2]
        beats.append(b)
    (HERE / f'lines/c{ci:02d}.json').write_text(json.dumps(lines, indent=1))
(HERE / 'lines/outro.json').write_text(json.dumps({'outro': spec.OUTRO_LINE}))
meta = {'title': spec.TITLE, 'kicker': spec.KICKER, 'lower': spec.LOWER, 'outro': spec.OUTRO}
(HERE / 'kit/beats.json').write_text(json.dumps({'meta': meta, 'chapters': chapters, 'beats': beats}, indent=1))
print(len(beats), 'beats,', len(chapters), 'chapters,', len(done), 'shots')
