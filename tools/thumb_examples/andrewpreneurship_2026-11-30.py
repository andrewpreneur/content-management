# Andrewpreneurship, Nov 30 2026: 3 thumbnails each for 8 long videos, each following a named reference thumbnail.
# Run: python3 tools/thumb_compose.py render --work W tools/thumb_examples/andrewpreneurship_2026-11-30.py (after setup + kit; W/ghl.png = GHL icon cropped from the approved logo asset b66af222).
# ---------------- 1. Conversation AI texts leads first (3xXgLyuaSuE) ----------------
V = "3xXgLyuaSuE"
add(V, 1, "2117be14", "Blue bubbles in GHL", "5db5ce5c", "YOUR AI TEXTS FIRST", "Phone proof: the AI starts the conversation, the lead replies.",
    page("light grid", host("5db5ce5c", 300, 34, 340) +
         '<div class="abs hl k" style="left:600px;top:26px;font-size:104px;z-index:8">YOUR AI<br><span class="y">TEXTS FIRST</span></div>' +
         '<div class="phone" style="left:836px;top:300px;width:330px;height:520px;z-index:7;transform:rotate(6deg)">'
         '<div style="padding:26px 18px 6px;text-align:center;font:600 18px Inter;color:#888">Today 9:41 AM</div>'
         '<div class="bub bl">Hi Sarah! Saw you asked about a demo. Want a time this week?</div>'
         '<div class="bub gr">Yes! Thursday works</div></div>' +
         icon("ghl", 640, 500, 150)))

add(V, 2, "c4cb255e", "Stop Green Texts with Whatsnap.ai", "a75eec4b", "STOP WAITING FOR REPLIES", "Problem → fix: leads that never text you vs. AI that messages them first.",
    page("navy grid", GLOW_BLUE + host("a75eec4b", 640, 70, 300) +
         '<div class="emo" style="left:70px;top:110px;font-size:190px;z-index:6">💬</div>' + redx(70, 110, 200) +
         arrow(300, 150, 250, 80, "M10 40 L 230 40") + icon("ghl", 960, 90, 210, "perspective(900px) rotateY(14deg) rotate(5deg)") +
         '<div class="abs hl w" style="left:0;width:1280px;text-align:center;top:548px;font-size:126px;z-index:9">STOP WAITING <span class="y">FOR REPLIES</span></div>'))

add(V, 3, "6f85e453", "Get Your First 5 GHL Clients Day 3", "f70dfc98", "LEADS GET TEXTED FIRST", "Stacked notifications show the outbound flow: AI message sent → reply → booked.",
    page("dark grid", host("f70dfc98", 270, 40, 360) +
         '<div class="abs hl w" style="left:590px;top:20px;font-size:84px;z-index:8">LEADS GET<br><span class="y">TEXTED FIRST</span></div>' +
         note(600, 200, 620, "#6a3df0", "AI", "Conversation AI", "Sent the first message to Sarah", z=9) +
         note(630, 330, 590, "#1f8bff", "💬", "Sarah replied", "“Yes, Thursday works!”", "1m", z=8) +
         note(660, 460, 560, "#2bb673", "✓", "Appointment booked", "Thu 10:00 AM · Demo call", "2m", z=7)))

# ---------------- 2. Association labels / companies in smart lists (1fwW-x9goT8) ----------------
V = "1fwW-x9goT8"
add(V, 1, "77085593", "Your spreadsheet is losing leads (Sheets 3)", "aee885cd", "WHO WORKS WHERE?", "Skeptical face + a smart list that finally shows each contact's company and role.",
    page("dark grid", host("aee885cd", 290, 30, 360) +
         '<div class="card" style="left:620px;top:60px;width:610px;z-index:6;padding:20px 22px;font-size:22px">'
         '<div style="font:800 24px Inter;margin-bottom:12px">Smart List · Contacts</div>' +
         "".join(f'<div style="display:flex;gap:14px;align-items:center;padding:10px 0;border-top:1px solid #eee"><b style="width:170px">{a}</b><span style="flex:1;color:#333">{b}</span><span class="pill" style="font-size:15px;padding:4px 10px;background:{c};color:#fff">{d}</span></div>'
                 for a, b, c, d in [("Sarah Lee", "Sagebrush Co.", "#6a3df0", "Owner"), ("Mike Chen", "Sagebrush Co.", "#1f8bff", "Billing"), ("Ana Ruiz", "Peak Dental", "#2bb673", "Employee")]) +
         '</div>' +
         '<div class="abs hl w" style="left:600px;top:410px;font-size:122px;z-index:9">WHO WORKS<br><span class="y">WHERE?</span></div>'))

