// Shared drawing for the "Bengaluru grows on the map" shots (scene 3.3 built-over, scene 3.10 towers).
// Plain JS on a 2D canvas so the Remotion comp (Ch3Growth.tsx) and the HyperFrames page (hf-shots/ch03-growth)
// draw exactly the same picture. Everything is a pure function of the inputs (no clocks, no randomness).
// Box coordinates 0-1000 (map.json / citybase), mapped to canvas pixels by {s, ox, oy}.

export const COL = {
  paper: "#EFE6D6", ink: "#1E1B18", mute: "#6B6257", rust: "#B4502F", water: "#5B8FB3", waterDeep: "#274C63",
  green: [124, 146, 102], open: [205, 192, 152], built: [178, 171, 160],
};

// ---- timemap: level per pixel, inside mask, cumulative share by level, and the 1973 open-land patches
export function prepTimemap(img) {
  const n = img.width;
  const cv = document.createElement("canvas");
  cv.width = n; cv.height = n;
  const cx = cv.getContext("2d");
  cx.drawImage(img, 0, 0);
  const px = cx.getImageData(0, 0, n, n).data;
  const lvl = new Uint8Array(n * n), inside = new Uint8Array(n * n), open = new Uint8Array(n * n), cum = new Float64Array(257);
  let count = 0;
  for (let i = 0; i < n * n; i++) if (px[i * 4 + 3] > 127) { inside[i] = 1; lvl[i] = px[i * 4]; cum[lvl[i] + 1]++; count++; }
  for (let k = 1; k <= 256; k++) cum[k] = cum[k - 1] + cum[k] / count;
  // open land: same noise and shares as the approved 1973 map (68% green, 8% built, the rest open)
  const noise = (x, y) => Math.sin(x * 0.021 + 1.3) * Math.sin(y * 0.017 + 0.4) + 0.6 * Math.sin((x + y) * 0.045) + 0.4 * Math.sin((x - 1.7 * y) * 0.03) + 0.25 * Math.sin(x * 0.11) * Math.sin(y * 0.13);
  const thr73 = levelForShare(cum, 0.08);
  const bins = new Float64Array(400);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x; if (inside[i] && lvl[i] > thr73) bins[Math.min(399, Math.floor(((noise(x, y) + 2.3) / 4.6) * 400))]++; }
  const want = ((100 - 8 - 68) / 100) * count;
  let b = 399, sum = 0;
  while (b > 0 && sum + bins[b] < want) sum += bins[b--];
  const cut = (b / 400) * 4.6 - 2.3;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x; if (inside[i] && noise(x, y) > cut) open[i] = 1; }
  const grain = new Int8Array(n * n);
  let s = 1234567;
  for (let i = 0; i < n * n; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; grain[i] = ((s & 0xff) - 128) / 18; }
  return { n, lvl, inside, open, cum, grain };
}

// fractional timemap level at which `share` (0-1) of the city is built
export function levelForShare(cum, share) {
  let k = 0;
  while (k < 255 && cum[k + 1] < share) k++;
  return k + (share - cum[k]) / Math.max(1e-9, cum[k + 1] - cum[k]);
}

// land cover at level thr into an ImageData-sized buffer (n x n): green / open land / built concrete
export function landImage(tm, thr, out) {
  const { n, lvl, inside, open, grain } = tm;
  const d = out.data;
  const G = COL.green, O = COL.open, B = COL.built;
  for (let i = 0; i < n * n; i++) {
    if (!inside[i]) { d[i * 4 + 3] = 0; continue; }
    const a = Math.max(0, Math.min(1, (thr - lvl[i]) / 2.5 + 0.5)); // 0 = not built, 1 = built (soft 2-level edge)
    const c = open[i] ? O : G, g = grain[i];
    d[i * 4] = c[0] + (B[0] - c[0]) * a + g;
    d[i * 4 + 1] = c[1] + (B[1] - c[1]) * a + g;
    d[i * 4 + 2] = c[2] + (B[2] - c[2]) * a + g;
    d[i * 4 + 3] = 255;
  }
  return out;
}

