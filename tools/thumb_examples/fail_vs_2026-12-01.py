# Fail V+S (longform_edits 85363b13), Dec 1 2026: the NEW process (SOP 15 §3).
# 1. Family = his last 90 d long-form thumbnails ranked by views/day (`recent`): #1 $99/month 230/day (serious stare, dark,
#    one short line, one glossy GHL tile, hand-drawn arrow), #2 AI Studio 60/day (light grid, black italic + red pill, tiles),
#    #5 Run Events 19/day (dark blue stage glow, pointing at a gold hero, condensed white + yellow box bottom right).
# 2. Message from the intro (0:00-0:38): people struggling to sell GHL blame the software; the #1 reason is them (not doing the work).
# 3. Tone: blunt tough love, serious → calm/serious or skeptical headshots only (af0270a3, f70dfc98, aee885cd), no shocked/smiling.
# Run: recent → rim af0270a3:#ffe2c4 f70dfc98 aee885cd → render → compare.
V = "failvs2"
TILE = "position:absolute;border-radius:24%;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.55),inset 0 0 0 4px rgba(255,255,255,.25)"
GLOSS = '<div class="abs" style="inset:0;background:linear-gradient(155deg,rgba(255,255,255,.55) 0%,rgba(255,255,255,.08) 40%,rgba(0,0,0,0) 55%,rgba(0,0,0,.28) 100%)"></div>'


def tile(x, y, s, inner, bg, rot="rotate(-6deg)", z=6, glow="rgba(80,150,255,.55)"):
    return f'<div style="{TILE};left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{bg};transform:{rot};z-index:{z};box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 70px {glow}">{inner}{GLOSS}</div>'


def ghl(x, y, s, rot="perspective(900px) rotateY(-12deg) rotate(-6deg)", z=6, glow="rgba(80,150,255,.55)"):
    return tile(x, y, s, f'<img src="file://{D}/ghl.png" style="width:118%;height:118%;margin:-9%;display:block">', "#032a57", rot, z, glow)


def scribble(x, y, w, h, path, color="#fff", sw=8, z=8):
    # hand-drawn arrow like the $99/month one: open V head, rough round stroke
    return (f'<svg class="abs" style="left:{x}px;top:{y}px;z-index:{z};overflow:visible" width="{w}" height="{h}">'
            f'<path d="{path}" stroke="{color}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))"/></svg>')


# A ── follows #1 "$99/month" (jLStbuti2f4): dark, huge calm face on the right, one short white line top-left, hand-drawn arrow
#      down to a glossy GHL tile on the left. Message: the reason isn't the software.
A_BG = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 60% 85% at 72% 40%,#6a6c74 0%,#34363d 42%,#121318 100%)"></div>'
        '<div class="glow" style="left:120px;top:250px;width:420px;height:380px;background:rgba(40,110,255,.35)"></div>'
        '<div class="glow" style="left:980px;top:-60px;width:360px;height:360px;background:rgba(255,220,180,.16)"></div>')
add(V, 1, "yt:jLStbuti2f4", "I sell ONE GHL Feature for $99/month (#1, 230 views/day)", "f70dfc98", "It's not GHL",
    "Top performer's grid: calm serious stare filling the right half, one short line top-left, hand-drawn arrow to the glossy GHL tile.",
    page("", A_BG + host("f70dfc98", 930, -40, 600, z=5) +
         '<div class="abs" style="left:46px;top:28px;font:900 118px Mont;color:#fff;letter-spacing:-2px;z-index:9;white-space:nowrap;text-shadow:0 8px 22px rgba(0,0,0,.7)">It\'s not GHL</div>' +
         scribble(520, 170, 160, 190, "M110 8 C 150 70, 120 140, 40 170 M40 170 L 62 128 M40 170 L 86 178") +
         ghl(170, 300, 300, "perspective(900px) rotateY(-10deg) rotate(-8deg)", z=7)))

# B ── follows #2 "AI Studio Just Got a HUGE Update" (PAKNTu5sfvw): light grid, Andrew big on the left, huge black italic line
#      top-right, red pill under it, curved red arrow from the pill to the hero tiles (GHL tile + "you" tile).
B_BG = ('<div class="abs light grid" style="inset:0"></div>'
        '<div class="glow" style="left:760px;top:330px;width:460px;height:340px;background:rgba(60,140,255,.30)"></div>')
