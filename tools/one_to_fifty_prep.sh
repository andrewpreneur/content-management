#!/usr/bin/env bash
# 1 → 50, RUN 1 (prep, one machine): everything the render machines need, in one folder → prep.tar.gz. No improvising:
#   bash tools/one_to_fifty_prep.sh SOURCE.mp4 input.json OUT_DIR [ANIM_DIR] [BROLL_DIR]
# input.json = the platform job's input (brand_kit, hooks, music, handle, video.name). ANIM_DIR = animated cutaways the
# agent made with code (mp4, 9:16, ~3 s); BROLL_DIR = the creator's B-roll clips (optional).
# Writes OUT_DIR/prep.tar.gz (cut, words, retention, frame map, stills, B-roll bands, music, anim, base.json) and the sheets to
# LOOK at: OUT_DIR/frame_map_sheet.jpg, OUT_DIR/flattery_sheet.jpg, OUT_DIR/prep.json (summary). Exit 1 + the reason on any failure.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"; T="$KIT/tools"
SRC="$(readlink -f "$1")"; INPUT="$(readlink -f "$2")"; OUT="$(mkdir -p "$3" && cd "$3" && pwd)"; ANIM="${4:-}"; BROLL="${5:-}"
P="$OUT/prep"; mkdir -p "$P"/{cut,fm,stills,anim,broll,music}
step() { echo "[prep] $*"; }
fail() { echo "[prep] FAILED: $*" >&2; exit 1; }
ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC" >/dev/null || fail "source video unreadable: $SRC"

step "1/7 clean cut + words"
python3 - "$INPUT" "$P/cut/job.json" <<'PY'
import json, sys
i = json.load(open(sys.argv[1])); name = (i.get("video") or {}).get("name") or "reel"
json.dump({"name": name, "options": {"recipe": {"kind": "talking_head_short"}}}, open(sys.argv[2], "w"))
PY
python3 "$T/recipe_run.py" --video "$SRC" --job "$P/cut/job.json" --out "$P/cut" --clean > "$P/cut/result.json" 2> "$P/cut/log.txt" || { tail -20 "$P/cut/log.txt"; fail "recipe_run"; }
CLEAN="$(ls "$P"/cut/*clean*.mp4 | head -1)"; [ -f "$CLEAN" ] || fail "no clean cut written"
# a light copy for the render machines (the master cut is ~100 MB; CRF 20 keeps it clean at ~1/5 the size)
ffmpeg -v error -y -i "$CLEAN" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$P/cut/clean.mp4" || fail "re-encode clean cut"
find "$P/cut" -name "*.mp4" ! -name clean.mp4 -delete; CLEAN="$P/cut/clean.mp4"
for f in transcript.json plan.json; do [ -f "$P/cut/$f" ] || f2="$(ls "$P"/cut/*"$f" 2>/dev/null | head -1)"; [ -f "$P/cut/$f" ] || { [ -n "${f2:-}" ] && cp "$f2" "$P/cut/$f"; }; [ -f "$P/cut/$f" ] || fail "no $f"; done

