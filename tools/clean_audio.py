#!/usr/bin/env python3
"""Clean speech audio: remove echo/room reverb and background noise, then a light voice EQ.

Usage:
  python3 tools/clean_audio.py SRC(.mp4|.wav|.m4a) OUT.wav [--engine local|elevenlabs] [--start S --dur D] [--atten 24] [--gate none|light|strong]

Engines
- elevenlabs (Andrew's choice, Nov 5): ElevenLabs Voice Isolator via the official SDK (`pip install elevenlabs`, key from
  ELEVENLABS_API_KEY). Best at echo/reverb; ~12 credits per second of audio.
- local (default): DeepFilterNet3 (open-source speech enhancement, runs on CPU) in its own venv, then EQ:
  high-pass 80 Hz, -3 dB at 300 Hz (boxy room), +2 dB at 3.5 kHz (clarity). No compressor: it pulls the echo tail back up (measured); sound_mix.py sets loudness.
  --atten caps how much noise/reverb is removed (dB); lower = more natural, higher = drier.
  Setup once: python3 -m venv work/dfenv && work/dfenv/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
              && work/dfenv/bin/pip install deepfilternet safetensors soundfile ; weights from huggingface.co/fal/DeepFilterNet3
  (env DF_PY = venv python, DF_MODEL = model dir with config.ini + checkpoints/).
  Tested setup (Nov 30, Linux CPU, ~40x real time): see vendor/deepfilternet/README.md (Python 3.11 venv, torch 2.0.1 CPU).
Use the cleaned WAV as the "source" in a voice ranges file for tools/sound_mix.py.
"""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path

# voice for podcast reels: ElevenLabs Voice Isolator (Andrew, Nov 5). Local fallback: no gate — the strong gate cut words out.
DF_PY = os.environ.get('DF_PY', '/home/user/work/dfenv/bin/python')
DF_MODEL = os.environ.get('DF_MODEL', '/home/user/work/dfmodel/DeepFilterNet3')
EQ = "highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-3,equalizer=f=3500:t=q:w=1.0:g=2"
# gate after the clean-up: pulls the leftover room tail down between words (measured on Pod3 Reel A:
# echo tail -10.0 dB -> light -11.6 / strong -17.9; word recognition 95% -> 94% / 93%). Strong can sound choppy: listen.
GATE = {'none': '', 'light': ',agate=threshold=0.02:ratio=2:range=0.25:attack=5:release=120:knee=3',
        'strong': ',agate=threshold=0.03:ratio=3:range=0.15:attack=4:release=90:knee=3'}

DF_SCRIPT = r'''
import sys, torch, soundfile as sf
from df.enhance import init_df, enhance
model, st, _ = init_df(sys.argv[3])
a, sr = sf.read(sys.argv[1], dtype='float32')          # 48 kHz mono from ffmpeg
x = torch.from_numpy(a).unsqueeze(0)
lim = float(sys.argv[4]); out = enhance(model, st, x, atten_lim_db=lim if lim > 0 else None)
sf.write(sys.argv[2], out.squeeze(0).numpy(), st.sr())
'''


def run(c):
    subprocess.run(c, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--engine', default='elevenlabs', choices=['local', 'elevenlabs'])  # Andrew, Nov 5: ElevenLabs for everything
    ap.add_argument('--start', type=float); ap.add_argument('--dur', type=float)
    ap.add_argument('--atten', type=float, default=24.0); ap.add_argument('--no-eq', action='store_true')
    ap.add_argument('--gate', default='none', choices=list(GATE))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, 'raw.wav')
        cut = (['-ss', str(a.start)] if a.start is not None else []) + (['-t', str(a.dur)] if a.dur else [])
        run(['ffmpeg', '-y', '-v', 'error', *cut, '-i', a.src, '-vn', '-ac', '1', '-ar', '48000', raw])
        clean = os.path.join(td, 'clean.wav')
        if a.engine == 'elevenlabs':
            # ElevenLabs SDK (pip install elevenlabs); reads ELEVENLABS_API_KEY from the environment
            from elevenlabs.client import ElevenLabs
            from elevenlabs.core.api_error import ApiError
            src = os.path.join(td, 'in.mp3')  # 192k mp3 keeps the upload small; ElevenLabs needs >= 4.6 s
            run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-b:a', '192k', src])
            try:
                with open(src, 'rb') as f:
                    data = b''.join(ElevenLabs().audio_isolation.convert(audio=f))
            except ApiError as e:
                raise SystemExit(f'ElevenLabs Voice Isolator {e.status_code}: {str(e.body)[:300]}  (fallback: --engine local)')
            iso = os.path.join(td, 'iso.mp3'); Path(iso).write_bytes(data)
            run(['ffmpeg', '-y', '-v', 'error', '-i', iso, '-ac', '1', '-ar', '48000', clean])
        else:
            sp = os.path.join(td, 'dfn_run.py'); Path(sp).write_text(DF_SCRIPT)
            run([DF_PY, sp, raw, clean, DF_MODEL, str(a.atten)])
        af = ('anull' if a.no_eq else EQ) + GATE[a.gate]
        run(['ffmpeg', '-y', '-v', 'error', '-i', clean, '-af', af, '-ac', '1', '-ar', '48000', a.out])
    print('cleaned →', a.out)


if __name__ == '__main__':
    main()
