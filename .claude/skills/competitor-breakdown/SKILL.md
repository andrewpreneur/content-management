---
name: competitor-breakdown
description: Skeptic's breakdown of competitor or niche YouTube videos (HighLevel, SaaS, AI-agency creators) - every claim, number and method pulled from the transcript, then stress-tested for what the creator sells, survivorship, what's shown vs only said, and whether it's still current - ending in what it means for Andrew's content. Use for "break down this video", "is this guy legit", "what are competitors saying about X", or before scripting a reply/stitch video. Adapted from TubeScout's yt-breakdown (MIT).
---

# Competitor breakdown (adapted from not0lucky/tubescout yt-breakdown, MIT)

Original: `vendor/tubescout/skills/yt-breakdown/SKILL.md` (uses the TubeScout MCP server). Other TubeScout skills worth reading as method: `yt-gap` (topics nobody covers well), `yt-idea-mine`, `yt-validate`, `yt-playbook`.

## Process (1–10 videos)
1. **Fetch** metadata + transcript per video: vidIQ (`vidiq_get_videos_by_ids`, `vidiq_video_transcript`), or skill `watch-video` for a file/link. If a transcript fails, say so; never summarize a video you couldn't read.
2. **Extract claims**: revenue, growth timelines, conversion rates, methods, tools named. Quote numbers exactly.
3. **Skeptic pass** per video: *Incentive* (what do they sell? usually in the last 20 %), *Survivorship* (one winner or a repeatable process?), *Verifiability* (dashboards/names shown vs asserted), *Freshness* (did HighLevel/the platform change since?).
4. **Cross-reference**: agreement across creators with different incentives is the strongest signal.
5. **For Andrew** ("The One Feature guy", `docs/brand.md`): which claims he can demo for real on screen (his edge: he implements), which ones to counter, and 3 hook lines for our own version (score them with `vendor/instagram-agent-skill/skills/ig-reel/hookscore.py`).

Save to `research/competitors/<date>-<slug>.md`. Cite only URLs you actually fetched. Never present a creator's claim as our conclusion.
