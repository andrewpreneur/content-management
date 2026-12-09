#!/usr/bin/env python3
"""Thumbnail composer (SOP 15 §3): YouTube thumbnails made WITH CODE from the brand's kit, never from video frames
and never by an image model (Andrew, Nov 30).

  python3 tools/thumb_compose.py setup  --work W                      # fonts (Anton, Permanent Marker, Caveat, Montserrat)
  python3 tools/thumb_compose.py recent --work W                      # STEP 1: his last 30/60/90 d thumbnails ranked by views/day
  python3 tools/thumb_compose.py kit    --work W --input input.json   # download thumbKit: references/, hs/ (cutouts), logos/
  python3 tools/thumb_compose.py render --work W concepts.py          # concepts.py calls add(...) per thumbnail → W/jpg/*.jpg
  python3 tools/thumb_grade.py hs      --work W 5db5ce5c ...          # FACE GRADE the cutouts you use (exposure, contrast, colour, eyes, rim)
  (python3 tools/thumb_compose.py rim --work W ...: the old rim-only pass, superseded by thumb_grade.py hs)
  python3 tools/thumb_compose.py sheet  --work W                      # W/contact_sheet.jpg: each option next to its reference
  python3 tools/thumb_compose.py compare --work W                     # REQUIRED: W/compare/<key>.jpg ref|ours at full + 320x180; write W/qa.json
  python3 tools/thumb_grade.py qa      --work W                       # face numbers of every render vs the reference targets
  python3 tools/thumb_grade.py judge-request --work W --refs <ids>    # → POST W/thumbcheck.json to <report url>&thumbcheck=1, save answer as W/judge.json
  python3 tools/thumb_grade.py rank    --work W --keep 4              # W/ranked/1..4.jpg + W/ranked_sheet.jpg (pairwise judge + face numbers + vidIQ)
  python3 tools/thumb_compose.py report --work W                      # W/report.json = data.thumbnails + images for the app (ranked order)

concepts.py is plain Python run with these helpers in scope: page(bg, body), host(short_id, face_x, head_top, head_h, flip),
icon(name, x, y, size) (W/<name>.png, cropped from an APPROVED logo asset), arrow, redx, line_chart, note, plus CSS classes
(hl w k y ital pill red yel card phone bub chip board mk q emo glow). add(video, n, ref_id, ref_title, headshot_short_id,
headline, why, html, logo=None). Each thumbnail FOLLOWS one reference (its layout, text size/placement, colours, expression),
uses a real headshot cutout (face params in docs/thumbnail-hosts.json: w, h, cx = face centre x, top = head top y,
hh = head top→chin; measure new cutouts on a grid and add them), 3-5 words, bottom-right corner clear (timestamp).
Worked example (24 thumbnails, 8 videos): tools/thumb_examples/andrewpreneurship_2026-11-30.py.
"""
import base64, glob, json, os, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = "."
HS = {}  # docs/thumbnail-hosts.json, keyed by the cutout's short id (first 8 chars of its thumb_assets id); files in W/hs/<short>.png
C = []


def _load_hosts():
    for k, v in json.loads((ROOT / "docs/thumbnail-hosts.json").read_text()).items():
        HS[v.get("short", k[:8])] = {**v, "id": k}


