// Film looks 11-15: screens, light & lines, 3D & miniature, instruments, data & maps.
(() => {
  const { src, text, E, seg, clamp, lerp, rng, hex } = L;
  const def = (k, o) => (LOOKS[k] = { orient: "h", ...o });
  const t12 = (t) => Math.floor(t * 12) / 12;
  const writeOn = (x, s, X, Y, font, color, k, o = {}) => text(x, L.typed(s, k), X, Y, font, color, o);
  const iso = (X, Y, Z, ox = 320, oy = 230) => [ox + (X - Y) * 0.866, oy + (X + Y) * 0.5 - Z];
  function isoBox(x, X, Y, Z, w, d, h, c, line, ox, oy) {
    const P = (a, b, cc) => iso(a, b, cc, ox, oy);
    const top = [[X, Y, Z + h], [X + w, Y, Z + h], [X + w, Y + d, Z + h], [X, Y + d, Z + h]].map((p) => P(...p));
    const left = [[X, Y + d, Z], [X + w, Y + d, Z], [X + w, Y + d, Z + h], [X, Y + d, Z + h]].map((p) => P(...p));
    const right = [[X + w, Y, Z], [X + w, Y + d, Z], [X + w, Y + d, Z + h], [X + w, Y, Z + h]].map((p) => P(...p));
    const poly = (pts, fill) => { x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.closePath(); x.fillStyle = fill; x.fill(); if (line) { x.strokeStyle = line; x.lineWidth = 1.2; x.stroke(); } };
    poly(left, c[1]); poly(right, c[2]); poly(top, c[0]);
  }

  // ---------- 11 screens ----------
  def("one-bit-dither", { draw(x, t, W, H) {
    const z = 1 + t * .05; x.drawImage(L.dither(src("plate", t12(t), W, H, { zoom: z, filter: "contrast(1.2)" }), "#16161A", "#E9E6D6", { contrast: 1.4, bias: .05 }), 0, 0);
    x.fillStyle = "#16161A"; x.fillRect(0, 0, W, 26); text(x, "SYSTEM 1  ·  portrait.pict", 10, 18, "700 12px 'Space Mono'", "#E9E6D6");
  } });

  def("dark-keynote", { draw(x, t, W, H) {
    const g = x.createRadialGradient(W * .5, -40, 20, W * .5, H * .3, 520); g.addColorStop(0, "#1c1f26"); g.addColorStop(1, "#050507"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.strokeStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < W; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); } for (let i = 0; i < H; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const k = E.out(seg(t, .2, 1)); text(x, "Meet Flow.", W / 2, 80 - (1 - k) * 20, "800 40px Inter", `rgba(255,255,255,${k})`, { align: "center", ls: -1 });
    text(x, "Your week of content, in one click.", W / 2, 108, "400 15px Inter", `rgba(180,180,190,${E.out(seg(t, .5, 1.2))})`, { align: "center" });
    const k2 = E.out(seg(t, .8, 1.8)); x.save(); x.translate(W / 2, 230 + (1 - k2) * 40); x.globalAlpha = k2; x.rotate(-.02 * (1 - k2));
    x.shadowColor = "rgba(183,243,74,.25)"; x.shadowBlur = 40; x.fillStyle = "#121318"; L.rrect(x, -200, -80, 400, 170, 16); x.fill(); x.shadowBlur = 0; x.strokeStyle = "rgba(255,255,255,.1)"; x.stroke();
    ["Script", "Edit", "Post"].forEach((s, i) => { x.fillStyle = i === Math.floor(t * 1.2) % 3 ? "rgba(183,243,74,.15)" : "rgba(255,255,255,.04)"; L.rrect(x, -180, -60 + i * 44, 240, 34, 8); x.fill(); text(x, s, -164, -38 + i * 44, "600 14px Inter", "#e8e8ee"); });
    x.fillStyle = "#B7F34A"; L.rrect(x, 80, 40, 100, 34, 17); x.fill(); text(x, "Run", 130, 62, "700 14px Inter", "#0a0a0a", { align: "center" }); x.restore();
    x.fillStyle = "#8B7CFF"; x.beginPath(); x.arc(70, 300, 3, 0, 7); x.fill();
  } });

  def("desktop-flythrough", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, "#efe2c8"); g.addColorStop(1, "#d9c6a4"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.save(); x.globalAlpha = .25; x.fillStyle = "#fff8e8"; x.beginPath(); x.moveTo(0, 0); x.lineTo(260, 0); x.lineTo(80, H); x.lineTo(0, H); x.fill(); x.restore(); // sunlight
    const pan = -t * 40; x.save(); x.translate(pan, 0);
    const card = (X, Y, rot, title, kind) => { x.save(); x.translate(X, Y); x.rotate(rot); x.shadowColor = "rgba(60,40,20,.3)"; x.shadowBlur = 12; x.shadowOffsetY = 6; x.fillStyle = "#FCFBFF"; x.fillRect(0, 0, 200, 140); x.shadowBlur = 0; x.fillStyle = "#E7E4F3"; x.fillRect(0, 0, 200, 20); text(x, title, 8, 14, "700 10px Inter", "#1D1A2E");
      if (kind === 0) for (let i = 0; i < 4; i++) { x.fillStyle = "#CBC5E2"; x.fillRect(12, 34 + i * 24, 120 + (i * 31) % 60, 10); }
      if (kind === 1) for (let i = 0; i < 6; i++) { x.fillStyle = ["#8B7CFF", "#ff9f7a", "#7ad1b5"][i % 3]; x.fillRect(20 + i * 28, 120 - (20 + (i * 37) % 70), 18, 20 + (i * 37) % 70); }
      if (kind === 2) { x.fillStyle = "#1D1A2E"; x.drawImage(src("plate", 1, 176, 100, { key: "dfp" }), 12, 30); } x.restore(); };
    card(40, 60, -.05, "brief.doc", 0); card(300, 150, .04, "stats.app", 1); card(560, 50, -.03, "video.mov", 2); card(720, 170, .05, "post.queue", 0); x.restore();
    // voxel character hopping card to card
    const hop = (t % 1) ; const cx = 140 + t * 120 + pan, cy = 120 - Math.sin(hop * Math.PI) * 50 + t * 20;
    x.fillStyle = "#1D1A2E"; x.fillRect(cx - 10, cy - 24, 20, 24); x.fillStyle = "#ff9f7a"; x.fillRect(cx - 9, cy - 40, 18, 16); x.fillStyle = "#1D1A2E"; x.fillRect(cx - 5, cy - 34, 3, 3); x.fillRect(cx + 2, cy - 34, 3, 3); x.fillStyle = "#8B7CFF"; x.fillRect(cx + 10, cy - 20, 10, 8);
  } });

  def("living-screencast", { draw(x, t, W, H) {
    x.fillStyle = "#dfe3ea"; x.fillRect(0, 0, W, H);
    x.fillStyle = "#fff"; L.rrect(x, 24, 20, W - 48, H - 40, 10); x.fill(); x.fillStyle = "#eef0f4"; x.fillRect(24, 20, W - 48, 30); ["#ff5f57", "#febc2e", "#28c840"].forEach((c, i) => { x.fillStyle = c; x.beginPath(); x.arc(42 + i * 16, 35, 5, 0, 7); x.fill(); });
    x.fillStyle = "#f6f7f9"; x.fillRect(24, 50, 120, H - 70); ["Inbox", "Drafts", "Scheduled", "Posted"].forEach((s, i) => text(x, s, 40, 80 + i * 28, `${i === 1 ? 700 : 500} 13px Inter`, "#333"));
    for (let i = 0; i < 5; i++) { x.fillStyle = i === 2 && t > 1.6 ? "#e8f0ff" : "#fff"; x.fillRect(160, 64 + i * 46, 440, 40); x.fillStyle = "#c9ced8"; x.fillRect(176, 76 + i * 46, 180, 8); x.fillRect(176, 90 + i * 46, 110, 6); x.strokeStyle = "#eef0f4"; x.strokeRect(160, 64 + i * 46, 440, 40); }
    // low-res mascot living inside the UI: walks along row 3
    const mx = lerp(180, 520, E.io(seg(t, .2, 1.6))), my = 158 + 2 * 46 - 2; const step = Math.floor(t * 8) % 2;
    x.imageSmoothingEnabled = false; const px = (dx, dy, c) => { x.fillStyle = c; x.fillRect(mx + dx * 4, my + dy * 4, 4, 4); };
    const body = ["..XXXX..", ".XXXXXX.", ".XOXXOX.", ".XXXXXX.", "..XXXX..", step ? ".X....X." : "..X..X.."];
    body.forEach((r, j) => [...r].forEach((ch, i) => ch !== "." && px(i - 4, j - 7, ch === "O" ? "#fff" : "#ff6b3d")));
    // cursor
    const cx = lerp(560, 540, seg(t, 1.6, 2)), cy = lerp(300, 168, E.io(seg(t, 1.2, 1.7))); x.fillStyle = "#111"; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx, cy + 18); x.lineTo(cx + 5, cy + 13); x.lineTo(cx + 12, cy + 13); x.closePath(); x.fill();
    if (t > 1.7 && t < 2.1) { x.strokeStyle = "rgba(37,99,235,.6)"; x.lineWidth = 2; x.beginPath(); x.arc(cx, cy, (t - 1.7) * 60, 0, 7); x.stroke(); }
  } });

  def("hologram-hud", { draw(x, t, W, H) {
    x.fillStyle = "#02060c"; x.fillRect(0, 0, W, H);
    const f = src("plate", t12(t), W, H, { key: "hhp" }); const m = src("person", t12(t), W, H, { key: "hhm" });
    const e = L.masked(L.edgeLayer(f, "#5ee8ff", { th: .12, soft: .15, key: "hh" }), m, W, H, "hh");
    const scan = (t * 140) % (H + 60) - 30;
    x.save(); x.globalCompositeOperation = "screen"; x.drawImage(e, 0, 0); x.filter = "blur(3px)"; x.drawImage(e, 0, 0); x.restore();
    x.save(); x.globalAlpha = .25; x.drawImage(L.masked(L.dither(f, "#02060c", "#5ee8ff"), m, W, H, "hhd"), 0, 0); x.restore();
    const g = x.createLinearGradient(0, scan - 20, 0, scan + 20); g.addColorStop(0, "rgba(94,232,255,0)"); g.addColorStop(.5, "rgba(94,232,255,.5)"); g.addColorStop(1, "rgba(94,232,255,0)"); x.fillStyle = g; x.fillRect(0, scan - 20, W, 40);
    L.scanlines(x, W, H, .3, 3);
    x.strokeStyle = "#5ee8ff"; x.lineWidth = 2; const br = (X, Y, sx, sy) => { x.beginPath(); x.moveTo(X, Y + sy * 20); x.lineTo(X, Y); x.lineTo(X + sx * 20, Y); x.stroke(); };
    br(200, 30, 1, 1); br(480, 30, -1, 1); br(200, 340, 1, -1); br(480, 340, -1, -1);
    text(x, "SCAN " + Math.min(100, Math.floor(t * 34)) + "%", 30, 40, "700 13px 'Space Mono'", "#5ee8ff"); text(x, "SUBJECT 01", 30, 60, "400 12px 'Space Mono'", "#5ee8ff"); text(x, "MATCH 0.97", W - 30, 40, "700 13px 'Space Mono'", "#5ee8ff", { align: "right" });
    x.beginPath(); x.arc(560, 280, 34, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * ((t * .3) % 1)); x.stroke();
  } });

  def("spreadsheet", { draw(x, t, W, H) {
    x.fillStyle = "#F8F7F3"; x.fillRect(0, 0, W, H);
    const cols = 40, rows = 20, cw = 14, ch = 14, ox = 46, oy = 60;
    x.fillStyle = "#E5E4DE"; x.fillRect(0, 0, W, 30); text(x, "fx  =PIXEL(portrait!B2:Z15)", 10, 20, "500 12px 'Space Mono'", "#333");
    x.fillStyle = "#F1F0EB"; x.fillRect(0, oy - 20, W, 20); x.fillRect(0, oy - 20, ox, H);
    for (let c = 0; c < cols; c++) text(x, String.fromCharCode(65 + c), ox + c * cw + cw / 2, oy - 6, "500 10px Inter", "#777", { align: "center" });
    for (let r = 0; r < rows; r++) text(x, String(r + 1), ox / 2, oy + r * ch + 11, "500 10px Inter", "#777", { align: "center" });
    const f = src("plate", t12(t), cols, rows, { key: "sps", filter: "contrast(1.2)" }); const d = L.data(f).data; const fill = E.io(seg(t, .2, 2.4));
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const i = (r * cols + c) * 4; const on = (r * cols + c) / (rows * cols) < fill;
      if (on) { x.fillStyle = `rgb(${d[i]},${d[i + 1]},${d[i + 2]})`; x.fillRect(ox + c * cw, oy + r * ch, cw, ch); } else text(x, String(Math.round(L.lum(d, i))), ox + c * cw + cw - 2, oy + r * ch + 14, "400 6px Inter", "#999", { align: "right" }); }
    x.strokeStyle = "#DAD9D3"; x.lineWidth = 1; for (let c = 0; c <= cols; c++) { x.beginPath(); x.moveTo(ox + c * cw, oy); x.lineTo(ox + c * cw, oy + rows * ch); x.stroke(); } for (let r = 0; r <= rows; r++) { x.beginPath(); x.moveTo(ox, oy + r * ch); x.lineTo(ox + cols * cw, oy + r * ch); x.stroke(); }
    const sel = Math.floor(fill * rows * cols); x.strokeStyle = "#1a7f37"; x.lineWidth = 2; x.strokeRect(ox + (sel % cols) * cw, oy + Math.floor(sel / cols) * ch, cw, ch);
    x.fillStyle = "#E5E4DE"; x.fillRect(0, H - 22, W, 22); text(x, "Sheet1   portrait   Q3", 10, H - 7, "500 11px Inter", "#333");
  } });

  // ---------- 12 light & lines ----------
  def("circuit-board", { init() { const r = rng(7); this._tr = Array.from({ length: 26 }, () => { const pts = [[r() * 640, r() * 360]]; for (let k = 0; k < 4; k++) { const [a, b] = pts[pts.length - 1]; const dir = Math.floor(r() * 8) * Math.PI / 4; const l = 40 + r() * 90; pts.push([a + Math.cos(dir) * l, b + Math.sin(dir) * l]); } return pts; }); },
    draw(x, t, W, H) {
      x.fillStyle = "#05190F"; x.fillRect(0, 0, W, H); x.fillStyle = "rgba(28,106,68,.25)"; for (let i = 0; i < 300; i++) x.fillRect((i * 97) % W, (i * 53) % H, 1, 1);
      x.lineCap = "round"; x.lineJoin = "round";
      this._tr.forEach((p, k) => { x.strokeStyle = "#1C6A44"; x.lineWidth = 3; x.beginPath(); p.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.stroke();
        for (const [a, b] of [p[0], p[p.length - 1]]) { x.fillStyle = "#D9B25B"; x.beginPath(); x.arc(a, b, 5, 0, 7); x.fill(); x.fillStyle = "#05190F"; x.beginPath(); x.arc(a, b, 2, 0, 7); x.fill(); }
        // signal pulse
        const q = ((t * .6 + k * .13) % 1) * (p.length - 1); const i = Math.floor(q), f = q - i; const [a, b] = p[i], [c, d] = p[i + 1]; const px = lerp(a, c, f), py = lerp(b, d, f);
        x.save(); x.shadowColor = "#7dffb0"; x.shadowBlur = 12; x.fillStyle = "#c9ffd8"; x.beginPath(); x.arc(px, py, 3, 0, 7); x.fill(); x.restore(); });
      x.fillStyle = "#0d0d0d"; x.fillRect(260, 130, 120, 100); for (let i = 0; i < 8; i++) { x.fillStyle = "#D9B25B"; x.fillRect(252, 138 + i * 11, 8, 4); x.fillRect(380, 138 + i * 11, 8, 4); }
      text(x, "U1  CITY", 320, 186, "700 13px 'Space Mono'", "#e6e6e6", { align: "center" }); text(x, "R12  POWER  →  HOMES", 24, H - 18, "700 11px 'Space Mono'", "#4AA977");
  } });

  def("firefly-pointillism", { draw(x, t, W, H) {
    x.fillStyle = "#05070A"; x.fillRect(0, 0, W, H);
    const f = src("plate", t12(t), 160, 90, { key: "ffp", filter: "contrast(1.4)" }); const d = L.data(f).data; const r = rng(3);
    x.save(); x.globalCompositeOperation = "lighter";
    for (let n = 0; n < 2600; n++) { const X = r() * 160, Y = r() * 90; const i = ((Y | 0) * 160 + (X | 0)) * 4; const v = L.lum(d, i) / 255; if (r() > v * v * 1.6) continue;
      const fl = .5 + .5 * Math.sin(t * 6 + n); const rad = 1 + v * 2.2; const g = x.createRadialGradient(X * 4, Y * 4, 0, X * 4, Y * 4, rad * 3); g.addColorStop(0, `rgba(255,${190 + v * 50 | 0},87,${.8 * fl})`); g.addColorStop(1, "rgba(255,189,87,0)"); x.fillStyle = g; x.fillRect(X * 4 - rad * 3, Y * 4 - rad * 3, rad * 6, rad * 6); }
    x.restore();
  } });

  def("flow-field", { draw(x, t, W, H) {
    x.fillStyle = "#ECE0C4"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#ECE0C4", { amt: .2 });
    const ang = (X, Y) => L.fbm(X * .004, Y * .004, 2) * Math.PI * 4;
    x.strokeStyle = "rgba(60,48,32,.35)"; x.lineWidth = .7; const r = rng(4);
    for (let n = 0; n < 700; n++) { let X = r() * W, Y = r() * H; x.beginPath(); x.moveTo(X, Y); for (let s = 0; s < 24; s++) { const a = ang(X, Y); X += Math.cos(a) * 3; Y += Math.sin(a) * 3; x.lineTo(X, Y); } x.stroke(); }
    // moving dashes along the flow
    x.strokeStyle = "#a8432a"; x.lineWidth = 1.6; const r2 = rng(8);
    for (let n = 0; n < 260; n++) { let X = r2() * W, Y = r2() * H; const steps = Math.floor((t * 20 + n) % 40); for (let s = 0; s < steps; s++) { const a = ang(X, Y); X += Math.cos(a) * 3; Y += Math.sin(a) * 3; } x.beginPath(); x.moveTo(X, Y); for (let s = 0; s < 4; s++) { const a = ang(X, Y); X += Math.cos(a) * 3; Y += Math.sin(a) * 3; x.lineTo(X, Y); } x.stroke(); }
    x.strokeStyle = "#3c3020"; x.lineWidth = 1; x.strokeRect(12, 12, W - 24, H - 24); text(x, "SURFACE WINDS · 06:00 UTC", 24, H - 22, "700 11px 'Space Mono'", "#3c3020", { ls: 2 });
  } });

  def("neon-tubes", { init() { if (LOOKS["one-line"]._pts) return; const W = 640, H = 360; const a = L.alphaOf(L.src("person", .4, W, H, { key: "olp" })); const pts = []; for (let y = 10; y < H; y += 3) { let l = -1, r = -1; for (let X = 0; X < W; X++) if (a[y * W + X] > .5) { if (l < 0) l = X; r = X; } if (l >= 0) pts.push([l, r, y]); } LOOKS["one-line"]._pts = pts.map(([l, , y]) => [l, y]).concat(pts.map(([, r, y]) => [r, y]).reverse()); }, draw(x, t, W, H) {
    x.drawImage(src("city", t, W, H, { key: "ntc", filter: "brightness(.25) saturate(1.4) blur(2px)" }), 0, 0);
    x.fillStyle = "rgba(10,5,25,.4)"; x.fillRect(0, 0, W, H);
    const on = (k) => t > k && !(t > 1.6 && t < 1.7 && k === .3);
    const neon = (fn, c, k) => { if (!on(k)) return; x.save(); x.strokeStyle = c; x.lineCap = "round"; x.lineJoin = "round"; x.shadowColor = c; x.shadowBlur = 22; x.lineWidth = 5; fn(); x.shadowBlur = 8; x.strokeStyle = "#fff"; x.lineWidth = 1.6; fn(); x.restore(); };
    neon(() => { x.font = "400 70px Monoton, 'Poiret One'"; x.lineWidth = 4; x.strokeText("OPEN", 60, 150); }, "#FF1C09", .3);
    neon(() => { x.font = "400 44px 'Poiret One'"; x.strokeText("late night", 70, 220); }, "#3D75FF", .8);
    // figure outline as a single bent tube
    const P = LOOKS["one-line"]._pts; if (P) { neon(() => { x.beginPath(); P.forEach(([a, b], i) => { const X = 330 + a * .5, Y = 40 + b * .82; i % 3 || (i ? x.lineTo(X, Y) : x.moveTo(X, Y)); }); x.stroke(); }, "#38FF5C", 1.2); }
    else neon(() => { x.beginPath(); x.arc(480, 110, 40, 0, 7); x.moveTo(400, 340); x.quadraticCurveTo(480, 140, 560, 340); x.stroke(); }, "#38FF5C", 1.2);
    // rain + wet reflections
    x.strokeStyle = "rgba(180,200,255,.25)"; x.lineWidth = 1; const r = rng(Math.floor(t * 24)); for (let i = 0; i < 70; i++) { const X = r() * W, Y = r() * H; x.beginPath(); x.moveTo(X, Y); x.lineTo(X - 3, Y + 14); x.stroke(); }
    x.save(); x.globalAlpha = .25; x.translate(0, 2 * 300); x.scale(1, -1); x.filter = "blur(4px)"; x.drawImage(x.canvas, 0, 0, W, 300, 0, 0, W, 300); x.restore();
  } });

  def("oscilloscope-math", { draw(x, t, W, H) {
    x.fillStyle = "rgba(1,4,2,1)"; x.fillRect(0, 0, W, H);
    x.strokeStyle = "rgba(77,255,136,.12)"; x.lineWidth = 1; for (let i = 0; i <= 10; i++) { x.beginPath(); x.moveTo(20 + i * 60, 20); x.lineTo(20 + i * 60, 340); x.stroke(); } for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(20, 20 + i * 40); x.lineTo(620, 20 + i * 40); x.stroke(); }
    const beam = (fn, n, persist) => { x.save(); x.strokeStyle = "#4DFF88"; x.shadowColor = "#4DFF88"; x.shadowBlur = 10; x.lineWidth = 2; for (let p = persist; p >= 0; p--) { x.globalAlpha = 1 - p / (persist + 1); x.beginPath(); for (let i = 0; i <= n; i++) { const [a, b] = fn(i / n, t - p * .04); i ? x.lineTo(a, b) : x.moveTo(a, b); } x.stroke(); } x.restore(); };
    const cx = 150, cy = 180, R = 80, a = t * 2.2;
    beam((k) => [cx + Math.cos(k * 6.283) * R, cy + Math.sin(k * 6.283) * R], 80, 0);
    const px = cx + Math.cos(a) * R, py = cy + Math.sin(a) * R; x.strokeStyle = "#8DFFB0"; x.lineWidth = 1.5; x.beginPath(); x.moveTo(cx, cy); x.lineTo(px, py); x.lineTo(260, py); x.stroke();
    beam((k, tt) => [260 + k * 350, cy + Math.sin(tt * 2.2 - k * 9) * R], 160, 3);
    text(x, "y = sin(θ)", 470, 60, "400 26px VT323", "#8DFFB0");
  } });

  // ---------- 13 3D & miniature ----------
  def("brick-toy", { draw(x, t, W, H) {
    x.fillStyle = "#8a6a4a"; x.fillRect(0, 0, W, H);
    const n = 40, m = 24, cs = 12; const off = Math.floor(seg(t, .2, 2.2) * (n * m)); const f = src("plate", 1.2, n, m, { key: "btp", filter: "saturate(1.4) contrast(1.2)" }); const d = L.data(f).data;
    const pal = ["#f2f2f2", "#1b1b1b", "#c91a09", "#0055bf", "#f2cd37", "#6b3a1e", "#a0a5a9", "#d67923", "#237841", "#e4ad8a", "#5c4033"].map(hex);
    const ox = (W - n * cs) / 2, oy = (H - m * cs) / 2;
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const k = j * n + i; const placed = ((m - 1 - j) * n + i) < off; if (!placed) continue; const p = k * 4; let best = 0, bd = 1e9; pal.forEach((c, q) => { const dd = (c[0] - d[p]) ** 2 + (c[1] - d[p + 1]) ** 2 + (c[2] - d[p + 2]) ** 2; if (dd < bd) { bd = dd; best = q; } }); const c = pal[best];
      const X = ox + i * cs, Y = oy + j * cs; x.fillStyle = `rgb(${c})`; x.fillRect(X, Y, cs, cs); x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(X, Y + cs - 1, cs, 1); x.fillRect(X + cs - 1, Y, 1, cs);
      x.fillStyle = `rgb(${c.map((v) => Math.min(255, v + 30))})`; x.beginPath(); x.arc(X + cs / 2, Y + cs / 2, cs * .3, 0, 7); x.fill(); x.fillStyle = "rgba(0,0,0,.25)"; x.beginPath(); x.arc(X + cs / 2 + .8, Y + cs / 2 + .8, cs * .3, 0, Math.PI); x.fill(); }
    L.vignette(x, W, H, .45);
  } });

  def("crayon-world", { draw(x, t, W, H) {
    L.paper(x, W, H, "#f6f0e2", { amt: .4 }); const tt = t12(t);
    const f = src("city", tt * 2, W, H, { key: "cwc", zoom: 1 + t * .05, filter: "saturate(1.6) contrast(1.2)" }); const p = L.palette(f, ["#f6f0e2", "#3a6ad1", "#8ab4f8", "#2a2a3a", "#7a7a8a", "#f2b84a"]); const d = L.data(p).data;
    const r = rng(Math.floor(tt * 12) + 1); x.lineWidth = 2.4; x.lineCap = "round";
    for (let n = 0; n < 9000; n++) { const X = r() * W, Y = r() * H; const i = ((Y | 0) * W + (X | 0)) * 4; if (d[i] > 240 && d[i + 1] > 230) continue; x.strokeStyle = `rgba(${d[i]},${d[i + 1]},${d[i + 2]},.6)`; x.beginPath(); x.moveTo(X - 6, Y + 5); x.lineTo(X + 6, Y - 5); x.stroke(); }
    x.drawImage(L.edgeLayer(f, "#2a2028", { th: .35, soft: .2, rand: true, seed: Math.floor(tt * 12), break: .35, key: "cw" }), (r() - .5) * 2, (r() - .5) * 2);
    L.grain(x, W, H, .3, 2, { mode: "screen" });
  } });

  def("glass-product", { draw(x, t, W, H) {
    const g = x.createRadialGradient(W / 2, H * .9, 20, W / 2, H * .6, 420); g.addColorStop(0, "#1b1d24"); g.addColorStop(1, "#030304"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const k = E.io(seg(t, .6, 1.8)) * (1 - E.io(seg(t, 2.6, 3.1)));
    const sweep = -100 + ((t * 1.1) % 1.6) / 1.6 * 900;
    const layer = (dy, alpha, w, h) => { x.save(); x.translate(W / 2, H / 2 + dy); x.transform(1, 0, -.25, .55, 0, 0); x.fillStyle = `rgba(200,220,255,${alpha})`; L.rrect(x, -w / 2, -h / 2, w, h, 40); x.fill(); x.strokeStyle = "rgba(255,255,255,.65)"; x.lineWidth = 1.5; x.stroke();
      const sg = x.createLinearGradient(sweep - 700, 0, sweep - 600, 0); sg.addColorStop(0, "rgba(255,255,255,0)"); sg.addColorStop(.5, "rgba(255,255,255,.55)"); sg.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = sg; x.fill();
      x.strokeStyle = "rgba(255,120,200,.5)"; x.lineWidth = 1; x.beginPath(); x.roundRect(-w / 2 - 2, -h / 2 + 1, w, h, 40); x.stroke(); x.strokeStyle = "rgba(120,220,255,.5)"; x.beginPath(); x.roundRect(-w / 2 + 2, -h / 2 - 1, w, h, 40); x.stroke(); x.restore(); };
    layer(60 + k * 50, .05, 300, 300); layer(20, .08, 260, 260); layer(-20 - k * 50, .12, 220, 220);
    x.save(); x.globalCompositeOperation = "screen"; const c = x.createRadialGradient(W / 2, H / 2 - 20 - k * 50, 0, W / 2, H / 2 - 20 - k * 50, 50); c.addColorStop(0, "rgba(160,200,255,.8)"); c.addColorStop(1, "rgba(160,200,255,0)"); x.fillStyle = c; x.fillRect(0, 0, W, H); x.restore();
    x.fillStyle = "rgba(255,255,255,.06)"; x.fillRect(0, 300, W, 2); text(x, "Clear. All the way through.", W / 2, 336, "500 15px Inter", "#c9d4e6", { align: "center", alpha: E.out(seg(t, 2, 2.6)) });
  } });

  def("isometric-picture-book", { draw(x, t, W, H) {
    x.fillStyle = "#f6efe2"; x.fillRect(0, 0, W, H); x.translate(-10, 25);
    isoBox(x, -170, -110, 0, 340, 260, 8, ["#e8d9bd", "#c9b38f", "#d8c4a2"], null, 320, 170);
    isoBox(x, -150, -100, 8, 60, 220, 46, ["#b25a3a", "#7a3a24", "#94472e"], null, 320, 170); // counter
    isoBox(x, -140, -100, 54, 30, 30, 20, ["#f2f2f2", "#c8c8c8", "#dcdcdc"], null, 320, 170);
    // faceless people from behind, queuing, moving in order
    for (let i = 0; i < 5; i++) { const q = i - Math.min(4, Math.floor(t / .7)); const ty = clamp(q, -1, 5); const [px, py] = iso(-70, -60 + ty * 34 + (q < 0 ? -40 : 0), 8, 320, 170); if (q < -0.5) continue;
      x.fillStyle = ["#3d5a80", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a"][i]; L.rrect(x, px - 11, py - 46, 22, 36, 8); x.fill(); x.fillStyle = "#3a2a20"; x.beginPath(); x.arc(px, py - 54, 9, 0, 7); x.fill(); }
    const s = "first come, first served"; const k = seg(t, .4, 2.4); x.save(); x.translate(330, 200); x.transform(.866, .5, -.866, .5, 0, 0); text(x, L.typed(s, k), 0, 0, "italic 600 20px Fraunces", "#5a4636"); x.restore();
  } });

  def("lowpoly-island", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#bfe6f2"); g.addColorStop(1, "#7cc3d9"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const tri = (a, b, c, col) => { x.fillStyle = col; x.beginPath(); x.moveTo(...a); x.lineTo(...b); x.lineTo(...c); x.closePath(); x.fill(); x.strokeStyle = col; x.lineWidth = .5; x.stroke(); };
    const r = rng(12); const cx = 320, cy = 210;
    const ring = Array.from({ length: 12 }, (_, i) => { const a = i / 12 * Math.PI * 2; const R = 170 + r() * 30; return [cx + Math.cos(a) * R, cy + Math.sin(a) * R * .5]; });
    ring.forEach((p, i) => { const q = ring[(i + 1) % 12]; tri([cx, cy - 10], p, q, i % 2 ? "#8fcf6a" : "#7bbd5a"); tri(p, q, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 40], i % 2 ? "#c9a36b" : "#b48d58"); });
    tri([cx - 60, cy - 10], [cx + 20, cy - 110], [cx + 70, cy - 5], "#a8a29a"); tri([cx + 20, cy - 110], [cx + 70, cy - 5], [cx + 100, cy - 20], "#8a847c"); tri([cx + 5, cy - 85], [cx + 20, cy - 110], [cx + 38, cy - 82], "#fff");
    for (let i = 0; i < 5; i++) { const k = E.back(seg(t, .3 + i * .3, .7 + i * .3)); if (k <= 0) continue; const tx = 170 + i * 70, ty = 230 + (i % 2) * 20; x.save(); x.translate(tx, ty); x.scale(k, k); tri([-12, 0], [12, 0], [0, -40], "#3f8f4a"); tri([0, 0], [12, 0], [0, -40], "#2f7a3a"); x.fillStyle = "#6b4a2a"; x.fillRect(-2, 0, 4, 8); x.restore(); }
    x.strokeStyle = "rgba(255,255,255,.6)"; x.lineWidth = 2; x.beginPath(); x.ellipse(cx, cy + 20, 220 + Math.sin(t * 2) * 6, 110, 0, .2, 2.9); x.stroke();
  } });

  def("memphis-diorama", { draw(x, t, W, H) {
    L.paper(x, W, H, "#f8f3ea", { amt: .25 });
    const k = E.out(seg(t, .1, 1.2));
    x.save(); x.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2; const R = (140 + Math.sin(a * 5 + 1) * 14) * k; x.lineTo(320 + Math.cos(a) * R * 1.6, 180 + Math.sin(a) * R); } x.closePath(); x.fillStyle = "#ffd6e0"; x.fill(); x.strokeStyle = "#111"; x.lineWidth = 2.5; x.stroke(); x.clip();
    x.fillStyle = "#2ec4b6"; x.fillRect(200, 180, 240, 120); x.strokeRect(200, 180, 240, 120); x.fillStyle = "#ffbf00"; x.beginPath(); x.arc(250, 120, 34, 0, 7); x.fill(); x.stroke();
    x.fillStyle = "#ff5d8f"; x.beginPath(); x.moveTo(380, 180); x.lineTo(440, 80); x.lineTo(470, 180); x.closePath(); x.fill(); x.stroke();
    x.strokeStyle = "#111"; x.lineWidth = 3; x.beginPath(); for (let i = 0; i < 8; i++) x.lineTo(210 + i * 26, 160 + (i % 2 ? -10 : 10)); x.stroke();
    x.fillStyle = "#111"; for (let i = 0; i < 20; i++) x.fillRect(220 + (i % 5) * 40, 200 + Math.floor(i / 5) * 22, 4, 4);
    const bob = Math.abs(Math.sin(t * 4)) * 6; x.fillStyle = "#3a86ff"; L.rrect(x, 300, 200 - bob, 30, 46, 8); x.fill(); x.stroke(); x.fillStyle = "#f2c9a0"; x.beginPath(); x.arc(315, 188 - bob, 12, 0, 7); x.fill(); x.stroke();
    x.restore(); L.grain(x, W, H, .2, 1, { mode: "multiply" });
    text(x, "the corner café", 40, 340, "italic 600 22px Fraunces", "#111", { alpha: E.out(seg(t, 1.2, 1.8)) });
  } });

  def("paper-popup", { draw(x, t, W, H) {
    x.fillStyle = "#6b4a2e"; x.fillRect(0, 0, W, H); for (let i = 0; i < 12; i++) { x.fillStyle = "rgba(0,0,0,.08)"; x.fillRect(0, i * 30, W, 2); }
    const open = E.out(seg(t, 0, 1.2));
    x.fillStyle = "#f4ecd8"; x.beginPath(); x.moveTo(60, 300); x.lineTo(320, 320); x.lineTo(580, 300); x.lineTo(560, 230); x.lineTo(320, 250); x.lineTo(80, 230); x.closePath(); x.fill();
    const pop = (px, w, h, c, d) => { const k = E.back(seg(t, d, d + .5)); x.save(); x.translate(px, 250); x.scale(1, k); x.fillStyle = c; x.fillRect(-w / 2, -h, w, h); x.strokeStyle = "#fff"; x.lineWidth = 3; x.strokeRect(-w / 2, -h, w, h); for (let i = 0; i < 4; i++) { x.fillStyle = "rgba(255,255,255,.7)"; x.fillRect(-w / 2 + 8 + (i % 2) * (w / 2 - 6), -h + 12 + Math.floor(i / 2) * 26, 10, 14); } x.restore(); };
    pop(170, 70, 140, "#e07a5f", .6); pop(250, 60, 100, "#3d5a80", .8); pop(420, 80, 160, "#81b29a", 1); pop(500, 50, 90, "#f2cc8f", 1.2);
    const k = E.back(seg(t, 1.4, 1.9)); if (k > 0) { const sil = L.masked(src("plate", t12(t), 200, 220, { key: "ppp" }), src("person", t12(t), 200, 220, { key: "ppm" }), 200, 220, "pp"); x.save(); x.translate(330, 250); x.scale(1, k); for (const [dx, dy] of [[-3, 0], [3, 0], [0, -3], [0, 3]]) x.drawImage(L.silhouette(t12(t), 200, 220, "#fff", { k: "ppw" }), -100 + dx, -220 + dy); x.drawImage(sil, -100, -220); x.restore(); }
    x.fillStyle = "#e8dcc0"; x.fillRect(318, 230, 4, 90);
  } });

  def("tilt-shift", { draw(x, t, W, H) {
    const tt = (t * 4) % 4; // time-lapse
    const sharp = src("bg", tt, W, H, { key: "tss", filter: "saturate(1.9) contrast(1.15) brightness(1.08)" });
    x.drawImage(src("bg", tt, W, H, { key: "tsb", filter: "saturate(1.9) contrast(1.15) brightness(1.08) blur(9px)" }), 0, 0);
    const [m, mx] = L.sc("tsm", W, H); mx.clearRect(0, 0, W, H); mx.drawImage(sharp, 0, 0); mx.globalCompositeOperation = "destination-in"; const g = mx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(.48, "#000"); g.addColorStop(.6, "#000"); g.addColorStop(1, "rgba(0,0,0,0)"); mx.fillStyle = g; mx.fillRect(0, 0, W, H);
    x.drawImage(m, 0, 0); L.vignette(x, W, H, .3);
  } });

  // ---------- 14 instruments ----------
  def("archive-lighttable", { draw(x, t, W, H) {
    x.fillStyle = "#F7F9FB"; x.fillRect(0, 0, W, H); const g = x.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, 420); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(200,215,230,1)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const neg = L.mapPx(src("plate", 1.5, 220, 160, { key: "alp", filter: "grayscale(1) contrast(1.2)" }), (d, i) => { const v = 255 - L.lum(d, i); d[i] = v * .85; d[i + 1] = v * .8; d[i + 2] = v * .7; });
    x.save(); x.translate(60, 50); x.rotate(-.04); x.fillStyle = "#15171A"; x.fillRect(-10, -10, 240, 180); x.drawImage(neg, 0, 0); x.restore();
    for (let i = 0; i < 3; i++) { x.save(); x.translate(360 + i * 78, 60 + (i % 2) * 10); x.rotate(.03 * (i - 1)); x.fillStyle = "#f0f0f0"; x.fillRect(0, 0, 70, 70); x.drawImage(src(i === 1 ? "city" : "bg", 1, 50, 40, { key: "als" + i, filter: "sepia(.4)" }), 10, 15); x.restore(); }
    x.save(); x.translate(330, 190); x.rotate(.05); x.fillStyle = "#f3e9cf"; x.fillRect(0, 0, 250, 140); for (let i = 0; i < 7; i++) { x.fillStyle = "rgba(40,30,20,.6)"; x.fillRect(16, 22 + i * 16, 180 + (i * 37) % 40, 3); } text(x, "TELEGRAM · 14 MAY 1931", 16, 14, "400 11px 'Special Elite'", "#333"); x.restore();
    // loupe gliding
    const lx = lerp(150, 470, E.io(seg(t, .3, 2.8))), ly = 130 + Math.sin(t * 2) * 30; x.save(); x.beginPath(); x.arc(lx, ly, 52, 0, 7); x.clip(); x.translate(lx, ly); x.scale(1.8, 1.8); x.translate(-lx, -ly); x.drawImage(x.canvas, 0, 0); x.restore();
    x.strokeStyle = "#15171A"; x.lineWidth = 6; x.beginPath(); x.arc(lx, ly, 54, 0, 7); x.stroke();
    x.strokeStyle = "#FF5A1F"; x.lineWidth = 2.5; x.beginPath(); x.ellipse(160, 120, 50, 40, 0, 0, Math.PI * 2 * seg(t, 1.4, 2.2)); x.stroke();
  } });

  def("briefing-board", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#fbfbfa"); g.addColorStop(1, "#e2e4e3"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.save(); x.globalAlpha = .07; text(x, "Q2 targets", 380, 90, "400 34px 'Permanent Marker'", "#333"); x.strokeStyle = "#333"; x.lineWidth = 4; x.strokeRect(390, 140, 160, 80); x.restore(); // ghosts
    x.fillStyle = "rgba(255,255,240,.5)"; x.beginPath(); x.moveTo(W * .7, 0); x.lineTo(W, 0); x.lineTo(W, H); x.lineTo(W * .5, H); x.fill();
    const c = "#1d3e8a"; x.strokeStyle = c; x.lineWidth = 3; x.lineCap = "round";
    writeOn(x, "Launch plan", 40, 70, "400 34px 'Permanent Marker'", c, seg(t, 0, .8));
    const steps = ["film", "edit", "approve", "post"]; steps.forEach((s, i) => { const k = seg(t, .8 + i * .5, 1.2 + i * .5); if (k <= 0) return; x.beginPath(); x.arc(70 + i * 140, 170, 30 * Math.min(1, k * 1.5), 0, 7); x.stroke(); writeOn(x, s, 70 + i * 140, 225, "400 20px 'Permanent Marker'", "#c0392b", k, { align: "center" }); if (i && k > .5) { x.beginPath(); x.moveTo(110 + (i - 1) * 140, 170); x.lineTo(70 + i * 140 - 40, 170); x.stroke(); } });
    x.fillStyle = "#9a9d9c"; x.fillRect(0, H - 22, W, 22); x.fillStyle = "#c0392b"; x.fillRect(80, H - 30, 50, 10); x.fillStyle = "#1d3e8a"; x.fillRect(150, H - 30, 50, 10);
    x.strokeStyle = "#7a7d7c"; x.lineWidth = 8; x.strokeRect(4, 4, W - 8, H - 26);
  } });

  def("lidar-survey", { draw(x, t, W, H) {
    x.fillStyle = "#05080A"; x.fillRect(0, 0, W, H);
    const f = src("bg", 1, 160, 90, { key: "lds", filter: "grayscale(1)" }); const d = L.data(f).data; const ang = t * .25;
    const cutY = (t / 3.5) * 90;
    for (let j = 0; j < 90; j += 1) for (let i = 0; i < 160; i += 1) { const v = L.lum(d, (j * 160 + i) * 4) / 255; const X = (i - 80) * 3.2, Z = (j - 45) * 3.2, Y = v * 60;
      const rx = X * Math.cos(ang) - Z * Math.sin(ang) * .3; const sy = 200 + Z * .55 - Y + X * Math.sin(ang) * .1; const sx = 320 + rx;
      const near = Math.abs(j - cutY) < 2; x.fillStyle = near ? "#E2F3DC" : `rgba(${92 + v * 80 | 0},${154 + v * 70 | 0},${122 + v * 60 | 0},${.5 + v * .5})`; x.fillRect(sx, sy, near ? 2 : 1.2, near ? 2 : 1.2); }
    text(x, "POINTS 14,400  ·  RES 0.25 m", 20, 30, "700 12px 'Space Mono'", "#5C9A7A"); text(x, "SLICE z=" + cutY.toFixed(1), 20, 50, "700 12px 'Space Mono'", "#E2F3DC");
  } });

  def("microscope", { draw(x, t, W, H) {
    x.fillStyle = "#0B0D0F"; x.fillRect(0, 0, W, H);
    x.save(); x.beginPath(); x.arc(W / 2, H / 2, 160, 0, 7); x.clip();
    x.fillStyle = "#e9e2d0"; x.fillRect(0, 0, W, H); const r = rng(21); const z = 1 + E.io(seg(t, .4, 3)) * 1.4;
    x.translate(W / 2, H / 2); x.scale(z, z); x.translate(-W / 2, -H / 2);
    for (let i = 0; i < 40; i++) { const cx = 160 + r() * 320, cy = 30 + r() * 300, R = 16 + r() * 22; const wob = Math.sin(t * 2 + i) * 2;
      x.fillStyle = "rgba(180,110,160,.35)"; x.strokeStyle = "rgba(120,60,110,.7)"; x.lineWidth = 1.5; x.beginPath(); x.ellipse(cx, cy, R + wob, R * .8, i, 0, 7); x.fill(); x.stroke();
      x.fillStyle = "rgba(80,40,120,.7)"; x.beginPath(); x.arc(cx + 3, cy - 2, R * .28, 0, 7); x.fill(); }
    x.restore(); L.vignette(x, W, H, .4);
    x.strokeStyle = "#2A3036"; x.lineWidth = 3; x.beginPath(); x.arc(W / 2, H / 2, 160, 0, 7); x.stroke();
    const sb = 60 / (1 + E.io(seg(t, .4, 3)) * 1.4); x.fillStyle = "#F4F1EC"; x.fillRect(W - 140, H - 40, 80, 4); text(x, (50 / (1 + E.io(seg(t, .4, 3)) * 1.4) * 1.6).toFixed(0) + " µm", W - 100, H - 48, "700 12px 'Space Mono'", "#F4F1EC", { align: "center" });
    text(x, "onion epidermis · ×" + Math.round(100 * (1 + E.io(seg(t, .4, 3)) * 1.4)), 24, 30, "700 12px 'Space Mono'", "#F4F1EC");
  } });

  def("dark-documentary", { draw(x, t, W, H) {
    x.fillStyle = "#000"; x.fillRect(0, 0, W, H);
    const cx = 320, cy = 360; const a = -Math.PI + ((t * .9) % 1) * Math.PI;
    const f = src("city", 0, W, H, { key: "ddc" }); const e = L.edgeLayer(f, "#B3DBFF", { th: .2, soft: .2, key: "dd" });
    // reveal: wedge recently swept fades
    for (let k = 0; k < 34; k++) { const aa = a - k * .05; x.save(); x.globalAlpha = 1 - k / 34; x.beginPath(); x.moveTo(cx, cy); x.arc(cx, cy, 700, aa - .05, aa); x.closePath(); x.clip(); x.drawImage(e, 0, 0); x.restore(); }
    x.strokeStyle = "rgba(179,219,255,.9)"; x.lineWidth = 2; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(a) * 700, cy + Math.sin(a) * 700); x.stroke();
    x.strokeStyle = "rgba(128,179,255,.18)"; x.lineWidth = 1; for (let R = 80; R < 700; R += 80) { x.beginPath(); x.arc(cx, cy, R, Math.PI, 0); x.stroke(); }
    text(x, "SITE 7 · 0300 HRS", 24, 34, "700 13px 'Space Mono'", "#EEF2F6");
  } });

  def("satellite-briefing", { draw(x, t, W, H) {
    const z = 1.6 - E.io(seg(t, 0, 2)) * .5; x.drawImage(src("bg", 0, W, H, { key: "sbb", zoom: z, filter: "grayscale(.85) contrast(1.1) brightness(.85)" }), 0, 0);
    x.fillStyle = "rgba(7,11,14,.25)"; x.fillRect(0, 0, W, H);
    const k = E.out(seg(t, 1.6, 2.4)); x.strokeStyle = "#F2F5F6"; x.lineWidth = 1.5; const rx = 380, ry = 180, R = 70 - k * 30;
    x.strokeRect(rx - R, ry - R, R * 2, R * 2); x.beginPath(); x.moveTo(rx - R - 20, ry); x.lineTo(rx - R + 10, ry); x.moveTo(rx + R - 10, ry); x.lineTo(rx + R + 20, ry); x.moveTo(rx, ry - R - 20); x.lineTo(rx, ry - R + 10); x.stroke();
    if (k > .5) { x.strokeStyle = "#FFBE55"; x.setLineDash([6, 4]); x.beginPath(); x.moveTo(120, 280); x.lineTo(rx - R, ry + R); x.stroke(); x.setLineDash([]); text(x, "212 m", 220, 250, "700 12px 'Space Mono'", "#FFBE55"); }
    text(x, "40.7484° N  73.9857° W", 20, 28, "700 12px 'Space Mono'", "#F2F5F6"); text(x, "IMAGERY 2026-11-30  ·  GSD 0.5 m", 20, H - 16, "400 11px 'Space Mono'", "#A1A7A9");
    text(x, "TARGET LOCK", rx + R + 10, ry - R, "700 12px 'Space Mono'", "#F2F5F6", { alpha: k });
  } });

  def("security-xray", { draw(x, t, W, H) {
    x.fillStyle = "#0C0D10"; x.fillRect(0, 0, W, H);
    x.fillStyle = "#1B1E23"; x.fillRect(0, 40, W, 260);
    const bx = lerp(-260, 200, E.io(seg(t, 0, 2.2)));
    const f = src("plate", 1, 260, 240, { key: "xrp", filter: "grayscale(1)" }); const m = src("person", 1, 260, 240, { key: "xrm" });
    const xr = L.mapPx(f, (d, i) => { const v = L.lum(d, i) / 255; const dens = 1 - v; if (dens > .6) { d[i] = 40; d[i + 1] = 90; d[i + 2] = 220; } else if (dens > .35) { d[i] = 70; d[i + 1] = 200; d[i + 2] = 110; } else { d[i] = 240; d[i + 1] = 150; d[i + 2] = 50; } d[i + 3] = 255 * (.4 + dens * .6); });
    x.save(); x.globalCompositeOperation = "screen"; x.drawImage(L.masked(xr, m, 260, 240, "xr"), bx, 50); x.restore();
    // bag shapes on the belt
    x.save(); x.globalCompositeOperation = "screen"; x.fillStyle = "rgba(70,200,110,.6)"; L.rrect(x, bx + 300, 150, 120, 80, 10); x.fill(); x.fillStyle = "rgba(40,90,220,.9)"; x.fillRect(bx + 330, 170, 50, 10); x.fillStyle = "rgba(240,150,50,.7)"; x.beginPath(); x.arc(bx + 400, 200, 16, 0, 7); x.fill(); x.restore();
    for (let i = 0; i < 20; i++) { x.fillStyle = "#2a2e35"; x.fillRect(((i * 40 + t * 120) % (W + 40)) - 40, 296, 20, 4); }
    x.fillStyle = "#03070C"; x.fillRect(0, 300, W, 60); text(x, "BELT 2  ·  ORGANIC  INORGANIC  METAL", 20, 335, "700 12px 'Space Mono'", "#8CA1BF"); ["#f09632", "#46c86e", "#285adc"].forEach((c, i) => { x.fillStyle = c; x.fillRect(420 + i * 60, 324, 40, 14); });
    text(x, "SCAN 04812", 20, 28, "700 12px 'Space Mono'", "#8CA1BF");
  } });

  def("thermal-camera", { draw(x, t, W, H) {
    const f = src("plate", t, W, H, { key: "thp", filter: "grayscale(1) blur(2px)" }); const m = L.alphaOf(src("person", t, W, H, { key: "thm" }));
    const stops = ["#000008", "#120554", "#4D0894", "#991294", "#e0407a", "#ff8a3d", "#ffd36b", "#fffbe0"].map(hex);
    const split = lerp(W, 0, E.io(seg(t, .3, 1.5)));
    const out = L.mapPx(f, (d, i, X, Y) => { const p = Y * W + X; let v = L.lum(d, i) / 255 * .45 + m[p] * .55; if (X < split) { const n = v * .35; d[i] = 20 * n + 8; d[i + 1] = 60 * n + 12; d[i + 2] = 40 * n + 10; return; } const f2 = v * 7, k = Math.min(6, Math.floor(f2)), r = f2 - k; d[i] = lerp(stops[k][0], stops[k + 1][0], r); d[i + 1] = lerp(stops[k][1], stops[k + 1][1], r); d[i + 2] = lerp(stops[k][2], stops[k + 1][2], r); });
    x.drawImage(out, 0, 0); x.fillStyle = "#fff"; x.fillRect(split, 0, 2, H);
    x.strokeStyle = "#fff"; x.lineWidth = 1.5; x.beginPath(); x.moveTo(380, 120); x.lineTo(400, 120); x.moveTo(390, 110); x.lineTo(390, 130); x.stroke(); text(x, "36.8°C", 404, 116, "700 13px 'Space Mono'", "#fff");
    const g = x.createLinearGradient(0, 40, 0, 300); stops.slice().reverse().forEach((c, i) => g.addColorStop(i / 7, `rgb(${c})`)); x.fillStyle = g; x.fillRect(W - 28, 40, 12, 260); text(x, "40°", W - 34, 34, "700 11px 'Space Mono'", "#fff", { align: "right" }); text(x, "12°", W - 34, 312, "700 11px 'Space Mono'", "#fff", { align: "right" });
  } });

  // ---------- 15 data & maps ----------
  def("map-explainer", { draw(x, t, W, H) {
    const [c, cx] = L.sc("mapt", 320, 180); if (!this._t) { const id = cx.createImageData(320, 180); for (let j = 0; j < 180; j++) for (let i = 0; i < 320; i++) { const h = L.fbm(i * .015, j * .015, 1) + L.vnoise(i * .12, j * .12, 9) * .05; const hx = L.fbm((i + 1) * .015, j * .015, 1) - L.fbm(i * .015, j * .015, 1); const shade = clamp(.6 - hx * 36); const p = (j * 320 + i) * 4; const water = h < .42;
      id.data[p] = water ? 90 : 120 + h * 120 * shade + 40 * shade; id.data[p + 1] = water ? 130 : 110 + h * 90 * shade + 30 * shade; id.data[p + 2] = water ? 160 : 70 + h * 50 * shade; id.data[p + 3] = 255; } cx.putImageData(id, 0, 0); this._t = true; }
    const z = 1 + E.io(seg(t, 0, 2.5)) * .45; x.save(); x.translate(W / 2, H / 2); x.scale(z, z); x.translate(-W / 2 - 40 * (z - 1), -H / 2 + 20 * (z - 1)); x.drawImage(c, 0, 0, W, H);
    x.strokeStyle = "#FFA63D"; x.lineWidth = 3 / z; x.beginPath(); const k = seg(t, 1, 3); for (let i = 0; i <= 40 * k; i++) { const X = 160 + i * 6, Y = 230 - Math.sin(i * .2) * 30 - i * 2; i ? x.lineTo(X, Y) : x.moveTo(X, Y); } x.stroke();
    x.fillStyle = "#fff"; x.beginPath(); x.arc(400, 150, 5 / z, 0, 7); x.fill(); x.restore();
    const g = x.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "rgba(255,226,184,.25)"); g.addColorStop(1, "rgba(0,0,0,.2)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    text(x, "THE PASS", 24, 40, "800 22px Inter", "#fff", { ls: 4, shadow: ["rgba(0,0,0,.5)", 6] }); text(x, "2,106 m", 24, 62, "500 14px Inter", "#FFE2B8", { shadow: ["rgba(0,0,0,.5)", 6] });
  } });

  def("pip-simulation", { draw(x, t, W, H) {
    x.fillStyle = "#f3efe6"; x.fillRect(0, 0, W, H); x.strokeStyle = "#e0d9ca"; for (let i = 0; i < W; i += 24) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); } for (let i = 0; i < H; i += 24) { x.beginPath(); x.moveTo(0, i); x.lineTo(W, i); x.stroke(); }
    const r = rng(5); const gen = Math.floor(t / 1.2); const n = 10 + gen * 6; const cols = ["#4A6FE3", "#8B67D6", "#E0607E", "#F2604A"];
    for (let i = 0; i < 14; i++) { x.fillStyle = "#7fb069"; x.beginPath(); x.arc(40 + r() * 560, 40 + r() * 260, 4, 0, 7); x.fill(); }
    for (let i = 0; i < n; i++) { const bx = 40 + ((r() * 560 + t * (20 + r() * 40)) % 560), by = 50 + r() * 250; const hop = Math.abs(Math.sin(t * 6 + i)) * 8; const c = cols[i % 4];
      x.fillStyle = c; x.beginPath(); x.ellipse(bx, by - hop, 12, 10 + hop * .2, 0, 0, 7); x.fill(); x.fillStyle = "#fff"; x.beginPath(); x.arc(bx - 4, by - hop - 3, 3, 0, 7); x.arc(bx + 4, by - hop - 3, 3, 0, 7); x.fill(); x.fillStyle = "#111"; x.beginPath(); x.arc(bx - 4, by - hop - 3, 1.4, 0, 7); x.arc(bx + 4, by - hop - 3, 1.4, 0, 7); x.fill(); }
    x.fillStyle = "#fff"; L.rrect(x, 16, 16, 170, 52, 10); x.fill(); text(x, "GENERATION " + (gen + 1), 28, 38, "800 13px Inter", "#333"); text(x, "population " + n, 28, 58, "500 13px Inter", "#666");
  } });

  def("data-physical", { draw(x, t, W, H) {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#d8d2c6"); g.addColorStop(1, "#b9b2a5"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const vals = [3, 5, 8, 12, 9]; const labels = ["2022", "2023", "2024", "2025", "2026"];
    vals.forEach((v, i) => { const shown = Math.min(v, Math.floor(seg(t, .2 + i * .3, 1.2 + i * .3) * v + .001)); for (let k = 0; k < shown; k++) isoBox(x, i * 46 - 120, 40, k * 14, 34, 34, 13, k % 2 ? ["#D2B07A", "#a8874f", "#bf9c62"] : ["#9FD3D6", "#6fa6a9", "#86bcbf"], "rgba(60,50,40,.4)", 300, 230);
      const [lx, ly] = iso(i * 46 - 120 + 17, 74 + 20, 0, 300, 230); text(x, labels[i], lx, ly + 22, "600 12px 'Space Mono'", "#4a4438", { align: "center" }); });
    text(x, "1 block = 1,000 homes", 30, 40, "600 18px Fraunces", "#3a342a");
  } });

  def("dataviz", { draw(x, t, W, H) {
    x.fillStyle = "#f6f0e2"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#f6f0e2", { amt: .2 });
    x.strokeStyle = "#5a5246"; x.lineWidth = 1.2; x.beginPath(); x.moveTo(60, 300); x.lineTo(600, 300); x.moveTo(60, 300); x.lineTo(60, 60); x.stroke();
    const pts = Array.from({ length: 30 }, (_, i) => [60 + i * 18.6, 280 - (i * 5 + Math.sin(i * .5) * 20 + (i > 20 ? (i - 20) * 9 : 0))]);
    const k = seg(t, .2, 2.4); const n = Math.floor(pts.length * k);
    x.strokeStyle = "#2d4fa0"; x.lineWidth = 2.6; x.lineCap = "round"; x.beginPath(); pts.slice(0, Math.min(n, 21)).forEach(([a, b], i) => (i ? x.lineTo(a + Math.sin(i) * .6, b) : x.moveTo(a, b))); x.stroke();
    if (n > 20) { x.strokeStyle = "#c0392b"; x.beginPath(); pts.slice(20, n).forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.stroke(); }
    if (t > 2.4) { x.fillStyle = "#fffbe8"; x.save(); x.translate(400, 70); x.rotate(.04); x.shadowColor = "rgba(0,0,0,.15)"; x.shadowBlur = 6; x.fillRect(0, 0, 170, 56); x.restore(); text(x, "the year it took off", 412, 96, "700 20px Caveat", "#c0392b"); x.fillStyle = "#c0392b"; x.beginPath(); x.arc(470, 66, 4, 0, 7); x.fill(); }
    text(x, "Remote workers, millions", 60, 44, "600 18px Fraunces", "#3a342a");
  } });

  def("white-model", { draw(x, t, W, H) {
    x.fillStyle = "#0b0b0d"; x.fillRect(0, 0, W, H);
    isoBox(x, -180, -130, -20, 360, 280, 20, ["#d9d9d6", "#9d9d9a", "#bcbcb8"], null, 320, 200);
    const r = rng(3); const B = []; for (let i = 0; i < 18; i++) B.push([-160 + (i % 6) * 55, -110 + Math.floor(i / 6) * 80, 20 + r() * 90]);
    const layer = Math.floor(t / 1.1) % 3; const cols = [["#ff6b3d", "#ffd36b"], ["#3fd0ff", "#7a5cff"], ["#57e389", "#f9f871"]][layer];
    B.forEach(([X, Y, h], i) => { const lit = (i * 7 + layer * 3) % 5 < 2; const c = lit ? cols[i % 2] : "#F3F3F1"; isoBox(x, X, Y, 0, 40, 50, h, [c, lit ? "#555" : "#c9c9c5", lit ? "#777" : "#e1e1dd"], null, 320, 200); });
    x.save(); x.globalCompositeOperation = "screen"; const g = x.createRadialGradient(320, -40, 10, 320, 140, 320); g.addColorStop(0, "rgba(255,255,255,.25)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore();
    text(x, ["LAYER 1 · RENT", "LAYER 2 · TRANSIT", "LAYER 3 · TREES"][layer], 24, 34, "700 13px 'Space Mono'", "#F3F3F1");
  } });

  def("transit-map", { draw(x, t, W, H) {
    x.fillStyle = "#F2EEE5"; x.fillRect(0, 0, W, H); L.paper(x, W, H, "#F2EEE5", { amt: .15 });
    x.fillStyle = "#a9cbe8"; x.beginPath(); x.moveTo(0, 250); x.lineTo(200, 250); x.lineTo(260, 310); x.lineTo(W, 310); x.lineTo(W, H); x.lineTo(0, H); x.fill();
    const lines = [["#e2231a", [[40, 80], [200, 80], [300, 180], [600, 180]]], ["#0098d4", [[120, 30], [120, 160], [220, 260], [520, 260]]], ["#00a650", [[580, 40], [420, 40], [300, 160], [300, 330]]], ["#ffb300", [[30, 200], [180, 200], [260, 120], [460, 120], [560, 220]]]];
    const k = E.io(seg(t, 0, 2.4)); x.lineCap = "round"; x.lineJoin = "round";
    lines.forEach(([c, pts], li) => { const kk = clamp(k * 1.3 - li * .1); x.strokeStyle = c; x.lineWidth = 9; x.beginPath(); let tot = 0; const segs = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); segs.push(d); tot += d; } let rem = tot * kk; x.moveTo(...pts[0]); for (let i = 1; i < pts.length && rem > 0; i++) { const f = Math.min(1, rem / segs[i - 1]); x.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); rem -= segs[i - 1]; } x.stroke();
      if (kk >= 1) pts.forEach(([a, b]) => { x.fillStyle = "#fff"; x.strokeStyle = "#1B1918"; x.lineWidth = 2.5; x.beginPath(); x.arc(a, b, 6, 0, 7); x.fill(); x.stroke(); }); });
    if (k > .9) { x.fillStyle = "#fff"; x.strokeStyle = "#1B1918"; x.lineWidth = 3; L.rrect(x, 284, 160, 32, 40, 12); x.fill(); x.stroke(); text(x, "Central", 326, 176, "700 14px Inter", "#1B1918"); text(x, "Harbour", 230, 290, "700 13px Inter", "#1B1918"); text(x, "Northgate", 130, 24, "700 13px Inter", "#1B1918"); }
  } });
})();
