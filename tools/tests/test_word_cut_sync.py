"""Sync test for word_cut.py (Dec 13: pieces joined with the concat demuxer drifted up to 0.5 s behind the picture).
A 40 s source has a white frame and a beep at the same moment every second; 13 one-word pieces are cut out of it and every beep
must still land on its flash (within ~1.5 frames, and no build-up). Run: python3 tools/tests/test_word_cut_sync.py"""
import json, os, subprocess, sys, tempfile
import numpy as np

TOOL = os.path.join(os.path.dirname(__file__), "..", "word_cut.py")


def measure(f):
    fr = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=16:16,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    v = np.frombuffer(fr, np.uint8).reshape(-1, 256).mean(1)
    flashes = [i / 30 for i in range(len(v)) if v[i] > 128 and (i == 0 or v[i - 1] <= 128)]
    au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                                      capture_output=True).stdout, np.int16).astype(float)
    loud, beeps, i = np.abs(au) > 800, [], 0
    while i < len(loud):
        if loud[i]: beeps.append(i / 48000); i += int(0.3 * 48000)
        else: i += 1
    return flashes, beeps


with tempfile.TemporaryDirectory() as d:
    src = os.path.join(d, "src.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=320x568:r=30:d=40", "-f", "lavfi", "-i",
                    "sine=f=1000:sample_rate=48000:d=40", "-filter_complex",
                    "[0:v]drawbox=c=white:t=fill:enable='lt(mod(t-0.5\\,1)\\,0.0334)'[v];[1:a]volume='if(lt(mod(t-0.5\\,1)\\,0.05)\\,1\\,0)':eval=frame[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-g", "250", "-c:a", "aac", "-ar", "44100", src], check=True)
    words = [{"w": f"w{k}", "s": k + 0.45, "e": k + 0.6} for k in range(40)]
    json.dump({"segments": [{"words": words}]}, open(os.path.join(d, "tr.json"), "w"))
    json.dump({"sources": {"A": {"file": "src.mov", "transcript": "tr.json"}},
               "segments": [{"src": "A", "from": k, "to": k} for k in range(1, 38, 3)]}, open(os.path.join(d, "plan.json"), "w"))
    out = os.path.join(d, "out.mp4")
    subprocess.run([sys.executable, TOOL, os.path.join(d, "plan.json"), out], check=True, capture_output=True)
    flashes, beeps = measure(out)
    off = [round((b - f) * 1000) for b, f in zip(beeps, flashes)]
    print("pieces", len(flashes), "beeps", len(beeps), "offsets ms", off)
    assert len(flashes) == 13 and len(beeps) == 13, "every piece must keep its flash and its beep"
    assert max(abs(o) for o in off) <= 50, "sound and picture must stay within ~1.5 frames"
    assert abs(np.mean(off[-4:]) - np.mean(off[:4])) < 25, "no drift building up across joins"
    print("ok")
