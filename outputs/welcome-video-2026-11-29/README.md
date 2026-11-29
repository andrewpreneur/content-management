# Your Content System: welcome video (Nov 29, 2026)

Onboarding welcome video for the first onboarding screen. Pure motion-graphics explainer: no AI face, no AI Andrew. The voice is a stock ElevenLabs narrator.

| File | What it is |
|---|---|
| `your-content-system-welcome.mp4` | 1920×1080, 30 fps, H.264 High + AAC 160k, 79.6 s, 10.7 MB, faststart (ready to serve on the web). −14.2 LUFS, true peak −2.1 dB |
| `your-content-system-welcome-poster.jpg` | 1280×720 poster (40.8 s: one approved post going to all five platforms) |
| `script.md` | The final script, line by line, with the scene for each line |

Drive (current, ink captions): https://drive.google.com/file/d/1c3GBXZpvXax4Be3UlXtqdNiZ5fA2x1il/view, saved as `your-content-system-welcome (2).mp4` in `_ENGINE/02-review/2026-11-29 welcome video/`
Old version with white captions (superseded): https://drive.google.com/file/d/1aT5K_znekRqR4st_0I-yYtEdRxzKdSn1/view

## How it was made
- Style: `saassuite` pack (the Skool look). The engine is copied from `styles/saassuite/example/engine2.js` (same helpers, phrase-anchored scenes, camera, measured `lib.js` motion). It uses 16 new YCS scenes, and each one rebuilds the app UI as floating cards. The look follows the Nov 24/25 corrections: off-white and near-black scenes only, violet used as one small accent per frame, no purple glows.
- Captions: Inter Display Bold, 2–4 words per phrase, no box, no outline and no colour. They are ink `#141418` on the light scenes and white on the dark ones (opening, agency section, end card). The word being spoken is full strength and the rest are dimmed. This is a deliberate exception to the white-caption rule in `docs/edit-style-lock.md`, decided Nov 29 because this is a UI explainer on light backgrounds and readability wins. The first version used white captions and was replaced.
- Voice: ElevenLabs "Chris" (`iP95p4xoKVk53GoZ742B`, the engine's LumeClick explainer voice), `eleven_multilingual_v2`, speed 1.04. Each line was voiced as its own clip, and word timings come from the `with-timestamps` alignment. A Whisper read-back matched the script.
- Sound: ElevenLabs music bed (ambient, 90 bpm) with sidechain ducking under the voice. The SFX kit adds whooshes on cuts, pops and clicks on card events, and dings on approvals. The mix was normalised to −14 LUFS.
- Source: `motion/ycs-welcome/` (`index.html`, `engine.js`, `script.json`, `voice.py`, `mix.py`). Re-render: `node tools/explainer_render.mjs motion/ycs-welcome/index.html out.mp4 30 2 3`, then mux it with `build/mix.wav`.

## Checks
- `tools/explainer_qa.mjs`: PASSED (54 checks: every scene holds for at least 2.4 s, everything sits inside the safe area, and no caption covers a card).
- `tools/style_check.py`: run on the white-caption version against a caption-free baseline, it found yellow 0 and violet 0. Its "box" test flags dark text on light rows in the lower third. That test hit the UI cards (the caption-free baseline scores the same 12/80), and by design it will also flag the ink captions. That is expected for this approved exception.
- A contact sheet of 18 frames was checked by eye, including the first and last frames.

Who owns what next: Andrew approves this (or asks for Andrew's own voice), then it goes into the app's onboarding welcome reel.