// ---- roads that appear as their area is built (fresh ones draw in over `ramp` levels)
export function drawRoads(ctx, roads, thr, T, { ramp = 6, alpha = 1 } = {}) {
  const W = [1.5, 1.15, 0.9, 0.6], A = [0.62, 0.55, 0.45, 0.34];
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  for (let c = 3; c >= 0; c--) {
    for (const r of roads) {
      if (r[0] !== c) continue;
      const u = (thr - r[1]) / ramp;
      if (u <= 0) continue;
      const p = Math.min(1, u);
      const n = (r.length - 2) / 2;
      ctx.strokeStyle = `rgba(30,27,24,${A[c] * alpha})`;
      ctx.lineWidth = W[c] * T.lw;
      ctx.beginPath();
      // draw the piece on from its first point
      const L = Math.max(1, Math.floor(1 + (n - 1) * p));
      for (let k = 0; k < L; k++) {
        const x = r[2 + k * 2] * T.s + T.ox, y = r[3 + k * 2] * T.s + T.oy;
        k ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
      }
      if (L < n) { // partial last segment
        const f = (n - 1) * p - (L - 1);
        const x0 = r[2 + (L - 1) * 2], y0 = r[3 + (L - 1) * 2], x1 = r[2 + L * 2], y1 = r[3 + L * 2];
        ctx.lineTo((x0 + (x1 - x0) * f) * T.s + T.ox, (y0 + (y1 - y0) * f) * T.s + T.oy);
      }
      ctx.stroke();
    }
  }
}

// ---- one small building, light from the top left, standing on (x, y) = middle of its front foot
// kind 0 house with tiled roof, 1 low block with a black water tank, 2 apartment, 3 tower. px = scale of one unit.
const SHADE = {
  front: ["#F3ECDD", "#EAE5DA", "#EEEAE2", "#E6E7E6"],
  side: ["#CDBFA6", "#C5BFB3", "#C9C4BA", "#B9BEC2"],
  top: ["#9C4528", "#DCD6CA", "#E2DDD3", "#D7DADB"],
};
export function drawBuilding(ctx, x, y, kind, h, seed, px, pop = 1) {
  if (pop <= 0) return;
  const w = (kind === 0 ? 3.6 : kind === 1 ? 4.2 : kind === 2 ? 4.0 : 4.4) * px;
  const d = w * 0.55; // depth drawn as an oblique offset up and right
  const H = h * px * Math.min(1, pop * 1.08) * (pop < 1 ? 1 : 1);
  const s = pop < 1 ? 0.6 + 0.4 * pop : 1;
  const xl = x - (w * s) / 2, ww = w * s, dd = d * s;
  // soft shadow to the lower right, on the ground
  ctx.fillStyle = `rgba(40,30,20,${0.22 * Math.min(1, pop)})`;
  ctx.beginPath();
  ctx.moveTo(xl + ww, y); ctx.lineTo(xl + ww + H * 0.45, y + H * 0.05); ctx.lineTo(xl + ww + H * 0.45 + dd, y - dd * 0.7 + H * 0.05); ctx.lineTo(xl + ww + dd, y - dd * 0.7);
  ctx.closePath(); ctx.fill();
  const lw = Math.max(0.35, px * 0.16);
  ctx.lineWidth = lw; ctx.strokeStyle = "rgba(30,27,24,0.72)"; ctx.lineJoin = "round";
  // side face
  ctx.fillStyle = SHADE.side[kind];
  ctx.beginPath(); ctx.moveTo(xl + ww, y); ctx.lineTo(xl + ww + dd, y - dd * 0.7); ctx.lineTo(xl + ww + dd, y - dd * 0.7 - H); ctx.lineTo(xl + ww, y - H); ctx.closePath(); ctx.fill(); ctx.stroke();
  // front face
  ctx.fillStyle = SHADE.front[kind];
  ctx.fillRect(xl, y - H, ww, H); ctx.strokeRect(xl, y - H, ww, H);
  // windows (only where they are big enough to read)
  if (px >= 1.2 && kind > 0) {
    const fl = kind === 1 ? 2 : Math.max(3, Math.round(h / 2.2));
    const cols = kind === 3 ? 3 : 2;
    ctx.fillStyle = kind === 3 ? "rgba(70,90,105,0.55)" : "rgba(30,27,24,0.42)";
    const fh = H / fl;
    for (let f = 0; f < fl; f++) for (let c = 0; c < cols; c++) {
      const wx = xl + ww * (0.18 + c * (0.64 / cols)), wy = y - H + f * fh + fh * 0.3;
      ctx.fillRect(wx, wy, (ww * 0.64) / cols - ww * 0.1, fh * 0.38);
    }
  }
  // roof
  if (kind === 0) {
    const ridge = dd * 0.9;
    ctx.fillStyle = "#A9502F";
    ctx.beginPath(); ctx.moveTo(xl - 0.15 * px, y - H); ctx.lineTo(xl + ww + 0.15 * px, y - H); ctx.lineTo(xl + ww + dd, y - H - dd * 0.7); ctx.lineTo(xl + dd, y - H - dd * 0.7); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#8E3F24";
    ctx.beginPath(); ctx.moveTo(xl + ww * 0.15, y - H - ridge * 0.2); ctx.lineTo(xl + ww * 0.85 + dd * 0.5, y - H - dd * 0.35 - ridge * 0.5); ctx.lineWidth = lw * 0.8; ctx.stroke();
  } else {
    ctx.fillStyle = SHADE.top[kind];
    ctx.beginPath(); ctx.moveTo(xl, y - H); ctx.lineTo(xl + ww, y - H); ctx.lineTo(xl + ww + dd, y - H - dd * 0.7); ctx.lineTo(xl + dd, y - H - dd * 0.7); ctx.closePath(); ctx.fill(); ctx.stroke();
    if (kind === 1 || (kind === 2 && seed % 3 === 0)) { // black water tank on the roof (every Bengaluru rooftop)
      ctx.fillStyle = "#26231F";
      const tx = xl + ww * 0.35 + dd * 0.4, ty = y - H - dd * 0.32;
      ctx.beginPath(); ctx.ellipse(tx, ty, Math.max(0.5, ww * 0.14), Math.max(0.35, ww * 0.1), 0, 0, Math.PI * 2); ctx.fill();
    }
  }
}

