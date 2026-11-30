---
name: analyze
description: Analyze a YouTube video end to end with the yalyze CLI (Gemini observes, YouTube API counts) and write the 15-section report yourself. Triggers - "/yalyze:analyze", "/analyze", "analyze this YouTube video", "why did this video work", "where do viewers drop off", "retention analysis", "does the thumbnail match the content", "compare with competitor video". Installs the CLI on first use; the user runs `yalyze setup` once in their own terminal.
argument-hint: "<YouTube URL> [--compare URL...] [--lang <code or language name>]"
allowed-tools: Bash, Read, Write, Glob, Grep
---

# /yalyze:analyze - YouTube video analysis

## 0. Make sure the CLI is ready
1. Check the CLI (installs it once with uv if missing, ~30 s):
   `export PATH="$HOME/.local/bin:$PATH"; command -v yalyze || uv tool install --upgrade git+https://github.com/qjc-office/yalyze`
   - If `uv` is missing too, show the user the one-line uv installer and stop: macOS/Linux `curl -LsSf https://astral.sh/uv/install.sh | sh`, Windows `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`.
   - The same logic lives in `scripts/ensure-cli.sh` in the plugin repo if you prefer to run that.
2. Run `yalyze doctor --no-network`.
   - If `capability:gemini` is OFF, stop and tell the user to run `yalyze setup` in their own terminal (in Claude Code they can type `! yalyze setup`). It asks for the Gemini key and opens the Google login page. **Never ask the user to paste API keys or client secrets into the chat, and never write them to files yourself.**
   - If `capability:analytics` is OFF, continue: the report will say "Not collected" for retention and traffic (only the user's own channel has those anyway). Mention once that `yalyze setup` with YouTube login unlocks it.
3. Note every capability that is OFF; each becomes a "Not collected: <reason>" line in the report.

## 1. Run
1. `yalyze run <URL> [--compare URL ...] --json` - record the missing items and output paths. Exit 4 = external API failure: report it and stop.
2. `yalyze report <video_id> --lang <lang>` - writes `analysis/<video_id>/report_prompt.md` (default language: the video's spoken language).
3. Read `analysis/<video_id>/bundle.json`, `observations.md` and `report_prompt.md` (the prompt contains the rules and the 15-section outline).

## 2. Write the report (you, not Gemini)
- Follow the rules inside `report_prompt.md` exactly: every claim cites a timestamp, metric or comment id; missing data is "Not collected: <reason>"; observations and hypotheses are separated.
- Section 3: for each of `retention_top_drops`, quote what was on screen and said at that moment.
- Sections 12-14 (script, 10 titles, 10 thumbnail lines): only facts from the inputs; no invented numbers or claims.
- Save as `analysis/<video_id>/analysis.md` and print a 3-line summary: main cause, biggest drop-off segment, next action.

## 3. Never
- Upload, publish, edit thumbnails or post comments.
- Send Analytics numbers or comments to Gemini yourself; the CLI already separates the roles.
- Print, log or request secret values.
