#!/usr/bin/env bash
# Voice every chapter (one take per chapter, split per line) → audio/cNN/*.mp3 + lines.json
cd "$(dirname "$0")"; export ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY:-dummy}
ls lines/*.json | xargs -P 4 -I{} sh -c 'n=$(basename {} .json); python3 ../../../tools/explainer_tts.py {} audio/$n > audio-$n.log 2>&1; echo "$n done: $(tail -1 audio-$n.log)"'
