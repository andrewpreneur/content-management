#!/usr/bin/env python3
"""Read 1-10 reference videos and write down HOW they are edited, as numbers a renderer can follow (Andrew, Nov 30:
"go frame by frame, look at the size of the text, the placement, the audio, sound effects, transitions, imagery").

  python3 tools/ref_analyze.py REF1.mp4 [REF2 ... | URL ...] --out DIR [--name "LeadGetter talking head"]

Sources can be files or links (YouTube / Instagram / TikTok / Facebook, downloaded with yt-dlp when the link is public).
For each video (all code, no AI):
  picture  size, fps, length; cuts (ffmpeg scene detection) -> average shot length, changes per 10 s;
           how much the picture moves between samples (punch-ins, B-roll swaps the cut detector misses)
  text     every 0.5 s, OCR boxes (RapidOCR): text height as % of the frame, where it sits (top / middle / caption band),
           words per card, UPPER / lower / Title case, text and highlight colours, box behind the text or not,
           how long a caption card stays up
  colour   the 5 main colours of the video
  sound    music bed or not, tempo, sound-effect hits per minute (onsets the voice doesn't explain), loudness,
           share of cuts that land on a beat
  sheet    a 4x3 contact sheet (DIR/<name>/sheet.jpg) for a person or a vision model to describe imagery and B-roll
Writes DIR/<name>/analysis.json per video and DIR/style_spec.json: the medians across all references, which is what the
recipe renderer (recipe_run.py "styled" kinds) reads. Last stdout line = the style spec as JSON.
"""
import argparse, json, os, re, statistics as st, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import cv2


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def fetch(src: str, work: Path) -> Path:
    """A file path as is; a link through yt-dlp (best mp4 up to 1080p)."""
    if not re.match(r"^https?://", src):
        return Path(src)
    out = work / (re.sub(r"[^A-Za-z0-9]+", "_", src)[-60:] + ".mp4")
    if not out.exists():
        r = sh(["yt-dlp", "-q", "--no-playlist", "-f", "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4", "-o", str(out), src])
        if r.returncode or not out.exists():
            raise SystemExit(f"Couldn't download {src}: {(r.stderr or r.stdout).strip()[-300:]}")
    return out


def probe(p: Path):
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", str(p)]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    n, d = (v.get("r_frame_rate") or "30/1").split("/")
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": round(float(n) / max(float(d), 1), 2), "seconds": round(float(j["format"]["duration"]), 2),
            "audio": any(s["codec_type"] == "audio" for s in j["streams"])}


