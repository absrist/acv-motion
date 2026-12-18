/* CH05 crowd kit: lit silhouettes, haze and light beams, lifted from ch05-s08-places (approved look, 2026-12-17).
   Draws on a 1280x720 canvas. CR.setBPM(n) sets the dance tempo. Load after kit.js. */
window.CR = (() => {
const { lin, io, out, mix } = K;
let BPM = 124;
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const CW = 1280, CH = 720, TAU = Math.PI * 2;
const beat = (t) => (t * BPM) / 60;
const pulse = (t, k = 6) => Math.exp(-(beat(t) % 1) * k);
const cl = (v) => Math.max(0, Math.min(1, v));
const col = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;
function pick(R, w) { let tot = 0; for (const k in w) tot += w[k]; let r = R() * tot; for (const k in w) { r -= w[k]; if (r <= 0) return k; } return Object.keys(w)[0]; }
function mkCanvas(w = CW, h = CH) { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }
const POOL = [mkCanvas(), mkCanvas(), mkCanvas()];
const SCR = mkCanvas(CW / 2, CH / 2);
function sprite(r, g, b) { const s = mkCanvas(128, 128), x = s.getContext("2d"), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, col(r, g, b, 1)); gr.addColorStop(0.18, col(r, g, b, 0.5)); gr.addColorStop(0.5, col(r, g, b, 0.12)); gr.addColorStop(1, col(r, g, b, 0)); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); return s; }
const SP = { gold: sprite(255, 214, 40), ivory: sprite(255, 244, 222), amber: sprite(255, 160, 50), white: sprite(255, 255, 255), ember: sprite(255, 120, 40) };
function bokehSprite(r, g, b) { const s = mkCanvas(96, 96), x = s.getContext("2d"), gr = x.createRadialGradient(48, 48, 0, 48, 48, 46);
  gr.addColorStop(0, col(r, g, b, 0.28)); gr.addColorStop(0.82, col(r, g, b, 0.42)); gr.addColorStop(0.93, col(r, g, b, 0.7)); gr.addColorStop(1, col(r, g, b, 0));
  x.fillStyle = gr; x.beginPath(); x.arc(48, 48, 46, 0, TAU); x.fill(); return s; }
