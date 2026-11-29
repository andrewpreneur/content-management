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
