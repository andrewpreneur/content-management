#!/usr/bin/env python3
"""Build the styles gallery catalog: styles/catalog.json + styles/previews/.

Reads every editing style / element we have and writes one list the app's Styles → Gallery shows, so creators can SEE
each one and pick the ones they like (brand setting `style_picks` in Your Content System):
  - docs/short-form-styles.md        161 short-form styles imported from GitHub repos (vendor/)
  - vendor/video-skills/.../frame-presets  HyperFrames frame looks (frame-showcase.html)
  - vendor/motion-graphics/docs/*.gif      Bart's motion-graphics demos
  - docs/carousel-styles/styles.json the 8 house carousel styles (+ refs/*.jpg)
  - docs/editing-styles.md           Andrew's approved S1-S6 (house only: shown only in house workspaces)
  - caption looks (Herk boxed ALL CAPS for anyone; Andrew's locked white captions, house only)

Previews (<= 1.5 MB each, <= 60 MB total) go to styles/previews/<id>.jpg (480 px wide) and, where something moves,
<id>.mp4 (480 px, muted, a few seconds). HTML styles are rendered with tools/styles_previews.mjs (Playwright); film looks,
effects, transitions, talking-head layouts, animated formats and presenters are drawn by tools/style_previews/ (one canvas
recipe per style, applied to ONE neutral Mixkit sample downloaded at run time); carousels list every reference image as
`examples`;
existing preview files are kept unless --force, so re-running only adds what is new.

Usage:
  python3 tools/styles_catalog.py            # catalog + missing previews
  python3 tools/styles_catalog.py --no-render  # catalog only (previews that already exist are linked)
  python3 tools/styles_catalog.py --force    # re-make every preview
Then publish: python3 tools/styles_catalog.py --upload  (Supabase Storage bucket `library`, folder `style-catalog/`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "styles"
PREV = OUT / "previews"
MAX_FILE = 1_500_000
MAX_TOTAL = 90_000_000
UPLOADED = OUT / "uploaded_videos.json"  # MP4s are not in git (.gitignore): remember which ones are in Storage
REF = "rchfmtgkfnnyzpbmyxrm"

SECTION_GROUP = {
    "1": "Talking head",
    "2": "Transitions & effects",
    "3": "Cards",
    "4": "Film looks",
    "5": "Animated formats",
    "6": "Presenters",
}
GROUPS = ["Talking head", "Captions", "Transitions & effects", "Film looks", "Cards", "Animated formats", "Presenters",
          "Carousels"]


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


ABOUT = {
    "sf-herk-house-reel": "Nate Herk's measured reel: hard cuts between split, full B-roll and punch-in, 1-3 word boxed ALL CAPS captions.",
}


def one_line(s: str, n: int = 150) -> str:
    s = re.sub(r"\s+", " ", s.replace("**", "").replace("`", "")).strip()
    s = s[:1].upper() + s[1:]
    parts = re.split(r"(?<=[.!?])\s+", s)
    first = ""
    for part in parts:  # whole sentences until it says something (>= 50 chars)
        first = (first + " " + part).strip()
        if len(first) >= 50:
            break
    if len(first) > n:
        first = first[: n - 1].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"
    return first


def runs_on(how: str, src: str) -> str:
    h = (how + " " + src).lower()
    if "blender" in h:
        return "YSA / code (Blender)"
    if "remotion" in h:
        return "YSA / code (Remotion)"
    if "hyperframes" in h or "edit-video" in h or "skill" in h:
        return "YSA / code (HyperFrames)"
    if "python" in h or "ffmpeg" in h or ".py" in h:
        return "YSA / code (ffmpeg)"
    return "YSA / code"


def colors_from(path: Path) -> list[str]:
    """Up to 4 distinct hex colours named in a style's STYLE.md / DESIGN.md / FRAME.md (for text cards)."""
    files = []
    if path.is_file():
        files = [path]
    elif path.is_dir():
        files = [path / n for n in ("STYLE.md", "DESIGN.md", "FRAME.md", "SKILL.md") if (path / n).exists()]
    out: list[str] = []
    for f in files:
        for c in re.findall(r"#[0-9A-Fa-f]{6}\b", f.read_text(errors="ignore")):
            c = c.upper()
            if c not in out:
                out.append(c)
            if len(out) >= 4:
                return out
    return out


