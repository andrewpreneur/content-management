#!/usr/bin/env python3
"""kit/beats.json + audio/*/lines.json → data.js (window.KIT, window.LINES). --placeholder: fake timings (2.6 words/s) for a look."""
import json, sys, glob
from pathlib import Path
H = Path(__file__).parent; kit = json.loads((H / 'kit/beats.json').read_text())
lines = {}
for f in glob.glob(str(H / 'audio/*/lines.json')): lines.update(json.loads(Path(f).read_text()))
need = [b['key'] for b in kit['beats']] + ['outro']
if '--placeholder' in sys.argv:
    src = {}
    for f in glob.glob(str(H / 'lines/*.json')): src.update(json.loads(Path(f).read_text()))
    for k in need:
        if k in lines: continue
        ws, t, out = src[k].split(), 0.0, []
        for w in ws: out.append([w, round(t, 2), round(t + 0.3, 2)]); t += 1 / 2.6
        lines[k] = {'text': src[k], 'dur': round(t, 2), 'words': out}
miss = [k for k in need if k not in lines]
if miss: sys.exit(f'missing voice lines: {miss[:8]}… ({len(miss)})')
(H / 'data.js').write_text('window.KIT=' + json.dumps(kit) + ';\nwindow.LINES=' + json.dumps({k: lines[k] for k in need}) + ';\n')
print('data.js:', len(need), 'lines,', round(sum(lines[k]['dur'] for k in need) / 60, 1), 'min of speech')
