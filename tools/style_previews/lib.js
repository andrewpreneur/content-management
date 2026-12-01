// Shared canvas helpers for the styles-gallery preview renderer. Every look is a pure function of t (seconds).
window.L = (() => {
  const FPS = 12, N = 48;
  const sets = {};
  const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(src); i.src = src; });
  async function load(orient, names) {
    for (const n of names) {
      const k = orient + n;
      if (sets[k]) continue;
      const ext = n === "person" ? "png" : "jpg";
      sets[k] = await Promise.all(Array.from({ length: N }, (_, i) => loadImg(`${window.FRAMES || "../frames"}/${orient}/${n}_${String(i).padStart(3, "0")}.${ext}`)));
    }
  }
  const O = { orient: "h" };
  const fr = (name, t, speed = 1) => sets[O.orient + name][Math.floor(t * FPS * speed) % N];
  const frAt = (name, i) => sets[O.orient + name][((i % N) + N) % N];
  function cv(w, h) { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }
  // cached scratch canvases by key
  const scratch = {};
  function sc(key, w, h) { let c = scratch[key]; if (!c || c.width !== w || c.height !== h) { c = scratch[key] = cv(w, h); } const x = c.getContext("2d", { willReadFrequently: true }); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = "source-over"; x.filter = "none"; return [c, x]; }
  function src(name, t, w, h, opt = {}) { // frame drawn into a scratch canvas at w x h (cover)
    const img = typeof name === "string" ? fr(name, t, opt.speed || 1) : name;
    const [c, x] = sc("src" + (opt.key || name) + w + "x" + h, w, h);
    x.clearRect(0, 0, w, h);
    if (opt.filter) x.filter = opt.filter;
    const s = Math.max(w / img.width, h / img.height) * (opt.zoom || 1);
    const dw = img.width * s, dh = img.height * s;
    x.drawImage(img, (w - dw) / 2 + (opt.dx || 0), (h - dh) / 2 + (opt.dy || 0), dw, dh);
    x.filter = "none";
    return c;
  }
  const data = (c) => c.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, c.width, c.height);
  const lum = (d, i) => 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
  function hex(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
  function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const E = {
    out: (k) => 1 - Math.pow(1 - clamp(k), 3), in: (k) => Math.pow(clamp(k), 3), io: (k) => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; },
    back: (k) => { k = clamp(k); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
    bounce: (k) => { k = clamp(k); const n1 = 7.5625, d1 = 2.75; if (k < 1 / d1) return n1 * k * k; if (k < 2 / d1) return n1 * (k -= 1.5 / d1) * k + .75; if (k < 2.5 / d1) return n1 * (k -= 2.25 / d1) * k + .9375; return n1 * (k -= 2.625 / d1) * k + .984375; },
    p4in: (k) => Math.pow(clamp(k), 4),
  };
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  // ---- pixel ops (return a new canvas) ----
  function mapPx(c, fn) {
    const id = data(c); const d = id.data; const w = c.width;
    for (let i = 0, p = 0; i < d.length; i += 4, p++) fn(d, i, p % w, (p / w) | 0);
    const [o, x] = sc("map" + c.width + "x" + c.height + (mapPx.k = (mapPx.k || 0) + 1) % 4, c.width, c.height); x.putImageData(id, 0, 0); return o;
  }
  function posterize(c, levels) { const s = 255 / (levels - 1); return mapPx(c, (d, i) => { d[i] = Math.round(d[i] / s) * s; d[i + 1] = Math.round(d[i + 1] / s) * s; d[i + 2] = Math.round(d[i + 2] / s) * s; }); }
  function palette(c, pal, opt = {}) { // nearest palette colour (rgb arrays)
    const P = pal.map((p) => typeof p === "string" ? hex(p) : p);
    return mapPx(c, (d, i) => { let best = 0, bd = 1e9; for (let k = 0; k < P.length; k++) { const a = d[i] - P[k][0], b = d[i + 1] - P[k][1], e = d[i + 2] - P[k][2]; const dd = a * a * .3 + b * b * .59 + e * e * .11; if (dd < bd) { bd = dd; best = k; } } d[i] = P[best][0]; d[i + 1] = P[best][1]; d[i + 2] = P[best][2]; });
  }
  function lumMap(c, stops, opt = {}) { // luminance -> gradient through stops
    const S = stops.map((s) => typeof s === "string" ? hex(s) : s); const n = S.length - 1;
    const g = opt.gamma || 1, con = opt.contrast || 1;
    return mapPx(c, (d, i) => { let v = lum(d, i) / 255; v = clamp((v - .5) * con + .5 + (opt.bias || 0)); v = Math.pow(v, g); const f = v * n, k = Math.min(n - 1, Math.floor(f)), r = f - k; d[i] = lerp(S[k][0], S[k + 1][0], r); d[i + 1] = lerp(S[k][1], S[k + 1][1], r); d[i + 2] = lerp(S[k][2], S[k + 1][2], r); });
  }
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  function dither(c, a, b, opt = {}) { const A = hex(a), B = hex(b); const con = opt.contrast || 1.2;
    return mapPx(c, (d, i, x, y) => { let v = lum(d, i) / 255; v = clamp((v - .5) * con + .5 + (opt.bias || 0)); const th = (BAYER[(y % 4) * 4 + (x % 4)] + .5) / 16; const C = v > th ? B : A; d[i] = C[0]; d[i + 1] = C[1]; d[i + 2] = C[2]; }); }
  function edges(c, opt = {}) { // returns Float32Array magnitude 0..1 (w*h)
    const w = c.width, h = c.height, d = data(c).data; const g = new Float32Array(w * h), m = new Float32Array(w * h);
    for (let p = 0, i = 0; p < w * h; p++, i += 4) g[p] = lum(d, i) / 255;
    for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const p = y * w + x;
      const gx = -g[p - w - 1] - 2 * g[p - 1] - g[p + w - 1] + g[p - w + 1] + 2 * g[p + 1] + g[p + w + 1];
      const gy = -g[p - w - 1] - 2 * g[p - w] - g[p - w + 1] + g[p + w - 1] + 2 * g[p + w] + g[p + w + 1];
      m[p] = Math.sqrt(gx * gx + gy * gy); }
    return { m, g, w, h };
  }
  function edgeLayer(c, color, opt = {}) { // canvas with lines in `color` on transparent
    const e = edges(c, opt); const [o, x] = sc("edge" + (opt.key || "") + c.width + "x" + c.height, c.width, c.height);
    const id = x.createImageData(c.width, c.height); const d = id.data; const C = hex(color); const th = opt.th ?? .25, soft = opt.soft ?? .25;
    const r = opt.rand ? rng(opt.seed || 1) : null;
    for (let p = 0; p < e.m.length; p++) { let a = clamp((e.m[p] - th) / soft); if (r && a > 0) a *= r() < (opt.break || .15) ? 0 : 1; if (opt.dark) a = Math.max(a, clamp((opt.dark - e.g[p]) * 4)); d[p * 4] = C[0]; d[p * 4 + 1] = C[1]; d[p * 4 + 2] = C[2]; d[p * 4 + 3] = a * 255 * (opt.alpha ?? 1); }
    x.putImageData(id, 0, 0); return o;
  }
  function halftone(ctx, c, opt) { // draw dots of `color` for darkness of c, cell size, angle
    const { cell = 8, color = "#000", angle = 0.785, scale = 1, ox = 0, oy = 0, invert = false, channel = null, gain = 1 } = opt;
    const d = data(c).data, w = c.width, h = c.height; ctx.save(); ctx.fillStyle = color; ctx.translate(ox, oy);
    const ca = Math.cos(angle), sa = Math.sin(angle); const R = Math.hypot(w, h);
    ctx.beginPath();
    for (let v = -R; v < R; v += cell) for (let u = -R; u < R; u += cell) {
      const x = w / 2 + u * ca - v * sa, y = h / 2 + u * sa + v * ca; if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const i = ((y | 0) * w + (x | 0)) * 4; let k;
      if (channel === null) k = 1 - lum(d, i) / 255; else k = channel(d[i], d[i + 1], d[i + 2]);
      if (invert) k = 1 - k; k = clamp(k * gain); if (k < 0.04) continue;
      const r = Math.sqrt(k) * cell * 0.62 * scale; ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, Math.PI * 2);
    }
    ctx.fill(); ctx.restore();
  }
  function grain(ctx, w, h, amt, seed, opt = {}) {
    const key = "grain" + w + "x" + h + (opt.mono === false ? "c" : "");
    let tiles = scratch[key];
    if (!tiles) { tiles = scratch[key] = []; for (let s = 0; s < 6; s++) { const c = cv(w, h); const x = c.getContext("2d"); const id = x.createImageData(w, h); const r = rng(s * 977 + 3);
      for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = v; id.data[i + 1] = opt.mono === false ? r() * 255 : v; id.data[i + 2] = opt.mono === false ? r() * 255 : v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); tiles.push(c); } }
    ctx.save(); ctx.globalAlpha = amt; ctx.globalCompositeOperation = opt.mode || "overlay"; ctx.drawImage(tiles[Math.abs(seed | 0) % 6], 0, 0); ctx.restore();
  }
  function paper(ctx, w, h, base, opt = {}) { // tinted paper with fibres
    ctx.fillStyle = base; ctx.fillRect(0, 0, w, h);
    const key = "paper" + w + "x" + h + (opt.seed || 0);
    let p = scratch[key];
    if (!p) { p = scratch[key] = cv(w, h); const x = p.getContext("2d"); const r = rng(11 + (opt.seed || 0)); const id = x.createImageData(w, h);
      for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r() - .5) * 60; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0);
      x.globalAlpha = .08; x.strokeStyle = "#000"; for (let k = 0; k < 400; k++) { x.beginPath(); const a = r() * 6.28, X = r() * w, Y = r() * h, l = 4 + r() * 14; x.moveTo(X, Y); x.lineTo(X + Math.cos(a) * l, Y + Math.sin(a) * l); x.stroke(); } }
    ctx.save(); ctx.globalAlpha = opt.amt ?? .18; ctx.globalCompositeOperation = "overlay"; ctx.drawImage(p, 0, 0); ctx.restore();
  }
  function vignette(ctx, w, h, amt = .5, color = "0,0,0", inner = .45) { const g = ctx.createRadialGradient(w / 2, h / 2, Math.min(w, h) * inner * .5, w / 2, h / 2, Math.hypot(w, h) / 2); g.addColorStop(0, `rgba(${color},0)`); g.addColorStop(1, `rgba(${color},${amt})`); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); }
  function scanlines(ctx, w, h, amt = .25, step = 3) { ctx.save(); ctx.fillStyle = `rgba(0,0,0,${amt})`; for (let y = 0; y < h; y += step) ctx.fillRect(0, y, w, 1); ctx.restore(); }
  function text(ctx, s, x, y, font, color, o = {}) {
    ctx.save(); ctx.font = font; ctx.textAlign = o.align || "left"; ctx.textBaseline = o.base || "alphabetic";
    if (o.ls) ctx.letterSpacing = o.ls + "px";
    if (o.rot) { ctx.translate(x, y); ctx.rotate(o.rot); x = 0; y = 0; }
    if (o.alpha !== undefined) ctx.globalAlpha = o.alpha;
    if (o.shadow) { ctx.shadowColor = o.shadow[0]; ctx.shadowBlur = o.shadow[1]; ctx.shadowOffsetX = o.shadow[2] || 0; ctx.shadowOffsetY = o.shadow[3] || 0; }
    if (o.stroke) { ctx.lineWidth = o.stroke[1]; ctx.strokeStyle = o.stroke[0]; ctx.lineJoin = "round"; ctx.strokeText(s, x, y); }
    if (color) { ctx.fillStyle = color; ctx.fillText(s, x, y); }
    ctx.restore();
  }
  // write-on text: reveal by characters
  const typed = (s, k) => s.slice(0, Math.round(clamp(k) * s.length));
  function rrect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  function alphaOf(c) { const d = data(c).data; const a = new Float32Array(c.width * c.height); for (let p = 0; p < a.length; p++) a[p] = d[p * 4 + 3] / 255; return a; }
  function silhouette(t, w, h, color, opt = {}) { // person cut-out filled with colour
    const p = src("person", t, w, h, { key: "sil" + (opt.k || ""), zoom: opt.zoom, dx: opt.dx, dy: opt.dy });
    const [o, x] = sc("silo" + (opt.k || "") + w + "x" + h, w, h); x.clearRect(0, 0, w, h); x.drawImage(p, 0, 0); x.globalCompositeOperation = "source-in"; x.fillStyle = color; x.fillRect(0, 0, w, h); return o;
  }
  function masked(content, maskCanvas, w, h, k = "m") { // content clipped to mask alpha
    const [o, x] = sc("mask" + k + w + "x" + h, w, h); x.clearRect(0, 0, w, h); x.drawImage(maskCanvas, 0, 0, w, h); x.globalCompositeOperation = "source-in"; x.drawImage(content, 0, 0, w, h); return o;
  }
  function wobble(ctx, pts, amp, seed) { const r = rng(seed); ctx.beginPath(); pts.forEach(([x, y], i) => { const X = x + (r() - .5) * amp, Y = y + (r() - .5) * amp; i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); }); }
  function noise2(x, y, s = 0) { const n = Math.sin(x * 12.9898 + y * 78.233 + s * 37.719) * 43758.5453; return n - Math.floor(n); }
  function vnoise(x, y, s = 0) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return lerp(lerp(noise2(xi, yi, s), noise2(xi + 1, yi, s), u), lerp(noise2(xi, yi + 1, s), noise2(xi + 1, yi + 1, s), u), v); }
  function fbm(x, y, s = 0) { let a = 0, f = 1, amp = .5; for (let i = 0; i < 4; i++) { a += amp * vnoise(x * f, y * f, s + i); f *= 2; amp *= .5; } return a; }
  return { FPS, N, load, O, fr, frAt, cv, sc, src, data, lum, hex, rng, clamp, lerp, E, seg, mapPx, posterize, palette, lumMap, dither, edges, edgeLayer, halftone, grain, paper, vignette, scanlines, text, typed, rrect, alphaOf, silhouette, masked, wobble, noise2, vnoise, fbm };
})();
