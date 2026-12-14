#!/usr/bin/env python3
"""Check the sound of a cut BEFORE any version is made from it (Dec 13, Andrew: "a big long gap in audio before 'follow for
more tips'… parts where it cuts me off"). Exit 1 with reasons on any FAIL; fix the cut and run it again.

  python3 tools/cut_check.py clean.mp4 --expect words.json [--joins joins.json] [--max-gap 0.45] [--no-transcribe]

Checks:
  gaps      no quiet stretch longer than --max-gap anywhere (the last 0.6 s may be quiet: the video ends)
  clipped   no join (joins.json from word_cut.py) falls inside a word of words.json
  words     (needs faster-whisper) the cut is transcribed again and must contain the words you meant to keep (words.json from
            word_cut.py) in order: ≥ 97 % found, and the first and last word of every sentence present (a cut-off shows up here)
Prints JSON {ok, problems:[{check, at, detail}]}.
"""
import argparse, json, re, subprocess, sys
import numpy as np


def pcm(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def levels(x, sr=16000, win=0.02):
    w = int(sr * win); n = len(x) // w
    return 20 * np.log10(np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9), win


def quiet_threshold(db):
    talk = np.percentile(db, 90)              # how loud speech is in this file
    floor = np.percentile(db, 10)             # room noise
    return max(floor + 6, talk - 30)


def gaps(db, win, thr, max_gap, total):
    out, start = [], None
    for i, v in enumerate(list(db) + [0]):
        q = v < thr
        if q and start is None: start = i
        if not q and start is not None:
            s, e = start * win, i * win
            if e - s > max_gap and e < total - 0.6 and s > 0.15:
                out.append({"check": "gaps", "at": round(s, 2), "detail": f"{e - s:.2f} s of silence ({s:.2f}-{e:.2f} s)"})
            start = None
    return out


def word_gaps(expect, max_gap):
    """Pauses between the planned words (words.json). Works under a music bed, where the level check can't tell music from speech."""
    out = []
    for a, b in zip(expect, expect[1:]):
        g = float(b["s"]) - float(a["e"])
        if g > max_gap:
            out.append({"check": "gaps", "at": round(float(a["e"]), 2), "detail": f"{g:.2f} s between \"{a['w']}\" and \"{b['w']}\""})
    return out


def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower())


def word_check(path, expect):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return [], "faster-whisper not installed: word check skipped (pip install faster-whisper)"
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(pcm(path), language="en", word_timestamps=True)
    got = [norm(w.word) for s in segs for w in (s.words or []) if norm(w.word)]
    want = [norm(w["w"]) for w in expect if norm(w["w"])]
    # in-order match (longest common subsequence)
    n, k = len(want), len(got)
    dp = np.zeros((n + 1, k + 1), np.int32)
    for i in range(n - 1, -1, -1):
        for j in range(k - 1, -1, -1):
            dp[i, j] = dp[i + 1, j + 1] + 1 if want[i] == got[j] else max(dp[i + 1, j], dp[i, j + 1])
    found, missing, i, j = dp[0, 0], [], 0, 0
    while i < n:
        if j < k and want[i] == got[j]: i += 1; j += 1
        elif j < k and dp[i, j + 1] >= dp[i + 1, j]: j += 1
        else: missing.append((i, want[i])); i += 1
    probs = []
    if n and found / n < 0.97:
        probs.append({"check": "words", "at": None, "detail": f"only {found}/{n} planned words are heard; missing: {' '.join(w for _, w in missing[:15])}"})
    # first / last word of each sentence (cut-offs)
    ends = set()
    for idx, w in enumerate(expect):
        if idx == 0 or re.search(r"[.?!]$", expect[idx - 1]["w"]): ends.add(idx)
        if re.search(r"[.?!]$", w["w"]) or idx == len(expect) - 1: ends.add(idx)
    for idx, w in missing:
        if idx in ends:
            probs.append({"check": "words", "at": expect[idx]["s"], "detail": f"sentence edge word \"{expect[idx]['w']}\" isn't heard (cut off?)"})
    return probs, None


def join_check(joins, expect):
    """Each join word_cut made (joins.json) must sit between two words of the cut, never inside one."""
    out = []
    for t in joins:
        w = next((w for w in expect if w["s"] + 0.03 < t < w["e"] - 0.03), None)
        if w: out.append({"check": "clipped", "at": round(t, 2), "detail": f"a join lands inside \"{w['w']}\""})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video")
    ap.add_argument("--expect", default=None); ap.add_argument("--max-gap", type=float, default=0.45)
    ap.add_argument("--no-transcribe", action="store_true")
    ap.add_argument("--joins", default=None, help="joins.json from word_cut.py (where pieces were joined)")
    ap.add_argument("--logic", default=None, help="logic.json from word_cut.py: FAIL when a part starts by leaning on words that were cut "
                    "(\"then paste this URL\" with the step before it gone), unless that segment says lead_in_ok with a reason")
    ap.add_argument("--music", action="store_true", help="the file has a music bed: judge pauses from --expect word timings, not loudness "
                    "(music fills the quiet, so the level check would flag his normal short pauses). Needs --expect.")
    a = ap.parse_args()
    x = pcm(a.video); total = len(x) / 16000
    db, win = levels(x); thr = quiet_threshold(db)
    expect = json.load(open(a.expect)) if a.expect else []
    joins = json.load(open(a.joins)) if a.joins else []
    logic = json.load(open(a.logic)) if a.logic else []
    tail = []
    if expect and total - float(expect[-1]["e"]) < 0.15:   # Dec 14: "and that's it" ended on half of "it"
        tail = [{"check": "end", "at": round(total, 2), "detail": f"the video ends {total - float(expect[-1]['e']):.2f} s after its last word \"{expect[-1]['w']}\"; let it play out (≥ 0.15 s)"}]
    if a.music and not expect: sys.exit("--music needs --expect words.json")
    probs = ([] if a.music else gaps(db, win, thr, a.max_gap, total)) + (word_gaps(expect, a.max_gap) if expect else []) + join_check(joins, expect) + tail + [
        {"check": "logic", "at": j["join"], "detail": f"join {j['join']} starts \"{j['after'][:50]}\" but the lead-in was cut: …{j['cut_before_after'][-100:]}"}
        for j in logic if j.get("leans_on_cut") and not j.get("ok")]
    note = None
    if expect and not a.no_transcribe:
        p, note = word_check(a.video, expect); probs += p
    res = {"ok": not probs, "seconds": round(total, 2), "problems": probs, **({"note": note} if note else {})}
    print(json.dumps(res, indent=1))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
