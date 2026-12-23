# Platform history

The running record of what the platform (Your Content System app + this content engine) gained, and when. Newest first.
One entry per change that adds a feature, a tool, a style or an outside repo. Details live in the linked logs, PRs and docs.
**Agents: add an entry here (and in the app's Docs → Engine → "Platform history") whenever you ship something.**

What the platform can do today: `docs/platform-features.md`. Every outside repo we use and its license: `vendor/README.md` and `docs/imported-tools.md`.

---

## Dec 23, 2026: MCP knows plans, usage, limits and every connection (branch `mcp-account` in content-hq)
- MCP tools `account_plan` (plan, what it includes, billing, this month's use, limits), `connect_guide` (every service: live status, the
  page on the customer's own domain, steps, what the agent can do itself), `app_links`, `team`, `invite_teammate`, `sign_up_links`,
  `make_sign_up_link`; resources `ycs://account/plan|connections|links`. Agent & MCP is now on every plan; tools above a plan answer
  with the plan they need and the upgrade link. Fixed four tools wrongly marked read-only. Public page prompt: `docs/mcp-page-prompt.md`.

## Dec 9, 2026: Thumbnail face grade + ranking
- `tools/thumb_grade.py` (new): measures faces in thumbnails (exposure, local contrast, sharpness, colour, size, separation), builds
  per-category targets from the references that perform (`docs/thumbnail-grade-profile.json`, tutorial + podcast), grades person
  cut-outs to those targets (clean edges, exposure + face dodge, CLAHE + clarity, skin-safe colour, eyes/teeth, unsharp, rim light),
  regrades flat thumbnails (`regrade`, rembg), gates finished thumbnails on face numbers (`qa`) and ranks 6-10 candidates
  (pairwise judge + face numbers + vidIQ score when there are credits) into a numbered top 4 (`rank`).
- `tools/thumb_compose.py`: `.host` glow + shadow for graded cut-outs, `vig` vignette, `report` in ranked order with `grade` numbers.
- SOP 15 §3 updated; worked example `tools/thumb_examples/aios_ep1_2026-12-09.py` (AI OS Episode 1).

## Dec 1, 2026: Styles gallery, every style visible + picks feed agents
- `tools/style_previews/` (new): one canvas recipe per style, applied to ONE neutral sample (Mixkit free stock: a presenter on chroma, an open office, a skyscraper; downloaded at run time by `prep.py`, never committed). Draws all 99 film looks (read from each STYLE.md), the 33 FavStash on-camera effects, 7 Remotion transitions, 9 talking-head layouts, 4 animated formats and 3 presenters → 480 px JPG + 3.5 s muted MP4. `styles_catalog.py` renders any missing ones in batches of 20 and records `aspect`; MP4s stay out of git (`styles/uploaded_videos.json` remembers which are in Storage).
- Carousels: catalog `examples` = every reference slide (45); previews made for cutout-objects, magazine-cover (`tools/carousel_styles.py`) and youtube-thumbnail on neutral stills. Result: 196/196 styles have a picture, 166 a moving clip.
- App (content-hq 1721158, 29321f3): portrait previews shown whole over a blurred copy; carousel pop-up = swipe / arrow-key gallery; sidebar Styles opens the Gallery (first tab); `connectors.dispatch` puts the brand's `style_picks` (id, name, group, how, source) in input.json for content jobs (short-form versions, chat, explainers, long-form, video remix/revise).

## Dec 1, 2026: Styles gallery (see every style, pick the ones you like)
- `tools/styles_catalog.py` builds `styles/catalog.json` (196 styles: 161 short-form imports, 13 HyperFrames frame looks, 5 motion-graphics demos, 3 caption looks, Andrew's S1-S6 (house only), 8 carousel styles) + `styles/previews/` (480 px stills, short muted MP4s for moving ones; HTML rendered by `tools/styles_previews.mjs`). `--upload` publishes to Storage `library/style-catalog/`.
- App: Styles → Gallery (`/style-gallery`), picks saved as brand setting `style_picks`; MCP `list_style_gallery`, `pick_style`.

## Nov 30, 2026: open-source imports, batch 2 (short-form styles, editing, audio)
PR https://github.com/andrewpreneur/content-management/pull/3 (branch `imports/short-form-styles`). Andrew reviewed and said it looks good.
- **161 short-form styles and style pieces** cataloged in `docs/short-form-styles.md`:
  - 9 on-camera talking-head styles.
  - 43 effects, transitions and color grades.
  - 3 card libraries with 406 motion cards between them.
  - 99 animated film looks.
  - 4 animated formats and 3 character presenters.
- **New outside repos** (each in `vendor/` with its license and the exact commit; credit them in the app next to their styles):
  | Repo | License | What it gives us |
  |---|---|---|
  | nateherkai/herk-edit-kit | MIT + kit permission | Measured short-form house style, Vox Explainer + Kallaway glass card libraries (406 cards), 2 scene templates, short-form-edit skill |
  | alisadiq-ai/favstash-ai-video-editing-skills | Apache-2.0 | Base editor + 5 on-camera styles, 33 motion effects, 99 film looks, animated explainer, product ads, characters, stream clipper |
  | browser-use/video-use | MIT | Filler/dead-air cutting, color grades, 30 ms fades, burned subtitles |
  | digitalsamba/agent-video-toolkit (parts) | MIT (Remotion needs a company license above 3 people) | Remotion components, 7 transitions, concept-explainer-short template |
  | anthropics/skills (18 skills) | Apache-2.0 | docx/pdf/pptx/xlsx, frontend-design, canvas-design, skill-creator, mcp-builder, and more |
  | heygen-com/hyperframes | Apache-2.0 | Our existing copy refreshed to upstream |
- **Listed only, no code copied:**
  - remotion-dev/skills: no license file. Install at run time with `npx remotion skills add`.
  - OpenMontage: AGPL.
  - openfilm: ideas for the in-app editor.
  - VideoLingo: translations, for later.
- **Proven headless on Linux:** a HyperFrames render, 8 s of 1080p in 23 s on 4 CPUs.
- **Audio cleanup (DeepFilterNet):**
  - Tested on Andrew's real mic recording: about 40x faster than real time on a CPU, about 41 dB less noise between words, and the voice unchanged.
  - **Andrew listened and approved the sound** (Nov 30).
  - Free local engine: `tools/clean_audio.py --engine local`. Setup: `vendor/deepfilternet/README.md`.

## Nov 30, 2026: open-source imports, batch 1 (analysis, clipping, retention)
PR https://github.com/andrewpreneur/content-management/pull/2 (branch `imports/creator-tools`). Full table: `docs/imported-tools.md`.
- **New tools:**
  - `tools/clip_pick.py`: picks clips with a strict rubric and cuts them on whole sentences, inside real pauses.
  - `tools/retention_join.py`: shows where viewers left and what was said at that moment.
  - `tools/hook_place.py`: keeps the headline off the face.
- **New skills:** clip-picker, retention-report, watch-video, creator-lens, competitor-breakdown.
- **Outside repos vendored (MIT):** AutoClip, yalyze, OpenShorts (core only), claude-real-video, CreatorLens, TubeScout, Head of Content, AI-Youtube-Shorts-Generator.
- **Notes only:** OpenMontage, OpenChatCut, Concat and Postiz (AGPL); two analysis repos with no license.
- **Top 5 proposals not wired in yet:**
  1. Clip picker in `recipe_run.py`.
  2. A per-brand retention loop.
  3. Face-tracked 9:16 crops.
  4. Headline kept off the face.
  5. "Why it worked" labels on winning posts.

## Nov 30, 2026: other work (see `logs/2026-11-30.md`)
- Recipe runner: `tools/recipe_run.py` runs a saved edit recipe as code.
- Reel variants: `tools/reel_variants.py`.
- 10 Med Spa EMR explainers in Andrew's voice.
- One-click agent setup (YSA provisioning) in the app.
- In the app: video notes pinned to moments, side-by-side compare, AI categories for long form, and feature requests with an hourly builder.

## Nov 17–29, 2026: Your Content System app (see `logs/2026-11-17.md` … `2026-11-29.md`)
- **Nov 17:** app built (Lovable, repo content-hq): queue, calendar, YouTube uploads, library. vidIQ MCP connected, with trial reels. Moved from Convex to Supabase. Google sign-in, Drive backups, white label, custom domains.
- **Nov 18:** onboarding, Library folders, MCP for agents.
- **Nov 19:** podcast audio and Share.
- **Nov 20:** Thumbnail studio, client workspaces, Drive auto-check.
- **Nov 23:** Image AI, YSA Supercomputers + Skills, the Med Spa Marketing brand, one-click YSA connect.
- **Nov 24:** workspaces per business, Chat (v2), custom AI, explainer style packs and QA, video editor.
- **Nov 25:** one-click YouTube, drop-folder edits, notifications bell.
- **Nov 26–27:** Black Friday ad, `tools/proof_collage.py`, `tools/tighten_cuts.py`, content calendar as the approval hub, captions rewritten.
- **Nov 29:** navigation rework, trial reels, onboarding rebuilt, welcome video, thumbnail fixes.

## Nov 4–13, 2026: content engine first build (see `logs/2026-11-04.md` … `2026-11-13.md`)
- **Nov 4:** 1 → 20 multiplier tested end to end; first tools (transcribe, reel, variants, carousel, story, review page).
- **Nov 5–9:** clip mining, cloud render workers (280 reels), planner.
- **Nov 9–13:** VSLs, Meta and GHL motion ads, testimonial ads, Skool onboarding assets, and the components library (andrewpreneur/andrews-components).

## 2026-12-01 — 1 → 50 system (Andrew: "one video → 30-50 versions, different formats, not just captions")
- `tools/frame_map.py` (face, eyes, mouth, hands, person per frame), `tools/safezone.py` (Reels dead zones), `tools/textlayer.py`
  (exact brand fonts + soft shadows, placed off the face), `tools/retention_pass.py` (cold open, interrupts every ~5 s),
  `tools/format_engine.py` (zooms, brand cards, B-roll inset / split / quick cuts, drawn animation, story mode, CTA / follow end card),
  `tools/broll_scan.py`, `tools/one_to_fifty.py` (matrix → render → upload → variants.json), `tools/flattery.py` + skill `flattery`
  (no half-closed eyes, mid-word mouths, awkward poses or blur in any still), `montage_quote.py` brand text box (covers old text, no blur),
  `carousel_styles.py` variants (cream / tan / night, face-aware text). Brand kit measured from her reels: `styles/brands/leadgetter.json`.
- App: music by video type (`music.make`, ElevenLabs Music, faith → worship), Trial reels replace Split testing (Main + Trial Reel tags,
  hourly 48 h trial watch, 24 h / 48 h texts), Long form shows only long videos, Styles gallery previews for all 196 styles.
- SOP: `docs/sops/18-one-to-fifty.md`.

- **Dec 15 — word_cut overlap fix + rep_check** (Skydive v3: two pieces of one take overlapped after snapping, 7-9 frames of picture and sound played twice in all 34 versions). `tools/word_cut.py` never starts a piece inside the one before it; new `tools/rep_check.py` (repeated frames + repeated audio) required on clean.mp4 and every final (video-edit SKILL); test `tools/tests/test_word_cut_overlap.py`. Shipped in longform.tar.gz + onetofifty.tar.gz.

- **Dec 15 — trial plan = 4 strong hooks x 5, with 3-5 high-motion versions** (Andrew: "4 good hooks, 5 versions each… within a hook only small things change"; "even selfie-style videos should have 3 to 5 versions with the super crazy cool animations"). App (content-hq branch `trial-plan`): SELFIE_PLAN / TRIPOD_PLAN = 20 (few 8, standard 12), selfie sets carry `motion-1..4` (edit "motion"). Engine: `tools/simple_variants.py --hooks hooks.json` renders each entry from its own hook's cut; skill `video-edit` §6 defines high motion (scene library, kinetic type, B-roll cut-ins, camera punches, sound pass).