add(V, 2, "4c90db5f", "GHL is Overwhelming... do this instead (Day 5)", "0485b834", "LINK EVERY COMPANY", "Calm 'figuring it out' face, icon in the middle linked to company question marks, like the Simplify thumbnail.",
    page("navy grid", GLOW_BLUE + host("0485b834", 270, 40, 360) +
         '<div class="abs hl w" style="left:600px;top:30px;font-size:112px;z-index:8">LINK EVERY<br><span class="y">COMPANY</span></div>' +
         '<svg class="abs" style="left:560px;top:300px;z-index:4" width="700" height="420"><g stroke="#fff" stroke-width="4" stroke-dasharray="12 12" fill="none" opacity=".8">'
         '<path d="M330 230 L 90 120"/><path d="M330 230 L 610 110"/><path d="M330 230 L 120 380"/><path d="M330 230 L 620 360"/></g></svg>' +
         icon("ghl", 790, 420, 190, "perspective(900px) rotateY(-10deg) rotate(-4deg)") +
         '<div class="q" style="left:640px;top:410px;z-index:7">?</div><div class="q" style="left:1160px;top:400px;z-index:7">?</div>'
         '<div class="q" style="left:660px;top:660px;z-index:7">?</div><div class="q" style="left:1150px;top:640px;z-index:7">?</div>'))

add(V, 3, "90fca959", "LevelUp 2026: 300+ new features", "5db5ce5c", "NEW SMART LIST COLUMN", "Light 'new feature' layout: huge italic black text, red pill tag, floating icon.",
    page("light grid", host("5db5ce5c", 300, 34, 345) +
         '<div class="abs hl k ital" style="left:610px;top:34px;font-size:104px;z-index:8;line-height:.95">NEW SMART<br>LIST COLUMN</div>' +
         '<div class="abs pill red" style="left:640px;top:262px;font-size:32px;z-index:9;transform:rotate(-3deg)">ASSOCIATION LABELS</div>' +
         icon("ghl", 870, 380, 230) + arrow(700, 330, 180, 140, "M10 10 C 40 100, 100 120, 160 120", color="#e5192b")))

# ---------------- 3. AI agents wait and follow up (00sge5SplJg) ----------------
V = "00sge5SplJg"
add(V, 1, "28f96b23", "This is How I manage 100s of GHL Clients as A Solo Agency Owner", "5db5ce5c", "IT WAITS, THEN FOLLOWS UP", "Icon on the left, shocked + pointing host, a timeline line instead of the revenue line.",
    page("dark grid", GLOW_GREEN + icon("ghl", 70, 260, 260, "perspective(900px) rotateY(16deg) rotate(-8deg)") + host("5db5ce5c", 640, 70, 320) +
         '<div class="abs hl w" style="left:0;width:1280px;text-align:center;top:10px;font-size:96px;z-index:9">IT WAITS, THEN <span class="y">FOLLOWS UP</span></div>' +
         '<div class="abs" style="left:860px;top:190px;z-index:8;display:flex;flex-direction:column;gap:24px;transform:scale(1.35);transform-origin:left top">'
         '<span class="chip" style="background:#fff;color:#111">⚡ Trigger</span><span class="chip" style="background:#FFE600;color:#111">⏳ Wait 2 days</span><span class="chip" style="background:#2bd45a;color:#fff">💬 Follow up</span></div>'))

