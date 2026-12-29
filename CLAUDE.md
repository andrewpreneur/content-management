# Content engine — operating rules for every agent

This repo is the content engine for Andrew George's brands. Read this file first, then `docs/STATUS.md`.

## The goal
- 30 days (by Dec 4, 2026): the 1 → 20+ multiplier pipeline works end to end and is tested.
- 60 days (by Jan 3, 2027): engine can post **100 times a day** across all pages.
- 90 days (by Feb 2, 2027): engine can post **1,000 times a day**.
See `docs/roadmap.md` for the math.

## How Andrew wants to work
- Don't narrate. Do the work. Only bring something to Andrew when it is risky or truly needs him, in as few words as possible.
- Andrew's only job: film what's on the filming list (`todo/`), upload it to the drop folder, approve outputs. Everything else is ours.
- Andrew is not deeply technical. When he must click something, give exact steps.
- Approval gate: nothing posts live without Andrew's approval (for now). Drafts go to the review queue.

## Logging (required)
1. **Repo log:** append to `logs/YYYY-MM-DD.md` (CT dates) — what you did, what's next, who owns it.
2. **Second Brain log:** one Google Doc per day per topic in the Second Brain **Log** folder
   (Drive folder id `1DvsqMaCZpL2YYS91aVpFjjrNpB7BDEA5`), titled `Log — <Mon D, YYYY> — Content engine (Claude)`.
   The Drive connector can create docs but usually can't edit docs it didn't create. If today's doc exists and is read-only, create `… (2)`.
3. Durable facts (brand kit, voice, editing style, competitors) go into the Second Brain **Docs** folder
   (`11T57FhNS04uzq89Ws_yD55Ibmj5Y5QaD`) and mirrored here under `docs/`.

Second Brain root: https://drive.google.com/drive/folders/1ZafNUIjTnyC6_PKUaP89Y058SILFP3en
(Index doc: `18JbAxQSSnR-vBdKTK-_B7h4aZrs-U3pvLsHunwhBIjc`. Brand voice, Identity, Ideal client, Best content, Market and competitors live in Docs.)

## Files and footage
- Raw footage: Drive folder **Master Raw Software Training Footage** `1kfxSfAFp17WUJQgneBNFl7FvmPEYnWN2`.
- Drop folder for new filming and finished edits: see `docs/infrastructure.md` (to be created inside the raw footage folder).
- **Drive map:** read `docs/drive-index.md` (mirror of Andrew's Content Drive Index doc `1wlq2PV9FfVTyn6a-GMfMmDJV4UErZXGSSZjvf9qEqGM`). Only mine edited masters; RAW = not edited yet.

## AI video rules (non-negotiable) — full detail in `docs/ai-video-rules.md`
Never publish a 100% AI talking-head video. Allowed: extra angles for a visual hook; filler/extensions to make a real clip flow; background/outfit/environment swaps that keep the human; and the **half-screen** format (AI Andrew ≤50% of the frame, ≥90% of the runtime, with real screen recordings/motion graphics carrying the value).

## Higgsfield
- CLI `higgsfield` (npm `@higgsfield/cli`) + skills in `.agents/skills/` (symlinked in `.claude/skills/`).
- Login needs a browser on the same machine and `*.higgsfield.ai` network access; cloud sessions are blocked today. The MCP connector is read-only (browse/balance), no generation.
- Never use `higgsfield-faceless-video` for Andrew's main pages: it conflicts with the AI video rules.

## Review pages — the app replaced the artifacts (Andrew, Nov 17)
- **Your Content System** (Lovable app, repo andrewpreneur/content-hq, data in Supabase project `rchfmtgkfnnyzpbmyxrm`) is Andrew's ONE place: approvals with previews, smart content calendar, posting, library, podcast, engine runs (every multiplier run and its outputs). Feed it with `python3 tools/ycs_sync.py all` (brand key `andrewpreneurship`, env `YCS_BRAND`). Don't make new Artifacts for content review.

### Older note (Nov 9)
- Do NOT create a new Artifact for each task. **Content HQ** https://claude.ai/artifact/XfAzpe3aC23M7qAsyDrzsd (formerly the Review Hub) is Andrew's ONE page: post queue with captions + approve/change/skip, library of every content page, how posting works. New content goes into `outputs/planner/plan.json` and Content HQ is republished (`tools/build_hq.py`). Posting rules: `posting/README.md` + skill `posting-funnel`.
- Workers/sub-agents never create Artifacts; they push files and list them in the stream's README; the main session updates the pages.

## Where editing runs (Dec 29, Andrew)
- **All editing runs on Claude Code, never on Your Software Agent** ("there should be no estimate… all editing should happen in claude code"). Workspace setting `runner` = default claude_code + byKind for every edit kind. Don't send edit jobs to YSA or approve YSA estimates for edits.

## Spending + versions (Dec 14, Andrew)
- Your Software Agent (YSA): approve a job's estimate only up to **$5 per job**, and never more than **$100 per calendar month** in total on YSA. Keep a running total in the day's log before approving. Over either limit: run it on Claude Code instead, or ask Andrew.
- Automatic long-form prep (titles, description, thumbnails for finished long videos, ≤3/brand/hour) is approved.
- Several versions of one video (re-uploads, retake cuts, v2/v3): the **latest** one is the main one (nearly always right). Keep the others; never delete. New thumbnails, titles and fixes go on the latest.
- Thumbnails with a judgement call (e.g. a "YOU'RE LAZY" angle): leave them to the platform's ratings, don't ask Andrew.

## Agents
- Hard cap: **5 new sub-agents per day** across all sessions. Record each spawn in the day's log (`Agents spawned: n/5`).
- Give each agent a narrow brief and have it write results into this repo.

## Components library
- Video components, GSAP, Kokonut UI, 21st.dev and the video rules live in **andrewpreneur/andrews-components**. Skill `components-library`. Search there before building any new animation.

## Repo map
- `docs/platform-history.md` — dated record of every feature, tool, style and outside repo added (add an entry when you ship). `docs/platform-features.md` — what the platform can do now. `vendor/README.md` — outside repos + licenses.
- `content-engine/` — Cristian's content hub, imported (scripts, formats, hookpoint specs). Re-import: `tools/import_content_hub.py`.
- `docs/content-value.md` — **hook, retain, reward** value check + the formats that work (read before making any content).
- `docs/brand.md` — positioning, pillars, series, weekly rhythm, **But/Therefore storytelling rule** (read before writing any content).
- `docs/` — how the engine works: pages, connections, infrastructure, multiplier, AI rules, expansion, roadmap.
- `research/` — competitors, weekly AI-content research.
- `supabase/` — database schema for the engine.
- `todo/` — Andrew's filming lists.
- `outputs/` — one folder per multiplier run (text, carousel, stories, manifest). Videos live in Drive/review page, not git.
- `docs/sops/` — step-by-step SOPs (intake → multiplier → stories → review → posting → agents).
- `logs/` — daily logs.

## Superpowers + humanizer (Dec 2026, Andrew)
- **Superpowers** coding skills (obra/superpowers, MIT, in `.claude/skills/`: brainstorming, writing-plans, executing-plans, test-driven-development, systematic-debugging, verification-before-completion, requesting/receiving-code-review, subagent-driven-development, using-git-worktrees, finishing-a-development-branch …). Use them for coding work. Andrew's rules still win: do the work, only bring him what is risky or truly needs him, no long Q&A before building.
- **humanizer** (blader/humanizer, MIT): every caption, post, title and on-screen line we write goes through it before anyone sees it.
