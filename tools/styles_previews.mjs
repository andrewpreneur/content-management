// Render small previews of HTML styles (HyperFrames / GSAP cards, frame looks, caption mock-ups) for the styles gallery.
// Used by tools/styles_catalog.py. Input: a JSON file with [{html, still, video?, w, h, at, maxSec}]
//   still = output JPG (rendered at 480 px wide), video = output WEBM (480 px wide, recorded live), at = timeline
//   progress (0..1) for the still. GSAP timelines registered on window.__timelines are paused, seeked and played.
// Usage: node tools/styles_previews.mjs jobs.json
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { execSync } from "node:child_process";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  const root = execSync("npm root -g").toString().trim();
  ({ chromium } = require(path.join(root, "playwright")));
}

const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const browser = await chromium.launch();

async function settle(page) {
  await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
  await page.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
  await page.waitForTimeout(400);
}

for (const j of jobs) {
  const w = j.w || 1920;
  const h = j.h || 1080;
  const scale = 480 / w;
  const url = "file://" + path.resolve(j.html);
  try {
    // Still: seek every timeline to `at`.
    {
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
      const page = await ctx.newPage();
      await page.goto(url, { waitUntil: "load", timeout: 30000 });
      await settle(page);
      const at = j.at ?? 0.6;
      await page.evaluate((at) => {
        const tls = Object.values(window.__timelines || {});
        for (const tl of tls) { try { tl.pause(); tl.progress(at); } catch {} }
        document.getAnimations?.().forEach((a) => {
          try {
            const d = a.effect?.getComputedTiming?.().endTime;
            if (Number.isFinite(d)) { a.pause(); a.currentTime = d * at; }
          } catch {}
        });
      }, at);
      await page.waitForTimeout(200);
      await page.screenshot({ path: j.still, type: "jpeg", quality: 82 });
      await ctx.close();
    }
    // Video: play every timeline from the start, record up to maxSec.
    if (j.video) {
      const dir = fs.mkdtempSync(path.join(path.dirname(j.video), ".rec-"));
      const vw = 480;
      const vh = Math.round((h * 480) / w / 2) * 2;
      const ctx = await browser.newContext({
        viewport: { width: w, height: h },
        recordVideo: { dir, size: { width: vw, height: vh } },
      });
      const t0 = Date.now();
      const page = await ctx.newPage();
      await page.goto(url, { waitUntil: "load", timeout: 30000 });
      await settle(page);
      const dur = await page.evaluate(() => {
        const tls = Object.values(window.__timelines || {});
        let d = 0;
        for (const tl of tls) { try { tl.pause(); tl.progress(0); tl.play(0); d = Math.max(d, tl.duration()); } catch {} }
        return d;
      });
      const offset = (Date.now() - t0) / 1000;
      const sec = Math.min(j.maxSec || 5, dur > 0 ? dur : j.maxSec || 4);
      await page.waitForTimeout(sec * 1000 + 300);
      const vid = page.video();
      await ctx.close();
      const p = await vid.path();
      fs.renameSync(p, j.video);
      fs.rmSync(dir, { recursive: true, force: true });
      fs.writeFileSync(j.video + ".json", JSON.stringify({ offset, sec }));
    }
    console.log("ok", j.still);
  } catch (e) {
    console.log("fail", j.html, String(e).slice(0, 200));
  }
}
await browser.close();
