# FavStash Creator Skills (vendored)

- Source: https://github.com/alisadiq-ai/favstash-ai-video-editing-skills · commit `aa174266f64b28c5f28efb0664195faec7af9c25`
- License: Apache-2.0 (`LICENSE`); bundled Montserrat font is SIL OFL 1.1; film-style guides partly adapted from MIT material (notice travels in `skills/3-styles-animated/film-styles/NOTICE.md`). See `THIRD_PARTY_NOTICES.md`.
- Credit in the app: "Styles from FavStash Creator Skills by Ali Sadiq (Apache-2.0)".

**One line:** 16 Claude skills that edit Reels/TikToks/Shorts on your machine: one base editor (edit-video) plus 5 on-camera styles (adaptive glass, breakout card, paper grid, text over footage, 33 named motion effects), 99 animated film looks, animated explainer, product motion ads, cartoon/3D characters and a stream clipper.

Taken: `skills/` (text, scripts, fonts), README, notices. Left out: preview images/videos and the sample cartoon characters (a likeness of the maintainer and the FavStash mascot).
Runs headless on Linux: yes for edit-video and every HyperFrames-rendered style (Node + headless Chrome + ffmpeg). breakout-card's person matte uses Apple Vision on macOS; on Linux pass `--matte` from our `object-separation` skill (SAM 2). The optional publishing step uses the FavStash service: we don't use it (posting stays in GHL/vidIQ with approval).
Catalog of every style: `docs/short-form-styles.md`.
