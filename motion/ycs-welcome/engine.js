// Your Content System welcome video. 1920x1080, render(t) is a pure function of time.
// Built on the SaaSSuite "Skool look" engine (styles/saassuite/example/engine2.js): same helpers, camera, measured lib.js
// motion, phrase-anchored scenes. Nov 24/25 corrections applied: white/black base, violet ONLY as one small accent
// per frame, clean white captions with no pill and no colour.
const WD = 1920, HT = 1080;
const { cl, lerp, ease, spring } = SS;
const W = window.WORDS;
const $ = id => document.getElementById(id);
const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
function T(phrase, after = 0, end = false) {
  const p = phrase.split(/\s+/).map(norm);
  for (let i = 0; i < W.length; i++) {
    if (W[i].s < after - 0.01) continue;
    let ok = true; for (let k = 0; k < p.length; k++) if (!W[i + k] || norm(W[i + k].w) !== p[k]) { ok = false; break; }
    if (ok) return end ? W[i + p.length - 1].e : W[i].s;
  }
  throw new Error('phrase not found: ' + phrase + ' after ' + after.toFixed(2));
}
const DUR = window.DUR;
const E3 = ease.outCubic, E4 = ease.outQuart, IO = ease.inOutCubic;
const sp = (x, w = 14, z = 0.62) => spring(x, w, z);
const pos = x => Math.max(0, x);
function el(parent, css = '', html = '', cls = '') { const d = document.createElement('div'); if (cls) d.className = cls; d.style.cssText = 'position:absolute;' + css; d.innerHTML = html; parent.appendChild(d); return d; }
function tf(e, s) { e.style.transform = s; }
function op(e, o) { e.style.opacity = o; }
function blur(e, b) { e.style.filter = b > 0.25 ? `blur(${b}px)` : 'none'; }
function popIn(e, lt, t0, base = '') { const k = sp(lt - t0, 15, 0.55); op(e, cl((lt - t0) / 0.08)); tf(e, `${base} scale(${lt < t0 ? 0 : k})`); }
function riseIn(e, lt, t0, dy = 50, base = '') { const k = E4((lt - t0) / 0.5); op(e, k); blur(e, (1 - k) * 10); tf(e, `${base} translateY(${(1 - k) * dy}px)`); }
function slideIn(e, lt, t0, dx = 260, base = '') { const c = SS.cardSlide(lt, t0, dx); op(e, c.op); blur(e, Math.min(8, c.blurX)); tf(e, `${base} translateX(${c.x}px)`); }
const VIO = '#7B5CFF', VIO2 = '#9B83FF', INK = '#141418', MUT = '#6B6F7B', LINE = '#E6E4EF', SOFT = '#F3F2F6', GREEN = '#12B76A';
// ---------- icons (24 grid, stroke) ----------
const IC = {
  play: '<path d="M8 5.5l11 6.5-11 6.5z" fill="currentColor" stroke="none"/>', chat: '<path d="M4 5h16v11H9l-5 4z"/>',
  folder: '<path d="M3 6a2 2 0 012-2h4l2 2.5h8a2 2 0 012 2V18a2 2 0 01-2 2H5a2 2 0 01-2-2z"/>',
  film: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/>',
  spark: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
  cal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>', send: '<path d="M4 12l16-8-6 16-3-6z"/><path d="M11 14l9-10"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 5-7 8-7s7 2 8 7"/>', users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-4 3.5-6 6.5-6s5.7 2 6.5 6"/><circle cx="17" cy="9" r="2.8"/><path d="M16 14.2c2.8.2 4.8 2 5.4 5.3"/>',
  palette: '<path d="M12 3a9 9 0 100 18c1.2 0 1.8-.8 1.8-1.7 0-1.2-1-1.6-1-2.6 0-1 .8-1.7 1.8-1.7H17a4 4 0 004-4C21 6.6 17 3 12 3z"/><circle cx="7.5" cy="11" r="1.2" fill="currentColor"/><circle cx="10" cy="7" r="1.2" fill="currentColor"/><circle cx="14.5" cy="7" r="1.2" fill="currentColor"/>',
  laptop: '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>', code: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>', image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.8"/><path d="M21 16l-5-5-9 9"/>',
  text: '<path d="M5 6h14M5 11h14M5 16h9"/>', layers: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>', globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  home: '<path d="M3 11l9-8 9 8v10H3z"/>', grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  book: '<path d="M4 4h6a2 2 0 012 2v14a2 2 0 00-2-2H4zM20 4h-6a2 2 0 00-2 2v14a2 2 0 012-2h6z"/>', gear: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
  phone: '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  // platforms (monochrome marks, ink)
  ig: '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor"/>',
  tt: '<path d="M14 3v11.5a3.5 3.5 0 11-3.5-3.5"/><path d="M14 3c.4 2.6 2.4 4.6 5 4.8"/>',
  yt: '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor"/>',
  fb: '<path d="M15.5 3H13a3.5 3.5 0 00-3.5 3.5V21M6.5 10.5h8"/>', li: '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5V17M8 7.2v.1M12 17v-3.8a2.4 2.4 0 014.8 0V17M12 10.5V17"/>',
};
const icon = (k, s = 48, c = 'currentColor', w = 2) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${(IC[k] || '').replace(/fill="currentColor"/g, `fill="${c}"`)}</svg>`;
const card = (w, h, inner = '', extra = '') => `<div class="card" style="width:${w}px;height:${h}px;background:#fff;border:1px solid ${LINE};border-radius:26px;box-shadow:0 30px 80px rgba(20,20,40,.12);position:relative;overflow:hidden;${extra}">${inner}</div>`;
const word = (txt, size, color = INK, acc = '') => `<div class="h" data-qa="read" style="font:800 ${size}px ID;letter-spacing:-.037em;line-height:1;color:${color};white-space:nowrap">${[...txt].map((c, i) => `<span data-l="${i}" style="display:inline-block;white-space:pre${acc && i === txt.length - 1 ? ';color:' + acc : ''}">${c}</span>`).join('')}</div>`;
function letters(root, lt, t0, st = 0.035) { root.querySelectorAll('[data-l]').forEach(s => { const r = SS.letterRise(lt + 100, t0 + 100, +s.dataset.l, { stagger: st }); tf(s, `translateY(${r.y}px) rotate(${r.rot}deg)`); blur(s, r.blur); op(s, r.op); }); }
function svg(w, h, inner, css = '') { return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow:visible;${css}">${inner}</svg>`; }
function drawPath(p, k) { const L = p._L || (p._L = p.getTotalLength()); p.style.strokeDasharray = L; p.style.strokeDashoffset = L * (1 - cl(k)); }
const bar = (w, h = 14, c = '#ECEBF1', r = 7) => `<i style="display:block;width:${w}px;height:${h}px;border-radius:${r}px;background:${c}"></i>`;
const CURSOR = '<svg viewBox="0 0 24 24" width="54" height="54"><path d="M4 2l16 9-7 2-3 7z" fill="#fff" stroke="#141418" stroke-width="1.5" stroke-linejoin="round"/></svg>';
const pill = (txt, o = {}) => `<div data-qa="read" style="display:inline-flex;align-items:center;gap:12px;padding:${o.pad || '14px 24px'};border-radius:999px;background:${o.bg || '#fff'};color:${o.fg || INK};font:700 ${o.fs || 26}px ID;white-space:nowrap;${o.bd === false ? '' : 'border:1px solid ' + (o.bdc || LINE) + ';'}box-shadow:${o.sh || '0 14px 34px rgba(20,20,40,.10)'}">${o.ic ? icon(o.ic, o.is || 28, o.icc || 'currentColor', 2.2) : ''}${o.dot ? `<i style="width:12px;height:12px;border-radius:50%;background:${o.dot};display:block"></i>` : ''}${txt}</div>`;
// click ripple (the frame's one violet accent)
function ripple(parent) { return el(parent, `left:0;top:0;width:20px;height:20px;border-radius:50%;border:3px solid ${VIO};opacity:0;pointer-events:none`); }
function doRipple(r, lt, tc, x, y) { const f = lt - tc; if (f < 0 || f > 0.6) { op(r, 0); return; } const k = E3(f / 0.6); tf(r, `translate(${x - 10}px,${y - 10}px) scale(${1 + k * 4})`); op(r, 1 - k); r.style.borderWidth = (3 / (1 + k * 4) * 2) + 'px'; }
// SFX cue list (read by the mixer)
const SFX = []; const cue = (kind, t, gain = 1) => SFX.push({ kind, t: +t.toFixed(3), gain });

