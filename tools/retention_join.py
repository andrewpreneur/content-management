#!/usr/bin/env python3
"""Where did people stop watching, and what was being SAID right then? Retention curve x our own transcript.

Ported from yalyze (github.com/qjc-office/yalyze, MIT, commit f8f5c2d; vendored in vendor/yalyze/bundle.py):
join_retention + top_drops. yalyze needs Gemini to split the video into segments; we already have word-timed
transcripts (tools/transcribe.py), so segments come from the transcript and no AI key is needed.

  python3 tools/retention_join.py transcript.json retention.(csv|json) OUT_DIR [--duration SEC] [--chunk 8] [--top 3]

retention file: one row per point of the curve. Columns are matched loosely (case-insensitive):
  position : "elapsed_ratio" / "elapsedVideoTimeRatio" / "position" / "video position (%)"  (0-1 or 0-100)
             or "seconds" / "time" / "t" (seconds)
  watching : "audience_watch_ratio" / "audienceWatchRatio" / "retention" / "absolute audience retention (%)"  (0-1, 0-100, or >1 for rewatches)
  optional : "relative_retention_performance" / "relativeRetentionPerformance"
YouTube Analytics API (audienceRetention report) and YouTube Studio's retention export both fit. A JSON list of dicts works too.
Writes OUT_DIR/retention_join.json and retention_join.md (table + the biggest drops with the words spoken there).
Facts only: the "why" is for a human or Claude to judge (see .claude/skills/retention-report/).
"""
import argparse, csv, json, re
from pathlib import Path

POS_RATIO = ("elapsed_ratio", "elapsedvideotimeratio", "position", "video position")
POS_SEC = ("seconds", "time", "t", "elapsed_seconds")
WATCH = ("audience_watch_ratio", "audiencewatchratio", "absolute audience retention", "retention", "watch")
REL = ("relative_retention_performance", "relativeretentionperformance", "relative")


def pick(row, names):
    keys = {re.sub(r"\s+", " ", k.strip().lower()): k for k in row}
    for n in names:
        for k, orig in keys.items():
            if k == n or k.startswith(n):
                v = str(row[orig]).strip().rstrip("%")
                if v not in ("", "None"): return float(v)
    return None


def load_curve(path, duration):
    p = Path(path)
    rows = json.load(open(p)) if p.suffix == ".json" else list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))
    if isinstance(rows, dict): rows = rows.get("rows") or rows.get("retention") or []
    pts = []
    for r in rows:
        w = pick(r, WATCH)
        if w is None: continue
        t = pick(r, POS_SEC) if pick(r, POS_RATIO) is None else None
        if t is None:
            x = pick(r, POS_RATIO)
            if x is None: continue
            t = (x / 100 if x > 1 else x) * duration
        pts.append({"t": t, "w": w, "p": pick(r, REL) or 0.0})
    if pts and max(p["w"] for p in pts) > 3:  # percentages
        for p in pts: p["w"] /= 100
    return sorted(pts, key=lambda x: x["t"])


def chunks(path, size):
    """Transcript segments merged into ~size-second pieces that end on a segment edge."""
    d = json.load(open(path)); segs = d["segments"] if isinstance(d, dict) else d
    out, cur = [], None
    for s in segs:
        if cur and s["end"] - cur["start"] > size:
            out.append(cur); cur = None
        cur = cur or {"start": s["start"], "end": s["end"], "text": ""}
        cur["end"] = s["end"]; cur["text"] = (cur["text"] + " " + s.get("text", "").strip()).strip()
    if cur: out.append(cur)
    return out


def at(pts, t):
    """Curve value at time t (linear between points, flat beyond the ends)."""
    if t <= pts[0]["t"]: return pts[0]["w"]
    for a, b in zip(pts, pts[1:]):
        if a["t"] <= t <= b["t"]:
            return a["w"] if b["t"] == a["t"] else a["w"] + (b["w"] - a["w"]) * (t - a["t"]) / (b["t"] - a["t"])
    return pts[-1]["w"]


def join_retention(segments, pts, duration):
    """yalyze's join, with one fix: retention is read AT each segment's start and end (interpolated), so a cliff that
    falls between two curve samples is charged to the segment it happens in instead of being lost between segments."""
    out = []
    for idx, seg in enumerate(segments):
        s = seg["start"]
        e = max(seg["end"], float(duration)) if idx == len(segments) - 1 else segments[idx + 1]["start"]
        inside = [p for p in pts if s <= p["t"] < e] or [min(pts, key=lambda p: abs(p["t"] - s))]
        ws, we = at(pts, s), at(pts, e)
        out.append({"start": round(s, 1), "end": round(seg["end"], 1), "said": seg["text"], "watch_start": round(ws, 4),
                    "watch_end": round(we, 4), "drop_pct": round((ws - we) * 100, 2),
                    "rel_perf_avg": round(sum(p["p"] for p in inside) / len(inside), 3), "points": len(inside)})
    return out


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript"); ap.add_argument("retention"); ap.add_argument("out")
    ap.add_argument("--duration", type=float, help="video length in seconds (default: end of transcript)")
    ap.add_argument("--chunk", type=float, default=8.0, help="segment size in seconds (shorts: 3-5, long form: 20-40)")
    ap.add_argument("--top", type=int, default=3)
    a = ap.parse_args()
    segs = chunks(a.transcript, a.chunk)
    duration = a.duration or segs[-1]["end"]
    pts = load_curve(a.retention, duration)
    if not pts: raise SystemExit("no retention points found: check the column names (see --help)")
    joined = join_retention(segs, pts, duration)
    drops = sorted([j for j in joined if j["drop_pct"] is not None], key=lambda j: -j["drop_pct"])[:a.top]
    hook = next((p["w"] for p in pts if p["t"] >= 3.0), None)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    res = {"duration": duration, "points": len(pts), "watching_at_3s": hook, "watching_at_end": pts[-1]["w"],
           "segments": joined, "top_drops": drops}
    json.dump(res, open(out / "retention_join.json", "w"), indent=1)
    f = lambda v: "—" if v is None else f"{v:.2f}"
    L = [f"# Retention x transcript", "", f"- Still watching at 3 s: {f(hook)} · at the end: {f(pts[-1]['w'])} · {len(pts)} curve points", "",
         "## Biggest drops (what was said there)", ""]
    L += [f"- **{mmss(d['start'])}–{mmss(d['end'])}  −{d['drop_pct']:.1f} pts**: \"{d['said'][:160]}\"" for d in drops]
    L += ["", "## Every segment", "", "| Time | Watching (start→end) | Drop | Rel. perf | Said |", "|---|---|---|---|---|"]
    L += [f"| {mmss(j['start'])}–{mmss(j['end'])} | {f(j['watch_start'])}→{f(j['watch_end'])} | {f(j['drop_pct'])} | {f(j['rel_perf_avg'])} | {j['said'][:90]} |" for j in joined]
    (out / "retention_join.md").write_text("\n".join(L) + "\n")
    print(json.dumps({"segments": len(joined), "top_drops": [(mmss(d["start"]), d["drop_pct"]) for d in drops], "out": str(out)}))


if __name__ == "__main__":
    main()
