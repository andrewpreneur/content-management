# Hook, retain, reward: the value check (Andrew, Dec 1)

Formats are the wrapper. This is whether the thing inside is worth someone's time. Every post, thread, carousel, story, clip and
montage passes it before it reaches Approvals. The app enforces it (`content-hq` `_shared/hrrpure.ts`; MCP `value_rules`,
`score_content`, `check_content`), and every agent job gets these rules in its brief.

**Hook** (first line, first slide, first second): in one second the person knows what this is and wants more. It teaches
something, opens a loop, asks a real question or says something surprising. A label or the end of someone's sentence is not a hook.

**Retain** (the middle): the reason to keep going. A story, steps, a framework, numbers, entertainment, or open loops that pay off.
It makes sense alone: no "as I said", no missing context.

**Reward** (the end): the last piece of value. What do they learn, feel or get to do? How do they feel after finishing it?

It must give at least one of: education, entertainment, information, motivation, connection with the speaker.

Scores 0-10 each. Keep = all three 6+ and 20+ total. Fix = rewrite (the card shows how). Drop = it leaves Approvals.

## How it applies
- **Clips and montages:** find moments with all three (a one-second hook, the value, an ending that lands), not just "a full
  sentence". Good: the podcast reels of the young guest on failing as much as possible.
- **Quotes on slides:** a line must stand alone and be worth saving. Agents write `<work>/<clip>.quotes.json` with the lines they
  picked; `tools/carousel_formats.py` uses only those (else the clip finder's own hook/quote, never a random half-sentence).
- **Single images:** rare. Breaking news or a lifestyle photo only. Lists, steps and stories are carousels.
- **Promo stories** (pointing to a YouTube video): the reward is the video; the headline has to make people tap.

## Formats that work (use them)
- **Tweet look:** a real post on X: white card, the approved profile picture (`research/brand/pfp_andrew.png` / the brand's
  approved headshot), name, handle, the text, the action icons. No custom design, no fake counts, no fake verified badge.
- **Split carousel:** one speaker on top, the other below, the hook in the middle band (`convo` format, slide 1).
- **Breaking news:** `hero` / `headline` cover with the tag, then the points.
- **Podcast quote carousel (weekly, every account):** split cover, then one slide per line with the speaker's face and the line in
  bold yellow italic (the Andy / SoloLink one). The app sends this job once a week per brand (`weeklyQuoteCarousels`).
- **YouTube promo story:** lifestyle photo behind, headline in a black box with white text (or white with black), the thumbnail in
  the middle with a play button, the link sticker under it (`tools/story_ytpromo.py`, app Stories page).