// ---------- scene renderers: (root, p, at, st) -> update(lt, dur) ----------
const R = {
  // 1. brand open (dark): dot grows, wordmark letters rise, violet full stop
  brand(root, p, at, st) {
    const dot = el(root, `left:960px;top:540px;width:28px;height:28px;border-radius:50%;background:#fff`);
    const l1 = el(root, 'left:0;right:0;top:372px;display:flex;justify-content:center', word('Your Content', 168, '#fff'));
    const l2 = el(root, 'left:0;right:0;top:552px;display:flex;justify-content:center', word('System.', 168, '#fff', VIO2));
    cue('swell', st + 0.0, 0.9);
    return lt => {
      const k = E3(lt / 0.45); tf(dot, `translate(-50%,-50%) scale(${lt < 0.45 ? 1 + 3 * k : Math.max(0, 4 - (lt - 0.45) * 22)})`); op(dot, lt < 0.65 ? 1 : 0);
      letters(l1, lt, 0.45, 0.032); letters(l2, lt, 0.72, 0.032);
    };
  },
  // 2. "You already record videos": one big recording card, REC dot, timer counts
  record(root, p, at, st) {
    const C = el(root, 'left:410px;top:118px', card(1100, 640, `<div style="position:absolute;inset:22px 22px 96px 22px;border-radius:18px;background:linear-gradient(160deg,#24242C,#0F0F14);overflow:hidden">
        <div style="position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:250px;height:250px;border-radius:50%;background:radial-gradient(circle at 50% 38%,#3a3a46 0 34%,transparent 35%),radial-gradient(ellipse at 50% 100%,#3a3a46 0 55%,transparent 56%)"></div>
        <div style="position:absolute;left:26px;top:24px">${pill('REC', { bg: 'rgba(255,255,255,.12)', fg: '#fff', bd: false, sh: 'none', fs: 22, pad: '10px 18px', dot: '#fff' })}</div>
        <div data-tm style="position:absolute;right:28px;top:30px;font:700 26px ID;color:#fff;opacity:.85;font-variant-numeric:tabular-nums">00:00</div></div>
      <div style="position:absolute;left:34px;bottom:30px;display:flex;align-items:center;gap:16px;font:700 30px ID">${icon('film', 36, INK, 2)}raw-recording.mp4</div>
      <div style="position:absolute;right:34px;bottom:36px;font:600 24px ID;color:${MUT}">1 video</div>`));
    const dot = C.querySelector('i'); const tm = C.querySelector('[data-tm]');
    cue('pop', st + 0.15, 0.7);
    return (lt, dur) => {
      const g = sp(lt, 9, 0.8); tf(C, `translateY(${(1 - g) * 120}px) scale(${lerp(0.9, 1, g)})`); op(C, cl(lt / 0.15));
      dot.style.opacity = 0.35 + 0.65 * Math.abs(Math.cos(lt * 3.2));
      const s = Math.floor(lt * 9 + 712); tm.textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
    };
  },
  // 3. "But ... can eat your whole week": week board fills with editing blocks, hours count up
  grind(root, p, at, st) {
    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
    const jobs = [['Reel cut', 'Captions', 'Carousel'], ['TikTok edit', 'Shorts', 'Thumbnail'], ['Re-export', 'Captions', 'Reel cut'], ['LinkedIn post', 'Carousel', 'Resize'], ['Shorts', 'Upload', 'Captions']];
    const C = el(root, 'left:250px;top:110px', card(1420, 650, `<div style="padding:32px 40px 0;display:flex;align-items:center;justify-content:space-between"><div style="font:800 38px ID;letter-spacing:-.02em">This week</div><div style="display:flex;align-items:center;gap:14px;font:700 28px ID;color:${MUT}">${icon('clock', 32, MUT, 2)}Editing <b data-h class="h" data-qa="read" style="font:800 44px ID;color:${INK};font-variant-numeric:tabular-nums;min-width:96px;text-align:right">0 h</b></div></div>
      <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:18px;padding:26px 40px">${days.map(d => `<div data-d style="height:500px;border-radius:20px;background:#F7F6FA;position:relative"><div style="padding:16px 18px;font:700 24px ID;color:${MUT}">${d}</div></div>`).join('')}</div>`));
    const D = C.querySelectorAll('[data-d]'); const H = C.querySelector('[data-h]');
    const blocks = []; jobs.forEach((js, d) => js.forEach((j, r) => { const x = document.createElement('div'); x.style.cssText = `position:absolute;left:12px;right:12px;top:${64 + r * 142}px;height:128px;border-radius:14px;background:#fff;border:1px solid ${LINE};padding:14px 16px;font:700 22px ID;color:${INK};box-shadow:0 6px 16px rgba(20,20,40,.06)`; x.innerHTML = `<div style="display:flex;gap:10px;align-items:center">${icon('film', 22, MUT, 2)}${j}</div><div style="margin-top:14px">${bar(90 + (d * 37 + r * 23) % 70, 10)}</div><div style="margin-top:9px">${bar(60 + (d * 19 + r * 41) % 60, 10)}</div>`; D[d].appendChild(x); blocks.push({ x, i: d * 3 + r }); }));
    const t0 = 0.35;
    for (let i = 0; i < 15; i += 3) cue('tick', st + t0 + i * 0.13, 0.35);
    return lt => {
      riseIn(C, lt, 0, 70);
      blocks.forEach(b => { const tb = t0 + b.i * 0.13; const k = sp(lt - tb, 13, 0.55); op(b.x, cl((lt - tb) / 0.08)); tf(b.x, `translateY(${(1 - k) * -90}px) scale(${0.85 + 0.15 * k})`); });
      const h = Math.round(38 * E3((lt - t0) / (15 * 0.13 + 0.8))); H.textContent = h + ' h';
      H.style.color = lt > t0 + 2.2 ? VIO : INK;
    };
  },
  // 4. "So this is the one place": headline + the app (sidebar nav + dashboard) slides in
  onePlace(root, p, at, st) {
    const nav = [['home', 'Dashboard'], ['chat', 'Chat'], ['plus', 'Create'], ['check', 'Approve & publish'], ['grid', 'Library'], ['palette', 'Styles']];
    const h = el(root, 'left:150px;top:330px', word('One place.', 150, INK, VIO));
    const h2 = el(root, 'left:150px;top:500px', `<div data-qa="read" style="font:600 36px ID;color:${MUT};white-space:nowrap">for all of it.</div>`);
    const C = el(root, 'left:880px;top:150px', card(900, 600, `<div style="position:absolute;left:0;top:0;bottom:0;width:290px;background:#FAFAFB;border-right:1px solid #EFEEF3;padding:28px 20px">
        <div style="display:flex;gap:12px;align-items:center;font:800 24px ID;margin-bottom:26px"><span style="width:40px;height:40px;border-radius:12px;background:${INK};display:grid;place-items:center">${icon('phone', 24, '#fff', 2)}</span>Your Content System</div>
        ${nav.map((n, i) => `<div data-n style="display:flex;gap:14px;align-items:center;padding:13px 14px;border-radius:999px;font:600 22px ID;color:${i ? '#3b3e48' : INK};margin-bottom:4px;${i ? '' : 'background:#fff;box-shadow:0 4px 14px rgba(20,20,40,.08)'}">${icon(n[0], 24, 'currentColor', 2)}${n[1]}</div>`).join('')}</div>
      <div style="position:absolute;left:320px;top:30px;right:30px"><div style="font:800 34px ID;letter-spacing:-.02em">Good morning</div><div style="font:500 20px ID;color:${MUT};margin-top:6px">Here's what's happening across your pages</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:24px">${[['Posts this week', '42', true], ['Waiting for you', '6'], ['Scheduled', '18'], ['Platforms', '5']].map(s => `<div data-s style="height:120px;border-radius:18px;padding:18px 20px;background:${s[2] ? INK : '#fff'};color:${s[2] ? '#fff' : INK};border:1px solid ${s[2] ? INK : LINE}"><div style="font:600 18px ID;opacity:.7">${s[0]}</div><div style="font:800 46px ID;letter-spacing:-.03em;margin-top:8px">${s[1]}</div></div>`).join('')}</div>
        <div style="margin-top:20px;height:110px;border-radius:18px;border:1px solid ${LINE};padding:18px 20px">${bar(330, 12)}<div style="height:12px"></div>${bar(240, 12)}<div style="height:12px"></div>${bar(280, 12)}</div></div>`));
    cue('whoosh', st + 0.25, 0.6);
    return lt => {
      letters(h, lt, 0.1, 0.04); riseIn(h2, lt, 0.5, 30);
      slideIn(C, lt, 0.3, 320); C.querySelectorAll('[data-n]').forEach((n, i) => riseIn(n, lt, 0.55 + i * 0.06, 16)); C.querySelectorAll('[data-s]').forEach((n, i) => popIn(n, lt, 0.8 + i * 0.08));
    };
  },
  // 5. "Drop one video in your Google Drive": Drive folder, a file is dragged in, thin progress fills
  drive(root, p, at, st) {
    const rows = [['Podcast ep 12.mp4', '1.2 GB'], ['Tuesday training.mov', '860 MB'], ['Client call clip.mp4', '240 MB']];
    const C = el(root, 'left:360px;top:120px', card(1200, 630, `<div style="padding:28px 36px;border-bottom:1px solid #EFEEF3;display:flex;align-items:center;gap:14px;font:700 26px ID;color:${MUT}">${icon('folder', 32, INK, 2)}<span style="color:${INK}">Google Drive</span> › Content › <span style="color:${INK}">Drop folder</span></div>
      <div data-new style="height:0;overflow:hidden"></div>
      ${rows.map(r => `<div style="display:flex;align-items:center;gap:20px;padding:22px 36px;border-bottom:1px solid #F2F1F5;font:600 26px ID"><span style="width:56px;height:56px;border-radius:14px;background:${SOFT};display:grid;place-items:center">${icon('film', 30, MUT, 2)}</span>${r[0]}<span style="margin-left:auto;color:${MUT};font:500 22px ID">${r[1]}</span></div>`).join('')}`));
    const NEW = C.querySelector('[data-new]');
    NEW.innerHTML = `<div style="display:flex;align-items:center;gap:20px;padding:22px 36px;border-bottom:1px solid #F2F1F5;background:#FBFAFF;font:700 26px ID;height:101px"><span style="width:56px;height:56px;border-radius:14px;background:${INK};display:grid;place-items:center">${icon('play', 26, '#fff', 2)}</span><div style="flex:1"><div>new-video.mp4</div><div style="margin-top:10px;width:420px;height:8px;border-radius:4px;background:#ECEBF1"><i data-pb style="display:block;height:8px;border-radius:4px;width:0;background:${VIO}"></i></div></div><span data-st style="color:${MUT};font:600 22px ID"></span></div>`;
    const F = el(root, 'left:0;top:0;z-index:6', `<div class="card" style="width:330px;height:96px;border-radius:18px;background:#fff;border:1px solid ${LINE};box-shadow:0 30px 70px rgba(20,20,40,.22);display:flex;align-items:center;gap:16px;padding:0 20px;font:700 24px ID"><span style="width:56px;height:56px;border-radius:14px;background:${INK};display:grid;place-items:center">${icon('play', 26, '#fff', 2)}</span>new-video.mp4</div>`);
    const cur = el(root, 'left:0;top:0;z-index:7', CURSOR);
    const td = at('Google Drive') + 0.1;
    cue('whoosh', st + td - 0.5, 0.4); cue('drop', st + td, 0.6); cue('ding', st + td + 1.2, 0.35);
    return lt => {
      riseIn(C, lt, 0, 60);
      const k = E3((lt - 0.35) / (td - 0.35)); const fx = lerp(1450, 560, k), fy = lerp(-120, 230, k);
      op(F, lt < td ? cl((lt - 0.3) / 0.1) : 1 - cl((lt - td) / 0.12)); tf(F, `translate(${fx}px,${fy}px) rotate(${(1 - k) * 8}deg) scale(${lerp(1, 0.92, k)})`);
      op(cur, lt < td + 0.4 ? cl((lt - 0.3) / 0.1) : 1 - cl((lt - td - 0.4) / 0.2)); tf(cur, `translate(${fx + 270}px,${fy + 60}px) scale(${SS.cursorSquish(lt, td)})`);
      const g = sp(lt - td, 14, 0.8); NEW.style.height = (101 * cl(g)) + 'px';
      const pb = E3((lt - td - 0.1) / 1.0); C.querySelector('[data-pb]').style.width = pb * 100 + '%'; C.querySelector('[data-st]').textContent = pb >= 1 ? 'Uploaded' : Math.round(pb * 100) + '%';
    };
  },
  // 6. "Claude Code cuts it into 20+ posts": the busy moment. Source tile + agent chip -> a grid of 20 posts
  multiply(root, p, at, st) {
    const src = el(root, 'left:140px;top:300px', `<div class="card" style="width:420px;height:236px;border-radius:22px;background:linear-gradient(160deg,#24242C,#0F0F14);box-shadow:0 30px 80px rgba(20,20,40,.25);display:grid;place-items:center">${icon('play', 70, '#fff', 2)}</div>`);
    const agent = el(root, 'left:140px;top:580px', `<div class="card" data-qa="read" style="width:420px;border-radius:22px;background:#fff;border:1px solid ${LINE};box-shadow:0 20px 50px rgba(20,20,40,.12);padding:20px 24px;display:flex;align-items:center;gap:16px"><span style="width:56px;height:56px;border-radius:16px;background:${INK};display:grid;place-items:center">${icon('spark', 30, '#fff', 1.8)}</span><div><div style="font:800 28px ID">Claude Code</div><div data-s style="font:600 20px ID;color:${MUT};margin-top:4px">Your AI agent</div></div><i data-sp style="margin-left:auto;width:30px;height:30px;border-radius:50%;border:3px solid #E6E4EF;border-top-color:${INK};display:block"></i></div>`);
    const G = el(root, 'left:690px;top:180px;width:1100px;height:600px');
    const kinds = ['reel', 'car', 'cap', 'reel', 'car', 'reel', 'cap', 'car', 'reel', 'cap', 'reel', 'car', 'cap', 'reel', 'car', 'reel', 'cap', 'car', 'reel', 'cap'];
    const tiles = kinds.map((k, i) => { const x = (i % 5) * 216, y = Math.floor(i / 5) * 148; const inner = k === 'reel' ? `<div style="position:absolute;inset:10px;border-radius:12px;background:linear-gradient(160deg,#2a2a33,#121217);display:grid;place-items:center">${icon('play', 34, '#fff', 2)}</div>` : k === 'car' ? `<div style="position:absolute;inset:12px;display:flex;gap:6px">${[0, 1, 2].map(j => `<div style="flex:1;border-radius:10px;background:${j ? SOFT : '#EDECF2'}"></div>`).join('')}</div>` : `<div style="padding:16px 16px">${bar(150, 10, '#DCDBE3')}<div style="height:10px"></div>${bar(120, 10)}<div style="height:10px"></div>${bar(136, 10)}</div>`; return el(G, `left:${x}px;top:${y}px`, `<div class="card" style="width:200px;height:132px;border-radius:18px;background:#fff;border:1px solid ${LINE};box-shadow:0 14px 30px rgba(20,20,40,.10);position:relative;overflow:hidden">${inner}</div>`); });
    const cnt = el(root, 'left:1060px;top:70px;z-index:5', `<div data-qa="read" class="h" style="display:flex;align-items:baseline;gap:12px;padding:16px 30px;border-radius:999px;background:${INK};color:#fff;font:800 44px ID;letter-spacing:-.02em;box-shadow:0 20px 50px rgba(20,20,40,.25);white-space:nowrap"><span data-c style="color:${VIO2};font-variant-numeric:tabular-nums">0</span> posts</div>`);
    const lines = el(root, 'left:0;top:0', svg(1920, 1080, `<path data-ln d="M560 418 C 640 418, 640 300, 690 270" fill="none" stroke="#CFCDD8" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/><path data-ln d="M560 418 C 640 418, 640 560, 690 620" fill="none" stroke="#CFCDD8" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>`));
    const tc = at('cuts') - 0.05, t20 = at('20+');
    for (let i = 0; i < 20; i += 4) cue('pop', st + tc + i * 0.07, 0.3);
    cue('stamp', st + t20, 0.5);
    return lt => {
      popIn(src, lt, 0.05); riseIn(agent, lt, 0.35, 30);
      agent.querySelector('[data-sp]').style.transform = `rotate(${lt * 400}deg)`; agent.querySelector('[data-s]').textContent = lt > tc ? 'Cutting your video…' : 'Your AI agent';
      lines.querySelectorAll('[data-ln]').forEach(l => op(l, cl((lt - tc + 0.3) / 0.3)));
      tiles.forEach((d, i) => { const t0 = tc + i * 0.07; const k = sp(lt - t0, 13, 0.55); op(d, cl((lt - t0) / 0.08)); tf(d, `translate(${(1 - k) * (-550 - (i % 5) * 216)}px,${(1 - k) * (180 - Math.floor(i / 5) * 148)}px) scale(${0.3 + 0.7 * k})`); });
      const n = Math.min(20, Math.max(0, Math.floor((lt - tc) / 0.07) + 1)); cnt.querySelector('[data-c]').textContent = lt < tc ? '0' : (lt > t20 ? '20+' : String(n));
      const s = SS.stamp(lt, Math.min(t20, tc + 0.2)); op(cnt, lt < tc ? 0 : s.op); tf(cnt, `scale(${lt < tc ? 0 : 0.55 + 0.45 * s.s})`);
    };
  },
  // 7. "Short clips, carousels and captions, all in your style": three format cards + one style chip
  formats(root, p, at, st) {
    const mk = (x, w, h, inner, label) => el(root, `left:${x}px;top:${206 + (530 - h) / 2}px;width:${w}px`, `<div class="card" style="width:${w}px;height:${h}px;border-radius:24px;background:#fff;border:1px solid ${LINE};box-shadow:0 30px 80px rgba(20,20,40,.12);position:relative;overflow:hidden">${inner}</div><div data-qa="read" style="margin-top:22px;text-align:center;font:800 32px ID;letter-spacing:-.02em">${label}</div>`);
    const A = mk(300, 290, 516, `<div style="position:absolute;inset:12px;border-radius:16px;background:linear-gradient(170deg,#2b2b34,#0f0f14)"><div style="position:absolute;left:50%;top:40%;transform:translate(-50%,-50%)">${icon('play', 64, '#fff', 2)}</div><div style="position:absolute;left:0;right:0;bottom:70px;text-align:center;font:800 26px ID;color:#fff">post every day</div><div style="position:absolute;left:24px;right:24px;bottom:30px;height:6px;border-radius:3px;background:rgba(255,255,255,.25)"><i data-pl style="display:block;height:6px;border-radius:3px;background:#fff;width:0"></i></div></div>`, 'Short clips');
    const B = mk(770, 420, 515, `<div data-sl style="position:absolute;left:0;top:0;height:100%;display:flex;gap:0">${[0, 1, 2].map(j => `<div style="width:420px;height:100%;padding:44px 40px;flex:none"><div style="font:800 ${j ? 40 : 54}px ID;letter-spacing:-.03em;line-height:1.05">${['3 ways to post more', 'Film once.', 'Approve, then post.'][j]}</div><div style="margin-top:28px">${bar(300, 14)}<div style="height:14px"></div>${bar(250, 14)}<div style="height:14px"></div>${bar(280, 14)}</div></div>`).join('')}</div><div style="position:absolute;left:0;right:0;bottom:26px;display:flex;justify-content:center;gap:10px">${[0, 1, 2].map(j => `<i data-dt style="width:10px;height:10px;border-radius:50%;background:#D5D3DD;display:block"></i>`).join('')}</div>`, 'Carousels');
    const Cc = mk(1300, 330, 420, `<div style="padding:34px 30px;font:600 24px ID;line-height:1.45;color:#2b2e38"><div data-ty style="min-height:150px"></div><div style="margin-top:20px;color:${MUT};font:600 22px ID">#contentsystem #creators</div></div>`, 'Captions');
    const chip = el(root, 'left:985px;top:104px;z-index:5', pill('Your style', { ic: 'palette', fs: 28, pad: '16px 28px' }));
    const capTxt = 'Filmed once on Tuesday. Here are the 3 things I wish I knew before my first client…';
    const [ta, tb, tc, ts] = [at('Short clips'), at('carousels'), at('captions'), at('your style')];
    cue('pop', st + ta, 0.45); cue('pop', st + tb, 0.45); cue('pop', st + tc, 0.45); cue('stamp', st + ts, 0.45);
    return lt => {
      [[A, ta], [B, tb], [Cc, tc]].forEach(([e, t0]) => { const k = sp(lt - t0 + 0.1, 12, 0.6); op(e, cl((lt - t0 + 0.1) / 0.1)); tf(e, `translateY(${(1 - k) * 140}px) rotate(${(1 - k) * 4}deg)`); });
      A.querySelector('[data-pl]').style.width = (100 * cl((lt - ta) / 3.5)) + '%';
      const u = pos(lt - tb - 0.9) / 1.0, fl = Math.floor(u), ps = Math.min(2, fl + E3(cl((u - fl - 0.5) / 0.5)));
      B.querySelector('[data-sl]').style.transform = `translateX(${-420 * ps}px)`;
      B.querySelectorAll('[data-dt]').forEach((d, j) => d.style.background = j === Math.round(ps) ? INK : '#D5D3DD');
      Cc.querySelector('[data-ty]').textContent = capTxt.slice(0, Math.max(0, Math.floor((lt - tc - 0.1) * 40)));
      const s = SS.stamp(lt, ts); op(chip, s.op); tf(chip, `translate(-50%,0) scale(${lt < ts ? 0 : s.s}) rotate(${s.rot * 0.5}deg)`);
      chip.querySelector('svg').style.color = VIO; chip.querySelector('svg').setAttribute('stroke', VIO);
    };
  },
  // 8. "Got a long video? ... intro and a thumbnail": long-form editor, intro block slides in, thumbnail pops
  longform(root, p, at, st) {
    const C = el(root, 'left:170px;top:110px', card(1120, 650, `<div style="padding:24px 30px;display:flex;align-items:center;gap:14px;font:800 28px ID">${icon('yt', 36, INK, 2)}YouTube edit<span style="margin-left:auto;font:600 22px ID;color:${MUT}">42:17</span></div>
      <div style="margin:0 30px;height:330px;border-radius:18px;background:linear-gradient(160deg,#26262e,#101015);position:relative;overflow:hidden"><div data-ph style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)">${icon('play', 74, '#fff', 2)}</div><div data-it style="position:absolute;left:40px;bottom:36px;font:800 44px ID;color:#fff;letter-spacing:-.03em;opacity:0">How I post every day</div></div>
      <div style="position:absolute;left:30px;right:30px;bottom:34px;height:190px">
        <div style="position:absolute;left:0;right:0;top:0;height:30px;display:flex;justify-content:space-between;font:600 18px ID;color:#A2A5AF">${['0:00', '10:00', '20:00', '30:00', '40:00'].map(x => `<span>${x}</span>`).join('')}</div>
        <div data-tr style="position:absolute;left:0;right:0;top:42px;height:64px;border-radius:12px;background:#EDECF2;overflow:hidden">${[...Array(46)].map((_, i) => `<i style="position:absolute;left:${10 + i * 22.6}px;top:${32 - (8 + (i * 37 % 22))}px;width:8px;height:${2 * (8 + (i * 37 % 22))}px;border-radius:4px;background:#C9C7D3"></i>`).join('')}</div>
        <div style="position:absolute;left:0;right:0;top:120px;height:44px;border-radius:12px;background:#F4F3F7"></div>
        <i data-hd style="position:absolute;top:30px;width:3px;height:150px;background:${INK};border-radius:2px;display:block"></i></div>`));
    const intro = el(C, 'left:30px;top:0;z-index:3', `<div data-qa="read" style="width:200px;height:64px;border-radius:12px;background:#fff;border:2px solid ${INK};display:flex;align-items:center;justify-content:center;gap:10px;font:800 24px ID;box-shadow:0 10px 26px rgba(20,20,40,.18)">${icon('spark', 24, INK, 2)}Intro</div>`);
    const th = el(root, 'left:1340px;top:250px', `<div class="card" style="width:420px;border-radius:22px;background:#fff;border:1px solid ${LINE};box-shadow:0 30px 80px rgba(20,20,40,.16);padding:16px"><div style="height:236px;border-radius:14px;background:#0F0F14;position:relative;overflow:hidden"><div style="position:absolute;right:-30px;bottom:-20px;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle at 50% 38%,#4a4a58 0 30%,transparent 31%),radial-gradient(ellipse at 50% 100%,#4a4a58 0 55%,transparent 56%)"></div><div style="position:absolute;left:20px;top:26px;font:800 46px ID;line-height:1;color:#fff;letter-spacing:-.04em">I POST<br>EVERY<br>DAY</div></div><div data-qa="read" style="margin-top:14px;display:flex;align-items:center;gap:10px;font:800 26px ID">${icon('image', 28, INK, 2)}Thumbnail</div></div>`);
    const ti = at('intro'), tt = at('thumbnail');
    cue('whoosh', st + ti - 0.15, 0.35); cue('pop', st + tt, 0.5);
    return lt => {
      riseIn(C, lt, 0, 60);
      const k = sp(lt - ti + 0.1, 12, 0.7); op(intro, cl((lt - ti + 0.1) / 0.08)); tf(intro, `translate(${(1 - k) * -260}px,${420 + 42}px)`);
      C.querySelector('[data-tr]').style.marginLeft = (210 * cl(k)) + 'px'; C.querySelector('[data-hd]').style.left = (40 + 900 * cl(lt / 6)) + 'px';
      const it = C.querySelector('[data-it]'); riseIn(it, lt, ti + 0.2, 20); op(C.querySelector('[data-ph]'), 1 - cl((lt - ti) / 0.2));
      const g = sp(lt - tt + 0.05, 12, 0.6); op(th, cl((lt - tt + 0.05) / 0.08)); tf(th, `translateY(${(1 - g) * 220}px) rotate(${(1 - g) * 8 + 2 * cl(g)}deg)`);
    };
  },
  // 9. "But nothing goes out until you say so": a post waits behind the approval gate
  gate(root, p, at, st) {
    const back = [0, 1].map(i => el(root, `left:${660 + (i ? 60 : 30)}px;top:${170 - (i ? 40 : 20)}px`, card(600, 560, '', `opacity:${i ? 0.45 : 0.7};background:#FBFBFC`)));
    const C = el(root, 'left:660px;top:170px', card(600, 560, `<div style="padding:26px 30px;display:flex;align-items:center;gap:14px;font:800 26px ID"><span style="width:48px;height:48px;border-radius:50%;background:${SOFT};display:grid;place-items:center">${icon('user', 26, MUT, 2)}</span>Your page<span style="margin-left:auto">${icon('ig', 30, INK, 2)}</span></div>
      <div style="margin:0 30px;height:250px;border-radius:16px;background:linear-gradient(160deg,#2b2b34,#0f0f14);display:grid;place-items:center">${icon('play', 60, '#fff', 2)}</div>
      <div style="padding:24px 30px">${bar(460, 14)}<div style="height:14px"></div>${bar(360, 14)}</div>`));
    const st0 = el(root, 'left:960px;top:690px;z-index:4', pill('Waiting for your approval', { ic: 'lock', fs: 30, pad: '20px 34px', bg: INK, fg: '#fff', bd: false, sh: '0 20px 50px rgba(20,20,40,.25)' }));
    cue('pop', st + 0.6, 0.4);
    return lt => {
      back.forEach((b, i) => riseIn(b, lt, 0.1 + i * 0.08, 60)); riseIn(C, lt, 0, 70);
      const s = SS.stamp(lt, 0.6); op(st0, s.op); tf(st0, `translate(-50%,0) scale(${lt < 0.6 ? 0 : s.s})`);
    };
  },
  // 10. "Everything lands on a smart calendar, and you approve it": posts drop into slots, cursor approves one
  calendar(root, p, at, st) {
    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const C = el(root, 'left:230px;top:104px', card(1460, 660, `<div style="padding:26px 36px;display:flex;align-items:center;gap:14px;font:800 32px ID;letter-spacing:-.02em">${icon('cal', 36, INK, 2)}Content calendar<span style="margin-left:auto;font:600 22px ID;color:${MUT}">Dec 1 – 7</span></div>
      <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:14px;padding:0 36px">${days.map(d => `<div data-d style="height:520px;border-radius:18px;background:#F7F6FA;position:relative"><div style="padding:14px 16px;font:700 22px ID;color:${MUT}">${d}</div></div>`).join('')}</div>`));
    const D = C.querySelectorAll('[data-d]');
    const evs = [[0, 0, 'reel', 'Reel'], [0, 1, 'car', 'Carousel'], [1, 0, 'tt', 'TikTok'], [2, 0, 'yt', 'YouTube'], [2, 1, 'li', 'LinkedIn'], [3, 0, 'reel', 'Reel'], [4, 0, 'car', 'Carousel'], [4, 1, 'fb', 'Facebook'], [5, 0, 'tt', 'TikTok'], [6, 0, 'reel', 'Reel']];
    const X = evs.map(([d, r, k, t], i) => { const x = document.createElement('div'); x.style.cssText = `position:absolute;left:10px;right:10px;top:${58 + r * 150}px;height:136px;border-radius:14px;background:#fff;border:1px solid ${LINE};box-shadow:0 6px 16px rgba(20,20,40,.06);padding:14px;font:700 20px ID`; x.innerHTML = `<div style="display:flex;align-items:center;gap:8px">${icon(k === 'reel' ? 'play' : k === 'car' ? 'layers' : k, 20, INK, 2)}${t}</div><div style="margin-top:12px">${bar(110, 9)}</div><div data-ap style="position:absolute;left:12px;right:12px;bottom:12px;height:34px;border-radius:999px;background:${SOFT};font:700 17px ID;color:${MUT};display:flex;align-items:center;justify-content:center;gap:6px">Review</div>`; D[d].appendChild(x); return x; });
    const cur = el(root, 'left:0;top:0;z-index:7', CURSOR); const rp = ripple(root);
    const td = 0.25, ta = at('approve') + 0.15; const target = 3; // Wed YouTube -> index 3
    cue('ticks', st + td, 0.3); cue('click', st + ta, 0.7); cue('ding', st + ta + 0.12, 0.35);
    return lt => {
      riseIn(C, lt, 0, 60);
      X.forEach((x, i) => { const t0 = td + i * 0.09; const k = sp(lt - t0, 13, 0.5); op(x, cl((lt - t0) / 0.08)); tf(x, `translateY(${(1 - k) * -140}px) scale(${0.8 + 0.2 * k})`); });
      // the approved chip (Wed, top) sits at C(230,104) + grid offsets
      const tx = 230 + 36 + 2 * ((1460 - 72 - 6 * 14) / 7 + 14) + 100, ty = 104 + 98 + 58 + 136 - 30;
      const k = E3((lt - ta + 0.75) / 0.7); op(cur, lt > ta - 0.8 ? cl((lt - ta + 0.8) / 0.1) : 0); tf(cur, `translate(${lerp(1500, tx, k)}px,${lerp(880, ty, k)}px) scale(${SS.cursorSquish(lt, ta)})`); doRipple(rp, lt, ta, tx, ty);
      const ap = X[target].querySelector('[data-ap]'); const on = lt > ta; ap.style.background = on ? INK : SOFT; ap.style.color = on ? '#fff' : MUT; ap.innerHTML = on ? icon('check', 18, '#fff', 3) + 'Approved' : 'Review'; ap.style.transform = `scale(${SS.press(lt, ta)})`;
    };
  },
  // 11. "It posts to Instagram, TikTok, YouTube, Facebook and LinkedIn": post card wires to five platform tiles
  platforms(root, p, at, st) {
    const P = [['ig', 'Instagram'], ['tt', 'TikTok'], ['yt', 'YouTube'], ['fb', 'Facebook'], ['li', 'LinkedIn']];
    const C = el(root, 'left:170px;top:220px', card(470, 450, `<div style="margin:22px;height:250px;border-radius:16px;background:linear-gradient(160deg,#2b2b34,#0f0f14);display:grid;place-items:center">${icon('play', 56, '#fff', 2)}</div><div style="padding:0 26px">${bar(360, 13)}<div style="height:12px"></div>${bar(260, 13)}</div><div style="position:absolute;left:26px;bottom:24px;display:flex;align-items:center;gap:8px;font:700 20px ID;color:${INK}">${icon('check', 20, INK, 3)}Approved</div>`));
    const ys = [130, 270, 410, 550, 690];
    const L = el(root, 'left:0;top:0', svg(1920, 1080, ys.map((y, i) => `<path data-l="${i}" d="M640 445 C 860 445, 900 ${y + 50}, 1130 ${y + 50}" fill="none" stroke="#C9C7D3" stroke-width="3" stroke-linecap="round"/>`).join('')));
    const tiles = P.map((q, i) => el(root, `left:1130px;top:${ys[i]}px`, `<div class="card" style="width:600px;height:100px;border-radius:22px;background:#fff;border:1px solid ${LINE};box-shadow:0 16px 40px rgba(20,20,40,.10);display:flex;align-items:center;gap:20px;padding:0 24px;font:800 30px ID"><span style="width:62px;height:62px;border-radius:18px;background:${SOFT};display:grid;place-items:center">${icon(q[0], 36, INK, 2)}</span><span data-qa="read">${q[1]}</span><span data-ok style="margin-left:auto;display:flex;align-items:center;gap:8px;padding:10px 18px;border-radius:999px;background:${INK};color:#fff;font:700 20px ID">${icon('check', 20, '#fff', 3)}Posted</span></div>`));
    const conn = el(root, 'left:405px;top:150px', pill('Your connections', { ic: 'globe', fs: 24, pad: '12px 22px' }));
    const tw = P.map(q => at(q[1]) - 0.05), tcn = at('connections');
    tw.forEach((t, i) => cue('pop', st + t + 0.25, 0.35)); cue('ding', st + tw[4] + 0.4, 0.3);
    return lt => {
      riseIn(C, lt, 0, 50);
      tiles.forEach((d, i) => { const t0 = Math.min(tw[i] - 0.2, 0.25 + i * 0.1); slideIn(d, lt, t0, 200); const ok = d.querySelector('[data-ok]'); const s = SS.stamp(lt, tw[i] + 0.2); op(ok, s.op); tf(ok, `scale(${lt < tw[i] + 0.2 ? 0 : 0.6 + 0.4 * s.s})`); drawPath(L.querySelector(`[data-l="${i}"]`), E3((lt - tw[i] + 0.15) / 0.4)); });
      L.querySelectorAll('path').forEach((pth, i) => pth.setAttribute('stroke', lt > tw[i] + 0.2 ? INK : '#C9C7D3'));
      const s = SS.stamp(lt, tcn); op(conn, s.op); tf(conn, `translate(-50%,0) scale(${lt < tcn ? 0 : s.s})`);
    };
  },
  // 12. "Need something else? Ask your agent in Chat": the Chat page, prompt types, agent answers
  chat(root, p, at, st) {
    const C = el(root, 'left:360px;top:100px', card(1200, 660, `<div style="padding:24px 34px;border-bottom:1px solid #EFEEF3;display:flex;align-items:center;gap:14px;font:800 30px ID">${icon('chat', 34, INK, 2)}Chat<span style="margin-left:auto;font:600 20px ID;color:${MUT};display:flex;gap:8px;align-items:center">${icon('spark', 22, MUT, 2)}Claude Code</span></div>
      <div data-u style="position:absolute;right:34px;top:118px;max-width:720px;padding:20px 26px;border-radius:22px 22px 6px 22px;background:${INK};color:#fff;font:600 27px ID;line-height:1.4"></div>
      <div data-a style="position:absolute;left:34px;top:290px;width:760px;display:flex;gap:16px"><span style="width:52px;height:52px;flex:none;border-radius:16px;background:${SOFT};display:grid;place-items:center">${icon('spark', 28, INK, 1.8)}</span><div data-b style="padding:20px 26px;border-radius:22px 22px 22px 6px;background:${SOFT};font:600 27px ID;line-height:1.4;color:#2b2e38;min-height:60px"></div></div>
      <div style="position:absolute;left:34px;right:34px;bottom:30px;height:84px;border-radius:20px;border:1px solid ${LINE};background:#fff;display:flex;align-items:center;padding:0 16px 0 26px;font:600 26px ID;color:#2b2e38"><span data-in style="flex:1;white-space:nowrap;overflow:hidden"></span><span data-snd style="width:56px;height:56px;border-radius:16px;background:${INK};display:grid;place-items:center">${icon('send', 26, '#fff', 2)}</span></div>`));
    const Q = 'Make a 30 second promo from Tuesday\'s video', A = 'On it. Your draft will be in Approve & publish soon.';
    const rp = ripple(root); const t0 = 0.35, ts = t0 + Q.length / 34 + 0.15, ta = ts + 0.5;
    cue('typing', st + t0, 0.25); cue('click', st + ts, 0.6);
    return lt => {
      riseIn(C, lt, 0, 60); const inp = C.querySelector('[data-in]'), u = C.querySelector('[data-u]'), a = C.querySelector('[data-a]'), b = C.querySelector('[data-b]');
      const n = Math.max(0, Math.floor((lt - t0) * 34)); inp.textContent = lt < ts ? Q.slice(0, n) : ''; if (lt < ts && lt > t0) inp.innerHTML += `<i style="display:inline-block;width:3px;height:30px;background:${INK};vertical-align:middle;margin-left:2px"></i>`;
      if (lt <= t0) { inp.textContent = 'Ask your agent for anything'; inp.style.color = '#A2A5AF'; } else inp.style.color = '#2b2e38';
      C.querySelector('[data-snd]').style.transform = `scale(${SS.press(lt, ts)})`; doRipple(rp, lt, ts, 360 + 1200 - 34 - 44, 100 + 660 - 30 - 42);
      u.textContent = Q; riseIn(u, lt, ts + 0.05, 30); riseIn(a, lt, ta - 0.2, 24);
      b.innerHTML = lt < ta ? `<span style="letter-spacing:6px;opacity:${0.5 + 0.5 * Math.sin(lt * 12)}">•••</span>` : A.slice(0, Math.floor((lt - ta) * 45));
    };
  },
  // 13. (dark) "Running an agency? ... name, logo, colors and domain": the app re-brands itself, one property at a time
  whitelabel(root, p, at, st) {
    const C = el(root, 'left:380px;top:110px', card(1160, 640, `<div style="height:72px;background:#F4F3F7;display:flex;align-items:center;gap:12px;padding:0 24px">${'<i style="width:14px;height:14px;border-radius:50%;background:#D9D7E3;display:block"></i>'.repeat(3)}<div style="margin-left:22px;width:560px;height:42px;border-radius:21px;background:#fff;display:flex;align-items:center;gap:10px;padding:0 20px;font:600 21px ID;color:#5b5e69">${icon('lock', 18, '#8a8d99', 2)}<span data-url>app.yourcontentsystem.com</span></div></div>
      <div style="position:absolute;left:0;top:72px;bottom:0;width:300px;background:#FAFAFB;border-right:1px solid #EFEEF3;padding:28px 22px">
        <div style="display:flex;gap:12px;align-items:center;font:800 23px ID;margin-bottom:30px"><span data-logo style="width:44px;height:44px;border-radius:12px;background:${INK};display:grid;place-items:center;color:#fff;font:800 24px ID">${icon('phone', 24, '#fff', 2)}</span><span data-name style="white-space:nowrap">Your Content System</span></div>
        ${['Dashboard', 'Chat', 'Create', 'Approve & publish', 'Library'].map((n, i) => `<div style="padding:13px 16px;border-radius:999px;font:600 21px ID;color:#3b3e48;margin-bottom:4px;${i ? '' : 'background:#fff;box-shadow:0 4px 14px rgba(20,20,40,.08)'}">${n}</div>`).join('')}</div>
      <div style="position:absolute;left:340px;top:110px;right:40px"><div style="font:800 36px ID;letter-spacing:-.02em">Branding</div>
        <div style="margin-top:26px;display:grid;grid-template-columns:170px 1fr;row-gap:22px;align-items:center;font:600 23px ID;color:${MUT}">
          <div>App name</div><div data-f="0" style="height:58px;border-radius:14px;border:1px solid ${LINE};display:flex;align-items:center;padding:0 18px;color:${INK}"><span data-fname>Your Content System</span></div>
          <div>Logo</div><div data-f="1" style="height:58px;display:flex;align-items:center;gap:14px;color:${INK}"><span data-flogo style="width:58px;height:58px;border-radius:14px;background:${INK};display:grid;place-items:center">${icon('phone', 28, '#fff', 2)}</span><span style="font:600 21px ID;color:${MUT}">Upload</span></div>
          <div>Colors</div><div data-f="2" style="display:flex;gap:14px">${['#141418', '#3F4A5A', '#7A8597', '#C9CED6'].map((c, i) => `<i data-sw="${i}" style="width:52px;height:52px;border-radius:50%;background:${c};display:block;box-shadow:0 0 0 1px ${LINE}"></i>`).join('')}</div>
          <div>Domain</div><div data-f="3" style="height:58px;border-radius:14px;border:1px solid ${LINE};display:flex;align-items:center;padding:0 18px;color:${INK}"><span data-fdom>app.yourcontentsystem.com</span></div></div></div>`));
    const N = 'Northside Studio', DOM = 'app.northsidestudio.com';
    const tn = at('name'), tl = at('logo'), tcol = at('colors'), td = at('domain');
    [tn, tl, tcol, td].forEach(t => cue('click', st + t, 0.45));
    return lt => {
      const g = sp(lt, 9, 0.8); tf(C, `perspective(2600px) rotateX(${(1 - g) * 14}deg) translateY(${(1 - g) * 110}px) scale(${lerp(0.9, 1, g)})`); op(C, cl(lt / 0.15));
      const nm = lt < tn ? 'Your Content System' : N.slice(0, Math.max(1, Math.floor((lt - tn) * 30)));
      C.querySelector('[data-fname]').textContent = nm; C.querySelector('[data-name]').textContent = nm;
      const lg = lt >= tl; const logoHTML = lg ? 'N' : icon('phone', 24, '#fff', 2);
      ['[data-logo]', '[data-flogo]'].forEach(q => { const e = C.querySelector(q); if (e._s !== lg) { e._s = lg; e.innerHTML = lg ? `<span style="font:800 ${q === '[data-logo]' ? 24 : 30}px ID;color:#fff">N</span>` : icon('phone', q === '[data-logo]' ? 24 : 28, '#fff', 2); } e.style.transform = `scale(${lt > tl ? 0.6 + 0.4 * sp(lt - tl, 15, 0.5) : 1})`; e.style.background = lg ? '#3F4A5A' : INK; });
      C.querySelectorAll('[data-sw]').forEach((s, i) => { const sel = lt > tcol ? i === 1 : i === 0; s.style.boxShadow = sel ? `0 0 0 4px #fff,0 0 0 7px ${i === 1 && lt > tcol ? VIO : INK}` : `0 0 0 1px ${LINE}`; s.style.transform = `scale(${sel && lt > tcol ? 1 + 0.12 * Math.exp(-(lt - tcol) * 5) : 1})`; });
      const dm = lt < td ? 'app.yourcontentsystem.com' : DOM.slice(0, Math.max(4, Math.floor((lt - td) * 32)));
      C.querySelector('[data-fdom]').textContent = dm; C.querySelector('[data-url]').textContent = dm;
      C.querySelectorAll('[data-f]').forEach((f, i) => { const t = [tn, tl, tcol, td][i]; const on = lt > t && lt < ([tl, tcol, td, 99][i]); f.style.outline = on ? `2px solid ${INK}` : 'none'; f.style.outlineOffset = '4px'; f.style.borderRadius = '14px'; });
    };
  },
  // 14. "Every client gets a sub account ... You run everything": agency node, three sub accounts, socials connect, approve
  clients(root, p, at, st) {
    const top = el(root, 'left:760px;top:96px', `<div class="card" style="width:400px;height:110px;border-radius:24px;background:${INK};color:#fff;display:flex;align-items:center;gap:18px;padding:0 26px;box-shadow:0 26px 60px rgba(20,20,40,.25)"><span style="width:60px;height:60px;border-radius:16px;background:#3F4A5A;display:grid;place-items:center;font:800 30px ID">N</span><div><div data-qa="read" style="font:800 30px ID">Northside Studio</div><div style="font:600 20px ID;opacity:.65;margin-top:2px">Your agency</div></div></div>`);
    const names = [['Bright Dental', 'BD'], ['Peak Fitness', 'PF'], ['Oak & Co', 'OC']];
    const xs = [250, 760, 1270];
    const L = el(root, 'left:0;top:0', svg(1920, 1080, xs.map((x, i) => `<path data-l="${i}" d="M960 206 C 960 290, ${x + 200} 270, ${x + 200} 350" fill="none" stroke="#BDBBC8" stroke-width="3" stroke-linecap="round"/>`).join('')));
    const subs = names.map((n, i) => el(root, `left:${xs[i]}px;top:350px`, card(400, 410, `<div style="padding:24px;display:flex;align-items:center;gap:14px"><span style="width:54px;height:54px;border-radius:50%;background:${SOFT};display:grid;place-items:center;font:800 20px ID;color:#3b3e48">${n[1]}</span><div><div data-qa="read" style="font:800 27px ID">${n[0]}</div><div style="font:600 19px ID;color:${MUT}">Sub account</div></div></div>
      <div style="padding:0 24px;font:700 19px ID;color:${MUT}">Socials</div><div style="padding:12px 24px;display:flex;gap:10px">${['ig', 'tt', 'yt', 'fb', 'li'].map(k => `<span data-so style="width:58px;height:58px;border-radius:16px;border:1px dashed #CFCDD8;display:grid;place-items:center;color:#BDBBC8">${icon(k, 28, 'currentColor', 2)}</span>`).join('')}</div>
      <div style="margin:16px 24px 0;height:110px;border-radius:16px;background:#FAFAFB;border:1px solid #EFEEF3;padding:14px 16px">${bar(220, 11)}<div style="height:10px"></div>${bar(160, 11)}<div data-ap style="position:absolute;left:40px;right:40px;bottom:36px;height:44px;border-radius:999px;background:${SOFT};color:${MUT};font:700 20px ID;display:flex;align-items:center;justify-content:center;gap:8px">Review</div></div>`)));
    const ring = el(root, 'left:960px;top:151px;width:440px;height:150px;border-radius:40px;border:3px solid ' + VIO + ';opacity:0');
    const ts = at('sub account'), tc = at('connect their socials'), ta = at('approve'), tr = at('You run');
    cue('whoosh', st + ts - 0.2, 0.3); [0, 1, 2].forEach(i => cue('pop', st + ts + i * 0.12, 0.35)); cue('ticks', st + tc, 0.25); cue('ding', st + ta + 0.1, 0.35); cue('swell2', st + tr, 0.4);
    return lt => {
      popIn(top, lt, 0.05);
      subs.forEach((s, i) => { const t0 = Math.min(ts, 0.5) + i * 0.12; const k = sp(lt - t0, 11, 0.62); op(s, cl((lt - t0) / 0.1)); tf(s, `translateY(${(1 - k) * 160}px)`); drawPath(L.querySelector(`[data-l="${i}"]`), E3((lt - t0) / 0.5));
        s.querySelectorAll('[data-so]').forEach((so, j) => { const on = lt > tc + 0.1 + i * 0.1 + j * 0.06; so.style.border = on ? `1px solid ${LINE}` : '1px dashed #CFCDD8'; so.style.color = on ? INK : '#BDBBC8'; so.style.background = on ? '#fff' : 'transparent'; so.style.transform = `scale(${on ? 0.8 + 0.2 * sp(lt - (tc + 0.1 + i * 0.1 + j * 0.06), 15, 0.5) : 1})`; });
        const ap = s.querySelector('[data-ap]'); const on = lt > ta + 0.05 + i * 0.12; ap.style.background = on ? INK : SOFT; ap.style.color = on ? '#fff' : MUT; ap.innerHTML = on ? icon('check', 20, '#fff', 3) + 'Approved' : 'Review'; });
      const k = E3((lt - tr) / 0.5); op(ring, lt > tr ? 1 - 0.3 * k : 0); tf(ring, `translate(-50%,-50%) scale(${0.9 + 0.1 * k})`);
    };
  },
  // 15. Setup checklist (mirrors onboarding): six steps, each highlights + shows its detail panel, then checks off
  setup(root, p, at, st) {
    const S = [['palette', 'Brand it', 'brand it'], ['folder', 'Connect your Google Drive script', 'Google Drive script'], ['spark', 'Connect Claude Code', 'Connect Claude Code'], ['plus', 'Make your first post', 'Make your'], ['check', 'Approve and post it', 'Approve it'], ['users', 'Invite your first client', 'invite']];
    const L = el(root, 'left:150px;top:96px', card(820, 680, `<div style="padding:30px 36px 18px;display:flex;align-items:center;justify-content:space-between"><div data-qa="read" style="font:800 36px ID;letter-spacing:-.02em">Get set up</div><div style="font:700 22px ID;color:${MUT}"><span data-ct>0</span> of 6</div></div><div style="margin:0 36px 10px;height:8px;border-radius:4px;background:#ECEBF1"><i data-pr style="display:block;height:8px;border-radius:4px;background:${INK};width:0"></i></div>
      ${S.map((s, i) => `<div data-r="${i}" style="position:relative;margin:0 20px;padding:16px 18px;border-radius:18px;display:flex;align-items:center;gap:18px;font:700 27px ID;color:#3b3e48"><span data-ck style="width:50px;height:50px;border-radius:50%;border:2px solid #D5D3DD;display:grid;place-items:center;font:800 21px ID;color:${MUT};flex:none">${i + 1}</span><span data-ic style="color:${MUT}">${icon(s[0], 28, 'currentColor', 2)}</span><span style="white-space:nowrap">${s[1]}</span></div>`).join('')}`));
    const P = el(root, 'left:1030px;top:156px;width:740px;height:560px');
    const panels = [
      `<div style="font:800 30px ID">Your brand</div><div style="margin-top:22px;display:flex;align-items:center;gap:18px"><span style="width:84px;height:84px;border-radius:22px;background:#3F4A5A;color:#fff;display:grid;place-items:center;font:800 40px ID">N</span><div><div style="font:800 30px ID">Northside Studio</div><div style="font:600 21px ID;color:${MUT}">Logo, colors, login screen</div></div></div><div style="margin-top:26px;display:flex;gap:14px">${['#141418', '#3F4A5A', '#7A8597', '#C9CED6'].map(c => `<i style="width:54px;height:54px;border-radius:50%;background:${c};display:block;box-shadow:0 0 0 1px ${LINE}"></i>`).join('')}</div>`,
      `<div style="display:flex;align-items:center;gap:16px;font:800 30px ID">${icon('folder', 36, INK, 2)}Google Drive script</div><div style="margin-top:22px;display:flex;align-items:center;gap:18px;padding:20px;border-radius:18px;background:#FAFAFB;border:1px solid #EFEEF3"><span style="width:80px;height:80px;border-radius:20px;background:${INK};display:grid;place-items:center">${icon('laptop', 44, '#fff', 1.8)}</span><div><div style="font:800 26px ID">Do this one on a computer</div><div style="font:600 20px ID;color:${MUT};margin-top:4px">Copy, paste, deploy. About 3 minutes.</div></div></div><div data-tg style="margin-top:22px;font:700 22px ID;color:${MUT};display:flex;align-items:center;gap:10px">${icon('check', 22, MUT, 3)}<span>Waiting for the script</span></div>`,
      `<div style="display:flex;align-items:center;gap:16px;font:800 30px ID">${icon('spark', 36, INK, 2)}Claude Code</div><div style="margin-top:22px;display:flex;align-items:center;justify-content:space-between;padding:20px 24px;border-radius:18px;background:#FAFAFB;border:1px solid #EFEEF3;font:700 24px ID">Your AI agent<span data-sw style="width:84px;height:46px;border-radius:23px;background:#D5D3DD;position:relative;display:block"><i style="position:absolute;top:5px;left:5px;width:36px;height:36px;border-radius:50%;background:#fff;display:block;box-shadow:0 2px 6px rgba(0,0,0,.2)"></i></span></div><div style="margin-top:18px;font:600 21px ID;color:${MUT}">It makes your posts, edits and thumbnails.</div>`,
      `<div style="font:800 30px ID">Your first post</div><div style="margin-top:20px;display:flex;gap:16px">${[0, 1, 2].map(j => `<div style="width:190px;height:250px;border-radius:16px;${j ? 'background:#F4F3F7' : 'background:linear-gradient(170deg,#2b2b34,#0f0f14)'};display:grid;place-items:center">${j ? '' : icon('play', 44, '#fff', 2)}</div>`).join('')}</div>`,
      `<div style="font:800 30px ID">Ready to post</div><div style="margin-top:20px;display:flex;gap:18px;align-items:center"><div style="width:190px;height:250px;border-radius:16px;background:linear-gradient(170deg,#2b2b34,#0f0f14);display:grid;place-items:center">${icon('play', 44, '#fff', 2)}</div><div><div style="display:flex;gap:10px">${['ig', 'tt', 'yt', 'fb', 'li'].map(k => `<span style="width:52px;height:52px;border-radius:14px;background:${SOFT};display:grid;place-items:center">${icon(k, 26, INK, 2)}</span>`).join('')}</div><div data-btn style="margin-top:24px;display:inline-flex;align-items:center;gap:10px;padding:16px 30px;border-radius:999px;background:${INK};color:#fff;font:800 24px ID">Approve and post</div></div></div>`,
      `<div style="font:800 30px ID">Invite a client</div><div style="margin-top:22px;height:68px;border-radius:16px;border:1px solid ${LINE};display:flex;align-items:center;gap:14px;padding:0 20px;font:600 24px ID;color:${INK}">${icon('mail', 28, MUT, 2)}<span data-em></span></div><div style="margin-top:18px;display:inline-flex;align-items:center;gap:10px;padding:16px 30px;border-radius:999px;background:${INK};color:#fff;font:800 24px ID">Send invite</div><div style="margin-top:18px;font:600 21px ID;color:${MUT}">They get their own sub account.</div>`,
    ].map(h => el(P, 'left:0;top:0;width:740px', card(740, 470, `<div style="padding:40px 44px">${h}</div>`)));
    const ts = S.map(s => at(s[2]) - 0.15); const tEnd = ts[5] + 2.4; // last row checks while the outro line starts
    const tclick = at('post it') - 0.2;
    const cur = el(root, 'left:0;top:0;z-index:8', CURSOR); const rp = ripple(root);
    ts.forEach((t, i) => cue('whoosh', st + t, 0.2)); ts.forEach((t, i) => cue('tick', st + (i < 5 ? ts[i + 1] : tEnd), 0.45)); cue('click', st + tclick, 0.6);
    return lt => {
      riseIn(L, lt, 0, 50);
      const act = ts.reduce((m, t, i) => lt >= t ? i : m, -1); const done = i => lt >= (i < 5 ? ts[i + 1] : tEnd);
      let nd = 0;
      L.querySelectorAll('[data-r]').forEach((r, i) => { const a = i === act && !done(i); r.style.background = a ? '#F4F3F7' : 'transparent'; r.style.color = a || done(i) ? INK : '#3b3e48'; r.querySelector('[data-ic]').style.color = a ? INK : MUT;
        const ck = r.querySelector('[data-ck]'); if (done(i)) { nd++; if (!ck._d) { ck._d = 1; ck.innerHTML = icon('check', 26, '#fff', 3); } ck.style.background = INK; ck.style.borderColor = INK; const tdn = i < 5 ? ts[i + 1] : tEnd; ck.style.transform = `scale(${0.7 + 0.3 * sp(lt - tdn, 15, 0.45)})`; } else { if (ck._d) { ck._d = 0; ck.innerHTML = String(i + 1); } ck.style.background = '#fff'; ck.style.borderColor = a ? INK : '#D5D3DD'; ck.style.color = a ? INK : MUT; ck.style.transform = 'none'; }
        op(r, cl((lt - 0.2 - i * 0.07) / 0.2)); });
      L.querySelector('[data-ct]').textContent = nd; L.querySelector('[data-pr]').style.width = (nd / 6 * 100) + '%';
      panels.forEach((pn, i) => { const on = i === act; const t0 = ts[i]; const t1 = i < 5 ? ts[i + 1] : 99; if (lt < t0 - 0.01 || lt > t1 + 0.2) { op(pn, 0); return; } const kin = E4((lt - t0) / 0.45), kout = cl((lt - t1) / 0.2); op(pn, kin * (1 - kout)); blur(pn, (1 - kin) * 8 + kout * 11); tf(pn, `translateY(${(1 - kin) * 40 - kout * 20}px)`); });
      // panel details
      const sw = panels[2].querySelector('[data-sw]'); const ton = ts[2] + 1.0; const kk = E3((lt - ton) / 0.25); sw.style.background = lt > ton ? INK : '#D5D3DD'; sw.firstChild.style.left = (5 + 38 * kk) + 'px';
      const tg = panels[1].querySelector('[data-tg]'); if (lt > ts[1] + 2.0) { tg.style.color = INK; tg.lastChild.textContent = 'Script connected'; } else { tg.style.color = MUT; tg.lastChild.textContent = 'Waiting for the script'; }
      panels[5].querySelector('[data-em]').textContent = 'hello@brightdental.com'.slice(0, Math.max(0, Math.floor((lt - ts[5] - 0.3) * 30)));
      const bx = 1030 + 44 + 190 + 18 + 150, by = 156 + 40 + 36 + 20 + 52 + 24 + 30; const k = E3((lt - tclick + 0.7) / 0.65);
      op(cur, lt > tclick - 0.75 && lt < tclick + 0.9 ? 1 : 0); tf(cur, `translate(${lerp(1700, bx, k)}px,${lerp(860, by, k)}px) scale(${SS.cursorSquish(lt, tclick)})`); doRipple(rp, lt, tclick, bx, by);
      panels[4].querySelector('[data-btn]').style.transform = `scale(${SS.press(lt, tclick)})`;
    };
  },
  // 16. end card (dark): wordmark, ten-minute pill
  end(root, p, at, st) {
    const l1 = el(root, 'left:0;right:0;top:330px;display:flex;justify-content:center', word('Your Content', 150, '#fff'));
    const l2 = el(root, 'left:0;right:0;top:492px;display:flex;justify-content:center', word('System.', 150, '#fff', VIO2));
    const pl = el(root, 'left:960px;top:716px', pill('Setup takes about 10 minutes', { ic: 'clock', bg: 'rgba(255,255,255,.08)', fg: '#fff', bdc: 'rgba(255,255,255,.18)', sh: 'none', fs: 28, pad: '16px 30px' }));
    const tp = at('ten minutes');
    cue('swell', st + 0.0, 0.7); cue('stamp', st + tp, 0.35);
    return lt => { letters(l1, lt, 0.1, 0.03); letters(l2, lt, 0.32, 0.03); riseIn(pl, lt, Math.min(tp, 1.4), 24, 'translateX(-50%)'); };
  },
};

