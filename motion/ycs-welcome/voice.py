#!/usr/bin/env python3
"""ElevenLabs voice, one clip per line (with-timestamps) -> build/voice.wav + build/timing.js (display words {w,s,e}).
   python3 voice.py [--redo N ...]"""
import base64, json, os, re, subprocess, sys
from pathlib import Path
import requests
HERE = Path(__file__).parent; B = HERE / 'build'; B.mkdir(exist_ok=True)
S = json.load(open(HERE / 'script.json')); V = S['voice']; SR = 44100
redo = {int(x) for x in sys.argv[sys.argv.index('--redo') + 1:]} if '--redo' in sys.argv else set()

def spoken(text):
    out, own = [], []
    for i, w in enumerate(text.split(' ')):
        core = w.rstrip('.,!?;:'); trail = w[len(core):]
        rep = S['say'].get(core)
        parts = (rep + trail).split(' ') if rep else [w]
        for p in parts: out.append(p); own.append(i)
    return ' '.join(out), own

def tts(i, text, prev, nxt):
    mp3, js = B / f'l{i:02d}.mp3', B / f'l{i:02d}.json'
    if mp3.exists() and js.exists() and i not in redo: return json.load(open(js))
    body = {'text': text, 'model_id': V['model'], 'voice_settings': V['settings'], 'previous_text': prev, 'next_text': nxt}
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{V['id']}/with-timestamps?output_format=mp3_44100_128",
                      headers={'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'dummy')}, json=body, timeout=300)
    if r.status_code >= 400: raise SystemExit(f'tts {r.status_code} {r.text[:200]}')
    d = r.json(); mp3.write_bytes(base64.b64decode(d['audio_base64'])); al = d['alignment']; json.dump(al, open(js, 'w')); return al

lines = S['lines']; segs = []; words = []; cur = S['lead']
for i, L in enumerate(lines):
    sp, own = spoken(L['t'])
    al = tts(i, sp, spoken(lines[i - 1]['t'])[0] if i else '', spoken(lines[i + 1]['t'])[0] if i + 1 < len(lines) else '')
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    # spoken word spans from the character alignment
    sw = []; k = 0
    for w in sp.split(' '):
        while k < len(ch) and ch[k] == ' ': k += 1
        s0 = st[k]; k2 = k + len(w) - 1; sw.append((s0, en[min(k2, len(en) - 1)])); k = k2 + 1
    wav = B / f'l{i:02d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(B / f'l{i:02d}.mp3'), '-ar', str(SR), '-ac', '1', str(wav)], check=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(wav)], capture_output=True, text=True).stdout)
    # trim leading silence: first word start
    head = max(0, sw[0][0] - 0.03); tailend = min(dur, sw[-1][1] + 0.12)
    disp = L['t'].split(' ')
    for j, w in enumerate(disp):
        idx = [n for n, o in enumerate(own) if o == j]
        words.append({'w': w, 's': round(cur + sw[idx[0]][0] - head, 3), 'e': round(cur + sw[idx[-1]][1] - head, 3), 'line': i})
    segs.append((wav, cur, head, tailend))
    cur += (tailend - head)
    if i + 1 < len(lines): cur += S['chapterGap'] if lines[i + 1]['ch'] != L['ch'] else S['gap']
total = cur + S['tail']
# assemble voice track
f = []; ins = []
for n, (wav, at, head, te) in enumerate(segs):
    ins += ['-i', str(wav)]; d = int(at * 1000)
    f.append(f'[{n}:a]atrim={head}:{te},asetpts=PTS-STARTPTS,afade=t=out:st={te-head-0.04}:d=0.04,adelay={d}|{d}[a{n}]')
f.append(''.join(f'[a{n}]' for n in range(len(segs))) + f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={total},atrim=0:{total}[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[o]', '-ar', '48000', '-ac', '1', str(B / 'voice.wav')], check=True)
open(B / 'timing.js', 'w').write('window.WORDS=' + json.dumps(words) + ';window.DUR=' + str(round(total, 3)) + ';window.LINES=' + json.dumps([{'s': w['s']} for w in words]) + ';')
json.dump({'words': words, 'dur': total, 'lines': [{'i': i, 's': s[1], 'e': s[1] + s[3] - s[2], 'ch': lines[i]['ch'], 't': lines[i]['t']} for i, s in enumerate(segs)]}, open(B / 'timing.json', 'w'), indent=0)
print('duration', round(total, 2), 'words', len(words))
for i, s in enumerate(segs): print(f'{s[1]:6.2f}  {lines[i]["t"]}')