// every building whose level has passed, popping up over `ramp` levels (back to front: bld is sorted by y)
export function drawBuildings(ctx, bld, thr, T, { ramp = 5, px = 1 } = {}) {
  for (const b of bld) {
    const u = (thr - b[2]) / ramp;
    if (u <= 0) continue;
    const pop = u >= 1 ? 1 : 1 - Math.pow(1 - u, 3) + Math.sin(u * Math.PI) * 0.12;
    drawBuilding(ctx, b[0] * T.s + T.ox, b[1] * T.s + T.oy, b[3], b[4], b[5], px * T.bs, pop);
  }
}

// ============================================================ scene 3.10: one tower on the map, lines that stop short
// Box coordinates (east Bengaluru, south-east of Bellandur). Plots picked by prep: no road or lake within ~1 km.
export const TOWER = {
  frames: 720,
  hero: { x: 756, y: 706, h: 34 },
  lines: [
    { k: "w", label: "WATER", col: "#4F86AD", w: 6, t: 130, pts: [[755, 706], [745.5, 706], [740.2, 689.5]] },
    { k: "r", label: "ROAD", col: "#1E1B18", w: 8, t: 200, pts: [[756.5, 706.5], [758.6, 724.5]] },
    { k: "d", label: "DRAIN", col: "#7A6F62", w: 6, t: 270, pts: [[757.5, 706.8], [770, 712], [779.8, 717.3]] },
  ],
  others: [[807, 744, 26], [636, 768, 22], [825, 630, 30], [750, 639, 24], [642, 741, 20], [672, 708, 28], [786, 741, 22], [708, 630, 26], [849, 632, 18], [879, 690, 24]],
};
const ease3 = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const easeOut3 = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : 1 - Math.pow(1 - u, 3));
const lin = (f, a, b) => Math.max(0, Math.min(1, (f - a) / (b - a)));

