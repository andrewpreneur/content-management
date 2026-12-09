#!/usr/bin/env bash
# Claire (eleven_v4) voices each take (lines/a.json = scenes 1-6, b = 7-12, c = 13-17) as ONE request, best of several seeds per line.
cd "$(dirname "$0")"; export ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY:-dummy}
for n in a b c; do python3 ../../../tools/explainer_tts.py lines/$n.json audio/$n > audio-$n.log 2>&1 & done; wait
for f in audio-a.log audio-b.log audio-c.log; do tail -n 3 $f; done
