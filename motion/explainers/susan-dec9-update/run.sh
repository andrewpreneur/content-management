#!/usr/bin/env bash
# Render in 6 slices (the v1 one-piece render ran out of memory) → join → mix. Work files in RAM (/dev/shm: the disk is nearly full).
#   ./run.sh OUT.mp4
set -e; cd "$(dirname "$0")"; OUT=$1; W=/dev/shm/s9/render; mkdir -p $W/parts; export NODE_PATH=$(npm root -g)
for i in 0 1 2 3 4 5; do
  [ -s $W/parts/part$i.mp4 ] && continue
  node ../../../tools/explainer_render.mjs index.html $W/parts/tmp$i.mp4 30 1 3 --slice $i/6 > $W/r$i.log 2>&1 && mv $W/parts/tmp$i.mp4 $W/parts/part$i.mp4
  echo "slice $i done"
done
rm -f $W/parts/*_silent.mp4
node ../../../tools/explainer_render.mjs index.html $W/silent.mp4 --join $W/parts 30 > $W/join.log 2>&1
./mix.sh $W/silent.mp4 "$OUT"