YOU = ('<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center"><svg width="62%" height="62%" viewBox="0 0 100 100">'
       '<circle cx="50" cy="32" r="20" fill="#fff"/><path d="M12 96 C 14 66, 34 58, 50 58 C 66 58, 86 66, 88 96 Z" fill="#fff"/></svg></div>')
add(V, 2, "yt:PAKNTu5sfvw", "AI Studio Just Got a HUGE Update (#2, 60 views/day)", "af0270a3", "It's you, not GHL",
    "AI Studio grid: huge black italic line + red pill top-right, glossy GHL tile beside a 'you' tile on the right, calm confident Andrew big on the left.",
    page("", B_BG + host("af0270a3", 250, 20, 440, z=5) +
         '<div class="abs hl k ital" style="left:560px;top:22px;font-size:196px;z-index:9;line-height:.92;font-family:Anton">IT\'S YOU</div>' +
         '<div class="abs pill red" style="left:610px;top:222px;font-size:46px;z-index:9;transform:rotate(-3deg);border-radius:14px">NOT GHL</div>' +
         ghl(600, 360, 250, "perspective(900px) rotateY(16deg) rotate(-6deg)", z=6, glow="rgba(60,140,255,.45)") +
         tile(900, 330, 280, YOU, "linear-gradient(160deg,#ff4d4d,#b5121b)", "perspective(900px) rotateY(-14deg) rotate(6deg)", z=7, glow="rgba(255,60,60,.45)") +
         scribble(840, 230, 180, 120, "M10 10 C 90 0, 150 40, 160 100 M160 100 L 132 78 M160 100 L 170 66", color="#e5192b", sw=9)))

# C ── follows #5 "Run Live & Digital Events" (m4ecC-wO0Ks): dark blue stage glow + bokeh, Andrew left pointing up-right at a
#      glossy gold hero (a calendar day blocked for 8 hours), condensed white line + yellow box bottom right.
C_BG = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 75% 85% at 58% 30%,#3a74f0 0%,#16399e 42%,#07103a 100%)"></div>'
        + "".join(f'<div class="glow" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:rgba(170,210,255,.40);filter:blur(10px)"></div>'
                  for x, y, s in [(40, 30, 60), (520, 20, 70), (600, 330, 40), (1220, 40, 60), (1100, 330, 34), (470, 200, 46), (1230, 360, 44), (180, 10, 40), (60, 300, 50)]))
GOLD = ('<div class="abs" style="left:640px;top:40px;width:560px;height:290px;z-index:6;border-radius:28px;transform:rotate(-5deg);'
        'background:linear-gradient(150deg,#ffe58a 0%,#f2b636 45%,#c8861a 100%);box-shadow:0 30px 70px rgba(0,0,0,.5),0 0 80px rgba(255,200,60,.45),inset 0 0 0 5px rgba(255,255,255,.35);overflow:hidden">'
        '<div style="height:70px;background:#e5192b;color:#fff;font:900 40px Mont;display:flex;align-items:center;justify-content:center;letter-spacing:2px">MONDAY</div>'
        '<div style="display:flex;align-items:center;justify-content:center;height:220px;gap:22px;font:900 120px Anton;color:#1a1200">8 HRS'
        '<span style="font:900 34px Mont;line-height:1.05;color:#3a2600">BLOCKED<br>TO DO<br>THE WORK</span></div>' + GLOSS + '</div>')
add(V, 3, "yt:m4ecC-wO0Ks", "Run Live & Digital Events in GoHighLevel (#5, 19 views/day)", "aee885cd", "99% won't do this",
    "Run Events grid: blue stage glow with bokeh, skeptical Andrew left pointing up at a glossy gold hero (one full day blocked), condensed white line + yellow box bottom right.",
    page("", C_BG + host("aee885cd", 300, 60, 380, z=5) + GOLD +
         '<div class="abs hl" style="left:575px;top:390px;font-size:138px;z-index:9;color:#fff;text-shadow:0 8px 22px rgba(0,0,0,.6)">99% WON\'T</div>' +
         '<div class="abs hl" style="left:640px;top:530px;font-size:130px;z-index:9"><span class="y">DO THIS</span></div>'))
