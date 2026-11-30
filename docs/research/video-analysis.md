# video-analysis (lalal-zzz) — notes only (no code imported)

- Source: https://github.com/lalal-zzz/video-analysis · commit `16ead0e8864e089f52148a1e46fd798cebc64fd7`
- License: **NONE (no license file) — all rights reserved by default. Nothing copied, not even prompts.**

## What it really is
A Chinese-first Skill + MCP server: search and batch-download videos from Bilibili / YouTube / Douyin, pull subtitles or run local Whisper, then have the assistant summarize and compare creators' opinions (examples are stock-market bloggers), saving reports with timestamps.

## Fit for us
Low. We already transcribe (`tools/transcribe.py`), and competitor research runs through vidIQ + our skills. The "follow a fixed list of creators and compare their takes over time" idea is covered by skill `competitor-breakdown`.