add(V, 2, "939ddeb5", "The BEST GHL Offer in 2026 Day 2", "aee885cd", "FOLLOW-UP ON AUTOPILOT", "Host pointing at a whiteboard sketch of trigger → wait → follow-up, like the $100k Offer board.",
    page("light", '<div class="abs" style="inset:0;background:linear-gradient(90deg,#2a2f38 0%,#3a414d 40%,#dfe3e8 41%,#eef0f3 100%)"></div>' +
         host("aee885cd", 250, 30, 360) +
         '<div class="board" style="left:520px;top:40px;width:720px;height:640px;z-index:4"></div>' +
         '<div class="abs mk" style="left:560px;top:70px;font-size:76px;z-index:6;line-height:1.05">FOLLOW-UP ON<br><span style="background:#FFE600;padding:0 10px">AUTOPILOT</span></div>' +
         '<div class="abs mk" style="left:570px;top:330px;font-size:44px;z-index:6;display:flex;gap:26px;align-items:center">Trigger <span style="color:#e5192b">→</span> ⏳ 2 days <span style="color:#e5192b">→</span> 💬</div>' +
         '<svg class="abs" style="left:590px;top:430px;z-index:6" width="600" height="200"><path d="M10 170 C 120 160, 200 120, 290 110 S 470 40, 580 20" stroke="#111" stroke-width="7" fill="none" stroke-linecap="round"/></svg>' +
         '<div class="emo" style="left:1080px;top:380px;font-size:120px;z-index:7">⏰</div>'))

add(V, 3, "ca095fe3", "Whatsnap iMessage: No More A2P", "f70dfc98", "NO MORE MANUAL FOLLOW-UPS", "Big 'NO MORE' layout with the old way crossed out, host smiling on the right.",
    page("dark grid", GLOW_BLUE + host("f70dfc98", 1010, 40, 360) +
         '<div class="abs hl w ital" style="left:50px;top:30px;font-size:150px;z-index:8">NO MORE</div>' +
         '<div class="abs hl ital" style="left:50px;top:180px;font-size:120px;z-index:8;color:#FFE600;text-shadow:0 6px 18px rgba(0,0,0,.5)">MANUAL</div>' +
         '<svg class="abs" style="left:40px;top:220px;z-index:9" width="420" height="80"><path d="M6 60 L 410 14" stroke="#e5192b" stroke-width="16" stroke-linecap="round"/></svg>' +
         '<div class="abs hl w ital" style="left:50px;top:310px;font-size:110px;z-index:8">FOLLOW-UPS</div>' +
         '<div class="abs" style="left:60px;top:520px;z-index:9;display:flex;gap:20px;align-items:center">' +
         '<span class="chip" style="background:#fff;color:#111">🤖 AI agent</span><span style="font:900 50px Mont;color:#fff">→</span><span class="chip" style="background:#1f8bff;color:#fff">“Just checking in!”</span></div>' +
         icon("ghl", 560, 330, 150, "perspective(900px) rotateY(12deg) rotate(8deg)")))

# ---------------- 4. Any channel with Conversation AI (QscBSnXE1Y4) ----------------
V = "QscBSnXE1Y4"
add(V, 1, "ca095fe3", "Whatsnap iMessage: No More A2P", "f70dfc98", "ONE AI, EVERY CHANNEL", "Big statement left, channel chips feeding into the icon, host on the right.",
    page("navy grid", GLOW_BLUE + host("f70dfc98", 1010, 40, 360) +
         '<div class="abs hl w ital" style="left:50px;top:30px;font-size:140px;z-index:8">ONE AI,</div>' +
         '<div class="abs hl ital" style="left:50px;top:170px;font-size:140px;z-index:8"><span class="y">EVERY CHANNEL</span></div>' +
         '<div class="abs" style="left:56px;top:400px;z-index:9;display:flex;flex-wrap:wrap;gap:14px;width:560px">' +
         '<span class="chip" style="background:#34c759;color:#fff">iMessage</span><span class="chip" style="background:#0a66c2;color:#fff">LinkedIn</span><span class="chip" style="background:#fff;color:#111">+ more</span></div>' +
         arrow(470, 470, 160, 120, "M10 20 C 70 10, 120 40, 140 100") + icon("ghl", 560, 560, 140, "perspective(900px) rotateY(12deg) rotate(8deg)")))

