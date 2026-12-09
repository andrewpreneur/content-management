# AI OS Episode 1 (yt_uploads 246ed25f, video EeuZ9DQhAmE, "Every AI Agent I Use Works From ONE Google Drive Folder"), Dec 9 2026.
# First run of the face-grade + ranking pipeline (tools/thumb_grade.py). 8 candidates, ranked, top 4 kept.
# 1. Family: his recent top performers (recent/: $99/month 230/day dark + huge face, AI Studio light grid, LevelUp blue stage)
#    + research refs for this topic (99232001 Jeff Su folders, b97001ab "Second Brain", 63e50de9 Ali Abdaal second brain).
# 2. Message (intro 0:00-0:51): your AI is only as good as the context you give it; every agent reads one Drive folder.
# 3. Tone: calm, confident, showing a system → calm / pointing / thinking cut-outs; one skeptical for "your AI forgets".
# Face-QA loop: f70dfc98 (862 px cut-out) fails 'face soft' at any size (tried head 455 px = 1:1: sharpness 226, worse). The photo
# itself is soft: 1 and 8 are dropped by the gate until a sharper calm/arms-crossed headshot exists.
# Run: setup → (cutouts in W/hs) → thumb_grade.py hs → render → thumb_grade.py qa → judge → rank.
V = "aios1"

FOLDER_CSS = ("position:absolute;z-index:6;filter:drop-shadow(0 30px 50px rgba(0,0,0,.55)) drop-shadow(0 0 60px rgba(255,200,60,.45))")


def folder(x, y, s, label="", rot=-6, z=6, glow="rgba(255,200,60,.45)"):
    """A glossy 3D folder (no brand logo): back panel with tab, front panel tilted forward, gloss, optional label."""
    w, h = s, int(s * .78)
    lab = (f'<div style="position:absolute;left:0;right:0;bottom:{int(h*.16)}px;text-align:center;font:900 {int(s*.15)}px Mont;color:#5a3b00;'
           f'letter-spacing:-1px;text-shadow:0 2px 0 rgba(255,255,255,.35)">{label}</div>') if label else ""
    return (f'<div style="{FOLDER_CSS};left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:perspective(900px) rotateY(-14deg) rotate({rot}deg);'
            f'filter:drop-shadow(0 30px 50px rgba(0,0,0,.55)) drop-shadow(0 0 60px {glow});z-index:{z}">'
            f'<div style="position:absolute;left:0;top:0;width:42%;height:22%;border-radius:{int(s*.05)}px {int(s*.05)}px 0 0;background:#e09a00"></div>'
            f'<div style="position:absolute;left:0;top:10%;width:100%;height:90%;border-radius:{int(s*.06)}px;background:linear-gradient(180deg,#f3b315,#d48a00)"></div>'
            f'<div style="position:absolute;left:6%;top:16%;width:88%;height:30%;border-radius:{int(s*.03)}px;background:#fff;opacity:.92;transform:rotate(-3deg)"></div>'
            f'<div style="position:absolute;left:0;top:30%;width:100%;height:70%;border-radius:{int(s*.06)}px;background:linear-gradient(170deg,#ffe58a 0%,#ffc93c 45%,#f0a800 100%);'
            f'box-shadow:inset 0 3px 0 rgba(255,255,255,.6),inset 0 -8px 18px rgba(160,90,0,.35);overflow:hidden">'
            f'<div style="position:absolute;inset:0;background:linear-gradient(160deg,rgba(255,255,255,.55) 0%,rgba(255,255,255,0) 45%)"></div>{lab}</div></div>')


def pill(x, y, text, size=34, bg="#fff", fg="#111", rot=0, z=8, dot=None):
    d = f'<span style="display:inline-block;width:{int(size*.55)}px;height:{int(size*.55)}px;border-radius:50%;background:{dot};margin-right:{int(size*.3)}px;vertical-align:middle"></span>' if dot else ""
    return (f'<div class="abs" style="left:{x}px;top:{y}px;z-index:{z};transform:rotate({rot}deg);background:{bg};color:{fg};font:800 {size}px Inter,Mont,sans-serif;'
            f'padding:{int(size*.35)}px {int(size*.7)}px;border-radius:{size}px;box-shadow:0 14px 30px rgba(0,0,0,.45);white-space:nowrap">{d}{text}</div>')


