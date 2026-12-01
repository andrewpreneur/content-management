// On-camera effects (FavStash motion-effects #1-33) and Remotion transitions, rendered on the neutral presenter (9:16).
(() => {
  const { src, text, E, seg, clamp, lerp, rng } = L;
  const HX = 252, HY = 505; // face centre in the 540x960 frame
  const def = (k, o) => (LOOKS[k] = { orient: "v", dur: 3.5, ...o });
  const bg = (x, t, W, H, o = {}) => x.drawImage(src("bg", t, W, H, { key: "efb", ...o }), 0, 0);
  const person = (x, t, W, H, o = {}) => x.drawImage(src("person", t, W, H, { key: "efp", ...o }), 0, 0);
  const plate = (x, t, W, H, o = {}) => x.drawImage(src("plate", t, W, H, { key: "efpl", ...o }), 0, 0);
  const CREAM = "#F3EAD6", INK = "#141414";
  const thumb = (x, X, Y, w, h, i, t, r = 16) => { // a generic "post" thumbnail from the sample clips
    const names = ["city", "bg", "plate", "city", "plate", "bg"]; const tints = ["rgba(255,90,60,.25)", "rgba(60,120,255,.2)", "rgba(0,0,0,0)", "rgba(255,200,60,.25)", "rgba(140,80,255,.2)", "rgba(20,180,140,.2)"];
    x.save(); L.rrect(x, X, Y, w, h, r); x.clip(); x.drawImage(src(names[i % 6], (t || 0) + i * .37, w, h, { key: "th" + i + w }), X, Y); x.fillStyle = tints[i % 6]; x.fillRect(X, Y, w, h);
    text(x, ["5 hooks", "my setup", "day 1", "the fix", "why it works", "results"][i % 6], X + 10, Y + h - 14, `800 ${Math.round(w / 7)}px Inter`, "#fff", { shadow: ["rgba(0,0,0,.6)", 6] }); x.restore();
    x.strokeStyle = "rgba(255,255,255,.7)"; x.lineWidth = 2; L.rrect(x, X, Y, w, h, r); x.stroke();
  };
  const shake = (t, at, amp = 10) => { const k = seg(t, at, at + 3 / 24); return k > 0 && k < 1 ? [(Math.sin(t * 300) * amp) * (1 - k), (Math.cos(t * 260) * amp) * (1 - k)] : [0, 0]; };

  def("sf-kinetic-hook", { draw(x, t, W, H) {
    const [sx, sy] = [shake(t, .5)[0] + shake(t, 1.1)[0], shake(t, .5)[1] + shake(t, 1.1)[1]]; x.translate(sx, sy);
    bg(x, t, W, H);
    [["STOP", .34, 330], ["SCROLLING", .94, 470]].forEach(([w, at, y]) => { const k = seg(t, at, at + 4 / 24); if (k <= 0) return; const s = lerp(1.7, 1, E.p4in(k)); x.save(); x.filter = `blur(${(1 - k) * 14}px)`; x.translate(40, y); x.scale(s, s); text(x, w, 0, 0, w.length > 5 ? "400 112px Anton" : "400 150px Anton", CREAM, { shadow: ["rgba(0,0,0,.25)", 20] }); x.restore(); });
    person(x, t, W, H);
  } });

  def("sf-gravity-drop", { draw(x, t, W, H) {
    bg(x, t, W, H);
    text(x, "the law of", 60, 250, "italic 400 40px 'Instrument Serif'", CREAM, { alpha: E.out(seg(t, .1, .5)) });
    const word = "GROWTH"; x.font = "400 150px 'Playfair Display'"; let X = 40;
    [...word].forEach((ch, i) => { const k = seg(t, .4 + i * .07, .82 + i * .07); const y = 460 - (1 - E.bounce(k)) * 1400; const rot = (1 - E.bounce(k)) * (i % 2 ? .3 : -.3); x.save(); x.translate(X + 40, y); x.rotate(rot); text(x, ch, -40, 0, "900 96px 'Playfair Display'", CREAM); x.restore(); x.font = "900 96px 'Playfair Display'"; X += x.measureText(ch).width; });
    person(x, t, W, H);
  } });

  def("sf-giant-captions", { draw(x, t, W, H) {
    plate(x, t, W, H);
    const k1 = E.back(seg(t, .4, .7)); x.save(); x.translate(40, 240); x.scale(k1, k1); text(x, "SIMPLE", 0, 0, "400 150px Anton", "#fff", { shadow: ["rgba(0,0,0,.35)", 18] }); x.restore();
    const k2 = E.out(seg(t, .9, 1.3)); text(x, "and honest", 50, 330 + (1 - k2) * 40, "italic 400 96px 'Instrument Serif'", "#FFC857", { alpha: k2, shadow: ["rgba(0,0,0,.35)", 14] });
  } });

  def("sf-prompt-bar", { draw(x, t, W, H) {
    plate(x, t, W, H);
    const k = E.back(seg(t, .2, .55)); x.save(); x.translate(W / 2, 260); x.scale(k, k); x.translate(-W / 2, -260);
    x.shadowColor = "rgba(0,0,0,.25)"; x.shadowBlur = 30; x.fillStyle = "#fff"; L.rrect(x, 30, 208, 480, 104, 52); x.fill(); x.shadowBlur = 0;
    x.fillStyle = "#D97757"; x.beginPath(); x.arc(84, 260, 20, 0, 7); x.fill(); text(x, "✳", 84, 268, "700 22px Inter", "#fff", { align: "center" });
    text(x, "ASSISTANT", 116, 244, "700 13px Inter", "#999", { ls: 2 });
    const req = "Turn this into 20 posts"; const tk = seg(t, .7, .7 + req.length / 32);
    text(x, tk > 0 ? L.typed(req, tk) + (Math.floor(t * 4) % 2 ? "|" : "") : "Ask anything…", 116, 280, "500 26px Inter", tk > 0 ? "#111" : "#aaa");
    const sent = t > 1.6; const sq = sent ? 1 - .25 * Math.sin(Math.min(1, (t - 1.6) / .2) * Math.PI) : 1;
    x.fillStyle = sent ? "#D97757" : "#222"; x.beginPath(); x.arc(458, 260, 30 * sq, 0, 7); x.fill(); text(x, "↑", 458, 270, "800 28px Inter", "#fff", { align: "center" }); x.restore();
  } });

  def("sf-storyboard-deck", { draw(x, t, W, H) {
    plate(x, t, W, H);
    for (let i = 0; i < 6; i++) { const k = E.out(seg(t, .4 + i * .045, 1 + i * .045)); const tx = lerp(W / 2 - 75, 20 + i * 84, k), ty = lerp(520, 700 + Math.abs(i - 2.5) * 10, k), rot = lerp((i - 3) * .08, (i - 2.5) * .06, k);
      x.save(); x.translate(tx + 75, ty + 133); x.rotate(rot); x.shadowColor = "rgba(0,0,0,.4)"; x.shadowBlur = 16; x.fillStyle = "#000"; L.rrect(x, -75, -133, 150, 266, 16); x.fill(); x.shadowBlur = 0;
      x.save(); L.rrect(x, -75, -133, 150, 266, 16); x.clip(); x.drawImage(L.frAt("plate", i * 8), -75, -133, 150, 266); x.restore(); x.strokeStyle = "rgba(255,255,255,.8)"; x.lineWidth = 2; L.rrect(x, -75, -133, 150, 266, 16); x.stroke(); x.restore(); }
  } });

  def("sf-file-drop", { draw(x, t, W, H) {
    plate(x, t, W, H);
    const landed = t > 1.3; const zx = 60, zy = 150, zw = 420, zh = 220;
    x.save(); L.rrect(x, zx, zy, zw, zh, 24); x.clip(); x.filter = "blur(14px)"; x.drawImage(x.canvas, 0, 0); x.filter = "none"; x.fillStyle = "rgba(15,15,20,.55)"; x.fillRect(zx, zy, zw, zh); x.restore();
    x.strokeStyle = landed ? "#4ADE80" : "rgba(255,255,255,.7)"; x.lineWidth = 3; if (!landed) x.setLineDash([12, 10]); L.rrect(x, zx, zy, zw, zh, 24); x.stroke(); x.setLineDash([]);
    if (!landed) { text(x, "⬇", W / 2, 250, "700 44px Inter", "#fff", { align: "center" }); text(x, "Drop raw footage", W / 2, 310, "600 26px Inter", "#fff", { align: "center" }); }
    else { text(x, "take_03.mp4", 230, 255, "700 26px Inter", "#fff"); text(x, "0:42 · 1080×1920", 230, 292, "500 20px Inter", "#bbb"); }
    const k = E.out(seg(t, .6, 1.3)); const px = lerp(560, 100, k), py = lerp(120, 180, k) - Math.sin(k * Math.PI) * 120; const s = lerp(1, .6, k);
    x.save(); x.translate(px, py); x.scale(s, s); x.rotate((1 - k) * .3); x.shadowColor = "rgba(0,0,0,.4)"; x.shadowBlur = 20; x.drawImage(L.frAt("plate", 10), 0, 0, 108, 192); x.restore();
  } });

  def("sf-timeline", { draw(x, t, W, H) {
    plate(x, t, W, H);
    const k = E.out(seg(t, .3, .8)); const py = 640 + (1 - k) * 60; x.globalAlpha = k;
    x.fillStyle = "rgba(18,18,22,.92)"; L.rrect(x, 20, py, 500, 240, 18); x.fill();
    text(x, "00:00:" + String(Math.floor(t * 10) + 12).padStart(2, "0") + ":" + String(Math.floor(t * 24) % 24).padStart(2, "0"), 40, py + 36, "700 20px 'Space Mono'", "#fff");
    for (let i = 0; i < 24; i++) { x.fillStyle = "#666"; x.fillRect(40 + i * 19.5, py + 54, 1, i % 4 ? 6 : 12); }
    const wipe = E.out(seg(t, .6, 1.2)); x.save(); x.beginPath(); x.rect(40, py, 460 * wipe, 240); x.clip();
    for (let i = 0; i < 9; i++) x.drawImage(L.frAt("plate", i * 5), 40 + i * 51, py + 76, 50, 80);
    x.fillStyle = "#3a7bd5"; for (let i = 0; i < 115; i++) { const a = (Math.abs(Math.sin(i * .45) * Math.sin(i * .13 + 1)) * .8 + L.noise2(i, 2) * .3) * 28; x.fillRect(40 + i * 4, py + 200 - a, 3, a * 2); } x.restore();
    const ph = 40 + ((t * .35) % 1) * 460; x.fillStyle = "#ff3b30"; x.fillRect(ph, py + 50, 2, 180); x.beginPath(); x.moveTo(ph - 7, py + 48); x.lineTo(ph + 9, py + 48); x.lineTo(ph + 1, py + 58); x.fill();
  } });

  def("sf-grade-slider", { draw(x, t, W, H) {
    const lx = lerp(-10, W + 10, E.io(seg(t, .6, 1.4)));
    x.drawImage(src("plate", t, W, H, { key: "gs1", filter: "saturate(.25) contrast(.8) brightness(1.08)" }), 0, 0);
    x.save(); x.beginPath(); x.rect(0, 0, lx, H); x.clip(); x.drawImage(src("plate", t, W, H, { key: "gs2", filter: "saturate(1.35) contrast(1.15) sepia(.18) brightness(.98)" }), 0, 0); x.fillStyle = "rgba(255,140,60,.08)"; x.fillRect(0, 0, W, H); x.restore();
    x.fillStyle = "rgba(255,255,255,.9)"; x.fillRect(lx - 1, 0, 2, H);
    x.fillStyle = "rgba(20,20,20,.8)"; L.rrect(x, lx - 80, 680, 160, 40, 20); x.fill(); text(x, "BEFORE | AFTER", lx, 707, "700 15px Inter", "#fff", { align: "center", ls: 1 });
  } });

  def("sf-eyedropper", { draw(x, t, W, H) {
    plate(x, t, W, H); const pts = [[80, 300], [252, 520], [420, 160], [250, 800]];
    const id = L.data(src("plate", t, W, H, { key: "edp" })).data; const col = ([a, b]) => { const i = ((b | 0) * W + (a | 0)) * 4; return [id[i], id[i + 1], id[i + 2]]; };
    const step = clamp(Math.floor((t - .3) / .55), -1, 3); const cur = pts[Math.max(0, step)]; const nx = pts[Math.min(3, step + 1)]; const f = E.io(((t - .3) % .55) / .55);
    const cx = step < 3 ? lerp(cur[0], nx[0], f) : cur[0], cy = step < 3 ? lerp(cur[1], nx[1], f) : cur[1];
    x.fillStyle = "#fff"; L.rrect(x, 70, 860, 400, 80, 16); x.fill();
    for (let i = 0; i <= step; i++) { const c = col(pts[i]); x.fillStyle = `rgb(${c})`; L.rrect(x, 86 + i * 96, 872, 40, 40, 8); x.fill(); text(x, "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("").toUpperCase(), 106 + i * 96, 928, "700 12px 'Space Mono'", "#333", { align: "center" }); }
    const lc = col([cx, cy]); x.fillStyle = `rgb(${lc})`; x.strokeStyle = "#fff"; x.lineWidth = 5; x.beginPath(); x.arc(cx + 50, cy - 60, 36, 0, 7); x.fill(); x.stroke();
    x.save(); x.translate(cx, cy); x.rotate(-.8); x.fillStyle = "#222"; x.fillRect(0, -5, 60, 10); x.fillStyle = "#ddd"; x.fillRect(-14, -3, 16, 6); x.restore();
  } });

  def("sf-film-look", { draw(x, t, W, H) {
    plate(x, t, W, H); const wy = lerp(-10, H + 10, E.io(seg(t, .4, 1.2)));
    x.save(); x.beginPath(); x.rect(0, 0, W, wy); x.clip(); x.drawImage(src("plate", t, W, H, { key: "fl2", filter: "sepia(.35) contrast(1.15) saturate(1.1) brightness(.97)" }), 0, 0); L.grain(x, W, H, .3, Math.floor(t * 12)); x.restore();
    x.fillStyle = "rgba(255,255,255,.9)"; x.fillRect(0, wy - 1, W, 2);
    const k = E.out(seg(t, 1.1, 1.5)); x.fillStyle = "#000"; x.fillRect(0, 0, W, 95 * k); x.fillRect(0, H - 95 * k, W, 95 * k);
  } });

  def("sf-title-card", { draw(x, t, W, H) {
    if (t < .5) { plate(x, t, W, H); return; }
    x.fillStyle = "#121212"; x.fillRect(0, 0, W, H); const g = x.createRadialGradient(W / 2, H * .45, 10, W / 2, H * .45, 420); g.addColorStop(0, "rgba(255,200,140,.18)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    text(x, "00 : 01 : 12", W / 2, 360, "500 16px 'Space Mono'", "#9a9a9a", { align: "center", ls: 6, alpha: E.out(seg(t, .6, 1)) });
    [["Chapter", .7], ["One", 1.0]].forEach(([w, at], i) => { const k = E.out(seg(t, at, at + .4)); x.save(); x.filter = `blur(${(1 - k) * 10}px)`; text(x, w, W / 2, 500 + i * 140 + (1 - k) * 30, "400 150px 'Instrument Serif'", "#F3EAD6", { align: "center", alpha: k }); x.restore(); });
    const rk = E.io(seg(t, 1.4, 2)); x.fillStyle = "#F3EAD6"; x.fillRect(W / 2 - 80 * rk, 700, 160 * rk, 2);
  } });

  def("sf-phone-frame", { draw(x, t, W, H) {
    x.fillStyle = "#141414"; x.fillRect(0, 0, W, H);
    const k = t < 1.8 ? E.out(seg(t, .3, 1)) : 1 - E.io(seg(t, 1.9, 2.7)); const s = lerp(1, .64, k);
    x.save(); x.translate(W / 2, H / 2 + (1 - k) * 0 + (t < 1 ? (1 - E.out(seg(t, .3, 1))) * 0 : 0)); x.scale(s, s);
    const bez = 14 / s * (k > .02 ? 1 : 0); x.fillStyle = "#e8e8e8"; x.globalAlpha = k; L.rrect(x, -W / 2 - bez, -H / 2 - bez, W + bez * 2, H + bez * 2, 70); x.fill(); x.globalAlpha = 1;
    x.save(); L.rrect(x, -W / 2, -H / 2, W, H, 60 * k); x.clip(); x.drawImage(src("plate", t, W, H, { key: "pfp" }), -W / 2, -H / 2); x.restore();
    x.fillStyle = "#111"; x.globalAlpha = k; L.rrect(x, -70, -H / 2 + 18, 140, 34, 17); x.fill(); x.restore();
  } });

  def("sf-post-grid", { draw(x, t, W, H) {
    bg(x, t, W, H);
    for (let i = 0; i < 6; i++) { const k = E.back(seg(t, .4 + i * .05, .8 + i * .05)); if (k <= 0) continue; const c = i % 3, r = Math.floor(i / 3); const X = 30 + c * 166, Y = 70 + r * 300;
      x.save(); x.translate(X + 75, Y + 133); x.scale(k, k); x.shadowColor = "rgba(0,0,0,.35)"; x.shadowBlur = 18; x.fillStyle = "#000"; L.rrect(x, -75, -133, 150, 266, 18); x.fill(); x.shadowBlur = 0; thumb(x, -75, -133, 150, 266, i, t, 18); x.restore(); }
    person(x, t, W, H);
  } });

  def("sf-real-feed", { draw(x, t, W, H) {
    const out = E.in(seg(t, .6, .74)), back = E.out(seg(t, 1.6, 1.74)); const p = out - back; // 0 -> 1 -> 0
    const blur = Math.sin(clamp(p) * Math.PI) * 26 + (p > 0 && p < 1 ? 10 : 0);
    x.save(); x.filter = `blur(${blur}px)`; x.translate(-p * W, 0); plate(x, t, W, H); x.drawImage(src("city", t, W, H, { key: "rfc" }), W, 0); x.restore();
    if (p > .95) { x.fillStyle = "rgba(0,0,0,.35)"; x.fillRect(0, 0, W, 80); text(x, "@creator · 2 days ago", 24, 50, "600 20px Inter", "#fff"); }
  } });

  def("sf-video-card", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = E.out(seg(t, .3, .9)); const y = 150 + (1 - k) * 60;
    x.globalAlpha = k; text(x, "what it looks like", 40, y - 20, "italic 400 40px 'Instrument Serif'", "#fff", { shadow: ["rgba(0,0,0,.5)", 10] });
    x.save(); x.shadowColor = "rgba(0,0,0,.55)"; x.shadowBlur = 40; x.shadowOffsetY = 16; x.fillStyle = "#000"; L.rrect(x, 30, y, 480, 270, 22); x.fill(); x.restore();
    x.save(); L.rrect(x, 30, y, 480, 270, 22); x.clip(); x.drawImage(src("city", t, 480, 270, { key: "vcc" }), 30, y); x.restore();
    text(x, "Source: city archive, 2026", 40, y + 300, "500 16px Inter", "rgba(255,255,255,.8)", { shadow: ["rgba(0,0,0,.6)", 6] });
  } });

  def("sf-comment-drop", { draw(x, t, W, H) {
    const slam = t > 2.1; const [sx, sy] = shake(t, 2.1, 12); x.translate(sx, sy);
    if (slam) { bg(x, t, W, H); const k = seg(t, 2.1, 2.1 + 4 / 24); x.save(); x.filter = `blur(${(1 - k) * 14}px)`; x.translate(30, 420); x.scale(lerp(1.7, 1, k), lerp(1.7, 1, k)); text(x, "GUIDE", 0, 0, "400 200px Anton", CREAM); x.restore(); person(x, t, W, H);
      text(x, "Comment GUIDE", W / 2, 760, "800 34px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.6)", 10] }); text(x, "and I'll send it to you", W / 2, 802, "500 26px Inter", "#fff", { align: "center", shadow: ["rgba(0,0,0,.6)", 10] }); return; }
    plate(x, t, W, H);
    x.fillStyle = "#fff"; L.rrect(x, 30, 190, 480, 80, 40); x.fill(); x.fillStyle = "#c9b6ff"; x.beginPath(); x.arc(74, 230, 22, 0, 7); x.fill();
    const tk = seg(t, .3, .8); text(x, tk > 0 ? L.typed("GUIDE", tk) : "Add a comment…", 110, 240, "500 26px Inter", tk > 0 ? "#111" : "#999");
    text(x, "Post", 470, 240, "700 24px Inter", t > .9 ? "#0095f6" : "#b3dbff", { align: "right" });
    const rk = E.back(seg(t, 1.2, 1.5)); if (rk > 0) { x.save(); x.translate(60, 300); x.scale(rk, rk); x.fillStyle = "#efefef"; L.rrect(x, 0, 0, 400, 90, 22); x.fill(); x.fillStyle = "#2d2d2d"; x.beginPath(); x.arc(36, 45, 20, 0, 7); x.fill(); text(x, "creator", 70, 36, "700 18px Inter", "#111"); text(x, "Sent. Check your DMs.", 70, 66, "500 22px Inter", "#111"); x.restore(); }
  } });

  def("sf-orbit", { draw(x, t, W, H) {
    bg(x, t, W, H); const items = []; const T = 1.1;
    for (let i = 0; i < 6; i++) { const a = (t / T) * Math.PI * 2 + i / 6 * Math.PI * 2; const ox = HX + Math.cos(a) * 200, oy = HY - 40 + Math.sin(a) * 60; items.push({ i, ox, oy, front: Math.sin(a) > 0, s: .55 + (Math.sin(a) + 1) * .15 }); }
    const draw = (it) => { const w = 150 * it.s, h = 266 * it.s; thumb(x, it.ox - w / 2, it.oy - h / 2, w, h, it.i, t, 12); };
    items.filter((i) => !i.front).forEach(draw); person(x, t, W, H); items.filter((i) => i.front).forEach(draw);
  } });

  def("sf-frame-break", { draw(x, t, W, H) {
    const k = E.out(seg(t, .3, 1)); if (k <= 0) { plate(x, t, W, H); return; }
    x.fillStyle = INK; x.fillRect(0, 0, W, H); const s = lerp(1, .7, k), fx = W / 2, fy = H / 2 + 60;
    x.save(); x.translate(fx, fy); x.scale(s, s); x.translate(-W / 2, -H / 2);
    x.fillStyle = CREAM; x.fillRect(-30, 540 - 30, W + 60, H - 540 + 60);
    x.save(); x.beginPath(); x.rect(0, 540, W, H - 540); x.clip(); x.drawImage(src("bg", t, W, H, { key: "fbb" }), 0, 0); x.restore();
    x.drawImage(src("person", t, W, H, { key: "fbp" }), 0, 0); x.restore();
  } });

  def("sf-ui-world", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = E.back(seg(t, .3, .7)); x.save(); x.translate(W / 2, 260); x.scale(k, k); x.translate(-W / 2, -260);
    x.shadowColor = "rgba(0,0,0,.3)"; x.shadowBlur = 30; x.fillStyle = "#F5EFE3"; L.rrect(x, 30, 100, 480, 300, 26); x.fill(); x.shadowBlur = 0;
    text(x, "Claude", 60, 160, "400 40px 'Instrument Serif'", "#3a2e24"); text(x, "Good morning. What are we making?", 60, 200, "500 20px Inter", "#6b5e50");
    x.fillStyle = "#fff"; L.rrect(x, 60, 240, 420, 120, 18); x.fill(); x.strokeStyle = "#e2d8c6"; x.stroke();
    const tk = seg(t, .9, 2.2); text(x, L.typed("A reel about my morning routine", tk) + (Math.floor(t * 4) % 2 ? "|" : ""), 80, 285, "500 21px Inter", "#222"); x.restore();
  } });

  def("sf-digital-zoom", { draw(x, t, W, H) {
    const k = E.out(seg(t, .5, .5 + 3 / 24)); const z = lerp(1, 2.1, k);
    x.save(); x.translate(HX, HY); x.scale(z, z); x.translate(-HX, -HY); plate(x, t, W, H); x.restore();
    x.strokeStyle = "#fff"; x.lineWidth = 4; const m = 40, l = 50; [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m, 1, -1], [W - m, H - m, -1, -1]].forEach(([a, b, sx, sy]) => { x.beginPath(); x.moveTo(a, b + sy * l); x.lineTo(a, b); x.lineTo(a + sx * l, b); x.stroke(); });
    if (Math.floor(t * 2) % 2 === 0) { x.fillStyle = "#ff2d2d"; x.beginPath(); x.arc(80, 90, 10, 0, 7); x.fill(); } text(x, "REC", 98, 98, "700 22px 'Space Mono'", "#fff");
    text(x, z.toFixed(1) + "×", W - 70, 98, "700 26px 'Space Mono'", "#fff", { align: "right" });
  } });

  def("sf-checklist", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = E.back(seg(t, .2, .55)); x.save(); x.translate(W / 2, 250); x.scale(k, k); x.translate(-W / 2, -250);
    x.shadowColor = "rgba(0,0,0,.25)"; x.shadowBlur = 24; x.fillStyle = "#fff"; L.rrect(x, 40, 120, 460, 260, 24); x.fill(); x.shadowBlur = 0;
    ["Film the idea", "Cut the dead air", "Post at 6 pm"].forEach((s, i) => { const on = t > .9 + i * .45; const y = 180 + i * 72; x.fillStyle = on ? "#22C55E" : "#fff"; x.strokeStyle = on ? "#22C55E" : "#ccc"; x.lineWidth = 3; x.beginPath(); x.arc(90, y, 20, 0, 7); x.fill(); x.stroke();
      if (on) { x.strokeStyle = "#fff"; x.lineWidth = 4; x.beginPath(); x.moveTo(80, y); x.lineTo(88, y + 8); x.lineTo(101, y - 8); x.stroke(); } text(x, s, 130, y + 9, "600 26px Inter", on ? "#111" : "#9a9a9a"); }); x.restore();
  } });

  def("sf-headline-wall", { draw(x, t, W, H) {
    bg(x, t, W, H); const heads = ["I quit my job", "5 tools I use", "Why it failed", "Day 100", "The real cost", "Start here"];
    heads.forEach((h, i) => { const k = E.back(seg(t, .3 + i * .08, .6 + i * .08)); if (k <= 0) return; const c = i % 2, r = Math.floor(i / 2); const X = 40 + c * 250 + (r % 2) * 20, Y = 60 + r * 150; x.save(); x.translate(X + 110, Y + 55); x.rotate((i % 3 - 1) * .06); x.scale(k, k);
      x.shadowColor = "rgba(0,0,0,.3)"; x.shadowBlur = 10; x.fillStyle = "#F5EEDC"; x.fillRect(-110, -55, 220, 110); x.shadowBlur = 0; x.fillStyle = "rgba(230,220,180,.8)"; x.fillRect(-30, -66, 60, 22);
      text(x, h, 0, 10, "400 30px 'Instrument Serif'", "#2a2420", { align: "center" }); x.restore(); });
    person(x, t, W, H);
  } });

  def("sf-zoom-through-cut", { draw(x, t, W, H) {
    const a = seg(t, .5, .9), b = seg(t, .9, 1.4); const LX = HX - 22, RX = HX + 22, EY = HY - 12;
    if (t < .9) { const z = lerp(1, 7, E.in(a)); x.save(); x.filter = `blur(${E.in(a) * 8}px)`; x.translate(LX, EY); x.scale(z, z); x.translate(-LX, -EY); plate(x, t, W, H); x.restore(); }
    else { const z = lerp(7, 1, E.out(b)); x.save(); x.filter = `blur(${(1 - E.out(b)) * 8}px)`; x.translate(RX, EY); x.scale(z, z); x.translate(-RX, -EY); plate(x, t + 1, W, H, { key: "zt2" }); x.restore(); }
    const fl = 1 - Math.abs(t - .9) / .08; if (fl > 0) { x.fillStyle = `rgba(255,255,255,${fl})`; x.fillRect(0, 0, W, H); }
  } });

  def("sf-spotlight", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = E.out(seg(t, .3, .7));
    const g = x.createRadialGradient(HX, HY, 70, HX, HY, 200); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, `rgba(0,0,0,${.78 * k})`); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const p = seg(t, .7, 1.4); x.strokeStyle = `rgba(255,230,170,${(1 - p) * .9 * k})`; x.lineWidth = 3; x.beginPath(); x.arc(HX, HY, 110 + p * 30, 0, 7); x.stroke(); x.strokeStyle = `rgba(255,230,170,${.6 * k})`; x.lineWidth = 1.5; x.beginPath(); x.arc(HX, HY, 110, 0, 7); x.stroke();
  } });

  def("sf-pull-back-reveal", { draw(x, t, W, H) {
    const k = E.io(seg(t, .4, 1.3)); x.fillStyle = "#1d1f24"; x.fillRect(0, 0, W, H);
    const ws = lerp(1.9, 1, k); x.save(); x.translate(W / 2, H / 2); x.scale(ws, ws); x.translate(-W / 2, -H / 2);
    x.fillStyle = "#2a2d34"; x.fillRect(10, 40, 520, 880); x.fillStyle = "#373b44"; x.fillRect(10, 40, 520, 36); ["#ff5f57", "#febc2e", "#28c840"].forEach((c, i) => { x.fillStyle = c; x.beginPath(); x.arc(32 + i * 18, 58, 6, 0, 7); x.fill(); }); text(x, "Edit — reel_final", 270, 64, "600 15px Inter", "#ccc", { align: "center" });
    for (let i = 0; i < 6; i++) x.drawImage(L.frAt("plate", i * 8), 24 + (i % 2) * 62, 96 + Math.floor(i / 2) * 104, 56, 96);
    x.fillStyle = "#16181c"; x.fillRect(10, 720, 520, 200); for (let i = 0; i < 10; i++) x.drawImage(L.frAt("plate", i * 4), 20 + i * 50, 740, 48, 60);
    x.fillStyle = "#3a7bd5"; for (let i = 0; i < 125; i++) { const a = (Math.abs(Math.sin(i * .45)) * .7 + .2) * 22; x.fillRect(20 + i * 4, 850 - a, 3, a * 2); } x.fillStyle = "#ff3b30"; x.fillRect(20 + ((t * .3) % 1) * 500, 730, 2, 180); x.restore();
    const vx = lerp(0, 160 * ws - (ws - 1) * W / 2 + 0, 1); const vs = lerp(1, .66, k); x.save(); x.translate(lerp(0, 150, k), lerp(0, 90, k)); x.scale(lerp(1, 340 / W, k), lerp(1, 600 / H, k)); plate(x, t, W, H); x.restore();
  } });

  def("sf-green-screen", { draw(x, t, W, H) {
    if (t < .6) { plate(x, t, W, H); return; } if (t < .6 + 3 / 24) { x.fillStyle = "#00d639"; x.fillRect(0, 0, W, H); return; }
    x.drawImage(src("city", t, W, H, { key: "gsc" }), 0, 0); person(x, t, W, H);
    x.fillStyle = "rgba(0,214,57,.9)"; L.rrect(x, 30, 40, 110, 40, 20); x.fill(); text(x, "keyed", 85, 67, "700 18px Inter", "#03210d", { align: "center" });
  } });

  def("sf-paper-cut", { draw(x, t, W, H) {
    x.fillStyle = "#F7D23E"; x.fillRect(0, 0, W, H); x.fillStyle = "rgba(200,140,0,.35)"; for (let y = 0; y < H; y += 10) for (let X = (y / 10) % 2 * 5; X < W; X += 10) { x.beginPath(); x.arc(X, y, 2, 0, 7); x.fill(); }
    x.save(); x.rotate(-.06); x.fillStyle = "#F4ECD8"; x.beginPath(); x.moveTo(20, 240); const r = rng(4); for (let X = 20; X < 560; X += 20) x.lineTo(X, 240 + (r() - .5) * 14); x.lineTo(560, 880); x.lineTo(20, 880); x.fill(); x.restore();
    x.fillStyle = "rgba(220,210,180,.85)"; x.fillRect(200, 210, 120, 34);
    const letters = "PAPER CUT"; const fonts = ["Anton", "Playfair Display", "Bungee", "Special Elite", "Archivo Black", "Rye"]; const cols = [["#e63946", "#fff"], ["#111", "#F4ECD8"], ["#1d3557", "#fff"], ["#fff", "#111"], ["#2a9d8f", "#fff"]];
    [...letters].forEach((ch, i) => { if (ch === " ") return; const k = E.back(seg(t, .2 + i * .07, .5 + i * .07)); if (k <= 0) return; const [bgc, fg] = cols[i % 5]; const X = 40 + i * 54, Y = 120 + (i % 2) * 18; x.save(); x.translate(X, Y - (1 - k) * 200); x.rotate((i % 3 - 1) * .12); x.fillStyle = bgc; x.fillRect(-4, -54, 52, 66); text(x, ch, 22, 0, `700 54px '${fonts[i % 6]}'`, fg, { align: "center" }); x.restore(); });
    const off = [[-6, 0], [6, 0], [0, -6], [0, 6], [-4, -4], [4, 4], [-4, 4], [4, -4]]; for (const [dx, dy] of off) x.drawImage(L.silhouette(t, W, H, "#fff", { k: "pcw" }), dx, dy);
    x.save(); x.shadowColor = "rgba(0,0,0,.35)"; x.shadowBlur = 12; x.shadowOffsetY = 6; person(x, t, W, H); x.restore();
  } });

  def("sf-doodle-boil", { draw(x, t, W, H) {
    plate(x, t, W, H); const j = Math.floor(t * 8) % 3; const r = rng(j + 1); const J = () => (r() - .5) * 4;
    x.strokeStyle = "#fff"; x.lineWidth = 6; x.lineCap = "round"; x.lineJoin = "round"; x.shadowColor = "rgba(0,0,0,.25)"; x.shadowBlur = 4;
    const draw = (k, fn) => { if (k <= 0) return; x.save(); x.globalAlpha = Math.min(1, k * 2); fn(); x.restore(); };
    draw(seg(t, .3, .7), () => { x.beginPath(); x.moveTo(190 + J(), 420 + J()); x.lineTo(200 + J(), 360 + J()); x.lineTo(225 + J(), 395 + J()); x.lineTo(252 + J(), 350 + J()); x.lineTo(280 + J(), 395 + J()); x.lineTo(305 + J(), 360 + J()); x.lineTo(315 + J(), 420 + J()); x.closePath(); x.stroke(); });
    draw(seg(t, .6, 1), () => { for (const [cx, cy] of [[110, 420], [400, 380]]) { x.beginPath(); x.moveTo(cx + J(), cy - 26 + J()); x.lineTo(cx + J(), cy + 26 + J()); x.moveTo(cx - 26 + J(), cy + J()); x.lineTo(cx + 26 + J(), cy + J()); x.stroke(); } });
    draw(seg(t, .9, 1.3), () => { x.beginPath(); for (let a = 0; a < 12; a += .3) x.lineTo(430 + Math.cos(a) * a * 3 + J(), 560 + Math.sin(a) * a * 3 + J()); x.stroke(); });
    draw(seg(t, 1.2, 1.6), () => { x.beginPath(); x.moveTo(60 + J(), 640 + J()); x.quadraticCurveTo(90, 560, 150 + J(), 540 + J()); x.moveTo(130 + J(), 530 + J()); x.lineTo(152, 540); x.lineTo(140 + J(), 562 + J()); x.stroke(); });
    draw(seg(t, 1.5, 1.9), () => { x.beginPath(); const cx = 430, cy = 300; x.moveTo(cx + J(), cy + 20 + J()); x.bezierCurveTo(cx - 40, cy - 10, cx - 20, cy - 40, cx, cy - 15); x.bezierCurveTo(cx + 20, cy - 40, cx + 40, cy - 10, cx + J(), cy + 20 + J()); x.stroke(); });
  } });

  def("sf-vertigo", { draw(x, t, W, H) {
    const k = E.io(seg(t, .3, 2.6)); const bs = lerp(1, 1.45, k), ps = lerp(1, .8, k);
    x.save(); x.translate(HX, HY); x.scale(bs, bs); x.translate(-HX, -HY); bg(x, t, W, H); x.restore();
    x.save(); x.translate(HX, H); x.scale(ps, ps); x.translate(-HX, -H); person(x, t, W, H); x.restore();
  } });

  def("sf-cover-story", { draw(x, t, W, H) {
    bg(x, t, W, H, { filter: "saturate(.8) brightness(1.05)" }); const k = E.out(seg(t, .2, .7));
    text(x, "ISSUE 04 · DECEMBER 2026 · $9", W / 2, 70, "600 15px Inter", "#fff", { align: "center", ls: 4, alpha: k });
    x.save(); x.globalAlpha = k; x.font = "900 196px 'Playfair Display'"; const s = (W - 30) / x.measureText("FOCUS").width; text(x, "FOCUS", W / 2, 270, `900 ${Math.floor(196 * s)}px 'Playfair Display'`, "#fff", { align: "center" }); x.restore();
    person(x, t, W, H);
    const k2 = E.out(seg(t, .7, 1.2)); text(x, "The 4-hour", 30, 640, "800 26px Inter", "#fff", { alpha: k2, shadow: ["rgba(0,0,0,.5)", 8] }); text(x, "content week", 30, 672, "800 26px Inter", "#FFD23F", { alpha: k2, shadow: ["rgba(0,0,0,.5)", 8] });
    text(x, "Why less", W - 30, 720, "800 26px Inter", "#fff", { align: "right", alpha: k2, shadow: ["rgba(0,0,0,.5)", 8] }); text(x, "posts win", W - 30, 752, "800 26px Inter", "#fff", { align: "right", alpha: k2, shadow: ["rgba(0,0,0,.5)", 8] });
    x.globalAlpha = k2; x.fillStyle = "#fff"; x.fillRect(W - 120, H - 110, 90, 70); x.fillStyle = "#111"; for (let i = 0; i < 26; i++) x.fillRect(W - 112 + i * 3, H - 102, (i * 7) % 3 + 1, 46); x.globalAlpha = 1;
  } });

  def("sf-glass-type", { draw(x, t, W, H) {
    bg(x, t, W, H); const k = E.out(seg(t, .4, 1));
    x.save(); x.filter = `blur(${(1 - k) * 12}px)`; x.font = "400 170px Anton"; x.textAlign = "center"; x.shadowColor = "rgba(90,170,255,.9)"; x.shadowBlur = 30 * k; x.fillStyle = `rgba(255,255,255,${.16 * k})`; x.fillText("CLARITY", W / 2, 440);
    x.shadowBlur = 8; x.lineWidth = 2.5; x.strokeStyle = `rgba(230,245,255,${k})`; x.strokeText("CLARITY", W / 2, 440); x.restore();
    person(x, t, W, H);
  } });

  def("sf-rewind", { draw(x, t, W, H) {
    if (t < .6 || t > 2.4) { plate(x, t > 2.4 ? t - 1.8 : t, W, H); return; }
    const rt = Math.max(0, .6 - (t - .6) * 2) + 3; x.drawImage(src("plate", rt, W, H, { key: "rwp", filter: "saturate(.7) contrast(1.1)" }), (L.noise2(Math.floor(t * 24), 1) - .5) * 8, 0);
    L.scanlines(x, W, H, .3, 4); L.grain(x, W, H, .25, t * 24, { mono: false }); const ty = (t * 600) % H; x.fillStyle = "rgba(255,255,255,.18)"; x.fillRect(0, ty, W, 14);
    if (Math.floor(t * 4) % 2 === 0) text(x, "◀◀ REW", 34, 80, "400 54px VT323", "#fff", { shadow: ["#000", 3] });
    const s = Math.max(0, 12 - (t - .6) * 6); text(x, "00:00:" + String(Math.floor(s)).padStart(2, "0") + ":" + String(Math.floor((s % 1) * 30)).padStart(2, "0"), 34, H - 60, "400 44px VT323", "#fff", { shadow: ["#000", 3] });
  } });

  def("sf-light-leak", { draw(x, t, W, H) {
    plate(x, t, W, H); const k = seg(t, .3, 2.6); const a = Math.sin(k * Math.PI);
    x.save(); x.globalCompositeOperation = "screen";
    const g1 = x.createRadialGradient(lerp(-200, W + 200, k), 300, 10, lerp(-200, W + 200, k), 300, 420); g1.addColorStop(0, `rgba(255,140,40,${.85 * a})`); g1.addColorStop(1, "rgba(255,140,40,0)"); x.fillStyle = g1; x.fillRect(0, 0, W, H);
    const g2 = x.createRadialGradient(lerp(W + 100, -100, k), 700, 10, lerp(W + 100, -100, k), 700, 360); g2.addColorStop(0, `rgba(255,80,150,${.7 * a})`); g2.addColorStop(1, "rgba(255,80,150,0)"); x.fillStyle = g2; x.fillRect(0, 0, W, H); x.restore();
  } });

  // ---------- Remotion transitions: shot A (presenter) -> shot B (city) ----------
  const TA = 1.2, TB = 2.0; // transition window
  const A = (x, t, W, H) => plate(x, t, W, H), B = (x, t, W, H) => x.drawImage(src("city", t, W, H, { key: "trB" }), 0, 0);
  const trans = (k, fn) => def(k, { draw(x, t, W, H) { const p = E.io(seg(t, TA, TB)); if (p <= 0) return A(x, t, W, H); if (p >= 1) return B(x, t, W, H); fn(x, t, W, H, p); } });
  trans("sf-transition-checkerboard", (x, t, W, H, p) => { A(x, t, W, H); const n = 6, cs = W / n; x.save(); x.beginPath(); for (let r = 0; r < Math.ceil(H / cs); r++) for (let c = 0; c < n; c++) { const d = ((r + c) % 2) * .35 + (r / 12) * .3; const k = clamp((p - d) / .35); if (k > 0) x.rect(c * cs + cs / 2 * (1 - k), r * cs + cs / 2 * (1 - k), cs * k, cs * k); } x.clip(); B(x, t, W, H); x.restore(); });
  trans("sf-transition-clock-wipe", (x, t, W, H, p) => { A(x, t, W, H); x.save(); x.beginPath(); x.moveTo(W / 2, H / 2); x.arc(W / 2, H / 2, H, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); x.closePath(); x.clip(); B(x, t, W, H); x.restore(); });
  trans("sf-transition-glitch", (x, t, W, H, p) => { const r = rng(Math.floor(t * 24)); (p < .5 ? A : B)(x, t, W, H); const img = x.getImageData(0, 0, W, H); for (let i = 0; i < 14; i++) { const y = r() * H | 0, h = 8 + r() * 40 | 0, dx = (r() - .5) * 120 | 0; x.putImageData(img, dx, 0, 0, y, W, h); }
    x.save(); x.globalCompositeOperation = "screen"; x.globalAlpha = .5; x.fillStyle = "#ff0040"; x.fillRect(r() * W, r() * H, 200, 6); x.fillStyle = "#00e5ff"; x.fillRect(r() * W, r() * H, 260, 4); x.restore(); });
  trans("sf-transition-light-leak", (x, t, W, H, p) => { A(x, t, W, H); x.save(); x.globalAlpha = clamp((p - .35) / .3); B(x, t, W, H); x.restore(); const a = Math.sin(p * Math.PI); x.save(); x.globalCompositeOperation = "screen"; const g = x.createRadialGradient(W * p, H * .4, 10, W * p, H * .4, 600); g.addColorStop(0, `rgba(255,200,120,${a})`); g.addColorStop(.5, `rgba(255,110,60,${a * .6})`); g.addColorStop(1, "rgba(255,80,40,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore(); });
  trans("sf-transition-pixelate", (x, t, W, H, p) => { const [c, cx] = L.sc("pix", W, H); const ctx2 = cx; (p < .5 ? A : B)(ctx2, t, W, H); const q = Math.max(1, Math.round((1 - Math.abs(p - .5) * 2) * 48)); const [s, sx] = L.sc("pix2", Math.ceil(W / q), Math.ceil(H / q)); sx.drawImage(c, 0, 0, s.width, s.height); x.imageSmoothingEnabled = false; x.drawImage(s, 0, 0, W, H); x.imageSmoothingEnabled = true; });
  trans("sf-transition-rgb-split", (x, t, W, H, p) => { const d = Math.sin(p * Math.PI) * 40; const [c, cx] = L.sc("rgb", W, H); (p < .5 ? A : B)(cx, t, W, H); x.fillStyle = "#000"; x.fillRect(0, 0, W, H); x.save(); x.globalCompositeOperation = "lighter";
    for (const [dx, col] of [[-d, "#f00"], [0, "#0f0"], [d, "#00f"]]) { const [o, ox] = L.sc("rgbc" + col, W, H); ox.clearRect(0, 0, W, H); ox.drawImage(c, 0, 0); ox.globalCompositeOperation = "multiply"; ox.fillStyle = col; ox.fillRect(0, 0, W, H); x.drawImage(o, dx, 0); } x.restore(); });
  trans("sf-transition-zoom-blur", (x, t, W, H, p) => { const s = p < .5 ? 1 + p * 2.4 : 1 + (1 - p) * 2.4; x.save(); x.translate(W / 2, H / 2); x.scale(s, s); x.translate(-W / 2, -H / 2); x.filter = `blur(${Math.sin(p * Math.PI) * 18}px)`; (p < .5 ? A : B)(x, t, W, H); x.restore(); });

  const STILL = { "sf-real-feed": 1.3, "sf-zoom-through-cut": .8, "sf-rewind": 1.5, "sf-phone-frame": 1.5, "sf-light-leak": 1.45, "sf-grade-slider": 1.0, "sf-comment-drop": 2.6, "sf-eyedropper": 2.3 };
  for (const k of Object.keys(LOOKS)) if (k.startsWith("sf-transition-")) LOOKS[k].still = 1.6;
  for (const [k, v] of Object.entries(STILL)) LOOKS[k].still = v;
})();
