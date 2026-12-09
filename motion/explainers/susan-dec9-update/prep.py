#!/usr/bin/env python3
"""Kit for the Dec 9 update page from spec.py + the brief's images.
  python3 prep.py ASSETS_DIR     → kit/shots/<name>.jpg (browser chrome cropped, PII blurred), kit/kit.json, lines/a.json, b.json, c.json
1024x768 browser captures lose the top 88 px (tabs + address bar) and are scaled to 1440x900; blur boxes are in KIT pixels.
The voice is two takes (scenes 1-8, 9-15): each take is one ElevenLabs request so sentences keep their neighbours (no rising ends); one key per sentence, so the
best take is picked sentence by sentence.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); import spec
SRC = Path(sys.argv[1]); OUT = HERE / 'kit/shots'; OUT.mkdir(parents=True, exist_ok=True); (HERE / 'lines').mkdir(exist_ok=True)


def uncursor(im, ex, ey, arm=23, soft=False):
    """The capture's crosshair cursor: 1-px dark lines ~21 px each way + a ~10 px red dot at the centre. The centre row/column is
    found near (ex, ey) as the darkest; line pixels are filled from the pixels 3 px either side, the dot row by row from its edges."""
    a = np.asarray(im).astype(np.float32).copy(); L = a.mean(axis=2)
    cy = ey - 3 + int(np.argmin([L[y, ex - arm:ex - 8].sum() + L[y, ex + 8:ex + arm].sum() for y in range(ey - 3, ey + 4)]))
    cx = ex - 3 + int(np.argmin([L[ey - arm:ey - 8, x].sum() + L[ey + 8:ey + arm, x].sum() for x in range(ex - 3, ex + 4)]))
    o = a.copy()
    for d in range(-arm, arm + 1):
        for k in (-1, 0, 1):        # the line itself + a neighbour that is clearly darker than the pixels 3 px away (anti-aliasing)
            y, x = cy + k, cx + d; ref = (o[cy - 3, x] + o[cy + 3, x]) / 2
            if k == 0 or ref.mean() - L[y, x] > 30: a[y, x] = ref
            y, x = cy + d, cx + k; ref = (o[y, cx - 3] + o[y, cx + 3]) / 2
            if k == 0 or ref.mean() - L[y, x] > 30: a[y, x] = ref
    for y in range(cy - 7, cy + 8):
        l, r = a[y, cx - 9].copy(), a[y, cx + 9].copy()
        for n, x in enumerate(range(cx - 8, cx + 9)): a[y, x] = l + (r - l) * (n + 1) / 18
    out = Image.fromarray(a.clip(0, 255).astype('uint8'))
    if soft:                        # on coloured buttons the cursor has a light outline too: soften what's left
        b = (cx - arm - 2, cy - arm - 2, cx + arm + 3, cy + arm + 3); out.paste(out.crop(b).filter(ImageFilter.GaussianBlur(2.5)), b[:2])
    return out

sizes = {}
for name, s in spec.SHOTS.items():
    im = Image.open(SRC / s['src']).convert('RGB')
    if s.get('cursor'): im = uncursor(im, *s['cursor'], soft=s.get('soft', False))
    if im.size == (1024, 768):
        x, y, w, h = s.get('crop', [0, 88, 1024, 640])
        im = im.crop((x, y, x + w, y + h))
        if s.get('destripe'):        # the capture has 1-2 px column stripes: a 3-px horizontal average removes them
            a = np.asarray(im).astype(np.float32); b = a.copy(); b[:, 1:-1] = (a[:, :-2] + a[:, 1:-1] + a[:, 2:]) / 3
            im = Image.fromarray(b.clip(0, 255).astype('uint8'))
        k = 1440 / 1024; im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    elif s.get('scale'):
        im = im.resize((round(im.size[0] * s['scale']), round(im.size[1] * s['scale'])), Image.LANCZOS)
    for x, y, w, h in s.get('blur', []):
        reg = im.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(6)); im.paste(reg, (x, y))
    im.save(OUT / f'{name}.jpg', quality=92); sizes[name] = list(im.size)

(HERE / 'kit/kit.json').write_text(json.dumps({'title': spec.TITLE, 'shots': sizes, 'scenes': spec.SCENES, 'fix': spec.CAPTION_FIX}, indent=1))
ids = [s['id'] for s in spec.SCENES]
import re
def sentences(sc):          # one voice key per sentence, so each sentence can come from the take where its ending falls
    out = {f"{sc['id']}_{n + 1}": x for n, x in enumerate(re.split(r"(?<=[.?!])\s+(?=[A-Z'‘])", sc['vo']))}
    return {k: spec.VOICE_TEXT.get(k, v) for k, v in out.items()}
# three takes (scenes 1-6, 7-12, 13-17), each one ElevenLabs request per seed so sentences keep their neighbours
for n, (a, b) in zip('abc', [(0, 6), (6, 12), (12, 17)]):
    (HERE / f'lines/{n}.json').write_text(json.dumps({k: v for sc in spec.SCENES[a:b] for k, v in sentences(sc).items()}, indent=1))
print(len(sizes), 'shots,', len(ids), 'scenes,', sum(len(s['vo'].split()) for s in spec.SCENES), 'words')