add(V, 2, "2117be14", "Blue bubbles in GHL", "5db5ce5c", "YOUR AI ON iMESSAGE", "Same light layout as Blue Bubbles: host pointing at a phone where the AI answers in blue.",
    page("light grid", host("5db5ce5c", 300, 34, 340) +
         '<div class="abs hl k" style="left:610px;top:26px;font-size:104px;z-index:8">YOUR AI ON<br><span class="y">iMESSAGE</span></div>' +
         '<div class="phone" style="left:840px;top:300px;width:330px;height:520px;z-index:7;transform:rotate(6deg)">'
         '<div style="padding:26px 18px 6px;text-align:center;font:600 18px Inter;color:#888">iMessage</div>'
         '<div class="bub gr">Do you have openings Friday?</div>'
         '<div class="bub bl">Yes! 2 PM or 4 PM. Want me to book one?</div></div>' +
         icon("ghl", 640, 500, 150)))

add(V, 3, "28e6c468", "How to Make 100s of Ai Studio Websites with Claude ChatGPT", "c31a4bb7", "PLUG IN ANY CHANNEL", "Instant Websites layout mirrored: text + icons on one side, shocked host looking at them.",
    page("dark grid", GLOW_BLUE + host("c31a4bb7", 960, 40, 330) +
         '<div class="abs hl w" style="left:60px;top:40px;font-size:108px;z-index:8">PLUG IN<br><span class="y">ANY CHANNEL</span></div>' +
         icon("ghl", 90, 340, 220, "perspective(900px) rotateY(14deg) rotate(-6deg)") +
         '<div class="emo" style="left:360px;top:360px;font-size:180px;z-index:6">💬</div>' +
         arrow(560, 300, 160, 160, "M140 10 C 160 80, 120 130, 40 140")))

# ---------------- 5. Duplicate companies (xP-zzTRygFQ) ----------------
V = "xP-zzTRygFQ"
COMP = lambda x, y, z=6, rot=0: (f'<div class="card" style="left:{x}px;top:{y}px;width:330px;padding:16px 18px;z-index:{z};transform:rotate({rot}deg);display:flex;gap:14px;align-items:center">'
                                 '<div style="width:56px;height:56px;border-radius:12px;background:#6a3df0;color:#fff;font:800 30px Inter;display:flex;align-items:center;justify-content:center">S</div>'
                                 '<div><b style="font-size:24px">Sagebrush Co.</b><div style="font-size:18px;color:#666">sagebrushco.com</div></div></div>')
add(V, 1, "c4cb255e", "Stop Green Texts with Whatsnap.ai", "a75eec4b", "STOP DUPLICATE COMPANIES", "Before → after: two identical company cards crossed out, one clean record, shocked host centre.",
    page("navy grid", GLOW_BLUE + host("a75eec4b", 640, 70, 300) +
         COMP(40, 90, 6, -6) + COMP(70, 200, 7, 3) + redx(140, 90, 200) + arrow(420, 210, 170, 60, "M10 30 L 150 30") +
         COMP(890, 150, 7, 4) + '<div class="abs" style="left:1160px;top:120px;width:70px;height:70px;border-radius:50%;background:#2bb673;color:#fff;font:900 44px Mont;display:flex;align-items:center;justify-content:center;z-index:8">✓</div>' +
         '<div class="abs hl w" style="left:0;width:1280px;text-align:center;top:560px;font-size:112px;z-index:9">STOP <span class="y">DUPLICATE</span> COMPANIES</div>'))

add(V, 2, "77085593", "Your spreadsheet is losing leads (Sheets 3)", "aee885cd", "SAME COMPANY, 3 TIMES?", "Skeptical host next to a company list with the same company three times.",
    page("dark grid", host("aee885cd", 290, 30, 360) +
         '<div class="card" style="left:620px;top:50px;width:600px;z-index:6;padding:18px 22px;font-size:22px">'
         '<div style="font:800 24px Inter;margin-bottom:10px">Companies</div>' +
         "".join(f'<div style="display:flex;gap:14px;align-items:center;padding:10px 12px;margin:4px 0;border-radius:10px;background:{bg}"><b style="flex:1">Sagebrush Co.</b><span style="color:#555">{d}</span></div>'
                 for bg, d in [("#ffe3e3", "added Mon"), ("#ffe3e3", "added Tue"), ("#ffe3e3", "added Fri")]) +
         '</div>' +
         '<div class="abs hl w" style="left:610px;top:390px;font-size:104px;z-index:9">SAME COMPANY,<br><span class="y">3 TIMES?</span></div>'))

