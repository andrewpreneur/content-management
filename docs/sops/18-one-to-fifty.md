# SOP 18 — One video → 50 versions (trial reels)

Andrew, Dec 1: when a customer signs up, the first job is variety. One uploaded talking-head video becomes 30–50 versions that
differ in hook, captions, **how it is edited** (format), colours, music and ending, so trial reels find what works. Every step
is a tool in this repo so it runs the same on Claude Code, YSA Supercomputers or a customer's own machine.

## 0. Inputs
- The raw talking-head video (Drive). The creator's last 30–50 posts (Apify `references.instagram` / vidIQ) for style + B-roll.
- Brand kit: `styles/brands/<brand>.json` (fonts, colours, shadow, cards, text box) — MEASURE it from their own reels:
  crop their captions at full size, read the yellow/white with pixel medians, name the exact fonts (download the files to
  `tools/fonts/`), copy the shadow (soft blur vs outline). Never guess from a thumbnail.

## 1. Clean cut + words
`tools/recipe_run.py --clean` → caption-free 9:16 cut, `transcript.json` (word timings), `plan.json` (highlight words, hook text).

## 2. Look at every frame (required)
`tools/frame_map.py CUT.mp4 fm.json --debug DIR` → face, eyes (open score), mouth, hands, person box per frame. Look at the debug
sheet. Text never covers eyes / mouth / hands; nothing goes in the Reels dead zone (`tools/safezone.py`: top 220, bottom 450,
sides 35, right action column). Stills of a person: ALWAYS `tools/flattery.py VIDEO OUT --vision --sheet` (skill `flattery`: both eyes open + even, no mid-word mouth, no awkward pose, no blur) and look at its sheet.

## 3. Retention pass (required)
`tools/retention_pass.py transcript.json --plan plan.json > retention.json`: if the payoff lands in the first 5 s, open on the
strongest question instead (cold open), change the picture every ~5 s, nothing static > 6 s. Read the score + notes.

## 4. B-roll
`tools/broll_scan.py broll.json <creator clips>`: only text-free bands are used (no blur removal, ever). Raw clips from the
creator's "Raw Content" folder beat everything — ask for them.

## 5. Music by video type
App `music.make` (kinds: faith, business, motivational, story, chill, hype; `pickKind` from the words) makes an instrumental bed with
ElevenLabs Music and keeps it in the brand's `music_library`. Faith videos get worship instrumentals. Mix: voice −14 LUFS, music
−12 dB under it, ducked. Instagram's own trending songs can't be attached by API: put the trending-sound reminder on the item
(`music.trending`).

## 6. Render the matrix
`tools/one_to_fifty.py --base base.json --out DIR --upload "Edited/<video>/1-to-50"`
- formats: th (zoom styles) · cards (tan/white/black brand screens) · inset B-roll · split screen · quick cuts + whooshes ·
  drawn animation · mix · story (voice over B-roll, no talking head)
- × 3 hooks (3-line brand headline) × 2+ music beds = 48; + montage quote reels (`montage_quote.py` with the brand text box)
- every version ends clean: the video's own CTA ("comment X") if it says one, else "follow for more" + handle.
- AI clips (claymation, cartoon characters) come from Higgsfield / vidIQ / YSA and drop into the `anim` slot. Never a 100% AI
  version of a real person talking.

## 7. Check before import
Look at a contact sheet of each format (cards readable, captions in her style, no text on face, end card). `render.json` /
`variants.json` list any `problems` from `frame_map.check` — fix them first.

## 8. Into the app
Cron task `variantsImport` {workspaceId, brandId, sourceDrive, title, variants, best, caption}: every version → Approvals (Short
form + Trial reels, tagged "Trial Reel"; the pre-ranked best = "Main"). Trial watch re-ranks hourly for 48 h and texts the
leader at 24 h and the final result at 48 h. Nothing posts without approval.

## 9. Carousels + text
`tools/carousel_styles.py` (8 house styles, several variations each) from frame-picked stills, compared against
`docs/carousel-styles/refs` with `tools/carousel_compare.py`; LinkedIn / Threads / X posts in the brand voice.
