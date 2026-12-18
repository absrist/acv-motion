/* Chapter 4 "The backlash" (built on the PC, 2026-12-17). Uses C1 (year keyboard + panel), C2 (textures, tags), M (music drawings).
   Two colours only: gold #ffc857 (A) and steel blue #2d5b7c (B), on black, cream text. Real logos: T-Series (Wikimedia Commons), YouTube (Simple Icons).
   Every shot has CUE = start time of each narration line (from the generated scratch VO) and DUR; retime with _tools/ch04_retime.py. */
window.C4 = (() => {
  const { lin, io, out, mix } = K;
  const A = "#ffc857", B = "#2d5b7c", CREAM = "#ece6da", INK = "#0b0b0c";
  const TAU = Math.PI * 2, cl = (v) => Math.max(0, Math.min(1, v));
  const hexA = (h, a) => M.hexA(h, a);
  // ---- logos ----
  const IMG = {};
  function load(name, src) { const im = new Image(); im.src = src; IMG[name] = im; return im.decode().catch(() => {}); }
  const READY = Promise.all([
    load("tseries", "assets/kit/data/logos/tseries.svg"),
    window.APPLOGOS ? load("youtube", "data:image/svg+xml;charset=utf-8," + encodeURIComponent(APPLOGOS.youtube.svg)) : Promise.resolve(),
  ]);
  function logo(c, name, x, y, w, h) { const im = IMG[name]; if (im && im.complete && im.naturalWidth) c.drawImage(im, x, y, w, h); }
  function yt(c, x, y, sz) { // YouTube app tile, top-left at (x, y)
    C1.rr(c, x, y, sz, sz, sz * 0.24); c.fillStyle = APPLOGOS.youtube.tile.split("|")[0]; c.fill();
    logo(c, "youtube", x + sz * 0.2, y + sz * 0.2, sz * 0.6, sz * 0.6);
  }
  // ---- type ----
  function text(c, s, x, y, sz, col, wgt = 600, align = "left", sp = 0) {
    c.font = `${wgt} ${sz}px Poppins`; c.fillStyle = col; c.textAlign = align;
    if (sp) { if (align === "center") C1.spacedC(c, s, x, y, sp); else C1.spaced(c, s, x, y, sp); } else c.fillText(s, x, y);
    c.textAlign = "left";
  }
  // words that appear one by one (fade + rise), wrapped inside width w; returns the bottom y
  function words(c, s, x, y, w, sz, col, t, t0, rate, wgt = 600, lh = 1.25, hi = []) {
    c.font = `${wgt} ${sz}px Poppins`; const ws = s.split(" "); let cx = x, cy = y, k = 0;
    for (const wd of ws) {
      const ww = c.measureText(wd + " ").width;
      if (cx + ww - x > w && cx > x) { cx = x; cy += sz * lh; }
      const a = out(lin(t, t0 + k * rate, t0 + k * rate + 0.35));
      if (a > 0) { c.globalAlpha = a; c.fillStyle = hi.includes(k) ? A : col; c.fillText(wd, cx, cy + (1 - a) * 10); c.globalAlpha = 1; }
      cx += ww; k++;
    }
    return cy;
  }
  // ---- cards ----
  function card(c, x, y, w, h, a = 1, edge = B, r = 16) {
    if (a <= 0) return; c.save(); c.globalAlpha = a;
    c.shadowColor = "rgba(0,0,0,0.6)"; c.shadowBlur = 30; c.shadowOffsetY = 12;
    C1.rr(c, x, y, w, h, r); c.fillStyle = C2.T(c, "card"); c.fill(); c.shadowColor = "transparent";
    const g = c.createLinearGradient(x, y, x, y + h); g.addColorStop(0, "rgba(255,255,255,0.05)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.fill();
    c.strokeStyle = hexA(edge, 0.9); c.lineWidth = 1.5; c.stroke();
    c.restore();
  }
  // a quote card: name line, role line, big quote; k = how far the quote is typed (0..1)
  function quote(c, x, y, w, h, who, role, q, a, k = 1, qsz = 46) {
    if (a <= 0) return; card(c, x, y, w, h, a);
    c.save(); c.globalAlpha = a;
    c.fillStyle = A; c.fillRect(x + 34, y + 36, 6, 46);
    text(c, who, x + 58, y + 64, 26, CREAM, 700, "left", 2.5);
    text(c, role, x + 58, y + 92, 17, hexA(CREAM, 0.55), 600, "left", 3);
    const n = Math.round(q.length * cl(k));
    c.font = `700 ${qsz}px Poppins`; c.fillStyle = A;
    const lines = wrap(c, q.slice(0, n), w - 100); lines.forEach((ln, i) => c.fillText(ln, x + 58, y + 160 + qsz * 0.4 + i * qsz * 1.18));
    c.restore();
  }
  function wrap(c, s, w) { const ws = s.split(" "), out2 = []; let ln = ""; for (const wd of ws) { const tr = ln ? ln + " " + wd : wd; if (c.measureText(tr).width > w && ln) { out2.push(ln); ln = wd; } else ln = tr; } if (ln) out2.push(ln); return out2; }
  // ---- a phone (x, y = top-left), screen colour behind what the caller draws ----
  function phone(c, x, y, w, h, a = 1, glow = 0) {
    c.save(); c.globalAlpha = a;
    if (glow > 0) C1.dot(c, hexA(A, 0.5), x + w / 2, y + h * 0.4, w * 1.1, glow * a);
    C1.rr(c, x, y, w, h, w * 0.13); c.fillStyle = "#121215"; c.fill(); c.strokeStyle = "#34343a"; c.lineWidth = 2; c.stroke();
    C1.rr(c, x + w * 0.045, y + w * 0.045, w * 0.91, h - w * 0.09, w * 0.1); c.fillStyle = "#08080a"; c.fill();
    C1.rr(c, x + w * 0.38, y + w * 0.07, w * 0.24, w * 0.055, w * 0.03); c.fillStyle = "#1c1c20"; c.fill();
    c.restore();
  }
  // ---- a remix thumbnail (16:9) ----
  const FLAV = ["SLOWED + REVERB", "SPED UP", "DEEP HOUSE", "MASHUP", "LOFI", "8D AUDIO", "REMIX", "BASS BOOSTED", "DJ EDIT", "NIGHTCORE", "INSTRUMENTAL", "ACOUSTIC"];
  function thumb(c, x, y, w, i, a = 1, hi = 0) {
    if (a <= 0) return; const h = w * 0.5625, R = C1.rng(31 + i * 7);
    c.save(); c.globalAlpha = a;
    C1.rr(c, x, y, w, h, w * 0.05); const g = c.createLinearGradient(x, y, x + w, y + h);
    const warm = (i % 3 === 0); g.addColorStop(0, warm ? "#3a2c12" : "#13202b"); g.addColorStop(1, "#08080a"); c.fillStyle = g; c.fill();
    c.save(); C1.rr(c, x, y, w, h, w * 0.05); c.clip();
    // waveform
    c.fillStyle = hexA(warm ? A : "#6f97b4", 0.55); const n = 22;
    for (let k = 0; k < n; k++) { const hh = (0.15 + 0.75 * Math.abs(Math.sin(k * 0.9 + i * 1.3)) * (0.5 + R() * 0.5)) * h * 0.28; c.fillRect(x + w * 0.08 + k * w * 0.84 / n, y + h * 0.42 - hh, w * 0.84 / n * 0.55, hh * 2); }
    c.restore();
    // label pill
    const lab = FLAV[i % FLAV.length]; c.font = `700 ${Math.round(w * 0.06)}px Poppins`; const lw = c.measureText(lab).width;
    C1.rr(c, x + w * 0.05, y + h * 0.7, lw + w * 0.06, w * 0.095, w * 0.02); c.fillStyle = warm ? A : B; c.fill();
    c.fillStyle = warm ? INK : CREAM; c.fillText(lab, x + w * 0.08, y + h * 0.7 + w * 0.07);
    // duration badge
    c.font = `600 ${Math.round(w * 0.05)}px Poppins`; c.fillStyle = "rgba(0,0,0,0.75)"; C1.rr(c, x + w * 0.78, y + h * 0.06, w * 0.17, w * 0.075, w * 0.015); c.fill();
    c.fillStyle = CREAM; c.fillText(`${2 + (i % 4)}:${String(10 + (i * 17) % 50).padStart(2, "0")}`, x + w * 0.8, y + h * 0.06 + w * 0.056);
    if (hi > 0) { C1.rr(c, x, y, w, h, w * 0.05); c.strokeStyle = hexA(A, hi); c.lineWidth = 4; c.stroke(); }
    c.restore();
  }
  // a crack across a rectangle: a few jagged polylines from one impact point
  function cracks(x, y, w, h, seed) {
    const R = C1.rng(seed), ox = x + w * (0.35 + R() * 0.3), oy = y + h * (0.35 + R() * 0.3), L = [];
    for (let k = 0; k < 7; k++) {
      const ang = (k / 7) * TAU + R() * 0.5, len = Math.max(w, h) * (0.35 + R() * 0.45), pts = [[ox, oy]];
      let px = ox, py = oy; const segs = 6 + Math.floor(R() * 4);
      for (let s = 0; s < segs; s++) { const d = len / segs, aa = ang + (R() - 0.5) * 0.9; px += Math.cos(aa) * d; py += Math.sin(aa) * d; pts.push([px, py]); }
      L.push(pts);
    }
    return L;
  }
  function drawCracks(c, L, k, col, lw) { // k = 0..1 how far each crack has run
    c.strokeStyle = col; c.lineWidth = lw; c.lineJoin = "round"; c.lineCap = "round";
    for (const pts of L) { const n = (pts.length - 1) * cl(k); c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i <= Math.ceil(n); i++) { const f = Math.min(1, n - (i - 1)); c.lineTo(mix(pts[i - 1][0], pts[i][0], f), mix(pts[i - 1][1], pts[i][1], f)); } c.stroke(); }
  }
  // thumbs-down / laugh / eye-roll reaction badges, drawn (no emoji font needed)
  function react(c, x, y, s, kind, a) {
    if (a <= 0) return; c.save(); c.globalAlpha = a; c.translate(x, y);
    c.fillStyle = kind === 0 ? B : "#1a1a1e"; c.beginPath(); c.arc(0, 0, s, 0, TAU); c.fill(); c.strokeStyle = hexA(A, 0.8); c.lineWidth = 2; c.stroke();
    c.strokeStyle = A; c.fillStyle = A; c.lineWidth = s * 0.12; c.lineCap = "round";
    if (kind === 0) { // thumbs down
      c.save(); c.rotate(Math.PI); C1.rr(c, -s * 0.42, -s * 0.12, s * 0.22, s * 0.5, s * 0.05); c.fill(); C1.rr(c, -s * 0.16, -s * 0.12, s * 0.56, s * 0.5, s * 0.12); c.fill();
      c.beginPath(); c.moveTo(-s * 0.1, -s * 0.1); c.lineTo(s * 0.02, -s * 0.5); c.quadraticCurveTo(s * 0.2, -s * 0.52, s * 0.16, -s * 0.12); c.fill(); c.restore();
    } else if (kind === 1) { // laughing face
      c.beginPath(); c.arc(-s * 0.3, -s * 0.18, s * 0.14, Math.PI, TAU); c.stroke(); c.beginPath(); c.arc(s * 0.3, -s * 0.18, s * 0.14, Math.PI, TAU); c.stroke();
      c.beginPath(); c.moveTo(-s * 0.45, s * 0.08); c.quadraticCurveTo(0, s * 0.75, s * 0.45, s * 0.08); c.closePath(); c.fill();
    } else { // flat "meh" face
      c.beginPath(); c.arc(-s * 0.28, -s * 0.15, s * 0.08, 0, TAU); c.fill(); c.beginPath(); c.arc(s * 0.28, -s * 0.15, s * 0.08, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(-s * 0.32, s * 0.3); c.lineTo(s * 0.32, s * 0.22); c.stroke();
    }
    c.restore();
  }
  // CH04 top bar + keyboard helpers
  function bar(t) { K.$("bar").style.opacity = lin(t, 0, 0.6); }
  return { A, B, CREAM, INK, TAU, cl, hexA, READY, IMG, logo, yt, text, words, card, quote, wrap, phone, thumb, FLAV, cracks, drawCracks, react, bar };
})();
