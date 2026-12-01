#!/usr/bin/env python3
"""Montage + quote reels (Nov 30, LeadGetter's winning format): the person's own clips cut on the music's beat, any old
burned-in text removed, one short quote line on top (small white lowercase, centred, soft shadow), a free music bed.
One clean picture is built once; every (quote x music) pair is a cheap overlay → trial versions for the variant engine.

  python3 tools/montage_quote.py --job job.json --out OUT_DIR
job.json = {
  "name": "gifter",
  "shots": [["clips/a.mp4", 6.0], ["clips/b.mp4", 0.6], ...],      # source, start second (10 shots ≈ 15 s)
  "beats_per_shot": 3,                                            # shot length = this many beats of the music
  "quotes": {"1": ["worship the gifter,", "not the gift."], "2": [...]},
  "music": {"m130": {"mixkit": 130, "start": null}, "m869": {"mixkit": 869}},   # or {"file": "track.mp3"}; start null = loudest 15 s
  "font": "InterDisplay-SemiBold.ttf", "size": 50, "y": 0.47
}
Writes OUT_DIR/<name>__montage_q<k>_<m>.mp4 and variants.json ([{id, file, attrs:{format:"montage", hook:k, music:true,
track:m, captions:false}, hookText}]) in the shape tools/reel_variants.py uses, so the platform imports them the same way.
Burned-in text: sources are checked with OCR (RapidOCR, 6 frames). A clip WITH text is refused (Andrew, Dec 1: blur-removing
text looks bad). Use raw clips; "allow_inpaint": true only for internal tests.
Music: Mixkit Stock Music Free License, downloaded at run time (never committed).
"""
import argparse, json, subprocess, sys, urllib.request
from pathlib import Path
import numpy as np, cv2

TOOLS = Path(__file__).resolve().parent; FONTS = TOOLS / "fonts"
W, H, FPS = 1080, 1920, 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])


_ocr = None
def text_mask(src):
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    m = np.zeros((H, W), np.uint8); cap = cv2.VideoCapture(str(src)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    for i in np.linspace(0, max(0, n - 1), 6).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, f = cap.read()
        if not ok: continue
        f = cv2.resize(f, (W, H)); res, _ = _ocr(f)
        for b, _t, s in res or []:
            if float(s) > 0.5: cv2.fillPoly(m, [np.array(b, np.int32)], 255)
    cap.release()
    return cv2.dilate(m, np.ones((15, 15), np.uint8))


def music_file(spec, work):
    if spec.get("file"): return Path(spec["file"])
    p = work / f"mixkit_{int(spec['mixkit'])}.mp3"
    if not p.exists(): urllib.request.urlretrieve(f"https://assets.mixkit.co/music/{int(spec['mixkit'])}/{int(spec['mixkit'])}.mp3", p)
    return p


def beat_info(path, start):
    """Beat length and a start time on a beat (the loudest 15 s when start is None)."""
    import librosa
    y, sr = librosa.load(str(path), sr=22050)
    tempo, b = librosa.beat.beat_track(y=y, sr=sr); bt = librosa.frames_to_time(b, sr=sr)
    if start is None:
        rms = librosa.feature.rms(y=y)[0]; tt = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
        best = max(range(0, max(1, int(len(y) / sr) - 16)), key=lambda st: rms[(tt >= st) & (tt < st + 15)].mean())
        start = float(bt[bt >= best][0]) if len(bt[bt >= best]) else float(best)
    return 60.0 / float(np.atleast_1d(tempo)[0]), start


ALLOW_INPAINT = False


def clean_picture(shots, shot_s, work):
    masks, parts = {}, []
    for k, (src, t0) in enumerate(shots):
        raw = work / f"raw{k}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-i", str(src), "-t", f"{shot_s:.3f}", "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", str(raw)])
        if src not in masks: masks[src] = text_mask(src)
        m = masks[src]
        if not m.any(): parts.append(raw); continue
        if not ALLOW_INPAINT: sys.exit(f"{src} has burned-in text; use the raw clip (text removal by blur is not allowed)")
        cap = cv2.VideoCapture(str(raw)); tmp = work / f"tmp{k}.avi"
        wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
        while True:
            ok, f = cap.read()
            if not ok: break
            wr.write(cv2.inpaint(f, m, 9, cv2.INPAINT_TELEA))
        cap.release(); wr.release()
        clean = work / f"clean{k}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", str(clean)]); tmp.unlink(); raw.unlink()
        parts.append(clean)
    lst = work / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
    pic = work / "picture.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(pic)])
    for p in parts: p.unlink()
    return pic


def esc(t):
    return t.replace("'", "’").replace(":", "\\:").replace(",", "\\,")


def overlay(pic, total, quote, music, mstart, out, font, size, y):
    y0 = int(H * y)
    dt = ",".join(f"drawtext=fontfile={font}:text='{esc(line)}':fontsize={size}:fontcolor=white:shadowcolor=black@0.45:shadowx=0:shadowy=2:"
                  f"x=(w-text_w)/2:y={y0 + i * int(size * 1.25)}:enable='gte(t,0.25)'" for i, line in enumerate(quote))
    run(["ffmpeg", "-v", "error", "-y", "-i", str(pic), "-ss", str(mstart), "-i", str(music),
         "-filter_complex", f"[0:v]{dt},format=yuv420p[v];[1:a]atrim=0:{total:.3f},afade=t=in:d=0.3,afade=t=out:st={total - 1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--job", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); job = json.loads(Path(a.job).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"; work.mkdir(exist_ok=True)
    global ALLOW_INPAINT; ALLOW_INPAINT = bool(job.get("allow_inpaint"))
    musics = {k: music_file(v, work) for k, v in job["music"].items()}
    first = next(iter(job["music"])); beat, _ = beat_info(musics[first], job["music"][first].get("start"))
    shot_s = beat * int(job.get("beats_per_shot", 3)); total = shot_s * len(job["shots"])
    pic = clean_picture(job["shots"], shot_s, work)
    font = FONTS / job.get("font", "InterDisplay-SemiBold.ttf"); name = job.get("name", "reel"); variants = []
    for q, lines in job["quotes"].items():
        for mk, mp in musics.items():
            _, ms = beat_info(mp, job["music"][mk].get("start"))
            vid = f"montage_q{q}_{mk}"; f = out / f"{name}__{vid}.mp4"
            overlay(pic, total, lines, mp, ms, f, font, int(job.get("size", 50)), float(job.get("y", 0.47)))
            variants.append({"id": vid, "file": f.name, "attrs": {"format": "montage", "captions": False, "hook": int(q), "music": True, "track": mk}, "hookText": " ".join(lines)})
            print(f, flush=True)
    pic.unlink()
    (out / "variants.json").write_text(json.dumps({"base": name, "seconds": round(total, 2), "variants": variants}, indent=1))


if __name__ == "__main__":
    main()
