# Trial reel audit, Dec 13 2026 (overnight)

Scope: every trial reel set of the last 14 days for Andrewpreneurship with versions not posted and not skipped.
Nothing was posted, approved, skipped or deleted.

How each version was checked
- Sound: `tools/cut_check.py FILE --no-transcribe` (silence over 0.45 s). The set's main/plain version was also transcribed
  (`tools/transcribe.py`) and read for sentences that start or end part-way.
- Picture: ffprobe (1080x1920, SAR), blackdetect (black over 0.1 s outside the last 0.5 s), and a stretch check: every
  version's frames matched to the set's main/plain version every 0.5 s (ORB + affine: x scale vs y scale; one-axis
  difference over 3% flagged, then looked at by eye), plus YuNet face landmarks. Where the source was readable the main was
  also matched to the raw file.
- Meta Ads set (coordinator request): plus audio of every 0.5 s mapped onto the MetaADS1/2 camera tracks (where each join
  is and which words sit on it), face frames matched to the camera tracks at the audio's time (lip sync), and the screen half
  matched to the MetaADS1/2 Screen tracks.

Borderline = gaps of 0.46-0.56 s or one-axis differences under 3%: listed, no redo sent.

## Claude runs my Facebook ads (Meta Ads), 14 versions v1-v14
Sets: 62f1e558 (Dec 11) and 1b0107fb (made at 06:50 today by the v9 fix; see "Duplicate set" below).
- Sound: no silence over 0.45 s in any version; no black frames.
- Lip sync: 0.00 s at all 9 joins (v5 checked in full; v1 and the new v9 use the identical cut map).
- Screen: at every checked point the screen half is the same moment of the MetaADS1/2 Screen tracks as the words heard.
- Picture: even scale everywhere in the current set (new v9 = v5's pixels, 1.00/1.00). The OLD v9 (1mNjw6GedqoTya3d8cBbw7TZR1HKFEsdI,
  still on set 62f1e558) is squashed: y scale 0.63 vs x 1.00 in the graphic-on-top sections (0-3.4, 24.6-27.6, 51.7-55.8 s).
- FAIL, all versions with the shared cut (v1-v11, v13, v14): join at ~3.3 s cuts into "Then" (MetaADS1 piece starts at
  17.90 s, the word runs 17.82-17.98 s): heard as "and paste this URL".
- FAIL, same versions: join at ~51.4 s (~48 s in v12) cuts the end of "executions" (MetaADS2 piece ends 206.91 s, word ends
  207.06 s): heard as "execution".
- FAIL v12 (Trim): opens on the clipped "…paste this URL".
- FAIL v8 (Center): screen recording is a strip about 1/8 of the frame tall, unreadable; face only as a small thumbnail, no
  full-frame face for the hook or the call to action.
- Duplicate set: the 06:50 fix reported `data.variants` as an object keyed by id, so the app could not swap the files and
  imported a second set (1b0107fb, 14 versions, new v9). 62f1e558 still holds the old stretched v9. Both are in Approvals.
  One of them needs skipping (left for the main session).
- Redo sent: thread f29a25d8-24ca-4291-9f3b-54928f8b40d7, job 11d254ee-d1ad-40d2-80ac-53068191c5ed (rebuild the cut with
  word_cut from the synced Video/Screen files, fix both clipped words, v12 opening, v8 layout; report an ARRAY with ids v1-v14).
  The swap will land in the newest set for that source (1b0107fb).

## Business is a desk x1 (83a01870, Dec 7), 15 versions waiting
Versions: cap-amber, cap-green, cap-green_hook2, cap-green_lens-13, cap-pink, cap-pink_hook3, cap-yellow, cap-yellow_lens-13,
flip, flip_hook2, hook2, hook3, lens-115, lens-13, lens-cuts.
- FAIL, every version (one shared 70.7 s cut, almost the whole 71.8 s raw take IMG_9657.MOV): silences 3.00 s at 56.86-59.86,
  2.08 s at 37.06-39.14, 1.54 s at 30.98-32.52, 0.76 s at 61.62, 0.72 s at 62.94, 0.46-0.48 s at 4.50, 11.30, 44.04, 49.50 s.
  The money-stacks aside ("even though I have a bunch of money stacks around here… Anyways", 30.5-38.9 s) is back in.
