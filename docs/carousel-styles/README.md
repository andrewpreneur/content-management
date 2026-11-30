# Carousel styles — the 8 house templates (Andrew, Nov 30 2026)

These are the proven formats the system makes carousels in. Every 1 → 20 run makes carousels in **several of these**
(variety for testing), picked by what the video is about. References: `refs/<style>-<n>.jpg` (cropped from Andrew's
screenshots; real posts, engagement visible). Copy the **grammar** (layout, type, pacing of slides), never their images,
logos or exact designs. Machine-readable list: `styles.json`.

Slides are 1080×1350 (4:5). Slide 1 = the hook (the only thing most people see); last slide = one ask (save / comment
KEYWORD / follow). 5–10 slides unless the style says otherwise.

## 1. Split screen — `split-screen` (refs: split-screen-1…9)
Two stacked frames per slide (top half / bottom half), usually two moments from **the same video** (or a setup frame + a
payoff frame). One short sentence of white caption text (small, ~3% height, centered) on each half, at the seam or just
above the bottom edge. Reads like subtitles: line 1 sets it up, line 2 lands it ("I only got 100 views" / "100 People:").
**Best from a talking-head video:** pull two frames per beat from the reel itself, caption with the spoken line.
Up to 834k likes in refs. Our default when the source is a video of the person.

## 2. Illustrated — `illustrated` (refs: illustrated-1…9)
One full-bleed illustration per slide (editorial, hand-drawn, risograph, pencil, comic). Headline set inside the art
(big caps sans, hand-lettered, or serif) with the illustration carrying the idea. Strong for ideas/metaphors
("The highest form of intelligence isn't IQ"). Images are AI-made in the brand palette; never of real people.

## 3. This vs that — `this-vs-that` (refs: this-vs-that-1…9)
A comparison on every slide: two words/ideas split by "vs", a line, an arrow or crossed-out text (Fake ~~ADHD~~ vs Real
ADHD, Bad → Good → Best, before vs after photo, two hands). Big type, 2 colours (old = muted/red strike, new = brand).
Slides 2+ go point by point. Good for myths, mistakes, upgrades.

## 4. Minimal text — `minimal-text` (refs: minimal-text-1…9)
Plain background (paper white, cream, dark brown, pale yellow, notebook blue), one short serif or typewriter-sans
statement, lots of space. Optional tiny object illustration or a "Marketing is ——" line that continues on the next slide.
Hook reads like a quiet opinion or a confession. Highest save/comment rates in the refs (225k–452k). Text only — fastest
to make, no images needed.

## 5. Text on photo — `text-on-photo` (refs: text-on-photo-1…9)
A real, casual photo of the person (selfie, lifestyle, in the moment) with one line of text over it in white with a
soft shadow, centered, mid or upper third (TikTok-style text). Feels personal, not designed. **Use the person's own
photos** (brand setting `stories.photoFolder`) or frames from her videos.

## 6. Cutout objects — `cutout-objects` (from Andrew's screenshot; crops to add)
Cut-out product/object photos (no backgrounds) arranged around a bold headline on a clean light background
("Lamps that won't break the bank", "The most nutrient dense foods" ranked 1–8, "Build your Jarvis OS"). Magazine-list
energy: numbered rankings, tool stacks, "essentials". Headline = heavy condensed sans or mixed serif + script.

## 7. Magazine cover — `magazine-cover` (from Andrew's screenshot; crops to add)
A full-bleed portrait or editorial photo, headline set like a magazine cover or article: small kicker ("EXCLUSIVE",
"HEALTH", "MEDIA ROOM"), then a serif or condensed headline in the lower third, optional quote mark + attribution, small
masthead/logo. Feels like news about the person or a topic. Works with the person's own portrait.

## 8. YouTube thumbnail — `youtube-thumbnail` (from Andrew's screenshot; crops to add)
Thumbnail look on slide 1: dramatic photo (person or object) on the top two thirds, dark gradient, then a huge condensed
ALL-CAPS headline (white + one accent colour word: "9 YOUTUBE COURSES", "18 PICTURES WITH DEEP MEANING"), a thin rule,
"SWIPE FOR MORE". Numbers in the headline. Highest reach in the refs (772k–3.1M).

## How the system picks
- Video of the person talking → always `split-screen` + `text-on-photo` (her own frames/photos), plus 2 of the others
  chosen by topic: a list/ranking → `cutout-objects` or `youtube-thumbnail`; an opinion/lesson → `minimal-text` or
  `illustrated`; a myth/mistake → `this-vs-that`; a story/news → `magazine-cover`.
- Each carousel = its own plan item (kind `carousel`, attr `carousel_style`) so split tests learn which style wins
  per account (`stats.leaderboard`), and the winner is made first next time.
