#!/usr/bin/env bash
# Voice clips at the page's cues + soft music bed (≈ 20 dB under the voice, fades under the outro); final ≈ -16 LUFS.
#   ./mix.sh SILENT.mp4 OUT.mp4     (also writes chapters.txt for YouTube)
set -e; cd "$(dirname "$0")"; SIL=$1; OUT=$2
NODE_PATH=$(npm root -g) node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index.html');const r=await p.evaluate(()=>({cues:window.CUES,dur:window.VIDEO.duration,ch:window.CHAPTERS}));
require('fs').writeFileSync('cues.json',JSON.stringify(r));await b.close();})()"
python3 - "$SIL" "$OUT" <<'PY'
import json, re, subprocess, sys, glob, os
sil, out = sys.argv[1], sys.argv[2]; c = json.load(open('cues.json')); dur = c['dur']
where = {os.path.basename(f)[:-4]: f for f in glob.glob('audio/*/*.mp3')}
# voice stem: one long adelay/amix is slow with 100+ inputs, so build it in chunks of 25
parts = []
for j in range(0, len(c['cues']), 25):
    cues = c['cues'][j:j + 25]; ins, fl = [], []
    for i, (k, t) in enumerate(cues): ins += ['-i', where[k]]; ms = int(t * 1000); fl.append(f'[{i}:a]aresample=48000,adelay={ms}|{ms}[v{i}]')
    p = f'out/vpart{j:03d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl) + ';' + ''.join(f'[v{i}]' for i in range(len(cues))) +
                    f'amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{dur}[a]', '-map', '[a]', '-ar', '48000', p], check=True); parts.append(p)
ins = sum((['-i', p] for p in parts), [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ''.join(f'[{i}:a]' for i in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0[a]', '-map', '[a]', 'out/voice.wav'], check=True)
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-i', 'out/voice.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
out0 = c['cues'][-1][1]
fl = [f'[0:a]volume={-16 - I:.2f}dB[voice]',
      f'[1:a]aresample=48000,atrim=0:{dur},volume=0.10,afade=t=in:d=1.5,afade=t=out:st={out0 + 1:.2f}:d={max(1.5, dur - 0.3 - out0 - 1):.2f}[bed]',
      f'[voice][bed]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st={dur - 0.6:.2f}:d=0.6[a]']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/voice.wav', '-stream_loop', '-1', '-i', 'music.mp3', '-i', sil, '-filter_complex', ';'.join(fl),
                '-map', '2:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(dur), out], check=True)
fmt = lambda s: f'{int(s // 60)}:{int(s % 60):02d}'
open('chapters.txt', 'w').write('0:00 Intro\n' + ''.join(f"{fmt(x['at'])} {x['title']}\n" for x in c['ch']))
print('mixed ->', out, f'({dur:.0f}s)'); print(open('chapters.txt').read())
PY
