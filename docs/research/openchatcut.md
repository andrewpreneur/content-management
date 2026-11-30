# OpenChatCut — notes only (no code imported)

- Source: https://github.com/0xsline/OpenChatCut · commit `f96502a18e65a09c19324b10feb671bb505056bd`
- License: **AGPL-3.0 — no code copied.**

## What it really is
A desktop multitrack timeline editor with chat agents built in (and an MCP server), so Claude/Codex can make edits that stay editable as real tracks, clips, captions and effects.

## Fit for us
Low for the engine: our edits are code (recipes run by `tools/`), not a GUI project file, and Andrew only approves outputs. Could be useful to a human editor (Cristian) who wants to hand-fix a draft that an agent started.

## Idea worth borrowing
"Every agent edit lands as a real, editable track" → keep our EDLs (`tools/reel.py` JSON) as the editable source of truth next to each render, so a change request re-renders from the EDL instead of starting over.
