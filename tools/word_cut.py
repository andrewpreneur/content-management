#!/usr/bin/env python3
"""Cut a talking video on WORD boundaries, never inside a word, and never leave a long silence (Dec 13, Andrew: the Discovery
Day reels "cut me off" mid-sentence and had "a big long gap in audio before 'follow for more tips'").

  python3 tools/word_cut.py plan.json OUT.mp4 [--words-out words.json] [--pad-in 0.10] [--pad-out 0.20] [--max-pause 0.30]
                                              [--vf "crop=...,scale=1080:1920"] [--fps 30]

plan.json:
  {"sources": {"A": {"file": "IMG_9826.MOV", "transcript": "tA/transcript.json"},     # transcript = tools/transcribe.py output
               "B": {"file": "IMG_9827.MOV", "transcript": "tB/transcript.json"}},
   "segments": [{"src": "A", "from": 12, "to": 40},     # word indexes (inclusive) in that source's word list, in speaking order
                {"src": "B", "from": 0,  "to": 9}]}
  Get the word list with --list: python3 tools/word_cut.py plan.json --list  (prints "A  12  3.41-3.62  word" for every word).

How it cuts:
- A segment starts --pad-in before its first word and ends --pad-out after its last word, but never reaches into the word before
  or after (it stops halfway through the gap), so no word is clipped. Whisper often ends words a little early: the end pad covers it.
- Inside a segment, any pause between two kept words longer than --max-pause is shortened to --max-pause (breaths stay, dead air
  goes). The same applies between segments: no join is ever silent for more than --max-pause.
- Every piece gets a 12 ms audio fade in and out so joins don't click; picture and sound are cut at the same frame-snapped times.
Writes OUT.mp4, words.json ([{"w","s","e"}] retimed to OUT.mp4) and joins.json (where pieces meet), then run
  python3 tools/cut_check.py OUT.mp4 --expect words.json --joins joins.json
"""
import argparse, json, os, subprocess, sys, tempfile


def words_of(transcript_path):
    t = json.load(open(transcript_path))
    out = []
    for seg in t.get("segments", []):
        for w in seg.get("words", []):
            if str(w.get("w", "")).strip():
                out.append({"w": str(w["w"]).strip(), "s": float(w["s"]), "e": float(w["e"])})
    return out


def pieces_for(words, a, b, pad_in, pad_out, max_pause):
    """Time ranges (in the source) for kept words a..b: split wherever a pause is longer than max_pause."""
    prev_end = words[a - 1]["e"] if a > 0 else None
    next_start = words[b + 1]["s"] if b + 1 < len(words) else None
    start = words[a]["s"] - pad_in
    if prev_end is not None: start = max(start, (prev_end + words[a]["s"]) / 2)
    start = max(0.0, start)
    out, cur = [], start
    for i in range(a, b):
        gap = words[i + 1]["s"] - words[i]["e"]
        if gap > max_pause:  # keep half the allowed pause on each side of the gap
            out.append((cur, words[i]["e"] + max_pause / 2))
            cur = words[i + 1]["s"] - max_pause / 2
    end = words[b]["e"] + pad_out
    if next_start is not None: end = min(end, (words[b]["e"] + next_start) / 2)
    out.append((cur, end))
    return [(round(s, 3), round(e, 3)) for s, e in out if e - s > 0.05]


