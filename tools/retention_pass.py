#!/usr/bin/env python3
"""Retention pass (Dec 1, Andrew: "run every video through the retention pass: a hook that isn't paid off straight away, something
leading to the next hook, and a pattern interrupt so people keep watching").

Reads a word-timed transcript and returns a plan the format engine (tools/format_engine.py) renders:
  sentences   [{i, s, e, text, words, key}]            key = the short phrase worth putting on screen (highlight words first)
  opens       {"start": [ranges], "question": [ranges]} timeline orders: as filmed, or the strongest QUESTION first as a cold
              open (the tension), then the video from the top (so the answer comes later = an open loop)
  interrupts  [t, ...]                                  sentence boundaries every 4-6 s where the picture should change
  score       {hook_s, payoff_s, longest_static_s, interrupts_per_10s, notes[]}  (before → after)

  python3 tools/retention_pass.py transcript.json [--plan plan.json] [--every 5] > retention.json
Rules (from herk-edit-kit short-form-edit quality gates + our own): hook under 3 s, the payoff must NOT land in the first 5 s
(if it does, open on the question instead), nothing on screen stays the same for more than ~6 s, one change per sentence max.
"""
import argparse, json, re, sys
from pathlib import Path

STOP = set("a an the and or but so to of in on at for with is it it's that this i you he she we they be are was were if when then do don't not your my me what can has have will".split())


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!]$", w["w"].strip()) or (len(cur) > 28 and w["w"].strip().endswith(",")):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, ws in enumerate(out):
        res.append({"i": i, "s": round(ws[0]["s"], 3), "e": round(ws[-1]["e"], 3), "text": " ".join(x["w"].strip() for x in ws), "words": ws})
    return res


def key_phrase(sent, highlight, max_words=6):
    """The clause (split at , ; :) that holds a highlight word, trimmed to max_words around it; else the first content clause."""
    clauses, cur = [], []
    for w in sent["words"]:
        cur.append(w["w"].strip())
        if re.search(r"[,;:.?!]$", w["w"].strip()): clauses.append(cur); cur = []
    if cur: clauses.append(cur)
    norm = lambda t: re.sub(r"[^\w']", "", t).lower()
    def trim(c, k):
        if len(c) <= max_words:
            while len(c) > 2 and norm(c[-1]) in STOP: c = c[:-1]
            return c
        lo = max(0, min(k - max_words // 2, len(c) - max_words)); c = c[lo:lo + max_words]
        while len(c) > 2 and norm(c[-1]) in STOP: c = c[:-1]      # never end on "the", "and", "in what"...
        return c
    for c in clauses:
        hits = [k for k, t in enumerate(c) if norm(t) in highlight]
        if hits: return " ".join(trim(c, hits[0])).strip(" ,;:.")
    for c in clauses:
        if sum(1 for t in c if norm(t) not in STOP) >= 2: return " ".join(trim(c, 0)).strip(" ,;:.")
    return None


def plan(tx, highlight=(), every=5.0):
    words = [w for s in tx["segments"] for w in s["words"]]
    total = words[-1]["e"] + 0.3
    S = sentences(words); hl = {h.lower() for h in highlight}
    for s in S: s["key"] = key_phrase(s, hl)
    questions = [s for s in S if s["text"].endswith("?") and s["s"] > 8 and (s["e"] - s["s"]) < 6]
    q = max(questions, key=lambda s: (len(s["text"]) < 70, s["s"])) if questions else None
    opens = {"start": [[0.0, total]]}
    if q: opens["question"] = [[max(0, q["s"] - 0.05), q["e"] + 0.25], [0.0, total]]
    # pattern interrupts: sentence boundaries, at least `every` s apart, also split long sentences at commas
    cuts, last = [], 0.0
    bounds = [s["e"] for s in S[:-1]] + [w["e"] for w in words if w["w"].strip().endswith(",")]
    for b in sorted(bounds):
        if b - last >= every * 0.8 and total - b > 2.5: cuts.append(round(b, 3)); last = b
    first_payoff = next((s["e"] for s in S if any(re.sub(r"[^\w']", "", w["w"]).lower() in hl for w in s["words"])), None)
    notes = []
    if first_payoff is not None and first_payoff < 5: notes.append(f"payoff lands at {first_payoff:.1f}s: open on the question (open=question) so the answer is earned")
    longest = max([b - a for a, b in zip([0] + cuts, cuts + [total])])
    return {"total": round(total, 3), "sentences": [{k: v for k, v in s.items() if k != "words"} for s in S], "opens": opens, "question": q and q["text"],
            "interrupts": cuts, "score": {"hook_s": round(S[0]["e"], 2), "payoff_s": first_payoff, "longest_static_before_s": round(total, 1),
                                          "longest_static_after_s": round(longest, 1), "interrupts_per_10s": round(10 * len(cuts) / total, 2), "notes": notes}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("transcript"); ap.add_argument("--plan"); ap.add_argument("--every", type=float, default=5.0)
    a = ap.parse_args(); tx = json.loads(Path(a.transcript).read_text())
    hl = json.loads(Path(a.plan).read_text()).get("highlight", []) if a.plan else []
    print(json.dumps(plan(tx, hl, a.every), indent=1))
