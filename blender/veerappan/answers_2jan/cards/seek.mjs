// node seek.mjs <index.html> <out prefix> t1 t2 ...   pictures of a HyperFrames page at the given seconds
import { createRequire } from "module"; import { pathToFileURL } from "url";
const require = createRequire("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/lemo-opuscar/package.json"); const { chromium } = require("playwright-core");
const [,, file, out, ...T] = process.argv; const b = await chromium.launch({ headless: true }); const c = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 }); const p = await c.newPage(); await p.goto(pathToFileURL(file).href, { waitUntil: "load" }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
for (const t of T) { await p.evaluate((t) => { const tl = window.__timelines.main; tl.pause(); tl.time(0); tl.time(parseFloat(t)); }, t); await p.waitForTimeout(120); await p.screenshot({ path: out + "_" + t + ".png" }); } await b.close(); console.log("ok", T.length);
