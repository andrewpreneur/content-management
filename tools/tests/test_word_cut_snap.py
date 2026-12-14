"""word_cut --reel moves cut edges to the real sound (Dec 14: transcript word times were off by up to 0.4 s and clipped words).
The source has 0.30 s tones; the transcript is deliberately wrong (starts 0.25 s late, ends 0.18 s early). With snapping every
tone survives whole; without it (--no-snap) they get clipped. Run: python3 tools/tests/test_word_cut_snap.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
TOOL = os.path.join(os.path.dirname(__file__), "..", "word_cut.py")

def kept(f):
    au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(float)
    au = au[:len(au) // 160 * 160]
    return (np.abs(au.reshape(-1, 160)).max(1) > 800).sum() * 0.01 / 4

with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=320x568:r=30:d=20", "-f", "lavfi", "-i", "sine=f=300:sample_rate=48000:d=20",
                    "-filter_complex", "[1:a]volume='if(between(mod(t\\,1)\\,0.5\\,0.8)\\,1\\,0)':eval=frame[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "libx264", "-c:a", "aac", os.path.join(d, "src.mov")], check=True)
    words = [{"w": f"w{k}", "s": k + 0.75, "e": k + 0.77} for k in range(20)]
    json.dump({"segments": [{"words": words}]}, open(os.path.join(d, "tr.json"), "w"))
    json.dump({"sources": {"A": {"file": "src.mov", "transcript": "tr.json"}}, "segments": [{"src": "A", "from": k, "to": k} for k in (2, 6, 10, 14)]},
              open(os.path.join(d, "plan.json"), "w"))
    res = {}
    for m in ("", "--no-snap"):
        out = os.path.join(d, f"out{m}.mp4")
        subprocess.run([sys.executable, TOOL, os.path.join(d, "plan.json"), out, "--reel", *([m] if m else [])], check=True, capture_output=True)
        res[m or "snap"] = round(kept(out), 2)
    print(res)
    assert res["snap"] >= 0.28, "snapped pieces must keep the whole word"
    assert res["--no-snap"] < 0.2, "the test must actually have wrong timings"
    print("ok")