def _css():
    return f"""
@font-face{{font-family:Anton;src:url(file://{D}/fonts/Anton.ttf)}}
@font-face{{font-family:Marker;src:url(file://{D}/fonts/PermanentMarker.ttf)}}
@font-face{{font-family:Caveat;src:url(file://{D}/fonts/Caveat.ttf)}}
@font-face{{font-family:Mont;src:url(file://{D}/fonts/Montserrat.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1280px;height:720px;overflow:hidden}}
body{{position:relative;font-family:'Inter',sans-serif}}
.abs{{position:absolute}}
.dark{{background:radial-gradient(ellipse at 62% 38%,#1d3463 0%,#0b1426 48%,#04060c 100%)}}
.navy{{background:radial-gradient(ellipse at 55% 45%,#173a7a 0%,#0a1a3d 45%,#030712 100%)}}
.light{{background:#f3f4f6}}
.grid:after{{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(120,140,170,.10) 1px,transparent 1px),linear-gradient(90deg,rgba(120,140,170,.10) 1px,transparent 1px);background-size:44px 44px}}
.light.grid:after{{background-image:linear-gradient(rgba(0,0,0,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(0,0,0,.06) 1px,transparent 1px)}}
.glow{{position:absolute;border-radius:50%;filter:blur(70px)}}
.hl{{font-family:Anton;text-transform:uppercase;line-height:.98;letter-spacing:.5px;white-space:nowrap}}
.w{{color:#fff;text-shadow:0 6px 18px rgba(0,0,0,.55)}}
.k{{color:#0b0b0b}}
.y{{background:#FFE600;color:#0b0b0b;padding:0 .12em;text-shadow:none;display:inline-block;line-height:1.02}}
.ital{{transform:skewX(-9deg)}}
.pill{{font-family:Mont;font-weight:900;text-transform:uppercase;border-radius:12px;padding:6px 16px;display:inline-block;white-space:nowrap}}
.red{{background:#e5192b;color:#fff}}
.yel{{background:#FFE600;color:#000}}
/* cut-outs are graded by tools/thumb_grade.py hs (exposure, local contrast, colour, eyes, sharpen, rim); here: separation glow + soft shadow */
.host{{position:absolute;filter:drop-shadow(0 0 26px rgba(150,195,255,.50)) drop-shadow(0 0 70px rgba(90,150,255,.28)) drop-shadow(0 22px 34px rgba(0,0,0,.55))}}
.host.warm{{filter:drop-shadow(0 0 26px rgba(255,214,160,.45)) drop-shadow(0 0 70px rgba(255,170,90,.22)) drop-shadow(0 22px 34px rgba(0,0,0,.55))}}
.vig:before{{content:'';position:absolute;inset:0;z-index:2;pointer-events:none;background:radial-gradient(ellipse 80% 80% at 55% 45%,rgba(0,0,0,0) 45%,rgba(0,0,0,.55) 100%)}}
.icon{{position:absolute;border-radius:22%;box-shadow:0 34px 60px rgba(0,0,0,.5),0 0 0 3px rgba(255,255,255,.18);overflow:hidden}}
.icon img{{width:100%;height:100%;display:block}}
.icon:after{{content:'';position:absolute;inset:0;border-radius:22%;background:linear-gradient(155deg,rgba(255,255,255,.45) 0%,rgba(255,255,255,.08) 38%,rgba(0,0,0,0) 55%,rgba(0,0,0,.25) 100%)}}
.card{{position:absolute;background:#fff;border-radius:22px;box-shadow:0 22px 50px rgba(0,0,0,.45);font-family:Inter,sans-serif;color:#111}}
.note{{display:flex;align-items:center;gap:16px;padding:16px 22px}}
.note .ic{{width:58px;height:58px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:34px;color:#fff;font-weight:800;flex:none}}
.note b{{font-size:27px;display:block;font-weight:800}}
.note span{{font-size:22px;color:#333}}
.note i{{font-style:normal;color:#888;font-size:18px;margin-left:auto;align-self:flex-start}}
.phone{{position:absolute;background:#fff;border:12px solid #111;border-radius:52px;box-shadow:0 30px 70px rgba(0,0,0,.45);overflow:hidden;font-family:Inter,sans-serif}}
.bub{{max-width:78%;padding:12px 18px;border-radius:24px;font-size:23px;line-height:1.25;margin:10px 14px;font-weight:500}}
.bl{{background:#1f8bff;color:#fff;margin-left:auto;border-bottom-right-radius:6px}}
.gr{{background:#e9e9eb;color:#111;border-bottom-left-radius:6px}}
.gn{{background:#34c759;color:#fff;margin-left:auto;border-bottom-right-radius:6px}}
.chip{{display:inline-flex;align-items:center;gap:10px;font-family:Mont;font-weight:900;font-size:26px;border-radius:40px;padding:10px 22px;white-space:nowrap}}
.board{{position:absolute;background:#fbfbf8;border:10px solid #cfd3d8;border-radius:10px;box-shadow:0 26px 60px rgba(0,0,0,.35)}}
.mk{{font-family:Marker;color:#111}}
.q{{position:absolute;width:62px;height:62px;border-radius:50%;background:#FFE600;color:#111;font:900 40px Mont;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(0,0,0,.4)}}
.emo{{position:absolute;font-family:'Noto Color Emoji';line-height:1;filter:drop-shadow(0 20px 30px rgba(0,0,0,.45))}}
"""


