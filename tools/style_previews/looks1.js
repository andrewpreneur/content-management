// Film looks 01-05: edit & documentary, painting, sketch & board, traditional crafts, print.
(() => {
  const { src, text, E, seg, clamp, lerp, rng, hex } = L;
  const def = (k, o) => (LOOKS[k] = { orient: "h", ...o });
  const t12 = (t) => Math.floor(t * 12) / 12; // boil at 12 fps

  // ---------- 01 edit & documentary ----------
  def("newsreel", { draw(x, t, W, H) {
    const r = rng(Math.floor(t * 24) + 5);
    const f = src("plate", t, W, H, { filter: `grayscale(1) contrast(1.45) brightness(${0.95 + r() * 0.12}) sepia(.15)` });
    x.fillStyle = "#000"; x.fillRect(0, 0, W, H);
    // 4:3 gate with rounded corners
    const gw = H * 4 / 3, gx = (W - gw) / 2 + (r() - .5) * 2;
    x.save(); L.rrect(x, gx, 4, gw, H - 8, 18); x.clip(); x.drawImage(f, gx - (W - gw) / 2, (r() - .5) * 2);
    L.grain(x, W, H, .45, t * 24);
    for (let k = 0; k < 3; k++) { if (r() < .5) { x.fillStyle = `rgba(255,255,255,${.25 + r() * .3})`; x.fillRect(gx + r() * gw, 0, 1, H); } }
    L.vignette(x, W, H, .75, "0,0,0", .35);
    // title card band
    const k = E.out(seg(t, .4, .9));
    x.fillStyle = `rgba(239,231,214,${.92 * k})`; x.fillRect(gx + 30, H - 92, gw - 60, 62);
    x.strokeStyle = `rgba(23,20,15,${k})`; x.lineWidth = 2; x.strokeRect(gx + 36, H - 86, gw - 72, 50);
    text(x, "CITY RETURNS TO WORK", W / 2, H - 53, "900 24px 'Playfair Display'", `rgba(23,20,15,${k})`, { align: "center", ls: 2 });
    x.restore();
    text(x, "★ THE DAILY NEWSREEL ★", W / 2, 30, "700 13px 'Playfair Display'", "rgba(240,230,210,.85)", { align: "center", ls: 4 });
  } });

  def("news-package", { draw(x, t, W, H) {
    x.drawImage(src("plate", t, W, H), 0, 0);
    const k = E.out(seg(t, .3, .8));
    // lower third
    x.fillStyle = "#121417"; x.fillRect(lerp(-360, 28, k), H - 104, 330, 44);
    x.fillStyle = "#F2CF1D"; x.fillRect(lerp(-360, 28, k), H - 104, 8, 44);
    text(x, "MARCUS COLE", lerp(-340, 48, k), H - 76, "800 20px Inter", "#fff", { ls: 1 });
    x.fillStyle = "#F2CF1D"; x.fillRect(lerp(-360, 28, E.out(seg(t, .45, .95))), H - 60, 250, 22);
    text(x, "CITY DESK · REPORTING LIVE", lerp(-350, 38, E.out(seg(t, .45, .95))), H - 44, "700 12px Inter", "#121417", { ls: 1 });
    // ticker
    x.fillStyle = "#1B1E23"; x.fillRect(0, H - 28, W, 28); x.fillStyle = "#F2CF1D"; x.fillRect(0, H - 28, 86, 28);
    text(x, "BREAKING", 10, H - 9, "900 13px Inter", "#121417");
    x.save(); x.beginPath(); x.rect(90, H - 28, W, 28); x.clip();
    text(x, "OFFICE TRAFFIC UP 18% THIS QUARTER  •  NEW TRANSIT LINE OPENS MONDAY  •  MARKETS STEADY AT THE OPEN  •", 100 + W - t * 120, H - 9, "600 13px Inter", "#fff");
    x.restore();
    // bug + live
    x.fillStyle = "rgba(18,20,23,.85)"; x.fillRect(W - 112, 16, 96, 30); text(x, "NEWS 24", W - 64, 37, "900 15px Inter", "#F2CF1D", { align: "center", ls: 1 });
    if (Math.floor(t * 2) % 2 === 0 || t < .3) { x.fillStyle = "#E5322D"; x.fillRect(16, 16, 52, 22); text(x, "LIVE", 42, 32, "900 12px Inter", "#fff", { align: "center" }); }
  } });

  def("caption-news", { orient: "v", draw(x, t, W, H) {
    x.drawImage(src("plate", t, W, H), 0, 0);
    x.fillStyle = "rgba(14,14,12,.0)";
    // top headline block
    x.fillStyle = "#0E0E0C"; x.fillRect(0, 0, W, 150);
    text(x, "NEWS · TODAY", 30, 48, "800 18px Inter", "#FFC21A", { ls: 3 });
    const words = ["Offices", "are", "filling", "up", "again"];
    const lines = [["Offices", "are"], ["filling", "up"], ["again."]];
    // caption block in the middle
    let y = 250; let n = 0;
    lines.forEach((ln) => { let xx = 30; ln.forEach((w) => { n++; const on = t > .25 + n * .32; if (!on) return; x.font = "900 54px Inter"; const tw = x.measureText(w + " ").width; const hl = w === "filling" || w === "up";
      if (hl) { x.fillStyle = "#FFC21A"; x.fillRect(xx - 6, y - 50, x.measureText(w).width + 12, 62); }
      text(x, w, xx, y, "900 54px Inter", hl ? "#0E0E0C" : "#F7F5EF", { shadow: hl ? null : ["rgba(0,0,0,.7)", 10] }); xx += tw; }); y += 66; });
    text(x, "Source: City transit report, Q3", 30, 104, "500 16px Inter", "#bdbab0");
  } });

  def("kino-montage", { draw(x, t, W, H) {
    const tt = t12(t); x.fillStyle = "#EDE4D0"; x.fillRect(0, 0, W, H);
    // red diagonal wedge
    x.save(); x.fillStyle = "#D52B1E"; x.beginPath(); x.moveTo(W * .48, 0); x.lineTo(W, 0); x.lineTo(W, H * .55); x.closePath(); x.fill(); x.restore();
    // photo printed in ink: threshold of city (left), person (right) cut by beat
    const beat = Math.floor(t / .5) % 2;
    const f = src(beat ? "plate" : "city", tt, 360, 360, { filter: "grayscale(1) contrast(1.5) brightness(1.35)" });
    const ink = L.mapPx(f, (d, i, X, Y) => { const v = L.lum(d, i); const th = 120 + ((X * 7 + Y * 13) % 9) * 6; const on = v < th; d[i] = on ? 20 : 237; d[i + 1] = on ? 18 : 228; d[i + 2] = on ? 16 : 208; });
    x.save(); x.translate(26, 34); x.rotate(-.06); x.drawImage(ink, 0, 0, 280, 280); x.restore();
    const k = E.back(seg(t, .2, .55));
    x.save(); x.translate(350, 300); x.rotate(-.32); x.scale(k, k);
    text(x, "WORK!", 0, 0, "900 96px Anton", "#141210"); x.restore();
    text(x, "DAY ONE", 470, 50, "700 22px Oswald", "#EDE4D0", { ls: 3 });
    x.fillStyle = "#141210"; x.fillRect(350, 320, 270, 8);
    L.grain(x, W, H, .25, t * 12, { mode: "multiply" });
  } });

  def("countdown", { draw(x, t, W, H) {
    x.fillStyle = "#06080A"; x.fillRect(0, 0, W, H);
    const pw = W / 2 - 6;
    x.drawImage(src("plate", t, pw, H - 70, { key: "cdl" }), 0, 0);
    x.drawImage(src("city", t, pw, H - 70, { key: "cdr" }), W / 2 + 6, 0);
    text(x, "NEW YORK · 08:59", 14, 26, "700 13px 'Space Mono'", "#F2F5F7");
    text(x, "LONDON · 13:59", W / 2 + 20, 26, "700 13px 'Space Mono'", "#F2F5F7");
    x.fillStyle = "#0B0E11"; x.fillRect(0, H - 70, W, 70);
    const s = Math.max(0, 5 - t * 1.3); const sec = Math.floor(s), cs = Math.floor((s - sec) * 100);
    text(x, `00:00:0${sec}.${String(cs).padStart(2, "0")}`, W / 2, H - 22, "700 40px 'Space Mono'", sec <= 2 ? "#FF4B3E" : "#F2F5F7", { align: "center" });
    text(x, "UNTIL LAUNCH", W / 2, H - 56, "600 11px Inter", "#7C878D", { align: "center", ls: 4 });
    x.fillStyle = "#FF4B3E"; x.fillRect(0, H - 72, W * (1 - s / 5), 3);
  } });

  def("telestrator", { draw(x, t, W, H) {
    const frozen = t > 1.2; const ft = frozen ? 1.2 : t;
    x.drawImage(src("bg", ft, W, H, { filter: frozen ? "saturate(.6) brightness(.9)" : "none" }), 0, 0);
    if (frozen) { text(x, "❚❚ FREEZE", W - 20, 34, "800 16px Inter", "#fff", { align: "right", shadow: ["#000", 6] }); }
    x.lineCap = "round";
    const k1 = seg(t, 1.3, 1.8), k2 = seg(t, 1.8, 2.5), k3 = seg(t, 2.4, 3.0);
    x.strokeStyle = "#FFD400"; x.lineWidth = 4;
    [[180, 300], [430, 280]].forEach(([cx, cy], i) => { const k = i ? seg(t, 1.5, 2) : k1; if (k <= 0) return; x.beginPath(); x.ellipse(cx, cy, 34, 11, 0, 0, Math.PI * 2 * k); x.stroke(); });
    if (k2 > 0) { x.strokeStyle = "#3FD8FF"; x.setLineDash([10, 8]); x.beginPath(); x.moveTo(180, 300); const ex = lerp(180, 430, k2), ey = lerp(300, 280, k2) - Math.sin(k2 * Math.PI) * 70; x.quadraticCurveTo(300, 200, ex, ey); x.stroke(); x.setLineDash([]); }
    if (k3 > 0) { x.strokeStyle = "#FF3B30"; x.lineWidth = 5; x.beginPath(); x.moveTo(560, 120); x.lineTo(lerp(560, 470, k3), lerp(120, 240, k3)); x.stroke(); }
    x.fillStyle = "#0C1411"; x.fillRect(16, 16, 150, 28); x.fillStyle = "#FFD400"; x.fillRect(16, 16, 6, 28);
    text(x, "ANALYSIS · REPLAY", 30, 35, "800 13px Inter", "#fff");
  } });

  def("city-symphony", { draw(x, t, W, H) {
    // time-lapse: average several frames for light trails, cuts get denser
    const cutLen = t < 1.5 ? .75 : t < 2.6 ? .4 : .2; const which = Math.floor(t / cutLen) % 2;
    const base = which ? "city" : "bg";
    x.globalAlpha = 1; x.drawImage(src(base, t * 3, W, H, { key: "cs0", speed: 1 }), 0, 0);
    for (let k = 1; k < 5; k++) { x.globalAlpha = .35; x.drawImage(src(base, t * 3 + k / 12, W, H, { key: "cs" + k }), 0, 0); }
    x.globalAlpha = 1;
    x.fillStyle = "rgba(217,119,47,.12)"; x.globalCompositeOperation = "soft-light"; x.fillRect(0, 0, W, H); x.globalCompositeOperation = "source-over";
    L.vignette(x, W, H, .45);
    text(x, "I.", 28, H - 52, "400 22px 'Instrument Serif'", "#EDE8DF");
    text(x, "MORNING", 28, H - 28, "600 12px Inter", "#EDE8DF", { ls: 8 });
    // beat ticks
    for (let i = 0; i < 16; i++) { x.fillStyle = i <= (t / 3.5) * 16 ? "#D9772F" : "rgba(237,232,223,.3)"; x.fillRect(W - 28 - i * 10, H - 30, 6, 6); }
  } });

  def("visual-investigation", { draw(x, t, W, H) {
    x.fillStyle = "#0B0C0E"; x.fillRect(0, 0, W, H);
    const clock = 14 * 3600 + 2 * 60 + 31 + t;
    const ts = (v) => { const h = Math.floor(v / 3600), m = Math.floor(v / 60) % 60, s = (v % 60).toFixed(1); return `${h}:${String(m).padStart(2, "0")}:${s.padStart(4, "0")}`; };
    // panel A: footage
    x.fillStyle = "#141619"; x.fillRect(16, 40, 360, 210); x.drawImage(src("bg", t, 352, 198, { key: "via" }), 20, 44);
    x.strokeStyle = "#FF5A1F"; x.lineWidth = 2; x.strokeRect(200 + Math.sin(t) * 6, 120, 60, 80);
    text(x, "CAM 03  " + ts(clock), 24, 62, "700 11px 'Space Mono'", "#ECEAE4");
    // panel B: map
    x.fillStyle = "#141619"; x.fillRect(388, 40, 236, 150); x.strokeStyle = "#2E3238"; x.lineWidth = 1;
    for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(388 + i * 20, 40); x.lineTo(388 + i * 20 + 30, 190); x.stroke(); x.beginPath(); x.moveTo(388, 40 + i * 13); x.lineTo(624, 52 + i * 13); x.stroke(); }
    const px = 470 + t * 20, py = 120 - t * 8; x.fillStyle = "#FF5A1F"; x.beginPath(); x.arc(px, py, 5, 0, 7); x.fill(); x.strokeStyle = "rgba(255,90,31,.5)"; x.beginPath(); x.arc(px, py, 10 + (t * 20) % 14, 0, 7); x.stroke();
    text(x, "MAP · 40.7128 N", 396, 58, "700 10px 'Space Mono'", "#ECEAE4");
    // panel C: audio
    x.fillStyle = "#141619"; x.fillRect(388, 200, 236, 50); x.strokeStyle = "#ECEAE4"; x.beginPath();
    for (let i = 0; i < 230; i++) { const a = Math.abs(Math.sin(i * .37) * Math.sin(i * .11 + 2)) * 18 * (L.noise2(i, 3) + .3); x.moveTo(392 + i, 225 - a); x.lineTo(392 + i, 225 + a); } x.stroke();
    // shared clock line
    x.fillStyle = "#141619"; x.fillRect(16, 262, 608, 82);
    text(x, "SHARED CLOCK", 26, 282, "700 10px 'Space Mono'", "#7a7f87", { ls: 2 });
    for (let i = 0; i < 4; i++) { x.fillStyle = ["#ECEAE4", "#FF5A1F", "#8a9099", "#ECEAE4"][i]; x.fillRect(110 + i * 120, 296 + (i % 2) * 18, 90 + i * 10, 10); }
    const ph = 26 + (t / 3.5) * 590; x.fillStyle = "#FF5A1F"; x.fillRect(ph, 270, 2, 70);
    text(x, ts(clock), W - 24, 30, "700 14px 'Space Mono'", "#ECEAE4", { align: "right" });
    text(x, "THE 14:02 INCIDENT", 16, 30, "800 14px Inter", "#ECEAE4", { ls: 2 });
  } });

  // ---------- 02 painting ----------
  function hatch(ctx, c, W, H, opt) { // hatching strokes following darkness, coloured by source
    const d = L.data(c).data; const r = rng(opt.seed || 1); ctx.lineCap = "round";
    for (let n = 0; n < opt.count; n++) { const X = r() * W, Y = r() * H; const i = ((Y | 0) * W + (X | 0)) * 4; const v = L.lum(d, i) / 255;
      if (r() < v * (opt.skip ?? .9)) continue;
      const a = opt.angle + (r() - .5) * .3, l = opt.len * (.6 + r() * .6);
      ctx.strokeStyle = opt.color ? opt.color : `rgba(${d[i]},${d[i + 1]},${d[i + 2]},${opt.alpha ?? .7})`; ctx.lineWidth = opt.width;
      ctx.beginPath(); ctx.moveTo(X - Math.cos(a) * l / 2, Y - Math.sin(a) * l / 2); ctx.lineTo(X + Math.cos(a) * l / 2, Y + Math.sin(a) * l / 2); ctx.stroke(); }
  }
  def("colored-pencil", { draw(x, t, W, H) {
    const tt = t12(t); L.paper(x, W, H, "#F8F4EA", { amt: .25 });
    const f = src("plate", tt, W, H, { filter: "saturate(2.2) contrast(1.2)" });
    x.save(); x.globalAlpha = .28; x.globalCompositeOperation = "multiply"; x.drawImage(L.posterize(f, 4), 0, 0); x.restore();
    hatch(x, f, W, H, { count: 12000, angle: -.9, len: 10, width: 1.4, seed: Math.floor(tt * 12) % 3 + 1, alpha: .75, skip: .7 });
    hatch(x, f, W, H, { count: 5000, angle: .7, len: 9, width: 1, seed: Math.floor(tt * 12) % 3 + 7, alpha: .45, skip: 1.3 });
    x.drawImage(L.edgeLayer(f, "#33241C", { th: .35, soft: .3, alpha: .75 }), 0, 0);
    // label with leader line (textbook)
    const k = E.out(seg(t, .8, 1.6)); x.strokeStyle = "#33241C"; x.lineWidth = 1; x.beginPath(); x.moveTo(470, 150); x.lineTo(lerp(470, 560, k), 92); x.stroke();
    text(x, "fig. 2  the speaker", 520, 84, "italic 600 16px Fraunces", "#382B24", { alpha: k });
  } });

  def("crayon-book", { draw(x, t, W, H) {
    const tt = t12(t); L.paper(x, W, H, "#F4EFE3", { amt: .3 });
    const f = src("plate", tt, W, H, { filter: "saturate(1.8) contrast(1.2)" });
    const p = L.posterize(f, 4);
    // wax: zig-zag strokes coloured from the posterized frame, paper tooth showing
    const r = rng(Math.floor(tt * 12) % 4 + 2); const d = L.data(p).data; x.lineWidth = 3.2; x.lineCap = "round";
    for (let n = 0; n < 7000; n++) { const X = r() * W, Y = r() * H; const i = ((Y | 0) * W + (X | 0)) * 4; if (d[i] + d[i + 1] + d[i + 2] > 690) continue;
      x.strokeStyle = `rgba(${d[i]},${d[i + 1]},${d[i + 2]},.55)`; x.beginPath(); x.moveTo(X - 5, Y + 4); x.lineTo(X, Y - 4); x.lineTo(X + 5, Y + 4); x.stroke(); }
    L.grain(x, W, H, .35, 3, { mode: "screen" });
    x.drawImage(L.edgeLayer(f, "#2b2522", { th: .3, soft: .2, rand: true, seed: Math.floor(tt * 12), break: .35 }), 0, 0);
    // watercolour wash sweeping in from the left
    const k = E.io(seg(t, .6, 2.6)); x.save(); x.globalCompositeOperation = "multiply"; const g = x.createLinearGradient(0, 0, W * k + 60, 0); g.addColorStop(0, "rgba(120,170,210,.45)"); g.addColorStop(.9, "rgba(120,170,210,.35)"); g.addColorStop(1, "rgba(120,170,210,0)");
    x.fillStyle = g; x.fillRect(0, 0, W * k + 60, 70); x.restore();
    text(x, "Once, in a busy city...", 24, 46, "700 26px 'Patrick Hand'", "#3a2e2a", { alpha: E.out(seg(t, 1.2, 2)) });
  } });

  def("impasto", { draw(x, t, W, H) {
    const tt = Math.floor(t * 6) / 6; const f = src("plate", tt, W, H, { filter: "saturate(1.5) contrast(1.25)" });
    const d = L.data(f).data; const r = rng(Math.floor(tt * 6) + 1);
    x.save(); x.filter = "blur(4px)"; x.drawImage(L.posterize(f, 5), 0, 0); x.restore();
    for (let n = 0; n < 7000; n++) { const X = r() * W, Y = r() * H; const i = ((Y | 0) * W + (X | 0)) * 4;
      const q = (v) => Math.round(v / 36) * 36;
      const c = `rgb(${q(d[i])},${q(d[i + 1])},${q(d[i + 2])})`; const a = r() * Math.PI, w = 5 + r() * 9, h = 3 + r() * 4;
      x.save(); x.translate(X, Y); x.rotate(a); x.fillStyle = c; x.fillRect(-w / 2, -h / 2, w, h);
      x.fillStyle = "rgba(255,245,220,.35)"; x.fillRect(-w / 2, -h / 2, w, 1.2); x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(-w / 2, h / 2 - 1.2, w, 1.2); x.restore(); }
    // raking light across the ridges
    const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, "rgba(255,230,180,.18)"); g.addColorStop(1, "rgba(0,0,0,.25)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
  } });

  def("urban-sketch", { draw(x, t, W, H) {
    const tt = t12(t); L.paper(x, W, H, "#F3ECDD", { amt: .3 });
    const f = src("plate", tt, W, H);
    // loose watercolour blobs offset from the lines
    const b = src("plate", tt, 80, 45, { key: "usb", filter: "saturate(1.3)" }); x.save(); x.globalAlpha = .45; x.globalCompositeOperation = "multiply"; x.filter = "blur(5px) brightness(1.5) saturate(1.4)"; x.drawImage(L.posterize(b, 3), 8, 6, W, H); x.restore();
    x.drawImage(L.edgeLayer(f, "#4A3220", { th: .22, soft: .2, rand: true, seed: Math.floor(tt * 12) % 3, break: .25 }), (L.noise2(tt, 1) - .5) * 2, 0);
    text(x, "Corner office, 9:40 a.m.", W - 24, H - 22, "500 22px Caveat", "#4A3220", { align: "right" });
    text(x, "sketched on site", W - 24, H - 48, "500 16px Caveat", "#7FA04A", { align: "right" });
  } });

  def("watercolor", { draw(x, t, W, H) {
    L.paper(x, W, H, "#F3E2C8", { amt: .22 });
    const k = E.io(seg(t, .1, 2.4));
    const light = (c, a) => L.mapPx(c, (d, i) => { d[i] = 243 - (243 - d[i]) * a; d[i + 1] = 226 - (226 - d[i + 1]) * a; d[i + 2] = 200 - (200 - d[i + 2]) * a; });
    const [m, mx] = L.sc("wcm", W, H); mx.clearRect(0, 0, W, H);
    mx.filter = "blur(10px)"; mx.drawImage(light(L.posterize(src("bg", 0, 64, 36, { key: "wcb", filter: "saturate(1.6)" }), 3), .38), 0, 0, W, H);
    mx.filter = "blur(1.5px)"; const pc = light(L.posterize(src("plate", t12(t), W, H, { key: "wcp", filter: "saturate(1.7) contrast(1.15)" }), 4), .75);
    mx.drawImage(L.masked(pc, src("person", t12(t), W, H, { key: "wcpm" }), W, H, "wc"), 0, 0); mx.filter = "none";
    mx.globalCompositeOperation = "destination-in"; const g = mx.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#000"); g.addColorStop(clamp(k), "#000"); g.addColorStop(clamp(k + .12), "rgba(0,0,0,0)"); mx.fillStyle = g; mx.fillRect(0, 0, W, H);
    x.save(); x.globalCompositeOperation = "multiply"; x.drawImage(m, 0, 0); x.restore();
    x.drawImage(L.masked(L.edgeLayer(src("plate", t12(t), W, H, { key: "wce" }), "#5F7486", { th: .3, soft: .3, alpha: .7 * k }), src("person", t12(t), W, H, { key: "wcpm" }), W, H, "wce"), 0, 0);
    text(x, "day 12 —", 36, 60, "700 30px Caveat", "#C8442A", { alpha: E.out(seg(t, 1, 1.8)) });
    text(x, "morning light, coffee,", 36, 92, "500 22px Caveat", "#5F7486", { alpha: E.out(seg(t, 1.4, 2.2)) });
    text(x, "one good idea", 36, 118, "500 22px Caveat", "#5F7486", { alpha: E.out(seg(t, 1.6, 2.4)) });
  } });

  // ---------- 03 sketch & board ----------
  function writeOn(x, s, X, Y, font, color, k, o = {}) { text(x, L.typed(s, k), X, Y, font, color, o); }
  def("chalkboard", { draw(x, t, W, H) {
    const g = x.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, W * .7); g.addColorStop(0, "#2f4136"); g.addColorStop(1, "#1a241e"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    L.grain(x, W, H, .18, 1, { mode: "screen" });
    x.save(); x.globalAlpha = .08; x.fillStyle = "#fff"; x.beginPath(); x.ellipse(200, 120, 160, 40, -.2, 0, 7); x.fill(); x.restore(); // old smudge
    const f = src("plate", t12(t), 300, 360, { key: "chk", dx: 0 });
    const e = L.edgeLayer(f, "#F4F1E8", { th: .25, soft: .2, rand: true, seed: Math.floor(t * 12), break: .3 });
    x.drawImage(e, W - 310, 0);
    writeOn(x, "Speed = distance", 30, 90, "400 34px 'Patrick Hand'", "#F4F1E8", seg(t, .2, 1.6));
    writeOn(x, "÷ time", 120, 140, "400 34px 'Patrick Hand'", "#F4F1E8", seg(t, 1.6, 2.2));
    const k = seg(t, 2.3, 2.9); x.strokeStyle = "#F7D66B"; x.lineWidth = 3; x.lineCap = "round"; x.beginPath(); x.moveTo(30, 160); x.lineTo(30 + 240 * k, 156 + 4 * k); x.stroke();
    x.fillStyle = "#6b4f33"; x.fillRect(0, H - 14, W, 14); x.fillStyle = "#e9e6dc"; x.fillRect(60, H - 18, 40, 6);
  } });

  def("marker-paper", { draw(x, t, W, H) {
    x.fillStyle = "#FAF9F5"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#FAF9F5", { amt: .1 });
    const f = src("plate", t12(t), 320, 360, { key: "mkp" });
    x.drawImage(L.edgeLayer(f, "#1B1C20", { th: .3, soft: .15 }), 0, 0);
    x.lineCap = "round"; x.lineJoin = "round";
    const k1 = seg(t, .4, 1.2); x.strokeStyle = "#2456D6"; x.lineWidth = 4; x.beginPath(); x.moveTo(330, 120); x.lineTo(330 + 60 * k1, 120); x.stroke();
    writeOn(x, "know: 3 hrs/day", 400, 128, "400 26px 'Permanent Marker'", "#2456D6", seg(t, .6, 1.5));
    writeOn(x, "know: 5 days", 400, 170, "400 26px 'Permanent Marker'", "#2456D6", seg(t, 1.3, 2));
    const k2 = seg(t, 2.1, 2.8); x.strokeStyle = "#E23B2E"; x.lineWidth = 4; x.beginPath(); x.ellipse(470, 248, 90, 34, -.05, -1, -1 + Math.PI * 2 * k2); x.stroke();
    writeOn(x, "want: ? hrs", 410, 258, "400 28px 'Permanent Marker'", "#E23B2E", seg(t, 2, 2.6));
  } });

  def("one-line", { draw(x, t, W, H) {
    x.fillStyle = "#F4EFE4"; x.fillRect(0, 0, W, H);
    // a single continuous contour: trace person alpha outline as one path, revealed over time
    const p = src("person", .4, W, H, { key: "olp" }); const a = L.alphaOf(p);
    if (!LOOKS["one-line"]._pts) { const pts = []; for (let y = 10; y < H; y += 3) { let l = -1, r = -1; for (let X = 0; X < W; X++) if (a[y * W + X] > .5) { if (l < 0) l = X; r = X; } if (l >= 0) pts.push([l, r, y]); }
      const left = pts.map(([l, , y]) => [l, y]), right = pts.map(([, r, y]) => [r, y]).reverse(); LOOKS["one-line"]._pts = left.concat(right); }
    const P = LOOKS["one-line"]._pts; const k = E.io(seg(t, .1, 3)); const n = Math.floor(P.length * k);
    x.strokeStyle = "#1D1A17"; x.lineWidth = 2.2; x.lineCap = "round"; x.lineJoin = "round"; x.beginPath();
    x.moveTo(40, H - 40); x.bezierCurveTo(120, H - 60, 160, 40, P[0][0], P[0][1]);
    for (let i = 0; i < n; i += 2) { const [X, Y] = P[i]; x.lineTo(X + Math.sin(i * .2) * 1.5, Y); }
    if (n >= P.length - 2) x.bezierCurveTo(500, 300, 560, 200, 600, 330);
    x.stroke();
    if (n < P.length && n > 0) { const [X, Y] = P[Math.min(n, P.length - 1)]; x.fillStyle = "#1D1A17"; x.beginPath(); x.arc(X, Y, 3, 0, 7); x.fill(); }
    text(x, "one line.", 40, 60, "italic 400 34px 'Instrument Serif'", "#1D1A17", { alpha: E.out(seg(t, 2.4, 3)) });
  } });

  def("sketchnote", { draw(x, t, W, H) {
    x.fillStyle = "#FBFAF6"; x.fillRect(0, 0, W, H); x.fillStyle = "#C9C5BB"; for (let y = 12; y < H; y += 18) for (let X = 12; X < W; X += 18) x.fillRect(X, y, 1.6, 1.6);
    const f = src("plate", .5, 200, 230, { key: "snp" });
    x.save(); x.globalAlpha = .45; x.drawImage(L.lumMap(f, ["#969084", "#FBFAF6"], { contrast: 1.4 }), 30, 90); x.restore();
    x.drawImage(L.edgeLayer(f, "#1E1E22", { th: .3, soft: .2 }), 30, 90); x.strokeStyle = "#1E1E22"; x.lineWidth = 2; x.strokeRect(30, 90, 200, 230);
    const k = seg(t, .2, .8); x.fillStyle = "rgba(255,221,64,.75)"; x.fillRect(268, 34, 250 * k, 34);
    text(x, "THE BIG IDEA", 276, 62, "400 30px 'Permanent Marker'", "#1E1E22");
    const items = ["start small", "show your work", "repeat weekly"]; items.forEach((s, i) => { const kk = seg(t, 1 + i * .6, 1.5 + i * .6); if (kk <= 0) return;
      x.strokeStyle = "#1E1E22"; x.lineWidth = 2; x.beginPath(); x.arc(286, 118 + i * 52, 9, 0, 7); x.stroke(); writeOn(x, s, 306, 128 + i * 52, "700 28px Caveat", "#1E1E22", kk); });
    x.strokeStyle = "#5B5852"; x.lineWidth = 2; x.beginPath(); x.moveTo(235, 200); x.quadraticCurveTo(250, 160, 268, 130); x.stroke(); text(x, "↗", 258, 136, "700 18px Inter", "#5B5852");
    text(x, "lecture 4 · notes", 30, 52, "700 22px Caveat", "#5B5852");
  } });

  def("stick-explainer", { draw(x, t, W, H) {
    x.fillStyle = "#F3F0EA"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#F3F0EA", { amt: .12 });
    x.strokeStyle = "#9C978C"; x.lineWidth = 1.5; x.beginPath(); x.moveTo(30, 270); x.lineTo(W - 30, 270); x.stroke();
    const n = 7; const sig = (t / 3.2) * (n + 1);
    for (let i = 0; i < n; i++) { const X = 70 + i * 82, Y = 270; const hot = sig > i && sig < i + 1.4; const c = hot ? "#E2412F" : "#24242C";
      const bob = Math.sin(t * 6 + i) * (hot ? 4 : 1);
      x.strokeStyle = c; x.lineWidth = 3; x.lineCap = "round";
      x.beginPath(); x.arc(X, Y - 92 + bob, 13, 0, 7); x.stroke();
      x.beginPath(); x.moveTo(X, Y - 79 + bob); x.lineTo(X, Y - 40); x.lineTo(X - 14, Y); x.moveTo(X, Y - 40); x.lineTo(X + 14, Y);
      const arm = hot ? -1 : .3; x.moveTo(X, Y - 66 + bob); x.lineTo(X + 30, Y - 66 + bob + arm * 22); x.moveTo(X, Y - 66 + bob); x.lineTo(X - 26, Y - 54 + bob); x.stroke();
      if (i < n - 1 && sig > i + .6) { x.strokeStyle = "#E2412F"; x.lineWidth = 2; x.setLineDash([4, 5]); x.beginPath(); x.moveTo(X + 30, Y - 80); x.lineTo(X + 54, Y - 80); x.stroke(); x.setLineDash([]); } }
    text(x, "How a message spreads", W / 2, 60, "600 30px Fraunces", "#24242C", { align: "center" });
    text(x, "one person tells the next", W / 2, 90, "500 18px Inter", "#9C978C", { align: "center" });
  } });

  def("ipad-sketch", { draw(x, t, W, H) {
    x.fillStyle = "#F3EADB"; x.fillRect(0, 0, W, H);
    const f = src("plate", .5, W, H, { key: "ips" });
    // construction lines
    x.strokeStyle = "rgba(108,150,210,.35)"; x.lineWidth = 1; x.beginPath(); x.arc(368, 110, 40, 0, 7); x.moveTo(250, 200); x.lineTo(480, 200); x.moveTo(368, 40); x.lineTo(368, 360); x.stroke();
    const k = seg(t, .2, 1.6); x.save(); x.beginPath(); x.rect(0, 0, W, H * k + 10); x.clip(); x.drawImage(L.edgeLayer(f, "#43362E", { th: .32, soft: .15 }), 0, 0); x.restore();
    // flat colour blocks scribbled slightly offset
    const k2 = E.out(seg(t, 1.6, 2.6)); if (k2 > 0) { const p = L.palette(src("plate", .5, W, H, { key: "ipp" }), ["#F3EADB", "#DC6A4C", "#6a5a4e", "#C9B9A8", "#E2B27A"]); const pm = L.masked(p, src("person", .5, W, H, { key: "ipm" }), W, H, "ip");
      x.save(); x.globalAlpha = .75 * k2; x.globalCompositeOperation = "multiply"; x.drawImage(pm, 6, 5); x.restore(); }
    const sx = lerp(260, 470, (t * .7) % 1), sy = 150 + Math.sin(t * 5) * 60; x.fillStyle = "rgba(67,54,46,.85)"; x.beginPath(); x.arc(sx, sy, 5, 0, 7); x.fill();
    // app chrome
    x.fillStyle = "rgba(255,255,255,.8)"; L.rrect(x, 16, 16, 44, 160, 12); x.fill(); ["#43362E", "#DC6A4C", "#A8998A", "#E2B27A"].forEach((c, i) => { x.fillStyle = c; x.beginPath(); x.arc(38, 44 + i * 36, 11, 0, 7); x.fill(); });
  } });

  def("whiteboard", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, "#f7f8f8"); g.addColorStop(.5, "#ffffff"); g.addColorStop(1, "#eceeee"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.fillStyle = "rgba(255,255,255,.7)"; x.save(); x.translate(W * .7, 0); x.rotate(.4); x.fillRect(0, -50, 60, 600); x.restore(); // gloss
    x.lineCap = "round"; x.lineJoin = "round";
    const box = (X, Y, w, h, c, k) => { x.strokeStyle = c; x.lineWidth = 3.5; const per = 2 * (w + h); let L0 = per * k; x.beginPath(); x.moveTo(X, Y);
      const segs = [[X + w, Y], [X + w, Y + h], [X, Y + h], [X, Y]]; let px = X, py = Y; for (const [qx, qy] of segs) { const d = Math.hypot(qx - px, qy - py); if (L0 <= 0) break; const f = Math.min(1, L0 / d); x.lineTo(px + (qx - px) * f, py + (qy - py) * f); L0 -= d; px = qx; py = qy; } x.stroke(); };
    box(40, 140, 150, 80, "#23262C", seg(t, .1, .7)); writeOn(x, "Idea", 82, 190, "400 30px 'Permanent Marker'", "#23262C", seg(t, .5, .9));
    const a1 = seg(t, .9, 1.2); x.strokeStyle = "#D97757"; x.lineWidth = 3.5; x.beginPath(); x.moveTo(200, 180); x.lineTo(200 + 50 * a1, 180); if (a1 >= 1) { x.lineTo(242, 172); x.moveTo(250, 180); x.lineTo(242, 188); } x.stroke();
    box(260, 140, 150, 80, "#2A5CB3", seg(t, 1.2, 1.8)); writeOn(x, "Draft", 296, 190, "400 30px 'Permanent Marker'", "#2A5CB3", seg(t, 1.6, 2));
    const a2 = seg(t, 2, 2.3); x.strokeStyle = "#D97757"; x.beginPath(); x.moveTo(420, 180); x.lineTo(420 + 50 * a2, 180); if (a2 >= 1) { x.lineTo(462, 172); x.moveTo(470, 180); x.lineTo(462, 188); } x.stroke();
    box(480, 140, 130, 80, "#2E8B57", seg(t, 2.3, 2.9)); writeOn(x, "Post", 515, 190, "400 30px 'Permanent Marker'", "#2E8B57", seg(t, 2.7, 3.1));
    writeOn(x, "How one idea becomes a week of posts", 40, 80, "400 22px 'Permanent Marker'", "#23262C", seg(t, 0, 1.4));
    // floating marker (no hand)
    const mx = t < .9 ? 40 + t * 160 : t < 1.8 ? 260 + (t - 1.2) * 150 : 480 + (t - 2.3) * 140; x.save(); x.translate(mx, 230); x.rotate(-.6); x.fillStyle = "#23262C"; x.fillRect(0, 0, 70, 12); x.fillStyle = "#ddd"; x.fillRect(60, 0, 10, 12); x.restore();
    x.fillStyle = "#b9bcbf"; x.fillRect(0, H - 12, W, 12);
  } });

  // ---------- 04 traditional crafts ----------
  def("ink-wash", { draw(x, t, W, H) {
    L.paper(x, W, H, "#F2ECDE", { amt: .3 });
    const f = src("city", t, 360, H, { key: "iwc", filter: "grayscale(1) contrast(1.2) blur(3px)" });
    const ink = L.mapPx(f, (d, i) => { const v = L.lum(d, i) / 255; const k = clamp((v - .12) * 1.9); const c = lerp(40, 242, Math.pow(k, .7)); d[i] = c; d[i + 1] = c * .98; d[i + 2] = c * .93; });
    const k = E.io(seg(t, .1, 2.2));
    x.save(); x.globalCompositeOperation = "multiply"; const g = x.createLinearGradient(0, H, 0, 0); g.addColorStop(0, "#000"); g.addColorStop(k, "#000"); g.addColorStop(Math.min(1, k + .15), "rgba(0,0,0,0)");
    const [m, mx] = L.sc("iwm", 360, H); mx.clearRect(0, 0, 360, H); mx.drawImage(ink, 0, 0); mx.globalCompositeOperation = "destination-in"; mx.fillStyle = g; mx.fillRect(0, 0, 360, H);
    x.drawImage(m, W - 380, 0); x.restore();
    // single brushstroke
    const b = seg(t, 1.4, 2.4); x.strokeStyle = "rgba(25,22,20,.85)"; x.lineCap = "round"; for (let i = 0; i < 6; i++) { x.lineWidth = 9 - i; x.beginPath(); x.moveTo(40, 300 + i * 2); x.quadraticCurveTo(140, 270 + i, 40 + 200 * b, 310 - i * 2); x.stroke(); }
    ["城", "市", "之", "晨"].forEach((c, i) => text(x, c, 90, 80 + i * 44, "700 36px 'Noto Serif SC'", "#1c1a18", { alpha: E.out(seg(t, .6 + i * .2, 1 + i * .2)) }));
    x.fillStyle = "#B02E22"; x.fillRect(132, 220, 34, 34); text(x, "印", 149, 246, "700 24px 'Noto Serif SC'", "#F2ECDE", { align: "center" });
  } });

  def("gilded-illumination", { draw(x, t, W, H) {
    x.fillStyle = "#132A6E"; x.fillRect(0, 0, W, H);
    const gold = (X0) => { const g = x.createLinearGradient(X0 - 200, 0, X0 + 200, H); g.addColorStop(0, "#8a6a1f"); g.addColorStop(.45, "#d9b45a"); g.addColorStop(.5, "#fff1b8"); g.addColorStop(.55, "#d9b45a"); g.addColorStop(1, "#7a5a18"); return g; };
    const sweep = -200 + (t / 3.5) * (W + 400);
    x.fillStyle = gold(sweep); x.fillRect(0, 0, W, H); x.fillStyle = "#1F3F9A"; x.fillRect(22, 22, W - 44, H - 44);
    // white-lead dots on the lapis
    x.fillStyle = "rgba(255,255,255,.6)"; for (let y = 34; y < H - 30; y += 16) for (let X = 34 + (y % 32 ? 8 : 0); X < W - 30; X += 16) x.fillRect(X, y, 1.6, 1.6);
    // arch with figure: flat mineral pigments + ink outline
    x.save(); x.beginPath(); x.moveTo(200, H - 36); x.lineTo(200, 120); x.arc(320, 120, 120, Math.PI, 0); x.lineTo(440, H - 36); x.closePath(); x.fillStyle = gold(sweep); x.fill(); x.clip();
    const f = src("plate", t12(t), 240, 300, { key: "gip", dy: 10 }); const p = L.palette(f, ["#1F3F9A", "#B0322A", "#E9DCC0", "#2F6B4F", "#1a1410", "#C9A25A"]);
    const per = L.masked(p, src("person", t12(t), 240, 300, { key: "gipm", dy: 10 }), 240, 300, "gi"); x.drawImage(per, 200, 40);
    x.drawImage(L.masked(L.edgeLayer(f, "#140c06", { th: .3, soft: .2, key: "gi" }), src("person", t12(t), 240, 300, { key: "gipm", dy: 10 }), 240, 300, "gie"), 200, 40); x.restore();
    text(x, "Liber Horarum", W / 2, 60 > 0 ? 52 : 0, "700 26px 'Playfair Display'", gold(sweep), { align: "center" });
  } });

  def("paper-lantern", { draw(x, t, W, H) {
    const g = x.createRadialGradient(W / 2, H * .55, 20, W / 2, H * .55, W * .6); g.addColorStop(0, "#ffd89a"); g.addColorStop(.5, "#e7955a"); g.addColorStop(1, "#5a2a1a"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const layers = ["#3F5A92", "#2a3f72", "#1b2a55", "#0E1532", "#0A1330"]; const r = rng(4);
    layers.forEach((c, li) => { const par = Math.sin(t * .8) * (li - 2) * 4; x.fillStyle = c; x.beginPath(); x.moveTo(0, H);
      for (let X = 0; X <= W; X += 20) { const y = H * (.45 + li * .1) - (li < 2 ? Math.abs(Math.sin(X * .02 + li)) * 50 : (r() < .3 ? 40 : 0) + L.vnoise(X * .03, li) * 30); x.lineTo(X + par, y); }
      x.lineTo(W, H); x.closePath(); x.fill();
      if (li === 2) { const s = L.silhouette(t12(t), 320, 300, "#151d40", { k: "pl", }); x.drawImage(s, 160 + par, 80); } });
    // cut holes (stars, moon) let light through
    x.fillStyle = "#ffe9b0"; x.beginPath(); x.arc(510, 80, 26, 0, 7); x.fill(); x.fillStyle = "#e7955a"; x.beginPath(); x.arc(522, 72, 22, 0, 7); x.fill();
    for (let i = 0; i < 14; i++) { x.fillStyle = "#ffe9b0"; x.fillRect(40 + r() * 560, 20 + r() * 90, 2.5, 2.5); }
    // box frame
    x.strokeStyle = "#2a1a10"; x.lineWidth = 18; x.strokeRect(9, 9, W - 18, H - 18); L.vignette(x, W, H, .55, "40,20,10", .5);
  } });

  def("papercut-red", { draw(x, t, W, H) {
    L.paper(x, W, H, "#F2E6CC", { amt: .25 });
    const s = src("person", t, 300, 340, { key: "pcr" }); const f = src("plate", t, 300, 340, { key: "pcp" });
    const e = L.edges(f); const a = L.alphaOf(s);
    const [o, ox] = L.sc("pcro", 300, 340); const id = ox.createImageData(300, 340); const R = hex("#C8102E");
    for (let p = 0; p < a.length; p++) { const X = p % 300, Y = (p / 300) | 0; let on = a[p] > .5; if (on && (e.m[p] > .35 || ((X + Y) % 14 < 2 && e.g[p] > .7))) on = false;
      if (on && ((Math.hypot((X % 22) - 11, (Y % 22) - 11) < 3) && e.g[p] > .55)) on = false; // lace holes in light areas
      id.data[p * 4] = R[0]; id.data[p * 4 + 1] = R[1]; id.data[p * 4 + 2] = R[2]; id.data[p * 4 + 3] = on ? 255 : 0; }
    ox.putImageData(id, 0, 0);
    x.save(); x.shadowColor = "rgba(80,20,10,.35)"; x.shadowBlur = 4; x.shadowOffsetX = 3; x.shadowOffsetY = 3; x.drawImage(o, 170, 20); x.restore();
    // window-flower corners
    const flower = (cx, cy, rot) => { x.save(); x.translate(cx, cy); x.rotate(rot + t * .2); x.fillStyle = "#D2201F"; for (let i = 0; i < 8; i++) { x.rotate(Math.PI / 4); x.beginPath(); x.ellipse(0, 26, 10, 22, 0, 0, 7); x.fill(); } x.fillStyle = "#F2E6CC"; x.beginPath(); x.arc(0, 0, 9, 0, 7); x.fill(); x.restore(); };
    flower(70, 70, 0); flower(570, 290, .3); flower(570, 70, .6); flower(70, 290, .9);
  } });

  def("shadow-puppet", { draw(x, t, W, H) {
    const fl = .92 + L.noise2(Math.floor(t * 10), 2) * .08;
    const g = x.createRadialGradient(W / 2, H / 2, 30, W / 2, H / 2, W * .65); g.addColorStop(0, `rgba(255,${Math.round(214 * fl)},140,1)`); g.addColorStop(.6, "#e39a4c"); g.addColorStop(1, "#5c2c12"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    L.grain(x, W, H, .15, 1, { mode: "multiply" });
    // translucent dyed puppet: person silhouette, red/umber, lace holes
    const f = src("plate", t, 300, 340, { key: "spp" }); const s = src("person", t, 300, 340, { key: "sps" });
    const dyed = L.mapPx(f, (d, i, X, Y) => { const v = L.lum(d, i) / 255; const hole = (Math.hypot(X % 16 - 8, Y % 16 - 8) < 2.4 && v > .5); d[i] = hole ? 255 : 120 - v * 60; d[i + 1] = hole ? 220 : 30 + v * 20; d[i + 2] = hole ? 150 : 20; d[i + 3] = hole ? 60 : 225; });
    const pup = L.masked(dyed, s, 300, 340, "sp");
    x.save(); x.translate(170 + Math.sin(t * 2) * 8, 20); x.rotate(Math.sin(t * 2) * .02); x.filter = "blur(.6px)"; x.drawImage(pup, 0, 0); x.restore();
    x.strokeStyle = "rgba(30,15,5,.7)"; x.lineWidth = 2; x.beginPath(); x.moveTo(230, 240); x.lineTo(200, H); x.moveTo(380, 220); x.lineTo(420, H); x.stroke(); // control rods
    x.fillStyle = "#3a1d0c"; x.fillRect(0, H - 22, W, 22); L.vignette(x, W, H, .5, "50,20,5");
  } });

  def("stained-glass", { init() { const r = rng(9); this._pts = Array.from({ length: 420 }, () => [r() * 640, r() * 360]); }, draw(x, t, W, H) {
    x.fillStyle = "#0b0a0c"; x.fillRect(0, 0, W, H);
    const f = src("plate", 1, 160, 90, { key: "sgp", filter: "saturate(2.2) contrast(1.2)" }); const d = L.data(f).data;
    const [c, cx] = L.sc("sgc", W / 2, H / 2); const id = cx.createImageData(W / 2, H / 2); const P = this._pts;
    const sun = (t / 3.5) * (W + 300) - 150;
    for (let y = 0; y < H / 2; y++) for (let X = 0; X < W / 2; X++) { let b1 = 1e9, b2 = 1e9, bi = 0; for (let k = 0; k < P.length; k++) { const dx = P[k][0] / 2 - X, dy = P[k][1] / 2 - y, dd = dx * dx + dy * dy; if (dd < b1) { b2 = b1; b1 = dd; bi = k; } else if (dd < b2) b2 = dd; }
      const p = (y * W / 2 + X) * 4; const edge = Math.sqrt(b2) - Math.sqrt(b1) < 1.2; const sx = Math.min(159, (P[bi][0] / 4) | 0), sy = Math.min(89, (P[bi][1] / 4) | 0); const q = (sy * 160 + sx) * 4;
      const lit = .45 + .9 * Math.exp(-Math.pow((P[bi][0] - sun) / 140, 2)); const pal = (v) => Math.round(v / 64) * 64;
      id.data[p] = edge ? 12 : Math.min(255, pal(d[q]) * lit + 10); id.data[p + 1] = edge ? 10 : Math.min(255, pal(d[q + 1]) * lit + 10); id.data[p + 2] = edge ? 14 : Math.min(255, pal(d[q + 2]) * lit + 30); id.data[p + 3] = 255; }
    cx.putImageData(id, 0, 0);
    x.save(); x.beginPath(); x.moveTo(150, H); x.lineTo(150, 130); x.arc(320, 130, 170, Math.PI, 0); x.lineTo(490, H); x.closePath(); x.clip(); x.imageSmoothingEnabled = false; x.drawImage(c, 0, 0, W, H); x.restore();
    x.strokeStyle = "#2a2622"; x.lineWidth = 10; x.beginPath(); x.moveTo(150, H); x.lineTo(150, 130); x.arc(320, 130, 170, Math.PI, 0); x.lineTo(490, H); x.stroke();
    // light shaft
    x.save(); x.globalCompositeOperation = "screen"; const g = x.createLinearGradient(sun - 80, 0, sun + 80, 0); g.addColorStop(0, "rgba(255,220,150,0)"); g.addColorStop(.5, "rgba(255,220,150,.18)"); g.addColorStop(1, "rgba(255,220,150,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore();
  } });

  def("ukiyoe", { draw(x, t, W, H) {
    L.paper(x, W, H, "#EFE3C8", { amt: .35 });
    // bokashi sky
    const g = x.createLinearGradient(0, 0, 0, 140); g.addColorStop(0, "#1d3a64"); g.addColorStop(1, "rgba(29,58,100,0)"); x.fillStyle = g; x.fillRect(0, 0, W, 140);
    const pan = t * 10; const f = src("plate", t12(t), W, H, { key: "uke", dx: -pan + 20, filter: "contrast(1.2) saturate(1.1)" });
    const p = L.palette(f, ["#EFE3C8", "#1d3a64", "#a84a2a", "#2f2a24", "#d9b48a", "#6e8a6a"]);
    const per = L.masked(p, src("person", t12(t), W, H, { key: "ukp", dx: -pan + 20 }), W, H, "uk"); x.drawImage(per, 0, 0);
    x.drawImage(L.edgeLayer(f, "#1f1a16", { th: .3, soft: .15, key: "uk" }), 0, 0);
    // carved waves at the bottom
    x.strokeStyle = "#1d3a64"; x.lineWidth = 3; for (let i = 0; i < 9; i++) { x.beginPath(); const X = (i * 80 - pan * 2) % (W + 80) - 40; x.arc(X, H - 10, 30, Math.PI, 0); x.stroke(); x.beginPath(); x.arc(X, H - 10, 18, Math.PI, 0); x.stroke(); }
    // cartouche
    x.fillStyle = "#EFE3C8"; x.fillRect(40, 40, 46, 170); x.strokeStyle = "#2f2a24"; x.lineWidth = 2; x.strokeRect(40, 40, 46, 170);
    ["江", "戸", "の", "朝"].forEach((c, i) => text(x, c, 63, 78 + i * 38, "700 30px 'Noto Serif SC'", "#2f2a24", { align: "center" }));
    x.fillStyle = "#a84a2a"; x.fillRect(48, 226, 30, 30);
  } });

  // ---------- 05 print ----------
  def("engraving", { draw(x, t, W, H) {
    x.fillStyle = "#F1E8D2"; x.fillRect(0, 0, W, H);
    const f = src("plate", t12(t), W, H, { filter: "grayscale(1) contrast(1.3)" }); const d = L.data(f).data;
    const k = E.io(seg(t, 0, 2.6)); // build-up: outline, hatching, cross-hatching
    x.fillStyle = "#1C1510";
    for (let y = 2; y < H; y += 4) for (let X = 0; X < W; X += 1) { const v = 1 - L.lum(d, (y * W + X) * 4) / 255; const w = v * 3.2 * Math.min(1, k * 1.6) + (Math.sin(X * .05 + y * .02) * .3); if (w > .3) x.fillRect(X, y - w / 2 + Math.sin(X * .04 + y) * .8, 1, w); }
    if (k > .6) { x.save(); x.globalAlpha = (k - .6) * 2.5; for (let X = 2; X < W; X += 5) for (let y = 0; y < H; y += 2) { const v = 1 - L.lum(d, (y * W + X) * 4) / 255; if (v > .62) x.fillRect(X, y, 1.2, 2); } x.restore(); }
    x.strokeStyle = "#1C1510"; x.lineWidth = 1; x.strokeRect(12, 12, W - 24, H - 24); x.strokeRect(16, 16, W - 32, H - 32);
    text(x, "THE ORATOR · Pl. VII", W / 2, H - 24, "700 13px 'Playfair Display'", "#1C1510", { align: "center", ls: 3 });
  } });

  def("halftone-dossier", { draw(x, t, W, H) {
    L.paper(x, W, H, "#EFE6CF", { amt: .3 });
    const f = src("plate", t12(t), 360, H, { key: "hdp", filter: "contrast(1.3)" });
    const j = Math.floor(t * 12) % 2;
    x.save(); x.globalCompositeOperation = "multiply"; L.halftone(x, f, { cell: 6, color: "#2a3f8f", angle: .26, ox: 270 + j, oy: 0 }); L.halftone(x, f, { cell: 6, color: "rgba(214,58,42,.85)", angle: 1.3, ox: 274, oy: 3, channel: (r, g, b) => clamp((r - g) / 120 + .1) }); x.restore();
    text(x, "CASE", 26, 110, "900 86px Anton", "#D63A2A", { alpha: .9 }); text(x, "CASE", 22, 106, "900 86px Anton", "#1d2440");
    text(x, "FILE 07", 26, 196, "900 86px Anton", "#D63A2A", { alpha: .9 }); text(x, "FILE 07", 22, 192, "900 86px Anton", "#1d2440");
    text(x, "SUBJECT: THE SPOKESMAN · REF 0412-B", 24, 230, "400 14px 'Special Elite'", "#1d2440");
    const k = E.back(seg(t, 1.2, 1.6)); if (k > 0) { x.save(); x.translate(150, 300); x.rotate(-.18); x.scale(2 - k, 2 - k); x.globalAlpha = Math.min(1, k); x.strokeStyle = "#D63A2A"; x.lineWidth = 4; x.strokeRect(-110, -26, 220, 48); text(x, "CONFIDENTIAL", 0, 10, "900 28px Oswald", "#D63A2A", { align: "center", ls: 2 }); x.restore(); }
  } });

  def("pop-art", { draw(x, t, W, H) {
    L.paper(x, W, H, "#F8F2E2", { amt: .2 });
    const f = src("plate", t12(t), W, H, { filter: "saturate(1.6) contrast(1.3)" });
    const p = L.palette(f, ["#F8F2E2", "#E4232B", "#FFD21F", "#1E62B0", "#111111", "#F2B8A0"]);
    x.drawImage(p, 0, 0);
    x.save(); x.globalCompositeOperation = "multiply"; L.halftone(x, f, { cell: 7, color: "#E4232B", angle: .3, ox: 2, channel: (r, g, b) => clamp((r - b) / 200 - .05), scale: .9 }); x.restore();
    x.drawImage(L.edgeLayer(f, "#111", { th: .3, soft: .12, key: "pa" }), -1, 1);
    const k = E.back(seg(t, .6, 1.0)); x.save(); x.translate(150, 110); x.scale(k, k); x.fillStyle = "#FFD21F"; x.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, r = i % 2 ? 60 : 100; x.lineTo(Math.cos(a) * r * 1.3, Math.sin(a) * r * .8); } x.closePath(); x.fill(); x.strokeStyle = "#111"; x.lineWidth = 4; x.stroke();
    text(x, "POP!", 0, 18, "400 56px Bangers, 'Archivo Black'", "#E4232B", { align: "center", stroke: ["#111", 5] }); x.restore();
  } });

  def("printed-long-take", { draw(x, t, W, H) {
    x.fillStyle = "#16171B"; x.fillRect(0, 0, W, H);
    const z = 1 + t * .06; const f = src("bg", t, W, H, { key: "plt", zoom: z, filter: "grayscale(1) contrast(1.4)" }); const d = L.data(f).data;
    x.fillStyle = "#EDE5CD";
    for (let y = 1; y < H; y += 3) for (let X = 0; X < W; X += 2) { const v = L.lum(d, (y * W + X) * 4) / 255; const w = Math.max(0, (v - .2) * 2.6); if (w > .25) x.fillRect(X, y, 2, w); }
    // one red element
    x.fillStyle = "#C4332B"; x.beginPath(); x.arc(320 + Math.sin(t) * 10, 160, 24 * z, 0, 7); x.fill();
    text(x, "ONE UNBROKEN SHOT", 24, H - 22, "700 12px 'Space Mono'", "#EDE5CD", { ls: 3 });
  } });

  def("risograph", { draw(x, t, W, H) {
    L.paper(x, W, H, "#F4EEE2", { amt: .25 });
    const f = src("plate", t12(t), W, H, { filter: "contrast(1.3)" }); const j = Math.floor(t * 12);
    const r = rng(j);
    x.save(); x.globalCompositeOperation = "multiply";
    L.halftone(x, f, { cell: 5, color: "rgba(0,120,191,.9)", angle: .26, ox: (r() - .5) * 4, oy: (r() - .5) * 4, gain: 1.1 });
    L.halftone(x, f, { cell: 5, color: "rgba(255,72,176,.85)", angle: 1.2, ox: 4 + (r() - .5) * 4, oy: 2, channel: (R, G, B) => clamp((R - G) / 110 + .15), gain: 1 });
    L.halftone(x, f, { cell: 6, color: "rgba(255,232,0,.8)", angle: .8, ox: -3, oy: -2, channel: (R, G, B) => clamp((R + G - 2 * B) / 200 + .2) });
    x.restore(); L.grain(x, W, H, .25, j, { mode: "multiply" });
    text(x, "ZINE", 26, 80, "900 70px 'Archivo Black'", "rgba(255,72,176,.85)"); text(x, "ZINE", 30, 84, "900 70px 'Archivo Black'", "rgba(0,120,191,.7)");
    text(x, "ISSUE 03 · PRINTED IN TWO INKS", 30, 110, "700 12px 'Space Mono'", "#0078BF");
  } });

  def("silkscreen-poster", { draw(x, t, W, H) {
    const inks = ["#F6CD98", "#EE9A73", "#9A7FA8", "#3E7079", "#26343a"];
    const f = src("city", t12(t) * .5, W, H, { zoom: 1.05 + t * .02 });
    const p = L.mapPx(f, (d, i) => { const v = L.lum(d, i) / 255; const k = Math.min(4, Math.floor((1 - v) * 5.2)); const C = hex(inks[k]); d[i] = C[0]; d[i + 1] = C[1]; d[i + 2] = C[2]; });
    x.drawImage(p, 0, 0);
    // stepped sky bands + sun
    for (let i = 0; i < 4; i++) { x.fillStyle = inks[i]; x.globalAlpha = .55; x.fillRect(0, i * 18, W, 18); } x.globalAlpha = 1;
    x.fillStyle = "#F6CD98"; x.beginPath(); x.arc(520, 70, 34, 0, 7); x.fill();
    x.fillStyle = "#F6CD98"; x.fillRect(0, H - 78, W, 78); x.fillStyle = "#26343a"; x.fillRect(0, H - 80, W, 3);
    text(x, "VISIT THE CITY", W / 2, H - 30, "400 42px Limelight", "#3E7079", { align: "center", ls: 4 });
    text(x, "BY NIGHT TRAIN", W / 2, H - 10, "700 12px Oswald", "#9A7FA8", { align: "center", ls: 6 });
  } });

  def("vintage-collage", { draw(x, t, W, H) {
    L.paper(x, W, H, "#ECDFC2", { amt: .35 }); const r = rng(3);
    for (let i = 0; i < 18; i++) { x.fillStyle = `rgba(150,110,60,${.05 + r() * .08})`; x.beginPath(); x.arc(r() * W, r() * H, 4 + r() * 18, 0, 7); x.fill(); } // foxing
    const torn = (X, Y, w, h, c, rot) => { x.save(); x.translate(X, Y); x.rotate(rot); x.fillStyle = c; x.beginPath(); x.moveTo(0, 0); for (let i = 0; i <= 20; i++) x.lineTo(i * w / 20, (r() - .5) * 6); for (let i = 0; i <= 20; i++) x.lineTo(w + (r() - .5) * 6, i * h / 20); x.lineTo(0, h); x.closePath(); x.fill(); x.restore(); };
    torn(40, 40, 260, 200, "#3f7d7a", -.08); torn(330, 60, 240, 160, "#c99a3e", .06); torn(360, 220, 220, 110, "#d9b443", -.04);
    // engraved cut-out of the presenter with white scissor border
    const f = src("plate", t12(t), 260, 300, { key: "vcp", filter: "grayscale(1) contrast(1.4)" }); const s = src("person", t12(t), 260, 300, { key: "vcs" });
    const eng = L.mapPx(f, (d, i, X, Y) => { const v = L.lum(d, i) / 255; const on = ((Y + Math.sin(X * .1) * 2) % 4) < (1 - v) * 4; const c = on ? 28 : 236; d[i] = c; d[i + 1] = c * .97; d[i + 2] = c * .9; });
    const cut = L.masked(eng, s, 260, 300, "vc");
    const bob = Math.sin(t * 3) * 3; x.save(); x.translate(190, 40 + bob); x.rotate(.03);
    for (const [dx, dy] of [[-4, 0], [4, 0], [0, -4], [0, 4], [-3, -3], [3, 3]]) { x.drawImage(L.silhouette(t12(t), 260, 300, "#fbf7ee", { k: "vcw" }), dx, dy); }
    x.shadowColor = "rgba(0,0,0,.3)"; x.shadowBlur = 6; x.drawImage(cut, 0, 0); x.restore();
    x.save(); x.translate(60, 300); x.rotate(-.05); x.fillStyle = "#fbf7ee"; x.fillRect(0, 0, 200, 30); text(x, "THE MODERN SALESMAN", 10, 21, "400 15px 'Special Elite'", "#222"); x.restore();
    x.fillStyle = "rgba(240,235,220,.85)"; x.fillRect(470, 40, 120, 60); x.save(); x.globalCompositeOperation = "multiply"; L.halftone(x, src("city", 0, 120, 60, { key: "vch" }), { cell: 4, color: "#333", ox: 470, oy: 40 }); x.restore();
  } });

  def("woodcut", { draw(x, t, W, H) {
    x.fillStyle = "#0f0d0b"; x.fillRect(0, 0, W, H);
    const k = E.io(seg(t, 0, 2.5));
    const f = src("plate", t12(t), W, H, { filter: "grayscale(1) contrast(1.6) brightness(1.1)" }); const d = L.data(f).data;
    x.fillStyle = "#EFE6D2"; const reveal = k * (W + 200);
    for (let y = 0; y < H; y += 4) { for (let X = 0; X < Math.min(W, reveal - (H - y) * .4); X += 2) { const v = L.lum(d, (y * W + X) * 4) / 255; const w = Math.max(0, (v - .3) * 5.5); const wave = Math.sin(X * .03 + y * .015) * 1.5; if (w > .4) x.fillRect(X, y + wave, 2, Math.min(3.6, w)); } }
    x.drawImage(L.edgeLayer(f, "#0f0d0b", { th: .35, soft: .1, key: "wc" }), 0, 0);
    // knife
    if (k < 1) { const kx = reveal - 40; x.save(); x.translate(kx, H * .5); x.rotate(.5); x.fillStyle = "#a8a8a8"; x.fillRect(0, -3, 70, 6); x.fillStyle = "#6b4b2b"; x.fillRect(70, -6, 50, 12); x.restore(); }
  } });
})();
