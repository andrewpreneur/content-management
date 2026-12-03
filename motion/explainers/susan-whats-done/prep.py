#!/usr/bin/env python3
"""Kit for the "What's done" page from spec.py + the brief's images.
  python3 prep.py ASSETS_DIR     → kit/shots/<name>.jpg (browser chrome cropped, PII blurred), kit/kit.json, lines/a.json + lines/b.json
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

sizes = {}
for name, s in spec.SHOTS.items():
    im = Image.open(SRC / s['src']).convert('RGB')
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
(HERE / 'lines/a.json').write_text(json.dumps({k: v for sc in spec.SCENES[:8] if sc['id'] != 's06' for k, v in sentences(sc).items()}, indent=1))
# s06 re-voiced on its own (take c): its pathway list ended rising in all 6 takes of a, so the list is now its own sentence
(HERE / 'lines/c.json').write_text(json.dumps(sentences(spec.SCENES[5]), indent=1))
# take d: the decisions' middle (s13_3-5) re-voiced together so s13_4 falls (see spec.VOICE_TEXT); it overrides take b's copies
(HERE / 'lines/d.json').write_text(json.dumps({k: v for k, v in sentences(spec.SCENES[12]).items() if k in ('s13_3', 's13_4', 's13_5')}, indent=1))
(HERE / 'lines/b.json').write_text(json.dumps({k: v for sc in spec.SCENES[8:] for k, v in sentences(sc).items()}, indent=1))
print(len(sizes), 'shots,', len(ids), 'scenes,', sum(len(s['vo'].split()) for s in spec.SCENES), 'words')
