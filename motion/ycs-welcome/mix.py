#!/usr/bin/env python3
"""Voice + ambient bed + SFX cues (build/cues.json from the page) -> build/mix.wav at -14 LUFS, TP <= -1.5 dB."""
import json, subprocess
from pathlib import Path
H = Path(__file__).parent; B = H / 'build'
SFXD = H.parent.parent / 'vendor/motion-graphics/skills/sound-effects/sfx'
C = json.load(open(B / 'cues.json')); D = C['dur']
KIND = {  # file, base volume
 'whoosh': ('kit/whoosh.ogg', 0.20), 'whooshBig': ('kit/whoosh.ogg', 0.32), 'pop': ('kit/pop.ogg', 0.30),
 'tick': ('click/kenney-interface-tick-001.ogg', 0.30), 'ticks': ('click/kenney-interface-tick-001.ogg', 0.25),
 'click': ('kit/click.ogg', 0.45), 'ding': ('ding/kenney-interface-confirmation-001.ogg', 0.22),
 'stamp': ('pop/kenney-interface-maximize-001.ogg', 0.30), 'drop': ('pop/kenney-interface-drop-002.ogg', 0.35),
 'typing': ('typing/fs-447909-keyboard-typing.ogg', 0.10), 'swell': ('ding/fs-349504-triangle-open-04.ogg', 0.16),
}
cues = [c for c in C['sfx'] if c['kind'] in KIND]
files = sorted({KIND[c['kind']][0] for c in cues})
ins = ['-i', str(B / 'voice.wav'), '-i', str(B / 'music.mp3')] + sum([['-i', str(SFXD / f)] for f in files], [])
f = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D}[vo]", "[vo]asplit=2[vo1][vo2]",
     f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D},afade=t=in:d=1.0,afade=t=out:st={D-2.8}:d=2.8,loudnorm=I=-14:TP=-2:linear=true,volume=0.24[mu]",
     "[mu][vo2]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=500[mud]"]
for j, fl in enumerate(files):
    n = sum(1 for c in cues if KIND[c['kind']][0] == fl)
    f.append(f"[{2+j}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={n}" + ''.join(f'[s{j}_{k}]' for k in range(n)))
cnt = {}; outs = []
for i, c in enumerate(cues):
    fl, vol = KIND[c['kind']]; j = files.index(fl); k = cnt.get(j, 0); cnt[j] = k + 1
    ms = int(max(0, c['t'] - (0.12 if 'whoosh' in c['kind'] else 0)) * 1000)
    extra = ',atrim=0:1.6,afade=t=out:st=1.2:d=0.4' if c['kind'] == 'typing' else ''
    f.append(f"[s{j}_{k}]adelay={ms}|{ms},volume={vol * c['gain']:.3f}{extra}[c{i}]"); outs.append(f'[c{i}]')
f.append('[vo1][mud]' + ''.join(outs) + f"amix=inputs={2+len(outs)}:normalize=0:duration=first,atrim=0:{D}[mx]")
fc = ';'.join(f)
def run(extra, out):
    return subprocess.run(['ffmpeg', '-hide_banner', '-y', *ins, '-filter_complex', fc + ';[mx]' + extra + '[o]', '-map', '[o]', '-ar', '48000', str(out)], capture_output=True, text=True)
r = run('loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', B / 'm1.wav')
j = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1]); g = -14 - float(j["input_i"]) + 0.8
print('in', j['input_i'], 'tp', j['input_tp'], 'gain', round(g, 2))
r = run(f"volume={g:.2f}dB,alimiter=limit=0.74:attack=3:release=50:level=false", B / 'mix.wav')
print('ok' if r.returncode == 0 else r.stderr[-800:]); (B / 'm1.wav').unlink(missing_ok=True)
