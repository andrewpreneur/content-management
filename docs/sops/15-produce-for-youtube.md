# SOP 15: Get a long video ready for YouTube (intro + thumbnail + title) — job `longform.produce` / `longform.opening`

The app sends this to Your Software Agent first (Supercomputers), Claude Code otherwise. One job takes a finished long video
in Drive to: an edited intro, 2-3 thumbnails, 3 titles, a description with chapters, all uploaded/reported. **The person
approves in the app (YouTube Studio → Ready) before anything goes to YouTube. Never upload to YouTube yourself.**
Never edit RAW footage or the source file's audio: everything happens on your copy, in the output. Keep the speaker's
words; no AI people (docs/ai-video-rules.md).

`input.json`: `video {driveId, name}`, `options {intro: montage|opening|none, style, title, montage{…} | opening{…}, notes}`,
`style` (brand style: palette, fonts, pack), `stylePack` (link to `style-<pack>.tar.gz`; saassuite = the Skool explainer look),
`toolkit`, `drive {url, secret}`. Send progress as you go (`&progress=1`, `{text, percent}`): it shows in the app.
**Pre-approved: no estimate or preview checkpoint.** Go straight through and report once.

## 0. Get the video (fast)
```
export DRIVE_UPLOAD_URL=… DRIVE_UPLOAD_SECRET=…          # from input.json drive
python3 tools/drive_fetch.py <driveId> source.mp4          # 24 parallel reads, ~10 MB/s (2 GB in ~3 min)
ffprobe source.mp4                                          # size, fps, duration
```
4K source: make a 1080p work copy for analysis (`ffmpeg -i source.mp4 -vf scale=-2:1080 -c:v libx264 -preset veryfast -crf 20 -c:a copy work.mp4`)
but cut the final from `source.mp4` at its own size and frame rate.

## 1. Transcript and layout
`python3 tools/transcribe.py work.mp4 tx/` (word timings). `python3 tools/longform_layout.py work.mp4 --json layout.json`
(where the full-screen opening switches to speaker + screen).

## 0. The look
Read `docs/edit-style-lock.md` first. Every edited file must pass `python3 tools/style_check.py` before upload; report
`data.styleCheck`.

## 2a. intro = `montage` (podcast style, e.g. a coaching call)
**A montage is NOT an edit of the video's beginning.** It is a cold open of the best 6-10 hooks found anywhere in the
WHOLE video (spread across the runtime, at most one from the first 5 minutes), cut tight with music and sound, then a
transition, then the ORIGINAL video from 0:00, untouched. Final = [montage] + [transition] + [full original].
- Pick moments that are **hooky, dramatic and positive**: a bold claim, a result with a number, an "aha", a laugh, a
  question that makes you want the answer. No moment that needs context, no complaints about a client, no mid-word cuts.
  Mix speakers if it's a call (the guest's wins are great hooks).