const BK = { gold: bokehSprite(255, 205, 60), ivory: bokehSprite(255, 238, 210), amber: bokehSprite(255, 150, 50) };
function glow(c, spr, x, y, r, a) { if (a <= 0.004) return; c.globalAlpha = Math.min(1, a); c.drawImage(spr, x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1; }
function glowL(c, spr, x, y, r, a) { const m = c.globalCompositeOperation; c.globalCompositeOperation = "lighter"; glow(c, spr, x, y, r, a); c.globalCompositeOperation = m; }
function fogTex(seed, rgb) { // tileable fractal haze
  const W = 256, H = 144, cv = mkCanvas(W, H), x = cv.getContext("2d"), im = x.createImageData(W, H), R = rng(seed), sm = (u) => u * u * (3 - 2 * u);
  const oc = [[4, 0.55], [8, 0.3], [16, 0.15]].map(([n, w]) => { const m = Math.max(2, Math.round((n * H) / W)); const g = []; for (let i = 0; i < n * m; i++) g.push(R()); return { n, m, w, g }; });
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    let v = 0;
    for (const o of oc) { const fx = (i / W) * o.n, fy = (j / H) * o.m, x0 = Math.floor(fx), y0 = Math.floor(fy), ux = sm(fx - x0), uy = sm(fy - y0);
      const G = (a, b) => o.g[(b % o.m) * o.n + (a % o.n)];
      const v0 = G(x0, y0) + (G(x0 + 1, y0) - G(x0, y0)) * ux, v1 = G(x0, y0 + 1) + (G(x0 + 1, y0 + 1) - G(x0, y0 + 1)) * ux; v += o.w * (v0 + (v1 - v0) * uy); }
    const a = Math.pow(cl((v - 0.25) / 0.6), 1.8), k = (j * W + i) * 4;
    im.data[k] = rgb[0]; im.data[k + 1] = rgb[1]; im.data[k + 2] = rgb[2]; im.data[k + 3] = Math.round(255 * a);
  }
  x.putImageData(im, 0, 0); return cv;
}
const FOG = { warm: fogTex(5, [255, 225, 160]), amber: fogTex(9, [255, 203, 90]), ivory: fogTex(13, [238, 232, 220]) };
function fog(c, tex, t, { speed = 0.02, alpha = 0.3, y0 = 0, y1 = CH, mode = "lighter", scale = 1.4 } = {}) {
  const w = CW * scale, h = y1 - y0, off = (((t * speed * w) % w) + w) % w;
  c.save(); c.globalCompositeOperation = mode; c.globalAlpha = alpha;
  for (let k = -1; k < 2; k++) c.drawImage(tex, -off + k * w, y0, w, h);
  c.restore();
}
function beam(c, x, y, ang, len, w0, w1, rgb, a) { // ang 0 = pointing down
  c.save(); c.translate(x, y); c.rotate(ang); c.globalCompositeOperation = "lighter";
  for (const [k, al] of [[1, 0.3], [0.5, 0.45], [0.18, 0.9]]) {
    const g = c.createLinearGradient(0, 0, 0, len); g.addColorStop(0, `rgba(${rgb},${a * al})`); g.addColorStop(0.55, `rgba(${rgb},${a * al * 0.4})`); g.addColorStop(1, `rgba(${rgb},0)`);
    c.fillStyle = g; c.beginPath(); c.moveTo(-w0 * k, 0); c.lineTo(w0 * k, 0); c.lineTo(w1 * k, len); c.lineTo(-w1 * k, len); c.closePath(); c.fill();
  }
  c.restore();
}
function smokyBeams(c, t, tex, draw, { fogA = 1, rawA = 0.35, speed = 0.015 } = {}) { // beams that break up in the haze
  const L = POOL[1], x = L.getContext("2d"), F = POOL[2], f = F.getContext("2d");
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = "source-over"; x.clearRect(0, 0, CW, CH); draw(x);
  c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = rawA; c.drawImage(L, 0, 0); c.restore();
  f.setTransform(1, 0, 0, 1, 0, 0); f.clearRect(0, 0, CW, CH); fog(f, tex, t, { speed, alpha: 1, mode: "source-over", scale: 1.1 });
  x.globalCompositeOperation = "destination-in"; x.drawImage(F, 0, 0); x.globalCompositeOperation = "source-over";
  c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = fogA; c.drawImage(L, 0, 0); c.restore();
}
function post(c, amt) { // soft bloom on the highlights + a lens vignette
  c.setTransform(1, 0, 0, 1, 0, 0);
  const s = SCR.getContext("2d"); s.globalCompositeOperation = "copy"; s.filter = "brightness(0.75) contrast(2.4) blur(9px)"; s.drawImage(c.canvas, 0, 0, CW / 2, CH / 2); s.filter = "none";
  c.save(); c.globalCompositeOperation = "lighter"; c.globalAlpha = amt; c.drawImage(SCR, 0, 0, CW, CH); c.restore();
  const g = c.createRadialGradient(CW / 2, CH / 2, CH * 0.35, CW / 2, CH / 2, CH * 1.0); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0.6)"); c.fillStyle = g; c.fillRect(0, 0, CW, CH);
}
function cam(c, lt, z0 = 0.05, oy = 0.55) { const z = 1 + z0 * io(cl(lt / 14)); c.setTransform(z, 0, 0, z, ((1 - z) * CW) / 2, (1 - z) * CH * oy); }
function dust(c, t, n, rgb, seed = 7, a0 = 0.3) {
  const R = rng(seed); c.save(); c.globalCompositeOperation = "lighter";
  for (let i = 0; i < n; i++) { const x0 = R() * CW, y0 = R() * CH, sp = 4 + R() * 12, ph = R() * TAU, sz = 0.7 + R() * 1.8;
    const x = (((x0 + Math.sin(t * 0.3 + ph) * 24 + t * sp) % CW) + CW) % CW, y = (((y0 + Math.cos(t * 0.25 + ph) * 18 - t * sp * 0.5) % CH) + CH) % CH;
    c.fillStyle = `rgba(${rgb},${a0 * (0.4 + 0.6 * Math.abs(Math.sin(t * 0.9 + ph)))})`; c.fillRect(x, y, sz, sz); }
  c.restore();
}
function truss(c, x0, y0, x1, y1, w) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), nx = (-dy / L) * w, ny = (dx / L) * w, n = Math.max(1, Math.floor(L / w));
  c.save(); c.strokeStyle = "#2a251e"; c.lineWidth = 2.2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.moveTo(x0 + nx, y0 + ny); c.lineTo(x1 + nx, y1 + ny);
  for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n; c.moveTo(x0 + dx * a, y0 + dy * a); c.lineTo(x0 + dx * b + nx, y0 + dy * b + ny); c.lineTo(x0 + dx * b, y0 + dy * b); }
  c.stroke(); c.strokeStyle = "rgba(255,202,87,0.16)"; c.lineWidth = 1; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.restore();
}

