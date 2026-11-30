# TubeScout (vendored skills)

- Source: https://github.com/not0lucky/tubescout · commit `ced42fccd2f0c14bfe153f44eeac21895f46ace7` · MIT (see `LICENSE`)
- What it is: a no-key YouTube MCP server (`npx tubescout`) + 6 research skills: yt-breakdown (skeptic's breakdown of claims), yt-gap (content gaps), yt-idea-mine, yt-playbook, yt-validate, yt-channel-intel.

We kept the skill texts as knowledge. `yt-breakdown` is adapted as `.claude/skills/competitor-breakdown/` (works with vidIQ transcripts).
The MCP server itself was not installed (cloud sessions can't reach YouTube directly; it would run on Andrew's machine).
