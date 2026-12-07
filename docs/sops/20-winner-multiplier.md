# SOP 20: Winner multiplier (trial reel variance)

Source: the "validated play" from the big accounts growing hundreds of thousands of followers a month (Andrew sent the reel
DgNDldBDiJ3, Dec 2). In his words:

> "When you have a winner or a slight winner, you actually want to split test it into finding as many variations as you
> possibly can. Number one, inverse flip. Number two, change the background with AI, cause these are significantly different
> visual changes, which now don't get tagged as the same reel. Number three, change the colour of the captions. Number four,
> change the zoom on the lens: you are this far away from the camera, you edit it so you're zoomed in a bit further, you have
> different cuts. Number five, change the hook. On a validated winner the hook is actually a bit further down the line,
> because you have so many easy plays. And number six is to mix and match all of those. They have a VA who does all of this
> and mixes and matches it, and off each winner they have a hundred, 200, 300 videos. After a hundred variations of one viral
> video they change the hook and do the same process again. Now they have 500 variations of one viral video, which they're
> just posting again and again and again."

## When it runs (automatic)

1. A reel's trial versions run for 48 h (`trialWatch`). At 48 h the winner is fixed.
2. If the winner did at least **1.2× the account's usual reel** ("a winner or a slight winner"), the app starts a multiply
   job (`variants.multiply`, generation 1): **24 versions** by default (brand setting `multiply.perWinner`, up to 100).
3. Those go out as trial reels (`trialsPerReel` a day, spaced out). When generation 1 has its own winner, generation 2 starts
   with **new hooks** on the best versions (the re-hook loop). Max 3 generations per reel; off with brand setting
   `multiply.on = false`.
4. Never posts without approval: the versions land in Approvals → Trial reels like every other set.

## How to make them (agent)

Input: the WINNER's clean cut (vertical, no burned-in text). If the job only has the finished winner, rebuild the clean cut
from its source video first (same in/out points); never stack new captions on old ones.

```
python3 tools/reel_multiply.py clean.mp4 out --count 24 --hook "<winner's hook>" --hook "<new hook 2>" --hook "<new hook 3>" \
    [--bg-image ai_bg1.jpg --bg-image ai_bg2.jpg] --sheet --upload "<Brand> variants/<date>/<slug> x<gen>"
```

- `--spec spec.json` instead of `--count` when the job lists exact versions (input.json `matrix`).
- Backgrounds: OFF by default since Dec 7 (Andrew: the person points at real things in the room; swaps looked bad). Only with `--allow-bg` for a deliberate test. Old note: built-in backdrops (studio-warm, studio-cool, night-bokeh, cream-glow, office-blur). Better: 2-3 real-looking
  AI scenes that fit the brand (an office, a city at night, a studio), made with the workspace's image AI. Pass them with
  `--bg-image`, and they show up as `img:0`, `img:1`… The PERSON is always the real footage (docs/ai-video-rules.md).
- Hooks: ≤ 8 words, written in the brand's voice, run through humanizer. Generation 2+ hooks must be NEW angles on the same
  video, never a rewording of the old one.
- LOOK at out/contact.jpg: edges of the person clean (no halo, no missing hands), text inside the frame, hook not over the face.
- Report `data.variants` from out/multiply.json (`{id, file, driveId, attrs, hookText}`).

## The levers (attrs)

| Lever | attrs | Values |
|---|---|---|
| Flip | `flip` | true / false |
| Background | `bg` | none, backdrop name, `img:<n>` |
| Caption colour | `capColor` | white, yellow, amber, green, pink |
| Lens | `lens` | 1, 1.15, 1.3, "cuts" (close/medium alternating on sentences) |
| Hook | `hook`, `hookText` | 1 = winner's, 2+ = new |
| Mix | any of the above together | matrix(): singles first, then pairs, then 3-4 at a time |

The leaderboard learns flip, background, caption colour and lens per account, like captions, hooks and zoom already.
