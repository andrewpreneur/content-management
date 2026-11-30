# DeepFilterNet (notes + tested setup; no code or weights copied)

- Source: https://github.com/Rikorose/DeepFilterNet · commit `7b14b895fe7fc42cab72b4a4c1e49c982bd6404b` · MIT OR Apache-2.0
- **One line:** open-source speech enhancement (removes background noise, some reverb) that runs on CPU in real time. Already the `local` engine in `tools/clean_audio.py`.

## Tested Nov 30, 2026 (4-core CPU, no GPU)
Real file: Andrew's mic, `channel-2-microphone-0.m4a` (63.8 s, 48 kHz mono).
- Speed: 1.5 s of processing for 63.8 s of audio (RT factor 0.023-0.026, about 40x faster than real time); 3.0-3.4 s wall including model load; `tools/clean_audio.py --engine local` end to end 3.4 s.
- Noise between words: -63.2 dBFS → -104.6 dBFS (full, about -41 dB) or -82.1 dBFS with `--atten-lim 20` (gentler, more natural).
- Voice kept: speech level -34.5 → -35.0 dBFS; speech energy in 100 Hz-1 kHz, 1-4 kHz, 4-8 kHz and 8-16 kHz bands all within 0.2 dB of the original (no muffling). Loudness -28.9 → -29.0 LUFS.
- Limits: this file was already fairly clean, so it's not a hard test (room echo was not measured), and nobody has listened yet. Listen A/B in Drive `_ENGINE/02-review/2026-11-30 DeepFilterNet voice test/`.

## Setup that works (Linux, headless)
```bash
uv venv -p 3.11 work/dfenv
VIRTUAL_ENV=work/dfenv uv pip install "torch==2.0.1" "torchaudio==2.0.2" --index-url https://download.pytorch.org/whl/cpu
VIRTUAL_ENV=work/dfenv uv pip install deepfilternet "numpy<2" soundfile safetensors
git clone --depth 1 https://github.com/Rikorose/DeepFilterNet /tmp/dfn && unzip /tmp/dfn/models/DeepFilterNet3.zip -d work/   # the auto-download URL was refused here (403)
DF_PY=work/dfenv/bin/python DF_MODEL=work/DeepFilterNet3 python3 tools/clean_audio.py SRC.m4a OUT.wav --engine local --atten 20
```
On Python 3.13, `pip install deepfilternet` builds its Rust library from source (needs cargo) and still needs torch; the Python 3.11 venv above is quicker.
