---
name: clip-picker
description: Pick the standalone short-form clips inside a long recording (podcast, long-form, training) with AutoClip's strict rubric, then cut them on clean edges (sentence start/end, inside real silence) ready for tools/reel.py or a recipe. Use for "find the clips in this", "cut shorts from this episode", "what are the best moments", or when clip_finder.py's text heuristics aren't enough.
---

# Clip picker (AutoClip rubric + edges, MIT)

Code: `tools/clip_pick.py` (stdlib + ffmpeg). Rubric: `vendor/autoclip/prompts/highlight_v1.txt` (+ optional virality signals from `vendor/ai-shorts-generator/`). Source repos and commits: `docs/imported-tools.md`.

## Steps
1. Transcript (skip if the run already has one): `python3 tools/transcribe.py SOURCE.mp4 outputs/<run>/`
2. Prompts: `python3 tools/clip_pick.py prompt outputs/<run>/transcript.json outputs/<run>/clip_prompts/` (8-min windows, 1-min overlap).
3. Picking (the only AI step): send each `window_NN.txt` to the platform's cheap AI (the same `planUrl` recipe_run.py uses), or read them yourself. Save every answer, as a JSON list, to `outputs/<run>/clip_answers.json`. Be harsh: most windows have 0–3 clips.
4. Edges: `python3 tools/clip_pick.py refine outputs/<run>/transcript.json outputs/<run>/clip_answers.json outputs/<run>/clips.json --audio SOURCE.mp4 --min 20 --max 60`
   It drops clips whose quoted hook isn't really there, snaps to sentences, fits the length, cuts inside silence, removes overlaps.
5. Each clip in `clips.json` has `segments` in `tools/reel.py` EDL format; add `hook`/`title`/`cta` (the house look and series rules: `docs/brand.md`, `docs/edit-style-lock.md`) and render, or hand the time range to a saved recipe.
6. Drafts only → review queue (Your Content System). Nothing posts without Andrew's approval.

## Tips
- Cheap first pass: `tools/clip_finder.py` (no AI) to see where the dense moments are; then this for the real picks.
- OpenShorts measured that people given 4–9 clips came back far more than people given 1–3: aim for 4–9 good clips per long video, never pad with weak ones.
