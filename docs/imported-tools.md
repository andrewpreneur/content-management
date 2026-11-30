# Imported open-source tools (Nov 30, 2026)

**Goal:** make the engine better without changing how it works. Recipes stay in Your Content System, code in `tools/` does the editing, agents only assemble pieces, files stay in Drive, and nothing posts without approval.
**Rule used:** MIT/Apache code → vendored under `vendor/<name>/` with its LICENSE, source URL and commit, plus small ports into `tools/` with credit. AGPL or no license → no code, notes only in `docs/research/<name>.md`. No keys, model weights or datasets were copied.
**Nothing here is wired into the live platform yet.** See "Top 5 proposals" at the bottom.

## What we added
| Where | What it does | From |
|---|---|---|
| `tools/clip_pick.py` | Long video → standalone clips. Writes prompts with a strict clip rubric (any AI can answer). Then checks each pick: is the quoted hook really there? It snaps the edges to whole sentences, fits the length and cuts inside real silence. Output is in `reel.py` EDL format. | AutoClip (+ virality list from AI-Youtube-Shorts-Generator) |
| `tools/retention_join.py` | Retention curve × our transcript → "people left at 0:42 while Andrew was saying …". The biggest drops come with quotes. No AI key needed. We also fixed a flaw in the original: a sharp drop between two segments was being missed. | yalyze |
| `tools/hook_place.py` | Picks the headline height that covers the least face and stays off the captions. Shrinks the text only if it has to. Uses our `tools/face_zone.py` boxes. | OpenShorts |
| `.claude/skills/clip-picker/` | How an agent runs `clip_pick.py` end to end | AutoClip |
| `.claude/skills/retention-report/` | Evidence-only retention report (every claim cites a time or number) | yalyze |
| `.claude/skills/watch-video/` | Lets Claude "watch" a video: scene-change keyframes, 3×3 contact sheets and a transcript (`pip install claude-real-video`) | claude-real-video |
| `.claude/skills/creator-lens/` | "Why did this flop?" diagnosis through Paddy Galloway / Kallaway / Ed Lawrence lenses, using vidIQ and our data | CreatorLens |
| `.claude/skills/competitor-breakdown/` | Skeptic's breakdown of competitor videos (what they sell, survivorship, shown vs. said, still current?) | TubeScout |
| `vendor/head-of-content/` | Video analysis schema (10 hook types, format, pacing, CTA type) + outlier math + playbook templates | Head of Content |

Tested here with made-up transcripts, audio and face boxes: `clip_pick.py` (prompt + refine with silence detection), `retention_join.py` (CSV in %, JSON in ratios), `hook_place.py` (face high, face low, no face, huge face). Not yet run on a real episode.

## Every repo
Ranked from most to least useful to us. "Import" = something was taken.

