"""plan.json → /dev/shm/pod2/m/montage.wav: the voice bites at their places, music 677 Epical Drums 02 (its hit on the
title slam) ducked under the voice, whooshes on cuts, hits on slams, riser + boom on the title, a whoosh into the episode. −14 LUFS."""
import json, subprocess, re
P = json.load(open('plan.json')); SRC = '/dev/shm/pod2/pod2.mp4'; M = '/dev/shm/pod2/m'; TOT = P['total']
SFX = '/home/user/content-management/vendor/motion-graphics/skills/sound-effects/sfx'
WH = [f'{SFX}/whoosh/fs-683101-quick-woosh.ogg', f'{SFX}/whoosh/fs-169867-swoosh.ogg', f'{SFX}/whoosh/fs-264777-swoosh.ogg']
HIT = f'{SFX}/impact/fs-222517-dramatic-hit.ogg'; BOOM = f'{SFX}/impact/fs-347561-micheal-bay-hit.ogg'
SUB = f'{SFX}/impact/kenney-sci-lowfrequency-explosion-000.ogg'; RISER = f'{SFX}/riser/fs-685256-riser-sound-effect-short-wav.ogg'
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
ins, fl, mix = [], [], []
def add(path, at, vol, extra='', ss=None, t=None):
    i = len(ins) // 2 if False else None
    args = []
    if ss is not None: args += ['-ss', f'{ss:.3f}']
    if t is not None: args += ['-t', f'{t:.3f}']
    ins.extend(args + ['-i', path]); k = sum(1 for x in ins if x == '-i') - 1
    ms = max(0, int(at * 1000)); lab = f's{k}'
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo{extra},volume={vol},adelay={ms}|{ms}[{lab}]'); return lab
voice = []
for b in P['bites']:
    d = b['src'][1] - b['src'][0]
    voice.append(add(SRC, b['at'], 1.0, f',afade=t=in:d=0.02,afade=t=out:st={d - 0.04:.3f}:d=0.04', ss=b['src'][0], t=d))
sfx = []
for i, b in enumerate(P['bites'][1:], 1): sfx.append(add(WH[i % 3], b['at'] - 0.12, 0.35))
for b in P['bites']:
    if b.get('slam'):
        ts = next(s for w, s, e in b['words'] if w.lower().startswith(b['slam_at'])) if b.get('slam_at') else b['words'][0][1]
        sfx.append(add(HIT, ts - 0.03, 0.55))
rd = dur(RISER); S = P['slam']
sfx.append(add(RISER, max(P['title0'], S - rd), 0.45, f',afade=t=in:d=0.6'))
sfx.append(add(BOOM, S - 0.02, 0.7)); sfx.append(add(SUB, S - 0.02, 0.5))
sfx.append(add(WH[1], TOT - 0.42, 0.45))
# music: track time = montage time + offset; ends with the montage (the episode starts clean)
# Dec 1 (Andrew: 871 was too spooky): Mixkit 677 'Epical Drums 02', its big hit at 58.007 s lands on the title slam
MUSIC, HITAT = '/dev/shm/pod2/music/677.mp3', 58.007
off = HITAT - P['slam']
mus = add(MUSIC, max(0, -off), 1.0, f',afade=t=in:d=0.8,afade=t=out:st={TOT - 0.6 + off:.2f}:d=0.6', ss=max(0, off), t=TOT + max(0, off))
g = ';'.join(fl)
g += f";{''.join('[' + v + ']' for v in voice)}amix=inputs={len(voice)}:normalize=0,apad=whole_dur={TOT}[vox]"
g += ';[vox]asplit=2[vk][vm]'
g += f';[{mus}]volume=0.55[mraw];[mraw][vk]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350:makeup=1[mduck]'
g += f";[vm][mduck]{''.join('[' + s + ']' for s in sfx)}amix=inputs={2 + len(sfx)}:normalize=0,atrim=0:{TOT}[pre]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', g, '-map', '[pre]', '-ar', '48000', f'{M}/pre.wav'], check=True)
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-i', f'{M}/pre.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{M}/pre.wav', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.89:level=false', f'{M}/montage.wav'], check=True)
st = subprocess.run(['ffmpeg', '-i', f'{M}/montage.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('montage.wav', TOT, 's | in', round(I, 1), '→', re.findall(r'I:\s+(-?[\d.]+) LUFS', st)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[\d.]+)', st)[-1])