// camera: close on the tower, then a pull-back to the wider east side when the other towers come
export function towerCam(frame, W = 1920, H = 1080) {
  const u = ease3(lin(frame, 380, 470));
  const s = 15 * Math.pow(6.2 / 15, u);
  const cx = 756 + (745 - 756) * u, cy = 700 + (705 - 700) * u;
  const sy = 560 + (560 - 560) * u;
  return { s, ox: W / 2 - cx * s, oy: sy - cy * s };
}
const polyLen = (pts) => pts.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
const pointAt = (pts, d) => {
  for (let i = 1; i < pts.length; i++) {
    const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (d <= L) return [pts[i - 1][0] + ((pts[i][0] - pts[i - 1][0]) * d) / L, pts[i - 1][1] + ((pts[i][1] - pts[i - 1][1]) * d) / L, i];
    d -= L;
  }
  const n = pts.length - 1;
  return [pts[n][0], pts[n][1], n];
};
const strokeTo = (ctx, pts, d0, d1, T) => {
  const a = pointAt(pts, d0), b = pointAt(pts, d1);
  ctx.beginPath(); ctx.moveTo(a[0] * T.s + T.ox, a[1] * T.s + T.oy);
  for (let i = a[2]; i < b[2]; i++) ctx.lineTo(pts[i][0] * T.s + T.ox, pts[i][1] * T.s + T.oy);
  ctx.lineTo(b[0] * T.s + T.ox, b[1] * T.s + T.oy); ctx.stroke();
};

// prep once: outline and lakes as Path2D, context buildings off the roads and off the new plots
export function prepTowerScene(map, growth) {
  const outline = new Path2D(map.outline);
  const lakes = map.lakes.map((l) => new Path2D(l.d));
  const E = growth.east;
  TOWER.others = E.plots;
  const roads = growth.roads.filter((r) => r[2] > 540 && r[2] < 980 && r[3] > 520 && r[3] < 880);
  return { outline, lakes, ctxBld: E.bld, trees: E.trees, roads };
}

// a small tree seen from above: dark round crown with a lit side and a soft shadow
function drawTree(ctx, x, y, r, seed) {
  const g = ["#6E8A57", "#61804F", "#7A9461", "#5A7748"][seed % 4];
  ctx.fillStyle = "rgba(40,35,20,0.20)";
  ctx.beginPath(); ctx.arc(x + r * 0.45, y + r * 0.35, r, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "rgba(255,245,200,0.18)";
  ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.3, r * 0.5, 0, Math.PI * 2); ctx.fill();
}

// the whole picture at `frame` (paper behind is the page's own)
export function drawTowerScene(ctx, P, frame, W = 1920, H = 1080) {
  const T0 = towerCam(frame, W, H);
  const T = { ...T0, lw: 1, bs: 1 };
  const mapIn = lin(frame, 0, 30);
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  ctx.globalAlpha = mapIn;
  // land inside the city, lakes
  ctx.setTransform(T.s, 0, 0, T.s, T.ox, T.oy);
  ctx.fillStyle = "#E4D8BF"; ctx.fill(P.outline);
  ctx.fillStyle = "#DDEBF2"; ctx.globalAlpha = 0.55 * mapIn; ctx.strokeStyle = "#DDEBF2"; ctx.lineWidth = 5 / T.s;
  for (const l of P.lakes) ctx.stroke(l);
  ctx.globalAlpha = mapIn;
  ctx.fillStyle = "#6D9EBF"; ctx.strokeStyle = "#3D7598"; ctx.lineWidth = 1.4 / T.s;
  for (const l of P.lakes) { ctx.fill(l); ctx.stroke(l); }
  ctx.strokeStyle = "#1E1B18"; ctx.lineWidth = 3 / T.s; ctx.stroke(P.outline);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // trees on the open land (they thin out as the camera pulls back so the picture stays calm)
  const tr = 0.42 * T.s;
  for (const t of P.trees) {
    const X = t[0] * T.s + T.ox, Y = t[1] * T.s + T.oy;
    if (X < -20 || X > W + 20 || Y < -20 || Y > H + 20) continue;
    drawTree(ctx, X, Y, Math.max(1.2, tr * t[2]), t[3]);
  }
  // roads, width growing a little with the zoom so they read at both scales
  drawRoads(ctx, P.roads, 999, { ...T, lw: 1.2 + T.s * 0.11 }, { ramp: 1, alpha: 1.15 });
  // neighbourhood buildings already there
  const px = 0.27 * T.s;
  for (const b of P.ctxBld) {
    const X = b[0] * T.s + T.ox, Y = b[1] * T.s + T.oy;
    if (X < -40 || X > W + 40 || Y < -40 || Y > H + 80) continue;
    drawBuilding(ctx, X, Y, b[3], b[4], b[5], px, 1);
  }
  ctx.globalAlpha = 1;
  // the lines from the hero tower, drawn under the tower foot
  for (const l of TOWER.lines) {
    const p = easeOut3(lin(frame, l.t, l.t + 70));
    if (p <= 0) continue;
    const L = polyLen(l.pts), solid = L * p * 0.72, full = L * p;
    ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.strokeStyle = l.col;
    ctx.lineWidth = l.w + 3; ctx.globalAlpha = 0.5; ctx.strokeStyle = "#F1E9DA"; strokeTo(ctx, l.pts, 0, solid, T); // paper halo
    ctx.globalAlpha = 1; ctx.strokeStyle = l.col; ctx.lineWidth = l.w; strokeTo(ctx, l.pts, 0, solid, T);
    ctx.setLineDash([10, 12]); ctx.globalAlpha = 0.6; strokeTo(ctx, l.pts, solid, full, T); ctx.setLineDash([]); ctx.globalAlpha = 1;
  }
  // the other towers with their short dashed stubs
  const many = lin(frame, 420, 440);
  TOWER.others.forEach(([x, y, h], i) => {
    const p = easeOut3(lin(frame, 430 + i * 14, 500 + i * 14));
    if (p <= 0) return;
    const stub = lin(frame, 500 + i * 14, 530 + i * 14);
    const X = x * T.s + T.ox, Y = y * T.s + T.oy;
    ctx.globalAlpha = many;
    ctx.lineWidth = 3; ctx.setLineDash([5, 6]);
    ctx.strokeStyle = "#4F86AD"; ctx.beginPath(); ctx.moveTo(X - 4, Y + 2); ctx.lineTo(X - 4 - 26 * stub, Y + 2 + 14 * stub); ctx.stroke();
    ctx.strokeStyle = "#7A6F62"; ctx.beginPath(); ctx.moveTo(X + 4, Y + 2); ctx.lineTo(X + 4 + 30 * stub, Y + 2 + 18 * stub); ctx.stroke();
    ctx.setLineDash([]);
    drawBuilding(ctx, X, Y, 3, Math.max(0.4, h * p), i * 37, 0.27 * T.s * 1.6, 1);
    ctx.globalAlpha = 1;
  });
  // the hero tower, rising floor by floor
  const grow = easeOut3(lin(frame, 10, 110));
  if (grow > 0) drawBuilding(ctx, TOWER.hero.x * T.s + T.ox, TOWER.hero.y * T.s + T.oy, 3, Math.max(0.4, TOWER.hero.h * grow), 11, 0.27 * T.s * 2.2, 1);
  ctx.restore();
}

