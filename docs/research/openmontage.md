# OpenMontage — notes only (no code imported)

- Source: https://github.com/OpenMontageInc/OpenMontage · commit `2e003e65fa99a0f329478a2c1cdcf26bc481933a`
- License: **AGPL-3.0 — no code copied. Running it as a separate tool is fine; folding its code into our engine or a hosted service would force us to open-source that service.**

## What it really is
An agent-run video studio: you describe a video, the agent researches, scripts, generates or finds assets (Veo/Kling via fal.ai, stock footage), composes in Remotion, and shows progress on a local board ("Backlot"). Flagship demos are fully AI-generated shorts and trailers.

## Fit for us
Low. Its default output is AI-generated or stock video, which our AI video rules forbid for Andrew's main pages (no 100% AI talking heads; real footage carries the value). Our engine already does the useful part (recipes as code: `tools/recipe_run.py`, HyperFrames skills in `vendor/video-skills/`).

## Ideas worth borrowing (written in our own words, no code)
- Before a big edit, show 2–3 different concepts with a cost estimate and a short sample first. Matches our "sample before full render" habit in the explainer skills.
- A live progress board per job: Your Content System's engine-runs page already plays this role.
