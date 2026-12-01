#!/usr/bin/env bash
# 1 → 50, RUN 2 (render, one of N machines). No improvising:
#   bash tools/one_to_fifty_render.sh PREP.tar.gz K N "Drive folder" OUT_DIR
# Unpacks the prep, renders versions K, K+N, K+2N … (one_to_fifty.py --slice K/N), uploads each to the brand's Drive
# (DRIVE_UPLOAD_URL / DRIVE_UPLOAD_SECRET in the environment) and deletes it locally; writes OUT_DIR/variants_KofN.json.
# Join (one machine): python3 tools/one_to_fifty.py --merge variants_*.json > variants.json
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"; T="$KIT/tools"
PREP="$(readlink -f "$1")"; K="$2"; N="$3"; FOLDER="$4"; OUT="$(mkdir -p "$5" && cd "$5" && pwd)"
[ -n "${DRIVE_UPLOAD_URL:-}" ] || { echo "[render] FAILED: DRIVE_UPLOAD_URL not set" >&2; exit 1; }
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; tar xzf "$PREP" -C "$W"
cd "$W"
if [ ! -f cut/clean.mp4 ]; then   # the clean cut lives on the brand's Drive (prep uploads it; result files are capped at 50 MB)
  VID="$(python3 -c "import json;print(json.load(open('base.json')).get('video_drive',''))")"; [ -n "$VID" ] || { echo "[render] FAILED: no clean cut in prep and no video_drive" >&2; exit 1; }
  python3 "$T/drive_fetch.py" "$VID" cut/clean.mp4 >/dev/null || { echo "[render] FAILED: drive_fetch $VID" >&2; exit 1; }
fi
python3 "$T/one_to_fifty.py" --base base.json --out "$W/out" --upload "$FOLDER" --slice "$K/$N" 2>&1 | grep -v "^W0000\|^I0000\|Broken pipe\|muxing\|trailer\|closing file" || true
F="$W/out/variants_${K}of${N}.json"; [ -f "$F" ] || { echo "[render] FAILED: no variants written" >&2; exit 1; }
cp "$F" "$OUT/"
python3 -c "import json,sys;d=json.load(open('$F'))['variants'];print('[render] done', len(d), 'versions,', sum(1 for v in d if v.get('driveId')), 'uploaded')"
