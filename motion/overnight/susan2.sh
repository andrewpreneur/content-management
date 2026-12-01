#!/usr/bin/env bash
# Susan walkthrough v2 (Dec 1, Andrew: less explainy, ~half length, voice 1.1x): render 6 slices → join → mix → Drive.
set -u
H=/home/user/content-management; O=$H/motion/overnight; S=/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad
log(){ echo "[$(date -u +%H:%M)] $*"; }
eval "$(cd "$S" && python3 -c "
import adrive,shlex;print('export DRIVE_UPLOAD_URL='+shlex.quote(adrive.c['url'])+' DRIVE_UPLOAD_SECRET='+shlex.quote(adrive.c['secret']))")"
export NODE_PATH=$(npm root -g)
SU=/dev/shm/susan2; mkdir -p $SU/parts $SU/out
cd $H/motion/explainers/susan-walkthrough; rm -f out; ln -s $SU/out out
for i in 0 1 2 3 4 5; do for try in 1 2 3; do
  [ -s $SU/parts/part$i.mp4 ] && break
  node $H/tools/explainer_render.mjs index.html $SU/parts/tmp$i.mp4 30 1 3 --slice $i/6 > $SU/r$i.log 2>&1 && mv $SU/parts/tmp$i.mp4 $SU/parts/part$i.mp4
done; log "susan2 slice $i: $(du -h $SU/parts/part$i.mp4 2>&1 | cut -f1)"; done
[ -s $SU/silent.mp4 ] || node $H/tools/explainer_render.mjs index.html $SU/silent.mp4 --join $SU/parts 30 > $SU/join.log 2>&1
NAME="Susan Gladstein - Team walkthrough v2 (short) - 2026-12-01.mp4"
[ -s "$SU/$NAME" ] || ./mix.sh $SU/silent.mp4 "$SU/$NAME" > $SU/mix.log 2>&1
log "susan2: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SU/$NAME")"
python3 $O/publish.py susan "$SU/$NAME" && cp $O/susan.result.json $O/susan2.result.json && log "susan2 published"
