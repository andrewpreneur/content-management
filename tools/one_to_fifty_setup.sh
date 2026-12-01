#!/usr/bin/env bash
# One-time setup for SOP 18 (one video → 50 versions) on any Linux machine (YSA Supercomputer, Claude Code cloud, a customer's box).
# ffmpeg + EGL for MediaPipe, Python libs for frame map / flattery / retention / format engine, faster-whisper for words.
set -e
if command -v apt-get >/dev/null; then (sudo -n true 2>/dev/null && S=sudo || S=); $S apt-get update -qq || true; $S apt-get install -y -qq ffmpeg libegl1 libgles2 fontconfig >/dev/null || true; fi
python3 -m pip install -q --no-cache-dir mediapipe opencv-python-headless numpy pillow requests librosa rapidocr_onnxruntime faster-whisper 2>&1 | tail -1 || true
python3 - <<'PY'
import sys; sys.path.insert(0, "tools")
from frame_map import _model
for m in ("face_landmarker.task", "hand_landmarker.task", "selfie_multiclass_256x256.tflite"): _model(m)
print("models ready")
PY
fc-cache -f tools/fonts >/dev/null 2>&1 || true
echo "one_to_fifty setup done"