# ---------- sources ----------

def short_form() -> list[dict]:
    text = (ROOT / "docs/short-form-styles.md").read_text()
    items, section = [], None
    for line in text.splitlines():
        m = re.match(r"## (\d)\.", line)
        if m:
            section = m.group(1)
            continue
        if line.startswith("## "):
            section = None
        if not section or not re.match(r"\|\s*\d+\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        num, name, about, src, lic, how = cells[:6]
        src = src.replace("`", "").strip()
        src_path = src.split(" + ")[0].split(",")[0].strip()
        good = ""
        g = re.search(r"Good for:\s*(.+)$", about)
        if g:
            good = g.group(1).strip()
            about = about[: g.start()].strip()
        p = ROOT / src_path
        tags = []
        fm = re.search(r"film-styles/styles/\d+-([a-z-]+)/", src_path)
        if fm:
            tags.append(fm.group(1).replace("-", " ").capitalize())
        name = name.replace("FavStash effect: ", "").replace("Film look: ", "")
        items.append({
            "id": "sf-" + slug(name),
            "num": int(num),
            "name": name,
            "group": SECTION_GROUP[section],
            "about": one_line(about),
            "goodFor": one_line(good, 160) if good else "",
            "source": src,
            "license": lic,
            "runsOn": runs_on(how, src),
            "how": re.sub(r"\s+", " ", how.replace("`", "")).strip(),
            "tags": tags,
            "colors": colors_from(p) if fm or "style-library" in src_path or "style-templates" in src_path else [],
        })
    return items


def frame_looks() -> list[dict]:
    base = ROOT / "vendor/video-skills/hyperframes/hyperframes/assets/frame-presets"
    out = []
    for d in sorted(base.iterdir()) if base.exists() else []:
        if not (d / "frame-showcase.html").exists():
            continue
        fm = (d / "FRAME.md").read_text(errors="ignore") if (d / "FRAME.md").exists() else ""
        nm = re.search(r"^name:\s*(.+?)(\s+—.*)?$", fm, re.M)
        name = (nm.group(1).strip() if nm else d.name.replace("-", " ").title())
        desc = re.search(r"description:\s*>\s*\n((?:\s{2,}.+\n)+)", fm)
        flat = re.sub(r"\s+", " ", desc.group(1)).strip() if desc else ""
        am = re.search(r"Atoms are identical and sacred\s*[—-]\s*(?:the )?(.+?)\. ", flat + " ")
        dtxt = am.group(1) if am else ""
        about = one_line(dtxt[:1].upper() + dtxt[1:]) if dtxt else "A HyperFrames frame look: colours, type and layout for motion graphics."
        out.append({
            "id": "hf-" + d.name, "name": f"Frame look: {name}", "group": "Cards", "about": about,
            "source": str((d / "frame-showcase.html").relative_to(ROOT)), "license": "HyperFrames (Apache-2.0)",
            "runsOn": "YSA / code (HyperFrames)", "how": "HyperFrames preset: copy FRAME.md into the project's frame.md",
            "tags": ["Frame look"], "colors": colors_from(d),
            "_html": d / "frame-showcase.html",
        })
    return out


MG_GIFS = [
    ("explainer-default", "Product demo explainer", "A clean 45-90 s product demo: airy light canvas, the product's own UI rebuilt and used up close."),
    ("explainer-engaging", "One-take journey explainer", "One hero element travels through the product's workflow on one big canvas; the camera follows it."),
    ("explainer-high-energy", "High-energy promo", "12-20 s hype reel: beat-locked scene changes, kinetic type, a shape that carries across every cut."),
    ("demo-cutaway", "Motion B-roll cutaway", "Motion-graphic cutaways timed to the speaker's words, one shape that morphs and never cuts."),
    ("demo-panel", "Motion B-roll panel", "A motion-graphic panel beside the talking head, driven by a cursor, spring motion."),
]


def motion_graphics() -> list[dict]:
    out = []
    for f, name, about in MG_GIFS:
        p = ROOT / f"vendor/motion-graphics/docs/{f}.gif"
        if not p.exists():
            continue
        out.append({"id": "mg-" + f, "name": name, "group": "Animated formats", "about": about,
                    "source": str(p.relative_to(ROOT)), "license": "Bart's motion-graphics (MIT)",
                    "runsOn": "Claude Code skill", "how": "skill " + ("motion-broll" if f.startswith("demo") else f),
                    "tags": [], "colors": [], "_gif": p})
    return out


# Motion-graphics style families (Dec 2, Andrew: "save these as styles in our software for anyone to use"). Built in
# andrews-components src/video/families/<id>/ (family.json + scenes); picking one makes it the brand's motion edit style
# (Your Content System `gallery.pick` → brand setting `edit_style`). Previews: styles/previews/fam-<id>.jpg/.mp4 (neutral sample).
FAMILIES = [
    ("concept-panels", "Concept panels",
     "Calm, premium look: smoked amber glass panels that diagram what you say (cards, checklists, counters, settings), a cream "
     "full-screen stage for the big idea, small captions that build word by word, face kept in one spot.",
     "Explaining a method, a tool or a result; talks; founder reels", ["#F5A524", "#1C160E", "#FBF6EE"]),
    ("neon-ad", "Neon ad",
     "Dense product-ad look: black canvas, one violet-to-orange gradient on the key word, working mini versions of the product "
     "(prompt bar, workflow graph, dashboard, counters), split screens and big gradient-word captions.",
     "Course and product ads, launches, software demos", ["#7B5CFF", "#E255C8", "#FF8A4C"]),
]


def style_families() -> list[dict]:
    return [{"id": f"fam-{fid}", "name": name, "group": "Motion graphics", "about": about, "goodFor": good, "family": fid,
             "source": f"andrewpreneur/andrews-components src/video/families/{fid}", "license": "Ours",
             "runsOn": "Animation library (AutoEdit)", "how": f'plan.json "style": "{fid}"', "tags": ["Motion graphics"],
             "colors": cols} for fid, name, about, good, cols in FAMILIES]


def captions() -> list[dict]:
    return [
        {"id": "cap-herk-boxed", "name": "Herk boxed captions",
         "group": "Captions",
         "about": "1-3 word ALL CAPS captions in a dark box with a thin light edge; key words in colour or a serif accent.",
         "source": "vendor/herk-edit-kit/docs/EDITING-PLAYBOOK.md", "license": "Herk Edit Kit (MIT)",
         "runsOn": "YSA / code (HyperFrames)", "how": "skill short-form-edit (caption layer)", "tags": [],
         "colors": ["#111111", "#FFFFFF", "#E5484D", "#2BB3A3"], "_mock": "herk"},
        {"id": "cap-video-use", "name": "Outlined 2-word subtitles",
         "group": "Captions",
         "about": "2-word UPPERCASE subtitles, Helvetica Bold white with a thin black outline in the bottom safe zone.",
         "source": "vendor/video-use/helpers/render.py", "license": "video-use (MIT)",
         "runsOn": "YSA / code (ffmpeg)", "how": "video-use helpers/render.py with an EDL", "tags": [],
         "colors": [], "_mock": "outline"},
        {"id": "cap-andrew-white", "name": "Andrew's clean white captions", "house": True,
         "group": "Captions",
         "about": "Inter Display Bold white, soft shadow, no box, sentence case; the spoken word full white.",
         "source": "docs/edit-style-lock.md", "license": "House style",
         "runsOn": "Engine (tools/house_captions.py)", "how": "tools/house_captions.py", "tags": [],
         "colors": [], "_mock": "white"},
    ]


HOUSE_REFS = {"S1": "saraev-DdeVVl", "S2": "adrien-DWzdwb", "S3": "leadgen-DeYcUI", "S4": "greglav-Dadv",
              "S5": "artem-Ddov4N", "S6": "viashaan-DfSrDF"}


def house_styles() -> list[dict]:
    text = (ROOT / "docs/editing-styles.md").read_text()
    out = []
    for m in re.finditer(r"^## Style (S\d) — \"(.+?)\".*?\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        sid, name, body = m.group(1), m.group(2), m.group(3)
        use = re.search(r"\*\*Use for:\*\*\s*(.+)", body)
        canvas = re.search(r"\*\*Canvas:\*\*\s*(.+)", body) or re.search(r"^- (.+)", body, re.M)
        ref = ROOT / f"outputs/2026-11-07-style/shots/{HOUSE_REFS.get(sid, '')}-hook.jpg"
        out.append({
            "id": "house-" + sid.lower(), "name": f"{sid} {name}", "group": "Talking head", "house": True,
            "about": one_line(canvas.group(1)) if canvas else name,
            "goodFor": one_line(use.group(1), 160) if use else "",
            "source": "docs/editing-styles.md", "license": "House style (reference reel: copy the grammar only)",
            "runsOn": "Engine (tools/stylekit.py)", "how": f"tools/stylekit.py --style {sid.lower()}",
            "tags": ["Andrew's style"], "colors": [], "_tile": ref if ref.exists() else None,
        })
    return out


def carousels() -> list[dict]:
    base = ROOT / "docs/carousel-styles"
    data = json.loads((base / "styles.json").read_text())
    out = []
    for s in data:
        refs = [base / r for r in s.get("refs", []) if (base / r).exists()]
        out.append({
            "id": "car-" + s["id"], "name": s["name"], "group": "Carousels", "about": one_line(s.get("about", "")),
            "goodFor": s.get("best_for", ""), "source": "docs/carousel-styles/README.md",
            "license": "House format (refs: copy the grammar only)", "runsOn": "Engine (1 → 20 runs)",
            "how": f"carousel_style {s['id']}", "tags": [], "colors": [],
            "_img": refs[0] if refs else None, "_examples": refs,
        })
    return out


# ---------- previews ----------

def ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def jpg480(src: Path, dst: Path) -> None:
    ff("-i", str(src), "-vf", "scale=480:-2", "-frames:v", "1", "-q:v", "4", str(dst))


MOCK_CSS = """
html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
.bg{position:absolute;inset:0;background:#222 url(bg.jpg) center/cover;filter:brightness(.8)}
.cap{position:absolute;left:0;right:0;top:62%;text-align:center;opacity:0;animation:show 2.4s infinite}
.c2{animation-delay:.8s!important}.c3{animation-delay:1.6s!important}
@keyframes show{0%{opacity:0;transform:scale(.92)}4%{opacity:1;transform:scale(1)}30%{opacity:1}33.3%{opacity:0}100%{opacity:0}}
"""
MOCKS = {
    "herk": """<style>.cap span{display:inline-block;font:900 92px/1.1 'Montserrat','Arial Black',sans-serif;color:#fff;
      background:rgba(14,14,14,.92);border:2px solid rgba(255,255,255,.35);padding:14px 30px;border-radius:14px;letter-spacing:1px}
      .r{color:#ff5a5f}.t{color:#3fd0bf}.s{font-family:'Abril Fatface',Georgia,serif;font-weight:400;font-style:italic}</style>
      <div class='cap c1'><span>STOP <b class=r>LOSING</b></span></div><div class='cap c2'><span>EVERY <b class=s>single</b></span></div>
      <div class='cap c3'><span>LEAD <b class=t>TODAY</b></span></div>""",
    "outline": """<style>.cap{top:76%}.cap span{font:700 84px Helvetica,Arial,sans-serif;color:#fff;-webkit-text-stroke:3px #000;
      paint-order:stroke fill}</style><div class='cap c1'><span>STOP LOSING</span></div><div class='cap c2'><span>EVERY SINGLE</span></div>
      <div class='cap c3'><span>LEAD TODAY</span></div>""",
    "white": """<style>.cap{top:78%}.cap span{font:700 80px 'Inter','Helvetica Neue',Arial,sans-serif;color:rgba(255,255,255,.62);
      text-shadow:0 3px 14px rgba(0,0,0,.6)}.cap b{color:#fff}</style><div class='cap c1'><span><b>Stop losing</b> leads</span></div>
      <div class='cap c2'><span>every <b>single</b> day</span></div><div class='cap c3'><span>here's <b>the fix</b></span></div>""",
}


def make_previews(items: list[dict], force: bool, render: bool) -> None:
    PREV.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="stylecat-"))
    jobs, looks = [], []
    grade_frame = None
    clip = ROOT / "outputs/style-quiz/pod1-02-saassuite-style.mp4"
    bg = tmp / "bg.jpg"
    try:
        if render and clip.exists():
            # blurred 9:16 frame behind the caption mock-ups (an impression of a person, nothing readable)
            ff("-ss", "0.5", "-i", str(clip), "-frames:v", "1", "-vf", "scale=540:-2,boxblur=18:3", "-q:v", "5", str(bg))
        for it in items:
            iid = it["id"]
            jp, mp = PREV / f"{iid}.jpg", PREV / f"{iid}.mp4"
            if jp.exists() and not force:
                continue
            if it.get("_img"):
                jpg480(it["_img"], jp)
            elif not it.get("_img") and (PREV / f"{iid}-ex-1.jpg").exists():
                jpg480(PREV / f"{iid}-ex-1.jpg", jp)  # made example (carousel styles without reference images)
            elif it.get("_look") and render:
                looks.append(it)
            elif it.get("_tile"):
                # reference sheets are 8 x 2 tiles of 270 x 480: take the second frame of the hook
                ff("-i", str(it["_tile"]), "-vf", "crop=270:480:270:0", "-frames:v", "1", "-q:v", "3", str(jp))
            elif it.get("_gif") and render:
                # these demos open on a terminal prompt: the still and loop come from the result (the later part)
                dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                            str(it["_gif"])], capture_output=True, text=True).stdout.strip() or 0)
                start = max(0.0, dur - 6.0)
                ff("-ss", f"{max(0.0, dur * 0.8):.2f}", "-i", str(it["_gif"]), "-vf", "scale=480:-2", "-frames:v", "1", "-q:v", "4", str(jp))
                ff("-ss", f"{start:.2f}", "-i", str(it["_gif"]), "-t", "6", "-vf", "scale=480:-2:flags=lanczos,fps=24", "-c:v", "libx264",
                   "-crf", "30", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(mp))
            elif it.get("_mock") and render:
                page = (f"<!doctype html><meta charset=utf-8><style>{MOCK_CSS}</style><div class=bg></div>"
                        f"{MOCKS[it['_mock']]}")
                h, hs = tmp / f"{iid}.html", tmp / f"{iid}-still.html"
                h.write_text(page)
                hs.write_text(page + "<style>.cap{animation:none!important}.c1{opacity:1}</style>")
                jobs.append({"html": str(hs), "still": str(jp), "w": 1080, "h": 1920, "at": 0})
                jobs.append({"html": str(h), "still": str(tmp / f"{iid}-x.jpg"), "video": str(tmp / f"{iid}.webm"),
                             "w": 1080, "h": 1920, "at": 0, "maxSec": 2.4, "_mp4": str(mp)})
            elif it.get("_html") and render:
                vid = it.get("_video", False)
                jobs.append({"html": str(it["_html"]), "still": str(jp), "w": it.get("_w", 1920), "h": it.get("_h", 1080),
                             "at": it.get("_at", 0.55), "maxSec": 4,
                             **({"video": str(tmp / f"{iid}.webm"), "_mp4": str(mp)} if vid else {})})
            elif it.get("_grade") and render:
                if grade_frame is None:
                    grade_frame = tmp / "frame.png"
                    # top of the frame only (no on-screen text there), landscape
                    ff("-ss", "0.5", "-i", str(clip), "-frames:v", "1",
                       "-vf", "crop=1080:620:0:40,scale=480:-2", str(grade_frame))
                filt = subprocess.run([sys.executable, "-I", str(ROOT / "vendor/video-use/helpers/grade.py"),
                                       "--print-preset", it["_grade"]], capture_output=True, text=True).stdout.strip()
                filt = filt.splitlines()[-1] if filt else "null"
                # left half = before, right half = after, thin divider
                ff("-i", str(grade_frame), "-filter_complex",
                   f"[0]split[a][b];[b]{filt}[g];[a]crop=iw/2:ih:0:0[l];[g]crop=iw/2:ih:iw/2:0[r];"
                   f"[l][r]hstack,drawbox=x=iw/2-1:y=0:w=2:h=ih:color=white@0.9:t=fill",
                   "-frames:v", "1", "-q:v", "4", str(jp))
        if looks:
            render_looks(looks, tmp)
        if jobs:
            jf = tmp / "jobs.json"
            jf.write_text(json.dumps(jobs))
            subprocess.run(["node", str(ROOT / "tools/styles_previews.mjs"), str(jf)], check=False)
            for j in jobs:
                if not j.get("video") or not Path(j["video"]).exists():
                    continue
                meta = json.loads(Path(j["video"] + ".json").read_text())
                ff("-ss", f"{meta['offset']:.2f}", "-t", f"{meta['sec']:.2f}", "-i", j["video"], "-vf", "scale=480:-2",
                   "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an",
                   "-movflags", "+faststart", j["_mp4"])
                Path(j["video"]).unlink(missing_ok=True)
                Path(j["video"] + ".json").unlink(missing_ok=True)
        for it in items:  # carousel examples: every reference image, 640 px wide
            for k, ref in enumerate(it.get("_examples") or [], 1):
                ex = PREV / f"{it['id']}-ex-{k}.jpg"
                if force or not ex.exists():
                    ff("-i", str(ref), "-vf", "scale=640:-2", "-frames:v", "1", "-q:v", "4", str(ex))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # size limits
    for f in PREV.iterdir():
        if f.stat().st_size > MAX_FILE:
            print("too big, removed:", f.name, f.stat().st_size)
            f.unlink()


