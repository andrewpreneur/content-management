#!/usr/bin/env bash
# Voice clips at the page's cues + soft acoustic bed (Mixkit #797 "Forever in My Heart", Mixkit Stock Music Free License, downloaded
# at run time, never committed). Measured gain, NOT loudnorm (loudnorm in a closing graph cut the last ~3 s in v1).
#   ./mix.sh SILENT.mp4 OUT.mp4 [WORKDIR=/dev/shm/s9/mix]
# Pass 1: voice stem → gain to -16 LUFS; bed at -30 LUFS (Dec 9: -30 + deeper duck, the -29 bed read as rising ends), ducked under the voice, fades out under the close so the last 1.8 s are silent.
# Pass 2: gain to -16.0 LUFS + peak limiter at -3.1 dBFS, encode, measure the MP4, correct the gain (AAC shifts it a little).
set -e; cd "$(dirname "$0")"; SIL=$1; OUT=$2; W=${3:-/dev/shm/s9/mix}; mkdir -p "$W"
[ -s "$W/797.mp3" ] || curl -s -m 120 -o "$W/797.mp3" https://assets.mixkit.co/music/797/797.mp3
NODE_PATH=$(npm root -g) node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index.html');const r=await p.evaluate(()=>({cues:window.CUES,dur:window.VIDEO.duration,scenes:window.SCENE_TIMES}));
require('fs').writeFileSync('$W/cues.json',JSON.stringify(r));await b.close();})()"
python3 - "$SIL" "$OUT" "$W" <<'PY'
import json, re, subprocess, sys, glob, os
sil, out, W = sys.argv[1:4]; c = json.load(open(f'{W}/cues.json')); dur = c['dur']
where = {os.path.basename(f)[:-4]: f for f in sorted(glob.glob('audio/*/*.mp3'))}   # sorted: later takes (c, d) replace a/b
run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def lufs(p):
    e = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.inf]+) dBFS', e)[-1])
parts = []
for j in range(0, len(c['cues']), 20):
    cues = c['cues'][j:j + 20]; ins, fl = [], []
    for i, (k, t) in enumerate(cues): ins += ['-i', where[k]]; ms = int(round(t * 1000)); fl.append(f'[{i}:a]aresample=48000,adelay={ms}|{ms}[v{i}]')
    p = f'{W}/vpart{j:03d}.wav'
    run(*ins, '-filter_complex', ';'.join(fl) + ';' + ''.join(f'[v{i}]' for i in range(len(cues))) + f'amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{dur}[a]', '-map', '[a]', '-ar', '48000', p); parts.append(p)
ins = sum((['-i', p] for p in parts), [])
run(*ins, '-filter_complex', ''.join(f'[{i}:a]' for i in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0[a]', '-map', '[a]', f'{W}/voice.wav')
vI, _ = lufs(f'{W}/voice.wav')
# bed: the track, then twice more from 0:03, 3 s cross-fades (148 s track, ~300 s video); gentle compressor tames its one loud hit
run('-i', f'{W}/797.mp3', '-filter_complex',
    '[0:a]atrim=0:141,asetpts=N/SR/TB[a];[0:a]atrim=3:141,asetpts=N/SR/TB[b];[0:a]atrim=3,asetpts=N/SR/TB[c];'
    '[a][b]acrossfade=d=3[ab];[ab][c]acrossfade=d=3,aresample=48000,acompressor=threshold=-22dB:ratio=3:attack=20:release=400[m]',
    '-map', '[m]', f'{W}/bed_raw.wav')
bI, _ = lufs(f'{W}/bed_raw.wav')
last_vo = max(t for _, t in c['cues']); end_voice = None
# end of speech = last clip start + its length
L = {}
for f in sorted(glob.glob('audio/*/lines.json')): L.update(json.load(open(f)))
k_last = max(c['cues'], key=lambda x: x[1]); end_voice = k_last[1] + L[k_last[0]]['dur']
fo0 = end_voice + 0.6; fo_d = max(1.2, dur - 1.8 - fo0)
# the bed loses its low body (high-pass 260 Hz, where the voice's pitch lives) and ducks ~10 dB under the voice: guitar notes under a sentence's last word read as a rising voice in the listen check
fl = [f'[0:a]volume={-16 - vI:.2f}dB,asplit[voice][key]',
      f'[1:a]atrim=0:{dur},highpass=f=260:poles=2,volume={-30 - bI:.2f}dB,afade=t=in:d=2,afade=t=out:st={fo0:.2f}:d={fo_d:.2f}[bed0]',
      '[bed0][key]sidechaincompress=threshold=0.006:ratio=20:attack=30:release=1200:makeup=1[bed]',
      f'[voice][bed]amix=inputs=2:normalize=0,atrim=0:{dur}[a]']
run('-i', f'{W}/voice.wav', '-i', f'{W}/bed_raw.wav', '-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', f'{W}/mix1.wav')
mI, _ = lufs(f'{W}/mix1.wav'); g = -16 - mI
for it in range(3):          # the AAC encode moves loudness/peaks a little: measure the MP4 and correct the gain (≤ 3 rounds)
    run('-i', f'{W}/mix1.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.70:attack=1:release=80:level=disabled', '-ar', '48000', f'{W}/mix2.wav')
    run('-i', sil, '-i', f'{W}/mix2.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(dur), out)
    fI, fP = lufs(out); print(f'  round {it + 1}: gain {g:+.2f} dB → {fI:.1f} LUFS, true peak {fP:.1f} dBTP')
    if abs(fI + 16) <= 0.2 and fP <= -1.0: break
    g += -16 - fI
fI, fP = lufs(out)
print(f'voice stem {vI:.1f} LUFS, bed {bI:.1f} → -30 (ducked), mix1 {mI:.2f}; final {fI:.1f} LUFS, true peak {fP:.1f} dBTP, {dur:.2f} s; speech ends {end_voice:.2f} s')
PY
