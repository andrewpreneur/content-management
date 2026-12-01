// Talking-head layouts, animated formats and presenters, on the neutral presenter.
(() => {
  const { src, text, E, seg, clamp, lerp, rng } = L;
  const def = (k, o) => (LOOKS[k] = { orient: "v", dur: 3.5, ...o });
  const plate = (x, t, W, H, o = {}) => x.drawImage(src("plate", t, W, H, { key: "fmp", ...o }), 0, 0);
  const boxed = (x, words, y, t0, t) => { // Herk boxed ALL CAPS caption, 1-3 words
    const k = E.back(seg(t, t0, t0 + .12)); if (k <= 0) return; x.save(); x.font = "900 54px 'Archivo Black'"; const w = x.measureText(words.join(" ")).width + 44; x.translate(270, y); x.scale(k, k);
    x.fillStyle = "rgba(14,14,14,.92)"; L.rrect(x, -w / 2, -48, w, 72, 12); x.fill(); x.strokeStyle = "rgba(255,255,255,.35)"; x.lineWidth = 2; x.stroke();
    let X = -w / 2 + 22; words.forEach((wd, i) => { const c = i === words.length - 1 ? "#ff5a5f" : "#fff"; text(x, wd, X, 6, "900 54px 'Archivo Black'", c); X += x.measureText(wd + " ").width; }); x.restore(); };
  const glass = (x, X, Y, w, h, r = 22) => { x.save(); L.rrect(x, X, Y, w, h, r); x.clip(); x.filter = "blur(16px) saturate(1.2)"; x.drawImage(x.canvas, 0, 0); x.filter = "none"; x.fillStyle = "rgba(20,22,30,.38)"; x.fillRect(X, Y, w, h); x.restore(); x.strokeStyle = "rgba(255,255,255,.55)"; x.lineWidth = 1.5; L.rrect(x, X, Y, w, h, r); x.stroke(); };

  def("sf-herk-house-reel", { still: .5, draw(x, t, W, H) {
    const shot = Math.floor(t / .9) % 4;
    if (shot === 0) plate(x, t, W, H);
    else if (shot === 1) { x.drawImage(src("city", t, W, H / 2, { key: "hrc" }), 0, 0); x.drawImage(src("plate", t, W, H / 2, { key: "hrp", zoom: 1.2, dy: 60 }), 0, H / 2); x.fillStyle = "#000"; x.fillRect(0, H / 2 - 2, W, 4); }
    else if (shot === 2) x.drawImage(src("city", t, W, H, { key: "hrc2" }), 0, 0);
    else { x.save(); x.translate(252, 505); x.scale(1.45, 1.45); x.translate(-252, -505); plate(x, t, W, H); x.restore(); }
    const caps = [["STOP", "LOSING"], ["EVERY", "LEAD"], ["FIX", "THIS"], ["TODAY"]]; boxed(x, caps[shot], 760, shot * .9 + .05, t);
  } });

  def("sf-herk-may-shorts-legacy", { draw(x, t, W, H) {
    x.save(); x.translate(252, 505); x.scale(1.3, 1.3); x.translate(-252, -505); plate(x, t, W, H); x.restore(); // face mode
    const k = E.out(seg(t, .5, 1)); x.fillStyle = `rgba(0,0,0,${.35 * k})`; x.fillRect(0, 0, W, 210); text(x, "3 tools I use daily", W / 2, 120, "800 40px Inter", "#fff", { align: "center", alpha: k });
    const words = ["saves", "me", "hours"]; const i = Math.floor(t / .45) % words.length;
    x.font = "900 50px Inter"; let tot = 0; words.forEach((w) => (tot += x.measureText(w + " ").width)); let X = W / 2 - tot / 2;
    words.forEach((w, j) => { text(x, w.toUpperCase(), X, 800, "900 50px Inter", j === i ? "#FFE14D" : "#fff", { stroke: ["#000", 8] }); text(x, w.toUpperCase(), X, 800, "900 50px Inter", j === i ? "#FFE14D" : "#fff"); x.font = "900 50px Inter"; X += x.measureText(w.toUpperCase() + " ").width; });
  } });

  def("sf-herk-left-glass-popout", { draw(x, t, W, H) {
    const k = E.out(seg(t, .4, 1)); x.drawImage(src("bg", t, W, H, { key: "lgb" }), 0, 0); x.save(); x.translate(lerp(0, 90, k), 0); plate(x, t, W, H); x.restore();
    const pw = 250, px = lerp(-pw - 20, 20, E.back(seg(t, .5, 1.1))); glass(x, px, 300, pw, 360);
    text(x, "STEP 1", px + 24, 350, "800 16px Inter", "#fff", { ls: 3 }); text(x, "Cut every", px + 24, 400, "800 34px Inter", "#fff"); text(x, "silence", px + 24, 440, "800 34px Inter", "#ffd166");
    text(x, "Dead air kills", px + 24, 490, "500 20px Inter", "rgba(255,255,255,.85)"); text(x, "retention in the", px + 24, 518, "500 20px Inter", "rgba(255,255,255,.85)"); text(x, "first 3 seconds.", px + 24, 546, "500 20px Inter", "rgba(255,255,255,.85)");
  } });

  def("sf-favstash-adaptive-glass", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = E.out(seg(t, .3, .9)); x.globalAlpha = k;
    glass(x, 30, 120 + (1 - k) * 30, 480, 300, 26);
    x.fillStyle = "#fff"; L.rrect(x, 50, 140, 440, 260, 14); x.fill(); x.fillStyle = "#eef0f4"; x.fillRect(50, 140, 440, 28); text(x, "yoursite.com/pricing", 270, 160, "500 13px Inter", "#666", { align: "center" });
    const sc = ((t * 40) % 120); for (let i = 0; i < 5; i++) { x.fillStyle = i === 1 ? "#4f46e5" : "#d8dbe3"; x.fillRect(70, 190 + i * 40 - sc * .3, i === 1 ? 160 : 300 - i * 30, 14); }
    x.globalAlpha = 1; text(x, "it actually", W / 2, 780, "800 44px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.6)", 10] }); text(x, "pays for itself", W / 2, 830, "800 44px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.6)", 10] });
  } });

  def("sf-favstash-breakout-card", { draw(x, t, W, H) {
    x.fillStyle = "#fff"; x.fillRect(0, 0, W, H); x.strokeStyle = "#eceef2"; x.lineWidth = 1; for (let i = 0; i < W; i += 30) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); } for (let i = 0; i < H; i += 30) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const cy = 560; x.save(); L.rrect(x, 30, cy, 480, 380, 30); x.clip(); x.drawImage(src("bg", t, W, H, { key: "bcb" }), 0, 0); x.restore();
    x.save(); x.beginPath(); x.rect(0, 0, W, cy + 30); x.rect(30, cy, 480, 380); x.clip(); x.drawImage(src("person", t, W, H, { key: "bcp" }), 0, 0); x.restore(); // head breaks out above the card
    const k = E.out(seg(t, .5, 1)); x.save(); x.filter = `blur(${(1 - k) * 10}px)`; x.globalAlpha = k; x.fillStyle = "#111"; L.rrect(x, 60, 130, 260, 64, 32); x.fill(); text(x, "Step one", 190, 172, "700 26px Inter", "#fff", { align: "center" }); x.restore();
    text(x, "SHIP", 60, 330, "900 110px Inter", "#111", { alpha: E.out(seg(t, 1, 1.4)) }); text(x, "FASTER", 60, 430, "900 110px Inter", "#2563eb", { alpha: E.out(seg(t, 1.3, 1.7)) });
  } });

  def("sf-favstash-paper-grid", { draw(x, t, W, H) {
    x.drawImage(src("plate", t, W, H, { key: "pgp", dy: 200 }), 0, 0);
    x.fillStyle = "#fbfaf7"; x.fillRect(0, 0, W, 470); x.strokeStyle = "#ebe8e1"; x.lineWidth = 1; for (let i = 0; i < W; i += 24) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 470); x.stroke(); } for (let i = 0; i < 470; i += 24) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const k = E.back(seg(t, .3, .7)); x.save(); x.translate(W / 2, 230); x.scale(k, k); x.shadowColor = "rgba(0,0,0,.12)"; x.shadowBlur = 20; x.fillStyle = "#fff"; L.rrect(x, -200, -120, 400, 240, 18); x.fill(); x.shadowBlur = 0;
    text(x, "Leads this week", -170, -70, "600 20px Inter", "#666"); const n = Math.floor(E.out(seg(t, .6, 2)) * 1284); text(x, n.toLocaleString(), -170, 10, "800 72px Inter", "#111");
    x.fillStyle = "#16a34a"; L.rrect(x, -170, 40, 120, 34, 17); x.fill(); text(x, "▲ 32%", -110, 64, "700 18px Inter", "#fff", { align: "center" }); x.restore();
    text(x, "and it keeps going", W / 2, 880, "800 40px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.6)", 10] });
  } });

  def("sf-favstash-text-over-footage", { draw(x, t, W, H) {
    x.drawImage(src(t < 1.75 ? "city" : "bg", t, W, H, { key: "tof" + (t < 1.75), filter: "brightness(.85)" }), 0, 0);
    text(x, "POV: you finally", W / 2, 420, "800 40px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.7)", 12] }); text(x, "posted every day", W / 2, 470, "800 40px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.7)", 12] }); text(x, "for 30 days", W / 2, 520, "800 40px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.7)", 12] });
  } });

  def("sf-video-use-default", { draw(x, t, W, H) {
    const cut = t > 1.6 && t < 1.6 + .03; plate(x, t > 1.6 ? t + .8 : t, W, H); if (cut) { x.fillStyle = "rgba(0,0,0,.6)"; x.fillRect(0, 0, W, H); }
    const pairs = ["STOP LOSING", "EVERY SINGLE", "LEAD TODAY", "HERE'S HOW"]; const w = pairs[Math.floor(t / .85) % 4];
    text(x, w, W / 2, 800, "700 52px Helvetica, Arial, sans-serif", "#fff", { align: "center", stroke: ["#000", 5] }); text(x, w, W / 2, 800, "700 52px Helvetica, Arial, sans-serif", "#fff", { align: "center" });
  } });

  def("sf-narrator-picture-in-picture-remotion", { draw(x, t, W, H) {
    x.fillStyle = "#f4f6fb"; x.fillRect(0, 0, W, H);
    x.fillStyle = "#fff"; L.rrect(x, 24, 60, 492, 560, 18); x.fill(); x.fillStyle = "#e9ecf3"; x.fillRect(24, 60, 492, 40); text(x, "Dashboard", 44, 86, "700 16px Inter", "#333");
    const k = E.out(seg(t, .2, 1.8)); [62, 88, 45, 120, 96, 140].forEach((v, i) => { x.fillStyle = i === 5 ? "#4f46e5" : "#c7cdf8"; const h = v * 2 * k; x.fillRect(60 + i * 72, 560 - h, 46, h); });
    text(x, "Revenue by month", 44, 140, "600 20px Inter", "#111");
    x.save(); x.beginPath(); x.arc(400, 790, 110, 0, 7); x.clip(); x.drawImage(src("plate", t, 400, 711, { key: "pip" }), 213, 416); x.restore(); x.strokeStyle = "#fff"; x.lineWidth = 6; x.beginPath(); x.arc(400, 790, 110, 0, 7); x.stroke();
    text(x, "Watch the last bar", 40, 720, "800 32px Inter", "#111"); text(x, "that's the new plan", 40, 760, "500 24px Inter", "#666");
  } });

  // ---------- animated formats ----------
  def("sf-favstash-animated-explainer", { draw(x, t, W, H) {
    x.fillStyle = "#ff7a45"; x.fillRect(0, 0, W, H); const g = x.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, 600); g.addColorStop(0, "rgba(255,255,255,.25)"); g.addColorStop(1, "rgba(0,0,0,.1)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const words = ["Every", "lead", "gets", "a", "reply", "in", "60", "seconds"]; const lit = Math.floor(t / .35); x.font = "800 34px Inter"; let X = 40, Y = 120;
    words.forEach((w, i) => { const ww = x.measureText(w + " ").width; if (X + ww > W - 30) { X = 40; Y += 44; } text(x, w, X, Y, "800 34px Inter", i <= lit ? "#fff" : "rgba(255,255,255,.4)"); x.font = "800 34px Inter"; X += ww; });
    const beat = Math.floor(t / 1.2); const k = E.back(seg(t, beat * 1.2 + .1, beat * 1.2 + .45));
    x.save(); x.translate(W / 2, 560); x.scale(k, k); x.rotate(Math.sin(t) * .02); x.shadowColor = "rgba(0,0,0,.2)"; x.shadowBlur = 30; x.fillStyle = "#fff"; L.rrect(x, -200, -170, 400, 340, 28); x.fill(); x.shadowBlur = 0;
    if (beat % 3 === 0) { text(x, "60s", 0, 40, "900 130px Inter", "#ff7a45", { align: "center" }); text(x, "avg. reply time", 0, 100, "600 22px Inter", "#666", { align: "center" }); }
    else if (beat % 3 === 1) { x.fillStyle = "#eef0f4"; L.rrect(x, -170, -120, 300, 60, 20); x.fill(); text(x, "Is this still available?", -150, -82, "500 20px Inter", "#333"); x.fillStyle = "#ff7a45"; L.rrect(x, -110, -30, 280, 60, 20); x.fill(); text(x, "Yes! Want a time today?", -92, 8, "600 20px Inter", "#fff"); }
    else { text(x, "✓", 0, 50, "900 150px Inter", "#16a34a", { align: "center" }); } x.restore();
    const cx = W / 2 + 120 + Math.sin(t * 2) * 30, cy = 700 + Math.cos(t * 2) * 20; x.fillStyle = "#111"; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx, cy + 34); x.lineTo(cx + 10, cy + 25); x.lineTo(cx + 22, cy + 25); x.closePath(); x.fill(); x.strokeStyle = "#fff"; x.lineWidth = 2; x.stroke();
  } });

  def("sf-favstash-product-motion-ads", { draw(x, t, W, H) {
    x.fillStyle = "#0b0b12"; x.fillRect(0, 0, W, H); const g = x.createRadialGradient(W / 2, 300, 20, W / 2, 300, 500); g.addColorStop(0, "rgba(124,92,255,.45)"); g.addColorStop(1, "rgba(124,92,255,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const k = E.out(seg(t, .2, .8)); text(x, "Your inbox,", W / 2, 140, "800 50px Inter", "#fff", { align: "center", alpha: k }); text(x, "on autopilot.", W / 2, 200, "800 50px Inter", "#a594ff", { align: "center", alpha: E.out(seg(t, .5, 1.1)) });
    const pk = E.back(seg(t, .7, 1.3)); x.save(); x.translate(W / 2, 600); x.scale(pk, pk); x.rotate(-.06 + Math.sin(t) * .02); x.fillStyle = "#1c1c26"; L.rrect(x, -150, -280, 300, 560, 40); x.fill(); x.fillStyle = "#fff"; L.rrect(x, -136, -266, 272, 532, 30); x.fill();
    for (let i = 0; i < 6; i++) { const on = t > 1.4 + i * .25; x.fillStyle = on ? "#efeaff" : "#f4f4f7"; L.rrect(x, -120, -220 + i * 76, 240, 64, 14); x.fill(); x.fillStyle = on ? "#7c5cff" : "#ccc"; x.beginPath(); x.arc(-92, -188 + i * 76, 16, 0, 7); x.fill(); x.fillStyle = "#bbb"; x.fillRect(-66, -200 + i * 76, 140, 10); x.fillRect(-66, -182 + i * 76, 90, 8); if (on) text(x, "✓", 96, -180 + i * 76, "800 22px Inter", "#16a34a"); }
    x.restore(); x.fillStyle = "#a594ff"; L.rrect(x, 150, 880, 240, 56, 28); x.fill(); text(x, "Try it free", 270, 916, "800 22px Inter", "#0b0b12", { align: "center", alpha: E.out(seg(t, 2.2, 2.6)) });
  } });

  def("sf-herk-motion-showreel", { orient: "h", draw(x, t, W, H) {
    x.fillStyle = "#0d0d0f"; x.fillRect(0, 0, W, H); const ch = Math.floor(t / .48) % 4; const bt = (t % .48) / .48;
    x.strokeStyle = "rgba(255,255,255,.6)"; x.lineWidth = 1; x.strokeRect(14, 14, W - 28, H - 28); text(x, "REEL 2026", 26, 36, "700 11px 'Space Mono'", "#fff", { ls: 3 }); text(x, `0${ch + 1} / 04`, W - 26, 36, "700 11px 'Space Mono'", "#fff", { align: "right" }); text(x, "128 BPM", 26, H - 24, "700 11px 'Space Mono'", "#ff5a1f");
    const names = ["TYPE", "MOTION", "COLOUR", "SOUND"]; const col = ["#ff5a1f", "#3fd0ff", "#b7f34a", "#ff3cac"][ch];
    x.save(); x.translate(W / 2, H / 2); x.rotate(bt * Math.PI / 2 + ch); const s = 60 + E.back(Math.min(1, bt * 2.5)) * 40; x.strokeStyle = col; x.lineWidth = 6; x.strokeRect(-s, -s, s * 2, s * 2); x.restore();
    text(x, names[ch], W / 2, H / 2 + 22, "900 64px 'Archivo Black'", "#fff", { align: "center" });
    if (t > 3) { x.fillStyle = "#0d0d0f"; x.fillRect(0, 0, W, H); text(x, "studio", W / 2, H / 2 + 20, "900 60px 'Archivo Black'", "#fff", { align: "center" }); }
  } });

  def("sf-concept-explainer-short", { draw(x, t, W, H) {
    const scene = t < 1.1 ? 0 : t < 2.3 ? 1 : 2; const bgc = ["#1b2a4a", "#f4ecd8", "#1b2a4a"][scene]; x.fillStyle = bgc; x.fillRect(0, 0, W, H);
    if (scene === 0) { text(x, "Why do", W / 2, 360, "900 80px Inter", "#fff", { align: "center" }); text(x, "cities glow?", W / 2, 450, "900 72px Inter", "#ffcf5a", { align: "center" }); }
    if (scene === 1) { x.drawImage(src("city", t, 440, 440, { key: "ces" }), 50, 180); x.strokeStyle = "#1b2a4a"; x.lineWidth = 6; x.strokeRect(50, 180, 440, 440); }
    if (scene === 2) { for (let i = 0; i < 30; i++) { x.fillStyle = `rgba(255,207,90,${.3 + (i % 3) * .2})`; x.beginPath(); x.arc(120 + (i * 53) % 300, 260 + (i * 37) % 300, 6 + i % 5, 0, 7); x.fill(); } text(x, "Follow for part 2", W / 2, 680, "800 36px Inter", "#fff", { align: "center" }); }
    const words = [["WHY", "DO", "CITIES", "GLOW?"], ["MILLIONS", "OF", "LIGHTS", "AT", "ONCE"], ["FOLLOW", "FOR", "MORE"]][scene]; const local = t - [0, 1.1, 2.3][scene]; const lit = Math.floor(local / .25);
    x.font = "900 46px Inter"; let tot = 0; words.forEach((w) => (tot += x.measureText(w + " ").width)); const sc = Math.min(1, (W - 40) / tot); const fs = Math.floor(46 * sc); x.font = `900 ${fs}px Inter`; let X = W / 2 - tot * sc / 2;
    words.forEach((w, i) => { text(x, w, X, 840, `900 ${fs}px Inter`, i === lit ? "#ffcf5a" : "#fff", { stroke: ["#000", 8] }); text(x, w, X, 840, `900 ${fs}px Inter`, i === lit ? "#ffcf5a" : "#fff"); x.font = `900 ${fs}px Inter`; X += x.measureText(w + " ").width; });
  } });

  // ---------- presenters ----------
  def("sf-favstash-cartoon-character", { draw(x, t, W, H) {
    x.fillStyle = "#ffe8c9"; x.fillRect(0, 0, W, H); x.fillStyle = "#ffd29a"; x.beginPath(); x.arc(W / 2, 1100, 600, 0, 7); x.fill();
    const pose = Math.floor(t / .6) % 3; const blink = (t % 1.7) < .1; const mouth = Math.abs(Math.sin(t * 14)) * (Math.floor(t * 3) % 4 ? 1 : .2);
    x.lineWidth = 6; x.strokeStyle = "#2b2b2b"; x.lineJoin = "round";
    x.fillStyle = "#4f7cff"; L.rrect(x, 170, 560, 200, 260, 60); x.fill(); x.stroke(); // body
    x.beginPath(); x.moveTo(190, 610); x.lineTo(pose === 1 ? 90 : 120, pose === 1 ? 470 : 720); x.moveTo(350, 610); x.lineTo(pose === 2 ? 450 : 420, pose === 2 ? 470 : 720); x.stroke();
    x.fillStyle = "#f2c49b"; x.beginPath(); x.arc(270, 420, 130, 0, 7); x.fill(); x.stroke(); x.fillStyle = "#2b2b2b"; x.beginPath(); x.ellipse(270, 320, 120, 50, 0, Math.PI, 0); x.fill();
    if (blink) { x.beginPath(); x.moveTo(205, 420); x.lineTo(245, 420); x.moveTo(295, 420); x.lineTo(335, 420); x.stroke(); } else { x.fillStyle = "#2b2b2b"; x.beginPath(); x.arc(225, 420, 14, 0, 7); x.arc(315, 420, 14, 0, 7); x.fill(); }
    x.fillStyle = "#7a2a2a"; x.beginPath(); x.ellipse(270, 490, 34, 6 + mouth * 22, 0, 0, 7); x.fill(); x.stroke();
    x.fillStyle = "#fff"; L.rrect(x, 60, 110, 420, 110, 30); x.fill(); x.stroke(); text(x, "Let me show you how!", 270, 178, "700 32px 'Patrick Hand'", "#2b2b2b", { align: "center" });
  } });

  def("sf-favstash-3d-character", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#cfe4ff"); g.addColorStop(1, "#ffd9ec"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.fillStyle = "#f7c8e0"; x.beginPath(); x.ellipse(W / 2, 860, 260, 60, 0, 0, 7); x.fill();
    const cut = Math.floor(t / .9) % 2; const z = cut ? 1.25 : 1; x.save(); x.translate(W / 2, 600); x.scale(z, z); x.translate(-W / 2, -600);
    const sh = (cx, cy, r, c1, c2) => { const gg = x.createRadialGradient(cx - r * .35, cy - r * .4, r * .1, cx, cy, r); gg.addColorStop(0, c1); gg.addColorStop(1, c2); x.fillStyle = gg; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); };
    const bob = Math.sin(t * 6) * 6; x.fillStyle = "#6aa8ff"; L.rrect(x, 200, 640 + bob, 140, 200, 60); x.fill(); sh(270, 500 + bob, 150, "#ffe3cc", "#e8a985");
    x.fillStyle = "#5b3a2a"; x.beginPath(); x.arc(270, 470 + bob, 150, Math.PI * 1.05, Math.PI * 1.95); x.fill();
    sh(215, 520 + bob, 22, "#555", "#111"); sh(325, 520 + bob, 22, "#555", "#111"); x.fillStyle = "#fff"; x.beginPath(); x.arc(208, 512 + bob, 7, 0, 7); x.arc(318, 512 + bob, 7, 0, 7); x.fill();
    x.fillStyle = "#c0505a"; x.beginPath(); x.ellipse(270, 585 + bob, 22, 4 + Math.abs(Math.sin(t * 12)) * 14, 0, 0, 7); x.fill();
    x.fillStyle = "rgba(255,120,150,.4)"; x.beginPath(); x.arc(185, 565 + bob, 18, 0, 7); x.arc(355, 565 + bob, 18, 0, 7); x.fill(); x.restore();
    text(x, ["did you know?", "plants drink light!"][cut], W / 2, 160, "800 40px Inter", "#3a2a5a", { align: "center" });
  } });

  def("sf-favstash-blender-director", { orient: "h", draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#28344a"); g.addColorStop(1, "#11151d"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.fillStyle = "#3b465c"; x.beginPath(); x.moveTo(0, 260); x.lineTo(W, 240); x.lineTo(W, H); x.lineTo(0, H); x.fill();
    const lamp = x.createRadialGradient(320, 120, 10, 320, 200, 260); lamp.addColorStop(0, "rgba(255,210,150,.45)"); lamp.addColorStop(1, "rgba(255,210,150,0)"); x.fillStyle = lamp; x.fillRect(0, 0, W, H);
    const shot = Math.floor(t / 1.2) % 3; const ch = (cx, c, talk, face) => { const sh = (X, Y, r, a, b) => { const gg = x.createRadialGradient(X - r * .3, Y - r * .4, 2, X, Y, r); gg.addColorStop(0, a); gg.addColorStop(1, b); x.fillStyle = gg; x.beginPath(); x.arc(X, Y, r, 0, 7); x.fill(); };
      x.fillStyle = c; L.rrect(x, cx - 40, 190, 80, 110, 30); x.fill(); sh(cx, 160, 46, "#f0c9a8", "#b9855f"); x.fillStyle = "#111"; x.beginPath(); x.arc(cx - 15 * face, 152, 5, 0, 7); x.arc(cx + 15 * face, 152, 5, 0, 7); x.fill(); x.fillStyle = "#6a2a2a"; x.beginPath(); x.ellipse(cx, 182, 10, talk ? 2 + Math.abs(Math.sin(t * 12)) * 7 : 2, 0, 0, 7); x.fill(); };
    x.save(); if (shot === 1) { x.translate(200, 160); x.scale(1.7, 1.7); x.translate(-200, -160); } if (shot === 2) { x.translate(440, 160); x.scale(1.7, 1.7); x.translate(-440, -160); }
    ch(200, "#c04a3a", shot !== 2, 1); ch(440, "#3a7ac0", shot === 2, 1); x.restore();
    x.fillStyle = "rgba(0,0,0,.6)"; x.fillRect(0, H - 50, W, 50); text(x, shot === 2 ? "“Then we try again tomorrow.”" : "“The bridge is out. We go around.”", W / 2, H - 18, "500 18px Inter", "#fff", { align: "center" });
    text(x, `SC 04 · SHOT ${shot + 1}`, 20, 28, "700 11px 'Space Mono'", "#ffd29a");
  } });
})();
