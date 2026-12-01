#!/usr/bin/env python3
"""On-brand talking-head versions (Dec 1): captions + headline in the CREATOR'S OWN style (learned from her talking-head reels,
e.g. LeadGetter: one word at a time in bold white, key words in a light-yellow italic serif; a 3-line headline = small white
line, big italic-serif CAPS line in the brand colour, small bold white line), music at a level you can actually hear,
optional punch-in. Every version is logged with its attributes for the trial engine (variants.json, same shape as
tools/reel_variants.py).

  python3 tools/brand_captions.py --video CLEAN.mp4 --transcript transcript.json --style style.json --versions versions.json --out DIR [--plan plan.json]

style.json   {"caption": {"font": "InterDisplay-Bold.ttf", "size": 74, "color": "#FFFFFF", "y": 0.60, "shadow": 2},
              "emphasis": {"font": "InstrumentSerif-Italic.ttf", "size": 98, "color": "#F6E7A6"},
              "headline": {"y": 0.17, "pre": {"font": "InterDisplay-Medium.ttf", "size": 42, "color": "#FFFFFF"},
                           "main": {"font": "InstrumentSerif-Italic.ttf", "size": 88, "color": "#F6E7A6", "upper": true},
                           "post": {"font": "InterDisplay-SemiBold.ttf", "size": 42, "color": "#FFFFFF"}}}
versions.json [{"id": "cap_h1_m834", "captions": true, "hook": {"pre": "...", "main": "...", "post": "..."}, "hookN": 1, "hold": 4.0 | "all",
               "music": {"mixkit": 834} | {"file": "x.mp3"} | null, "musicDb": -12, "zoom": 1.0}, ...]
transcript.json = recipe_run.py --clean output (segments[].words[] {w, s, e} on the cut's timeline); plan.json "highlight" = emphasis words.
musicDb = music loudness relative to the voice (LUFS difference). -12 is clearly audible under speech (Andrew, Dec 1: -20 was too quiet).
"""
import argparse, json, re, subprocess, sys, urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; FONTS = TOOLS / "fonts"
W, H = 1080, 1920


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return r


def font_name(file):
    """Family name ffmpeg/libass knows the file by."""
    out = subprocess.run(["fc-scan", "--format", "%{family[0]}|%{style[0]}", str(FONTS / file)], capture_output=True, text=True).stdout
    fam, _, style = out.partition("|")
    return fam or Path(file).stem, ("Italic" in style), ("Bold" in style or "SemiBold" in style or "Semi" in style)


def col(hex_):
    h = hex_.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def style_line(name, spec, align=5, margin_v=0):
    fam, it, bold = font_name(spec["font"])
    return (f"Style: {name},{fam},{spec['size']},{col(spec.get('color', '#FFFFFF'))},&H000000FF,&H00000000,&H64000000,{-1 if bold else 0},{-1 if it else 0},0,0,100,100,"
            f"{spec.get('spacing', 0)},0,1,0,{spec.get('shadow', 2)},{align},60,60,{margin_v},1")


def build_ass(path, words, total, emph, st, v):
    c, e, h = st["caption"], st["emphasis"], st["headline"]
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         style_line("Cap", c), style_line("Emph", {**e, "shadow": c.get("shadow", 2)}),
         style_line("Pre", h["pre"]), style_line("Main", h["main"]), style_line("Post", h["post"]), "", "[Events]",
         "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    clean = lambda t: re.sub(r"[{}\\]", "", t)
    if v.get("captions", True):
        cx, cy = W // 2, int(H * c.get("y", 0.6))
        for i, w in enumerate(words):
            end = words[i + 1]["s"] if i + 1 < len(words) else min(total, w["e"] + 0.4)
            if end - w["s"] < 0.04: continue
            word = re.sub(r"[.,!?;:]+$", "", clean(w["w"]).strip())
            key = re.sub(r"[^a-z0-9']", "", word.lower())
            sty = "Emph" if key in emph else "Cap"
            L.append(f"Dialogue: 1,{ts(w['s'])},{ts(end)},{sty},,0,0,0,,{{\\pos({cx},{cy})\\fad(40,0)}}{word}")
    hk = v.get("hook")
    if hk:
        end = total if v.get("hold") == "all" else min(total, float(v.get("hold", 4.0)))
        y = int(H * h.get("y", 0.17)); gap = 14
        parts = [("Pre", hk.get("pre")), ("Main", (hk.get("main") or "").upper() if h["main"].get("upper") else hk.get("main")), ("Post", hk.get("post"))]
        for name, text in parts:
            if not text: continue
            size = h[name.lower()]["size"]
            L.append(f"Dialogue: 2,{ts(0)},{ts(end)},{name},,0,0,0,,{{\\an8\\pos({W // 2},{y})\\fad(120,150)}}{clean(text)}")
            y += int(size * 1.08) + gap
    Path(path).write_text("\n".join(L) + "\n")


