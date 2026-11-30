# Concat — notes only (no code imported)

- Source: https://github.com/jub0t/Concat · commit `21b76dfa13ea891402f0cbee8589d6dafde3622c`
- License: **AGPL-3.0 — no code copied.**

## What it really is
A free local video editor (macOS/Windows/Linux/Android): auto-captions, voice isolation, TTS, background removal, keyframes. Has a built-in MCP server (`concat --mcp`) and a JSON-RPC API so agents can cut with it.

## Fit for us
Medium-low. It's a good free editor for Andrew or a VA on a laptop, and its MCP could let an agent on Andrew's machine make edits. But our engine already cuts, captions and mixes in code on servers, and the house caption look is locked (`tools/house_captions.py`).
Using it as a separate app is fine under AGPL; don't copy its code into `tools/`.
