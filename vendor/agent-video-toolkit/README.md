# Agent Video Toolkit (vendored parts)

- Source: https://github.com/digitalsamba/agent-video-toolkit · commit `93aa0d08b150b9e271da66d66ea7f294898c7201` · MIT (`LICENSE`)
- **One line:** Digital Samba's Claude Code video studio built on Remotion (React): templates (sprint review, product demo, release notes, lecture, concept-explainer-short), components (Captions, NarratorPiP, SplitScreen, Terminal, Cursor, DataChart, FilmGrain), 7 transitions, and cloud-GPU voice/image/music skills.
- Taken: `lib/components/`, `lib/transitions/`, `templates/concept-explainer-short/` (9:16, Python-only build, karaoke captions), skills `video-design`, `ffmpeg`, `remotion`, `playwright-recording`, `synthetic-ui-demo`.
- **Remotion license warning:** the Remotion components need Remotion, which is free only for individuals and companies of up to 3 people; a bigger company needs a paid Remotion company license. The concept-explainer-short template doesn't use Remotion.
- Runs headless on Linux: yes (Node + Remotion's headless Chrome, or Python for concept-explainer-short).
