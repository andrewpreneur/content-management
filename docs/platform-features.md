# What the platform can do (as of Nov 30, 2026)

A plain map of the features. When something new ships, add it here and add a dated entry to `docs/platform-history.md`.
Sources: `logs/`, `docs/sops/`, `vendor/README.md`, `docs/imported-tools.md`, `docs/short-form-styles.md`.

## 1. Your Content System (the app: repo andrewpreneur/content-hq, data in Supabase `rchfmtgkfnnyzpbmyxrm`)
Andrew's one place.
- **Sign-in and onboarding:** Google sign-in and a guided first-run onboarding.
- **Workspaces and clients:** a workspace per business. Agencies can run client workspaces under their own branding, on custom domains (white label).
- **Approvals:** the content calendar is the approval hub. Nothing posts without approval. There's an "approve as trial reel" option.
- **Library:** every post and video, in folders, with AI categories for long form.
- **Content pages:** a content-types page, plus podcast pages with audio and share.
- **Video review:** notes pinned to moments in a video, a side-by-side compare, and a video editor.
- **Styles and recipes:** each brand's styles (style packs, editing styles) and its saved edit recipes. Each brand has a docs page.
- **Thumbnail studio:** create with vidIQ, pick from top performers, and keep a library.
- **YouTube:** an upload tracker and one-click YouTube.
- **Chat with agents:** where work runs = YSA Supercomputers, with one-click agent setup. Skills, plus custom AI.
- **Engine runs:** every multiplier run and its outputs.
- **Connections:** Google Drive (files stay in the customer's Drive, plus backups), vidIQ, GHL, and MCP for outside agents.
- **Feedback:** feature requests with an hourly builder (PRs only), and a notifications bell.

## 2. Content engine (this repo: code does the editing; agents assemble pieces)
- **1 → 20+ multiplier:** one source becomes reels, carousels, stories, text posts, a manifest and a review page. See `docs/multiplier.md` and `docs/sops/`.
- **Edit recipes as code:** `tools/recipe_run.py` (transcribe → plan → cut → captions → headline → render).
  - `tools/reel.py`: screen, split and face layouts.
  - `tools/reel_variants.py` and `tools/variants.py`: trial-reel variants.
  - `tools/house_captions.py`: the locked white caption look. `tools/style_check.py` enforces it.
  - `tools/tighten_cuts.py`: closes up gaps between phrases.
- **Clips from long videos:**
  - `tools/clip_finder.py`: cheap, rule-based pass.
  - `tools/clip_pick.py`: AI rubric, clean sentence and pause edges.
  - Skill `clip-picker`.
- **Audio:**
  - `tools/clean_audio.py`: DeepFilterNet runs locally for free, about 40x real time on a CPU; approved by Andrew Nov 30. ElevenLabs is optional.
  - `tools/sound_mix.py`: loudness.
  - Skill `sound-effects`.
- **Transcription:** `tools/transcribe.py` (faster-whisper, local).
- **Faces and layout:**
  - `tools/face_zone.py`: keeps graphics off the face.
  - `tools/hook_place.py`: picks the headline height that avoids the face.
  - Skill `object-separation`: person cut-out.
- **Motion graphics and explainers:**
  - HyperFrames skills: `vendor/video-skills/`.
  - Explainer skills: explainer-default, explainer-engaging, explainer-high-energy.
  - `motion-broll`, `saassuite-motion`, and the components library (andrewpreneur/andrews-components).
  - Explainer pipeline: `tools/explainer_*`.
- **Short-form style library:** 161 ready-made styles and pieces, listed in `docs/short-form-styles.md`:
  - Herk house reel.
  - FavStash adaptive glass, breakout card, paper grid, text over footage.
  - 33 motion effects.
  - 406 motion cards.
  - 99 film looks.
- **Analysis and research:**
  - `tools/retention_join.py` (where viewers left and what was said). Skills: retention-report, watch-video, creator-lens, competitor-breakdown.
  - ig-audit and ig-viral, plus vidIQ research.
- **Writing:**
  - ig-reel, ig-caption, ig-carousel, ig-story, ig-dm, ig-comment, ig-reply, ig-human.
  - Hook scorer: `vendor/instagram-agent-skill`.
- **Thumbnails and images:** the Higgsfield skills and the higgsfield-youtube-thumbnail skill. Generating needs the Higgsfield API key.
- **Posting:** skill `posting-funnel`, GHL Social Planner (`tools/ghl_post.py`), and vidIQ (including trial reels). Approval is always first.
- **Sync to the app:** `tools/ycs_sync.py all`.
- **Documents:** Anthropic skills (docx, pdf, pptx, xlsx and more) in `vendor/anthropic-skills/`. Not yet turned on by default.

## 3. Rules that every feature follows
- Nothing posts without Andrew's approval. Files stay in the customer's Google Drive.
- Never a 100 % AI talking head (`docs/ai-video-rules.md`).
- Andrew's own pages use the locked caption look (`docs/edit-style-lock.md`). Imported styles are for other brands and customers unless Andrew picks one.
- Outside code is used only under its license: MIT/Apache vendored with credit; AGPL or no license = notes only.

## 4. Outside repos we use
Full list with licenses and commits: `vendor/README.md` (batch 2) and `docs/imported-tools.md` (batch 1).
