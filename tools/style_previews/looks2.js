// Film looks 06-10: graphic & type, line diagrams, cartoons, games, film & tape.
(() => {
  const { src, text, E, seg, clamp, lerp, rng, hex } = L;
  const def = (k, o) => (LOOKS[k] = { orient: "h", ...o });
  const t12 = (t) => Math.floor(t * 12) / 12;
  const writeOn = (x, s, X, Y, font, color, k, o = {}) => text(x, L.typed(s, k), X, Y, font, color, o);

  // ---------- 06 graphic & type ----------
  def("spy-titles", { draw(x, t, W, H) {
    const C = { ink: "#1B1714", cream: "#EFE4C9", red: "#D23A22", mus: "#E2A52A" };
    x.fillStyle = C.red; x.fillRect(0, 0, W, H);
    // credit bars as the set
    const bars = [[C.ink, 40, 120], [C.mus, 200, 60], [C.cream, 300, 90], [C.ink, 460, 140]];
    bars.forEach(([c, X, w], i) => { x.fillStyle = c; const y = (i % 2 ? -1 : 1) * Math.sin(t * 2 + i) * 20; x.fillRect(X + y, 0, w, H); });
    // walking silhouette
    const sx = lerp(-120, 360, E.io(seg(t, 0, 3.3)));
    x.drawImage(L.silhouette(t12(t), 300, 340, C.ink, { k: "spy" }), sx, 20);
    // circle iris
    x.fillStyle = C.cream; x.beginPath(); x.arc(520, 90, 46, 0, 7); x.fill(); x.fillStyle = C.ink; x.beginPath(); x.arc(520 + Math.sin(t * 3) * 10, 90, 18, 0, 7); x.fill();
    const k = E.out(seg(t, .5, 1.1)); x.fillStyle = C.cream; x.fillRect(20, H - 90, 300 * k, 58);
    text(x, "OPERATION", 32, H - 66, "700 14px Oswald", C.red, { ls: 6, alpha: k }); text(x, "NIGHTFALL", 32, H - 40, "900 28px Oswald", C.ink, { ls: 4, alpha: k });
  } });

  def("art-deco", { draw(x, t, W, H) {
    x.fillStyle = "#0b0b0c"; x.fillRect(0, 0, W, H);
    const gold = x.createLinearGradient(0, 0, W, H); gold.addColorStop(0, "#9b7a35"); gold.addColorStop(.5, "#f0d48a"); gold.addColorStop(1, "#8a6a28");
    // sunburst fan from the bottom
    const k = E.out(seg(t, 0, 1.4)); x.strokeStyle = gold; x.lineWidth = 1.2;
    for (let i = 0; i <= 28; i++) { const a = Math.PI + (i / 28) * Math.PI * k; x.beginPath(); x.moveTo(W / 2, H + 20); x.lineTo(W / 2 + Math.cos(a) * 520, H + 20 + Math.sin(a) * 520); x.stroke(); }
    // airbrushed arch
    const g = x.createRadialGradient(W / 2, H, 10, W / 2, H, 260); g.addColorStop(0, "rgba(240,212,138,.35)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.lineWidth = 3; x.strokeStyle = gold; x.beginPath(); x.moveTo(230, H); x.lineTo(230, 150); x.arc(320, 150, 90, Math.PI, 0); x.lineTo(410, H); x.stroke();
    x.lineWidth = 1; x.beginPath(); x.moveTo(220, H); x.lineTo(220, 150); x.arc(320, 150, 100, Math.PI, 0); x.lineTo(420, H); x.stroke();
    // figure in gold line
    x.save(); x.beginPath(); x.moveTo(232, H); x.lineTo(232, 150); x.arc(320, 150, 88, Math.PI, 0); x.lineTo(408, H); x.closePath(); x.clip();
    const f = src("plate", t12(t), 260, 300, { key: "adp", dy: 20 }); x.drawImage(L.masked(L.edgeLayer(f, "#f0d48a", { th: .28, soft: .2, key: "ad" }), src("person", t12(t), 260, 300, { key: "adm", dy: 20 }), 260, 300, "ad"), 190, 70); x.restore();
    const kk = E.out(seg(t, .8, 1.8)); text(x, "THE GRAND", 110, 80, "400 30px 'Poiret One'", gold, { align: "center", ls: 6, alpha: kk }); text(x, "HOTEL", 110, 124, "400 42px Limelight", gold, { align: "center", alpha: kk });
    text(x, "MCMXXXII", 530, 100, "400 22px 'Poiret One'", gold, { align: "center", ls: 5, alpha: kk });
    x.strokeStyle = gold; x.lineWidth = 2; x.strokeRect(10, 10, W - 20, H - 20); x.strokeRect(16, 16, W - 32, H - 32);
  } });

  def("bauhaus-shapes", { draw(x, t, W, H) {
    x.fillStyle = "#F8F7F3"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#F8F7F3", { amt: .1 });
    const b = (k) => E.back(seg(t, k, k + .45));
    x.fillStyle = "#E9476B"; x.beginPath(); x.arc(170, 180, 110 * b(.1), 0, 7); x.fill();
    x.fillStyle = "#1d3fbf"; x.save(); x.translate(330, 190); x.rotate(t * .6); const s = 120 * b(.5); x.fillRect(-s / 2, -s / 2, s, s); x.restore();
    x.fillStyle = "#F2B52A"; x.beginPath(); const tri = 140 * b(.9); x.moveTo(470, 280); x.lineTo(470 + tri, 280); x.lineTo(470 + tri / 2, 280 - tri * .87); x.closePath(); x.fill();
    x.strokeStyle = "#111"; x.lineWidth = 3; x.beginPath(); x.moveTo(40, 300); x.lineTo(40 + 560 * E.io(seg(t, 1.2, 2)), 300); x.stroke();
    x.lineWidth = 2; x.beginPath(); x.arc(170, 180, 140, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * E.io(seg(t, 1.5, 2.6))); x.stroke();
    text(x, "form follows", 40, 50, "500 22px 'Poiret One'", "#111", { alpha: E.out(seg(t, 1.6, 2.2)) });
    text(x, "FUNCTION", 40, 340, "900 34px 'Archivo Black'", "#111", { ls: 6, alpha: E.out(seg(t, 2, 2.6)) });
    x.fillStyle = "#0E9F7A"; x.fillRect(560, 40, 40, 40 * b(1.8));
  } });

  def("pictogram-motion", { draw(x, t, W, H) {
    x.fillStyle = "#f1ede4"; x.fillRect(0, 0, W, H);
    const cell = 40, cols = 16, rows = 9; const beat = Math.floor(t / .25);
    for (let r = 0; r < rows; r++) { const off = ((r % 2 ? 1 : -1) * E.io((t / .25) % 1) * (beat % 4 === r % 4 ? cell : 0)); for (let c = -1; c < cols + 1; c++) { const X = c * cell + off, Y = r * cell; const k = (c * 7 + r * 3 + Math.floor((beat + r) / 2)) % 6;
      x.fillStyle = "#111"; if (k === 0) { x.beginPath(); x.arc(X + 20, Y + 20, 18, 0, 7); x.fill(); }
      else if (k === 1) { x.beginPath(); x.arc(X + 20, Y + 40, 20, Math.PI, 0); x.fill(); }
      else if (k === 2) { x.fillStyle = "#ff5a1f"; x.beginPath(); x.arc(X + 20, Y + 20, 18, 0, 7); x.fill(); }
      else if (k === 3) { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) if ((i + j) % 2) x.fillRect(X + 4 + i * 8, Y + 4 + j * 8, 8, 8); }
      else if (k === 4) { x.beginPath(); x.arc(X, Y + 20, 20, -Math.PI / 2, Math.PI / 2); x.fill(); } } }
    x.fillStyle = "#f1ede4"; x.fillRect(150, 130, 340, 100); x.strokeStyle = "#111"; x.lineWidth = 3; x.strokeRect(150, 130, 340, 100);
    text(x, ["READY", "SET", "MOVE", "NOW"][beat % 4], W / 2, 200, "900 56px 'Archivo Black'", "#111", { align: "center" });
  } });

  def("flat-space-explainer", { draw(x, t, W, H) {
    x.fillStyle = "#1D2052"; x.fillRect(0, 0, W, H); const r = rng(5);
    for (let i = 0; i < 60; i++) { x.fillStyle = "#9298D4"; const s = r() < .2 ? 2.5 : 1.2; x.fillRect(r() * W, r() * H, s, s); }
    const z = 1 + E.io(seg(t, 1, 3.2)) * 1.6; x.save(); x.translate(400, 180); x.scale(z, z);
    // planet with one shade step and a hard halo ring
    x.fillStyle = "#30367C"; x.beginPath(); x.arc(0, 0, 112, 0, 7); x.fill(); x.fillStyle = "#252A63"; x.beginPath(); x.arc(0, 0, 96, 0, 7); x.fill();
    x.fillStyle = "#e98a5a"; x.beginPath(); x.arc(0, 0, 80, 0, 7); x.fill(); x.fillStyle = "#c86a46"; x.beginPath(); x.arc(14, 10, 70, 0, 7); x.fill();
    x.fillStyle = "#e98a5a"; x.beginPath(); x.arc(-12, -14, 52, 0, 7); x.fill();
    x.fillStyle = "#ffcf7a"; x.beginPath(); x.arc(110, -70, 14, 0, 7); x.fill(); x.restore();
    // guide with a zoom-lens eye
    const gx = 120, gy = 230 + Math.sin(t * 3) * 5; x.fillStyle = "#9298D4"; L.rrect(x, gx - 34, gy - 40, 68, 80, 22); x.fill();
    x.fillStyle = "#fff"; x.beginPath(); x.arc(gx, gy - 8, 20, 0, 7); x.fill(); x.fillStyle = "#1D2052"; x.beginPath(); x.arc(gx + 4, gy - 8, 10 + Math.sin(t * 4) * 2, 0, 7); x.fill();
    text(x, "×" + (10 ** Math.round(z * 2)).toLocaleString(), 120, 330, "700 18px 'Space Mono'", "#ffcf7a", { align: "center" });
    text(x, "How big is a planet?", 40, 50, "800 24px Inter", "#fff");
  } });

  def("silhouette-rhythm", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H * .62); g.addColorStop(0, "#3a0a1a"); g.addColorStop(.45, "#FC4C2B"); g.addColorStop(.8, "#FF801F"); g.addColorStop(1, "#FFB247"); x.fillStyle = g; x.fillRect(0, 0, W, H * .62);
    const pulse = 1 + .06 * Math.max(0, Math.cos((t % .5) / .5 * Math.PI)) ; x.fillStyle = "#FFD27A"; x.beginPath(); x.arc(W / 2, H * .62, 90 * pulse, Math.PI, 0); x.fill();
    x.save(); x.globalAlpha = .25; x.strokeStyle = "#FFD27A"; x.lineWidth = 3; for (let i = 0; i < 14; i++) { const a = Math.PI + i / 13 * Math.PI; x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * 110 * pulse, H * .62 + Math.sin(a) * 110 * pulse); x.lineTo(W / 2 + Math.cos(a) * 300, H * .62 + Math.sin(a) * 300); x.stroke(); } x.restore();
    x.fillStyle = "#090307"; x.fillRect(0, H * .62, W, H);
    for (let i = 0; i < 10; i++) { x.fillStyle = `rgba(255,178,71,${.5 - i * .045})`; x.fillRect(W / 2 - 80 + i * 6 + Math.sin(t * 4 + i) * 6, H * .64 + i * 12, 160 - i * 12, 3); }
    const step = Math.floor(t / .5); const sx = 80 + step * 70; const sil = L.silhouette(Math.floor(t / .5) * .5, 220, 250, "#090307", { k: "sr" });
    x.drawImage(sil, sx - 110, H * .62 - 236);
    x.save(); x.globalAlpha = .35; x.translate(0, H * .62 * 2 + 14); x.scale(1, -1); x.drawImage(sil, sx - 110, H * .62 - 236); x.restore();
    for (let i = 0; i < 3; i++) { const bx = (t * 120 + i * 140) % (W + 60) - 30; x.strokeStyle = "#090307"; x.lineWidth = 3; x.beginPath(); const wing = Math.sin(t * 12 + i) * 8; x.moveTo(bx - 12, 60 + i * 20 + wing); x.lineTo(bx, 64 + i * 20); x.lineTo(bx + 12, 60 + i * 20 + wing); x.stroke(); }
  } });

  def("swiss-motion", { draw(x, t, W, H) {
    x.fillStyle = "#EAE9E5"; x.fillRect(0, 0, W, H);
    x.strokeStyle = "rgba(17,17,17,.12)"; x.lineWidth = 1; for (let c = 0; c <= 8; c++) { x.beginPath(); x.moveTo(20 + c * 75, 0); x.lineTo(20 + c * 75, H); x.stroke(); }
    const k = E.io(seg(t, .2, .8)); x.fillStyle = "#E30613"; x.fillRect(20, 40, 75 * 3 * k, 26);
    const f = src("plate", t, 225, 270, { key: "swp", filter: "grayscale(1) contrast(1.3)" }); x.drawImage(f, 395, 40 + (1 - E.out(seg(t, .5, 1.1))) * 300);
    const k2 = E.out(seg(t, .7, 1.3)); text(x, "Neue", 20, 170, "900 92px Inter", "#111", { alpha: k2, ls: -4 }); text(x, "Arbeit", 20, 250, "900 92px Inter", "#111", { alpha: E.out(seg(t, 1, 1.6)), ls: -4 });
    text(x, "01", 20, 330, "800 14px Inter", "#E30613"); text(x, "Grid / Type / Signal", 95, 330, "500 14px Inter", "#111", { alpha: E.out(seg(t, 1.6, 2.2)) });
    text(x, "1957", 395, 340, "900 26px Inter", "#111", { alpha: E.out(seg(t, 1.8, 2.3)) });
  } });

  def("text-flash-cuts", { still: .5, draw(x, t, W, H) {
    const words = ["THREE", "WORDS", "CHANGED", "EVERYTHING", "3", "THE", "FIRST", "WAS", "NO."]; const i = Math.min(words.length - 1, Math.floor(t / .38)); const w = words[i];
    const bgs = ["#0A0A0C", "#D4162B", "#F2EFE8"]; const bg = bgs[i % 3]; const fg = bg === "#F2EFE8" ? "#0A0A0C" : bg === "#D4162B" ? "#F2EFE8" : "#F2EFE8";
    x.fillStyle = bg; x.fillRect(0, 0, W, H);
    if (w === "3") { text(x, "3", W / 2, H * .86, "900 360px 'Archivo Black'", "#D4162B", { align: "center" }); text(x, "CHAPTER", 30, 40, "800 14px Inter", "#F2EFE8", { ls: 6 }); }
    else { x.font = "900 120px 'Archivo Black'"; const s = Math.min(1, (W - 40) / x.measureText(w).width); text(x, w, W / 2, H / 2 + 40 * s, `900 ${Math.floor(120 * s)}px 'Archivo Black'`, fg, { align: "center" }); }
    if (i % 2) { x.fillStyle = "#D4162B"; x.fillRect(0, H - 8, W * ((t % .38) / .38), 8); }
  } });

  // ---------- 07 line diagrams ----------
  def("assembly-line-diagram", { draw(x, t, W, H) {
    x.fillStyle = "#F2ECE0"; x.fillRect(0, 0, W, H);
    const navy = "#24345A"; x.strokeStyle = navy; x.lineWidth = 2.5; x.strokeRect(30, 30, 580, 300); x.beginPath(); x.moveTo(30, 180); x.lineTo(610, 180); x.moveTo(225, 30); x.lineTo(225, 330); x.moveTo(420, 30); x.lineTo(420, 330); x.stroke();
    const rooms = ["SORT", "WASH", "PRESS", "CHECK", "PACK", "SHIP"]; rooms.forEach((r, i) => { const X = 30 + (i % 3) * 195, Y = 30 + Math.floor(i / 3) * 150; x.fillStyle = navy; x.beginPath(); x.arc(X + 22, Y + 22, 13, 0, 7); x.fill(); text(x, String(i + 1), X + 22, Y + 27, "800 13px Inter", "#FBF7EE", { align: "center" }); text(x, r, X + 42, Y + 27, "700 13px Inter", navy, { ls: 2 }); });
    // conveyors with moving boxes
    for (const Y of [160, 310]) { x.fillStyle = "#c9c0ad"; x.fillRect(40, Y, 560, 8); for (let i = 0; i < 9; i++) { const bx = 40 + ((t * 60 + i * 64) % 560); x.fillStyle = i % 3 ? "#E8A33D" : "#D9573B"; x.fillRect(bx, Y - 18, 20, 18); x.strokeStyle = navy; x.lineWidth = 1.5; x.strokeRect(bx, Y - 18, 20, 18); } }
    // hopper + pipe + gauge
    x.fillStyle = "#7fa3c9"; x.beginPath(); x.moveTo(280, 60); x.lineTo(360, 60); x.lineTo(335, 110); x.lineTo(305, 110); x.closePath(); x.fill(); x.stroke();
    x.strokeStyle = navy; x.lineWidth = 6; x.beginPath(); x.moveTo(320, 110); x.lineTo(320, 140); x.stroke();
    x.lineWidth = 2; x.beginPath(); x.arc(520, 90, 26, 0, 7); x.stroke(); const a = -Math.PI * .8 + Math.sin(t * 2) * .8 + 1; x.beginPath(); x.moveTo(520, 90); x.lineTo(520 + Math.cos(a) * 20, 90 + Math.sin(a) * 20); x.stroke();
    // tiny workers in caps
    for (let i = 0; i < 4; i++) { const wx = 90 + i * 140, wy = 280 - (i % 2) * 150; const bob = Math.abs(Math.sin(t * 6 + i)) * 3; x.fillStyle = navy; x.fillRect(wx - 5, wy - 22 - bob, 10, 18); x.beginPath(); x.arc(wx, wy - 28 - bob, 6, 0, 7); x.fill(); x.fillStyle = "#D9573B"; x.fillRect(wx - 7, wy - 36 - bob, 14, 5); }
  } });

  def("blueprint", { draw(x, t, W, H) {
    x.fillStyle = "#18336B"; x.fillRect(0, 0, W, H);
    x.strokeStyle = "rgba(231,240,249,.12)"; x.lineWidth = 1; for (let i = 0; i < W; i += 20) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); } for (let i = 0; i < H; i += 20) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const f = src("plate", .3, W, H, { key: "bpp" }); const e = L.masked(L.edgeLayer(f, "#E7F0F9", { th: .25, soft: .15, key: "bp" }), src("person", .3, W, H, { key: "bpm" }), W, H, "bp");
    const k = E.io(seg(t, 0, 2.2)); x.save(); x.beginPath(); x.rect(0, 0, W * k, H); x.clip(); x.drawImage(e, 0, 0); x.restore();
    // dimension lines
    const k2 = seg(t, 1.6, 2.6); x.strokeStyle = "#E7F0F9"; x.lineWidth = 1.2; if (k2 > 0) { x.beginPath(); x.moveTo(250, 340); x.lineTo(250 + 230 * k2, 340); x.moveTo(250, 332); x.lineTo(250, 348); x.moveTo(480, 332); x.lineTo(480, 348); x.stroke(); text(x, "1 820", 365, 334, "700 12px 'Space Mono'", "#E7F0F9", { align: "center", alpha: k2 }); }
    x.beginPath(); x.arc(336, 92, 40, 0, Math.PI * 2 * seg(t, 2, 2.8)); x.stroke(); text(x, "DETAIL A", 384, 70, "700 11px 'Space Mono'", "#E7F0F9", { alpha: seg(t, 2.4, 2.8) });
    x.strokeRect(470, 290, 160, 60); text(x, "DWG 04 · SPEAKER", 478, 310, "700 11px 'Space Mono'", "#E7F0F9"); text(x, "SCALE 1:20  REV B", 478, 330, "400 11px 'Space Mono'", "#E7F0F9");
  } });

  function gear(x, cx, cy, r, teeth, rot, fill, dark) {
    x.save(); x.translate(cx, cy); x.rotate(rot); x.fillStyle = fill; x.beginPath(); for (let i = 0; i < teeth * 2; i++) { const a = i / (teeth * 2) * Math.PI * 2; const R = i % 2 ? r : r + 8; x.lineTo(Math.cos(a) * R, Math.sin(a) * R); x.lineTo(Math.cos(a + Math.PI / teeth) * R, Math.sin(a + Math.PI / teeth) * R); } x.closePath(); x.fill();
    x.fillStyle = dark; x.beginPath(); x.arc(4, 4, r * .72, 0, 7); x.globalAlpha = .25; x.fill(); x.globalAlpha = 1; x.fillStyle = "#F3F0EA"; x.beginPath(); x.arc(0, 0, r * .22, 0, 7); x.fill(); x.restore();
  }
  def("precise-mechanism", { draw(x, t, W, H) {
    x.fillStyle = "#F3F0EA"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#F3F0EA", { amt: .12 });
    const a = t * 1.2; gear(x, 200, 190, 70, 18, a, "#E6B94F", "#000"); gear(x, 200 + 70 + 8 + 38, 190, 38, 10, -a * 1.8 + .15, "#4F9AA6", "#000"); gear(x, 316, 190 - 100, 46, 12, -a * 1.39, "#D9573B", "#000");
    x.strokeStyle = "#8C867D"; x.lineWidth = 6; x.beginPath(); x.moveTo(316, 190); x.lineTo(460 + Math.cos(-a * 1.8) * 30, 190 + Math.sin(-a * 1.8) * 30); x.stroke();
    x.fillStyle = "#DDD8CF"; x.fillRect(470, 150, 120, 80); x.fillStyle = "#4F9AA6"; x.fillRect(470 + (Math.cos(-a * 1.8) + 1) * 30, 165, 40, 50);
    text(x, "drive", 200, 300, "italic 600 16px Fraunces", "#8a6a20", { align: "center" }); text(x, "1 : 1.8", 316, 300, "600 14px 'Space Mono'", "#2f6f78", { align: "center" }); text(x, "piston", 530, 260, "italic 600 16px Fraunces", "#2f6f78", { align: "center" });
    text(x, "How a gear train trades speed for force", 30, 40, "600 20px Fraunces", "#3d3a35");
  } });

  def("teardown", { draw(x, t, W, H) {
    const g = x.createRadialGradient(W / 2, H / 2, 20, W / 2, H / 2, 400); g.addColorStop(0, "#34363A"); g.addColorStop(1, "#0D0E10"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const k = E.io(seg(t, .3, 2.2)); const layers = [["GLASS", "#9fb7c6", .5], ["DISPLAY", "#1a1c20", 1], ["BOARD", "#2f6b4f", 1], ["BATTERY", "#4a4d55", 1], ["FRAME", "#bfc3c9", 1]];
    layers.forEach(([n, c, a], i) => { const off = (i - 2) * 62 * k; x.save(); x.translate(250 + off * .6, 180 + off * .5); x.transform(1, -.35, .9, .45, 0, 0); x.globalAlpha = a; x.fillStyle = c; L.rrect(x, -90, -80, 180, 160, 18); x.fill(); x.globalAlpha = 1; x.strokeStyle = "rgba(255,255,255,.45)"; x.lineWidth = 1.2; x.stroke();
      if (n === "BOARD") { x.fillStyle = "#d9d9d9"; x.fillRect(-60, -40, 40, 30); x.fillStyle = "#111"; x.fillRect(10, -20, 30, 30); }
      if (n === "BATTERY") { x.fillStyle = "#FF6B3D"; x.fillRect(-70, -50, 6, 100); }
      x.restore();
      if (k > .7) { const lx = 250 + off * .6 + 120, ly = 180 + off * .5 - 30; x.strokeStyle = "#FF6B3D"; x.lineWidth = 1; x.beginPath(); x.moveTo(lx - 30, ly + 10); x.lineTo(lx + 40, ly); x.lineTo(480, ly); x.stroke(); text(x, `${String(i + 1).padStart(2, "0")}  ${n}`, 486, ly + 4, "700 12px 'Space Mono'", "#F1EFE9", { alpha: (k - .7) * 3.3 }); } });
    const sw = (t * 200) % 900 - 150; const sg = x.createLinearGradient(sw - 60, 0, sw + 60, 0); sg.addColorStop(0, "rgba(255,255,255,0)"); sg.addColorStop(.5, "rgba(255,255,255,.08)"); sg.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = sg; x.fillRect(0, 0, W, H);
  } });

  const iso = (X, Y, Z) => [320 + (X - Y) * 0.866, 230 + (X + Y) * 0.5 - Z];
  function isoBox(x, X, Y, Z, w, d, h, c, line) {
    const top = [[X, Y, Z + h], [X + w, Y, Z + h], [X + w, Y + d, Z + h], [X, Y + d, Z + h]].map((p) => iso(...p));
    const left = [[X, Y + d, Z], [X + w, Y + d, Z], [X + w, Y + d, Z + h], [X, Y + d, Z + h]].map((p) => iso(...p));
    const right = [[X + w, Y, Z], [X + w, Y + d, Z], [X + w, Y + d, Z + h], [X + w, Y, Z + h]].map((p) => iso(...p));
    const poly = (pts, fill) => { x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.closePath(); x.fillStyle = fill; x.fill(); if (line) { x.strokeStyle = line; x.lineWidth = 1.2; x.stroke(); } };
    poly(left, c[1]); poly(right, c[2]); poly(top, c[0]);
  }
  def("instruction-manual", { draw(x, t, W, H) {
    x.fillStyle = "#FBF9F4"; x.fillRect(0, 0, W, H);
    x.strokeStyle = "#111"; x.lineWidth = 2; x.strokeRect(20, 20, 290, 320); x.strokeRect(330, 20, 290, 320);
    text(x, "1", 36, 60, "800 30px Inter", "#111"); text(x, "2", 346, 60, "800 30px Inter", "#111");
    const W3 = ["#fff", "#e8e4da", "#d6d0c3"];
    x.save(); x.translate(-150, -40); isoBox(x, 0, 0, 0, 120, 70, 14, W3, "#111"); x.restore();
    const k = E.bounce(seg(t, .6, 1.6)); x.save(); x.translate(-150, -40 - (1 - k) * 80); isoBox(x, 10, 10, 14 + 60 * (1 - k), 14, 14, 70, W3, "#111"); isoBox(x, 96, 46, 14 + 60 * (1 - k), 14, 14, 70, W3, "#111"); x.restore();
    if (k < 1) { x.strokeStyle = "#111"; x.lineWidth = 2; x.beginPath(); x.moveTo(170, 70); x.lineTo(170, 120); x.moveTo(162, 110); x.lineTo(170, 122); x.lineTo(178, 110); x.stroke(); }
    x.save(); x.translate(160, -40); isoBox(x, 0, 0, 0, 120, 70, 14, W3, "#111"); isoBox(x, 10, 10, 14, 14, 14, 70, W3, "#111"); isoBox(x, 96, 46, 14, 14, 14, 70, W3, "#111"); const k2 = E.out(seg(t, 1.8, 2.6)); isoBox(x, 0, 0, 84 + 50 * (1 - k2), 120, 70, 10, W3, "#111"); x.restore();
    // screw + count
    x.strokeStyle = "#111"; x.beginPath(); x.arc(500, 290, 12, 0, 7); x.stroke(); x.beginPath(); x.moveTo(492, 290); x.lineTo(508, 290); x.stroke(); text(x, "×4", 520, 296, "700 18px Inter", "#111");
    // tiny person icon
    x.fillStyle = "#111"; x.beginPath(); x.arc(270, 290, 8, 0, 7); x.fill(); x.fillRect(264, 300, 12, 24);
  } });

  def("iso-infographic", { draw(x, t, W, H) {
    x.fillStyle = "#f4efe6"; x.fillRect(0, 0, W, H);
    const T = { a: ["#e9d9c4", "#b89a7a", "#d0b596"], b: ["#9ec1c8", "#5f8a94", "#7ea7b0"], c: ["#f0a36b", "#c46b3b", "#dc8752"] };
    isoBox(x, -150, -100, 0, 300, 220, 10, T.a, "#231A2C");
    const open = E.io(seg(t, .8, 1.8));
    isoBox(x, -120, -70, 10, 90, 80, 70, T.b, "#231A2C"); isoBox(x, 0, -70, 10 + open * 40, 90, 80, 50, T.c, "#231A2C"); if (open > 0) isoBox(x, 10, -60, 10, 70, 60, 20 + open * 10, ["#fff3dc", "#d8c7a6", "#e9dcc0"], "#231A2C");
    isoBox(x, -120, 40, 10, 210, 40, 30, T.b, "#231A2C");
    for (let i = 0; i < 6; i++) { const on = t > 1.6 + i * .2; x.fillStyle = on ? "#231A2C" : "rgba(35,26,44,.15)"; const px = 470 + (i % 3) * 30, py = 120 + Math.floor(i / 3) * 50; x.beginPath(); x.arc(px, py, 6, 0, 7); x.fill(); x.fillRect(px - 6, py + 8, 12, 22); }
    text(x, "6 in 10 jobs", 470, 240, "700 16px Inter", "#231A2C"); text(x, "start in small firms", 470, 260, "400 13px Inter", "#231A2C");
    x.strokeStyle = "#231A2C"; x.lineWidth = 1; x.beginPath(); x.moveTo(380, 160); x.lineTo(455, 130); x.stroke(); text(x, "WAREHOUSE", 60, 50, "700 12px Inter", "#231A2C", { ls: 3 });
  } });

  def("hardcore-info", { draw(x, t, W, H) {
    x.fillStyle = "#F6F5F0"; x.fillRect(0, 0, W, H); x.strokeStyle = "#dedcd3"; x.lineWidth = .7; for (let i = 0; i < W; i += 12) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); } for (let i = 0; i < H; i += 12) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const cx = 300, rot = t * .4; const k = E.io(seg(t, .4, 1.8));
    // cylinder (engine) in three line weights with a hatched cut face
    x.strokeStyle = "#1a1a1a"; x.lineWidth = 2.6; x.beginPath(); x.ellipse(cx, 100, 120, 34, 0, 0, Math.PI * 2); x.stroke(); x.beginPath(); x.moveTo(cx - 120, 100); x.lineTo(cx - 120, 280); x.moveTo(cx + 120, 100); x.lineTo(cx + 120, 280); x.stroke(); x.beginPath(); x.ellipse(cx, 280, 120, 34, 0, 0, Math.PI); x.stroke();
    x.save(); x.beginPath(); x.moveTo(cx, 100); x.lineTo(cx + 120 * k, 100); x.lineTo(cx + 120 * k, 280); x.lineTo(cx, 314); x.closePath(); x.clip(); x.lineWidth = .8; for (let i = -400; i < 400; i += 7) { x.beginPath(); x.moveTo(cx + i, 80); x.lineTo(cx + i + 260, 340); x.stroke(); } x.restore();
    x.lineWidth = 1.4; const py = 160 + Math.sin(rot * 6) * 40; x.strokeRect(cx - 80, py, 160, 50); x.beginPath(); x.moveTo(cx, py + 50); x.lineTo(cx + Math.sin(rot * 6) * 30, 300); x.stroke();
    x.lineWidth = .8; x.setLineDash([6, 4]); x.beginPath(); x.moveTo(cx, 50); x.lineTo(cx, 340); x.stroke(); x.setLineDash([]);
    x.beginPath(); x.moveTo(cx - 120, 330); x.lineTo(cx + 120, 330); x.stroke(); text(x, "Ø 86.0", cx, 346, "600 11px 'Space Mono'", "#1a1a1a", { align: "center" });
    text(x, "SECTION A–A", 470, 60, "700 13px 'Space Mono'", "#1a1a1a"); text(x, "piston, crank", 470, 80, "400 12px 'Space Mono'", "#666");
  } });

  def("pen-plotter", { draw(x, t, W, H) {
    x.fillStyle = "#07080B"; x.fillRect(0, 0, W, H);
    const g = x.createRadialGradient(330, 170, 20, 330, 170, 330); g.addColorStop(0, "rgba(255,198,142,.55)"); g.addColorStop(1, "rgba(255,184,120,0)");
    x.save(); x.translate(330, 190); x.transform(1, 0, -.25, .78, 0, 0); x.fillStyle = "#F1ECDF"; x.fillRect(-230, -150, 460, 300);
    // data being drawn
    const k = E.io(seg(t, 0, 3.2)); const pts = Array.from({ length: 60 }, (_, i) => [-200 + i * 400 / 59, 60 - (Math.sin(i * .25) * 40 + i * 1.6 + L.noise2(i, 1) * 18)]);
    x.strokeStyle = "#c33"; x.lineWidth = 1.6; x.beginPath(); const n = Math.floor(pts.length * k); pts.slice(0, n).forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.stroke();
    x.strokeStyle = "#2456D6"; x.lineWidth = 1; x.beginPath(); x.moveTo(-200, 100); x.lineTo(200, 100); x.moveTo(-200, 100); x.lineTo(-200, -120); x.stroke();
    for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(-200 + i * 50, 100); x.lineTo(-200 + i * 50, 106); x.stroke(); }
    const [hx, hy] = pts[Math.max(0, n - 1)]; x.fillStyle = "#555"; x.fillRect(-230, hy - 6, 460, 12); x.fillStyle = "#222"; x.fillRect(hx - 12, hy - 14, 24, 28); x.restore();
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    text(x, "PLOT 12 / 40 · TEMPERATURE, 1900–2020", 20, H - 16, "700 11px 'Space Mono'", "#FFC68E");
  } });

  // ---------- 08 cartoons ----------
  def("rubber-hose", { draw(x, t, W, H) {
    const beat = Math.abs(Math.sin(t * Math.PI * 2)); const sq = 1 + beat * .04;
    x.fillStyle = "#e8e2d4"; x.fillRect(0, 0, W, H);
    const f = src("plate", t12(t), W, H, { filter: "grayscale(1) contrast(1.6) brightness(1.1)" });
    const toon = L.mapPx(f, (d, i) => { const v = L.lum(d, i); const c = v < 70 ? 18 : v < 150 ? 140 : 238; d[i] = d[i + 1] = d[i + 2] = c; });
    x.save(); x.translate(W / 2, H); x.scale(1 / sq, sq); x.translate(-W / 2, -H); x.drawImage(toon, 0, 0); x.drawImage(L.edgeLayer(f, "#111", { th: .25, soft: .1, key: "rh" }), 0, 0); x.restore();
    // music notes swinging
    for (let i = 0; i < 3; i++) { const nx = 80 + i * 40 + Math.sin(t * 4 + i) * 10, ny = 80 - ((t * 40 + i * 30) % 60); text(x, "♪", nx, ny + 60, "700 34px serif", "#111"); }
    const r = rng(Math.floor(t * 24)); L.grain(x, W, H, .4, t * 24); if (r() < .3) { x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(r() * W, 0, 1.5, H); }
    x.save(); x.fillStyle = "#000"; x.beginPath(); x.rect(0, 0, W, H); x.ellipse(W / 2, H / 2, W * .52, H * .56, 0, 0, Math.PI * 2, true); x.fill("evenodd"); x.restore();
    L.vignette(x, W, H, .5);
  } });

  def("cel-anime-80s", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#1a0b3a"); g.addColorStop(.6, "#7b2c8a"); g.addColorStop(1, "#ff7a9a"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const r = rng(2); for (let i = 0; i < 16; i++) { const bx = r() * W, bw = 20 + r() * 40, bh = 60 + r() * 140; x.fillStyle = "#1a0f2e"; x.fillRect(bx, H - bh, bw, bh); for (let k = 0; k < 8; k++) { x.fillStyle = r() < .5 ? "#ffd36b" : "#5ee8ff"; x.fillRect(bx + 4 + r() * (bw - 8), H - bh + 8 + r() * (bh - 16), 3, 3); } }
    x.save(); x.filter = "blur(3px)"; x.strokeStyle = "#ff3cac"; x.lineWidth = 3; x.beginPath(); x.moveTo(0, 230); x.lineTo(W, 210); x.stroke(); x.restore();
    const tt = Math.floor(t * 8) / 8; // limited animation
    const f = src("plate", tt, W, H, { key: "cel", filter: "saturate(1.5)" }); const s = src("person", tt, W, H, { key: "celm" });
    const cel = L.palette(f, ["#2a1d38", "#6b3a3a", "#b8745a", "#e9b796", "#f4eef6", "#4a4a7a", "#8f8fc0", "#1a1426"]);
    x.save(); x.filter = "blur(3px)"; x.drawImage(L.silhouette(tt, W, H, "#7ff0ff", { k: "celr" }), -6, -2); x.restore();
    x.drawImage(L.masked(cel, s, W, H, "cel"), 0, 0);
    x.drawImage(L.masked(L.edgeLayer(f, "#1a0b20", { th: .3, soft: .1, key: "cel" }), s, W, H, "cele"), 0, 0);
    // backlit rim
    L.grain(x, W, H, .2, t * 12);
    text(x, "EPISODE 4", W - 20, 40, "italic 900 22px Oswald", "#ffd36b", { align: "right", ls: 3 });
  } });

  def("comic-history", { draw(x, t, W, H) {
    x.fillStyle = "#9fc6d9"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#9fc6d9", { amt: .2 });
    x.strokeStyle = "rgba(255,255,255,.4)"; x.lineWidth = 1; for (let i = 0; i < W; i += 40) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); }
    const land = (pts, c) => { x.fillStyle = c; x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.closePath(); x.fill(); x.strokeStyle = "#7A5A1E"; x.lineWidth = 1.5; x.stroke(); };
    land([[60, 80], [260, 60], [330, 140], [300, 260], [160, 300], [70, 220]], "#FFF1BF"); land([[360, 100], [560, 90], [590, 220], [470, 300], [380, 240]], "#FFF1BF");
    // a patch of coloured paper slapped on, then torn
    const k = E.back(seg(t, .5, .9)); const torn = t > 2.6; if (!torn) { x.save(); x.translate(200, 170); x.rotate(-.1); x.scale(k, k); x.fillStyle = "#D9B158"; x.fillRect(-60, -50, 130, 100); x.restore(); }
    else { x.save(); x.translate(200 + (t - 2.6) * 300, 170 - (t - 2.6) * 200); x.rotate((t - 2.6) * 3); x.fillStyle = "#D9B158"; x.fillRect(-60, -50, 130, 100); x.restore(); }
    // felt puppets
    const puppet = (px, py, c, hat) => { const bob = Math.sin(t * 5 + px) * 4; x.fillStyle = c; L.rrect(x, px - 18, py - 40 + bob, 36, 50, 8); x.fill(); x.fillStyle = "#f2d2b0"; x.beginPath(); x.arc(px, py - 54 + bob, 15, 0, 7); x.fill(); x.fillStyle = "#111"; x.fillRect(px - 6, py - 58 + bob, 3, 3); x.fillRect(px + 4, py - 58 + bob, 3, 3); x.fillStyle = hat; x.fillRect(px - 16, py - 74 + bob, 32, 8); x.fillRect(px - 10, py - 86 + bob, 20, 14); };
    puppet(150 + Math.sin(t) * 20, 260, "#3a5a9a", "#222"); puppet(470, 250, "#a33", "#7A5A1E");
    text(x, "1848", 560, 50, "900 30px 'Archivo Black'", "#7A5A1E", { align: "right" });
  } });

  def("manga-panels", { draw(x, t, W, H) {
    x.fillStyle = "#F3F0E8"; x.fillRect(0, 0, W, H);
    const panels = [[10, 10, 300, 200], [320, 10, 310, 120], [320, 140, 310, 210], [10, 220, 300, 130]];
    const f = src("plate", t12(t), W, H, { filter: "grayscale(1) contrast(1.4)" });
    const ink = L.mapPx(f, (d, i, X, Y) => { const v = L.lum(d, i); let c = v < 70 ? 18 : v < 165 ? (((X + Y) % 4 === 0) || (X % 4 === 0 && Y % 4 === 2) ? 18 : 243) : 243; d[i] = d[i + 1] = d[i + 2] = c; });
    panels.forEach(([px, py, pw, ph], i) => { const k = E.out(seg(t, i * .5, i * .5 + .2)); if (k <= 0) return; x.save(); x.translate((1 - k) * (i % 2 ? 60 : -60), 0); x.beginPath(); x.rect(px, py, pw, ph); x.clip();
      if (i === 0) x.drawImage(ink, -170, -40, W * 1.4, H * 1.4); else if (i === 2) { x.drawImage(ink, 120, -20, W * 1.1, H * 1.1); } else { x.fillStyle = "#F3F0E8"; x.fillRect(px, py, pw, ph); x.strokeStyle = "#121212"; x.lineWidth = 1.2; for (let a = 0; a < 80; a++) { const ang = a / 80 * Math.PI * 2; x.beginPath(); x.moveTo(px + pw / 2 + Math.cos(ang) * 30, py + ph / 2 + Math.sin(ang) * 30); x.lineTo(px + pw / 2 + Math.cos(ang) * 400, py + ph / 2 + Math.sin(ang) * 400); x.stroke(); } }
      x.restore(); x.strokeStyle = "#121212"; x.lineWidth = 4; x.strokeRect(px, py, pw, ph); });
    if (t > .5) text(x, "ドン", 475, 90, "900 54px 'Noto Serif SC'", "#F03C1E", { align: "center", stroke: ["#121212", 4], rot: -.15 });
    if (t > 1.5) { x.fillStyle = "#fff"; x.strokeStyle = "#121212"; x.lineWidth = 2; x.beginPath(); x.ellipse(160, 280, 110, 40, 0, 0, 7); x.fill(); x.stroke(); text(x, "This changes everything.", 160, 286, "700 16px 'Patrick Hand'", "#121212", { align: "center" }); }
  } });

  def("midcentury-toon", { draw(x, t, W, H) {
    x.fillStyle = "#f0e6cf"; x.fillRect(0, 0, W, H);
    x.fillStyle = "#e2a93b"; x.beginPath(); x.ellipse(140, 120, 120, 80, .3, 0, 7); x.fill(); x.fillStyle = "#5fa39a"; x.fillRect(420, 60, 160, 200); x.fillStyle = "#e0806a"; x.beginPath(); x.moveTo(300, 360); x.lineTo(420, 140); x.lineTo(540, 360); x.fill();
    x.strokeStyle = "#2b2420"; x.lineWidth = 2; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(440 + i * 24, 80); x.lineTo(440 + i * 24, 240); x.stroke(); } // UPA wall
    const tt = Math.floor(t * 6) / 6; const f = src("plate", tt, W, H, { key: "mct" }); const s = src("person", tt, W, H, { key: "mcm" });
    const flat = L.masked(L.palette(f, ["#f0e6cf", "#2b2420", "#e0806a", "#5fa39a", "#e2a93b", "#8a6a52"]), s, W, H, "mc");
    x.drawImage(flat, 5, 4); // colour printed off its line
    const line = L.masked(L.edgeLayer(f, "#2b2420", { th: .3, soft: .1, rand: true, seed: 3, break: .3, key: "mc" }), s, W, H, "mce"); x.drawImage(line, 0, 0);
    text(x, "Follow along!", 40, 330, "italic 900 30px Fraunces", "#2b2420");
  } });

  def("scifi-toon", { draw(x, t, W, H) {
    x.fillStyle = "#2a1f4a"; x.fillRect(0, 0, W, H);
    // glowing portal swirl
    x.save(); x.translate(170, 170); for (let i = 0; i < 18; i++) { x.rotate(.35 + t * .1); x.strokeStyle = i % 2 ? "#8cff5a" : "#3fd36b"; x.lineWidth = 10 - i * .4; x.beginPath(); x.arc(0, 0, 20 + i * 6, 0, 4); x.stroke(); } x.restore();
    x.save(); x.globalCompositeOperation = "screen"; const g = x.createRadialGradient(170, 170, 10, 170, 170, 160); g.addColorStop(0, "rgba(140,255,90,.6)"); g.addColorStop(1, "rgba(140,255,90,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore();
    const f = src("plate", t12(t), W, H, { key: "sft", dx: 90 }); const s = src("person", t12(t), W, H, { key: "sfm", dx: 90 });
    x.drawImage(L.masked(L.palette(f, ["#c9a27a", "#2a2a3a", "#e9e4f0", "#5a4a6a", "#8a6a50"]), s, W, H, "sf"), 0, 0);
    const j = Math.floor(t * 12) % 3; x.drawImage(L.masked(L.edgeLayer(f, "#0d0a14", { th: .2, soft: .08, key: "sf" }), s, W, H, "sfe"), j - 1, (j % 2) - .5); // boiling thick outline
    x.drawImage(L.masked(L.edgeLayer(f, "#0d0a14", { th: .2, soft: .08, key: "sf2" }), s, W, H, "sfe2"), -(j - 1), .5);
    text(x, "...wubba what?", 450, 60, "700 20px 'Patrick Hand'", "#e9e4f0");
  } });

  // ---------- 09 games ----------
  def("pixel-rpg", { draw(x, t, W, H) {
    const lo = src("plate", t12(t), 160, 90, { key: "rpg", filter: "saturate(1.4) contrast(1.2)" });
    const pal = L.palette(lo, ["#0f0f1b", "#2c2a4a", "#5a4e7a", "#8a7fa8", "#e8dcc8", "#c58a5a", "#7a4a3a", "#3a6a5a", "#6ab0a0", "#f0d070", "#b04040", "#1d3a64"]);
    x.imageSmoothingEnabled = false; x.drawImage(pal, 0, 0, W, H);
    // dialogue box with typed text
    x.fillStyle = "#101848"; x.fillRect(16, H - 100, W - 32, 86); x.strokeStyle = "#e8e8f8"; x.lineWidth = 4; x.strokeRect(20, H - 96, W - 40, 78);
    writeOn(x, "MARCUS: The office is", 36, H - 64, "400 14px 'Press Start 2P'", "#fff", seg(t, .2, 1.6));
    writeOn(x, "open again. Ready?", 36, H - 38, "400 14px 'Press Start 2P'", "#fff", seg(t, 1.6, 2.6));
    if (t > 2.6 && Math.floor(t * 4) % 2) text(x, "▼", W - 50, H - 26, "400 12px 'Press Start 2P'", "#fff");
    x.fillStyle = "#101848"; x.fillRect(16, 14, 150, 30); x.strokeStyle = "#e8e8f8"; x.lineWidth = 3; x.strokeRect(18, 16, 146, 26); text(x, "HP 42/42", 30, 36, "400 12px 'Press Start 2P'", "#f0d070");
  } });

  def("game-show", { draw(x, t, W, H) {
    x.save(); x.translate(W / 2, H / 2); x.rotate(t * .5); for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? "#FFB870" : "#ff6fa8"; x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 600, i / 16 * Math.PI * 2, (i + 1) / 16 * Math.PI * 2); x.fill(); } x.restore();
    const hit = Math.floor(t / .5); const k = (t % .5) / .5; const sc = 1 + Math.max(0, .12 - k * .3);
    const f = src("plate", t12(t), W, H, { key: "gsp" }); const s = src("person", t12(t), W, H, { key: "gsm" }); const flat = L.masked(L.posterize(f, 4), s, W, H, "gs");
    x.save(); x.translate(W / 2, H); x.scale(sc, sc); x.translate(-W / 2, -H);
    for (const [dx, dy] of [[-5, 0], [5, 0], [0, -5], [0, 5], [-4, -4], [4, 4], [-4, 4], [4, -4]]) x.drawImage(L.silhouette(t12(t), W, H, "#1b1b1b", { k: "gso" }), dx, dy);
    x.drawImage(flat, 0, 0); x.restore();
    const word = ["GREAT!", "PERFECT!", "COMBO x3", "PERFECT!"][hit % 4];
    x.save(); x.translate(150, 90); x.rotate(-.12); const ps = E.back(Math.min(1, k * 3)); x.scale(ps, ps); text(x, word, 0, 0, "400 46px Bungee", "#FFE14D", { align: "center", stroke: ["#1b1b1b", 8] }); x.restore();
    x.fillStyle = "#1b1b1b"; L.rrect(x, W - 150, 20, 130, 40, 20); x.fill(); text(x, String(1200 + hit * 350), W - 85, 48, "400 22px Bungee", "#fff", { align: "center" });
  } });

  def("hd-2d", { draw(x, t, W, H) {
    x.drawImage(src("bg", t, W, H, { key: "hdb", zoom: 1.2, filter: "blur(2.5px) saturate(1.3) brightness(.9)" }), 0, 0);
    // tilt-shift band sharp + bloom + fog
    x.save(); x.beginPath(); x.rect(0, 140, W, 110); x.clip(); x.drawImage(src("bg", t, W, H, { key: "hdbs", zoom: 1.2, filter: "saturate(1.3) brightness(.9)" }), 0, 0); x.restore();
    const fog = x.createLinearGradient(0, 0, 0, H); fog.addColorStop(0, "rgba(255,220,180,.35)"); fog.addColorStop(.5, "rgba(255,220,180,0)"); fog.addColorStop(1, "rgba(40,30,60,.4)"); x.fillStyle = fog; x.fillRect(0, 0, W, H);
    // pixel sprite of the presenter, crisp
    const sp = L.masked(L.posterize(src("plate", t12(t), 128, 72, { key: "hds", filter: "saturate(1.3)" }), 5), src("person", t12(t), 128, 72, { key: "hdm" }), 128, 72, "hd");
    x.imageSmoothingEnabled = false; x.drawImage(sp, 0, 0, W, H); x.imageSmoothingEnabled = true;
    x.save(); x.globalCompositeOperation = "screen"; const b = x.createRadialGradient(470, 80, 10, 470, 80, 200); b.addColorStop(0, "rgba(255,210,140,.5)"); b.addColorStop(1, "rgba(255,210,140,0)"); x.fillStyle = b; x.fillRect(0, 0, W, H); x.restore();
    for (let i = 0; i < 20; i++) { const px = (i * 53 + t * 20) % W, py = (i * 37 + t * 8) % H; x.fillStyle = "rgba(255,240,200,.7)"; x.fillRect(px, py, 2, 2); }
  } });

  def("microgame", { draw(x, t, W, H) {
    const cut = Math.floor(t / 1.2); const cols = [["#2A0F5C", "#FF2E88"], ["#FFC928", "#2A0F5C"], ["#1FD1D1", "#2A0F5C"]][cut % 3];
    x.fillStyle = cols[0]; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 12; i++) { x.fillStyle = cols[1]; x.globalAlpha = .18; x.beginPath(); x.arc((i * 97) % W, (i * 61) % H, 30, 0, 7); x.fill(); } x.globalAlpha = 1;
    const word = ["DODGE!", "CATCH!", "TAP!"][cut % 3]; const k = (t % 1.2) / 1.2;
    x.save(); x.translate(W / 2, 90); const s = E.back(Math.min(1, k * 5)); x.scale(s, s); x.rotate(Math.sin(t * 20) * .03); text(x, word, 0, 20, "400 64px Bungee", "#fff", { align: "center", stroke: [cols[1] === "#2A0F5C" ? "#2A0F5C" : "#2A0F5C", 10] }); x.restore();
    const f = src("plate", t12(t), W, H, { key: "mgp" }); const sm = src("person", t12(t), W, H, { key: "mgm" });
    x.drawImage(L.masked(L.posterize(f, 3), sm, W, H, "mg"), 180, 100, W * .7, H * .7);
    x.fillStyle = "#fff"; x.fillRect(40, H - 30, W - 80, 14); x.fillStyle = "#FF2E88"; x.fillRect(40, H - 30, (W - 80) * (1 - k), 14);
    text(x, "💣", 40 + (W - 80) * (1 - k), H - 14, "24px 'Noto Color Emoji'", null);
  } });

  // ---------- 10 film & tape ----------
  def("silent-film", { still: 1.3, draw(x, t, W, H) {
    // velvet curtains
    const cg = x.createLinearGradient(0, 0, 60, 0); cg.addColorStop(0, "#3a0508"); cg.addColorStop(.5, "#8a1018"); cg.addColorStop(1, "#4a060a"); x.fillStyle = "#200204"; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 4; i++) { x.fillStyle = cg; x.save(); x.translate(i * 22, 0); x.fillRect(0, 0, 22, H); x.restore(); x.save(); x.translate(W - 22 - i * 22, 0); x.fillRect(0, 0, 22, H); x.restore(); }
    const r = rng(Math.floor(t * 18)); const gw = 4 / 3 * (H - 30), gx = (W - gw) / 2 + (r() - .5) * 3, gy = 15 + (r() - .5) * 3;
    const inter = t > 2.1;
    if (!inter) { const f = src("plate", Math.floor(t * 16) / 16, gw, H - 30, { key: "slf", filter: `grayscale(1) sepia(.25) contrast(1.35) brightness(${.9 + r() * .2})` }); x.drawImage(f, gx, gy); }
    else { x.fillStyle = "#0b0a08"; x.fillRect(gx, gy, gw, H - 30); x.strokeStyle = "#d8d0bc"; x.lineWidth = 2; x.strokeRect(gx + 20, gy + 20, gw - 40, H - 70); x.strokeRect(gx + 26, gy + 26, gw - 52, H - 82);
      text(x, "“And so the city", W / 2, H / 2 - 6, "italic 700 28px 'Playfair Display'", "#e8e0cc", { align: "center" }); text(x, "went back to work.”", W / 2, H / 2 + 30, "italic 700 28px 'Playfair Display'", "#e8e0cc", { align: "center" }); }
    x.save(); x.beginPath(); x.rect(gx, gy, gw, H - 30); x.clip(); L.grain(x, W, H, .45, t * 18); for (let i = 0; i < 2; i++) if (r() < .6) { x.fillStyle = "rgba(255,255,255,.35)"; x.fillRect(gx + r() * gw, gy, 1, H); } L.vignette(x, W, H, .7, "0,0,0", .3); x.restore();
  } });

  def("ascii-crt", { draw(x, t, W, H) {
    x.fillStyle = "#020a04"; x.fillRect(0, 0, W, H);
    const cols = 80, rows = 34; const f = src("plate", t12(t), cols, rows, { key: "asc", filter: "contrast(1.5) brightness(1.5)" }); const d = L.data(f).data;
    const ramp = " .:-=+*#%@"; x.font = "700 10px 'Space Mono'"; x.fillStyle = "#4DFF88"; x.shadowColor = "#4DFF88"; x.shadowBlur = 6;
    const cw = W / cols, ch = H / rows;
    for (let r = 0; r < rows; r++) { let line = ""; for (let c = 0; c < cols; c++) { const v = L.lum(d, (r * cols + c) * 4) / 255; line += ramp[Math.min(ramp.length - 1, Math.floor(v * ramp.length))]; } x.fillText(line, 2, (r + 1) * ch - 2); }
    x.shadowBlur = 0; L.scanlines(x, W, H, .35, 3);
    const k = (t * 40) % H; x.fillStyle = "rgba(77,255,136,.06)"; x.fillRect(0, k, W, 30);
    x.save(); x.fillStyle = "#000"; x.beginPath(); x.rect(0, 0, W, H); x.roundRect(8, 8, W - 16, H - 16, 40); x.fill("evenodd"); x.restore();
    L.vignette(x, W, H, .6);
    text(x, "> run portrait.exe" + (Math.floor(t * 3) % 2 ? "_" : ""), 24, 32, "700 14px 'Space Mono'", "#8DFFB0");
  } });

  def("double-exposure", { draw(x, t, W, H) {
    x.fillStyle = "#F5E6CC"; x.fillRect(0, 0, W, H);
    const g = x.createLinearGradient(0, H, 0, 0); g.addColorStop(0, "rgba(255,161,82,.35)"); g.addColorStop(1, "rgba(255,219,158,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const sil = src("person", .8, W, H, { key: "dxs", zoom: 1.05 });
    const city = src("city", t, W, H, { key: "dxc", filter: "contrast(1.2) sepia(.5) saturate(1.3)", zoom: 1 + t * .04 });
    const inside = L.masked(city, sil, W, H, "dx");
    x.save(); x.globalAlpha = .95; x.drawImage(inside, 0, 0); x.restore();
    x.save(); x.globalAlpha = .28; x.globalCompositeOperation = "multiply"; x.drawImage(L.masked(src("plate", .8, W, H, { key: "dxp", filter: "grayscale(1) contrast(1.5) brightness(1.2)", zoom: 1.05 }), sil, W, H, "dxf"), 0, 0); x.restore();
    text(x, "THE CITY IN HIM", 40, 320, "400 30px 'Instrument Serif'", "#7a4a2a", { ls: 4 });
  } });

  def("backrooms", { draw(x, t, W, H) {
    const r = rng(Math.floor(t * 24)); const wob = Math.sin(t * 2) * 3;
    const f = src("bg", t, W, H, { key: "brb", zoom: 1.15, dx: wob, filter: "sepia(.6) saturate(1.3) hue-rotate(-10deg) brightness(1.05) contrast(.9)" });
    x.drawImage(f, 0, 0); x.save(); x.globalCompositeOperation = "screen"; x.globalAlpha = .25; x.drawImage(f, 3, 0); x.restore();
    x.fillStyle = "rgba(213,189,102,.18)"; x.fillRect(0, 0, W, H);
    L.grain(x, W, H, .3, t * 24, { mono: false });
    const ty = (t * 70) % (H + 40) - 20; x.fillStyle = "rgba(255,255,255,.12)"; x.fillRect(0, ty, W, 8); for (let i = 0; i < 6; i++) x.fillRect(0, ty + 10 + i * 2, W * r(), 1);
    L.scanlines(x, W, H, .15, 2);
    text(x, "PLAY ▶", 26, 36, "400 26px VT323", "#fff", { shadow: ["#000", 2] }); text(x, "SP", W - 26, 36, "400 26px VT323", "#fff", { align: "right" });
    const s = 12 + Math.floor(t); text(x, `OCT 14 1998`, 26, H - 44, "400 26px VT323", "#fff", { shadow: ["#000", 2] }); text(x, `3:12:${String(s).padStart(2, "0")} AM`, 26, H - 18, "400 26px VT323", "#fff", { shadow: ["#000", 2] });
  } });

  def("scratch-film", { draw(x, t, W, H) {
    x.fillStyle = "#050403"; x.fillRect(0, 0, W, H);
    const tint = ["#1FB39A", "#e0703a", "#c93a6a"][Math.floor(t / .7) % 3];
    const f = src("plate", Math.floor(t * 8) / 8, W - 80, H, { key: "scf" });
    const e = L.edgeLayer(f, "#FFF4DC", { th: .22, soft: .12, rand: true, seed: Math.floor(t * 12), break: .45, key: "sc" });
    x.save(); x.globalAlpha = .35; x.fillStyle = tint; x.fillRect(40, 0, W - 80, H); x.restore();
    const j = Math.floor(t * 12) % 3; x.drawImage(e, 40 + j - 1, (j % 2)); x.save(); x.globalCompositeOperation = "screen"; x.filter = "blur(2px)"; x.globalAlpha = .6; x.drawImage(e, 40, 0); x.restore();
    // sprockets
    for (let y = -20 + (t * 200) % 40; y < H; y += 40) { x.fillStyle = "#1a1410"; x.fillRect(0, 0, 40, H); x.fillRect(W - 40, 0, 40, H); }
    for (let y = -20 + (t * 200) % 40; y < H; y += 40) { x.fillStyle = "#050403"; L.rrect(x, 12, y, 16, 22, 3); x.fill(); L.rrect(x, W - 28, y, 16, 22, 3); x.fill(); }
    const r = rng(Math.floor(t * 12)); for (let i = 0; i < 4; i++) { x.strokeStyle = "rgba(255,244,220,.6)"; x.lineWidth = 1; x.beginPath(); const sx = 40 + r() * (W - 80); x.moveTo(sx, 0); x.lineTo(sx + (r() - .5) * 30, H); x.stroke(); }
  } });
})();
