#!/usr/bin/env bash
# One-time setup for SOP 18 (one video → 50 versions) on any Linux machine (YSA Supercomputer, Claude Code cloud, a customer's box).
# Works WITHOUT root: pip falls back to --user, and the EGL/GLES libraries MediaPipe needs are unpacked into ~/.local/ycs-egl
# (frame_map.py preloads them) when apt can't install them. Fails loudly (exit 1 + the reason) instead of carrying on half set up.
set -u
say() { echo "[setup] $*"; }
SUDO=""; if [ "$(id -u)" != "0" ]; then if sudo -n true 2>/dev/null; then SUDO=sudo; fi; fi
if command -v apt-get >/dev/null; then
  if [ "$(id -u)" = "0" ] || [ -n "$SUDO" ]; then
    $SUDO apt-get update -qq >/dev/null 2>&1 || true
    $SUDO apt-get install -y -qq ffmpeg libegl1 libgles2 fontconfig >/dev/null 2>&1 || say "apt install failed (going on)"
  fi
fi
if ! ldconfig -p 2>/dev/null | grep -q libEGL.so.1; then
  say "no libEGL: unpacking it for this user"
  D="$HOME/.local/ycs-egl"; mkdir -p "$D" && ( cd "$D" && apt-get download libegl1 libegl-mesa0 libgles2 libglvnd0 libgbm1 libwayland-server0 libwayland-client0 libxcb-xfixes0 libxcb-dri2-0 libxcb-dri3-0 libxcb-present0 libxcb-sync1 libxshmfence1 libdrm2 libglapi-mesa >/dev/null 2>&1; for f in *.deb; do dpkg -x "$f" . ; done ) || say "could not unpack EGL (frame_map will fail)"
fi
PIP="python3 -m pip install -q --no-cache-dir"
NEED="mediapipe opencv-python-headless numpy pillow requests librosa rapidocr_onnxruntime"
python3 -c "import mediapipe, cv2, numpy, PIL, librosa, rapidocr_onnxruntime" 2>/dev/null || \
  $PIP $NEED 2>/tmp/pip.err || $PIP --user $NEED 2>>/tmp/pip.err || $PIP --user --break-system-packages $NEED 2>>/tmp/pip.err || { tail -5 /tmp/pip.err; say "pip install failed"; exit 1; }
python3 -c "import faster_whisper" 2>/dev/null || $PIP faster-whisper 2>/dev/null || $PIP --user faster-whisper 2>/dev/null || say "faster-whisper missing (transcribe will fail)"
python3 - <<'PY' || { echo "[setup] model download / mediapipe load failed"; exit 1; }
import sys; sys.path.insert(0, "tools")
import frame_map
for m in ("face_landmarker.task", "hand_landmarker.task", "selfie_multiclass_256x256.tflite"): frame_map._model(m)
frame_map.Mapper(video=False).close()     # loads MediaPipe (EGL) once, so a missing library shows up HERE
print("[setup] models + MediaPipe ready")
PY
mkdir -p "$HOME/.fonts" && cp -n tools/fonts/*.ttf "$HOME/.fonts/" 2>/dev/null; fc-cache -f >/dev/null 2>&1 || true
say "done"
