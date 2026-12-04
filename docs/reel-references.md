# Reel references (Andrew, Dec 4)

Source: Drive folder `1coZL-7mouwt5TlGixdJ-syQ-1m5o6MDm` (15 screenshots). Stored in the app: table `reel_references` + private bucket
`reel-refs`; agents read them with `claude-results?job=…&refs=1&tier=simple|medium|heavy` (the selfie/tripod check returns the right tier).

**The rule:** casual videos (selfie, short form) get the basic edits; high-quality footage (tripod, long-form clips) can take the heavy edits.
Clips cut from long form will mostly use the high-end looks; pure short-form uploads mostly the simple ones. Both still get the full trial
reel treatment (many versions, tested).

| Ref | Tier | From | Layout | Headline | Captions |
|---|---|---|---|---|---|
| 9665 | simple | short | headline box + screen recording in the bottom third | white rounded box, black condensed, top | one word, middle |
| 9666 | simple | short | full-width headline bar | white bar, black caps + emoji | small white, lower middle |
| 9667 | medium | long | horizontal video in the middle on black | plain white text above the video | white on the video |
| 9668 | simple | short | plain headline | white condensed, no box | none |
| 9669 | ad | either | product ad (headline + app UI) | serif headline + coloured subline | none |
| 9670 | simple | short | black box headline | black rounded box, white bold | white sentence, lower third |
| 9671 | simple | short | black box headline only | black box, white bold + emoji | none |
| 9672 | heavy | either | UI stats cards + round face cutout | cards instead of a headline | one word, middle |
| 9673 | simple | short | outlined headline (tripod) | white text with shadow + emoji | white, lower third |
| 9674 | simple | short | captions only (tripod) | none | white, lower third |
| 9675 | medium | either | screenshot card on top + label | black box label under the card | huge white word, black stroke |
| 9676 | heavy | long | split: editorial document graphic / podcast camera | label box + serif title + timeline | small black box word |
| 9677 | heavy | long | split: camera / whiteboard meme graphic | hand-drawn text, red underline, icon | small white |
| 9678 | heavy | long | split: dark numbered tech list / speaker | blue accent title, highlighted row | card label over the video |
| 9679 | heavy | long | grid canvas: browser window + framed speaker cutout | GitHub window | huge black word |

Plans that use them: `shotstylepure.ts` SELFIE_PLAN (simple swaps) and TRIPOD_PLAN (heavy + `center` "video in the middle,
headline on top" + `split`), Make clips (long form → heavy + center + split). Renderer: `tools/simple_variants.py` (`layout: center`, horizontal footage only: Andrew, "a vertically filmed video wouldn't work for that format").