add(V, 3, "90fca959", "LevelUp 2026: 300+ new features", "bc6aeee1", "IT ALREADY EXISTS?!", "Light new-feature layout, shocked host, the new 'may already exist' warning as the hero.",
    page("light grid", host("bc6aeee1", 930, 34, 340) +
         '<div class="abs hl k ital" style="left:50px;top:40px;font-size:118px;z-index:8;line-height:.95">IT ALREADY<br>EXISTS?!</div>' +
         '<div class="abs pill red" style="left:70px;top:290px;font-size:32px;z-index:9;transform:rotate(-3deg)">NEW WARNING</div>' +
         '<div class="card" style="left:70px;top:390px;width:560px;z-index:7;padding:18px 20px;transform:rotate(-2deg)">'
         '<div style="border:3px solid #f5b400;border-radius:14px;padding:12px 16px;font:600 28px Inter">sage<span style="border-left:3px solid #111;margin-left:2px"></span></div>'
         '<div style="margin-top:12px;background:#fff4cc;border-radius:12px;padding:12px 16px;font:700 22px Inter;color:#7a5a00">⚠ This company may already exist</div>'
         '<div style="margin-top:10px;font:700 24px Inter;padding:4px 16px">Sagebrush Co.</div></div>'))

# ---------------- 6. SoloLink podcast (n2Ibldtg8_w) ----------------
V = "n2Ibldtg8_w"
add(V, 1, "ed222e90", "Starting Your First GHL Business [0 to 100k Agency Day 1/7]", "c31a4bb7", "HE KEPT IT SIMPLE", "Start-here layout: huge headline across the top, yellow tag, host looking at it.",
    page("light grid", host("c31a4bb7", 930, 70, 320) +
         '<div class="abs hl k" style="left:50px;top:40px;font-size:132px;z-index:4;line-height:.95">HE KEPT IT<br>SIMPLE</div>' +
         '<div class="abs pill yel" style="left:60px;top:320px;font-size:34px;z-index:9">THE SOLOLINK STORY</div>' +
         '<div class="card" style="left:70px;top:420px;width:470px;z-index:7;padding:22px;transform:rotate(-3deg);text-align:center">'
         '<div style="font:800 26px Inter;margin-bottom:14px">Your app</div><div style="background:#1f8bff;color:#fff;border-radius:14px;padding:18px;font:800 30px Inter">One button</div></div>' ))

add(V, 2, "4c90db5f", "GHL is Overwhelming... do this instead (Day 5)", "0485b834", "SIMPLE BEATS COMPLEX", "Simplify layout: calm host, one clean app card in the centre, the extra features as question marks.",
    page("navy grid", GLOW_BLUE + host("0485b834", 270, 40, 360) +
         '<div class="abs hl w" style="left:600px;top:30px;font-size:104px;z-index:8">SIMPLE BEATS<br><span class="y">COMPLEX</span></div>' +
         '<svg class="abs" style="left:560px;top:300px;z-index:4" width="700" height="420"><g stroke="#fff" stroke-width="4" stroke-dasharray="12 12" fill="none" opacity=".7">'
         '<path d="M330 230 L 90 120"/><path d="M330 230 L 610 110"/><path d="M330 230 L 120 380"/><path d="M330 230 L 620 360"/></g></svg>' +
         '<div class="card" style="left:780px;top:430px;width:230px;padding:18px;z-index:7;text-align:center;transform:rotate(-4deg)"><div style="font:800 22px Inter;margin-bottom:10px">Your app</div><div style="background:#1f8bff;color:#fff;border-radius:12px;padding:14px;font:800 26px Inter">Do 1 thing</div></div>' +
         '<div class="q" style="left:640px;top:410px;z-index:7">?</div><div class="q" style="left:1160px;top:400px;z-index:7">?</div>'
         '<div class="q" style="left:660px;top:660px;z-index:7">?</div><div class="q" style="left:1150px;top:640px;z-index:7">?</div>' +
         redx(625, 395, 92) + redx(1145, 385, 92)))