def lines(paths, color="rgba(255,214,90,.95)", z=5):
    p = "".join(f'<path d="{d}" stroke="{color}" stroke-width="6" fill="none" stroke-linecap="round" stroke-dasharray="2 14"/>' for d in paths)
    return f'<svg class="abs" style="left:0;top:0;z-index:{z};overflow:visible;filter:drop-shadow(0 0 8px {color})" width="1280" height="720">{p}</svg>'


def drive_card(x, y, w, z=6, rot=-4, rows=("00_INDEX  ·  read this first", "Brand", "Offers", "Competitors", "Skills", "Daily Log")):
    cols = ["#4285f4", "#f4b400", "#0f9d58", "#db4437", "#9c27b0", "#ff8f00"]
    r = "".join(f'<div style="display:flex;align-items:center;gap:14px;padding:11px 18px;border-top:1px solid #eceff3;font:600 25px Inter,sans-serif;color:#1f2329">'
                f'<span style="width:30px;height:23px;border-radius:4px;background:{cols[i % len(cols)]};display:inline-block;flex:none"></span>{t}</div>' for i, t in enumerate(rows))
    return (f'<div class="card" style="left:{x}px;top:{y}px;width:{w}px;z-index:{z};transform:perspective(1000px) rotateY(-10deg) rotate({rot}deg);overflow:hidden;'
            f'box-shadow:0 30px 70px rgba(0,0,0,.55),0 0 60px rgba(90,160,255,.35)">'
            f'<div style="padding:14px 18px;font:700 24px Inter,sans-serif;color:#5f6368;background:#f6f8fc">My Drive  ›  <b style="color:#1f2329;font-size:24px;display:inline">AI OS</b></div>{r}</div>')


def scribble(x, y, w, h, path, color="#fff", sw=8, z=8):
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;z-index:{z};overflow:visible" width="{w}" height="{h}">'
            f'<path d="{path}" stroke="{color}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))"/></svg>')


DARK = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 60% 85% at 72% 40%,#5d6270 0%,#2c2f38 42%,#0e0f14 100%)"></div>'
        '<div class="glow" style="left:90px;top:260px;width:460px;height:380px;background:rgba(255,190,60,.30)"></div>'
        '<div class="glow" style="left:820px;top:40px;width:420px;height:420px;background:rgba(90,150,255,.30)"></div>')
BLUE = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 75% 85% at 58% 30%,#3a74f0 0%,#16399e 42%,#07103a 100%)"></div>'
        + "".join(f'<div class="glow" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:rgba(170,210,255,.40);filter:blur(10px)"></div>'
                  for x, y, s in [(40, 30, 60), (520, 20, 70), (600, 330, 40), (1220, 40, 60), (470, 200, 46), (180, 10, 40), (60, 300, 50)]))
GRID = ('<div class="abs light grid" style="inset:0"></div>'
        '<div class="glow" style="left:700px;top:300px;width:480px;height:360px;background:rgba(255,190,40,.35)"></div>')
SPLIT = ('<div class="abs" style="inset:0;background:linear-gradient(90deg,#3a1414 0%,#2a0e0e 50%,#0f2a17 50%,#123a1f 100%)"></div>'
         '<div class="glow" style="left:430px;top:120px;width:440px;height:440px;background:rgba(255,220,150,.22)"></div>')

