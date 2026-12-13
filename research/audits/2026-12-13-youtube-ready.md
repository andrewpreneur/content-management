# YouTube ready: overnight Dec 13, 2026

Goal (Andrew): better YouTube thumbnails, and more videos on YouTube with strong thumbnails waiting for his OK.
Everything here is **private**. Nothing was made public or scheduled, nothing was posted to social, nothing was deleted.

Review page (all private YouTube uploads, not texted): https://content.andrewpreneurship.com/review?k=d899ee3463abd91c23021436aaf6

## Blocker found: the app's vision check is down (since Dec 11)

- Every thumbnail made tonight came back "couldn't check it visually, so it isn't used".
- Cause: the platform AI default model `gpt-5-mini` was shut down by OpenAI on **Dec 11, 2026** (cron `aiPing` →
  "The model `gpt-5-mini` has been deprecated"). `OPENAI_MODEL` isn't set, so `_shared/ai.ts` falls back to it.
  Anything that uses the platform AI is broken too: vision check, pairwise rank, title scores, caption rewrites,
  idea pipeline, value checks, preflight reply parsing.
- Fix (needs an OK; I wasn't allowed to change the production secret): set the Supabase function secret
  `OPENAI_MODEL` to OpenAI's listed replacement `gpt-6.1-terra` (or `gpt-5.4-mini`, which runs until 2027),
  then run cron `{"task":"aiPing"}`. A better long-term fix is to change the default in `_shared/ai.ts`.
- Because of this, the 5 productions below failed their automatic upload ("No thumbnail passed the checks").
  I looked at every thumbnail myself (face, match to the reference, headline at small size) and approved them
  through `approve_for_youtube`, all PRIVATE.

## New private uploads (5)

| Video (Drive) | YouTube (private) | Title | Thumbnail | Face (final) |
|---|---|---|---|---|
| AgentsVideo 1 V+S | https://youtu.be/9WFvWyubhl0 | Never Walk Into a Sales Call Blind Again (HighLevel AI) | KNOW THEM FIRST | L* 59, sharp 610, 57% of height |
| AgentsVideo 2 V+S | https://youtu.be/VQtz3y9RpmQ | Recover No-Shows With One AI Agent in HighLevel | NO-SHOW FIXER | L* 60, sharp 661, 51% |
| AgentsVideo 3 V+S | https://youtu.be/k7pozqk9Ppg | This GHL AI Agent Follows Up With Every Quiet Lead | ONE AGENT ONE JOB | L* 67, sharp 559, 52% |
| Founders V+S | https://youtu.be/ca09wF7hYF4 | What You Actually Get on the HighLevel Founders Plan | WORTH $497? | L* 59, sharp 582, 53% |
| DYKMCP V+S (4K) | https://youtu.be/4uV4JaB02A4 | Connect Claude to GoHighLevel in 2 Minutes (MCP Setup) | 700+ AI TOOLS | L* 56, sharp 435, 53% |

- Each production made 3-4 graded thumbnails and 3 titles. The other options stay in Thumbnail studio and
  YouTube Studio's Test & compare.
- Titles I changed from the first suggestion: AgentsVideo 1 ("An AI Agent That Books Calls for You": the video never
  books calls; it researches and scores leads) and AgentsVideo 3 ("Your GHL Forms Are Losing Deals. Grokbot Fixes It":
  the video never mentions forms or Grokbot). Both had come from Create ideas.
- Their review rows were auto-approved (trust streak), with no go-live time, so they stay private until Andrew sets a time or replies LIVE.
- Not uploaded: the 1080p copy of DYKMCP (1lgi1zbr95Iz8_rVF1nrz6efhDjoBoZQA). I used the 4K one.
- Bar check vs the AI OS set (face L* ~59, sharpness 450+, face ≥ 50% of height): all pass except DYKMCP's
  sharpness, which is a bit under (400-435).

## New graded thumbnails for videos already private (8)

All made through `make_thumbnails` (thumb.produce, GRADE_RULES). The live YouTube thumbnail only changes when someone presses
"Use on YouTube" in Thumbnail studio. Grade line = face L* before → after, sharpness before → after.

| Video (private upload) | Production | Options | Face numbers (final) | Notes |
|---|---|---|---|---|
| The #1 Reason People Fail Selling GoHighLevel (9Zd6zdlQZL8) | 85363b13 | YOU'RE LAZY · STOP BLAMING HIGHLEVEL · IT'S NOT THE SOFTWARE · THE 1% DO THIS | L* 56-58, sharp 960-1094 | "YOU'RE LAZY" insults the viewer: rated 3★ with a note so Andrew can decide |
| How Blake Coker Built Task Engine (x0TrHg9v5MM) | bc5dd13f | AGENCIES' #1 HEADACHE · SPEED TO LEAD ISN'T ENOUGH · HOW HE LANDED BANKS · TASKS, FINALLY FIXED | L* 54-56, **sharp 207-358**, face 35-45% | Weakest set (soft frames from the episode). #2 rated down |
| These Young GHL Builders Sell Voice AI (YhRbsIdoBT4) | d389e7a7 | $2K/MONTH CLIENT · VOICE AI BOOKS 11 · CALLERS CAN'T TELL IT'S AI · $1,000/MO FROM A PODCAST | L* 52-57, sharp 330-820 | Podcast layout with the guests; good |
| He Signed GHL Clients Before HighLevel Accepted Him (LRMtPl9beiM) | 74c84f83 | 3 CLIENTS FIRST (x2) · TRUST RECESSION · AI CREATES JOBS | L* 49-59, sharp 340-730 (frames 55-65 before) | Duplicate rated down; guest frames still soft |
| What Is Really Stopping You From Launching (W7snKB1bNvE) | b430ad56 | CLAUDE BUILDS IT · IT'S NOT THE TECH (x2) · +40% TRAFFIC 3 DAYS | L* 57-62, sharp 534-654 | Duplicate rated down; check that "+40% traffic" is said in the video |
| I Let HighLevel Build My Lead Follow-Up Agent (A4bYtglOn8c) | ec492703 | AGENT IN 30 SEC · 559 SKILLS · ONE PROMPT (x2) | L* 59-62, sharp 629-731 | Duplicate rated down |
| 2 Workflows That Catch Unhappy Clients (WBnOV8bW6fw) | 75d7fc7a | AT-RISK LIST · 14 DAYS QUIET · AT RISK · CLIENTS GONE QUIET | L* 64-65, sharp 520-1090 | Strong set |
| HighLevel Conversation AI Can Now Text Your Leads First (3xXgLyuaSuE) | 3108e378 | MISSED CALL? · BEFORE THEY ASK · NO MORE WAITING · AI TEXTS THEM | L* 61-62, sharp 570-1175 | Strong set |

All faces are now brighter and sharper. Before grading, the headshots were L* 46-54 and sharpness 190-400.
The AI OS set (Dec 9) stays as it was.

## Duplicates (no thumbnails made for the extra copies)

- Blake Coker: 3 private uploads, x0TrHg9v5MM (from the production, the one to keep), BCcanymoscg, 6PK7aHs5ZNA.
- "#1 Reason": 9Zd6zdlQZL8 (production) and 6jPKSeuSUSo ("retakes cut" file). Andrew should choose which cut to keep.
- Live coaching: W7snKB1bNvE ("What Is Really Stopping You…", production) and KsyhTVBRH1E ("The Real Reason Your GHL Agency
  Hasn't Launched Yet", full episode v2), the same session uploaded twice.

## Problems / follow-ups

1. Fix `OPENAI_MODEL` (above), then re-run the thumbnail checks so the app's vision verdict and pairwise rank fill in.
2. Thumbnail research for "founders" returned off-topic videos (Hogwarts, SNL). The single-word topic search needs a channel/niche word.
3. Podcast thumbnails (Blake, interns) still use soft video frames. They need sharper frames or a quick photo of the guests.
4. Andrew: in YouTube Studio, set each new video's thumbnail Test & compare and turn monetization on (can't be done by API).
