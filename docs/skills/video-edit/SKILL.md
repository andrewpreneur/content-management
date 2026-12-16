---
name: video-edit
description: How every cut is made and checked (word-boundary cuts, no dead air, no clipped words, every clip used). Mirror of the platform house skill (content-hq editskillpure.ts).
---

# Editing talking videos

Every video job follows this. It wins over shortcuts in a brief; the brief wins on WHAT to make.

## 1. Know what you were given
- Transcribe every file first: python3 ~/engine/tools/transcribe.py FILE.mov tr_<n>  (word timings in tr_<n>/transcript.json).
- Sort each file: TALKING (he speaks to camera), B-ROLL (no speech or background sound only: the place, the event, people),
  SCREEN (a screen recording), or a camera/screen pair of one recording. Look at 3 frames of each.
- Write the story order in one line before cutting, e.g. "event B-roll (where I am) → hook → lesson → CTA". B-roll is part of the
  story: it opens the video or cuts in where he names the place; every version uses every B-roll file.

## 2. Cut on words, never by ear or by seconds
- Pick what to keep as word ranges from the transcripts (python3 ~/engine/tools/word_cut.py plan.json --list prints numbered words).
- Make the talking cut with python3 ~/engine/tools/word_cut.py plan.json clean.mp4 --vf "<your 9:16 crop>,scale=1080:1920".
  It starts 0.10 s before the first word, ends 0.20 s after the last, never reaches into a neighbouring word, and shortens any
  pause over 0.30 s (inside a take and between pieces). It writes words.json and joins.json.
- REELS (anything vertical / short form) add --reel (Andrew, Dec 14: "the audio almost match cuts whenever it splits"): each clip is cut
  0.04 s before its first word and 0.06 s after its last, so one sentence runs straight into the next with no silent beat at the
  join, and the video starts the instant he starts talking (no quiet lead-in). Pauses inside a take go down to 0.12 s; only the
  very end keeps 0.25 s. It should feel like it's almost cutting him off, but never clips a word: cut_check --expect proves that.
  --reel also moves each edge to where his voice really starts and stops (transcript word times can be off by 0.4 s), so
  trust it over the transcript. Long form: leave --reel off (the default padding is right there).
- Never trim a clip by a fixed number of seconds, never cut inside a sentence you keep, never leave the CTA hanging after a
  silence: the call to action follows the last line within 0.3 s.
- A sentence is kept whole or dropped whole. If a take has a mistake, use the clean retake of the WHOLE sentence.

## 3. Check the sound before making any version
- python3 ~/engine/tools/cut_check.py clean.mp4 --expect words.json --joins joins.json --logic logic.json
  FAIL on: any silence over 0.45 s (the very end may rest 0.6 s), a join inside a word, or the cut transcribed again missing
  planned words (cut-offs show up here). Fix the plan and cut again until it prints "ok": true. Never report a version made
  from a cut that failed.
- Then listen to the first 5 s, every join and the last 5 s yourself.

## 3b. Read it through: does it make sense? (Andrew, Dec 14: "this is how I run my ads… then paste this URL". The step before
   "then" was cut, so it made no sense)
- word_cut.py writes readthrough.txt: the whole cut as text, then every join with the words on each side and the words that
  were CUT just before the next part. Read all of it as a viewer who never saw the raw video. Every step must be there and in
  order (go to → copy → paste → click), nothing may refer to something cut ("then", "so", "that", "it", "this one"), and
  every "here's how" must get its how.
- A part that starts with then / so / and / but / because / also / next… right after a cut is flagged. Put the cut lead-in back
  (usually the step or sentence just before it), or, only when it truly reads fine, set "lead_in_ok": "<why>" on that segment.
- cut_check.py … --logic logic.json fails on any flag left. Write the read-through's story in one line in your report.
- With separate camera + screen files, the screen must show the step being said (the website, the copy, the paste) at that moment.

## 4. Versions
- Every version is made from the checked clean.mp4. Captions come from words.json (word-accurate). Music never starts a gap.
- Check every FINAL version too. With a music bed under him, the loudness check can't hear his pauses (the music fills them), so run
  cut_check.py FINAL.mp4 --music --expect words.json (pauses judged from the word timings, words re-heard). Without music, the same
  command as for clean.mp4.
- Sound and picture must stay in sync after every join: word_cut.py renders the whole cut in one encode (joining separately
  encoded pieces drifted up to 0.5 s). Never join pieces yourself with the concat demuxer; if you must, re-encode in one pass.
- No moment may play twice (Dec 15, Skydive v3: two pieces of one take overlapped and "Seriously" / "computer" played twice in all
  34 versions; stills and cut_check missed it). Run python3 ~/engine/tools/rep_check.py on clean.mp4 AND on every FINAL: video_ok and
  audio_ok must both be true. A repeat = re-cut it, never report it. word_cut.py now refuses to start a piece inside the one before it.
- Report the story order, which file went where, and cut_check's and rep_check's results in the summary.

## 5. Watch every frame before you report (Andrew, Dec 15: "we need to be looking at the whole reel, each frame, everything that's
## showing in every single second")
Stills at a few times are not a check. For EVERY version, before reporting:
- Contact sheet at 2 frames per second for the whole video (python3 ~/engine/tools/frame_sheet.py FINAL.mp4 sheet.png), and LOOK at it.
- Hooks start on a real first word. The first word heard is the start of a sentence: never "and", "but", "so", "which", or the tail of
  the last word from another take (choppy start). Trim to the exact word onset and check the first 0.3 s has no other sound.