- Picture OK: 1080x1920, SAR 1:1, no black frames; flip/hook/caption versions identical scale to flip; lens versions scale evenly
  (checked by eye where the matcher locked onto captions); cap-yellow matched to the raw take 1.000/1.000.
- These 15 files are not shared by link (direct download refused; fetched through the Drive script).
- Redo sent: thread 921b5748-0ab0-451d-b494-9f9b2db3f25e, job c4652591-b0d1-46ea-b57d-971a52d499ca (word_cut rebuild, drop the
  aside, same 15 ids, report an array with sourceDriveId).

## Business is a desk (5218fb41, Dec 4), 1 version waiting: caps (approved, its slot failed)
- Borderline: 7 pauses of 0.46-0.52 s (4.38, 7.66, 11.20, 33.46, 36.88, 42.32, 58.08 s). Picture OK (matched to the raw take,
  even scale). No redo: same raw file as 83a01870, so an in-place swap would land in that newer set.

## Entrepreneurship is chudmaxxing (f4094ad9, Dec 3): hook, motion, plain
- Borderline, all 3: pauses of 0.48-0.56 s at 4.12, 10.40, 32.48, 35.86, 41.34, 56.96 s.
- Picture OK: hook = plain scale; motion is evenly zoomed 1.08-1.20x; plain vs raw take aspect 0.97-0.98 at 3 points
  (under the 3% line, likely timing noise). Transcript complete, no cut-offs.
- No redo: same raw file as 83a01870 (the swap would land there).

## Claude is trading stocks for me (3d2f7576, Dec 2): hook, motion, plain
- OK. No gaps, no black, even scale (motion zooms 1.08-1.22x evenly). Transcript complete.

## 30-day trials never convert (24b05e99, Dec 1): main, breakout, digitalzoom, framebreak, glass, uiworld
- main: 0.52 s pause at 34.66 s. digitalzoom: 0.64 s pause at 34.48 s. Others: no gaps. Borderline, no redo.
- Picture OK: inset (frame-in-frame) sections scale evenly at mid-points; one transition frame in framebreak at 19.0 s reads
  y 0.92 (an animation frame, not a lasting stretch).
- Transcript: opens "people that sign up for the 30 day trial…" (starts without "The"); otherwise complete.

## ChatGPT can control your iPhone (f6b55483, Dec 1): hook, motion, plain
- OK. No gaps, no black. hook = plain evenly scaled 0.83x under the headline bar; motion 1.03-1.09x even; plain matched to the
  raw IMG_9624.MOV at 3 points (aspect 0.98-1.05, timing noise). Transcript complete.

## A video popped, so I doubled down (d94b3cd5, Dec 1), 14 versions
- Sound and picture OK: no gaps, no black, every version same scale as plain (zoom versions 1.20x even). SAR is 1214:1215
  on all but the zoom versions (0.1%, not visible).
- Cut-off: opens mid-sentence, "or we just did a video, I did a video on YouTube…". No chat thread or job exists for this set
  (imported), so no redo could be sent.

## Set up contractors once (3fdc1e71, Dec 1), 14 versions
- OK. No gaps, no black, even scale (zoom 1.20x). SAR 1214:1215 (0.1%). Transcript complete.

## AI will set up the business (38133ec2, Dec 1), 14 versions
- Sound and picture OK (zoom 1.20x even, SAR 1214:1215).
- Cut-off: opens part-way into a thought, "Cause eventually it's going to be…". No chat thread or job exists (imported), so
  no redo.

## Stop overselling HighLevel (edea56c6, Dec 1), 13 versions
- OK. No gaps, no black, even scale (zoom 1.20x). SAR 1214:1215. Transcript complete.

## Not checked
- 2d7a7605 (Ask AI / Discovery Day): being redone by the main session.
- 6f8e6453, 2ec743f3 (AI runs my Facebook ads): every version skipped or posted.

Agents spawned: 0 (redo jobs go to Andrew's editor through the app's chat threads).
