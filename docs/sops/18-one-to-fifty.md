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

## 6b. Animated cutaways (made with code, never outside AI video)
Cartoon / claymation-style cutaways come from OUR skills, rendered free and fast: `vendor/favstash-skills/.../cartoon-character`
(cut-out rig that talks, blinks, poses on the beat), `animated-explainer` (shapes + icons telling the line), `film-styles/13-3d-miniature`
(clay / paper-popup / brick-toy looks), HyperFrames + GSAP (`video-components`, `gsap-video` skills). 9:16, ~3 s each, one per key
line (e.g. "worship the gifter, not the gift"), never an AI likeness of the person. Render to MP4, list them as base.json
`"anim_clips"`; the `anim` and `mix` formats cut to them.

## 6c. Supercomputers (YSA): 2 hours → ~10 minutes
**Two fixed commands, no improvising** (tested Dec 1: prep 7 min, one version 2 min per machine):
- RUN 1, one machine: `bash tools/one_to_fifty_setup.sh && bash tools/one_to_fifty_prep.sh source.mp4 input.json $OUT_DIR [anim_dir] [broll_dir]`
  → `$OUT_DIR/prep.tar.gz` (~90 MB) + `frame_map_sheet.jpg` + `flattery_sheet.jpg` (LOOK at both).
- RUN 2, N machines: `bash tools/one_to_fifty_setup.sh && bash tools/one_to_fifty_render.sh $IN_DIR/prep.tar.gz $((MACHINE_INDEX+1)) $MACHINE_COUNT "<Drive folder>" $OUT_DIR`
  → each machine writes `variants_KofN.json`; join: `python3 tools/one_to_fifty.py --merge $IN_DIR/**/variants_*.json`.
- App: Trial reels → Reel versions → **1 → 50 (every format)** → `variants.make {recipe:"oneToFifty", machines:8}` → agent job
  `shortform.variants` with `input.recipe = "oneToFifty"`, toolkit `onetofifty.tar.gz` (publish with `tools/publish_toolkit.py
  onetofifty.tar.gz` after changing any tool), Drive access, brand_kit, music library, handle.
- Machine 1 (prep, ~3 min): `bash tools/one_to_fifty_setup.sh`, steps 0–6b, write `base.json`, tar the prep folder (cut, transcript,
  retention, frame map, B-roll clips, anim clips, music) and upload it with `&file=prep.tar.gz` → 24 h link.
- Machines 1..N (render, ~1.5 min per version): download prep, `python3 tools/one_to_fifty.py --base base.json --out out --upload
  "<folder>" --slice k/N`. 48 versions on 8 machines = 6 each ≈ 9 minutes.
- Coordinator: `python3 tools/one_to_fifty.py --merge out/variants_*.json > variants.json`, carousels (6 styles × cream/tan/night
  from flattery stills), report `data.variants`, `data.carousels`, `data.brand_kit`, `data.usage`. The app imports everything:
  Approvals → Short form + Trial reels (tagged, Main pre-ranked), carousels → Carousels.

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