# A — follows #1 "$99/month" (dark, huge calm face right, one short white line top-left, hand-drawn arrow to the hero)
add(V, 1, "yt:jLStbuti2f4", "I sell ONE GHL Feature for $99/month (#1, 230 views/day)", "f70dfc98", "My AI brain",
    "Top performer's grid: calm confident face filling the right half, one short line top-left, hand-drawn arrow down to a glowing folder.",
    page("vig", DARK + host("f70dfc98", 930, -30, 560, z=5) +
         '<div class="abs" style="left:44px;top:26px;font:900 124px Mont;color:#fff;letter-spacing:-3px;z-index:9;white-space:nowrap;text-shadow:0 8px 22px rgba(0,0,0,.7)">My AI brain</div>' +
         scribble(500, 175, 170, 190, "M120 8 C 160 70, 130 140, 46 172 M46 172 L 66 128 M46 172 L 92 180") +
         folder(110, 300, 380, "AI OS", rot=-7)))

# B — follows #2 "AI Studio" (light grid, Andrew big left pointing up-right, black italic line + red pill top-right, hero right)
add(V, 2, "yt:PAKNTu5sfvw", "AI Studio Just Got a HUGE Update (#2, 60 views/day)", "5db5ce5c", "Feed it once",
    "AI Studio grid: excited pointing face big on the left, black italic headline + red pill top-right, glossy folder with agent pills on the right.",
    page("", GRID + host("5db5ce5c", 300, 10, 470, z=5) +
         '<div class="abs hl k ital" style="left:590px;top:22px;font-size:150px;z-index:9;line-height:.92;font-family:Anton">FEED IT ONCE</div>' +
         '<div class="abs pill red" style="left:660px;top:190px;font-size:42px;z-index:9;transform:rotate(-3deg)">FREE TEMPLATE</div>' +
         lines(["M760 560 C 800 520, 830 520, 860 500", "M1150 360 C 1120 380, 1100 400, 1080 420", "M1000 640 C 990 620, 985 600, 980 580"]) +
         folder(830, 330, 300, "AI OS", rot=5) +
         pill(600, 560, "ChatGPT", 30, dot="#10a37f") + pill(1080, 290, "Claude", 30, dot="#d97757") + pill(830, 630, "Your team", 30, dot="#4285f4")))

# C — follows research "This Simple File Management System" (99232001): split background, folders, calm face centre
add(V, 3, "99232001", "This Simple File Management System Changed My Life! (Jeff Su, 7,177 views/day)", "0485b834", "One brain",
    "Jeff Su split: dark red messy side vs clean green side, Andrew thinking in the centre, one big folder on the clean side.",
    page("vig", SPLIT +
         "".join(f'<div class="abs" style="left:{x}px;top:{y}px;width:84px;height:64px;border-radius:8px;background:#e0a300;opacity:.75;transform:rotate({r}deg);z-index:3;box-shadow:0 8px 16px rgba(0,0,0,.4)"></div>'
                 for x, y, r in [(40, 210, -8), (150, 300, 6), (60, 420, 12), (200, 470, -5), (90, 580, 4), (250, 610, -12), (330, 380, 9)]) +
         host("0485b834", 640, 120, 430, z=5) +
         '<div class="abs hl w" style="left:0;right:0;top:8px;text-align:center;font-size:150px;z-index:9">ONE <span class="y">BRAIN</span></div>' +
         folder(900, 330, 330, "AI OS", rot=4, glow="rgba(80,230,140,.45)")))

# D — follows #3 "LevelUp 2026" (blue stage glow, Andrew pointing at the hero, condensed white + yellow box)
add(V, 4, "yt:nCBnetgFc1s", "GoHighLevel LevelUp 2026 (#3)", "c31a4bb7", "AI reads this",
    "LevelUp stage: blue glow + bokeh, shocked face right pointing left at a real Drive folder list, condensed white headline with yellow box.",
    page("vig", BLUE + host("c31a4bb7", 1010, 40, 470, z=5) +
         '<div class="abs hl w" style="left:40px;top:24px;font-size:150px;z-index:9">AI READS <span class="y">THIS</span></div>' +
         drive_card(60, 230, 520, z=6, rot=-4)))