_LOUD = {}
def _loud(path):
    """10 ms frames where his voice is on (loudness over a per-file line between room noise and speech). Decoded once per file."""
    if path not in _LOUD:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        if not len(x): _LOUD[path] = None
        else:
            win = 160
            db = 20 * np.log10(np.sqrt((x[:len(x) // win * win].reshape(-1, win) ** 2).mean(1)) + 1e-9)
            _LOUD[path] = db > max(np.percentile(db, 10) + 8, np.percentile(db, 90) - 28)
    return _LOUD[path]


def snap_to_sound(path, ranges, words_by_range, look=0.40, pad_in=0.04, pad_out=0.06):
    """Reels: move each piece's edges to where his voice really starts/stops. Transcript word times can be off by up to 0.4 s
    (Dec 14: a late start and a clipped "GPT" came from trusting them). Uses the loudness of the source around each edge."""
    loud = _loud(path)
    if loud is None: return ranges
    at = lambda t: min(max(int(t * 100), 0), len(loud) - 1)
    out = []
    for (s, e), (prev_e, first_s, last_e, next_s) in zip(ranges, words_by_range):
        lo = max(prev_e if prev_e is not None else 0.0, first_s - look)        # never reach back into the word before
        i = at(lo)
        while i < at(first_s + 0.25) and not loud[i]: i += 1                  # first real sound of the first word
        ns = max(lo, i / 100 - pad_in) if loud[i] else s
        hi = min(next_s if next_s is not None else last_e + look, last_e + look)  # never run into the next word
        j = at(hi)
        while j > at(last_e - 0.25) and not loud[j]: j -= 1                   # last real sound of the last word
        ne = min(hi, (j + 1) / 100 + pad_out) if loud[j] else e
        out.append((round(ns, 3), round(max(ne, ns + 0.1), 3)))
    return out


CONNECTORS = {"then", "and", "so", "but", "also", "because", "cause", "'cause", "or", "plus", "next", "after", "afterwards", "which",
              "anyway", "same", "again", "otherwise", "instead", "finally", "lastly", "second", "third"}


def _clean(w): return "".join(ch for ch in w.lower() if ch.isalnum() or ch == "'")


def logic_joins(plan, src):
    """The read-through (Dec 14, Andrew: "this is how I run my ads… then paste this URL": the step before "then" was cut, so it made
    no sense). For every place two segments meet: the words heard on each side, the words that were CUT between them, and a flag when
    the next segment leans on what came before (starts with "then", "so", "and", "it", "this"…) but that lead-in isn't in the cut."""
    out, segs = [], plan["segments"]
    for i in range(1, len(segs)):
        a, b = segs[i - 1], segs[i]
        wa, wb = src[a["src"]]["words"], src[b["src"]]["words"]
        before = " ".join(w["w"] for w in wa[max(int(a["from"]), int(a["to"]) - 11): int(a["to"]) + 1])
        after = " ".join(w["w"] for w in wb[int(b["from"]): int(b["from"]) + 12])
        bl = int(b["from"])
        follows = a["src"] == b["src"] and int(a["to"]) + 1 == bl            # nothing cut in between
        lo_cut = int(a["to"]) + 1 if (a["src"] == b["src"] and int(a["to"]) < bl) else max(0, bl - 25)
        dropped = "" if follows or bl == 0 else " ".join(w["w"] for w in wb[max(lo_cut, bl - 25): bl])
        first = _clean(wb[bl]["w"]) if bl < len(wb) else ""
        leans = first in CONNECTORS and not follows and bl > 0
        out.append({"join": i, "before": before, "after": after, "cut_before_after": dropped, "leans_on_cut": leans,
                    "ok": bool(b.get("lead_in_ok")), "why_ok": b.get("lead_in_ok") if isinstance(b.get("lead_in_ok"), str) else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("out", nargs="?")
    ap.add_argument("--words-out", default=None)
    ap.add_argument("--pad-in", type=float, default=0.10); ap.add_argument("--pad-out", type=float, default=0.20)
    ap.add_argument("--max-pause", type=float, default=0.30)
    ap.add_argument("--vf", default=None, help="filter applied to every piece (crop/scale to 9:16)")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--list", action="store_true", help="print every source's numbered words and stop")
    ap.add_argument("--no-snap", action="store_true", help="with --reel: trust the transcript times (don't move edges to the sound)")
    ap.add_argument("--reel", action="store_true", help="REELS ONLY (Andrew, Dec 14): tight, almost match-cut joins. Every piece starts "
                    "0.04 s before its first word and ends 0.06 s after its last, pauses inside a take are cut to 0.12 s, so the video "
                    "starts on his first word and each clip runs straight into the next. The very end keeps 0.25 s. Long form: leave it off.")
    a = ap.parse_args()
    if a.reel: a.pad_in, a.pad_out, a.max_pause = 0.04, 0.06, 0.12
    plan = json.load(open(a.plan))
    base = os.path.dirname(os.path.abspath(a.plan))
    src = {k: {"file": os.path.join(base, v["file"]), "words": words_of(os.path.join(base, v["transcript"]))} for k, v in plan["sources"].items()}
    if a.list:
        for k, v in src.items():
            for i, w in enumerate(v["words"]): print(f"{k}\t{i}\t{w['s']:.2f}-{w['e']:.2f}\t{w['w']}")
        return
    if not a.out: sys.exit("OUT.mp4 is required")
    snap = lambda t: round(round(t * a.fps) / a.fps, 4)
    ranges, words_out, joins, t = [], [], [], 0.0
    for n_seg, seg in enumerate(plan["segments"]):
        ws = src[seg["src"]]["words"]
        last = n_seg == len(plan["segments"]) - 1
        lo, hi = int(seg["from"]), int(seg["to"])
        if not (0 <= lo <= hi < len(ws)): sys.exit(f"segment {seg} is outside {seg['src']}'s {len(ws)} words")
        pout = max(a.pad_out, 0.25) if (a.reel and last) else a.pad_out
        pieces = pieces_for(ws, lo, hi, a.pad_in, pout, a.max_pause)
        if a.reel and not a.no_snap:
            ctx = []
            for ps, pe in pieces:
                inside = [k for k in range(lo, hi + 1) if ws[k]["e"] > ps and ws[k]["s"] < pe] or [lo]
                k0, k1 = inside[0], inside[-1]
                ctx.append((ws[k0 - 1]["e"] if k0 > 0 else None, ws[k0]["s"], ws[k1]["e"], ws[k1 + 1]["s"] if k1 + 1 < len(ws) else None))
            snapped = snap_to_sound(src[seg["src"]]["file"], pieces, ctx, pad_in=a.pad_in, pad_out=pout)
            if last and snapped:
                # the video's very last word is never cut short (Dec 14, Andrew: "and that's it" lost the end of "it"): a soft final
                # consonant is quieter than the loudness line, so the end is never earlier than the transcript's end + 0.25 s
                ps, pe = snapped[-1]
                snapped[-1] = (ps, max(pe, pieces[-1][1]))
            pieces = snapped
        for s, e in pieces:
            s, e = snap(s), snap(e)
            # Dec 15 (Skydive v3): snap_to_sound may push a piece's end past the next piece's start in the SAME take, which
            # played 7-9 frames twice ("Seriously", "computer"). Never let a piece start before the previous one ended.
            if ranges and ranges[-1][0] == src[seg["src"]]["file"] and ranges[-1][1] <= s < ranges[-1][2]: s = ranges[-1][2]
            if e <= s: continue
            for w in ws[lo:hi + 1]:
                if w["s"] >= s - 0.02 and w["e"] <= e + 0.25:
                    words_out.append({"w": w["w"], "s": round(t + max(0, w["s"] - s), 3), "e": round(t + min(e, w["e"]) - s, 3)})
            ranges.append((src[seg["src"]]["file"], s, e)); t += e - s; joins.append(round(t, 3))
    # ONE encode for the whole cut (Dec 13: encoding each piece and joining them with the concat demuxer let the sound drift up to
    # 0.5 s behind the picture: every AAC piece adds its own priming samples). Each piece is its own input (fast seek), trimmed to
    # exactly its frame-snapped length on both streams, then the concat FILTER joins picture and sound together.
    fade, args, chains, labels = 0.012, [], [], ""
    vf = ",".join(x for x in [a.vf, f"fps={a.fps}"] if x)
    for i, (f, s, e) in enumerate(ranges):
        d = round(e - s, 4)
        args += ["-ss", f"{s:.4f}", "-t", f"{d + 0.5:.4f}", "-i", f]
        chains.append(f"[{i}:v:0]{vf},trim=duration={d:.4f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1,trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
        chains.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.4f},asetpts=PTS-STARTPTS,"
                      f"apad=whole_dur={d:.4f},afade=t=in:st=0:d={fade},afade=t=out:st={max(0, d - fade):.4f}:d={fade}[a{i}]")
        labels += f"[v{i}][a{i}]"
    chains.append(f"{labels}concat=n={len(ranges)}:v=1:a=1[v][a]")
    with tempfile.TemporaryDirectory() as td:
        fc = os.path.join(td, "graph.txt"); open(fc, "w").write(";\n".join(chains))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex_script", fc, "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", f"{a.fps:g}",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", a.out], check=True)
    wo = a.words_out or os.path.join(os.path.dirname(os.path.abspath(a.out)), "words.json")
    json.dump(words_out, open(wo, "w"), indent=0)
    jo = os.path.join(os.path.dirname(os.path.abspath(wo)), "joins.json")
    json.dump(joins[:-1], open(jo, "w"))  # the end of the last piece isn't a join
    lj = logic_joins(plan, src)
    lo = os.path.join(os.path.dirname(os.path.abspath(wo)), "logic.json"); json.dump(lj, open(lo, "w"), indent=1)
    rt = os.path.join(os.path.dirname(os.path.abspath(wo)), "readthrough.txt")
    open(rt, "w").write(" ".join(w["w"] for w in words_out) + "\n\n" + "\n".join(
        f"JOIN {j['join']}: …{j['before']} || {j['after']}…" + (f"\n   CUT HERE (said just before the next part): …{j['cut_before_after']}" if j["cut_before_after"] else "")
        + ("\n   !! starts by leaning on something that was cut. Put the lead-in back, or set \"lead_in_ok\": \"why\" on this segment." if j["leans_on_cut"] and not j["ok"] else "")
        for j in lj))
    for j in lj:
        if j["leans_on_cut"] and not j["ok"]:
            print(f"WARNING join {j['join']}: \"{j['after'][:60]}\" leans on cut words: …{j['cut_before_after'][-120:]}", file=sys.stderr)
    print(json.dumps({"out": a.out, "words": wo, "joins": jo, "pieces": len(ranges), "seconds": round(t, 2)}))


if __name__ == "__main__":
    main()
