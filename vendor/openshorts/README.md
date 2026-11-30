# OpenShorts (vendored parts)

- Source: https://github.com/mutonby/openshorts · commit `2bf1608a9670281e46f290e32834ba9e6162c368` · MIT for the core (see `LICENSE`, `NOTICE`).
  **Nothing from their `cloud/` folder was taken** — that folder is under a separate commercial license.
- What it is: open-source OpusClip alternative (clip picker, face-tracked crops, captions, hooks, AI actors, posting).

## What we took and why
| File | Why |
|---|---|
| `hook_placement.py` | Puts the hook text where it covers the least face and stays off caption bands. The pure scoring part is ported into `tools/hook_place.py` (uses our `tools/face_zone.py` boxes). |
| `screencast_layout.py`, `layout_picker.py` | Their hard-won rule for screen recordings: decide by how much of the WIDTH the content spans, not by pixels or duration. Matches our screen/split/face layouts in `tools/reel.py`; reference for an automatic layout pick. Needs Gemini; not run. |
| `clip_selection.py` | Stdlib helpers + a measured finding: users who got 4–9 clips came back far more often than users who got 1–3. Informs how many clips we draft per long video. |