- `python3 tools/montage_intro.py --video source.mp4 --transcript tx/transcript.json --out montage.mp4 --length <L> --intensity <I>
  [--no-captions] --mixkit <track> --style style.json --title "<title>" --avoid 0-<intro end> --prepend-to source.mp4 --full full.mp4`
  - `feel` podcast → intensity 3, dramatic → 4, upbeat → 4. Length default 45 s.
  - Music: options.music, else a dramatic/cinematic bed (Mixkit cinematic or epic tag pages; fallback #140 Cyberpunk City,
    #723 Other World). Check the licence line in MUSIC.md. Bed ducked well under the voice.
  - Sound: a soft whoosh/impact on cuts (the tool does it), a **riser into the title card and a whoosh + quick white dip
    (or zoom-blur) into the first frame of the video** — the transition must land on the video's first word, not mid-sentence.
- Calls: run with `--plan-only` first, look at each `montage.mp4.pick-<start>.jpg`, and write `crops.json` with the face tiles
  for each pick (`"x,y,w,h,faceX;..."` in source pixels) so only faces show, side by side, never the call app. Then render
  with `--crops crops.json`. Shared-screen moments are skipped automatically.
- Open `montage.mp4.picks.json`, drop weak or context-needing bites, rerun. Watch the montage end to end once, then
  `python3 tools/style_check.py montage.mp4 --out check.jpg` (must pass).

## 2b. intro = `opening` (the video's own start, edited with motion graphics — the Skool look)
The first part of the video (until the layout switch in layout.json, or `opening.seconds`, ending on a full sentence;
usually 30-60 s) becomes a tight, designed opening; the rest of the video is untouched.
1. Base edit: `python3 tools/intro_edit.py --video source.mp4 --transcript tx/transcript.json --start S --end E [--crop …|--tiles …]
   --title "<title>" --sub "<one line>" --style style/tokens.json --height <source height> --out base.mp4`
   (cuts fillers and long pauses, punch-ins per sentence, captions in the pack's look). Captions: white pill, active word in the accent.
2. Motion graphics: unpack `stylePack` (`curl -sSL "$URL" | tar xz` → `style/`: STYLE.md, lib.js, example/, fonts/). Read
   STYLE.md and look at reference/ first. Pick `opening.graphics` beats (default 5) where the speaker says something concrete:
   a number, a step, a tool, a promise, the "you'll learn" list. For each beat build one scene in the pack (copy a scene type
   from example/scenes2.js: stat card, checklist, floating UI card, logo row, title) 2.5-4 s long, timed to the words.
   - Layout: **half screen** (speaker kept on one side at ≥50% of the frame, the card on the other) or a full-frame cutaway
     ≤3 s while the voice carries on. Never cover the face; never more than one busy moment.
   - Render the scenes with `node tools/explainer_render.mjs page.html graphics.mp4 30 2 3` (`bash tools/explainer_setup.sh`
     once) at the SOURCE height (4K: render 2160 so text is sharp), then composite onto base.mp4 with ffmpeg (overlay at the beat times).
   - Sound: soft whoosh into each graphic, a UI click on card events, a quiet cinematic bed (~90 bpm) under the opening only,
     fading out where the untouched video starts. -14 LUFS on the output.
3. Join: opening + source from E to the end, same size/fps, one re-encode (libx264 CRF 18, AAC 256k). Check the join ±2 s by ear.

## 2c. intro = `none`
Skip to 3; `full` = the source video.

## LOOK before you upload (both intro types)
`ffmpeg -i intro.mp4 -vf fps=1/3,scale=480:-2,tile=4x3 -frames:v 1 sheet.jpg` and actually look at it: faces in frame, no black
bands, captions one line and in reading order, graphics on-brand (pack colours, accent used once per frame), text readable on a
phone. Fix and re-render before uploading. Say in `notes` what you checked.

## 3. Thumbnails (3 options): made WITH CODE from the brand's kit (Andrew, Nov 30)
**Why this changed:** the first 6 uploads used frames grabbed from the video in a generic look and ignored the reference
thumbnails Andrew picked. Never again: **no video frames, no AI image model, no layout you invented.**

**The process (Andrew, Dec 1: "it wasn't pulling from our most recent thumbnails"). Do these 5 steps in order, every time:**
1. **Family = his LATEST thumbnails ranked by how they performed.** `python3 tools/thumb_compose.py recent --work th` pulls
   his long-form videos from the last 30/60/90 days (`posts`), ranks them by views per day since publish, downloads the
   thumbnails to `th/recent/` and draws `th/recent_sheet.jpg`. Weight the top 3 most; each concept follows one of the top
   performers (`ref = "yt:<videoId>"`). The older thumb_assets references are a fallback only.
2. **Content first.** Read the video's intro (first ~40 s: `result.beats`, transcript, chapters). Write the ONE idea the
   thumbnail must get across, in plain words, before any design (e.g. "you fail selling GHL because of you, not the software").
3. **Tone.** Serious / funny / sad / shocked, from the video itself. Pick a real headshot whose expression matches the tone
   (docs/thumbnail-hosts.json `pose`), even if the reference you follow shows a different expression.
4. **Design.** 2-4 words, huge, readable at 320x180; one hero object that shows the idea; lit background, glow, rim light,
   high contrast; the look and scale of that top performer.
5. **Side-by-side check** against that top performer (step 3 below) and redo until it belongs to the family.
Worked example: tools/thumb_examples/fail_vs_2026-12-01.py.
In the app, jobs now hand you all of this in input.json `thumbKit`: `recent` (ranked top performers), `liked` (follow these:
Andrew's thumbs up / 4-5 stars), `avoid` (his thumbs down / 1-2 stars, with notes), plus `intro` (the video's opening beats).
Cite `ref: "yt:<videoId>"` for a recent one or the liked thumbnail's id.

`input.json thumbKit` = `references` (his proven thumbnails, with ids), `headshots` (real photos of him, transparent cutouts
first), `logos` (approved only). Use exactly these.
1. Write 3 concepts (`data.thumbConcepts`, each with `ref` = the reference id it follows, a different reference each).
   Headline 3-5 words that ADD to the title (never repeat it), one word in the yellow box. Truthful: only what the video shows.
2. If the app says it renders them (brief: "Don't render images"), stop here. Otherwise compose them:
   ```
   python3 tools/thumb_compose.py setup --work th && python3 tools/thumb_compose.py kit --work th --input input.json
   # crop the logo icon you need from th/logos/* into th/<name>.png (approved logos only)
   # write th/concepts.py with add(...) per thumbnail (copy the closest one from tools/thumb_examples/*.py)
   python3 tools/thumb_grade.py hs --work th <cutout ids you use>         # FACE GRADE (Dec 9): exposure, local contrast, colour, eyes, sharpen, rim
   python3 tools/thumb_compose.py render --work th th/concepts.py        # write 6-10 candidates, not 3
   python3 tools/thumb_grade.py qa --work th                             # face numbers vs the reference targets; soft/dark/flat/small faces fail
   python3 tools/thumb_compose.py compare --work th                      # REQUIRED side-by-side, see step 3
   python3 tools/thumb_grade.py judge-request --work th --refs <top ref ids> && POST th/thumbcheck.json to <report url>&thumbcheck=1 → th/judge.json
   python3 tools/thumb_grade.py rank --work th --keep 4                  # th/ranked/1..4.jpg + th/ranked_sheet.jpg
   python3 tools/thumb_compose.py report --work th   # ranked order + grade numbers per thumbnail; refuses without qa.json passes
   ```
   For each concept, copy the reference's layout: where the host stands and how big (head 50-63% of the frame height,
   top of head near the top edge), text size/placement/colour (white Montserrat Black or Anton, cap height 130-190 px, i.e.
   one line spans 40-90% of the width; one word yellow or yellow-boxed or struck with a red X), background (LIT: bright blue
   radial glow, navy with blue/green glow, or light grid / whiteboard; never flat dark navy), the hero object type (glossy app icon, phone with bubbles, notification cards, whiteboard,
   chart), and the host's expression from the reference (shocked / pointing / skeptical / smiling): pick the headshot cutout
   with that expression (docs/thumbnail-hosts.json lists the measured cutouts and their poses).
3. **Side-by-side check (Andrew, Nov 30: "not anywhere close to the references").** "Passes the rules" is not enough; it
   must look like the reference family. `compare` writes `th/compare/<key>.jpg`: reference | ours at 640x360 and again at
   320x180 (phone size), plus brightness/contrast/saturation numbers for both. LOOK at every sheet and score 1-5:
   layout (same positions), scale (head + headline as big), lighting (lit bg, glow, rim light), contrast, small (reads at
   320x180). Any score under 4 → fix and re-render. Also: text fully inside the frame, nothing crossing the face,
   bottom-right corner clear, 3 options clearly different. Write `th/qa.json` {key: {layout, scale, lighting, contrast,
   small, pass, note}}; `report` refuses any thumbnail without a pass. When saving to the app, put
   `meta.qa = {ref, refTitle, pass: true, by: "side-by-side check", scores}`. Worked example: tools/thumb_examples/fail_vs_2026-11-30.py.

   **What the reference family shares (18 refs, measured Nov 30):** huge face (half the frame or more) with a strong
   expression (shocked, open-mouth smile, skeptical smirk) and a hand pointing at / presenting the hero; 2-4 word headline,
   white, very heavy, often half behind his head; ONE glossy 3D hero object (app tile with gloss + glow, phone with bubbles,
   Stripe-style notification stack, whiteboard, chart line ending in a circle); lit backgrounds (blue glow, blurred studio)
   with high contrast; small white pills or labels for brand names; red X / strike for "no more X".
4. Report `data.thumbnails` [{headline, ref, headshot, logo, layout, why}] + `images` in the same order (`th/report.json`
   has both). The app rejects any image that doesn't name a reference + a real headshot (`kitThumbCheck`).

**Face grade + ranking (Dec 9, Andrew: "the contrast on the image of our face, the glow, the brightness; the actual editing of
the face doesn't look great").** Measured on 22 reference thumbnails vs 18 of ours (tools/thumb_grade.py measure, targets in
docs/thumbnail-grade-profile.json, tutorial vs podcast): our faces were darker (L* 50 vs 59), flatter (local detail 4.1 vs 5.6),
much softer (sharpness 101 vs 543, i.e. video frames), smaller (face box 38% vs 48% of the height), and blended into the
background (face minus background L* 6 vs 29). `thumb_grade.py hs` fixes the cut-out before it goes in the page (clean edges,
exposure + face dodge to the target, CLAHE + clarity, skin-safe colour, eyes/teeth, unsharp, rim light); the page adds the glow
+ shadow (`.host`) and `vig` (vignette under the person, never over text). Make 6-10 candidates, run `qa` (a face below the
references' lower quartile on exposure, detail or sharpness, or too small, fails: use a sharper headshot or a bigger crop),
then rank: pairwise "which would you click" vs the top references (`&thumbcheck=1` with `"rank": true`; the app adds vidIQ's
thumbnail score when the workspace has vidIQ credits) + the face numbers. Keep the top 3-5, numbered. Report each with
`grade` (cutout before/after, final numbers, rank) so the job report shows the numbers. Example: tools/thumb_examples/aios_ep1_2026-12-09.py.
A soft headshot can't be graded sharp: f70dfc98 (arms crossed, 862 px) fails "face soft" at any size; ask for a sharper one.

**Podcasts are different (Andrew, Nov 30):** no headshots. Pull sharp 4K frames of the people IN that episode
(`ffmpeg -ss T -i http://127.0.0.1:8765/<driveId> -frames:v 1` through tools/drive_range_proxy.py), crop 2-4 face tiles with
expressions, add the guest name/company and a 2-4 word hook from the episode, in a reference layout (Day 3 Clients cards,
Sales 101 big words behind a row of faces, Stop Green Texts split, LevelUp light grid). Only people who are in it. Report
`headshot: "episode"`. Worked example: 15 podcast thumbnails in Drive "2026-11-30 thumbnails (references)".

The app never swaps a thumbnail that's already live on YouTube: Andrew presses "Use on YouTube" on the option he likes.

## 4. Titles, description, tags
- 3 titles ≤ 60 characters: clear payoff + curiosity, true to the video, no ALL CAPS, no emoji spam. They pair with the thumbnails.
- Description: 2-line hook, 3-5 "in this video" bullets, **chapters** from the transcript (first one `00:00`, include the intro),
  then the brand's links if input.style or notes has them. 10-15 tags.

## 5. Upload and report
`python3 tools/drive_upload.py put "_ENGINE/02-review/Ready for YouTube/<video name>" full.mp4 intro.mp4`
Names: `<name> - ready for YouTube.mp4` (full) and `<name> - intro.mp4`. Then report:
`data {full {driveId, name}, output {driveId, name} (the intro alone), introType, seconds (intro length), titles [3], description,
tags, thumbConcepts [3, each with ref], thumbnails [{headline, ref, headshot, logo, layout, why}], notes}` + `images`.

## Kind `longform.opening` (opening only, no thumbnails/titles)
Steps 0, 1, 2b, look, upload; report `data {output, full, seconds, beats [{t, text, graphic}], notes}`.

## Kind `youtube.push` (after the person approves)
The app opened the YouTube upload; you only move bytes: `python3 tools/drive_fetch.py <driveId> video.mp4` (or reuse the file
if you still have it) then `python3 tools/yt_push.py --session "<upload.session>" --file video.mp4` → report `data {videoId}`.