// ---------- scene list (anchored to spoken phrases) ----------
const SCN = [
  { at: 0, type: 'brand', dark: true, id: 'welcome', noCap: true },
  { at: 'You already record', type: 'record', tr: 'zoom', id: 'record', z: 1.06 },
  { at: 'into posts', type: 'grind', tr: 'up', id: 'grind', z: 1.06 },
  { at: 'So this is', type: 'onePlace', tr: 'left', id: 'oneplace', z: 1.06 },
  { at: 'Drop one video', type: 'drive', tr: 'zoom', id: 'drive', z: 1.1 },
  { at: 'Claude Code cuts', type: 'multiply', tr: 'left', id: 'multiply', z: 1.0 },
  { at: 'Short clips', type: 'formats', tr: 'up', id: 'formats', z: 1.03 },
  { at: 'Got a long', type: 'longform', tr: 'zoom', id: 'longform', z: 1.04 },
  { at: 'But nothing goes', type: 'gate', tr: 'up', id: 'gate', z: 1.08 },
  { at: 'lands on', type: 'calendar', tr: 'left', id: 'calendar', z: 1.04 },
  { at: 'Once you do', type: 'platforms', tr: 'zoom', id: 'platforms', z: 1.04 },
  { at: 'Need something', type: 'chat', tr: 'up', id: 'chat', z: 1.08 },
  { at: 'Running an agency', type: 'whitelabel', dark: true, tr: 'zoom', id: 'agency', z: 1.08 },
  { at: 'Every client', type: 'clients', tr: 'up', id: 'clients', z: 1.04 },
  { at: "Here's how", type: 'setup', tr: 'left', id: 'setup', z: 1.04 },
  { at: "Let's set it up", type: 'end', dark: true, tr: 'zoom', id: 'end' },
];
const world = $('world'); const scenes = []; let prev = 0;
SCN.forEach(s => {
  const st = typeof s.at === 'number' ? s.at : T(s.at, prev) - 0.12; prev = st + 0.13;
  const root = el(world, 'left:0;top:0;width:1920px;height:1080px;display:none;transform-origin:50% 50%');
  root.setAttribute('data-qa', 'shot-' + s.id);
  scenes.push({ s, root, st, upd: null });
});
scenes.forEach((sc, i) => { sc.en = i + 1 < scenes.length ? scenes[i + 1].st : DUR + 1; const at = ph => T(ph, sc.st - 0.3) - sc.st; if (i) cue(scenes[i].s.dark || scenes[i - 1].s.dark ? 'whooshBig' : 'whoosh', sc.st - 0.05, 0.55); sc.upd = R[sc.s.type](sc.root, sc.s, at, sc.st); });
// captions: 2-4 word phrases, broken at punctuation or pauses
const cap = $('cap'); const phrases = []; { let cur = []; W.forEach((w, i) => { const p = W[i - 1]; if (cur.length && (w.s - p.e > 0.35 || /[.,?!:]$/.test(p.w) || cur.length >= 4 || (cur.length >= 3 && /^(and|but|so|with|to|in|on|for|through|until)$/i.test(w.w)))) { phrases.push(cur); cur = []; } cur.push(w); }); if (cur.length) phrases.push(cur); }
// merge single-word phrases into neighbours when the gap is tiny (keeps 2-4 words)
function render(t) {
  let dark = 0;
  scenes.forEach((sc, i) => {
    const vis = t >= sc.st && t < sc.en + 0.25; sc.root.style.display = vis ? 'block' : 'none'; if (!vis) return;
    const lt = t - sc.st, dur = sc.en - sc.st, out = cl((t - sc.en) / 0.25);
    if (t < sc.en) dark = sc.s.dark ? (i === 0 ? 1 : cl(lt / 0.18)) : (i > 0 && scenes[i - 1].s.dark ? 1 - cl(lt / 0.18) : 0);
    const tr = sc.s.tr || 'zoom'; const ink = i === 0 ? 1 : E4(lt / 0.42);
    let base = '';
    if (tr === 'zoom') base = `scale(${lerp(0.92, 1, ink)})`; else if (tr === 'left') base = `translateX(${(1 - ink) * 240}px)`; else if (tr === 'up') base = `translateY(${(1 - ink) * 150}px)`;
    const push = 1 + 0.03 * E3(lt / Math.max(1, dur)); const drift = `translate(${Math.sin(lt * 0.5 + i) * 6}px,${Math.cos(lt * 0.4 + i) * 4}px)`;
    tf(sc.root, `${base} ${drift} scale(${(sc.s.z || 1) * push * (1 + out * 0.08)})`); op(sc.root, (i === 0 ? 1 : cl(lt / 0.12)) * (1 - out)); blur(sc.root, out * 12 + (1 - ink) * (tr === 'zoom' ? 5 : 3));
    sc.upd(lt, dur);
  });
  $('dark').style.opacity = dark;
  $('grid').style.backgroundPosition = `${(t * 10) % 48}px ${(t * 6) % 48}px`;
  let P = null; for (let i = 0; i < phrases.length; i++) { const a = phrases[i][0].s - 0.05, b = i + 1 < phrases.length ? Math.min(phrases[i + 1][0].s - 0.05, phrases[i].at(-1).e + 0.6) : phrases[i].at(-1).e + 0.6; if (t >= a && t < b) { P = phrases[i]; break; } }
  const cur = scenes.find(sc => t >= sc.st && t < sc.en); const hide = (cur && cur.s.noCap) || /nocap/.test(location.search);
  if (!P || hide) { cap.style.opacity = 0; } else {
    if (cap._k !== P[0].s) { cap._k = P[0].s; cap.innerHTML = P.map(w => `<span class="w">${w.w}</span>`).join(' '); }
    const act = P.reduce((m, w, i) => t >= w.s - 0.03 ? i : m, -1); cap.className = dark > 0.5 ? 'dk' : '';
    cap.querySelectorAll('.w').forEach((s, i) => { s.style.opacity = i === act ? 1 : (i < act ? 0.8 : 0.45); });
    const e = cl((t - P[0].s + 0.05) / 0.12); cap.style.opacity = e; cap.style.transform = `translateX(-50%) translateY(${(1 - e) * 10}px)`;
  }
}
window.render = render; window.seek = render;
window.VIDEO = { w: WD, h: HT, fps: 30, duration: DUR };
window.SFX = SFX; window.SCENES = scenes.map(s => ({ id: s.s.id, st: +s.st.toFixed(3), en: +Math.min(s.en, DUR).toFixed(3), dark: !!s.s.dark }));
window.STORYBOARD = { safe: { top: 30, right: 60, bottom: 40, left: 60 }, minHold: 2.4, steps: window.SCENES.map(s => ({ id: s.id, title: s.id, t0: s.st, t1: s.en })) };
render(0);
