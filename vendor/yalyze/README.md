# yalyze (vendored parts)

- Source: https://github.com/qjc-office/yalyze · commit `f8f5c2d69e305b9d98a4833da1c05ce8c60c26d3` · MIT (see `LICENSE`)
- What it is: YouTube video analysis. Gemini watches the video, the YouTube API brings retention numbers, and the LLM lines both up on one timeline: "where people left and what was on screen".

## What we took and why
| File | Why |
|---|---|
| `prompts/observe_video.md`, `observe_thumbnail.md` | Observation-only prompts (no judging) — good for any model that can see frames. |
| `prompts/synthesize_report.md` | 15-section report rules: every claim cites a timestamp/metric/comment, facts vs. "Hypothesis:", nothing invented. |
| `bundle.py` | `join_retention` + `top_drops`: joins a retention curve to timed segments. Ported into `tools/retention_join.py` (works on OUR transcripts, no Gemini needed). |
| `skills/analyze/SKILL.md` | Original skill; our adapted version is `.claude/skills/retention-report/`. |

Not taken: the CLI, OAuth, Gemini upload code (needs a Gemini key + Google login on the user's own machine).
