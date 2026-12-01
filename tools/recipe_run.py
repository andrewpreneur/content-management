#!/usr/bin/env python3
"""Run a saved edit recipe on one video: code only, no agent (Andrew, Nov 30: "the AI just puts the pieces together").

The recipe is the brand's template from the library (Your Content System: captions, headline, cuts, sound). The only AI step
is the PLAN: which parts to keep, the hook headline, which words to highlight, the post caption. That comes from the platform's
cheap AI through `planUrl` (one call); without it a rule-based plan is used (keep all speech, drop repeated takes).

  python3 tools/recipe_run.py --video SRC --job job.json --out OUTDIR
  job.json = {"name": "...", "options": {"recipe": {...}, "planUrl": "https://...", "folder": "Edited"}}
Prints one JSON line last: {"files": [...], "title", "caption", "hook", "seconds", "plan_by", "timings": {...}}

Recipe kinds: talking_head_short (9:16 word-by-word captions + opening headline). See docs/recipes.md.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
FONTS = HERE / "fonts"
DEFAULT = {
    "kind": "talking_head_short", "aspect": "9:16", "target_seconds": 60,
    "cut": {"pause": 0.45, "pad": 0.08},
    "captions": {"mode": "word", "font": "Inter", "size": 84, "color": "#FFFFFF", "highlight": "#FFFAC7",
                 "outline": 0, "shadow": 0, "spacing": -1, "y": 0.70, "upper": False},
    "headline": {"on": True, "font": "Inter", "size": 104, "color": "#FFFFFF", "spacing": -1, "seconds": 3.0, "y": 0.11},
    "audio": {"lufs": -16},
}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out


def probe(src):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", src],
                                  capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    w, h = int(v["width"]), int(v["height"])
    rot = int((v.get("tags") or {}).get("rotate", 0) or 0)
    for sd in v.get("side_data_list") or []:
        if "rotation" in sd: rot = int(sd["rotation"])
    if abs(rot) in (90, 270): w, h = h, w
    return w, h, float(j["format"]["duration"])


def transcribe(src):
    from faster_whisper import WhisperModel
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", "/tmp/rr_a.wav"], check=True)
    # threads = CPUs this process may really use (os.cpu_count() reports the host's and oversubscribes on small VMs)
    try: n = len(os.sched_getaffinity(0))
    except AttributeError: n = os.cpu_count() or 2
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small.en"), device="cpu", compute_type="int8", cpu_threads=max(1, min(n, 8)))
    import numpy as np, wave
    with wave.open("/tmp/rr_a.wav") as wf: audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False, beam_size=1,
                               condition_on_previous_text=False)   # greedy: ~3x faster, same words on clear speech
    words = []
    for s in segs:
        words += [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in (s.words or []) if w.word.strip()]
    return words, sentences(words)


def sentences(words):
    """Real sentences from the words (end punctuation, or a pause over 0.9 s), so a plan never cuts someone off."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if re.search(r"[.!?]$", w["w"]) or gap > 0.9:
            out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)}); cur = []
    if cur: out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)})
    return out


def auto_plan(words, sents, target):
    """No AI: keep every sentence, drop an earlier take when the next sentence starts the same way."""
    keep, k = [], []
    norm = lambda t: re.sub(r"[^a-z ]", "", t.lower()).split()[:4]
    for i, s in enumerate(sents):
        if i + 1 < len(sents) and len(norm(s["text"])) >= 3 and norm(s["text"]) == norm(sents[i + 1]["text"]): continue
        k.append(s)
    total = 0.0
    for s in k:
        if total > target * 1.4: break
        keep.append([s["s"], s["e"]]); total += s["e"] - s["s"]
    first = k[0]["text"] if k else ""
    hook = " ".join(first.split()[:8])
    return {"keep": keep, "hook_text": hook, "highlight": [], "title": hook, "caption": first}