step "2/7 frame map (face, eyes, mouth, hands, dead zone)"
python3 "$T/frame_map.py" "$CLEAN" "$P/fm/fm.json" --fps 2 --debug "$P/fm/debug" > "$P/fm/result.json" 2>/dev/null || fail "frame_map"
python3 - "$P/fm/debug" "$OUT/frame_map_sheet.jpg" <<'PY'
import glob, sys
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/*.jpg"))[:6]; ims = [Image.open(f) for f in fs]
w, h = ims[0].size; S = Image.new("RGB", (w * 3, h * 2))
for k, im in enumerate(ims): S.paste(im, ((k % 3) * w, (k // 3) * h))
S.save(sys.argv[2])
PY

step "3/7 retention pass"
python3 "$T/retention_pass.py" "$P/cut/transcript.json" --plan "$P/cut/plan.json" > "$P/retention.json" || fail "retention_pass"

step "4/7 flattering stills"
python3 "$T/flattery.py" "$CLEAN" "$P/stills" --n 4 --sheet > "$P/stills/result.json" 2>/dev/null || fail "flattery"
[ -f "$P/stills/sheet.jpg" ] && cp "$P/stills/sheet.jpg" "$OUT/flattery_sheet.jpg"

step "5/7 B-roll + animations"
if [ -n "$BROLL" ] && ls "$BROLL"/*.mp4 >/dev/null 2>&1; then cp "$BROLL"/*.mp4 "$P/broll/"; (cd "$P" && python3 "$T/broll_scan.py" broll.json broll/*.mp4 2>/dev/null) || echo "[]" > "$P/broll.json"; else echo "[]" > "$P/broll.json"; fi
if [ -n "$ANIM" ] && ls "$ANIM"/*.mp4 >/dev/null 2>&1; then cp "$ANIM"/*.mp4 "$P/anim/"; fi

step "6/7 music + base.json"
python3 - "$INPUT" "$P" "$KIT" <<'PY'
import json, sys, urllib.request, glob, os
i = json.load(open(sys.argv[1])); P = sys.argv[2]; KIT = sys.argv[3]
music = []
for k, m in enumerate((i.get("music") or [])[:3]):
    url = m.get("url") or (f"https://assets.mixkit.co/music/{m['mixkit']}/{m['mixkit']}.mp3" if m.get("mixkit") else None)
    if not url: continue
    music.append({"id": m.get("id", f"m{k}"), "url": url})
if not music: music = [{"id": "m525", "url": "https://assets.mixkit.co/music/525/525.mp3"}]
kit = i.get("brand_kit") or {}
style = "style.json"
if kit.get("caption"): json.dump(kit, open(os.path.join(P, style), "w"))
else:
    src = os.path.join(KIT, kit.get("file") or "styles/brands/leadgetter.json")
    json.dump(json.load(open(src)) if os.path.exists(src) else {}, open(os.path.join(P, style), "w"))
plan = json.load(open(os.path.join(P, "cut/plan.json")))
hooks = [h if isinstance(h, dict) else {"main": str(h)} for h in (i.get("hooks") or [])][:3]
if not hooks:
    ht = plan.get("hook_text") or plan.get("title") or "watch this"
    hooks = [{"main": ht}]
base = {"video": "cut/clean.mp4", "transcript": "cut/transcript.json", "retention": "retention.json", "frame_map": "fm/fm.json", "style": style,
        "broll": json.load(open(os.path.join(P, "broll.json"))), "highlight": plan.get("highlight", []), "handle": i.get("handle"),
        "core_line": (json.load(open(os.path.join(P, "retention.json")))["sentences"] or [{}])[0].get("key"),
        "anim_clips": sorted("anim/" + os.path.basename(f) for f in glob.glob(os.path.join(P, "anim/*.mp4"))),
        "base": "reel", "hooks": hooks, "music": music}
for b in base["broll"]: b["path"] = "broll/" + os.path.basename(b["path"])
json.dump(base, open(os.path.join(P, "base.json"), "w"), indent=1)
print(json.dumps({"hooks": len(hooks), "music": len(music), "broll": len(base["broll"]), "anim": len(base["anim_clips"])}))
PY
[ -f "$P/base.json" ] || fail "base.json"

step "7/7 pack"
if [ -n "${DRIVE_UPLOAD_URL:-}" ]; then
  UP="$(python3 "$T/drive_upload.py" put "1-to-50 prep" "$CLEAN" 2>&1 | grep -oE 'file/d/[A-Za-z0-9_-]+' | head -1 | cut -d/ -f3)" || true
  [ -n "$UP" ] || fail "upload clean cut to Drive"
  python3 - "$P/base.json" "$UP" <<'PY'
import json, sys
b = json.load(open(sys.argv[1])); b["video_drive"] = sys.argv[2]; json.dump(b, open(sys.argv[1], "w"), indent=1)
PY
  mv "$CLEAN" "$OUT/clean.mp4.local"
fi
(cd "$P" && python3 "$T/one_to_fifty.py" --base base.json --out /tmp/_o2f_list --list > "$OUT/versions.json") || fail "version list"
tar czf "$OUT/prep.tar.gz" -C "$P" . || fail "tar"
[ -f "$OUT/clean.mp4.local" ] && mv "$OUT/clean.mp4.local" "$P/cut/clean.mp4"
MB=$(( $(stat -c %s "$OUT/prep.tar.gz") / 1048576 )); [ "$MB" -lt 48 ] || fail "prep.tar.gz is $MB MB (over the 48 MB result limit)"
python3 - "$OUT" <<'PY'
import json, os, sys
o = sys.argv[1]; v = json.load(open(os.path.join(o, "versions.json")))
json.dump({"ok": True, "versions": len(v), "prep_mb": round(os.path.getsize(os.path.join(o, "prep.tar.gz")) / 1e6, 1),
           "look_at": ["frame_map_sheet.jpg", "flattery_sheet.jpg"]}, open(os.path.join(o, "prep.json"), "w"))
PY
step "done: $(cat "$OUT/prep.json")"
