// overlay.html (transparent graphics) over base.mp4 → montage video. 4K: CSS 1920x1080 at deviceScaleFactor 2.
//   node render_overlay.mjs BASE.mp4 OUT.mp4            full
//   node render_overlay.mjs BASE.mp4 sheet.jpg --stills 1,8,20   frames for checking
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
import { spawn, execFileSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const [base, out, flag, list] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
await p.goto('file://' + path.resolve('overlay.html')); await p.evaluate(() => document.fonts.ready);
await p.evaluate(() => Promise.all(['80px Anton', '800 60px MX', '800 30px IT'].map((f) => document.fonts.load(f))));
const V = await p.evaluate(() => window.VIDEO);
const shot = async (t) => { await p.evaluate((t) => window.seek(t), t); return p.screenshot({ omitBackground: true, type: 'png' }); };
if (flag === '--stills') {
  const ts = list.split(',').map(Number); const tiles = [];
  for (const [i, t] of ts.entries()) {
    const png = `/tmp/ov_${i}.png`; fs.writeFileSync(png, await shot(t));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(t), '-i', base, '-i', png, '-frames:v', '1', '-filter_complex', '[0:v][1:v]overlay,scale=960:540', `/tmp/ov_t${i}.jpg`]); tiles.push(`/tmp/ov_t${i}.jpg`);
  }
  const cols = 3, rows = Math.ceil(tiles.length / cols);
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...tiles.flatMap((f) => ['-i', f]), '-filter_complex', `${tiles.map((_, i) => `[${i}:v]`).join('')}xstack=inputs=${tiles.length}:layout=${tiles.map((_, i) => `${(i % cols) * 960}_${Math.floor(i / cols) * 540}`).join('|')}:fill=black`, '-frames:v', '1', out]);
  console.log('stills ->', out); await b.close(); process.exit(0);
}
const n = Math.round(V.duration * V.fps);
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-i', base, '-f', 'image2pipe', '-framerate', String(V.fps), '-c:v', 'png', '-i', '-',
  '-filter_complex', '[0:v][1:v]overlay=shortest=1:format=auto', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', out], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < n; i++) {
  const buf = await shot(i / V.fps);
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  if (i % 60 === 0) process.stdout.write(`\r${i}/${n} frames ${Math.round((Date.now() - t0) / 1000)}s`);
}
ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close(); console.log('\nwrote', out);