def host(hid, face_x, head_top=26, head_h=330, flip=False, z=5, warm=False):
    s = HS[hid]
    sc = head_h / s["hh"]
    # body must reach the bottom edge
    while head_top - s["top"] * sc + s["h"] * sc < 728:
        sc *= 1.03
    cx = (s["w"] - s["cx"]) if flip else s["cx"]
    left = face_x - cx * sc
    top = head_top - s["top"] * sc
    tf = "transform:scaleX(-1);" if flip else ""
    return f'<img class="host{" warm" if warm else ""}" src="file://{D}/hs/{hid}.png" style="left:{left:.0f}px;top:{top:.0f}px;width:{s["w"]*sc:.0f}px;z-index:{z};{tf}">'


def icon(name, x, y, size, rot="perspective(900px) rotateY(-14deg) rotateX(8deg) rotate(-6deg)", z=6):
    return f'<div class="icon" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;transform:{rot};z-index:{z}"><img src="file://{D}/{name}.png"></div>'


def arrow(x, y, w, h, path, color="#fff", sw=9, z=7, rot=0):
    # hand-drawn arrow along an SVG path in a w x h box; head at the path's end
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;z-index:{z};transform:rotate({rot}deg);overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><marker id="m{x}{y}" markerWidth="5" markerHeight="5" refX="2.6" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5 Z" fill="{color}"/></marker></defs>'
            f'<path d="{path}" stroke="{color}" stroke-width="{sw}" fill="none" stroke-linecap="round" marker-end="url(#m{x}{y})" style="filter:drop-shadow(0 4px 6px rgba(0,0,0,.4))"/></svg>')


def redx(x, y, s, z=8):
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;z-index:{z}" width="{s}" height="{s}" viewBox="0 0 100 100">'
            '<g stroke-linecap="round"><path d="M12 12 L88 88 M88 12 L12 88" stroke="#fff" stroke-width="26"/>'
            '<path d="M12 12 L88 88 M88 12 L12 88" stroke="#e5192b" stroke-width="16"/></g></svg>')


def line_chart(x, y, w, h, pts, color="#2bd45a", z=4, dot=True):
    p = " ".join(f"{a*w:.0f},{b*h:.0f}" for a, b in pts)
    lx, ly = pts[-1][0] * w, pts[-1][1] * h
    d = f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="13" fill="none" stroke="{color}" stroke-width="6"/>' if dot else ""
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;z-index:{z};overflow:visible" width="{w}" height="{h}">'
            f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" style="filter:drop-shadow(0 0 14px {color})"/>{d}</svg>')


def note(x, y, w, ic_bg, ic, title, sub, when="now", z=6, scale=1.0, rot=0):
    return (f'<div class="card note" style="left:{x}px;top:{y}px;width:{w}px;z-index:{z};transform:scale({scale}) rotate({rot}deg);transform-origin:left top">'
            f'<div class="ic" style="background:{ic_bg}">{ic}</div><div><b>{title}</b><span>{sub}</span></div><i>{when}</i></div>')


