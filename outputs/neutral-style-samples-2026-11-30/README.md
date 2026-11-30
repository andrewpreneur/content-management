# Neutral samples for the short-form cut styles (Nov 30, 2026)

Andrew (Nov 30): "get rid of my videos as the examples, swap in neutral examples." The app's cut-style samples (V1–V8) were
renders of pod1-05 (Andrew's podcast). They are now renders of a neutral stock clip.

- **Source**: Mixkit #2948 "People recording a podcast in a studio" — https://mixkit.co/free-stock-video/people-recording-a-podcast-in-a-studio-2948/
  Licence: Mixkit Stock Video Free License — https://mixkit.co/license/#videoFree (free commercial use, no attribution). Stock actors, not AI, not Andrew or a client.
- The stock clip is 10.2 s and silent. `stabilise.py` locks the camera on the right speaker and plays it forward-back-forward to 21.68 s
  (same length as pod1-05). Voice: ElevenLabs premade voice "Sarah" (`tts.py`, word timings from `/with-timestamps` → `words.json`).
  Not lip-synced: she is talking throughout, so it reads as speech at sample size, but it is not her real voice.
- Spec `neutral.json` (clip `neutral-01`, brand "YOUR BRAND / Podcast", no speaker name), hand-placed `speakers.json` (tools/speakers.py needs the
  missing dfenv). Render: `python3 tools/formats.py outputs/neutral-style-samples-2026-11-30/neutral.json neutral-01 --formats v1,v2,v4,v5,v6,v7,v8`.
  V3 (retired) needs cut-outs: `cutlist.py` + `cutouts_rembg.py` (rembg u2net_human_seg instead of torchvision) made the cNNNN.webp first.
- App files: 540x960 crf 28 + AAC 96k, poster = frame at 2.0 s 270x480 (same as before), Storage bucket `library`, `editing-samples/neutral/<key>.mp4|.jpg`.
  `editing_styles.sample_path/poster_path` point there. Old paths (files kept): `old_paths.json`.
- Watch out: `tools/export_styles.py --samples DIR` would re-point the samples to whatever DIR holds.
