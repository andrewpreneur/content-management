# AI-Youtube-Shorts-Generator (vendored prompt)

- Source: https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator · commit `50cff1a3c91a7fa8d28e8f443945e41ae2fdff0e` · MIT (see `LICENSE`)
- What it is: YouTube link → ranked 9:16 shorts. The default path runs through MuAPI (a paid hosted API from the same author); local mode uses yt-dlp + Whisper + an LLM.

We kept only `highlights.py` for its `VIRALITY_CRITERIA` list (hook moment, emotional peak, opinion bomb, revelation, conflict, quotable, story peak, practical value) and the overlap-suppression dedupe. `tools/clip_pick.py` can print these as an extra rubric (`--rubric virality`).
