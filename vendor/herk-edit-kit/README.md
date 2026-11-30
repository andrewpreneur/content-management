# Herk Edit Kit (vendored)

- Source: https://github.com/nateherkai/herk-edit-kit · commit `10511e5af86fc47756ea89803b397422e2d89284`
- License: MIT (`LICENSE`) + the kit's own use permission (`licenses/PIPELINE-USE-PERMISSION.txt`: use, copy, modify, share, personal or commercial videos; keep the notice). HyperFrames parts are Apache-2.0 (`licenses/HYPERFRAMES-LICENSE`). Read `THIRD_PARTY_NOTICES.md`: "Vox", "Kallaway", "Infinite" are aesthetic reference names only. Card placeholder names/stats must be replaced before publishing.
- Credit in the app: "Styles from Herk Edit Kit by Nate Herk (MIT)".

**One line:** Nate Herk's HyperFrames + GSAP editing kit for Claude Code: a measured short-form house style (split / full B-roll / punch-in, boxed caps captions), 406 motion-graphic cards in two styles (Vox Explainer, Kallaway dark glass), two scene templates, and the short-form-edit / cut-silences / cut-mistakes skills.

Taken: `docs/` (EDITING-PLAYBOOK with the measured house reel numbers), `style-library/` (cards as HTML/CSS + registry.json; preview MP4/PNG left out), `style-templates/`, `scripts/`, the editing skills under `skills/`.
Left out: preview media, the 12 teaching `video-projects/` (they bundle third-party brand fonts), the HyperFrames/GSAP skills (we already have HyperFrames in `vendor/video-skills/`).
Runs headless on Linux: yes (Node 22 + HyperFrames + headless Chrome + ffmpeg). Their transcription defaults to ElevenLabs Scribe; local Whisper or our `tools/transcribe.py` transcript works instead.
Catalog of every style: `docs/short-form-styles.md`.
