# Voices (ElevenLabs)

| Use | Voice | Voice id | Model | Notes |
|---|---|---|---|---|
| Med Spa EMR explainers (from Nov 30) | **Claire – Ultra Real & Natural** (female, American, middle-aged) | `7A85ufQZSEaTbZ5eQ4f4` | `eleven_v4` | Default in `tools/explainer_tts.py`. ≈ 2.5 words/s. |
| Andrew's own voice | Andrew VoiceMail (clone) | `Om3UwRqy6aVx0QxEw9Dg` | `eleven_multilingual_v2` | speed 0.82, stability 0.5, style 0.15. |

## How Claire was picked (Nov 30, Andrew asked for "one of their newest hyperrealistic" female voices)
Newest model on the account: `eleven_v4` (GET /v1/models: eleven_v4, eleven_v4_turbo, eleven_v3, …). Same 2 sentences
("Today I'm going to show you the Dashboard feature on the EMR. It's your home base for the day, …") with 3 warm, professional,
American female voices, scored by `tools/voice_qa.py` (transcript + pitch at each sentence end):

| Voice | Words heard | Pace | Pitch range | Sentence endings |
|---|---|---|---|---|
| **Claire – Ultra Real & Natural** | 100 % | 176 wpm (calmest) | 13.4 semitones (most natural movement) | both fall (-28 %, -31 %) |
| Savvy – Warm, Grounded & Natural | 100 % | 188 wpm | 10.9 st | 2nd sentence rose (+57 %, "…on one screen?") |
| Bella – Professional, Bright, Warm | 100 % | 182 wpm | 10.2 st (flatter, more "announcer") | both fall |

Claire: falling, confident endings, the most natural pitch movement and the calmest pace for staff training.

## Things we learned (don't relearn them)
- `eleven_v4` ignores `voice_settings` (speed, stability, style): the same seed gives identical audio. Only the seed changes a take.
- Lines voiced one by one end rising, like questions. Voice the whole narration in one request and cut it by the word timings
  (`tools/explainer_tts.py`), or use `previous_text`/`next_text` (not supported on `eleven_v3`).
- Claire always says a stand-alone "And that's it." with a big rise. Write it as "And that's it, if you get stuck, …".
- Never put ffmpeg `loudnorm` inside a mix graph that ends the stream: its 3 s look-ahead isn't flushed and the last ~3 s of the
  voice disappear (that was the bad ending in the first EMR batch). Measure the voice stem and apply a fixed gain instead.
- Listen check before calling anything done: `python3 tools/voice_qa.py video OUT.mp4 DIR h|v` (words, rising endings, clean end).
