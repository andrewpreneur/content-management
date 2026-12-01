# SOP 19 — Make clips (one long video → edited short-form reels)

Andrew, Dec 1: "Every long video has a separate VIDEO file and SCREEN file in Drive. Use them. Look at my Instagram for the style.
Don't just cut up the YouTube video and drop it in the middle of the screen."
Started from the app (YouTube Studio → **Make clips**, MCP `make_clips`, or automatically after a long video uploads). Runs on
Supercomputers. Results land in Approvals → Trial reels, one set per clip.

## 0. What the job gives you (input.json)
- `video` = the finished long-form edit (Drive id, name, seconds). Use it for the TRANSCRIPT and to pick moments only.
- `tracks` = `{camera, screen, alt}`: the separated camera file (`<Name>Video.mp4` / `*_SF_VIDEO`) and screen recording
  (`<Name>Screen.mp4` / `*_SF_SCREEN`). These are the pictures you edit with. `null` → crop the finished edit (face for talk,
  screen region for demos), never the whole 16:9 frame letterboxed in a vertical video.
- `references` = the brand's Instagram accounts with their most-played reels (`video` = direct file link, `url` = reel page).
- `style_picks`, edit rules, `toolkit` (this kit), `drive` (Drive access: `DRIVE_UPLOAD_URL` / `DRIVE_UPLOAD_SECRET`).

## 1. Study the style (required, before editing)
Download 3–5 of the most-played reference reels (`python3 -c` urllib on `video`, or yt-dlp on `url`). Contact sheet each
(`ffmpeg -vf fps=1,scale=270:-1,tile=6x4`). WRITE `style.md`: caption font / size / colour / position / animation, how face
and screen share the frame (split top/bottom, inset, full-screen cut-ins), hook card style, colours, cut pace, music feel,
end card. `tools/ref_analyze.py` helps. Every clip must match this, not a template.

## 2. Transcribe + pick
`tools/transcribe.py` on the finished edit → `tools/clip_finder.py transcript.json OUT --min 20 --max 45 --top 20` → READ the
candidates and choose the asked number of moments that stand alone (hook in the first line, a payoff, no "as I said").

## 3. Map to the tracks
The finished edit has retakes cut, so its times differ from the camera/screen files. Transcribe the camera track once and
find each chosen clip's first and last words in it (word match, not time math). Camera and screen recordings start together
unless the audio says otherwise: confirm with a 30 s audio cross-correlation of the screen file's audio (if it has any) or
the first scene change. Cut both tracks to the same range.

## 4. Edit (one machine per clip)
9:16, 1080x1920, 30 fps. Face from the camera track is the main picture (crop to the person, eyes in the top third, use
`tools/frame_map.py` + `tools/safezone.py`: nothing on the face, nothing in Instagram's dead zone). When he talks about
what's on screen, show the screen recording zoomed to the part he means (split, inset or full, as the references do).
Motion graphics that EXPLAIN the point (cards, numbers, simple diagrams), made with code from the kit's skills
(`vendor/favstash-skills/.../animated-explainer`, `format_engine.py` cards); no AI picture of the person. Captions in the
brand's style from step 1. Cut dead air. End on his CTA or "follow for more".

## 5. Sound
Voice at -14 LUFS, true peak under -1 dB. Music: a real licensed track in the mood of the brand's reels (Mixkit, the brand's
`music_library`), ducked under the voice. NO thin generated "techy" beds. In the report, suggest an Instagram trending sound
per clip (title + link) so it can be swapped in on the phone.

## 6. Versions
`tools/reel_variants.py` / `one_to_fifty.py` on each edited cut: 3 hooks, hook colour, captions on/off, zoom, music on/off,
layout (split vs inset). Upload to Drive `<brand> clips/<date>/<video>/<clip>/`.

## 7. Preview, then the rest
Send ONE finished clip as a preview (`&preview=1`) and wait in the chat for OK or notes. Save your working folder to Drive
`_work/<job id>` before waiting (a new session may pick up the answer). Then make the rest.

## 8. Report
`data.clips = [{title, caption, hooks, sound:{title, link}, source:{camera, screen, start, end}, main:{driveId},
versions:[{id, driveId, attrs:{captions, hook, hookColor, zoom, music, layout, format}, hookText}], project}]`
(`project` per SOP 14 so each clip opens in the editor). Captions: his voice, plain words, no em dashes. Never post.