def music_file(spec, work):
    if not spec: return None
    if spec.get("file"): return Path(spec["file"])
    p = work / f"mixkit_{int(spec['mixkit'])}.mp3"
    if not p.exists(): urllib.request.urlretrieve(f"https://assets.mixkit.co/music/{int(spec['mixkit'])}/{int(spec['mixkit'])}.mp3", p)
    return p


def render(video, ass, out, total, v, work):
    zoom = float(v.get("zoom") or 1.0)
    vf = f"ass={ass}:fontsdir={FONTS}"
    if zoom > 1.01:   # slow punch-in to `zoom` over the whole reel, centred a bit above middle (faces)
        vf = f"scale={int(W * zoom)}:{int(H * zoom)},crop={W}:{H}:(in_w-{W})/2:(in_h-{H})*0.42,{vf}"
    m = music_file(v.get("music"), work)
    if m:
        db = float(v.get("musicDb", -12))
        # voice to -14 LUFS, music to (-14 + db) LUFS, then a light sidechain duck so words stay clear
        fc = (f"[0:a]loudnorm=I=-14:TP=-1.5,asplit=2[vo][sc];[1:a]atrim=0:{total:.3f},loudnorm=I={-14 + db}:TP=-3,afade=t=in:d=0.5,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[mu];"
              f"[mu][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[duck];[vo][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-stream_loop", "-1", "-i", str(m), "-filter_complex", f"[0:v]{vf}[v];{fc}", "-map", "[v]", "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5"]
    run(cmd + ["-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])


def main():
    ap = argparse.ArgumentParser()
    for k in ("video", "transcript", "style", "versions", "out"): ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--plan"); ap.add_argument("--base", default="reel")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); work = out / "_work"; work.mkdir(exist_ok=True)
    words = [w for s in json.loads(Path(a.transcript).read_text())["segments"] for w in s["words"]]
    total = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.video], capture_output=True, text=True).stdout)["format"]["duration"])
    st = json.loads(Path(a.style).read_text())
    emph = {re.sub(r"[^a-z0-9']", "", x.lower()) for x in (json.loads(Path(a.plan).read_text()).get("highlight", []) if a.plan else [])}
    done = []
    for v in json.loads(Path(a.versions).read_text()):
        ass = work / f"{v['id']}.ass"; build_ass(ass, words, total, emph, st, v)
        f = out / f"{a.base}__{v['id']}.mp4"; render(a.video, ass, f, total, v, work)
        m = v.get("music"); track = (f"m{m['mixkit']}" if m and m.get("mixkit") else ("custom" if m else None))
        done.append({"id": v["id"], "file": f.name, "hookText": " / ".join(x for x in (v.get("hook") or {}).values() if x) or None,
                     "attrs": {"format": "talking-head", "captions": bool(v.get("captions", True)), "hook": v.get("hookN"), "hookColor": "brand" if v.get("hook") else None,
                               "hookHold": v.get("hold") if v.get("hook") else None, "zoom": float(v.get("zoom") or 1), "music": bool(m), "track": track,
                               "musicDb": v.get("musicDb", -12) if m else None, "style": st.get("id", "brand")}})
        print(f, flush=True)
    (out / "variants.json").write_text(json.dumps({"base": a.base, "seconds": round(total, 2), "variants": done}, indent=1))


if __name__ == "__main__":
    main()
