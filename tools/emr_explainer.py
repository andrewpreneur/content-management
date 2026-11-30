#!/usr/bin/env python3
"""Build one Med Spa EMR training explainer folder from a small video.json (the medspa-emr-training pack, like emr-in-room).

  python3 tools/emr_explainer.py DIR            # DIR = motion/explainers/emr-<slug>, holds video.json and kit/ (+ kit/targets.json)

video.json:
  { "feature": {"name": "Dashboard", "promise": "Your day on one screen.", "path": "Menu → Dashboard"},
    "steps":   [{"id": "s1", "title": "Open the Dashboard", "shot": "01-open.png"}, ...],   # line key = id; phone line = id+"m" if given
    "lines":   {"intro": "...", "why": "...", "s1": "...", "s1m": "...", ..., "outro": "..."},
    "targets": {"desktop/03-book.png": {"target": {x,y,w,h}, "click": [x,y]}}   # optional: hand-measured steps (measure NOT FOUND) }

Does: voice the lines (tools/explainer_tts.py → audio/), write data.js (tools/explainer_data.py), write index.html from the pack's
example with this FEATURE/STEPS, and mix.sh (voice + music, named emr-<slug>-desktop/mobile.mp4). Then: explainer_qa.mjs, render, mix.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / 'styles/medspa-emr-training/example'


def main():
    d = Path(sys.argv[1]).resolve(); v = json.loads((d / 'video.json').read_text())
    (d / 'script.json').write_text(json.dumps(v['lines'], indent=1, ensure_ascii=False))
    subprocess.run([sys.executable, str(ROOT / 'tools/explainer_tts.py'), str(d / 'script.json'), str(d / 'audio')], check=True)
    # hand-measured targets for screenshots the measure tool could not read
    tj = d / 'kit/targets.json'; t = json.loads(tj.read_text())
    for f, hand in (v.get('targets') or {}).items():
        key = 'screenshots/' + f
        t[key] = {**t.get(key, {}), **hand, 'found': 'hand', 'note': 'Measured by hand (no highlight found).'}
    tj.write_text(json.dumps(t, indent=1))
    subprocess.run([sys.executable, str(ROOT / 'tools/explainer_data.py'), str(d / 'kit'), str(d / 'audio/lines.json'), str(d / 'data.js')], check=True)
    for s in v['steps']:
        for fmt in ('desktop', 'mobile'):
            k = f'screenshots/{fmt}/{s["shot"]}'
            if not t.get(k, {}).get('target'): sys.exit(f'no target for {k}: add it under "targets" in video.json')
    F = v['feature']
    steps = ',\n'.join(
        "  { id: '%s', title: %s, line: %s, file: V ? 'screenshots/mobile/%s' : 'screenshots/desktop/%s' }" % (
            s['id'], json.dumps(s['title'], ensure_ascii=False),
            (f"V ? '{s['id']}m' : '{s['id']}'" if s['id'] + 'm' in v['lines'] else f"'{s['id']}'"), s['shot'], s['shot'])
        for s in v['steps'])
    block = ("const FEATURE = { name: %s, promise: %s, path: %s };\nconst STEPS = [\n%s,\n];" % (
        json.dumps(F['name'], ensure_ascii=False), json.dumps(F['promise'], ensure_ascii=False), json.dumps(F['path'], ensure_ascii=False), steps))
    html = (EX / 'index.html').read_text()
    html, n = re.subn(r"const FEATURE = .*?\n\];", lambda m: block, html, count=1, flags=re.S)
    if n != 1: sys.exit('could not find FEATURE/STEPS in the example')
    (d / 'index.html').write_text(html)
    mix = (EX / 'mix.sh').read_text().replace("out/emr-in-room-{name}.mp4", "out/" + d.name + "-{name}.mp4")
    # Pin the final mix to about -16 LUFS: the voice stem's loudnorm lands Andrew's clone (more pauses) ~1.5 LU low, so measure the
    # mixed file, add the difference as gain under a fast limiter (video copied),
    # tightening the limiter until the true peak is at or below -1 dBFS, and print the result.
    LEVEL = (
        "import re, os\n"
        "o=f'out/" + d.name + "-{name}.mp4'\n"
        "meas=lambda f: subprocess.run(['ffmpeg','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr\n"
        "I=float(re.findall(r'I:\\s+(-?[\\d.]+) LUFS',meas(o))[-1]); g=-15.4-I\n"
        "pre=o+'.pre.mp4'; os.replace(o,pre)\n"
        "for lim in (0.85,0.75,0.65,0.55):\n"
        "    subprocess.run(['ffmpeg','-v','error','-y','-i',pre,'-c:v','copy','-af',f'volume={g:.2f}dB,alimiter=limit={lim}:attack=1:release=30:level=false','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)\n"
        "    m=meas(o)\n"
        "    if float(re.findall(r'Peak:\\s+(-?[\\d.]+) dBFS',m)[-1]) <= -1.0: break\n"
        "os.remove(pre)\n"
        "print('loudness', re.findall(r'I:\\s+(-?[\\d.]+) LUFS',m)[-1], 'LUFS, true peak', re.findall(r'Peak:\\s+(-?[\\d.]+) dBFS',m)[-1], 'dBFS')\n")
    mix = mix.replace("print(f'mixed ->", LEVEL + "print(f'mixed ->")
    (d / 'mix.sh').write_text(mix); (d / 'mix.sh').chmod(0o755)
    print('ready:', d)


if __name__ == '__main__':
    main()