// where the words go (screen px), for the page's own text layer
export function towerLabels(frame, W = 1920, H = 1080) {
  const T = towerCam(frame, W, H);
  const out = [];
  for (const l of TOWER.lines) {
    const p = easeOut3(lin(frame, l.t, l.t + 70));
    const L = polyLen(l.pts);
    const end = pointAt(l.pts, L * p);
    const prev = pointAt(l.pts, Math.max(0, L * p - 1));
    const dx = end[0] - prev[0], dy = end[1] - prev[1], n = Math.hypot(dx, dy) || 1;
    out.push({ k: "q" + l.k, text: "?", x: end[0] * T.s + T.ox + (dx / n) * 26, y: end[1] * T.s + T.oy + (dy / n) * 26, o: lin(frame, l.t + 60, l.t + 78), col: "#B4502F" });
    const mid = pointAt(l.pts, L * 0.42);
    out.push({ k: "l" + l.k, text: l.label, x: mid[0] * T.s + T.ox, y: mid[1] * T.s + T.oy, o: lin(frame, l.t + 30, l.t + 50) * (1 - lin(frame, 380, 410)), col: l.col, side: l.k });
  }
  return out;
}

// area names for the towers map (box coordinates from the same lon/lat projection as citybase)
export const TOWER_NAMES = [["BELLANDUR", 660, 688.6], ["MARATHAHALLI", 734, 597.4], ["VARTHUR", 852.5, 646], ["SARJAPUR ROAD", 731.1, 752.4], ["GUNJUR", 805.1, 691.6], ["HARALUR", 612.6, 752.4]];
export function towerNames(frame, W = 1920, H = 1080) {
  const T = towerCam(frame, W, H);
  const o = lin(frame, 0, 30);
  return TOWER_NAMES.map(([n, x, y]) => ({ n, x: x * T.s + T.ox, y: y * T.s + T.oy, o })).filter((a) => a.x > -200 && a.x < W + 200 && a.y > -50 && a.y < H + 50);
}