def cuts(p: Path, thr=0.3):
    r = sh(["ffmpeg", "-hide_banner", "-i", str(p), "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    return [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def frames(p: Path, every=0.5, width=540):
    """Grab a frame every `every` seconds (scaled), as BGR arrays with their times."""
    cap = cv2.VideoCapture(str(p)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    out, step, i = [], max(1, round(fps * every)), 0
    while i < n:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
        if not ok: break
        h, w = f.shape[:2]; f = cv2.resize(f, (width, round(h * width / w)))
        out.append((round(i / fps, 2), f)); i += step
    cap.release()
    return out


_faces = None
YUNET = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
def face(img):
    """Biggest face: (centre y %, height %) or None. OpenCV's small YuNet model (downloaded once, ~230 KB)."""
    global _faces
    if _faces is None:
        m = Path.home() / ".cache/ycs/yunet.onnx"
        if not m.exists():
            m.parent.mkdir(parents=True, exist_ok=True); sh(["curl", "-sSL", "-m", "60", "-o", str(m), YUNET])
        _faces = cv2.FaceDetectorYN.create(str(m), "", (320, 320), 0.7)
    H_, W_ = img.shape[:2]; _faces.setInputSize((W_, H_))
    _, det = _faces.detect(img)
    if det is None or len(det) == 0: return None
    x, y, w, h = max(det, key=lambda b: b[2] * b[3])[:4]
    return round(float(y + h / 2) / H_ * 100, 1), round(float(h) / H_ * 100, 1)


_ocr = None
def ocr(img):
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    res, _ = _ocr(img)
    return [(np.array(b, dtype=float), t, float(s)) for b, t, s in (res or []) if float(s) > 0.6 and t.strip()]


def text_colour(img, box):
    """Main colour of the letters and whether there's a solid box behind them."""
    x0, y0 = box[:, 0].min(), box[:, 1].min(); x1, y1 = box[:, 0].max(), box[:, 1].max()
    crop = img[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1]
    if crop.size == 0: return None, False
    px = crop.reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(px, 2, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(lab.ravel(), minlength=2); fg = cen[int(np.argmin(counts))]; bg = cen[int(np.argmax(counts))]
    # a "box" = a flat colour in a ring just outside the letters (a caption plate), not video behind them
    pad = max(4, int((y1 - y0) * 0.35)); H_, W_ = img.shape[:2]
    ring = img[max(0, int(y0) - pad):min(H_, int(y1) + pad), max(0, int(x0) - pad):min(W_, int(x1) + pad)].astype(np.float32)
    inner = np.zeros(ring.shape[:2], bool); inner[pad:-pad or None, pad:-pad or None] = True
    rp = ring[~inner]
    boxed = bool(rp.size and rp.std(axis=0).mean() < 10 and np.abs(rp.mean(axis=0) - fg).mean() > 60)
    b, g, r = [int(c) for c in fg]
    return f"#{r:02X}{g:02X}{b:02X}", boxed


def case_of(t):
    letters = [c for c in t if c.isalpha()]
    if not letters: return "none"
    up = sum(c.isupper() for c in letters) / len(letters)
    return "upper" if up > 0.8 else "lower" if up < 0.05 else "title" if t.istitle() else "mixed"


def palette(fs, k=5):
    px = np.concatenate([cv2.resize(f, (54, 96)).reshape(-1, 3) for _, f in fs[:: max(1, len(fs) // 30)]]).astype(np.float32)
    _, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    order = np.argsort(-np.bincount(lab.ravel(), minlength=k))
    return [f"#{int(cen[i][2]):02X}{int(cen[i][1]):02X}{int(cen[i][0]):02X}" for i in order]


def sound(p: Path, cut_times):
    import librosa
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-ac", "1", "-ar", "22050", t.name])
        y, sr = librosa.load(t.name, sr=22050)
    if len(y) < sr: return {"music": False}
    harm, perc = librosa.effects.hpss(y)
    tempo, beats = librosa.beat.beat_track(y=perc, sr=sr)
    beat_t = librosa.frames_to_time(beats, sr=sr)
    # music bed: steady beat + harmonic energy present even in the voice's pauses
    rms = librosa.feature.rms(y=y)[0]; quiet = rms < np.percentile(rms, 30)
    hrms = librosa.feature.rms(y=harm)[0]
    bed = float(np.median(hrms[quiet[: len(hrms)]])) if quiet.any() else 0.0
    music = bed > 0.004 and len(beat_t) > 8
    # sound effects: strong percussive onsets well above the voice's usual onsets
    env = librosa.onset.onset_strength(y=perc, sr=sr)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units="time", delta=float(np.percentile(env, 97)) * 0.5)
    hits = [float(x) for x in on if env[min(len(env) - 1, librosa.time_to_frames(x, sr=sr))] > np.percentile(env, 97)]
    secs = len(y) / sr
    on_beat = [c for c in cut_times if len(beat_t) and np.min(np.abs(beat_t - c)) < 0.08]
    lufs = None
    r = sh(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r.stderr)
    if m: lufs = float(m[-1])
    return {"music": bool(music), "bpm": round(float(np.atleast_1d(tempo)[0]), 1) if music else None, "sfx_per_min": round(len(hits) / secs * 60, 1),
            "sfx_times": [round(h, 2) for h in hits[:40]], "cuts_on_beat_pct": round(100 * len(on_beat) / len(cut_times)) if cut_times and music else None,
            "loudness_lufs": lufs}


def analyze(p: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    info = probe(p); c = cuts(p); fs = frames(p)
    secs = info["seconds"]; H = fs[0][1].shape[0] if fs else 1; W = fs[0][1].shape[1] if fs else 1
    # picture movement between samples: big jumps = a change the viewer sees (cut, B-roll swap, punch-in, layout switch)
    diffs = [float(np.mean(cv2.absdiff(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)))) for (_, a), (_, b) in zip(fs, fs[1:])]
    changes = sum(d > 30 for d in diffs)
    # where on the frame things change: top 40% vs bottom half (a swapping visual panel over a steady face)
    def region_rate(y0, y1):
        ds = [float(np.mean(cv2.absdiff(cv2.cvtColor(a[int(y0 * a.shape[0]):int(y1 * a.shape[0])], cv2.COLOR_BGR2GRAY), cv2.cvtColor(b[int(y0 * b.shape[0]):int(y1 * b.shape[0])], cv2.COLOR_BGR2GRAY)))) for (_, a), (_, b) in zip(fs, fs[1:])]
        return sum(d > 30 for d in ds) / max(1, info["seconds"])
    top_rate, bottom_rate = region_rate(0, 0.4), region_rate(0.5, 1)
    texts, cards, prev, faces = [], [], None, []
    for t, f in fs:
        fc = face(f)
        if fc: faces.append(fc)
        boxes = ocr(f)
        line = " ".join(tx for _, tx, _ in boxes)
        for b, tx, _ in boxes:
            hpct = (b[:, 1].max() - b[:, 1].min()) / H * 100; ypct = b[:, 1].mean() / H * 100; xc = b[:, 0].mean() / W
            col, boxed = text_colour(f, b)
            texts.append({"t": t, "text": tx, "h_pct": round(hpct, 2), "y_pct": round(ypct, 1), "x": "center" if 0.38 < xc < 0.62 else "left" if xc <= 0.38 else "right",
                          "words": len(tx.split()), "case": case_of(tx), "colour": col, "boxed": boxed})
        if line != prev:
            cards.append({"t": t, "text": line}); prev = line
    card_len = [b["t"] - a["t"] for a, b in zip(cards, cards[1:]) if a["text"]]
    def band(y): return "top" if y < 30 else "middle" if y < 62 else "caption band"
    words = [x for x in texts if x["h_pct"] > 1.2]
    big = sorted(words, key=lambda x: -x["h_pct"])[: max(1, len(words) // 10)]
    snd = sound(p, c) if info["audio"] else {"music": False}
    res = {
        "file": p.name, **info,
        "pace": {"cuts": len(c), "avg_shot_s": round(secs / (len(c) + 1), 2), "visual_changes_per_10s": round((changes + len(c)) / secs * 10, 2) if secs else 0, "cut_times": c[:80]},
        "text": {
            "on_screen_pct": round(100 * len({x["t"] for x in texts}) / max(1, len(fs)), 1),
            "caption_h_pct": round(st.median([x["h_pct"] for x in words]), 2) if words else None,
            "headline_h_pct": round(st.median([x["h_pct"] for x in big]), 2) if big else None,
            "where": max({"top", "middle", "caption band"}, key=lambda b: sum(band(x["y_pct"]) == b for x in words)) if words else None,
            "y_pct": round(st.median([x["y_pct"] for x in words]), 1) if words else None,
            "align": st.mode([x["x"] for x in words]) if words else None,
            "words_per_card": round(st.median([x["words"] for x in words]), 1) if words else None,
            "case": st.mode([x["case"] for x in words]) if words else None,
            "colours": [c for c, _ in sorted(((c, sum(1 for x in words if x["colour"] == c)) for c in {x["colour"] for x in words if x["colour"]}), key=lambda z: -z[1])[:3]],
            "boxed_pct": round(100 * sum(x["boxed"] for x in words) / len(words)) if words else 0,
            "card_seconds": round(st.median(card_len), 2) if card_len else None,
        },
        "layout": {**layout(faces, len(fs)), "top_changes_per_s": round(top_rate, 2), "bottom_changes_per_s": round(bottom_rate, 2),
                   **({"kind": "face under a changing visual panel"} if faces and top_rate > 0.25 and top_rate > 2 * bottom_rate else {})},
        "colours": palette(fs) if fs else [],
        "sound": snd,
        "samples": texts[:300],
    }
    # contact sheet: 12 evenly spaced frames, 4 x 3
    if fs:
        pick = [fs[min(len(fs) - 1, round(i * (len(fs) - 1) / 11))][1] for i in range(12)]
        tw = 270; pick = [cv2.resize(f, (tw, round(f.shape[0] * tw / f.shape[1]))) for f in pick]
        rows = [np.hstack(pick[i:i + 4]) for i in range(0, 12, 4)]
        cv2.imwrite(str(out / "sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    (out / "analysis.json").write_text(json.dumps(res, indent=1))
    return res


def layout(faces, n):
    """Where the person sits: full frame, under a visual panel, over one, or not on screen; and how much the framing moves."""
    if not faces or len(faces) < n * 0.25: return {"kind": "no face (B-roll / graphics)", "face_pct": round(100 * len(faces) / max(1, n))}
    ys = [y for y, _ in faces]; hs = [h for _, h in faces]; y = st.median(ys)
    kind = "face under a visual panel" if y > 58 else "face over a visual panel" if y < 32 else "face full frame"
    zoom = round(float(np.percentile(hs, 90) / max(0.1, np.percentile(hs, 10))), 2)
    return {"kind": kind, "face_y_pct": round(y, 1), "face_h_pct": round(st.median(hs), 1), "face_pct": round(100 * len(faces) / n),
            "zoom_range": zoom, "punch_ins": zoom > 1.25}


def med(xs, nd=2):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(st.median(xs), nd) if xs else None


def mode(xs):
    xs = [x for x in xs if x]
    return st.mode(xs) if xs else None


def spec(all_, name):
    """What the references have in common: the numbers a renderer follows."""
    T = [a["text"] for a in all_]; S = [a["sound"] for a in all_]; P = [a["pace"] for a in all_]
    vertical = sum(a["h"] > a["w"] for a in all_) >= len(all_) / 2
    music = sum(bool(s.get("music")) for s in S) >= len(S) / 2
    return {
        "name": name, "references": [a["file"] for a in all_], "format": "9x16" if vertical else "16x9",
        "pace": {"avg_shot_s": med([p["avg_shot_s"] for p in P]), "visual_changes_per_10s": med([p["visual_changes_per_10s"] for p in P])},
        "captions": {"size_pct_of_height": med([t["caption_h_pct"] for t in T]), "headline_size_pct": med([t["headline_h_pct"] for t in T]),
                     "where": mode([t["where"] for t in T]), "y_pct": med([t["y_pct"] for t in T], 1), "align": mode([t["align"] for t in T]),
                     "words_per_card": med([t["words_per_card"] for t in T], 1), "case": mode([t["case"] for t in T]),
                     "colours": [c for t in T for c in t["colours"]][:4], "boxed": med([t["boxed_pct"] for t in T], 0) and med([t["boxed_pct"] for t in T], 0) > 40,
                     "card_seconds": med([t["card_seconds"] for t in T])},
        "layout": mode([a["layout"]["kind"] for a in all_]), "punch_ins": sum(bool(a["layout"].get("punch_ins")) for a in all_) >= len(all_) / 2,
        "colours": [c for a in all_ for c in a["colours"][:2]][:6],
        "sound": {"music": music, "bpm": med([s.get("bpm") for s in S], 0), "sfx_per_min": med([s.get("sfx_per_min") for s in S], 1),
                  "cuts_on_beat_pct": med([s.get("cuts_on_beat_pct") for s in S], 0), "loudness_lufs": med([s.get("loudness_lufs") for s in S], 1)},
        "sheets": [f"{Path(a['file']).stem}/sheet.jpg" for a in all_],
    }


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("sources", nargs="+"); ap.add_argument("--out", required=True); ap.add_argument("--name", default="Reference style")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); work = out / "_downloads"; work.mkdir(exist_ok=True)
    results = []
    for s in a.sources[:10]:
        p = fetch(s, work)
        r = analyze(p, out / p.stem); results.append(r)
        print(f"{p.name}: {r['seconds']}s, shot {r['pace']['avg_shot_s']}s, captions {r['text']['caption_h_pct']}% {r['text']['where']}, music {r['sound'].get('music')}", file=sys.stderr)
    sp = spec(results, a.name)
    (out / "style_spec.json").write_text(json.dumps(sp, indent=1))
    print(json.dumps(sp))


if __name__ == "__main__":
    main()
