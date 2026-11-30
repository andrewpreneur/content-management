# AutoClip (vendored parts)

- Source: https://github.com/artbyjazi/autoclip · commit `5d0eac36fa615b79dd2104083bf273a96f8d68bb` · MIT (see `LICENSE`)
- What it is: a local-first clipper. Long video in → ranked, captioned, speaker-tracked 9:16 clips out.

## What we took and why
| File | Why |
|---|---|
| `prompts/highlight_v1.txt` | The strictest clip-picking rubric we found (hook, self-contained, payoff, quotable; harsh 0–100 score; answers in word indexes, not guessed seconds). Used by `tools/clip_pick.py`. |
| `pipeline/boundaries.py`, `transcript.py`, `prepare.py`, `highlights.py` | Sentence snap → duration clamp → cut inside real silence; overlapping 8-min windows; dedupe. Ported (stdlib only) into `tools/clip_pick.py`. |
| `pipeline/reframe/*.py` | Face-tracked 9:16 crop: shot detection, face tracks, active speaker, smoothed crop path. Reference for a future face-tracked crop in our recipes (proposal 3 in `docs/imported-tools.md`). Needs MediaPipe (no Python 3.13 wheels) and OpenCV; NOT run here. |
| `ARCHITECTURE.md` | How their pieces fit. |

Not taken: the web UI, job queue, DB, provider clients, caption renderer (our caption look is locked: `tools/house_captions.py`).
The code here is kept as-is for reference; imports between files assume their package layout and are not run from this folder.
