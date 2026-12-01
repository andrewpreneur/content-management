// Styles-gallery preview renderer: every look in looks*.js / effects.js / formats.js is a pure function of time drawn on a
// canvas from the neutral sample frames (prep.py). Writes <out>/<id>.jpg (480 px wide still) + <id>.mp4 (480 px, muted).
// Usage: node render.mjs --frames DIR --out DIR id1 id2 ...   |   node render.mjs --list
import { createRequire } from "node:module"; import path from "node:path"; import fs from "node:fs"; import { spawn, execSync } from "node:child_process"; import { fileURLToPath, pathToFileURL } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require(path.join(execSync("npm root -g").toString().trim(), "playwright"))); }
const args = process.argv.slice(2); const opt = (k) => { const i = args.indexOf(k); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
const list = args.includes("--list"); const frames = opt("--frames"); const out = opt("--out"); const ids = args.filter((a) => !a.startsWith("--"));
const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
const page = await browser.newPage({ viewport: { width: 640, height: 960 } });
page.on("pageerror", (e) => console.log("pageerror", String(e).slice(0, 300)));
await page.goto(pathToFileURL(path.join(here, "render.html")).href + "?frames=" + encodeURIComponent(pathToFileURL(path.resolve(frames || "frames")).href));
await page.waitForFunction(() => window.prepare);
if (list) { console.log(JSON.stringify(await page.evaluate(() => Object.fromEntries(Object.entries(LOOKS).map(([k, v]) => [k, v.orient || "h"]))))); await browser.close(); process.exit(0); }
fs.mkdirSync(out, { recursive: true });
for (const id of ids) {
  const t0 = Date.now();
  try {
    const m = await page.evaluate((id) => window.prepare(id), id);
    const ow = 480, oh = Math.round(m.h * 480 / m.w / 2) * 2;
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(m.fps), "-c:v", "mjpeg", "-i", "-", "-vf", `scale=${ow}:${oh}:flags=lanczos`, "-c:v", "libx264", "-crf", "28", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", path.join(out, id + ".mp4")], { stdio: ["pipe", "inherit", "inherit"] });
    const n = Math.round(m.dur * m.fps);
    for (let i = 0; i < n; i++) { const b64 = await page.evaluate(([id, t]) => window.frame(id, t), [id, i / m.fps]); if (!ff.stdin.write(Buffer.from(b64, "base64"))) await new Promise((r) => ff.stdin.once("drain", r)); }
    ff.stdin.end(); await new Promise((r) => ff.on("close", r));
    const b64 = await page.evaluate(([id, t]) => window.frame(id, t), [id, m.still]);
    const tmp = path.join(out, id + ".full.jpg"); fs.writeFileSync(tmp, Buffer.from(b64, "base64"));
    execSync(`ffmpeg -y -loglevel error -i "${tmp}" -vf scale=${ow}:-2:flags=lanczos -q:v 4 "${path.join(out, id + ".jpg")}"`); fs.unlinkSync(tmp);
    console.log("ok", id, (Date.now() - t0) + "ms", Math.round(fs.statSync(path.join(out, id + ".mp4")).size / 1024) + "KB");
  } catch (e) { console.log("fail", id, String(e).slice(0, 300)); }
}
await browser.close();
