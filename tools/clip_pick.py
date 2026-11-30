#!/usr/bin/env python3
"""Clip picker: long recording -> standalone short-form clips that start and end on clean cuts.

Ported from AutoClip (github.com/artbyjazi/autoclip, MIT, commit 5d0eac3; vendored in vendor/autoclip/):
its harsh clip rubric (vendor/autoclip/prompts/highlight_v1.txt) and its boundary refinement
(sentence snap -> duration clamp -> cut inside measured silence). Standard library + ffmpeg only.

Two steps, so ANY model can do the picking (the platform's cheap AI via planUrl, or Claude reading the files):

  1) python3 tools/clip_pick.py prompt transcript.json OUT_DIR [--rubric autoclip|virality] [--window 480 --overlap 60]
     Writes OUT_DIR/window_01.txt ... : the rubric + that stretch of transcript as [index]word. Send each to the model.
     The model answers {"clips": [{"start_word_index", "end_word_index", "title", "hook", "score", "reason"}]}.

  2) python3 tools/clip_pick.py refine transcript.json answers.json OUT.json [--audio SOURCE.mp4] [--min 20 --max 60] [--top 10]
     answers.json = one answer object, or a list of them (one per window). Checks each hook against the real words,
     snaps to sentence edges, fits the length, nudges the cut into real silence (if --audio), drops overlaps
     (highest score wins). OUT.json has the clips plus a reel.py-ready "segments" list for each.

transcript.json comes from tools/transcribe.py. This only proposes clips; nothing is rendered or posted.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUBRICS = {"autoclip": ROOT / "vendor/autoclip/prompts/highlight_v1.txt"}
SENTENCE_END = re.compile(r"[.!?…]+[\"'”’)\]]*$")

SENTENCE_SEARCH_WORDS = 12
FALLBACK_LEAD_S, FALLBACK_TAIL_S = 0.25, 0.35
SILENCE_SEARCH_RADIUS_S, SILENCE_LEAD_S, SILENCE_TAIL_S, SILENCE_MARGIN_S = 0.75, 0.12, 0.28, 0.04


def load_words(path):
    d = json.load(open(path))
    segs = d["segments"] if isinstance(d, dict) else d
    words = []
    for s in segs:
        ws = s.get("words") or []
        for i, w in enumerate(ws):
            text = (w.get("w") or w.get("word") or "").strip()
            if not text: continue
            # whisper sometimes drops the full stop on the last word of a segment; the segment text keeps it
            if i == len(ws) - 1 and SENTENCE_END.search(s.get("text", "").strip()) and not SENTENCE_END.search(text):
                text += "."
            words.append({"w": text, "s": float(w.get("s", w.get("start", 0))), "e": float(w.get("e", w.get("end", 0)))})
    return words


def ends(words, i):
    return bool(SENTENCE_END.search(words[i]["w"]))


# ---------------------------------------------------------------- step 1: prompts

def windows(words, window_s, overlap_s):
    """Overlapping windows of speech, so a moment cut in half by one window is whole in the next."""
    out, cur = [], 0
    while cur < len(words):
        end_t = words[cur]["s"] + window_s
        last = cur
        while last + 1 < len(words) and words[last + 1]["e"] <= end_t: last += 1
        out.append((cur, last))
        if last >= len(words) - 1: break
        nxt_t = words[last]["e"] - overlap_s
        nxt = next((i for i in range(cur + 1, last + 1) if words[i]["s"] >= nxt_t), last + 1)
        cur = max(nxt, cur + 1)
    return out


def virality_rubric():
    src = (ROOT / "vendor/ai-shorts-generator/highlights.py").read_text()
    crit = src.split('VIRALITY_CRITERIA = """', 1)[1].split('"""', 1)[0].strip()
    base = RUBRICS["autoclip"].read_text()
    return base.replace("## Boundaries", "## Extra signals to look for (from AI-Youtube-Shorts-Generator, MIT)\n\n" + crit + "\n\n## Boundaries", 1)


def cmd_prompt(a):
    words = load_words(a.transcript)
    rubric = virality_rubric() if a.rubric == "virality" else RUBRICS["autoclip"].read_text()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    wins = windows(words, a.window, a.overlap)
    for n, (s, e) in enumerate(wins, 1):
        body = " ".join(f"[{i}]{words[i]['w']}" for i in range(s, e + 1))
        (out / f"window_{n:02d}.txt").write_text(f"{rubric}\n\n## Transcript section (words {s}-{e}, {words[s]['s']:.0f}s-{words[e]['e']:.0f}s)\n\n{body}\n")
    print(json.dumps({"windows": len(wins), "words": len(words), "dir": str(out)}))


# ---------------------------------------------------------------- step 2: refine

def snap_start(words, i):
    if i <= 0: return 0
    for off in range(SENTENCE_SEARCH_WORDS + 1):
        for c in (i - off, i + off):  # ties prefer earlier: starting wide is recoverable, a clipped hook is not
            if c <= 0: return 0
            if c < len(words) and ends(words, c - 1): return c
    return i


def snap_end(words, i):
    last = len(words) - 1
    if i >= last: return last
    for off in range(SENTENCE_SEARCH_WORDS + 1):
        for c in (i + off, i - off):  # ties prefer later: end on the complete thought
            if c >= last: return last
            if c >= 0 and ends(words, c): return c
    return i


def clamp(words, s, e, lo, hi):
    dur = lambda j: words[j]["e"] - words[s]["s"]
    if dur(e) > hi:
        fit = [c for c in range(e, s, -1) if dur(c) <= hi]
        if not fit: return None
        e = next((c for c in fit if ends(words, c)), fit[0])
    if dur(e) < lo:
        for c in range(e + 1, len(words)):
            if dur(c) > hi: break
            if ends(words, c):
                e = c
                if dur(e) >= lo: break
    return e if lo <= dur(e) <= hi else None


def silences(src, noise_db=-35, min_s=0.2):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", f"silencedetect=noise={noise_db}dB:d={min_s}",
                        "-f", "null", "-"], capture_output=True, text=True)
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m: start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None: out.append((start, float(m.group(1)))); start = None
    return out


def _near(t, sil, key):
    best, dist = None, SILENCE_SEARCH_RADIUS_S
    for x in sil:
        d = abs(x[key] - t)
        if d <= dist: best, dist = x, d
    return best


def align_start(t, sil):
    x = _near(t, sil, 1)
    if not x: return max(0.0, t - FALLBACK_LEAD_S)
    return max(0.0, max(min(x[0] + SILENCE_MARGIN_S, x[1]), min(x[1] - SILENCE_LEAD_S, t)))


def align_end(t, sil):
    x = _near(t, sil, 0)
    if not x: return t + FALLBACK_TAIL_S
    return max(t, min(x[0] + SILENCE_TAIL_S, max(x[1] - SILENCE_MARGIN_S, x[0])))


def norm(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).split()


def cmd_refine(a):
    words = load_words(a.transcript)
    raw = json.load(open(a.answers))
    answers = raw if isinstance(raw, list) else [raw]
    cands = [c for ans in answers for c in (ans.get("clips") or [])]
    sil = silences(a.audio) if a.audio else []
    kept, dropped = [], []
    for c in cands:
        try:
            s, e = int(c["start_word_index"]), int(c["end_word_index"])
        except (KeyError, TypeError, ValueError):
            dropped.append({"clip": c, "why": "no word indexes"}); continue
        if not (0 <= s < e < len(words)):
            dropped.append({"clip": c, "why": "indexes outside the transcript"}); continue
        hook = norm(c.get("hook", ""))[:4]
        if hook:  # the model quotes its opening words: find them near its index and start there
            lo = max(0, s - SENTENCE_SEARCH_WORDS)
            near = [norm(w["w"]) for w in words[lo:s + SENTENCE_SEARCH_WORDS + len(hook)]]
            flat = [(lo + i, t) for i, ts in enumerate(near) for t in ts]
            hits = [flat[i][0] for i in range(len(flat)) if [t for _, t in flat[i:i + len(hook)]] == hook]
            if not hits:
                dropped.append({"clip": c, "why": "hook words not found near start_word_index"}); continue
            s = min(hits, key=lambda h: abs(h - s))
            if s >= e: dropped.append({"clip": c, "why": "hook is after the end"}); continue
        s, e = snap_start(words, s), snap_end(words, e)
        e = clamp(words, s, e, a.min, a.max) if e > s else None
        if e is None:
            dropped.append({"clip": c, "why": f"can't fit {a.min}-{a.max}s on sentence edges"}); continue
        t0, t1 = align_start(words[s]["s"], sil), align_end(words[e]["e"], sil)
        if t1 - t0 > a.max: t1 = t0 + a.max
        kept.append({"title": c.get("title", ""), "score": int(c.get("score", 0) or 0), "reason": c.get("reason", ""),
                     "hook": " ".join(w["w"] for w in words[s:s + 12]), "start_word": s, "end_word": e,
                     "start": round(t0, 2), "end": round(t1, 2), "seconds": round(t1 - t0, 1),
                     "text": " ".join(w["w"] for w in words[s:e + 1]),
                     "segments": [{"a": [round(t0, 2), round(t1, 2)], "v": None, "layout": "screen"}]})
    kept.sort(key=lambda k: -k["score"])
    final = []
    for k in kept:  # greedy: highest score wins each overlapping cluster
        if all(k["end"] <= f["start"] or k["start"] >= f["end"] for f in final): final.append(k)
        else: dropped.append({"clip": k["title"], "why": "overlaps a higher-scoring clip"})
    final = final[:a.top]
    json.dump({"source": a.transcript, "silence_aligned": bool(sil), "clips": final, "dropped": dropped}, open(a.out, "w"), indent=1)
    print(json.dumps({"clips": len(final), "dropped": len(dropped), "out": a.out}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompt"); p.add_argument("transcript"); p.add_argument("out")
    p.add_argument("--rubric", choices=["autoclip", "virality"], default="autoclip")
    p.add_argument("--window", type=float, default=480); p.add_argument("--overlap", type=float, default=60)
    r = sub.add_parser("refine"); r.add_argument("transcript"); r.add_argument("answers"); r.add_argument("out")
    r.add_argument("--audio"); r.add_argument("--min", type=float, default=20); r.add_argument("--max", type=float, default=60)
    r.add_argument("--top", type=int, default=10)
    a = ap.parse_args()
    if a.cmd == "prompt" and a.overlap >= a.window: sys.exit("--overlap must be smaller than --window")
    (cmd_prompt if a.cmd == "prompt" else cmd_refine)(a)


if __name__ == "__main__":
    main()