def ai_plan(url, words, sents, recipe, name):
    body = {"name": name, "target_seconds": recipe.get("target_seconds", 60),
            "sentences": [{"i": i, "s": s["s"], "e": s["e"], "text": s["text"]} for i, s in enumerate(sents)]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        p = json.loads(r.read().decode())
    # The first sentence may be moved up front as the hook; the rest play in the order they were said (Nov 30: an
    # out-of-order plan collapsed a 2-minute video to 1.8 s).
    idx = [i for i in (p.get("keep_sentences") or []) if isinstance(i, int) and 0 <= i < len(sents)]
    idx = list(dict.fromkeys(idx))
    idx = idx[:1] + sorted(idx[1:])
    keep = [[sents[i]["s"], sents[i]["e"]] for i in idx]
    if not keep: raise ValueError("plan kept nothing")
    return {"keep": keep, "hook_text": str(p.get("hook_text") or "")[:90], "highlight": [str(w).lower() for w in (p.get("highlight") or [])][:40],
            "title": str(p.get("title") or "")[:120], "caption": str(p.get("caption") or "")[:2200]}


def tighten(keep, words, pause, pad, dur):
    """Within the kept sentences, cut every pause longer than `pause` (cuts land between words, never inside one)."""
    out = []
    for a, b in keep:
        ws = [w for w in words if w["s"] >= a - 0.05 and w["e"] <= b + 0.05]
        if not ws: continue
        cur = [max(0, ws[0]["s"] - pad), ws[0]["e"]]
        for w in ws[1:]:
            if w["s"] - cur[1] > pause:
                out.append([cur[0], min(dur, cur[1] + pad)]); cur = [max(0, w["s"] - pad), w["e"]]
            else:
                cur[1] = w["e"]
        out.append([cur[0], min(dur, cur[1] + pad)])
    merged = []   # join only pieces that follow each other in time; a moved piece (hook first) stays its own piece
    for r in out:
        if merged and merged[-1][0] <= r[0] <= merged[-1][1] + 0.02: merged[-1][1] = max(merged[-1][1], r[1])
        else: merged.append(list(r))
    return merged


def remap(words, ranges):
    """Word times on the new (cut) timeline."""
    out, t0 = [], 0.0
    for a, b in ranges:
        for w in words:
            if w["s"] >= a - 0.01 and w["e"] <= b + 0.01:
                out.append({"w": w["w"], "s": t0 + (w["s"] - a), "e": t0 + (w["e"] - a)})
        t0 += b - a
    return out, t0


def ass_color(hexs):
    h = hexs.lstrip("#"); return "&H00%s%s%s" % (h[4:6], h[2:4], h[0:2])


def ass_time(t):
    t = max(0.0, t); return "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), t % 60)


def wrap(text, n=16):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return "\\N".join(lines[:3])


def build_ass(path, words, total, plan, R, W=1080, H=1920):
    c, h = R["captions"], R["headline"]
    hi = set(plan.get("highlight") or [])
    clean = lambda t: re.sub(r"[{}\\]", "", t)
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: Cap,{c['font']},{c['size']},{ass_color(c['color'])},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,{c['spacing']},0,1,{c['outline']},{c['shadow']},5,60,60,0,1",
             f"Style: Head,{h['font']},{h['size']},{ass_color(h['color'])},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,{h['spacing']},0,1,0,0,8,70,70,{int(H * h['y'])},1",
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    cx, cy = W // 2, int(H * c["y"])
    for i, w in enumerate(words):
        end = words[i + 1]["s"] if i + 1 < len(words) else min(total, w["e"] + 0.4)
        if end - w["s"] < 0.04: continue
        word = clean(w["w"]).upper() if c.get("upper") else clean(w["w"])
        key = re.sub(r"[^a-z0-9']", "", word.lower())
        col = "{\\c%s}" % ass_color(c["highlight"]) if key in hi else ""
        lines.append(f"Dialogue: 1,{ass_time(w['s'])},{ass_time(end)},Cap,,0,0,0,,{{\\pos({cx},{cy})}}{col}{word}")
    if h.get("on") and plan.get("hook_text"):
        lines.append(f"Dialogue: 2,{ass_time(0)},{ass_time(min(total, h['seconds']))},Head,,0,0,0,,{wrap(clean(plan['hook_text']))}")
    Path(path).write_text("\n".join(lines) + "\n")


def render(src, ranges, ass, out, R, sw, sh):
    """Cut each piece on its own (seek, crop/scale to 1080x1920), join them, then captions + loudness in one pass.
    One filter graph that trims a 4K source many times holds raw 4K frames in memory and gets killed (Nov 30)."""
    if sw / sh > 9 / 16 + 0.01:   # wider than 9:16: centre crop
        frame = "crop=trunc(ih*9/16/2)*2:ih,scale=1080:1920"
    else:                         # already vertical (or taller): fit and pad
        frame = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black"
    tmp = Path("/tmp/rr_parts"); tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*"): f.unlink()
    lst = []
    for i, (a, b) in enumerate(ranges):
        part = tmp / f"p{i:04d}.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}",
                        "-vf", f"{frame},setsar=1,fps=30", "-af", "aresample=48000", "-ac", "2",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", str(part)], check=True)
        lst.append(f"file '{part}'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    *(["-vf", f"ass={ass}:fontsdir={FONTS}"] if ass else []), "-af", f"loudnorm=I={R['audio']['lufs']}:TP=-1.5:LRA=11",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    for f in tmp.glob("*"): f.unlink()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--video", required=True); ap.add_argument("--job", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--plan-json", help="use this plan instead of asking (tests, or to re-cut the same edit)")
    ap.add_argument("--clean", action="store_true", help="also write the same cut with no captions or headline (input for reel_variants.py)")
    a = ap.parse_args()
    t0 = time.time(); T = {}
    job = json.loads(Path(a.job).read_text()); o = job.get("options") or {}
    R = merge(DEFAULT, o.get("recipe") or {})
    if R["kind"] != "talking_head_short": raise SystemExit(f"unknown recipe kind {R['kind']}")
    name = re.sub(r"\.(mov|mp4|m4v|mkv|avi|webm)$", "", str(job.get("name") or "video"), flags=re.I)
    name = re.sub(r"[^\w .()+-]", "", name)[:70].strip() or "video"
    os.makedirs(a.out, exist_ok=True)
    sw, sh, dur = probe(a.video)
    log("transcribing"); words, sents = transcribe(a.video); T["transcribe_s"] = round(time.time() - t0, 1)
    if not words: raise SystemExit("no speech found in the video")
    t1 = time.time(); plan_by = "rules"
    if a.plan_json: plan = json.loads(Path(a.plan_json).read_text()); plan_by = "file"
    elif o.get("planUrl"):
        try: plan = ai_plan(o["planUrl"], words, sents, R, name); plan_by = "ai"
        except Exception as e: log("AI plan failed, using rules:", e); plan = auto_plan(words, sents, R["target_seconds"])
    else: plan = auto_plan(words, sents, R["target_seconds"])
    T["plan_s"] = round(time.time() - t1, 1)
    ranges = tighten(plan["keep"], words, R["cut"]["pause"], R["cut"]["pad"], dur)
    new_words, total = remap(words, ranges)
    planned = sum(b - a for a, b in plan["keep"]); speech = sum(s["e"] - s["s"] for s in sents)
    floor = max(8.0, 0.4 * min(R["target_seconds"], speech))
    if total < floor: raise SystemExit(f"cut check failed: edit is {total:.1f}s, needs at least {floor:.1f}s "
                                       f"(plan kept {len(plan['keep'])} sentences, {planned:.1f}s of {speech:.1f}s speech)")
    ass = "/tmp/rr_caps.ass"; build_ass(ass, new_words, total, plan, R)
    out = os.path.join(a.out, f"{name} - edit 9x16.mp4")
    t2 = time.time(); log("rendering", len(ranges), "pieces,", round(total, 1), "s"); render(a.video, ranges, ass, out, R, sw, sh); T["render_s"] = round(time.time() - t2, 1)
    _, _, got = probe(out)
    if abs(got - total) > 1.0: raise SystemExit(f"length check failed: expected {total:.1f}s, got {got:.1f}s")
    Path(a.out, "plan.json").write_text(json.dumps(plan))
    if a.clean:
        clean_out = os.path.join(a.out, f"{name} - clean 9x16.mp4"); render(a.video, ranges, None, clean_out, R, sw, sh)
        Path(a.out, "transcript.json").write_text(json.dumps({"segments": [{"words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in new_words]}]}))
    T["total_s"] = round(time.time() - t0, 1)
    print(json.dumps({"files": [os.path.basename(out)] + ([os.path.basename(clean_out)] if a.clean else []), "title": plan.get("title") or name, "caption": plan.get("caption") or "",
                      "hook": plan.get("hook_text"), "seconds": round(total, 1), "pieces": len(ranges), "plan_by": plan_by, "timings": T,
                      "plan": {"kept_sentences": len(plan["keep"]), "of_sentences": len(sents), "kept_s": round(planned, 1), "speech_s": round(speech, 1)},
                      "recipe": R["kind"]}))


if __name__ == "__main__":
    main()
