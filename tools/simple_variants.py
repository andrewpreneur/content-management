#!/usr/bin/env python3
"""Simple trial-reel versions from ONE clean cut (Andrew, Dec 4: selfie videos get ~20 trial reels, 15 of them pure headline / font /
format / caption / zoom swaps, plus mirror, 1.1x, trim, overlay, brightness and song levers). Fast: each version is one ffmpeg pass.

  python3 tools/simple_variants.py --src clean.mp4 --words words.json --headlines '["Headline A","Headline B","Headline C"]' \\
      --plan plan.json --out out/ [--music bed.mp3] [--only main,caps] [--hooks hooks.json]

Dec 15 (Andrew: "4 good hooks, 5 versions each"): --hooks hooks.json = [{"src": "hook1.mp4", "words": "hook1_words.json", "kind":
"spoken"|"visual", "line": "..."}, ...] in hook order. An entry with "hook": n renders from hooks[n] (its own cut that opens on that
hook) instead of --src. Without --hooks every entry uses --src. Speeds below 1 (0.97 = 3% slower) and zoom below 1 (0.9 = smaller over
a blurred copy) work as well as the faster / zoomed-in ones.

words.json = [{"w": "word", "s": 0.12, "e": 0.40}, ...] (word timings of clean.mp4). plan.json = the app's version list (VersionSpec:
id, headline index, hl {box white|black|none, color, font bold|serif|condensed, pos top|middle}, captions white|yellow|big|null, zoom,
flip, speed, trim (-1 = start on the second sentence), overlay grain|progress|lightleak, brightness, tint warm|cool, open punch|broll
(first 3 s only), spoken N (take N of the opening line from --takes), music keep|swap|none). Versions
marked heavy are skipped (they use the animation library). Writes out/<id>.mp4, out/result.json and out/sheet.jpg (one frame each)."""
import argparse, json, math, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONTS = {
    "bold": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "serif": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"],
    "condensed": ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
                  "/usr/share/fonts/opentype/inter/Inter-Black.otf"],
}
ASS_FONT = "Inter"   # libass finds it by family name; falls back to DejaVu Sans

