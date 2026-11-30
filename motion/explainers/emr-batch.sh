#!/usr/bin/env bash
# Med Spa EMR training explainers, one after another: voice (one take) → QA both cuts (must pass) → render → mix (voice + music,
# -16 LUFS) → LISTEN CHECK (must pass) → Drive → clean.
#   bash motion/explainers/emr-batch.sh emr-dashboard emr-calendar ...      (each folder has video.json + kit/)
# Listen check = tools/voice_qa.py video: transcript matches the script, no sentence ends rising like a question, the last word
# ends >= 0.8 s before the end and the file fades to silence (Andrew, Nov 30: "did it even listen before calling it done?").
# Needs DRIVE_UPLOAD_URL / DRIVE_UPLOAD_SECRET. Uploads to _ENGINE/02-review/$DRIVE_FOLDER and appends "name<TAB>link" to
# $UPLOADED (default out/uploaded.tsv in each folder). Deletes out/ videos once uploaded (disk is tight).
cd "$(dirname "$0")"; ROOT=$(cd ../.. && pwd)
DRIVE_FOLDER=${DRIVE_FOLDER:-"2026-11-30 EMR explainers (female voice)"}; DATE=${DATE:-2026-11-30}
for d in "$@"; do
  ( cd "$d" || exit 1
    python3 "$ROOT/tools/emr_explainer.py" . > build.log 2>&1 || { echo "$d BUILD FAILED"; tail -5 build.log; exit 1; }
    grep -h "STILL RISING" build.log
    name=$(python3 -c "import json;print(json.load(open('video.json'))['feature']['name'])")
    for f in h v; do node "$ROOT/tools/explainer_qa.mjs" "index.html?fmt=$f" --out qa-$f > qa-$f.log 2>&1 \
      || node "$ROOT/tools/explainer_qa.mjs" "index.html?fmt=$f" --out qa-$f > qa-$f.log 2>&1 \
      || { echo "$d QA FAILED ($f)"; tail -5 qa-$f.log; exit 1; }; done
    echo "$d $(grep -h 'QA PASSED' qa-h.log qa-v.log | sed 's/ Now.*//' | tr '\n' ' ')"
    for f in h v; do
      node "$ROOT/tools/explainer_render.mjs" "index.html?fmt=$f" out/$f.mp4 30 2 3 > render-$f.log 2>&1 && ./mix.sh $f >> render-$f.log 2>&1 \
        || { echo "$d RENDER FAILED ($f)"; tail -3 render-$f.log; exit 1; }
      grep -h "loudness\|mixed" render-$f.log | tr '\n' ' '; echo
      fmt=$([ $f = h ] && echo desktop || echo mobile)
      python3 "$ROOT/tools/voice_qa.py" video out/$d-$fmt.mp4 . $f > listen-$f.log 2>&1 || { echo "$d LISTEN CHECK FAILED ($f)"; tail -4 listen-$f.log; exit 1; }
      tail -2 listen-$f.log | tr '\n' ' '; echo
    done
    for c in desktop:16x9 mobile:9x16; do src=out/$d-${c%%:*}.mp4; dst="out/MedSpa EMR - $name - ${c%%:*} ${c#*:} - $DATE.mp4"
      mv "$src" "$dst" && link=$(python3 "$ROOT/tools/drive_upload.py" put "$DRIVE_FOLDER" "$dst" | tail -1) || { echo "$d UPLOAD FAILED"; exit 1; }
      echo "$link"; printf '%s\t%s\n' "$(basename "$dst")" "$link" >> "${UPLOADED:-out/uploaded.tsv}"
      rm -f "$dst"; done
    rm -f out/h.mp4 out/h_silent.mp4 out/v.mp4 out/v_silent.mp4 out/*.pcm
    echo "$d DONE"
  ) || echo "$d STOPPED"
done