- Pointing / out of frame: when he points, looks or moves his head out of the frame, something goes where he points: the thing he
  names (a logo when he says the product's name, the screen he means) or a short caption. Never leave the space he points at empty.
  Use the regions (andrews-components tools/frame_regions.py: face, hands, pointing, free space) and never cover screen footage.
- Dead space: no second where the picture is empty or idle (a still screen, nothing happening) while he talks. Use the busiest
  matching B-roll (motion-measured), and the thing he names.
- Text: every on-screen headline/caption is readable, inside the safe area, not on his face, spelled right, and matches what he says.
- Audio: no doubled word, no stutter, no choppy start or end (rep_check.py, cut_check.py, and transcribe the first 3 s and every join).
- Write one line per version in the report: pass, or what failed and how you fixed it. Never report a version that fails.

## 6. Trial reel sets: 20, built on the strong hooks (Andrew, Dec 15)
- 20 versions per video unless told otherwise. Find the 4 strongest opening hooks (spoken AND visual), 5 versions each.
- Within one hook, change only small things: the text hook (the on-screen headline), speed (3% / 5% faster or slower), zoom in / out.
- A good spoken hook is a whole, strong sentence ("It's 26x faster than ChatGPT's browser agent", "This is Skydive", "I genuinely
  can't believe how fast it's moving around my computer"). A screen/B-roll opening needs a text hook on it ("Skydive is insanely fast").
- Hooks can be spliced: a strong line from later, then straight into the real opening ("It's 26x faster…" → "This is Skydive").
- Post caption for every version: starts with "Comment <KEYWORD> below to …" + ⬇️ arrows, one short line, then hashtags.
- The app's plan (the `&shotstyle=1` answer) lists the 20: each entry has `hook` (which of your 4 hooks) and `headline` (hook × 2 +
  wording: write TWO text hooks per hook, in order hook 1 A, hook 1 B, hook 2 A…). The brand's size can cut it to 3 hooks × 4 (12) or
  2 × 4 (8). Make one cut per hook (hook1.mp4 … opening on that hook, with hook1_words.json) and list them in hooks.json
  `[{"src","words","kind":"spoken"|"visual","line"}]`; `python3 ~/engine/tools/simple_variants.py … --hooks hooks.json` renders every
  simple entry from its own hook's cut (speed 1.03 / 1.05 / 0.97, zoom 1.12 / 0.9 all work). Report attrs.hookKind on every version.
- **3 to 5 of the 20 are high-motion versions, selfie videos too** (Andrew, Dec 15: "we don't prioritize the crazy animations, but we
  still want some… even selfie-style videos should have 3 to 5 versions with the super crazy cool animations for testing"). In the
  plan they are `heavy: true`, ids `motion-1` … (attrs edit "motion"), spread over the best hooks (two on hook 1, one each on hooks 2
  and 3 in the full plan; 1 in 8, 2 in 12). They are never optional and never a simple version with a zoom. High motion means ALL of:
  - animated scenes from the edit kit's scene library (andrews-components `catalog/scenes.json`, via the app's planner `&plan=1` and
    `tools/ysa_edit_render.sh auto-edit`) that diagram what he says, about one every 5-8 s, in the entry's style family (brand /
    concept-panels / neon-ad);
  - kinetic type on the key words (type stack, depth word, pixel word, word-by-word captions);
  - 2-4 B-roll cut-ins from the brand's B-roll folders where he names a place, thing or result (never over the first 2 s). The kit's
    render takes no B-roll: overlay them on the finished file with ffmpeg, picture only, his voice untouched;
  - camera punches / shakes on the emphasis words (the planner's camera moves);
  - a sound pass under his voice: whooshes, hits and risers on cuts and scene changes (the planner's cues, `ysa_edit_join.sh` mixes
    them with `edit_mix.py`; house sound library when offered). The join always adds a quiet music bed (Mixkit 525).
  Graphics never cover his face or screen footage, captions stay readable, and §5 applies frame by frame. Versions with the same hook,
  wording and family share one render; their speed / zoom changes go on afterwards with ffmpeg. If a motion version's contact sheet
  looks like a simple version, it isn't done.

## 7. Save the parts (Andrew, Dec 15: "when it clips something up, it should have those clips stored… so if we want to just throw the captions onto it, we can")
Every revision starts from these, never from the raw takes. Keep them in one flat work folder with these names:
- clean.mp4 + words.json + joins.json: the checked talking cut and its timings (+ takes.json: other takes of the opening line).
- base.mp4: the caption-free, text-free render (every cut, zoom, B-roll and graphic, but no captions and no on-screen text). Burn
  captions and text on top of it as the LAST step, so new captions or a new text hook is one burn, not a re-edit.
- clip-*.mp4 / broll-*.mp4 + clips.json [{file, source, in, out, at, role}]: every piece you cut in and where it came from.
- captions.json (word-timed) + the .ass/.srt you burned; plan.json (edit plan, overlays, regions); text.json (headline / hook text:
  words, font, colour, box, position, times); end cards, logo / overlay images, music.mp3 / sfx-*.
- recipes.json: one per finished version {key, label, driveId, base, uses, changes}; changes = only what makes it different
  (hook text, speed, zoom, opening, captions on/off, font, colour).
Then: python3 ~/kit/tools/save_parts.py WORK_DIR --url '<report address>' --key '<x-ycs-run-key>' > project.json uploads them all
(&file=, ≤50 MB each; bigger → Drive, listed in parts.json as "drive:<id>") and prints {"project": …}: put it in your report as
data.project (one per clip in data.projects).
When input.json has `parts` (a revision): download only what you need from parts.urls and change only the layer asked for: captions
→ re-burn on base.mp4; hook text → text.json + re-burn; new opening → cut it and join it to clean.mp4; a cut fix → fix clean.mp4 once
and re-run every recipe. Report data.project with the changed parts only. Parts missing → say which (data.partsMissing) and rebuild.
