"""The read-through (Dec 14, Andrew: the Meta Ads cut went "…Grok bot and ChatGPT. Then paste this URL" with the step before it cut).
word_cut writes logic.json + readthrough.txt; a part that starts with "Then/So/And…" whose lead-in was cut is flagged, and cut_check
--logic fails on it unless the plan says lead_in_ok. Run: python3 tools/tests/test_word_cut_logic.py"""
import json, os, subprocess, sys, tempfile
T = os.path.join(os.path.dirname(__file__), "..")
txt = "This is how I run my ads with Claude Code . First go to Meta and copy your ad account ID . Then paste this URL into your AI".split()
words = [{"w": w, "s": 0.5 + i * 0.5, "e": 0.8 + i * 0.5} for i, w in enumerate(txt)]
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=320x568:r=30:d=20", "-f", "lavfi", "-i", "sine=f=300:d=20",
                    "-c:v", "libx264", "-c:a", "aac", os.path.join(d, "src.mov")], check=True)
    json.dump({"segments": [{"words": words}]}, open(os.path.join(d, "tr.json"), "w"))
    then, dot = txt.index("Then"), txt.index(".")
    def run(segs):
        json.dump({"sources": {"A": {"file": "src.mov", "transcript": "tr.json"}}, "segments": segs}, open(os.path.join(d, "plan.json"), "w"))
        subprocess.run([sys.executable, os.path.join(T, "word_cut.py"), os.path.join(d, "plan.json"), os.path.join(d, "o.mp4"), "--reel"], check=True, capture_output=True)
        return json.load(open(os.path.join(d, "logic.json")))
    bad = run([{"src": "A", "from": 0, "to": dot - 1}, {"src": "A", "from": then, "to": len(txt) - 1}])
    assert bad[0]["leans_on_cut"] and "copy your ad account ID" in bad[0]["cut_before_after"], bad
    assert "Then paste" in open(os.path.join(d, "readthrough.txt")).read()
    r = subprocess.run([sys.executable, os.path.join(T, "cut_check.py"), os.path.join(d, "o.mp4"), "--logic", os.path.join(d, "logic.json")], capture_output=True, text=True)
    assert r.returncode == 1 and '"logic"' in r.stdout, r.stdout
    good = run([{"src": "A", "from": 0, "to": dot - 1}, {"src": "A", "from": dot + 1, "to": len(txt) - 1}])
    assert not good[0]["leans_on_cut"], good
    print("ok")
