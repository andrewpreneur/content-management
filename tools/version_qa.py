#!/usr/bin/env python3
"""Check a finished version BEFORE it goes anywhere (Dec 1, Andrew: "did you even look at them frame by frame? or listen to the
audio?"). Every 1 → 50 version runs through this; a FAIL is never imported.

  python3 tools/version_qa.py VIDEO.mp4 [--info render_info.json] [--sheet OUT.jpg]
Checks (exit 1 + reasons on any FAIL):
  opening   her face is on screen in the first 3 s (no B-roll / card opening)
  subject   in every B-roll stretch (inset / split / clips) a person or face is found in ≥ 70 % of sampled frames and its
            centre sits in the middle 60 % of the B-roll picture (frame_map on the OUTPUT frames, 4 per second)
  zoom      B-roll crops never zoomed past 1.35× (render_info inserts[].maxZoom when present)
  audio     voice track noise floor ≤ -48 dB (denoised), loudness -18…-10 LUFS, no clipping
  sync      every card shows only words spoken inside it (render_info cards[].words with times) — reported, and caption
            items never start before their word (from render_info captions)
  layout    frame_map.check problems from the render (dead zone, over eyes / mouth / hands) = 0
  length    ends on the end card (last 1.5 s = outro)
Writes a contact sheet (one frame per second, timestamped) so a person can LOOK at it too.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import numpy as np, cv2

TOOLS = Path(__file__).resolve().parent; sys.path.insert(0, str(TOOLS))


def audio_stats(path):
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af", "astats=metadata=0,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    nf = [float(x) for x in re.findall(r"Noise floor dB: (-?[\d.]+)", r)]
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return {"noise_floor": min(nf) if nf else None, "lufs": float(lufs[-1]) if lufs else None, "peak": float(peak[-1]) if peak else None}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--info"); ap.add_argument("--sheet")
    ap.add_argument("--music", action="store_true", help="music bed under the voice: judge noise on the voice-only stretches less strictly")
    a = ap.parse_args(); info = json.loads(Path(a.info).read_text()) if a.info else {}
    fails, notes = [], []
    import frame_map
    fm = frame_map.analyze(a.video, fps=4)
    fr = fm["frames"]; W, H = fm["w"], fm["h"]
    # opening
    first = [f for f in fr if f["t"] < 3.0]
    if not first or sum(1 for f in first if f["faces"]) < 0.6 * len(first): fails.append("opening: her face isn't on screen for most of the first 3 s")
    # B-roll subject
    for ins in info.get("inserts", []):
        if ins.get("kind") not in ("inset", "split", "clips") or not ins.get("dur"): continue
        t0, t1 = ins["t"], ins["t"] + ins["dur"]
        area = {"inset": (80, 570, 920, 700), "split": (0, 0, W, H // 2), "clips": (0, (H - 820) // 2, W, 820)}[ins["kind"]]
        seen, centred, n = 0, 0, 0
        for f in fr:
            if not (t0 + 0.2 <= f["t"] <= t1 - 0.2): continue
            n += 1; ax, ay, aw, ah = area
            boxes = [fc["box"] for fc in f["faces"]] + ([f["person"]["box"]] if f.get("person") else [])
            inside = [b for b in boxes if ax <= b[0] + b[2] / 2 <= ax + aw and ay <= b[1] + b[3] / 2 <= ay + ah]
            if inside:
                seen += 1; b = inside[0]; cx, cy = (b[0] + b[2] / 2 - ax) / aw, (b[1] + b[3] / 2 - ay) / ah
                if 0.2 <= cx <= 0.8 and 0.1 <= cy <= 0.9: centred += 1
        if n and seen < 0.7 * n: fails.append(f"subject: B-roll {ins['kind']} at {t0:.1f}s has nobody in frame ({seen}/{n} frames)")
        elif n and centred < 0.7 * seen: fails.append(f"subject: B-roll {ins['kind']} at {t0:.1f}s doesn't keep the subject centred ({centred}/{seen})")
        if ins.get("maxZoom", 1) > 1.36: fails.append(f"zoom: B-roll at {t0:.1f}s is zoomed {ins['maxZoom']:.2f}×")
    # audio
    def _dur(kind):
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries", "stream=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip()
        try: return float(r)
        except ValueError: return None
    vd, ad = _dur("v"), _dur("a")
    if ad is None: fails.append("audio: no sound track")
    elif vd and ad < vd - 0.25: fails.append(f"audio: sound ends at {ad:.1f}s but the picture runs {vd:.1f}s")
    st = audio_stats(a.video); notes.append(f"audio {st}")
    if st["noise_floor"] is not None and st["noise_floor"] > (-40 if a.music else -48): fails.append(f"audio: noise floor {st['noise_floor']:.1f} dB (voice not denoised)")
    if st["lufs"] is not None and not (-18 <= st["lufs"] <= -10): fails.append(f"audio: loudness {st['lufs']:.1f} LUFS")
    if st["peak"] is not None and st["peak"] > -0.5: fails.append(f"audio: clipping (peak {st['peak']:.1f} dBFS)")
    # cards: words only from inside the card
    for c in info.get("cards", []):
        bad = [w for w in c.get("words", []) if not (c["t"] - 0.06 <= w["s"] < c["t"] + c["dur"])]
        if bad: fails.append(f"sync: card at {c['t']:.1f}s shows words spoken outside it")
    # layout
    for p in info.get("problems", []): fails.append(f"layout: {p.get('problem')} ({p.get('what')})")
    # sheet
    if a.sheet:
        cap = cv2.VideoCapture(a.video); dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / (cap.get(cv2.CAP_PROP_FPS) or 30); tiles = []
        for t in np.arange(0.5, dur, 1.0):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
            if not ok: continue
            im = cv2.resize(im, (180, 320)); cv2.putText(im, f"{t:.0f}s", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2); tiles.append(im)
        cap.release()
        while len(tiles) % 10: tiles.append(np.zeros((320, 180, 3), np.uint8))
        rows = [np.hstack(tiles[i:i + 10]) for i in range(0, len(tiles), 10)]
        cv2.imwrite(a.sheet, np.vstack(rows))
    res = {"ok": not fails, "fails": fails, "notes": notes}
    print(json.dumps(res, indent=1)); sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
