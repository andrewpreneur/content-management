# video-use (vendored)

- Source: https://github.com/browser-use/video-use · commit `43cfc566833548093455c9d4a46bd69913b7e552` · MIT (`LICENSE`)
- **One line:** a Claude Code skill + Python helpers that cut filler words and dead air, auto color-grade (presets subtle / neutral_punch / warm_cinematic, or per-clip auto), add 30 ms audio fades at every cut, burn 2-word UPPERCASE subtitles and render overlays (HyperFrames/Remotion/Manim/PIL), then self-check every cut.
- Taken: `SKILL.md`, `install.md`, `helpers/` (grade.py, render.py, transcribe*.py, timeline_view.py), `skills/manim-video/`.
- Runs headless on Linux: yes (Python + ffmpeg). Transcription calls ElevenLabs Scribe (`ELEVENLABS_API_KEY`); swap in our `tools/transcribe.py` to stay free.