add(V, 3, "b86bc41f", "How to grow to 6 figures and beyond Day 7", "cd3b5c6f", "ONE TINY SAAS", "Big-number layout: host centre between the product and the money, text behind his head.",
    page("dark grid", GLOW_GREEN + '<div class="abs hl w" style="left:0;width:1280px;text-align:center;top:10px;font-size:170px;z-index:3">ONE TINY <span style="color:#FFE600">SAAS</span></div>' +
         host("cd3b5c6f", 640, 150, 280) +
         '<div class="card" style="left:40px;top:430px;width:300px;padding:18px;z-index:7;text-align:center;transform:rotate(-6deg)"><div style="font:800 22px Inter;margin-bottom:10px">Your app</div><div style="background:#1f8bff;color:#fff;border-radius:12px;padding:14px;font:800 26px Inter">One button</div></div>' +
         '<div class="emo" style="left:1000px;top:420px;font-size:210px;z-index:7">💰</div>' +
         '<div class="abs pill yel" style="left:1010px;top:330px;font-size:28px;z-index:9;transform:rotate(4deg)">PODCAST</div>'))

# ---------------- 7. Fail V+S (85363b13…) ----------------
V = "fail"
add(V, 1, "38d6cbdd", "GHL Sales 101 Day 4", "a75eec4b", "IT'S NOT THE SOFTWARE", "Sales 101 layout: giant text behind a shocked host, a red falling line instead of the green one.",
    page("dark grid", '<div class="glow" style="left:600px;top:200px;width:520px;height:400px;background:rgba(229,25,43,.22)"></div>' +
         line_chart(60, 300, 1160, 380, [(0, .1), (.25, .3), (.4, .22), (.62, .6), (.8, .5), (1, .95)], color="#ff3b3b", z=2) +
         '<div class="abs hl w" style="left:0;width:1280px;text-align:center;top:6px;font-size:150px;z-index:3">IT\'S NOT THE</div>' +
         host("a75eec4b", 640, 170, 270) +
         '<div class="abs hl" style="left:0;width:1280px;text-align:center;top:560px;font-size:140px;z-index:9"><span class="y">SOFTWARE</span></div>'))

add(V, 2, "939ddeb5", "The BEST GHL Offer in 2026 Day 2", "aee885cd", "WHAT THE 1% DO", "Whiteboard layout: host points at 99% vs 1% written on the board.",
    page("light", '<div class="abs" style="inset:0;background:linear-gradient(90deg,#2a2f38 0%,#3a414d 40%,#dfe3e8 41%,#eef0f3 100%)"></div>' +
         host("aee885cd", 250, 30, 360) +
         '<div class="board" style="left:520px;top:40px;width:720px;height:640px;z-index:4"></div>' +
         '<div class="abs mk" style="left:570px;top:80px;font-size:92px;z-index:6;line-height:1.05">WHAT THE<br><span style="background:#FFE600;padding:0 12px">1% DO</span></div>' +
         '<div class="abs mk" style="left:580px;top:380px;font-size:120px;z-index:6;color:#999;text-decoration:line-through;text-decoration-color:#e5192b">99%</div>' +
         '<div class="abs mk" style="left:900px;top:380px;font-size:120px;z-index:6;color:#1a9b4b">1%</div>' +
         '<svg class="abs" style="left:880px;top:370px;z-index:6" width="230" height="170"><ellipse cx="110" cy="85" rx="105" ry="75" stroke="#e5192b" stroke-width="7" fill="none"/></svg>' +
         '<div class="emo" style="left:1090px;top:200px;font-size:110px;z-index:7">📅</div>'))

