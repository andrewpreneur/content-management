#!/usr/bin/env python3
"""kit/kit.json + audio/*/lines.json → data.js (window.KIT, window.LINES). --placeholder: fake timings (2.5 words/s) for a first look.
The voice is one key per sentence (<scene>_<n>); here they're joined back into one line per scene, each sentence placed GAP seconds
after the last one's speech ends. LINES[scene].parts = [[key, offset]] so the mixer puts every clip at its own time."""
import json, sys, glob, re
from pathlib import Path
H = Path(__file__).parent; kit = json.loads((H / 'kit/kit.json').read_text())
GAP = 0.45            # silence between sentences (speech end → next clip start; clips have ~0.06 s pre-roll)
clips = {}
for f in sorted(glob.glob(str(H / 'audio/*/lines.json'))): clips.update(json.loads(Path(f).read_text()))
lines = {}
for s in kit['scenes']:
    keys = sorted([k for k in clips if k.startswith(s['id'] + '_')], key=lambda k: int(k.split('_')[1]))
    if not keys and '--placeholder' in sys.argv:
        t, out = 0.0, []
        for w in s['vo'].split(): out.append([w, round(t, 2), round(t + 0.3, 2)]); t += 0.4 + (0.25 if w[-1] in '.,:?' else 0)
        lines[s['id']] = {'text': s['vo'], 'dur': round(t, 2), 'words': out, 'parts': []}; continue
    if not keys: sys.exit(f'missing voice for {s["id"]}')
    off, words, parts = 0.0, [], []
    for k in keys:
        c = clips[k]; parts.append([k, round(off, 3)])
        ws = [[w, round(a + off, 3), round(b + off, 3)] for w, a, b in c['words']]
        want = s['vo'].split()                    # captions keep the script's punctuation (e.g. "go up?" voiced as "go up.")
        if ws and len(words) + len(ws) <= len(want) and re.sub(r'\W', '', want[len(words) + len(ws) - 1]) == re.sub(r'\W', '', ws[-1][0]):
            ws[-1][0] = want[len(words) + len(ws) - 1]
        words += ws
        off += c['dur'] + GAP
    joined = ' '.join(clips[k]['text'] for k in keys)
    if re.sub(r'\W', '', joined) != re.sub(r'\W', '', s['vo'] if s['vo'].rstrip()[-1] in '.?!' else s['vo'] + '.'):
        sys.exit(f'{s["id"]}: voiced text differs from spec')
    lines[s['id']] = {'text': s['vo'], 'dur': round(off - GAP, 3), 'words': words, 'parts': parts}
(H / 'data.js').write_text('window.KIT=' + json.dumps(kit) + ';\nwindow.LINES=' + json.dumps(lines) + ';\n')
print('data.js:', len(lines), 'scenes,', round(sum(v['dur'] for v in lines.values()), 1), 's of speech')
