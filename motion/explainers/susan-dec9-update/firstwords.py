#!/usr/bin/env python3
"""Clip check before the render: every sentence clip (audio/*/<key>.mp3, later takes win as in mix.sh) is transcribed on its own;
its first word must be heard and its WER (canon of qa.py) is printed. ElevenLabs sometimes drops a sentence's first word.
  python3 firstwords.py            → qa/firstwords.json, prints the misses (re-voice those with seedhunt.py)"""
import json, glob, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[2] / 'tools'))
import voice_qa as q
src = open(H / 'qa.py').read(); ns = {'re': re}; exec(src[src.index('NUMS = ['):src.index('words = q.transcribe')], ns); canon = ns['canon']
L = {}
for f in sorted(glob.glob(str(H / 'audio/*/lines.json'))):
    d = os.path.dirname(f)
    for k, v in json.loads(Path(f).read_text()).items(): L[k] = (v, f'{d}/{k}.mp3')
out, bad = {}, []
for k in sorted(L, key=lambda k: (k.split('_')[0], int(k.split('_')[1]))):
    v, mp3 = L[k]
    heard = ' '.join(w[0] for w in q.transcribe(mp3))
    ref, hyp = canon(v['text']).split(), canon(heard).split()
    e = q.wer(' '.join(ref), ' '.join(hyp))[0] if ref else 0
    first_ok = bool(hyp) and hyp[0] == ref[0]   # canon strips punctuation
    out[k] = {'text': v['text'], 'heard': heard, 'wer': round(e, 3), 'first_ok': first_ok}
    if not first_ok or e > 0: bad.append(k); print(k, 'FIRST' if not first_ok else '', round(e, 3), '|', v['text'], '|', heard, flush=True)
(H / 'qa').mkdir(exist_ok=True); (H / 'qa/firstwords.json').write_text(json.dumps(out, indent=1))
print(len(out), 'clips;', sum(1 for x in out.values() if x['first_ok']), 'first words heard;', len(bad), 'to look at:', bad)
