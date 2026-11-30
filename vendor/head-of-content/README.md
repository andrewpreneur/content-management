# Head of Content (vendored parts)

- Source: https://github.com/bradautomates/head-of-content · commit `d841dcff2e4d74a4c31cb3ed2de6c2184de3a970` · MIT (see `LICENSE`)
- What it is: Claude Cowork skills that scrape IG/TikTok/X/YouTube (Apify, TubeLab), find outlier posts and have Gemini break down why they worked.

## What we took and why
| File | Why |
|---|---|
| `skills/video-content-analyzer/` (incl. `scripts/analyze_videos.py`) | The `VIDEO_ANALYSIS_PROMPT` JSON schema: hook technique (10 named types), replicable formula, structure sections with %, pacing, retention techniques, CTA type. A ready labelling scheme for our competitor and own-post analysis. Needs a Gemini key to run as-is. |
| `skills/instagram-research/scripts/analyze_posts.py` | Outlier math (weighted engagement: comments ×3, likes ×1, views ×0.1; mean + 2σ). Stdlib. Our `ig-viral` skill ranks by account baseline instead; this is a second opinion. |
| `skills/content-planner/` | Playbook and content-ideas templates. |
