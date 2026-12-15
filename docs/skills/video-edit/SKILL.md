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
