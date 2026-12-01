# Client walkthrough (style pack)

Long, calm, screen-by-screen team training made from a kit of screenshots + a script (first use: Susan Gladstein, Dec 1 2026,
`motion/explainers/susan-walkthrough/`). Grown from the approved Med Spa EMR training pack (`styles/medspa-emr-training`):
same card, camera, cursor, ripple and caption rules; adds what a 10-20 minute video needs.

## What it adds
- **Chapters**: a chapter card (number in italic serif, title), "Chapter n of N · title" above the card, chapter dots top-right,
  and `window.CHAPTERS` for YouTube chapter times (`mix.sh` writes `chapters.txt`).
- **Beats**: one voiced line = one screenshot + one target (or none = wide). The camera pans from the last beat's view on the
  same screen instead of zooming out and in again. Kit screenshots have no highlight, so a ring is drawn around the target.
- **Note cards** (a checklist inside the card, ticks timed to the voice), **key chips** (Ctrl + −), a drag (cursor carries a card),
  a lower third on the first line.
- **PII blur** in prep (emails, phone numbers) before anything is rendered or committed. Client screenshots are not committed.

## Palette (per client, in `:root` of index.html)
Susan: cream `#f8f5f0`, ink `#241c20`, plum `#8f3f64` (sampled from her site header), soft pink `#f6e3ea`, ring `#d6337e`.
Fonts: Playfair Display (titles, OFL) + Inter (captions, OFL) in `fonts/`.

## Voice
Never a clone of the client. A calm narrator (Claire, eleven_v4) voices the kit's script; lines that say who is speaking
("I'm Susan", "my website") are changed to name the client. If the client wants her own voice, she records the same lines
(lines/cNN.json) and they drop into audio/ with the same keys.

## Steps
1. `spec.py`: chapters → beats (key, line, screenshot, target box in original pixels, extras), BLUR boxes, titles.
2. `python3 prep.py <screenshots dir>` → kit/shots (1440x900, chrome cropped, blurred), kit/beats.json, lines/*.json.
3. `./voice.sh` (needs `pip install praat-parselmouth` for the pitch check) → audio/*/lines.json.
4. `python3 build_data.py` (`--placeholder` for a look before the voice) → data.js.
5. Stills: `node tools/explainer_render.mjs index.html sheet.png --stills 10,60,…`, then the full render
   `node tools/explainer_render.mjs index.html silent.mp4 30 1 4` (≈ real time on 4 cores; split with `--slice` on YSA).
6. `./mix.sh silent.mp4 final.mp4` → voice at the cues, soft music bed, ≈ −16 LUFS, chapters.txt.
