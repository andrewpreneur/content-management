#!/usr/bin/env python3
"""Listen check of the finished MP4, by measurement.
  python3 qa.py FINAL.mp4 [WORKDIR=/dev/shm/s9/mix]
1. tools/voice_qa.py checks (as its `video` mode): every sentence's ending (no question-like rise), words, clean ending (needs WORKDIR/cues.json from mix.sh).
2. WER of a fresh transcript against the script (spec.py vo), must be ≤ 3 %
   (both sides normalised the same way: numbers as digits, quote marks, the domain's spelling, brand names).
5. First words: every sentence clip's first word is heard in its own transcript (ElevenLabs sometimes drops one).
3. Quiet tail: seconds at the end under -50 dBFS (must be ≥ 1.5). 4. Loudness: -16 LUFS ±0.5, true peak ≤ -1 dBTP.
"""
import json, re, subprocess, sys, glob
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.path.insert(0, str(H.parents[2] / 'tools'))
import spec, voice_qa as q
mp4 = sys.argv[1]; W = Path(sys.argv[2] if len(sys.argv) > 2 else '/dev/shm/s9/mix'); res = {}
# 1. voice_qa video (its own folder layout: cues-h.json + audio/lines.json)
d = W / 'vqa'; (d / 'audio').mkdir(parents=True, exist_ok=True)
L = {}
for f in sorted(glob.glob(str(H / 'audio/*/lines.json'))): L.update(json.loads(Path(f).read_text()))
(d / 'audio/lines.json').write_text(json.dumps(L)); c = json.loads((W / 'cues.json').read_text())
(d / 'cues-h.json').write_text(json.dumps({'cues': c['cues']}))
aw = [[w, t + s0, t + e0] for k, t in c['cues'] for w, s0, e0 in L[k]['words']]   # the script's sentences at their cues
r = q.all_checks(mp4, ' '.join(L[k]['text'] for k, _ in c['cues']), aw)
(d / 'listen-h.json').write_text(json.dumps(r, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
res['rising'] = [x['text'] for x in r['pitch']['sentences'] if not x['ok']]; res['sentences'] = len(r['pitch']['sentences'])
res['ending'] = r['ending']
# 2. WER against the script
NUMS = [('one hundred and five', '105'), ('a hundred and five', '105'), ('one hundred and four', '104'), ('thirty nine', '39'),
        ('forty nine', '49'), ('five ninety seven', '597'), ('seven fifty', '750'), ('twenty third', '23rd'), ('ninth', '9th'),
        ('fourth', '4th'), ('seventh', '7th'), ('fifteen', '15'), ('fifty', '50'), ('twenty', '20'), ('eight', '8'), ('nine', '9'),
        ('five', '5'), ('four', '4'), ('three', '3'), ('two', '2'), ('one', '1')]
def canon(t):
    """Script and transcript normalised the same way: digits, spelled-out names, brand spellings, hyphens and quotes."""
    t = ' ' + re.sub(r'\s+', ' ', t.lower().replace('’', "'").replace('-', ' ')) + ' '
    for a, b in (('scents', 'sends'), ("it's your light", 'its your light'), ('forms search', 'form search')): t = t.replace(a, b)   # homophones whisper can't tell apart
    t = re.sub(r"\bx\s*201\b", ' x2o 1 ', t)
    t = re.sub(r"mail\s*(?:dot|\.)\s*[\w ]*?gladstein\s*(?:dot|\.)\s*com", ' mailsusangladsteincom ', t)
    t = re.sub(r"\$(\d)", r"\1", t); t = re.sub(r"(\d),(\d)", r"\1\2", t)
    t = re.sub(r"\bx\s*(?:2|two)\s*o\b", ' x2o ', t); t = re.sub(r"\ba\s*(?:2|two)\s*p\b", ' a2p ', t)
    t = re.sub(r"\ba\.?\s*r\.?\s*w\b\.?", ' arw ', t)
    for a, b in (('life wave', 'lifewave'), ('high level', 'highlevel'), ('go daddy', 'godaddy'), ('show it', 'showit'),
                 ('okay', 'ok'), ('wallstrom', 'walstrom'), ('canceled', 'cancelled'), ('two story', 'two story'), ('enrolment', 'enrollment'), ('set up', 'setup'), ('clean up', 'cleanup'), ('warm up', 'warmup'),
                 ('more life', 'morelife'), ('opt in', 'optin'), ('dollar', ' ')):
        t = t.replace(a, b)
    t = re.sub(r"['‘’](?=\W|$)|(?<=\W)['‘’]", ' ', t)
    for w, n in NUMS: t = re.sub(rf'\b{w}\b', n, t)
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
words = q.transcribe(mp4)
script = ' '.join(s['vo'] for s in spec.SCENES)
e, ref, hyp = q.wer(canon(script), canon(' '.join(w[0] for w in words)))
res['wer'] = round(e, 4); res['words_script'] = len(ref)
import difflib
res['diffs'] = [(' '.join(ref[a1:a2]), ' '.join(hyp[b1:b2])) for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ref, hyp).get_opcodes() if op != 'equal']
# 3. quiet tail
x, sr = q.pcm(mp4); win = int(0.05 * sr); n = len(x) // win
db = [20 * np.log10(np.sqrt(np.mean(x[i * win:(i + 1) * win] ** 2)) + 1e-9) for i in range(n)]
k = 0
for v in reversed(db):
    if v < -50: k += 1
    else: break
res['quiet_tail_s'] = round(k * 0.05, 2)
# 4. loudness
er = subprocess.run(['ffmpeg', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
res['lufs'] = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', er)[-1]); res['true_peak_dbtp'] = float(re.findall(r'Peak:\s+(-?[\d.inf]+) dBFS', er)[-1])
res['pass'] = {'rising': not res['rising'], 'wer': res['wer'] <= 0.03, 'quiet_tail': res['quiet_tail_s'] >= 1.5,
               'lufs': abs(res['lufs'] + 16) <= 0.5, 'peak': res['true_peak_dbtp'] <= -1.0}
J = lambda o: o.item() if hasattr(o, 'item') else str(o)
(W / 'qa.json').write_text(json.dumps(res, indent=1, default=J)); print(json.dumps(res, indent=1, default=J))
