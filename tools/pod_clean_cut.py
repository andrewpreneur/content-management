#!/usr/bin/env python3
"""Clip-bank podcast clip → clean vertical cut of ONE person (no captions, no text), the input for tools/reel_variants.py.

  python3 tools/pod_clean_cut.py BANK.json CLIP_ID OUT.mp4 [--who host|main]   # also writes OUT.transcript.json

Picture: the 4K podcast frame cropped 9:16 around the person (speakers.json from tools/carousel_formats.context), 1080x1920.
Sound: the clip's cleaned voice (WORK/<id>.voice.wav) when it exists, else the source audio. Transcript: the bank's word
timings in tools/transcribe.py shape ({segments:[{words:[{w,s,e}]}]}) so reel_variants doesn't re-transcribe.
"""
import argparse, json, subprocess, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))
from carousel_formats import context  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('bank'); ap.add_argument('clip'); ap.add_argument('out'); ap.add_argument('--who', default='host')
    a = ap.parse_args()
    X = context(a.bank, a.clip); c, src = X['c'], X['src']; p = X['host'] if a.who == 'host' else X['main']
    S = json.loads(Path(a.bank).read_text()); work = Path(S['work']); voice = work / f"{a.clip}.voice.wav"
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(',')
    IW, IH = int(probe[0]), int(probe[1]); cw = int(IH * 9 / 16) // 2 * 2
    x0 = int(min(max(p['x'] - cw / 2, 0), IW - cw))
    ins = ['-ss', f"{c['t0']:.3f}", '-t', f"{c['dur']:.3f}", '-i', src]
    amap = '0:a'
    if voice.exists(): ins += ['-i', str(voice)]; amap = '1:a'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f'[0:v]crop={cw}:{IH}:{x0}:0,scale=1080:1920:flags=lanczos,fps=30,format=yuv420p[v]',
                    '-map', '[v]', '-map', amap, '-t', f"{c['dur']:.3f}", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', a.out], check=True)
    words = json.loads((work / f'{a.clip}.words.json').read_text())
    tr = {'segments': [{'start': words[0][1], 'end': words[-1][2], 'text': ' '.join(w[0] for w in words), 'words': [{'w': w[0], 's': w[1], 'e': w[2]} for w in words]}]}
    Path(a.out).with_suffix('.transcript.json').write_text(json.dumps(tr))
    print(a.out, f"{c['dur']:.1f}s", 'voice' if voice.exists() else 'source audio')


if __name__ == '__main__':
    main()
