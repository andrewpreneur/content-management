---
name: retention-report
description: Line up a video's retention curve with what was said at each moment, find the biggest drop-offs, and write an evidence-only report (every claim cites a timestamp or a number; facts vs. "Hypothesis:"). Use for "where do people drop off", "why did this video lose viewers", "retention analysis", "does the thumbnail match the video", or a weekly look at our own posted videos. Adapted from yalyze (MIT).
---

# Retention report (adapted from qjc-office/yalyze, MIT)

yalyze uses Gemini to watch the video; we already have word-timed transcripts, so the join runs with no AI key. Originals: `vendor/yalyze/` (prompts + skill).

## Inputs
- Transcript: `tools/transcribe.py` output for the exact posted cut (not the raw file).
- Retention curve: ONLY real data. YouTube Studio → the video → Analytics → Engagement → audience retention → export (or the YouTube Analytics API `audienceRetention` report). Instagram/TikTok only show retention inside the app: if Andrew screenshots it, read the % at each second into a small CSV (`seconds,retention`).
- Optional: title + thumbnail (`https://img.youtube.com/vi/<ID>/hqdefault.jpg`), top comments (vidIQ).

## Run
`python3 tools/retention_join.py transcript.json retention.csv outputs/<run>/retention/ --chunk 5` (shorts: 3–5 s, long form: 20–40 s).
Read `retention_join.md`: still-watching at 3 s (hook), at the end, and the biggest drops with the words spoken there.

## Write the report (you)
Follow `vendor/yalyze/prompts/synthesize_report.md`, trimmed to what we have: 1 Overview, 2 Hook (first 3–10 s), 3 Drop-off segments (quote what was said at each), 4 Thumbnail/title ↔ content match, 11 How to make it better, 12 a better opening, 13 titles, 15 next ideas. Missing data → "Not collected: <why>".
Every claim ends with [mm:ss] or [metric value]. Observations first, then "Hypothesis:".
Then turn it into engine changes: a recipe tweak in Your Content System (cut tighter at the drop, earlier payoff, new headline), a re-cut via `tools/clip_pick.py`, or a filming note in `todo/`. Save to `outputs/<run>/retention/report.md`.

## Never
Invent numbers, guess retention you didn't get, or change/post anything live.
