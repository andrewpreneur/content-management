---
name: creator-lens
description: Diagnose why a YouTube video or channel isn't growing (flatlined video, weak hook, nobody clicking, too many topics, Shorts vs long-form) through a named strategist's lens (Paddy Galloway, Kallaway, Ed Lawrence). Use when Andrew or a client asks "why did this video flop", "look at my channel", "is my title/thumbnail the problem", or wants feedback on a YouTube video. Adapted from CreatorLens (MIT, vendor/creatorlens/).
---

# Creator lens (adapted from kirbah/CreatorLens, MIT)

Original skill: `vendor/creatorlens/skills/creator-lens/SKILL.md` (built for the `@kirbah/mcp-youtube` server, which needs a YouTube API key we don't have yet). This copy uses what our engine has.

## 1. Which problem is it?
Ask only if it isn't obvious (one question, plain words):
1. **A video flatlined** (retrospective audit) 2. **People click then leave** (hook & retention) 3. **Good video, nobody clicks** (title & thumbnail) 4. **Format switch** (Shorts / long-form) 5. **Too many topics** (niche doubt).
Also once: "bigger audience, or a smaller audience that buys?" Andrew's default is the second (SaaS/HighLevel buyers, see `docs/brand.md`).

## 2. Get only the data that problem needs
| Need | Where from (in order) |
|---|---|
| Video details, channel videos, outliers, transcripts | vidIQ MCP tools (`vidiq_get_videos_by_ids`, `vidiq_channel_videos`, `vidiq_outliers`, `vidiq_video_transcript`); skill `vidiq`. If vidIQ isn't authorized, say so and use what's in the repo. |
| Our own posted videos and their stats | `tools/yt_tracker.py` data, `tracker/`, `reports/` |
| Retention (where people left) | ONLY from YouTube Studio / Analytics. If Andrew exports it, run `tools/retention_join.py` (skill `retention-report`). Never guess retention. |
| Thumbnail | `https://img.youtube.com/vi/<VIDEO_ID>/hqdefault.jpg` — look at it; if it won't load, say so, don't describe it from imagination. |
| Hook text for our own drafts | `vendor/instagram-agent-skill/skills/ig-reel/hookscore.py` (already used by `tools/clip_finder.py`) |

## 3. Apply 1–2 lenses
Read the matching file in `references/` (Paddy Galloway = packaging, audience overlap, compounding outliers; Ed Lawrence = business-first, niche down, revenue per viewer; Kallaway = pacing, text hook in the first 3 s, format as identity). If two lenses disagree, show both: that's usually the useful part.
Name the strategist only for what the reference file documents; never imply they endorse us; link their "watch next" video for depth.

## 4. Output (short, plain words)
1. What's going on (2–3 sentences, specific to the data) 2. The pattern (vs. the channel's own winners or niche leaders) 3. What to try next, mapped to OUR pieces: a new hook for `tools/recipe_run.py`'s headline, a new cut via `tools/clip_pick.py`, a thumbnail via `higgsfield-youtube-thumbnail`, a filming item for `todo/`.

## Rules
- Never claim CTR, impressions or retention you didn't get from Studio.
- Never copy a competitor's title/thumbnail verbatim; describe the transferable pattern.
- Anything you'd change on a live video is a suggestion in the review queue (Your Content System). Nothing gets changed or posted without Andrew's approval.
