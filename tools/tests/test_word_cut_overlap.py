"""word_cut --reel never plays the same moment twice (Dec 15, Skydive v3: after snapping to the sound, a piece's end ran past the
next piece's start in the same take, so 7-9 frames of picture and sound played twice at "Seriously" and "computer").
Snapping is forced to push every end 0.3 s into the next piece; the output must still be no longer than the stretch it covers.
Run: python3 tools/tests/test_word_cut_overlap.py"""
import importlib.util, json, os, subprocess, sys, tempfile
TOOL = os.path.join(os.path.dirname(__file__), "..", "word_cut.py")

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

spec = importlib.util.spec_from_file_location("word_cut", TOOL); wc = importlib.util.module_from_spec(spec); spec.loader.exec_module(wc)
# what went wrong on Dec 15: each snapped end lands 0.3 s past where the next piece of the same take starts
wc.snap_to_sound = lambda path, pieces, ctx, **k: [(s, e + 0.3) for s, e in pieces]

with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=320x568:r=30:d=10", "-f", "lavfi", "-i", "sine=f=300:sample_rate=48000:d=10",
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-c:a", "aac", os.path.join(d, "src.mov")], check=True)
    words = [{"w": f"w{k}", "s": 2 + k * 0.4, "e": 2 + k * 0.4 + 0.3} for k in range(10)]
    json.dump({"segments": [{"words": words}]}, open(os.path.join(d, "tr.json"), "w"))
    json.dump({"sources": {"A": {"file": "src.mov", "transcript": "tr.json"}}, "segments": [{"src": "A", "from": k, "to": k} for k in range(10)]},
              open(os.path.join(d, "plan.json"), "w"))
    out = os.path.join(d, "out.mp4")
    sys.argv = ["word_cut.py", os.path.join(d, "plan.json"), out, "--reel"]
    wc.main()
    got = dur(out)
    # pieces start at (word start - pad_in); the last one ends 0.3 s past its padded end. Nothing in between may repeat.
    covers = (words[-1]["e"] + 0.25 + 0.3) - (words[0]["s"] - 0.10)
    print({"output": round(got, 3), "covers": round(covers, 3)})
    assert got <= covers + 0.05, "a moment of the take was played twice"
    print("ok")
