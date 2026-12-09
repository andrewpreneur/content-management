#!/usr/bin/env python3
"""python3 seedhunt.py KEY "sentence" "previous sentence" "next sentence" audio/<take> [firstSeed=1001]
30 seeds for ONE sentence (neighbours as request context); keeps the first whose ending falls AND whose transcript has every word
(used for s13_4, s13_5, s08_1, s06_2 after the takes left them rising or dropped a word)."""
# Try many seeds for one sentence (with its neighbours as request context) and keep the one whose ending falls most.
import sys, json, tempfile, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
import explainer_tts as T, voice_qa as q
key, text, prev, nxt, outdir = sys.argv[1:6]
o = argparse.Namespace(voice=T.VOICE, model=T.MODEL, speed=1.0, stability=0.85)
best = None
for seed in range(int(sys.argv[6]) if len(sys.argv) > 6 else 1001, (int(sys.argv[6]) if len(sys.argv) > 6 else 1001) + 30):
    audio, al = T.tts(text, o, seed=seed, prev=prev, nxt=nxt)
    tmp = Path(tempfile.mkdtemp()); (tmp / 'l.mp3').write_bytes(audio)
    e = T.split_take(tmp / 'l.mp3', al, [key], [text], tmp, {key})[key]
    r = q.pitch_check(tmp / f'{key}.mp3', q.sentences_from_words(e['words']))['sentences'][-1]
    heard = ' '.join(w[0] for w in q.transcribe(tmp / f'{key}.mp3')).replace('life wave', 'lifewave').replace('Life Wave', 'LifeWave'); err = q.wer(text, heard)[0]
    print(seed, r['rise'], r.get('land'), r['ok'], 'wer', round(err, 3), heard, flush=True)
    if err > 0: continue
    sc = (r['rise'] or 0) + max(0, r.get('land') or 0)
    if r['ok'] and (best is None or sc < best[0]): best = (sc, seed, tmp, e)
    if r['ok'] and (r['rise'] or 0) < 0.05: break
if best:
    out = Path(outdir); (out / f'{key}.mp3').write_bytes((best[2] / f'{key}.mp3').read_bytes())
    L = json.loads((out / 'lines.json').read_text()); L[key] = best[3]; (out / 'lines.json').write_text(json.dumps(L, indent=1)); print('kept seed', best[1])