def page(bg, body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{_css()}</style></head><body class="{bg}">{body}</body></html>'


GLOW_BLUE = '<div class="glow" style="left:520px;top:120px;width:520px;height:420px;background:rgba(40,110,255,.35)"></div>'
GLOW_GREEN = '<div class="glow" style="left:620px;top:200px;width:500px;height:400px;background:rgba(40,220,120,.22)"></div>'





def add(video, n, ref, ref_title, hid, headline, why, html, logo=None):
    C.append(dict(video=video, n=n, ref=ref, refTitle=ref_title, headshot=HS[hid].get("id", hid), pose=HS[hid]["pose"], headline=headline,
                  why=why, logo=logo, html=html))


FONTS = {"Anton": "Anton", "PermanentMarker": "Permanent+Marker", "Caveat": "Caveat:wght@700", "Montserrat": "Montserrat:wght@900"}


def setup():
    os.makedirs(f"{D}/fonts", exist_ok=True)
    for name, fam in FONTS.items():
        css = urllib.request.urlopen(urllib.request.Request(f"https://fonts.googleapis.com/css2?family={fam}", headers={"User-Agent": "Mozilla/5.0"})).read().decode()
        url = css.split("url(")[1].split(")")[0]
        urllib.request.urlretrieve(url, f"{D}/fonts/{name}.ttf")
    print("fonts in", f"{D}/fonts")


def kit(input_json):
    k = json.load(open(input_json))["thumbKit"]
    for sub, rows in (("references", k["references"]), ("hs", k["headshots"]), ("logos", k["logos"])):
        os.makedirs(f"{D}/{sub}", exist_ok=True)
        for r in rows:
            ext = r["url"].rsplit(".", 1)[-1].lower()
            urllib.request.urlretrieve(r["url"], f"{D}/{sub}/{r['id'][:8]}.{ext}")
    json.dump(k, open(f"{D}/kit.json", "w"), indent=1)
    print(f"{len(k['references'])} references, {len(k['headshots'])} headshots, {len(k['logos'])} logos → {D}")


def render(concepts_py):
    g = {k: v for k, v in globals().items() if not k.startswith("__")}
    exec(compile(open(concepts_py).read(), concepts_py, "exec"), g)
    os.makedirs(f"{D}/out", exist_ok=True); os.makedirs(f"{D}/jpg", exist_ok=True)
    jobs = []
    for c in C:
        c["key"] = f'{c["video"]}-{c["n"]}'
        h = os.path.abspath(f"{D}/out/{c['key']}.html")
        open(h, "w").write(c.pop("html"))
        jobs.append({"html": h, "out": os.path.abspath(f"{D}/out/{c['key']}.png")})
    json.dump(jobs, open(f"{D}/jobs.json", "w")); json.dump(C, open(f"{D}/concepts.json", "w"), indent=1)
    js = f"""let pw; try {{ pw = require(process.env.PW || 'playwright'); }} catch (e) {{ pw = require('/opt/node-tools/node_modules/playwright-core'); }} const {{ chromium }} = pw; const fs = require('fs');
(async () => {{ const jobs = JSON.parse(fs.readFileSync('{os.path.abspath(D)}/jobs.json', 'utf8'));
  const b = await chromium.launch({{ args: ['--allow-file-access-from-files'] }});
  const p = await b.newPage({{ viewport: {{ width: 1280, height: 720 }} }});
  for (const j of jobs) {{ await p.goto('file://' + j.html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({{ path: j.out }}); }}
  await b.close(); }})().catch((e) => {{ console.error(e); process.exit(1); }});"""
    open(f"{D}/render.cjs", "w").write(js)
    subprocess.run(["node", f"{D}/render.cjs"], check=True)
    from PIL import Image
    for c in C:
        Image.open(f"{D}/out/{c['key']}.png").convert("RGB").save(f"{D}/jpg/{c['key']}.jpg", quality=90, optimize=True, progressive=True)
    print(len(C), "thumbnails →", f"{D}/jpg")


def sheet():
    from PIL import Image, ImageDraw
    C2 = json.load(open(f"{D}/concepts.json")); vids = list(dict.fromkeys(c["video"] for c in C2))
    W, H = 480, 270; rowh = 40 + H + 60
    S = Image.new("RGB", (3 * (W + 170) + 20, len(vids) * rowh + 20), "white"); d = ImageDraw.Draw(S)
    for i, v in enumerate(vids):
        y = 10 + i * rowh; d.text((14, y + 10), v, fill="black")
        for c in [c for c in C2 if c["video"] == v][:3]:
            x = 10 + (c["n"] - 1) * (W + 170)
            S.paste(Image.open(f"{D}/jpg/{c['key']}.jpg").resize((W, H)), (x, y + 40))
            ref = _ref_file(c["ref"])
            if ref:
                r = Image.open(ref).convert("RGB"); r.thumbnail((160, 90)); S.paste(r, (x + W + 6, y + 40))
            d.text((x, y + 46 + H), f"{c['n']}. {c['headline']}  |  follows: {c['refTitle'][:48]}", fill="black")
    S.save(f"{D}/contact_sheet.jpg", quality=85); print(f"{D}/contact_sheet.jpg")


def recent(days=(30, 60, 90)):
    """Reference family = Andrew's LATEST long-form thumbnails ranked by performance (Dec 1 lesson: "it wasn't pulling from
    our most recent thumbnails"). Reads `posts` (youtube/long, views, published) for the brand, keeps the last max(days),
    ranks by views per day since publish, downloads each thumbnail to W/recent/<videoId>.jpg, writes W/recent.json and
    W/recent_sheet.jpg (ranked, with views, age, views/day and the 30/60/90 window). Weight the top 3 most. Concepts follow
    one of them with ref = "yt:<videoId>" (compare finds W/recent/<videoId>.jpg)."""
    from datetime import date
    from PIL import Image, ImageDraw
    brand = os.environ.get("THUMB_BRAND", "4cb9bb6e-5fea-430d-b1d2-daf5dbf811ca")
    q = (f"select post_id,title,published,views from posts where brand_id='{brand}' and platform='youtube' and kind='long' "
         f"and published ~ '^[0-9]{{4}}-' and published::date >= current_date - {max(days)} order by published desc")
    req = urllib.request.Request(f"https://api.supabase.com/v1/projects/{os.environ.get('SUPABASE_PROJECT', 'rchfmtgkfnnyzpbmyxrm')}/database/query",
                                 data=json.dumps({"query": q}).encode(), headers={"Authorization": "Bearer x", "Content-Type": "application/json"})
    rows = json.load(urllib.request.urlopen(req)); os.makedirs(f"{D}/recent", exist_ok=True); today = date.today()
    for r in rows:
        age = max(1, (today - date.fromisoformat(r["published"])).days)
        r.update(age=age, perDay=round((r["views"] or 0) / age, 1), window=next(d for d in sorted(days) if age <= d))
        urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{r['post_id']}/maxresdefault.jpg", f"{D}/recent/{r['post_id']}.jpg")
    rows.sort(key=lambda r: -r["perDay"]); json.dump(rows, open(f"{D}/recent.json", "w"), indent=1)
    W, H = 480, 270; n = len(rows); S = Image.new("RGB", (3 * W, ((n + 2) // 3) * (H + 18)), "white"); d = ImageDraw.Draw(S)
    for i, r in enumerate(rows):
        x, y = (i % 3) * W, (i // 3) * (H + 18)
        S.paste(Image.open(f"{D}/recent/{r['post_id']}.jpg").convert("RGB").resize((W, H)), (x, y + 18))
        d.text((x + 4, y + 3), f"#{i+1} {r['perDay']}/day · {r['views']} views · {r['age']}d (≤{r['window']}d) · yt:{r['post_id']}", fill="black")
    S.save(f"{D}/recent_sheet.jpg", quality=85)
    for i, r in enumerate(rows): print(f"#{i+1} {r['perDay']:>7}/day {r['views']:>6} views {r['age']:>3}d yt:{r['post_id']} {r['title'][:60]}")


def rim(ids):
    """Rim light (Nov 30 lesson): every reference has a bright edge light separating Andrew from the background.
    rim --work W 5db5ce5c[:#8fc4ff] ... rewrites W/hs/<id>.png with a coloured edge glow + a little contrast (original kept as .orig.png)."""
    from PIL import Image, ImageChops, ImageEnhance, ImageFilter
    for a in ids:
        hid, _, col = a.partition(":"); col = col or "#9cc8ff"
        src = f"{D}/hs/{hid}.orig.png"
        if not os.path.exists(src): os.rename(f"{D}/hs/{hid}.png", src)
        im = Image.open(src).convert("RGBA"); al = im.split()[3]
        rgb = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.08)).enhance(1.10)
        k = max(5, im.width // 170) | 1  # thin edge light, not a halo
        edge = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(k))).filter(ImageFilter.GaussianBlur(k / 2))
        edge = ImageChops.multiply(edge, al)
        light = Image.new("RGB", im.size, col)
        out = Image.composite(light, rgb, edge.point(lambda v: int(v * 0.85)))
        out.putalpha(al); out.save(f"{D}/hs/{hid}.png"); print("rim-lit", hid, col)


def _ref_file(rid):
    # "yt:<videoId>" = one of his recent thumbnails (W/recent), otherwise a thumb_assets reference id (W/references)
    f = glob.glob(f"{D}/recent/{rid[3:]}.jpg") if rid.startswith("yt:") else glob.glob(f"{D}/references/{rid[:8]}.*")
    return (f or [None])[0]


def _stats(im):
    from PIL import ImageStat
    s = ImageStat.Stat(im.convert("L").resize((320, 180))); hsv = ImageStat.Stat(im.convert("HSV").resize((320, 180)))
    r, g, b = ImageStat.Stat(im.convert("RGB").resize((320, 180))).mean
    return {"bright": round(s.mean[0]), "contrast": round(s.stddev[0]), "sat": round(hsv.mean[1]), "blue": round(b - (r + g) / 2)}


def compare():
    """Side-by-side check (REQUIRED, Andrew Nov 30: "not anywhere close to the references").
    W/compare/<key>.jpg = reference | ours at 640x360, and both again at 320x180 (phone size). Prints brightness/contrast/
    saturation/blue for both. LOOK at every sheet, then write W/qa.json {key: {layout, scale, lighting, contrast, small: 1-5,
    pass: true/false, note}}. Pass = every score >= 4. `report` refuses any thumbnail without a passing qa.json entry."""
    from PIL import Image, ImageDraw
    os.makedirs(f"{D}/compare", exist_ok=True)
    for c in json.load(open(f"{D}/concepts.json")):
        ref = _ref_file(c["ref"])
        if not ref: print("NO REFERENCE FILE", c["key"]); continue
        R = Image.open(ref).convert("RGB").resize((1280, 720)); O = Image.open(f"{D}/jpg/{c['key']}.jpg").convert("RGB")
        S = Image.new("RGB", (1300, 600), "white"); d = ImageDraw.Draw(S)
        S.paste(R.resize((640, 360)), (6, 30)); S.paste(O.resize((640, 360)), (654, 30))
        S.paste(R.resize((320, 180)), (6, 410)); S.paste(O.resize((320, 180)), (654, 410))
        d.text((6, 8), f"REFERENCE: {c['refTitle']}", fill="black"); d.text((654, 8), f"OURS: {c['headline']}", fill="black")
        rs, os_ = _stats(R), _stats(O)
        d.text((340, 420), "ref  " + json.dumps(rs), fill="black"); d.text((340, 440), "ours " + json.dumps(os_), fill="black")
        d.text((988, 420), "320x180 = phone size", fill="black")
        S.save(f"{D}/compare/{c['key']}.jpg", quality=88); print(c["key"], "ref", rs, "ours", os_, "→", f"{D}/compare/{c['key']}.jpg")


def report():
    C2 = json.load(open(f"{D}/concepts.json"))
    qa = json.load(open(f"{D}/qa.json")) if os.path.exists(f"{D}/qa.json") else {}
    bad = [c["key"] for c in C2 if not qa.get(c["key"], {}).get("pass")]
    ranked = json.load(open(f"{D}/ranked.json")) if os.path.exists(f"{D}/ranked.json") else None
    if ranked:  # only the kept ones, best first (tools/thumb_grade.py rank)
        order = [r["key"] for r in ranked if r.get("kept")]
        by = {c["key"]: c for c in C2}
        C2 = [by[k] for k in order if k in by]
        bad = [k for k in bad if k in order]
    if bad: sys.exit(f"side-by-side check missing or failed for {bad}: run `compare`, look, write qa.json (see compare.__doc__)")
    refs = json.load(open(f"{D}/kit.json"))["references"] if os.path.exists(f"{D}/kit.json") else []
    full = lambda r: next((x["id"] for x in refs if x["id"].startswith(r)), r)  # concepts may use the short id
    glog = json.load(open(f"{D}/grade_log.json")) if os.path.exists(f"{D}/grade_log.json") else {}
    gqa = json.load(open(f"{D}/grade_qa.json")) if os.path.exists(f"{D}/grade_qa.json") else {}
    rk = {r["key"]: r for r in (ranked or [])}

    def grade_of(c):
        hid = next((k for k, v in HS.items() if v.get("id") == c["headshot"] or k == c["headshot"]), None)
        g = glog.get(hid or "", {})
        r = rk.get(c["key"], {})
        return {"cutout": {"before": g.get("before"), "after": g.get("after"), "steps": g.get("steps")},
                "final": (gqa.get(c["key"]) or {}).get("numbers"), "faceQa": (gqa.get(c["key"]) or {}).get("face"),
                "rank": r.get("rank"), "total": r.get("total"), "judge": r.get("judge"), "vidiq": r.get("vidiq")}
    out = {"data": {"thumbnails": [{"headline": c["headline"], "ref": full(c["ref"]), "headshot": c["headshot"], "logo": c.get("logo"), "layout": c["why"], "why": c["why"],
                                    "grade": grade_of(c)} for c in C2]},
           "images": [{"base64": base64.b64encode(open(f"{D}/jpg/{c['key']}.jpg", "rb").read()).decode(), "type": "image/jpeg",
                       "note": f"{c['headline']} · follows “{c['refTitle']}”"} for c in C2]}
    json.dump(out, open(f"{D}/report.json", "w")); print(f"{D}/report.json")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or "--work" not in a: sys.exit(__doc__)
    D = os.path.abspath(a[a.index("--work") + 1]); os.makedirs(D, exist_ok=True); _load_hosts()
    cmd = a[0]
    if cmd == "setup": setup()
    elif cmd == "kit": kit(a[a.index("--input") + 1])
    elif cmd == "render": render([x for x in a[1:] if x.endswith(".py")][0])
    elif cmd == "sheet": sheet()
    elif cmd == "report": report()
    elif cmd == "rim": rim([x for x in a[1:] if x != "--work" and x != D and not x.startswith("/")])
    elif cmd == "compare": compare()
    elif cmd == "recent": recent()
    else: sys.exit(__doc__)
