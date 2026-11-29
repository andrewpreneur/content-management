# Video skills: which one for which job (Your Content System, Nov 29)

Install: `curl -sSL "$(python3 -c 'import json;print(json.load(open("input.json"))["videoSkills"])')" | (mkdir -p ~/vs && tar xz -C ~/vs) && bash ~/vs/vendor/video-skills/setup.sh`

The house look ALWAYS wins over any skill's default look: read the job's style pack / docs/edit-style-lock.md (clean white text,
Instagram basic for reels and ads, V1–V8 for podcast clips, never touch the voice). Skills are tools, not styles.

| Job | Use | Kind |
|---|---|---|
| Transcribe, word timings, find quotes | **faster-whisper** (or openai-whisper) | passive |
| Download a video/audio from a link (YouTube, IG, TikTok) | **yt-dlp** | passive |
| Any cut, join, reframe 9:16, silence removal, loudness, export checks | **ffmpeg-skill** (`python3 ffmpeg-skill/scripts/<name>.py --help`) | passive / tools |
| Long video → several short clips (pick moments, score them, vertical export) | **claude-shorts** (`/shorts`) | active |
| One raw talking-head recording → a finished reel (best takes, pauses out, captions, SFX, motion beats) | **ghost-editor** | active |
| Motion graphics, titles, explainers, HTML → video, captions overlay | **HyperFrames** (+ craft: motion-doctrine, captions-overlay, seam-craft, cut-the-curve) | active |
| Looking for another skill | `awesome-video-skills/README.md` (catalog) | index |

Rules: no 100% AI talking heads; outputs go to Drive with tools/drive_upload.py; report timings in data.minutes.

## Lessons from the Nov 29 benchmark (Pod3)
- 4K/HEVC sources: make a 1080p proxy first (`ffmpeg -i src -vf scale=-2:1080 -c:v libx264 -crf 18 -preset veryfast proxy.mp4`), edit
  the proxy, and only touch the original for a final cut. Re-encoding 4K three times was 80% of a 24-minute job.
- Loudness: LINEAR gain only (measure with loudnorm print_format=json, then `loudnorm=...:linear=true` or a plain `volume=` gain).
  Never dynamic loudnorm/compression on the voice. If linear can't reach -14 LUFS without clipping, stop at -1 dBTP and say so.
- Fast multi-person podcasts have few long pauses: tighten at cuts instead (engine tools/tighten_cuts.py), not silence removal.
- faster-whisper small.en int8 on 4 CPUs ≈ 2.8× realtime; tiny.en for a first pass.
