# SOP 17: Reel variants (one talking-head short → ~14 test versions)
Job kind `reel.variants`. Andrew, Nov 30: every talking-head short goes out in several versions so the platform learns,
per account, what works. The platform tracks the `attrs` below; keep their keys exactly.
Read `docs/edit-style-lock.md` (white text only, the white hook card is the one allowed box), `docs/brand.md` (voice) and
`docs/ai-video-rules.md` (no AI talking heads; these variants never add AI picture).

## Input (`input.json`)
`{driveId, brand, base?, hooks?: [3 lines], transcriptDriveId?, mix?: {hook, meat, cta?} (driveIds), music?: mixkitId|false}`.
The reel must be the CLEAN finished cut: picture edited, NO burned-in captions or text (e.g. `reel.py --clean`). If it
already has text on it, stop and report `status: "failed"`, `summary: "needs the clean cut (no captions)"`.

## 1. Get it
```
export DRIVE_UPLOAD_URL=… DRIVE_UPLOAD_SECRET=…        # from input.json drive
python3 tools/drive_fetch.py <driveId> work/reel.mp4
python3 tools/transcribe.py work/reel.mp4 work/t        # skip if a transcript came with the job
```
Look at 3 frames (`ffmpeg -ss 2 -i work/reel.mp4 -frames:v 1 f.jpg`): vertical, one speaker, no text on it.

## 2. Hooks
If `hooks` is missing, write 3 from the opening sentence(s) of `work/t/transcript.txt`: on-screen text, ≤ 8 words each,
Andrew's voice (direct, plain words, a number or a turn, no em dashes, no hype words). Hook 1 = the strongest; 2 and 3
take different angles (result, problem, curiosity). Run them past the `ig-human` checks.

## 3. Variants
```
python3 tools/reel_variants.py work/reel.mp4 work/out --transcript work/t/transcript.json --base "<base>" \
  --hook "<1>" --hook "<2>" --hook "<3>" --drive-id <driveId> --sheet --check \
  --upload "<brand> variants/<YYYY-MM-DD>/<base>"        # --no-music if the reel already has music
```
`--upload` sends each file to Drive as soon as it is made (tools/drive_upload.py, inside `_ENGINE/02-review`), writes its
`driveId` into variants.json and deletes the local mp4 (cloud disks are small; `--keep` to keep them).
Makes `plain, cap, cap_hookW, cap_hookB, cap_hook2, cap_hook3, cap_zoom`, each also `+music` (14 files; ~20-35 s per
picture for a 30 s reel on a busy 4-CPU box, the +music twin is a remux),
`variants.json` and `contact.jpg`. Open `contact.jpg` and look: hook readable and above the face, captions in the lower
area and never on the face, zoom keeps the head in frame. Every `styleCheck` must pass. All files share one level:
-14 LUFS for every reel (Dec 1: one gain, plus a fast transparent true-peak limiter (true peak under -1 dBTP) only when a few peaks would stop the gain short; no compression of the voice otherwise).

## 4. Optional: hook / meat / CTA mixes (`mix` in input)
```
python3 tools/hmc_split.py split work/reel.mp4 --transcript work/t/transcript.json --out work/split.json
python3 tools/hmc_split.py mix work/mix --hook a.mp4 --meat b.mp4 [--cta c.mp4]   # or --all a.mp4 b.mp4 c.mp4
```
Only mix takes of the SAME speaker and topic (e.g. one idea filmed with 3 spoken hooks). Watch each join. A mix is a new
reel: run step 3 on it with `--transcript work/mix/<name>.transcript.json`, and add its `attrs` (hookFrom, meatFrom,
ctaFrom) to each of its variants.

## 5. Report
variants.json and contact.jpg are uploaded too (ids under `files`). Mixes: upload them the same way
(`python3 tools/drive_upload.py put "<folder>" file…` prints `uploaded <name> https://drive.google.com/file/d/<id>/view`).
Report (progress POST every 10 min while rendering):
`{"status":"done","summary":"14 variants of <base>","data":{"base":"…","folder":"<brand> variants/<date>/<base>",
"hooks":[…],"variants":[{id, file, driveId, attrs:{captions, hook, hookColor, zoom, music}, hookText, lufs}],
"mixes":[…]?, "styleCheck":{"pass":true}}, "images":[{"base64":"<contact.jpg>"}]}`.
Nothing is posted. Each variant goes to the review queue; Andrew approves before anything goes live.
