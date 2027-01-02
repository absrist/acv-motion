// node shot.mjs <list.json>   list = [[html, png], ...]: every page as a see-through 1920 x 1080 picture  (env DSF=2: twice as big)
import { createRequire } from "module"; import fs from "fs"; import { pathToFileURL } from "url";
const require = createRequire("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/lemo-opuscar/package.json"); const { chromium } = require("playwright-core");
const L = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); const b = await chromium.launch({ headless: true }); const c = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +(process.env.DSF || 1) });
const run = async (k) => { const p = await c.newPage(); for (let i = k; i < L.length; i += 4) { await p.goto(pathToFileURL(L[i][0]).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(60); await p.screenshot({ path: L[i][1], omitBackground: true }); } await p.close(); };
await Promise.all([0, 1, 2, 3].map(run)); await b.close(); console.log("pictures", L.length);
