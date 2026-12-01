---
name: flattery
description: Pick only flattering stills (and check finished images) of a real person before they go into a carousel, thumbnail, story, end card or any post. Rejects half-closed or uneven eyes, mid-word mouths, odd mouth shapes, extreme brows, awkward poses (arm over the head, hand over the face), heads turned or tilted too far, faces cut off, and motion blur, then picks varied frames and gets a strict AI second opinion. Use whenever a person's face appears in something we make.
---

# Flattery (Andrew, Dec 1)

"One eye half open and one half closed is a bad personal shot." Nobody should ever be embarrassed by a still we chose.

## Pick stills from a video
```bash
YCS_SCRATCH=<folder with ycs_internal.py> python3 tools/flattery.py VIDEO OUT_DIR --n 6 --vision --sheet
```
- Scans 4 frames per second with MediaPipe Face Landmarker (blendshapes + head pose) and Hand Landmarker.
- Hard gates (any fail = out): both eyes open (blink < 0.28) and even (|L−R| < 0.12), no hard squint, gaze not rolled away,
  mouth closed-ish or a real smile (no mid-word / funnel / pucker), brows not extreme, yaw < 35° / pitch < 18° / roll < 16°,
  no hand over the face, no arm raised above the head, face fully in frame and big enough, sharp (≥ clip's 45th percentile)
  and still (motion ≤ 60th percentile).
- Ranks the survivors, picks for variety (time gap, head turn, expression, hands), then `--vision` asks the platform AI to
  reject anything a photographer wouldn't hand to the client.
- **Always open `OUT_DIR/sheet.jpg` and look** (green = kept, red = rejected with the reason). If a kept frame looks off, it's off.

## Check stills you already have
```bash
python3 tools/flattery.py --check still_01.jpg still_02.jpg   # exit 1 if any fails, with the reason
```

## Where it is used
- Carousels (`tools/carousel_styles.py` photos), thumbnails (headshots), stories, end cards, montage stills.
- SOP 18 (one video → 50 versions), step 2.