| # | Repo | License | Verdict | What it really is | What we took → where | How an agent uses it |
|---|---|---|---|---|---|---|
| 1 | [artbyjazi/autoclip](https://github.com/artbyjazi/autoclip) `5d0eac3` | MIT | **Import** | Local clipper: transcribe → LLM picks clips by word index → sentence/silence edges → speaker-tracked 9:16 crop → captions | Rubric, boundary + window code → `tools/clip_pick.py`; reframe code (face tracks, smoothing, active speaker) kept in `vendor/autoclip/` for proposal 3 | Skill `clip-picker` |
| 2 | [qjc-office/yalyze](https://github.com/qjc-office/yalyze) `f8f5c2d` | MIT | **Import** | YouTube analysis: Gemini watches the video, the API brings retention, and the two are lined up on one timeline | Join + top drops → `tools/retention_join.py`; prompts + skill in `vendor/yalyze/` | Skill `retention-report` |
| 3 | [mutonby/openshorts](https://github.com/mutonby/openshorts) `2bf1608` | MIT (core). `cloud/` is commercial, and nothing was taken from it | **Import (parts)** | Full OpusClip alternative (Gemini-heavy): clips, face-tracked layouts, hooks, AI actors, posting | Face-aware hook placement → `tools/hook_place.py`. Reference copies: screencast layout (the "how WIDE is the content" rule), layout picker, clip-count findings in `vendor/openshorts/` | `hook_place.py` before drawing a headline |
| 4 | [HUANGCHIHHUNGLeo/claude-real-video](https://github.com/HUANGCHIHHUNGLeo/claude-real-video) `951f5b3` | MIT | **Import (skill)** | `crv`: scene-aware keyframes, near-duplicates dropped, contact sheets, transcript; runs locally | Skills → `vendor/claude-real-video/`, adapted → `.claude/skills/watch-video/` (install from pip) | Skill `watch-video` |
| 5 | [kirbah/CreatorLens](https://github.com/kirbah/CreatorLens) `b17160a` | MIT | **Import (skill)** | Claude skill: growth diagnosis through 3 named strategist lenses | Skill + lens files → `vendor/creatorlens/`, adapted → `.claude/skills/creator-lens/` | Skill `creator-lens` |
| 6 | [not0lucky/tubescout](https://github.com/not0lucky/tubescout) `ced42fc` | MIT | **Import (skills)** | No-key YouTube MCP + 6 research skills | 6 skills → `vendor/tubescout/skills/`; yt-breakdown adapted → `.claude/skills/competitor-breakdown/` | Skill `competitor-breakdown`; other skills as method |
| 7 | [bradautomates/head-of-content](https://github.com/bradautomates/head-of-content) `d841dcf` | MIT | **Import (prompts)** | Cowork skills: Apify/TubeLab scraping, outlier detection, Gemini breakdown of why posts worked | Analyzer prompt/schema, IG outlier math, planner templates → `vendor/head-of-content/` | Label competitor + own winners (proposal 5) |
| 8 | [Anil-matcha/AI-Youtube-Shorts-Generator](https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator) `50cff1a` | MIT | **Import (prompt)** | Long video → shorts. Default path is a paid hosted API (MuAPI) | Virality criteria list → `vendor/ai-shorts-generator/`; `clip_pick.py prompt --rubric virality` | Optional rubric |
| 9 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `ef8726b` | Apache-2.0 | **Already in** | HTML → deterministic MP4 framework + agent skills | Nothing new. Already vendored in `vendor/video-skills/hyperframes*` (incl. motion-doctrine, captions-overlay, seam-craft, cut-the-curve). Re-sync from upstream only when needed | Existing HyperFrames skills |
| 10 | [NaufalRizqullah/opensource-clipping](https://github.com/NaufalRizqullah/opensource-clipping) `5c8cd74` | MIT | Skip (overlap) | Gemini/NVIDIA/vLLM clipper, MediaPipe framing, karaoke subs, glitch teaser hooks | Nothing. AutoClip covers the same ground, more cleanly. Its look (glitch, karaoke) clashes with our locked caption style | — |
| 11 | [Nabilhassan12345/video-editorial-intelligence](https://github.com/Nabilhassan12345/video-editorial-intelligence) `35d207c` | Apache-2.0 | Notes only | DistilBERT model predicting hook / drop-off / quality from text | Nothing. Their own numbers are modest (hook AUC 0.51–0.68), no trained weights are shipped, and the training data is research-only. Useful label ideas: "hook = ≥20 % still watching at 3 s"; "drop-off = biggest one-second loss" | — |
| 12 | [kirbah/mcp-youtube](https://github.com/kirbah/mcp-youtube) `51cec2d` | MIT | Later | Token-lean YouTube Data API MCP server (needs a YouTube API key; MongoDB for niche discovery) | Nothing yet. vidIQ covers this today | Add when a YouTube API key exists (`docs/connections.md`) |
| 13 | [ara0440-wq/youtube-analytics-mcp](https://github.com/ara0440-wq/youtube-analytics-mcp) `a19c3c7` | MIT | Later | Small MCP: transcripts, "first 10 s hook" text, metadata, comments | Nothing. Despite the name, it has no retention data | — |
| 14 | [pypi youtube-context-mcp](https://pypi.org/project/youtube-context-mcp/) 0.6.0 ([realiti4](https://github.com/realiti4/youtube-context-mcp)) | MIT | Later | Small MCP: transcripts, deep links, metadata | Nothing. Same job as vidIQ transcripts | — |
| 15 | [inovector/mixpost](https://github.com/inovector/mixpost) `df57648` | MIT | Watch | Self-hosted social scheduler (PHP/Laravel) | Nothing. GHL + vidIQ do our posting. Our first fallback if we outgrow GHL at 100–1,000 posts/day | — |
| 16 | [jub0t/Concat](https://github.com/jub0t/Concat) `21b76df` | AGPL-3.0 | Notes only | Free local editor with MCP + JSON-RPC | `docs/research/concat.md` | A human editor's tool, not the engine |
| 17 | [0xsline/OpenChatCut](https://github.com/0xsline/OpenChatCut) `f96502a` | AGPL-3.0 | Notes only | Timeline editor with chat agents; edits stay editable | `docs/research/openchatcut.md` (idea: keep EDLs as the editable source) | — |
| 18 | [veedstudio/open-edit](https://github.com/veedstudio/open-edit) `9dc3ca0` | Apache-2.0 | Skip | Agent CLI on top of VEED's hosted services (needs a VEED login + credits) | Nothing. Idea noted: a "shots" storyboard of a reference video. `watch-video` does that for free | — |
| 19 | [openfilm/openfilm](https://github.com/openfilm/openfilm) `c78f6b0` | MIT | Watch | Desktop app where you and an agent edit the same film live | Nothing. It's an app, not parts we can reuse | — |
| 20 | [hypit-ai/hypit](https://github.com/hypit-ai/hypit) `9b52efd` | Apache-2.0 | Skip | "Director" skill + runtime that clones a reference video, mostly with generated media | Nothing. It leans on generated people and voices, which goes against our AI video rules | — |
| 21 | [gitroomhq/postiz-app](https://github.com/gitroomhq/postiz-app) `2e628a9` | AGPL-3.0 | Notes only | Open-source scheduler with API + agent hooks | `docs/research/postiz.md` | — |
| 22 | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) `2e003e6` | AGPL-3.0 | Notes only | Agent video studio, mostly AI-generated or stock output | `docs/research/openmontage.md` | — |
| 23 | [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) `d4ba1f9` | MIT | Skip | Topic → script → stock footage + TTS faceless video | Nothing. Faceless AI videos break our rules and are off-brand | — |
| 24 | [lalal-zzz/video-analysis](https://github.com/lalal-zzz/video-analysis) `16ead0e` | none | Notes only | Bilibili/YouTube/Douyin download + Whisper + opinion comparison | `docs/research/video-analysis.md` | — |
| 25 | [casareborgia/youtube-video-analysis](https://github.com/casareborgia/youtube-video-analysis) `6de302e` | none | Notes only | Actually a faceless-channel factory (TTS, ComfyUI, auto-upload) | `docs/research/youtube-video-analysis.md` | — |
| 26 | [sasateguh/awesome-ai-video-for-creators](https://github.com/sasateguh/awesome-ai-video-for-creators) `1e59ed7` | CC (list) | Watch list | Weekly-ranked list of open-source AI video tools (captions, clipping, reframing, dubbing) | Link only. Check it monthly for new clippers/reframers | — |

All 25 GitHub repos and the PyPI package exist (checked Nov 30, 2026).

## Top 5 proposals (not wired in; each needs a go-ahead)

1. **A better clip picker for long recordings** (`recipe_run.py` plan step + `docs/sops/11-clip-mining.md`).
   For podcasts and long-form, the plan's "which parts to keep" becomes: `clip_pick.py prompt` → the platform's cheap AI (same `planUrl`, one call per 8-min window) → `clip_pick.py refine`. The recipe then renders each clip as usual.
   Win: clips that open on a real hook and never start or end mid-sentence or mid-breath. It stays cheap (text only) and works with any model.

2. **Retention-based hook scoring that learns per brand.**
   Each week, run `retention_join.py` on every posted video that has a retention export, and save "still watching at 3 s" plus the top drop and what was said there into the library next to the recipe and hook used.
   Over time, the hook scorer (`hookscore.py` / `clip_finder.py`) gets a per-brand list of opening lines that held people and ones that lost them. The planner then prefers what held.

3. **Face-tracked 9:16 crops for camera footage** (new recipe layout "track").
   Port AutoClip's reframe (shot detection → face tracks → active speaker → smoothed crop path, in `vendor/autoclip/pipeline/reframe/`). Use our own torch face detector (`tools/face_zone.py`) instead of MediaPipe, which has no Python 3.13 build.
   Add OpenShorts' screen-recording rule: if the screen content spans most of the WIDTH, use our split layout, never a centre crop.
   Win: podcasts and 16:9 camera footage stop needing a hand-set `fcx/fcy`.

4. **Headline never on the face** (`recipe_run.py` headline step).
   Before drawing the headline, run `face_zone.py` (already in the engine) → `hook_place.py` and use its `y`/`scale` in place of the fixed `headline.y`. The recipe's spot stays the default whenever no face is in the way, so existing looks don't change.

5. **"Why it worked" labels for winners → recipe hook formats.**
   For competitor outliers (vidIQ / ig-viral) and Andrew's own top posts, run `watch-video` and label each one with Head of Content's schema (hook technique out of 10 types, format, pacing, CTA type). Store the labels as library tags.
   Then the planner can pick a proven hook type per brand, and `creator-lens` / `competitor-breakdown` turn findings into filming-list items.

## Licenses, in short
- MIT/Apache: free to use and change, as long as the license file is kept. Each `vendor/<name>/` has it, plus the source commit.
- AGPL (OpenMontage, OpenChatCut, Concat, Postiz): any of their code built into a service we offer customers would force us to publish our code. So: notes only, and use them only as separate apps if ever.
- No license (two analysis repos): nothing can be copied.
- OpenShorts `cloud/` has its own commercial license: nothing taken from it.
