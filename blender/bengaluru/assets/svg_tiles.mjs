// Render every top-level <g id> of an SVG (ChatGPT's asset packs, 2026-12-19) to its own transparent PNG, at its own
// bounding box (the group's own transform is dropped, so each tile starts at its local origin).
// node svg_tiles.mjs <file.svg> <out dir> <px per svg unit>
import { createRequire } from "module";
import fs from "fs";
import path from "path";
const require = createRequire("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/lemo-opuscar/package.json");
const { chromium } = require("playwright-core");
const [svgPath, outDir, ppuS, boxS, wrapS] = process.argv.slice(2); const ppu = parseFloat(ppuS || "1");
// optional: a fixed box "x,y,w,h" in the group's own units (instead of its bounding box), and wrap=1 to draw the copies
// shifted by one tile each way so shapes that cross an edge come back on the other side (seamless tiles)
const BOX = boxS && boxS !== "-" ? boxS.split(",").map(Number) : null; const WRAP = wrapS === "1";
fs.mkdirSync(outDir, { recursive: true });
const svg = fs.readFileSync(svgPath, "utf8");
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();
await page.setContent(`<html><body style="margin:0;background:transparent">${svg}<div id="stage"></div></body></html>`);
const groups = await page.evaluate(() => {
  const root = document.querySelector("svg");
  return [...root.children].filter(e => e.tagName === "g" && e.id).map(g => {
    const t = g.getAttribute("transform"); g.removeAttribute("transform"); const b = g.getBBox(); if (t) g.setAttribute("transform", t);
    return { id: g.id, x: b.x, y: b.y, w: b.width, h: b.height }; });
});
if (BOX) for (const g of groups) { g.x = BOX[0]; g.y = BOX[1]; g.w = BOX[2]; g.h = BOX[3]; }
for (const g of groups) {
  const W = Math.max(1, Math.round(g.w * ppu)), H = Math.max(1, Math.round(g.h * ppu));
  await page.evaluate(({ id, x, y, w, h, W, H, WRAP }) => {
    const st = document.getElementById("stage"); st.innerHTML = "";
    const ns = "http://www.w3.org/2000/svg"; const s = document.createElementNS(ns, "svg");
    s.setAttribute("viewBox", `${x} ${y} ${w} ${h}`); s.setAttribute("width", W); s.setAttribute("height", H); s.id = "tile";
    s.setAttribute("shape-rendering", "geometricPrecision");
    const offs = WRAP ? [[0,0],[-w,0],[w,0],[0,-h],[0,h],[-w,-h],[w,-h],[-w,h],[w,h]] : [[0,0]];
    for (const [dx, dy] of offs) { const c = document.getElementById(id).cloneNode(true); c.removeAttribute("id");
      c.setAttribute("transform", `translate(${dx},${dy})`); s.appendChild(c); }
    st.appendChild(s); document.querySelector("svg").style.display = "none";
  }, { ...g, W, H, WRAP });
  await page.setViewportSize({ width: Math.max(W, 10), height: Math.max(H, 10) });
  await page.locator("#tile").screenshot({ path: path.join(outDir, g.id + ".png"), omitBackground: true });
  console.log(g.id, Math.round(g.w), "x", Math.round(g.h), "->", W, "x", H);
}
await browser.close();
