# Fail V+S (longform_edits 85363b13), Nov 30 2026 redo after Andrew: "not anywhere close to the references".
# Each thumbnail copies ONE reference's grid: head size (50-63% of frame height), headline size (cap height 130-170px),
# lit blue/glow background, a glossy hero object in the middle, rim-lit real cutout. Run rim on 5db5ce5c bc6aeee1 aee885cd first.
V = "failvs"
BLUE_LIT = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 70% 90% at 62% 40%,#3f8cff 0%,#1d56d6 32%,#0b2a86 62%,#06123d 100%)"></div>'
            '<div class="glow" style="left:760px;top:-80px;width:520px;height:520px;background:rgba(140,200,255,.55)"></div>'
            '<div class="glow" style="left:-120px;top:420px;width:520px;height:380px;background:rgba(30,90,255,.45)"></div>')
DARK_BLUE = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 60% 80% at 50% 45%,#1a3f9a 0%,#0c1f57 45%,#040a1f 100%)"></div>'
             '<div class="glow" style="left:820px;top:120px;width:420px;height:420px;background:rgba(60,140,255,.55)"></div>'
             '<div class="glow" style="left:40px;top:120px;width:380px;height:380px;background:rgba(40,220,110,.28)"></div>')
DARK_RED = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 65% 85% at 50% 40%,#2a2f3a 0%,#11141b 55%,#05060a 100%)"></div>'
            '<div class="glow" style="left:400px;top:60px;width:480px;height:480px;background:rgba(120,160,255,.30)"></div>'
            '<div class="glow" style="left:900px;top:330px;width:380px;height:300px;background:rgba(255,40,40,.30)"></div>'
            + "".join(f'<div class="glow" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:rgba(255,220,170,.10);filter:blur(18px)"></div>'
                      for x, y, s in [(60, 40, 90), (980, 30, 70), (1160, 160, 60), (300, 560, 80)]))
BIG = "font-family:Mont;font-weight:900;text-transform:uppercase;line-height:.92;white-space:nowrap;color:#fff;text-shadow:0 8px 22px rgba(0,0,0,.6)"
TILE = "position:absolute;border-radius:24%;box-shadow:0 30px 60px rgba(0,0,0,.5),0 0 60px rgba(120,190,255,.55),inset 0 0 0 4px rgba(255,255,255,.25);overflow:hidden"
GLOSS = '<div class="abs" style="inset:0;background:linear-gradient(155deg,rgba(255,255,255,.5) 0%,rgba(255,255,255,.08) 40%,rgba(0,0,0,0) 55%,rgba(0,0,0,.25) 100%)"></div>'


def tile(x, y, s, inner, bg, rot="rotate(-6deg)", z=6):
    return f'<div style="{TILE};left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{bg};transform:{rot};z-index:{z}">{inner}{GLOSS}</div>'


def ghl(x, y, s, rot="perspective(900px) rotateY(-12deg) rotate(-6deg)", z=6):
    return tile(x, y, s, f'<img src="file://{D}/ghl.png" style="width:118%;height:118%;margin:-9%;display:block">', "#032a57", rot, z)


def wpill(x, y, inner, z=8, fs=34):
    return f'<div class="abs" style="left:{x}px;top:{y}px;z-index:{z};background:#fff;border-radius:18px;padding:12px 24px;font:800 {fs}px Inter;color:#111;display:flex;gap:14px;align-items:center;box-shadow:0 16px 34px rgba(0,0,0,.4);white-space:nowrap">{inner}</div>'


# 1 ── follows "Whatsnap iMessage: No More A2P" (ca095fe3): bright blue lit bg, huge white line + struck yellow word top-left,
#      glossy hero tile with bubbles mid-left, two pills bottom-left, Andrew big on the right (head ~52% of height), gesturing at it.
add(V, 1, "ca095fe3", "Whatsnap iMessage: No More A2P", "aee885cd", "IT'S NOT GHL",
    "Same grid as No More A2P: big white line, struck-through yellow word, glossy GHL tile + bubbles in the middle, pills bottom-left, skeptical Andrew right.",
    page("", BLUE_LIT + host("aee885cd", 1000, 18, 400, flip=True, z=5) +
         f'<div class="abs" style="left:34px;top:22px;font-size:168px;{BIG};z-index:9">IT\'S NOT</div>' +
         f'<div class="abs" style="left:30px;top:178px;font-size:190px;{BIG};color:#FFE600;z-index:9">GHL</div>' +
         '<svg class="abs" style="left:40px;top:180px;z-index:10" width="400" height="190"><g stroke-linecap="round"><path d="M20 170 L380 20 M30 25 L370 165" stroke="#fff" stroke-width="28"/>'
         '<path d="M20 170 L380 20 M30 25 L370 165" stroke="#e5192b" stroke-width="17"/></g></svg>' +
         ghl(470, 250, 200, "perspective(900px) rotateY(-14deg) rotate(-7deg)", z=7) +
         '<div class="abs" style="left:690px;top:248px;z-index:8;display:flex;flex-direction:column;gap:14px">'
         '<div style="background:#1f8bff;color:#fff;font:800 28px Inter;padding:14px 22px;border-radius:26px 26px 26px 6px;box-shadow:0 14px 30px rgba(0,0,0,.35)">Watched 40 tutorials</div>'
         '<div style="background:#fff;color:#111;font:800 28px Inter;padding:14px 22px;border-radius:26px 26px 26px 6px;box-shadow:0 14px 30px rgba(0,0,0,.35)">Called 0 leads 😬</div></div>' +
         wpill(26, 556, f'<img src="file://{D}/ghl.png" style="width:44px;height:44px;border-radius:10px">GoHighLevel') +
         arrow(368, 560, 110, 50, "M6 30 L 96 30", sw=8) +
         wpill(482, 556, 'Doing the work', fs=34)))