def font(kind, size):
    for f in FONTS.get(kind, FONTS["bold"]) + FONTS["bold"]:
        if Path(f).exists(): return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def wrap(text, fnt, maxw, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def headline_png(text, path, box="white", color=None, kind="bold", pos="top", above=None):
    """Instagram 'text with background' headline: one rounded box per line (white/black/custom colour) or white text + black stroke."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    size = 76
    while True:
        f = font(kind, size); lines = wrap(text, f, 900, d)
        if len(lines) <= 3 or size <= 48: break
        size -= 4
    lo = 320
    while lo < 880 and len(wrap(text, f, lo, d)) > len(lines): lo += 20
    lines = wrap(text, f, lo, d)
    asc, desc = f.getmetrics(); lh = asc + desc; padx, pady = 26, 14
    block = len(lines) * (lh + pady * 2)
    y = (above - block - 50) if above else 250 if pos == "top" else (H - block) // 2 - 120
    fill = {"white": (255, 255, 255, 255), "black": (0, 0, 0, 235)}.get(box, None)
    if color and box != "none": fill = tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    ink = (255, 255, 255, 255) if box in ("black", "none") else (0, 0, 0, 255)
    for ln in lines:
        tw = d.textlength(ln, font=f); x = (W - tw) / 2
        if box == "none":
            d.text((x, y + pady), ln, font=f, fill=ink, stroke_width=6, stroke_fill=(0, 0, 0, 255))
        else:
            d.rounded_rectangle([x - padx, y, x + tw + padx, y + lh + pady * 2], radius=22, fill=fill)
            d.text((x, y + pady), ln, font=f, fill=ink)
        y += lh + pady * 2 - 6
    img.save(path)

def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def captions_ass(words, path, style="white", t0=0.0, speed=1.0, dur=None):
    """Word-accurate captions: 2-4 words a line, plain white with a black stroke; yellow = the spoken word turns yellow; big = larger, centred."""
    size, margin_v, align = (92, 0, 5) if style == "big" else (66, 560, 2)
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
            "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: C,{ASS_FONT},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,{align},80,80,{margin_v},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    W_ = [dict(w=x["w"], s=(x["s"] - t0) / speed, e=(x["e"] - t0) / speed) for x in words if x["e"] > t0]
    groups, cur = [], []
    for w in W_:
        cur.append(w)
        if len(cur) >= 4 or len(" ".join(c["w"] for c in cur)) > 18 or re.search(r"[.?!,]$", w["w"]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    ev = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0]["s"] if i + 1 < len(groups) else g[-1]["e"] + 0.3
        end = min(end, g[-1]["e"] + 0.6)
        if dur: end = min(end, dur)
        clean = lambda s: s.replace("{", "").replace("}", "")
        if style == "yellow":
            for j, w in enumerate(g):
                we = g[j + 1]["s"] if j + 1 < len(g) else end
                txt = " ".join(("{\\c&H0AD6FF&}" + clean(x["w"]) + "{\\c&HFFFFFF&}") if k == j else clean(x["w"]) for k, x in enumerate(g))
                ev.append(f"Dialogue: 0,{ts(w['s'])},{ts(we)},C,,0,0,0,,{txt}")
        else:
            ev.append(f"Dialogue: 0,{ts(g[0]['s'])},{ts(end)},C,,0,0,0,,{clean(' '.join(x['w'] for x in g))}")
    Path(path).write_text(head + "\n".join(ev) + "\n")

def second_sentence(words):
    for i, w in enumerate(words[:-1]):
        if re.search(r"[.?!]$", w["w"]) and words[i + 1]["s"] < 12: return max(0.0, words[i + 1]["s"] - 0.05)
    return min(1.5, words[3]["s"]) if len(words) > 3 else 0.0

def spliced(take, a, words, tmp, k):
    """Spoken hook (Dec 5): take k of the opening line + the video from its second sentence on. Returns (file, words, duration)."""
    t0 = second_sentence(words); f = Path(tmp) / f"spoken_{k}.mp4"
    norm = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", take["file"], "-ss", f"{t0:.3f}", "-i", a.src, "-filter_complex",
        f"[0:v]{norm}[a0];[1:v]{norm}[b0];[0:a]aresample=48000[a1];[1:a]aresample=48000[b1];[a0][a1][b0][b1]concat=n=2:v=1:a=1[v][au]",
        "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", str(f)], check=True)
    d0 = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", take["file"]]))["format"]["duration"])
    w2 = [dict(x) for x in take.get("words", [])] + [dict(w=x["w"], s=x["s"] - t0 + d0, e=x["e"] - t0 + d0) for x in words if x["s"] >= t0]
    d = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(f)]))["format"]["duration"])
    return str(f), w2, d

def render(spec, a, words, heads, tmp, dur):
    if spec.get("spoken"):
        takes = json.loads(Path(a.takes).read_text()) if getattr(a, "takes", None) else []
        k = int(spec["spoken"])
        if k > len(takes): raise subprocess.CalledProcessError(1, f"spoken hook {k} needs --takes with at least {k} opening takes")
        src, w2, d2 = spliced(takes[k - 1], a, words, tmp, k)
        a2 = argparse.Namespace(**{**vars(a), "src": src}); s2 = {kk: v for kk, v in spec.items() if kk != "spoken"}
        return render(s2, a2, w2, heads, tmp, d2)
    out = Path(a.out) / f"{spec['id']}.mp4"
    t0 = second_sentence(words) if spec.get("trim") else 0.0
    speed = float(spec.get("speed") or 1.0); zoom = float(spec.get("zoom") or 1.0)
    vf = []
    if spec.get("flip"): vf.append("hflip")
    if zoom > 1.001: vf.append(f"scale={round(W * zoom / 2) * 2}:{round(H * zoom / 2) * 2},crop={W}:{H}:(in_w-{W})/2:(in_h-{H})*0.3")
    if spec.get("brightness"): vf.append(f"eq=brightness={float(spec['brightness']):.3f}:contrast=1.04:saturation=1.05")
    ov = spec.get("overlay")
    if ov == "grain": vf.append("noise=alls=9:allf=t+u")
    if ov == "lightleak": vf.append("colorbalance=rs=.06:gs=.02:bs=-.04,vignette=PI/5")
    tint = spec.get("tint")   # Dec 5 (Andrew, "repost maxing"): a light colour tint as its own version
    if tint == "warm": vf.append("colorbalance=rs=.05:gs=.01:bs=-.05:rm=.03:bm=-.03")
    if tint == "cool": vf.append("colorbalance=rs=-.04:bs=.05:rm=-.02:bm=.03")
    if speed != 1.0: vf.append(f"setpts=PTS/{speed}")
    base = ",".join(vf) or "null"
    chain = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{base}[v0]"
    if zoom < 0.999:   # zoomed out: the picture smaller over a blurred copy of itself
        fw, fh = round(W * zoom / 2) * 2, round(H * zoom / 2) * 2
        chain = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{base},split[a][b];"
                 f"[a]gblur=sigma=30,eq=brightness=-0.08[bg];[b]scale={fw}:{fh}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[v0]")
    vtop = None
    if spec.get("layout") == "center":   # horizontal footage only (Andrew, Dec 4): refuse a vertical source rather than frame it badly
        sw, sh = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", a.src]).decode().strip().split(",")[:2])
        if sw / max(1, sh) < 1.3: raise subprocess.CalledProcessError(1, "center layout needs horizontal footage (this source is vertical)")   # the video as a wide 16:9 band in the middle, black around it, headline above (Andrew's ref 9667)
        bh = round(W * 9 / 16 / 2) * 2; vtop = (H - bh) // 2
        chain = (f"[0:v]scale={W}:-2,crop={W}:min(in_h\\,{bh}):0:(in_h-min(in_h\\,{bh}))/2,{base}[band];color=c=black:s={W}x{H}:r=30[bk];"
                 f"[bk][band]overlay=0:{vtop}:shortest=1[v0]")
    last = "v0"; inputs = ["-ss", f"{t0:.3f}", "-i", a.src]; n = 1
    # Visual hook (Dec 5): change only the first 3 seconds. punch = a 1.35x punch-in on the opening; broll = a B-roll clip over the
    # opening while the voice keeps going (needs --broll).
    op = spec.get("open")
    if op == "punch":
        chain += f";[{last}]split[pm][pz];[pz]scale={round(W * 1.35 / 2) * 2}:-2,crop={W}:{H}:(in_w-{W})/2:(in_h-{H})*0.3[pzz];[pm][pzz]overlay=0:0:enable='lt(t,3)'[vop]"; last = "vop"
    elif op == "broll":
        if not getattr(a, "broll", None): raise subprocess.CalledProcessError(1, "open broll needs --broll <clip>")
        inputs += ["-t", "3", "-i", a.broll]
        chain += f";[{n}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts=PTS-STARTPTS[br];[{last}][br]overlay=0:0:eof_action=pass[vob]"; last = "vob"; n += 1
    if spec.get("headline") is not None and heads:
        hp = Path(tmp) / f"hl_{spec['id']}.png"; hl = spec.get("hl") or {}
        headline_png(heads[min(int(spec["headline"]), len(heads) - 1)], hp, hl.get("box", "white"), hl.get("color"), hl.get("font", "bold"), hl.get("pos", "top"), vtop)
        inputs += ["-i", str(hp)]; chain += f";[{last}][{n}:v]overlay=0:0[v{n}]"; last = f"v{n}"; n += 1
    if spec.get("captions"):
        ap = Path(tmp) / f"c_{spec['id']}.ass"; captions_ass(words, ap, spec["captions"], t0, speed, (dur - t0) / speed)
        chain += f";[{last}]ass={ap}[vc]"; last = "vc"
    if ov == "progress":
        total = (dur - t0) / speed
        chain += f";[{last}]drawbox=x=0:y=ih-14:w='iw*t/{total:.2f}':h=14:color=white@0.9:t=fill[vp]"; last = "vp"
    aud = f"[0:a]atempo={speed}[a0]" if speed != 1.0 else "[0:a]anull[a0]"
    chain += ";" + aud; amap = "[a0]"
    if spec.get("music") == "swap" and a.music:
        inputs += ["-stream_loop", "-1", "-i", a.music]
        chain += f";[{n}:a]volume=0.10[m];[a0][m]amix=inputs=2:duration=first:normalize=0[am]"; amap = "[am]"; n += 1
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", chain, "-map", f"[{last}]", "-map", amap,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    return out

def hook_cuts(path):
    """hooks.json → [{src, words (list), dur}]: one cut per hook, each opening on that hook. Paths are relative to hooks.json."""
    base = Path(path).resolve().parent; out = []
    for h in json.loads(Path(path).read_text()):
        src = Path(h["src"]); src = src if src.is_absolute() else base / src
        wf = h.get("words"); words = wf if isinstance(wf, list) else json.loads(((Path(wf) if Path(wf).is_absolute() else base / wf)).read_text())
        d = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(src)]))["format"]["duration"])
        out.append({"src": str(src), "words": words, "dur": d, "kind": h.get("kind"), "line": h.get("line")})
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True); p.add_argument("--words", required=True); p.add_argument("--headlines", default="[]")
    p.add_argument("--plan", required=True); p.add_argument("--out", default="out"); p.add_argument("--music"); p.add_argument("--only", default="")
    p.add_argument("--broll", help="a B-roll clip for open:broll versions (first 3 s)")
    p.add_argument("--takes", help='JSON file: other takes of the opening line [{"file":"take2.mp4","words":[{"w","s","e"}]}] for spoken:N versions')
    p.add_argument("--hooks", help='JSON file: one cut per hook [{"src":"hook1.mp4","words":"hook1_words.json"}] for entries with "hook": n')
    a = p.parse_args()
    words = json.loads(Path(a.words).read_text()); heads = json.loads(a.headlines) if a.headlines.strip().startswith("[") else [a.headlines]
    plan = json.loads(Path(a.plan).read_text()); only = set(x for x in a.only.split(",") if x)
    dur = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.src]))["format"]["duration"])
    hooks = hook_cuts(a.hooks) if a.hooks else []
    Path(a.out).mkdir(parents=True, exist_ok=True); res = []
    with tempfile.TemporaryDirectory() as tmp:
        for s in plan:
            if s.get("heavy") or (only and s["id"] not in only): continue
            try:
                a2, w2, d2 = a, words, dur
                if hooks and s.get("hook") is not None:
                    h = int(s["hook"])
                    if h >= len(hooks): raise subprocess.CalledProcessError(1, f"hook {h + 1} needs --hooks with at least {h + 1} cuts")
                    a2 = argparse.Namespace(**{**vars(a), "src": hooks[h]["src"]}); w2, d2 = hooks[h]["words"], hooks[h]["dur"]
                res.append({"id": s["id"], "label": s.get("label"), "hook": s.get("hook"), "file": str(render(s, a2, w2, heads, tmp, d2))})
            except subprocess.CalledProcessError as e: res.append({"id": s["id"], "error": str(e)[:300]})
    ok = [r for r in res if r.get("file")]
    if ok:  # one frame of each, to look at before reporting
        frames = []
        for i, r in enumerate(ok):
            f = Path(a.out) / f"_f{i}.jpg"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", r["file"], "-frames:v", "1", "-vf", "scale=216:-2", str(f)], check=True); frames.append(f)
        cols = min(10, len(frames)); rows = math.ceil(len(frames) / cols); sheet = Image.new("RGB", (216 * cols, 384 * rows))
        for i, f in enumerate(frames): sheet.paste(Image.open(f), (216 * (i % cols), 384 * (i // cols))); f.unlink()
        sheet.save(Path(a.out) / "sheet.jpg", quality=85)
    Path(a.out, "result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"made": len(ok), "failed": [r for r in res if r.get("error")], "sheet": str(Path(a.out) / "sheet.jpg")}))

if __name__ == "__main__":
    sys.exit(main())