/* ---------- people ---------- */
function arm(c, sx, sy, hx, hy, side, s) { // two-bone arm, elbow pushed outward
  const a = 31 * s, b = 29 * s, L = (a + b) * 0.995; let dx = hx - sx, dy = hy - sy, d = Math.hypot(dx, dy);
  if (d > L) { hx = sx + (dx / d) * L; hy = sy + (dy / d) * L; dx = hx - sx; dy = hy - sy; d = L; } d = Math.max(d, 1e-3);
  const base = Math.atan2(dy, dx), al = Math.acos(Math.max(-1, Math.min(1, (a * a + d * d - b * b) / (2 * a * d))));
  const e1 = [sx + Math.cos(base + al) * a, sy + Math.sin(base + al) * a], e2 = [sx + Math.cos(base - al) * a, sy + Math.sin(base - al) * a];
  const e = side < 0 ? (e1[0] < e2[0] ? e1 : e2) : (e1[0] > e2[0] ? e1 : e2);
  c.beginPath(); c.moveTo(sx, sy); c.lineTo(e[0], e[1]); c.lineTo(hx, hy); c.stroke(); c.beginPath(); c.arc(hx, hy, 4.8 * s, 0, TAU); c.fill(); return [hx, hy];
}
function figure(c, p, t, o, fill) {
  const s = p.s, bt = beat(t) * (o.half ? 0.5 : 1) + (o.sync ? (p.lag || 0) : p.ph);
  const bounce = Math.pow(Math.abs(Math.sin(Math.PI * bt)), 1.6) * (o.bounce ?? 8) * s * p.energy;
  const sway = Math.sin(Math.PI * bt * 0.5 + p.ph * 6) * (o.sway ?? 3) * s;
  const x = p.x + sway, y = p.y - bounce, w = 24 * s * p.build, yS = y - 64 * s, nod = Math.sin(TAU * bt) * 0.07 * p.energy;
  const hx = x + Math.sin(nod) * 6 * s, hy = yS - 27 * s;
  c.fillStyle = fill; c.strokeStyle = fill; c.lineWidth = 8.5 * s; c.lineCap = "round"; c.lineJoin = "round";
  if (p.hair === "long") { c.beginPath(); c.ellipse(hx, hy + 2 * s, 14.5 * s, 17 * s, p.tilt, 0, TAU); c.fill(); c.beginPath(); c.roundRect(hx - 14 * s, hy, 28 * s, 36 * s, 9 * s); c.fill(); }
  c.beginPath(); c.moveTo(x - w - 3 * s, y + 90 * s); c.lineTo(x - w, yS + 12 * s); c.quadraticCurveTo(x - w + 1 * s, yS, x - w + 12 * s, yS - 3 * s);
  c.lineTo(x + w - 12 * s, yS - 3 * s); c.quadraticCurveTo(x + w - 1 * s, yS, x + w, yS + 12 * s); c.lineTo(x + w + 3 * s, y + 90 * s); c.closePath(); c.fill();
  c.fillRect(x - 5.5 * s, yS - 16 * s, 11 * s, 16 * s);
  c.beginPath(); c.ellipse(hx, hy, 11.5 * s, 14 * s, p.tilt + nod, 0, TAU); c.fill();
  if (p.hair === "bun") { c.beginPath(); c.arc(hx + 2 * s, hy - 15 * s, 6.5 * s, 0, TAU); c.fill(); }
  else if (p.hair === "pony") { c.beginPath(); c.ellipse(hx - 11 * s, hy + 5 * s, 5 * s, 13 * s, 0.4 + Math.sin(TAU * bt) * 0.2, 0, TAU); c.fill(); }
  else if (p.hair === "cap") { c.beginPath(); c.ellipse(hx, hy - 6 * s, 13 * s, 10 * s, 0, Math.PI, TAU); c.fill(); c.fillRect(hx - 2 * s, hy - 8 * s, 20 * s, 4 * s); }
  else if (p.hair === "safa") { c.beginPath(); c.ellipse(hx, hy - 7 * s, 16 * s, 12.5 * s, p.tilt, 0, TAU); c.fill(); c.beginPath(); c.moveTo(hx - 12 * s, hy - 4 * s); c.quadraticCurveTo(hx - 24 * s, hy + 16 * s + Math.sin(TAU * bt) * 3 * s, hx - 17 * s, yS + 8 * s); c.lineTo(hx - 11 * s, yS + 4 * s); c.closePath(); c.fill(); }
  else if (p.hair === "curly") { for (let k = 0; k < 6; k++) { const a = Math.PI + (k / 5) * Math.PI; c.beginPath(); c.arc(hx + Math.cos(a) * 11 * s, hy - 5 * s + Math.sin(a) * 10 * s, 6 * s, 0, TAU); c.fill(); } }
  const Ls = [x - w + 5 * s, yS + 5 * s], Rs = [x + w - 5 * s, yS + 5 * s], sb = Math.sin(Math.PI * bt), u = Math.abs(sb);
  let hl, hr, phone = false;
  switch (p.pose) {
    case "up": hl = [x - 30 * s - 6 * s * sb, yS - 92 * s + 8 * s * Math.sin(Math.PI * bt + 1)]; hr = [x + 30 * s - 6 * s * sb, yS - 92 * s + 8 * s * Math.sin(Math.PI * bt + 2.4)]; break;
    case "pump": hl = [x - w - 6 * s, yS + 52 * s]; hr = [mix(x + w + 20 * s, x + w + 2 * s, u), mix(yS - 28 * s, yS - 102 * s, u)]; break;
    case "clap": { const g = 3 * s + 16 * s * u; hl = [hx - g, hy - 46 * s]; hr = [hx + g, hy - 46 * s]; break; }
    case "phone": hl = [x - w - 6 * s, yS + 52 * s]; hr = [x + w + 6 * s + 2 * s * Math.sin(t * 3 + p.ph * 9), yS - 84 * s]; phone = true; break;
    case "dance": hl = [x - w - 34 * s, yS - 24 * s - 28 * s * sb]; hr = [x + w + 34 * s, yS - 24 * s + 28 * s * sb]; break;
    case "wave": hl = [x - w - 6 * s, yS + 52 * s]; hr = [x + 22 * s + 18 * s * Math.sin(t * 4 + p.ph * 7), yS - 98 * s]; break;
    case "carry": hl = [hx - 13 * s, hy - 30 * s]; hr = [hx + 13 * s, hy - 30 * s]; break;
    case "wheel": hl = [x - w + 2 * s, yS + 46 * s]; hr = [x + w - 2 * s, yS + 46 * s]; break;
    default: hl = [x - w - 6 * s, yS + 54 * s]; hr = [x + w + 6 * s, yS + 54 * s];
  }
  arm(c, Ls[0], Ls[1], hl[0], hl[1], -1, s); const H = arm(c, Rs[0], Rs[1], hr[0], hr[1], 1, s);
  return { hx, hy, x, yS, ph: phone ? H : null };
}
function figRim(c, p, t, o, body, rim, rw = 2) { if (rim) { c.save(); c.translate(0, -rw * p.s); figure(c, p, t, o, rim); c.restore(); } return figure(c, p, t, o, body); }
function crowdRows(seed, sp) {
  const R = rng(seed), rows = [];
  for (let r = 0; r < sp.rows; r++) {
    const d = sp.rows > 1 ? r / (sp.rows - 1) : 1, s = mix(sp.s0, sp.s1, Math.pow(d, 1.3)), y = mix(sp.y0, sp.y1, d), n = Math.round(mix(sp.n0, sp.n1, d)), ppl = [];
    for (let i = 0; i < n; i++) ppl.push({ x: ((i + 0.5 + (R() - 0.5) * 0.75) / n) * (CW + 180) - 90, y: y + (R() - 0.5) * 12 * s, s: s * (0.86 + R() * 0.26), build: 0.85 + R() * 0.35,
      hair: pick(R, sp.hairs), pose: pick(R, sp.poses), ph: R(), tilt: (R() - 0.5) * 0.3, energy: 0.6 + R() * 0.6, lag: r * 0.04 });
    rows.push({ d, s, y, ppl });
  }
  return rows;
}
function drawCrowd(c, rows, t, L) {
  for (const row of rows) {
    const d = row.d, lay = POOL[0], x = lay.getContext("2d"), px = (L.px || 0) * mix(0.25, 1.3, d);
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, CW, CH); x.translate(px, 0);
    const hz = (1 - d) * (L.hzAmt ?? 0.5), body = col(mix(5, L.hz[0], hz), mix(4, L.hz[1], hz), mix(6, L.hz[2], hz));
    const rim = col(L.rim[0], L.rim[1], L.rim[2], mix(0.35, 0.95, d) * (L.rimK ?? 1)), phones = [];
    for (const p of row.ppl) { const r = figRim(x, p, t, L, body, rim, L.rimW ?? 2); if (r.ph) phones.push([r.ph, p.s]); }
    for (const [h, s] of phones) { x.fillStyle = "rgba(255,242,214,0.85)"; x.fillRect(h[0] - 3.5 * s, h[1] - 13 * s, 7 * s, 12 * s); }
    const bl = (L.blur ?? 3) * Math.pow(1 - d, 1.5) + (d > 0.99 ? L.blurFront || 0 : 0);
    c.save(); if (bl > 0.3) c.filter = `blur(${bl.toFixed(1)}px)`; c.drawImage(lay, 0, 0); c.restore();
    for (const [h, s] of phones) glowL(c, SP.ivory, h[0] + px, h[1] - 7 * s, 34 * s, 0.4);
    if (L.between && d < 0.95) L.between(c, d);
  }
}
return { setBPM: (b) => (BPM = b), CW, CH, TAU, beat, pulse, cl, col, rng, pick, mkCanvas, SP, BK, glow, glowL, FOG, fogTex, fog, beam, smokyBeams, post, cam, dust, truss, figure, figRim, crowdRows, drawCrowd };
})();
