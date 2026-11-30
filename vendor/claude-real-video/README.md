# claude-real-video (vendored skills)

- Source: https://github.com/HUANGCHIHHUNGLeo/claude-real-video · commit `951f5b321a13d20e70b4cf3288d2a8fd29049fc4` · MIT (see `LICENSE`, `ATTRIBUTIONS.md`)
- What it is: lets Claude "watch" a video. Keeps only frames that actually change (scene-aware, near-duplicates dropped), packs them into 3×3 contact sheets, adds a timestamped transcript. Runs locally (`pip install "claude-real-video[whisper]"`, CLI `crv`).

## What we took and why
The two skill files, unchanged here. Our adapted version: `.claude/skills/watch-video/` (output paths in our repo, competitor/reference videos, untrusted-content rule).
No code copied: install the published package instead (it is MIT). The paid "crv Pro" is not used.
