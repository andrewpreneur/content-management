#!/usr/bin/env python3
"""Voice an explainer's lines with ElevenLabs (one clip per line, word timings) → audio/<key>.mp3 + audio/lines.json.

  python3 tools/explainer_tts.py LINES_IN.json AUDIO_DIR [--voice ID] [--speed 1.1] [--only key1,key2]

LINES_IN.json = {"intro": "Today I'm going to show you…", "why": "…", "s1": "…", "s1m": "…", …, "outro": "…"}.
Writes AUDIO_DIR/<key>.mp3 and AUDIO_DIR/lines.json = {key: {text, dur, file_dur, words: [[w, start, end], …]}}
(the format tools/explainer_data.py reads). `dur` is the real speech end from the alignment (+0.05 s), not the file length,
so the page times from when the voice actually stops (SCRIPT.md → Pace). Lines already voiced with the same text are kept.
Key: ELEVENLABS_API_KEY (or the proxy injects it; a dummy works then). Defaults: Andrew's clone "Andrew VoiceMail", medspa-emr-training pace
(eleven_multilingual_v2, speed 0.82 for Andrew's clone (he talks ~40 % faster than Kalala; 0.82 lands near the pack's pace), stability 0.5, style 0.15).
"""
import argparse, base64, json, os, subprocess, urllib.request
from pathlib import Path


def words_from(al):
    words, cur, s0, pe = [], '', None, None
    for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c.isspace():
            if cur: words.append([cur, round(s0, 3), round(pe, 3)]); cur = ''
            continue
        if not cur: s0 = s
        cur += c; pe = e
    if cur: words.append([cur, round(s0, 3), round(pe, 3)])
    return words


def main():
    a = argparse.ArgumentParser()
    a.add_argument('lines'); a.add_argument('out')
    a.add_argument('--voice', default='Om3UwRqy6aVx0QxEw9Dg')
    a.add_argument('--speed', type=float, default=0.82)
    a.add_argument('--only', default='')
    o = a.parse_args()
    src = json.loads(Path(o.lines).read_text()); out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
    lj = out / 'lines.json'; have = json.loads(lj.read_text()) if lj.exists() else {}
    only = set(filter(None, o.only.split(',')))
    for k, text in src.items():
        if (k in have and have[k]['text'] == text and (out / f'{k}.mp3').exists()) and k not in only:
            continue
        body = json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2',
                           'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.15, 'use_speaker_boost': True, 'speed': o.speed}}).encode()
        r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{o.voice}/with-timestamps?output_format=mp3_44100_128', data=body,
                                   headers={'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'dummy'), 'Content-Type': 'application/json'})
        d = json.load(urllib.request.urlopen(r, timeout=120))
        (out / f'{k}.mp3').write_bytes(base64.b64decode(d['audio_base64']))
        ws = words_from(d['alignment'])
        fd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(out / f'{k}.mp3')],
                                  capture_output=True, text=True).stdout.strip() or 0)
        have[k] = {'text': text, 'dur': round(min(fd, ws[-1][2] + 0.05), 3), 'file_dur': round(fd, 3), 'words': ws}
        print(f'{k:6s} {have[k]["dur"]:5.2f}s  {text}')
    have = {k: have[k] for k in src}            # same order as the input, drop lines no longer used
    lj.write_text(json.dumps(have, indent=1))
    print('wrote', lj, f'({sum(v["dur"] for v in have.values()):.1f} s of speech)')


if __name__ == '__main__':
    main()
