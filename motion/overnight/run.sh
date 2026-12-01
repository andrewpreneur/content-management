#!/usr/bin/env bash
# Overnight queue (Dec 1): rebuilt after a container restart wiped /dev/shm. Every step skips itself when its output exists,
# so running this again picks up where it stopped. Heavy files live in /dev/shm (RAM; the disk allowance is full).
#   1. Blake Coker (Pod2): download → footage layer → graphics → sound → join with the episode → Drive → YouTube private
#   2. Fail V+S: download → cut the two retakes → Drive → YouTube private
#   3. Susan Gladstein walkthrough: render in 6 slices → join → mix → Drive
set -u
H=/home/user/content-management; O=$H/motion/overnight; S=/tmp/claude-0/-home-user/4429a793-2fa7-5e8d-8b75-1d73799d6b30/scratchpad
log(){ echo "[$(date -u +%H:%M)] $*"; }
eval "$(cd "$S" && python3 -c "
import adrive,shlex;print('export DRIVE_UPLOAD_URL='+shlex.quote(adrive.c['url'])+' DRIVE_UPLOAD_SECRET='+shlex.quote(adrive.c['secret']))")"
export NODE_PATH=$(npm root -g)
P=/dev/shm/pod2; F=/dev/shm/fail; SU=/dev/shm/susan; mkdir -p $P/m $F $SU/parts

# ---------- 1. Pod2 ----------
if [ ! -s $O/pod2.done ]; then
  [ -s $P/pod2.mp4 ] || python3 $H/tools/drive_fetch.py 19oDJJJ-NDbI9FCOE6XBZTuyPGvXiEln0 $P/pod2.mp4 --workers 16 | tail -1
  [ -s $P/music/677.mp3 ] || { mkdir -p $P/music && curl -sL -m 120 -o $P/music/677.mp3 https://assets.mixkit.co/music/677/677.mp3; }
  cd $H/motion/montage-pod2
  if [ ! -s $P/m/montage_v.mp4 ]; then
    [ -s $P/m/base.mp4 ] || nice -n 2 python3 base.py --redo | tail -1
    node render_overlay.mjs $P/m/base.mp4 $P/m/montage_v.mp4 > $P/m/ov.log 2>&1 && rm -f $P/m/base.mp4 $P/m/seg*.mp4
  fi
  [ -s $P/m/montage.wav ] || nice -n 2 python3 audio.py
  log "pod2 intro ready: $(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/m/montage_v.mp4)"
  NAME="Andrewpreneurship - Pod2 Blake Coker (Task Engine) - montage intro + full episode - 2026-12-01 v2.mp4"
  if [ ! -s "$P/$NAME" ]; then
    E=52.60
    ffmpeg -v error -y -i $P/m/montage_v.mp4 -i $P/m/montage.wav -i $P/pod2.mp4 -filter_complex \
     "[0:v]trim=0:$E,setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1,fade=t=out:st=52.42:d=0.18:color=white[v0];\
[1:a]atrim=0:$E,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=52.54:d=0.06[a0];\
[2:v]fps=30,format=yuv420p,setsar=1,fade=t=in:d=0.3:color=white[v1];\
[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=4.8dB[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][ac];[ac]aresample=192000,alimiter=limit=0.66:level=false:attack=1:release=60,aresample=48000[a]" \
     -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$P/tmp.mp4" && mv "$P/tmp.mp4" "$P/$NAME"
  fi
  log "pod2 final: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/$NAME")"
  rm -f $P/pod2.mp4
  python3 $O/publish.py pod2 "$P/$NAME" && echo ok > $O/pod2.done
fi

# ---------- 2. Fail V+S ----------
if [ ! -s $O/fail.done ]; then
  NAME="Fail V+S - ready for YouTube (retakes cut).mp4"
  if [ ! -s "$F/$NAME" ]; then
    [ -s $F/src.mp4 ] || python3 $H/tools/drive_fetch.py 1qNOIEdtZaaB3aF8AtrCM__-G-XTWGDNC $F/src.mp4 --workers 16 | tail -1
    ffmpeg -v error -y -t 58.30 -i $F/src.mp4 -ss 60.60 -to 753.48 -i $F/src.mp4 -ss 757.16 -i $F/src.mp4 -filter_complex \
     "[0:a]afade=t=out:st=58.285:d=0.015[a0];[1:a]afade=t=in:d=0.015[a1];[2:a]afade=t=in:d=0.015[a2];[0:v][a0][1:v][a1][2:v][a2]concat=n=3:v=1:a=1[v][a]" \
     -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $F/tmp.mp4 && mv $F/tmp.mp4 "$F/$NAME" && rm -f $F/src.mp4
  fi
  log "fail cut: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F/$NAME")"
  python3 $O/publish.py fail "$F/$NAME" && echo ok > $O/fail.done
fi

# ---------- 3. Susan ----------
if [ ! -s $O/susan.done ]; then
  cd $H/motion/explainers/susan-walkthrough; mkdir -p $SU/out; [ -e out ] || ln -s $SU/out out
  for i in 0 1 2 3 4 5; do for try in 1 2 3; do
    [ -s $SU/parts/part$i.mp4 ] && break
    node $H/tools/explainer_render.mjs index.html $SU/parts/tmp$i.mp4 30 1 3 --slice $i/6 > $SU/r$i.log 2>&1 && mv $SU/parts/tmp$i.mp4 $SU/parts/part$i.mp4
  done; log "susan slice $i: $(du -h $SU/parts/part$i.mp4 2>&1 | cut -f1)"; done
  [ -s $SU/silent.mp4 ] || node $H/tools/explainer_render.mjs index.html $SU/silent.mp4 --join $SU/parts 30 > $SU/join.log 2>&1
  NAME="Susan Gladstein - Team walkthrough - 2026-12-01.mp4"
  [ -s "$SU/$NAME" ] || ./mix.sh $SU/silent.mp4 "$SU/$NAME" > $SU/mix.log 2>&1
  log "susan: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SU/$NAME")"
  python3 $O/publish.py susan "$SU/$NAME" && echo ok > $O/susan.done
fi
log "queue done"
