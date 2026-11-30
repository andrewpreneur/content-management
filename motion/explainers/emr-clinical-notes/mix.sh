#!/usr/bin/env bash
# Voice lines at the page's cues + music bed ≈ −24 LUFS under the voice (fades out under the outro); final −16 LUFS.
#   ./mix.sh h|v   (after: node tools/explainer_render.mjs "index.html?fmt=<f>" out/<f>.mp4 30 2 3)
set -e; cd "$(dirname "$0")"; F=${1:-h}
MUSIC=${MUSIC:-/home/user/work/medspa/music.mp3}
node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index.html?fmt=$F');const r=await p.evaluate(()=>({cues:window.CUES,dur:window.VIDEO.duration}));
require('fs').writeFileSync('cues-$F.json',JSON.stringify(r));await b.close();})()"
python3 - "$MUSIC" "$F" <<'PY'
import json,subprocess,sys
music,f=sys.argv[1],sys.argv[2]; c=json.load(open(f'cues-{f}.json')); dur=c['dur']
ins=[]; fl=[]
for i,(k,t) in enumerate(c['cues']):
    ins+=['-i',f'audio/{k}.mp3']; ms=int(t*1000); fl.append(f'[{i}:a]aresample=48000,adelay={ms}|{ms}[v{i}]')
n=len(c['cues']); out0=[t for k,t in c['cues'] if k=='outro'][0]
# Voice stem first, measured, then a fixed gain to -16 LUFS. (No loudnorm in the graph: its 3 s look-ahead was never flushed at the
# end, which cut the last ~3 s of the outro in the Nov 30 batch: Andrew's "the end sounds bad".)
import re
vf=';'.join(fl)+';'+''.join(f'[v{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,apad,atrim=0:{dur}[voice]'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',vf,'-map','[voice]','-ar','48000',f'out/{f}_voice.wav'],check=True)
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-i',f'out/{f}_voice.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
ins=['-i',f'out/{f}_voice.wav']; fl=[f'[0:a]volume={-16-I:.2f}dB[voice]']; n=1
# Ending (Andrew, Nov 30: "the end sounds bad"): the music eases out under the whole outro line and reaches silence 0.3 s before
# the end; the voice ends >= 1.5 s before the end (PACE.outTail 1.6); the full mix fades over its last 0.6 s. No hard stop.
fl.append(f'[{n}:a]aresample=48000,atrim=0:{dur},volume=0.13,afade=t=in:d=0.8,afade=t=out:st={out0:.2f}:d={max(1.0, dur-0.3-out0):.2f}[bed]')
fl.append(f'[voice][bed]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st={dur-0.6:.2f}:d=0.6[a]')
name={'h':'desktop','v':'mobile'}[f]
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-stream_loop','-1','-i',music,'-i',f'out/{f}_silent.mp4','-filter_complex',';'.join(fl),
  '-map',f'{n+1}:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(dur),f'out/emr-clinical-notes-{name}.mp4'],check=True)
import re, os
o=f'out/emr-clinical-notes-{name}.mp4'
meas=lambda f: subprocess.run(['ffmpeg','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',meas(o))[-1]); g=-15.4-I
pre=o+'.pre.mp4'; os.replace(o,pre)
for lim in (0.85,0.75,0.65,0.55):
    subprocess.run(['ffmpeg','-v','error','-y','-i',pre,'-c:v','copy','-af',f'volume={g:.2f}dB,alimiter=limit={lim}:attack=1:release=30:level=false','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)
    m=meas(o)
    if float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',m)[-1]) <= -1.0: break
os.remove(pre)
print('loudness', re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1], 'LUFS, true peak', re.findall(r'Peak:\s+(-?[\d.]+) dBFS',m)[-1], 'dBFS')
print(f'mixed -> out/emr-clinical-notes-{name}.mp4 ({dur}s)')
PY