LOOKS_DIR = ROOT / "tools/style_previews"


def look_keys() -> dict:
    """Looks the canvas renderer can draw (tools/style_previews): {key: "h" | "v"}."""
    r = subprocess.run(["node", str(LOOKS_DIR / "render.mjs"), "--frames", "/tmp", "--list"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        print("style_previews --list failed:", r.stderr[-300:])
        return {}


def render_looks(looks: list[dict], tmp: Path) -> None:
    """Film looks, effects, talking-head layouts, presenters: applied to ONE neutral sample (Mixkit free stock, downloaded
    now, never committed) by tools/style_previews (canvas, Playwright). Batches of 20, temp files deleted as we go."""
    src, frames, out = tmp / "clips", tmp / "frames", tmp / "looks"
    subprocess.run([sys.executable, str(LOOKS_DIR / "prep.py"), str(src), str(frames)], check=True)
    shutil.rmtree(src, ignore_errors=True)
    for b in range(0, len(looks), 20):
        batch = looks[b:b + 20]
        subprocess.run(["node", str(LOOKS_DIR / "render.mjs"), "--frames", str(frames), "--out", str(out),
                        *[it["_look"] for it in batch]], check=False)
        for it in batch:
            for ext in ("jpg", "mp4"):
                f = out / f"{it['_look']}.{ext}"
                if f.exists():
                    shutil.move(str(f), PREV / f"{it['id']}.{ext}")
    shutil.rmtree(frames, ignore_errors=True)


def attach_preview_specs(items: list[dict]) -> None:
    keys = look_keys()
    for it in items:
        if it["group"] == "Film looks":
            k = it["source"].split("/STYLE.md")[0].rstrip("/").rsplit("/", 1)[-1]
        else:
            k = it["id"]
        if k in keys:
            it["_look"] = k
    herk = ROOT / "vendor/herk-edit-kit"
    html = {
        "sf-herk-vox-explainer-cards-106": herk / "style-library/01-vox-explainer/cards/tier1/t1-stat-isotype.html",
        "sf-herk-kallaway-glass-cards-300": herk / "style-library/02-kallaway/cards/tier1/t1-overview-statgrid.html",
        "sf-herk-dark-graph-paper": herk / "style-templates/dark-graph-paper-template/index.html",
    }
    for it in items:
        if it["id"] in html and html[it["id"]].exists():
            it["_html"], it["_video"] = html[it["id"]], True
        if it["name"].startswith("Grade: "):
            it["_grade"] = it["id"].removeprefix("sf-grade-").replace("-", "_")


def build(render: bool, force: bool) -> list[dict]:
    items = style_families() + short_form() + captions() + frame_looks() + motion_graphics() + house_styles() + carousels()
    attach_preview_specs(items)
    for it in items:
        it["about"] = ABOUT.get(it["id"], it["about"])
    seen = set()
    for it in items:
        base, n = it["id"], 2
        while it["id"] in seen:
            it["id"] = f"{base}-{n}"
            n += 1
        seen.add(it["id"])
    make_previews(items, force, render)
    uploaded = set(json.loads(UPLOADED.read_text())) if UPLOADED.exists() else set()
    out = []
    for it in items:
        iid = it["id"]
        rec = {k: v for k, v in it.items() if not k.startswith("_")}
        rec.setdefault("house", False)
        rec["preview"] = f"previews/{iid}.jpg" if (PREV / f"{iid}.jpg").exists() else None
        rec["video"] = f"previews/{iid}.mp4" if (PREV / f"{iid}.mp4").exists() or f"{iid}.mp4" in uploaded else None
        if rec["preview"]:
            rec["aspect"] = aspect_of(PREV / f"{iid}.jpg")
        ex = sorted(PREV.glob(f"{iid}-ex-*.jpg"), key=lambda p: int(p.stem.rsplit("-", 1)[1]))
        if ex:
            rec["examples"] = [f"previews/{p.name}" for p in ex]
        out.append(rec)
    total = sum(f.stat().st_size for f in PREV.iterdir())
    if total > MAX_TOTAL:
        sys.exit(f"previews total {total} > {MAX_TOTAL}")
    catalog = {"version": 1, "groups": GROUPS, "items": out}
    (OUT / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n")
    counts = {g: sum(1 for i in out if i["group"] == g) for g in GROUPS}
    print(json.dumps(counts), "total", len(out), "with preview", sum(1 for i in out if i["preview"]),
          "previews MB", round(total / 1e6, 1))
    return out


def aspect_of(p: Path) -> str:
    from PIL import Image
    w, h = Image.open(p).size
    return "9:16" if h > w * 1.4 else "4:5" if h > w else "1:1" if h * 1.2 > w else "16:9"


# ---------- upload ----------

def upload(only_new: bool = False) -> None:
    """Upload catalog.json + previews to Storage bucket `library` under style-catalog/ (public).

    Auth: the Management API token is injected by the network proxy for api.supabase.com; the service key is read
    from /v1/projects/<ref>/api-keys at run time and never printed or written anywhere."""
    import requests

    keys = requests.get(f"https://api.supabase.com/v1/projects/{REF}/api-keys?reveal=true",
                        headers={"Authorization": "Bearer x"}, timeout=30).json()
    sr = next(k["api_key"] for k in keys if k.get("name") == "service_role")
    h = {"apikey": sr, "Authorization": f"Bearer {sr}", "x-upsert": "true", "cache-control": "max-age=300"}
    base = f"https://{REF}.supabase.co/storage/v1/object/library/style-catalog/"
    files = [OUT / "catalog.json"] + sorted(PREV.iterdir())
    done = set(json.loads(UPLOADED.read_text())) if UPLOADED.exists() else set()
    ok = 0
    for f in files:
        rel = f.name if f.parent == OUT else f"previews/{f.name}"
        ct = {"json": "application/json", "jpg": "image/jpeg", "mp4": "video/mp4"}.get(f.suffix[1:], "application/octet-stream")
        if only_new and f.suffix == ".mp4" and f.name in done:
            continue
        r = requests.post(base + rel, headers={**h, "content-type": ct}, data=f.read_bytes(), timeout=120)
        if r.status_code >= 300:
            print("upload failed", rel, r.status_code, r.text[:160])
        else:
            ok += 1
    print(f"uploaded {ok}/{len(files)} to library/style-catalog/")
    vids = set(json.loads(UPLOADED.read_text())) if UPLOADED.exists() else set()
    vids |= {f.name for f in PREV.glob("*.mp4")}
    UPLOADED.write_text(json.dumps(sorted(vids), indent=0) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    build(render=not a.no_render, force=a.force)
    if a.upload:
        upload()