add(V, 3, "ca095fe3", "Whatsnap iMessage: No More A2P", "f70dfc98", "MOTIVATION ISN'T THE PROBLEM", "No More A2P layout: the excuse crossed out in yellow, host on the right.",
    page("dark grid", GLOW_BLUE + host("f70dfc98", 1010, 40, 360) +
         '<div class="abs hl ital" style="left:50px;top:40px;font-size:132px;z-index:8;color:#FFE600;text-shadow:0 6px 18px rgba(0,0,0,.5)">MOTIVATION</div>' +
         '<svg class="abs" style="left:40px;top:70px;z-index:9" width="660" height="120"><path d="M6 100 L 650 16" stroke="#e5192b" stroke-width="18" stroke-linecap="round"/></svg>' +
         '<div class="abs hl w ital" style="left:50px;top:200px;font-size:132px;z-index:8">ISN\'T THE<br>PROBLEM</div>' +
         icon("ghl", 520, 470, 170, "perspective(900px) rotateY(12deg) rotate(8deg)") +
         '<div class="abs pill yel" style="left:60px;top:500px;font-size:30px;z-index:9">SELLING GOHIGHLEVEL</div>'))

# ---------------- 8. GoHighLevel Live Coaching ----------------
V = "coaching"
add(V, 1, "6f85e453", "Get Your First 5 GHL Clients Day 3", "f70dfc98", "PEOPLE LOVE TO PAY", "Day 3 Clients layout: smiling host, payment notifications stacking up.",
    page("dark grid", host("f70dfc98", 270, 40, 360) +
         '<div class="abs hl w" style="left:590px;top:40px;font-size:104px;z-index:8">PEOPLE LOVE<br><span class="y">TO PAY</span></div>' +
         note(600, 300, 620, "#635bff", "$", "Payment received", "New client · monthly plan", z=9) +
         note(630, 430, 590, "#635bff", "$", "Payment received", "New client · setup fee", "3m", z=8) +
         note(660, 560, 560, "#635bff", "$", "Payment received", "New client · monthly plan", "9m", z=7)))

add(V, 2, "939ddeb5", "The BEST GHL Offer in 2026 Day 2", "aee885cd", "NOT A TECH PROBLEM", "Whiteboard layout: the usual excuses crossed off, 'nobody has seen it' circled.",
    page("light", '<div class="abs" style="inset:0;background:linear-gradient(90deg,#2a2f38 0%,#3a414d 40%,#dfe3e8 41%,#eef0f3 100%)"></div>' +
         host("aee885cd", 250, 30, 360) +
         '<div class="board" style="left:520px;top:40px;width:720px;height:640px;z-index:4"></div>' +
         '<div class="abs mk" style="left:570px;top:70px;font-size:80px;z-index:6;line-height:1.05">NOT A <span style="background:#FFE600;padding:0 10px">TECH</span><br>PROBLEM</div>' +
         '<div class="abs mk" style="left:590px;top:330px;font-size:44px;z-index:6;line-height:1.35;color:#777">'
         '<div><s style="text-decoration-color:#e5192b">Website</s> ✗</div><div><s style="text-decoration-color:#e5192b">Workflows</s> ✗</div><div><s style="text-decoration-color:#e5192b">Marketing</s> ✗</div></div>' +
         '<div class="abs mk" style="left:900px;top:430px;font-size:50px;z-index:6;color:#1a9b4b;transform:rotate(-6deg)">Being seen ✓</div>' +
         '<svg class="abs" style="left:870px;top:395px;z-index:6" width="340" height="140"><ellipse cx="170" cy="70" rx="165" ry="60" stroke="#e5192b" stroke-width="7" fill="none"/></svg>'))

add(V, 3, "28f96b23", "This is How I manage 100s of GHL Clients as A Solo Agency Owner", "5db5ce5c", "+40% IN 3 DAYS", "Solo → $100K layout: number up top, host pointing at a rising green traffic line.",
    page("dark grid", GLOW_GREEN + line_chart(560, 120, 680, 420, [(0, .95), (.3, .85), (.55, .7), (.75, .35), (1, 0)], z=3) +
         '<div class="abs hl w" style="left:40px;top:30px;font-size:160px;z-index:9"><span class="y">+40%</span></div>' +
         '<div class="abs hl w" style="left:40px;top:210px;font-size:110px;z-index:9">IN 3 DAYS</div>' +
         '<div class="abs pill red" style="left:50px;top:350px;font-size:30px;z-index:9">ONE SEO PROMPT</div>' +
         host("5db5ce5c", 560, 90, 300) + '<div class="abs" style="left:1000px;top:40px;font:900 30px Mont;color:#2bd45a;z-index:9">organic traffic</div>'))