# 2 ── follows "Stop Green Texts with Whatsnap.ai" (c4cb255e): dark navy with blue glow, Andrew centre, crossed-out thing left,
#      glowing blue tile right with a label, arrow left→right, giant condensed bottom line with the last word in a yellow box.
add(V, 2, "c4cb255e", "Stop Green Texts with Whatsnap.ai", "5db5ce5c", "JUST DO THE WORK",
    "Same grid as Stop Green Texts: crossed-out 'watching' tile left, glowing 8-hour calendar tile right, arrow between, Andrew centre, giant bottom line with WORK in yellow.",
    page("", DARK_BLUE + host("5db5ce5c", 640, 40, 300, z=5) +
         '<div class="abs" style="left:74px;top:56px;font:900 70px Mont;color:#fff;z-index:8;text-shadow:0 6px 16px rgba(0,0,0,.6)">WATCHING</div>' +
         tile(110, 150, 220, '<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center"><div style="width:0;height:0;border-left:80px solid #fff;border-top:52px solid transparent;border-bottom:52px solid transparent;margin-left:22px"></div></div>',
              "linear-gradient(160deg,#3ddc6a,#159a3c)", "rotate(-6deg)") + redx(130, 170, 180) +
         arrow(360, 230, 420, 120, "M10 90 C 140 20, 260 20, 400 60", sw=10) +
         '<div class="abs" style="left:890px;top:56px;font:900 62px Mont;color:#fff;z-index:8;text-shadow:0 6px 16px rgba(0,0,0,.6)">1 FULL DAY</div>' +
         tile(930, 150, 230, '<div style="height:28%;background:#e5192b;color:#fff;font:900 34px Mont;display:flex;align-items:center;justify-content:center">MON</div>'
              '<div style="height:72%;display:flex;align-items:center;justify-content:center;font:900 66px Mont;color:#111">8 HRS</div>',
              "#fff", "perspective(900px) rotateY(-12deg) rotate(5deg)") +
         '<div class="abs hl" style="left:0;width:1280px;text-align:center;top:520px;font-size:168px;z-index:9;color:#fff;text-shadow:0 8px 22px rgba(0,0,0,.6)">JUST DO THE <span class="y">WORK</span></div>'))

# 3 ── follows "This is How I manage 100s of GHL Clients as A Solo Agency Owner" (28f96b23): dark bg, huge shocked face centre
#      (head ~60% of height), one word left and one right of the head, small sub-label, GHL tile low-left, chart line + end circle,
#      pointing finger up at the right word.
add(V, 3, "28f96b23", "This is How I manage 100s of GHL Clients as A Solo Agency Owner", "bc6aeee1", "99% FAIL SELLING GHL",
    "Same grid as SOLO → $100K: two big words either side of a huge shocked face, sub-label, GHL tile low-left, chart line ending in a circle (red, falling).",
    page("", DARK_RED + line_chart(830, 250, 330, 300, [(0, .0), (.3, .35), (.5, .22), (.75, .7), (.9, .6), (1, .95)], color="#ff3040", z=4) +
         host("bc6aeee1", 610, 70, 430, flip=True, z=5) +
         f'<div class="abs" style="left:60px;top:70px;font-size:150px;{BIG};z-index:3">99%</div>' +
         f'<div class="abs" style="left:800px;top:70px;font-size:150px;{BIG};z-index:3">FAIL</div>' +
         '<div class="abs" style="left:1000px;top:212px;font:800 38px Inter;color:#fff;z-index:6;text-shadow:0 4px 10px rgba(0,0,0,.7)">/selling GHL</div>' +
         ghl(20, 300, 360, "perspective(900px) rotateY(16deg) rotate(-10deg)", z=7)))