# E — follows research "Second Brain w/ Claude" (b97001ab): light background, huge black words, face from the bottom
add(V, 5, "b97001ab", "The NEW Way to Build a Second Brain w/ Claude (Nick Saraev, 4,947 views/day)", "aee885cd", "Your AI forgets",
    "Second Brain ref: light background, huge heavy black words across the top, skeptical face big from the bottom, pointing at the folder.",
    page("", '<div class="abs light grid" style="inset:0"></div><div class="glow" style="left:780px;top:330px;width:420px;height:320px;background:rgba(255,190,40,.40)"></div>' +
         '<div class="abs" style="left:0;right:0;top:12px;text-align:center;font:900 118px Mont;color:#0b0b0b;letter-spacing:-4px;z-index:9;white-space:nowrap">YOUR AI <span style="color:#e5192b">FORGETS</span></div>' +
         host("aee885cd", 430, 175, 470, z=5) +
         folder(820, 330, 330, "AI OS", rot=6)))

# F — follows research "Building a Second Brain" (63e50de9): bright, hero object held up, face right, warm light
add(V, 6, "63e50de9", "How to Organise your Life - Building a Second Brain (Ali Abdaal, 8,417 views/day)", "bc6aeee1", "The AI OS",
    "Ali Abdaal light: shocked face right pointing up-left at the hero folder, agent pills orbiting it, white headline + yellow box.",
    page("vig", '<div class="abs" style="inset:0;background:radial-gradient(ellipse 70% 90% at 35% 40%,#4b7bd6 0%,#22408a 45%,#0b1636 100%)"></div>' +
         host("bc6aeee1", 990, 40, 460, z=5) +
         '<div class="abs hl w" style="left:46px;top:20px;font-size:160px;z-index:9">THE <span class="y">AI OS</span></div>' +
         '<div class="abs pill" style="left:60px;top:200px;font-size:36px;z-index:9;background:#fff;color:#111">EPISODE 1</div>' +
         lines(["M250 370 C 270 400, 280 420, 290 440", "M560 640 C 520 620, 500 600, 480 590", "M150 620 C 190 600, 210 590, 230 580"]) +
         folder(170, 330, 330, "AI OS", rot=-5) +
         pill(180, 290, "ChatGPT", 32, dot="#10a37f") + pill(470, 640, "Claude", 32, dot="#d97757") + pill(20, 630, "Your team", 32, dot="#4285f4")))

# G — follows #1 again (dark, one line), skeptical face, the pain: re-explaining your business to every AI
add(V, 7, "yt:jLStbuti2f4", "I sell ONE GHL Feature for $99/month (#1, 230 views/day)", "aee885cd", "Stop re-explaining",
    "Top performer: dark, skeptical face big on the right, two-line white headline top-left with the second word in a yellow box, agent pills crossed out.",
    page("vig", DARK + host("aee885cd", 980, 20, 500, z=5) +
         '<div class="abs hl w" style="left:44px;top:30px;font-size:132px;z-index:9;line-height:1.02">STOP<br><span class="y">RE-EXPLAINING</span></div>' +
         pill(80, 360, "ChatGPT", 34, dot="#10a37f", rot=-4) + pill(330, 440, "Claude", 34, dot="#d97757", rot=3) + pill(100, 530, "Gemini", 34, dot="#4285f4", rot=-2) +
         redx(470, 330, 230)))

# H — follows Jeff Su again but dark: Drive list card left, calm face right, white headline
add(V, 8, "99232001", "This Simple File Management System Changed My Life! (Jeff Su, 7,177 views/day)", "f70dfc98", "Every agent reads it",
    "Jeff Su clean side: dark green glow, the real folder list as the hero on the left, calm confident face right, white headline with yellow box.",
    page("vig", '<div class="abs" style="inset:0;background:radial-gradient(ellipse 70% 90% at 30% 55%,#1e6b3c 0%,#0f3a20 45%,#06140b 100%)"></div>' +
         host("f70dfc98", 1000, 10, 520, z=5) +
         '<div class="abs hl w" style="left:40px;top:24px;font-size:128px;z-index:9;line-height:1">EVERY AGENT<br><span class="y">READS IT</span></div>' +
         drive_card(60, 330, 500, z=6, rot=-3)))
