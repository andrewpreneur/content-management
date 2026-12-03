#!/usr/bin/env bash
# Claire (eleven_v4) voices each take (lines/a.json = scenes 1-8, lines/b.json = 9-15) as ONE request, best of several seeds per line.
cd "$(dirname "$0")"; export ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY:-dummy}
for n in a b c d; do python3 ../../../tools/explainer_tts.py lines/$n.json audio/$n > audio-$n.log 2>&1 & done; wait
tail -3 audio-a.log audio-b.log
