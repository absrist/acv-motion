/* Music drawings + colour for the remix film (PC, 2026-12-17, after the user's note: "we need some colors too.
   A little bit wild visuals for some ... Use the musical references, musical notes, instruments").
   Canvas only, drawn from time alone. Yellow (#ffd900) stays the "now" colour of the keyboard; the rest is stage colour.
   Load after kit.js: <script src="assets/kit/data/music.js"></script>  ->  window.M */
window.M = (() => {
  const TAU = Math.PI * 2;
  // stage gels: magenta, cyan, violet, orange, lime, coral, blue (+ the film's yellow)
  // TWO colours only (user, 2026-12-17: "Dont add too many colors. Just two. Which match each other."):
  // the film's yellow (A) and a violet that sits opposite it (B). Every old gel name maps onto one of the two,
  // so shots written with mag/cya/org... still work. Change A/B here and every shot follows.
  const A = "#ffc857", B = "#2d5b7c"; // user, 2026-12-17: "cinematic on black"
  const C = { A, B, yel: A, org: A, lime: A, mag: B, cya: B, vio: B, cor: B, blu: B };
  const PAL = [B, A, B, A, B, A, B, A];   // alternate the two
  const SPEC = [B, B, B, B, A, A, A, A];  // violet low, yellow high (meters, gradients)
  function rng(seed) { let s = Math.imul((seed >>> 0) ^ 0x9e3779b9, 0x85ebca6b) >>> 0; s = (s ^ (s >>> 13)) >>> 0; s = Math.imul(s, 0xc2b2ae35) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); }
  function hexA(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
  function spectrum(c, x0, y0, x1, y1, cols = SPEC) { const g = c.createLinearGradient(x0, y0, x1, y1); cols.forEach((k, i) => g.addColorStop(i / (cols.length - 1), k)); return g; }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }

  // concert-light wash: soft coloured pools that drift (draw on black, under everything)
  function lights(c, t, W, H, a, seed = 3, cols = [C.mag, C.cya, C.vio, C.org], k = 1) {
    if (a <= 0) return; const R = rng(seed);
    c.save(); c.globalCompositeOperation = "lighter";
    cols.forEach((col0, i) => { const col = B;
      const px = R(), py = R(), sp = 0.05 + R() * 0.08, ph = R() * TAU;
      const x = W * (0.15 + 0.7 * ((px + 0.18 * Math.sin(t * sp * TAU + ph)) % 1)), y = H * (0.2 + 0.6 * (py + 0.12 * Math.cos(t * sp * 1.3 * TAU + ph)));
      const r = Math.max(W, H) * (0.32 + R() * 0.16) * k, g = c.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, hexA(col, 0.22 * a)); g.addColorStop(0.5, hexA(col, 0.07 * a)); g.addColorStop(1, hexA(col, 0));
      c.fillStyle = g; c.fillRect(0, 0, W, H);
    });
    c.restore();
  }
  // a stage spotlight cone from the top
  function spot(c, x, y, ang, len, spread, col, a) {
    if (a <= 0) return; c.save(); c.globalCompositeOperation = "lighter"; c.translate(x, y); c.rotate(ang);
    const g = c.createLinearGradient(0, 0, 0, len); g.addColorStop(0, hexA(col, 0.35 * a)); g.addColorStop(1, hexA(col, 0));
    c.fillStyle = g; c.beginPath(); c.moveTo(-8, 0); c.lineTo(8, 0); c.lineTo(spread, len); c.lineTo(-spread, len); c.closePath(); c.fill(); c.restore();
  }

  // ---- notes. (x, y) = centre of the (first) note head, s = stem height
  function head(c, x, y, s, col, open) {
    c.save(); c.translate(x, y); c.rotate(-0.38); c.beginPath(); c.ellipse(0, 0, s * 0.2, s * 0.14, 0, 0, TAU);
    if (open) { c.lineWidth = s * 0.05; c.strokeStyle = col; c.stroke(); } else { c.fillStyle = col; c.fill(); } c.restore();
  }
  function note(c, x, y, s, col, kind = "e", rot = 0) {
    c.save(); c.translate(x, y); c.rotate(rot); c.fillStyle = col; c.strokeStyle = col; c.lineCap = "round";
    const sw = Math.max(2, s * 0.06), hx = s * 0.17;
    if (kind === "b") { // two eighths with a beam
      const d = s * 0.62; head(c, 0, 0, s, col); head(c, d, -s * 0.12, s, col);
      c.lineWidth = sw; c.beginPath(); c.moveTo(hx, -s * 0.04); c.lineTo(hx, -s); c.moveTo(d + hx, -s * 0.16); c.lineTo(d + hx, -s * 1.12); c.stroke();
      c.beginPath(); c.moveTo(hx - sw / 2, -s); c.lineTo(d + hx + sw / 2, -s * 1.12); c.lineTo(d + hx + sw / 2, -s * 0.94); c.lineTo(hx - sw / 2, -s * 0.82); c.closePath(); c.fill();
    } else {
      head(c, 0, 0, s, col, kind === "h");
      c.lineWidth = sw; c.beginPath(); c.moveTo(hx, -s * 0.04); c.lineTo(hx, -s); c.stroke();
      if (kind === "e") { c.lineWidth = sw * 1.1; c.beginPath(); c.moveTo(hx, -s); c.bezierCurveTo(hx + s * 0.05, -s * 0.72, hx + s * 0.42, -s * 0.7, hx + s * 0.3, -s * 0.38); c.stroke(); }
    }
    c.restore();
  }
  // notes drifting up through a box, each its own gel colour
  function floatNotes(c, t, x, y, w, h, n, a, seed = 7, size = 34, cols = PAL) {
    if (a <= 0) return; const R = rng(seed), K = ["e", "b", "q", "e", "h"];
    for (let i = 0; i < n; i++) {
      const px = R(), sp = 0.05 + R() * 0.06, ph = R(), kind = K[Math.floor(R() * K.length)], col = cols[Math.floor(R() * cols.length)], sz = size * (0.6 + R() * 0.7), sw = R() * TAU;
      const u = (ph + t * sp) % 1, yy = y + h - u * h, xx = x + px * w + Math.sin(t * 0.9 + sw) * 18;
      c.globalAlpha = a * Math.min(1, u * 5, (1 - u) * 5) * 0.9; note(c, xx, yy, sz, col, kind, Math.sin(t * 0.7 + sw) * 0.25);
    }
    c.globalAlpha = 1;
  }
  // a five-line stave
  function stave(c, x, y, w, gap, col, a = 1) { c.globalAlpha = a; c.strokeStyle = col; c.lineWidth = 1.5; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(x, y + i * gap); c.lineTo(x + w, y + i * gap); c.stroke(); } c.globalAlpha = 1; }

  // ---- instruments and gear. (x, y) = centre, s = overall height
  function headphones(c, x, y, s, col, cushion = "#141416") {
    c.save(); c.translate(x, y); c.lineCap = "round";
    const r = s * 0.4; c.strokeStyle = col; c.lineWidth = s * 0.085;
    c.beginPath(); c.arc(0, s * 0.02, r, Math.PI * 1.04, Math.PI * 1.96); c.stroke();
    for (const sx of [-1, 1]) {
      const cx = sx * r; c.lineWidth = s * 0.05; c.beginPath(); c.moveTo(cx * 0.985, -s * 0.02); c.lineTo(cx, s * 0.1); c.stroke();
      c.fillStyle = col; rr(c, cx - s * 0.12, s * 0.06, s * 0.24, s * 0.38, s * 0.1); c.fill();
      c.fillStyle = cushion; rr(c, cx - sx * s * 0.02 - s * 0.055 + (sx > 0 ? -s * 0.05 : s * 0.05), s * 0.1, s * 0.11, s * 0.3, s * 0.05); c.fill();
    }
    c.restore();
  }
  function vinyl(c, x, y, r, col, t = 0, lbl = "") {
    c.save(); c.translate(x, y);
    c.fillStyle = "#0c0c0e"; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fill();
    c.strokeStyle = "rgba(255,255,255,0.05)"; c.lineWidth = 1; for (let q = r * 0.4; q < r * 0.97; q += Math.max(3, r * 0.035)) { c.beginPath(); c.arc(0, 0, q, 0, TAU); c.stroke(); }
    c.rotate(t * 3.5); // shine + label spin
    const g = c.createConicGradient ? c.createConicGradient(0, 0, 0) : null;
    if (g) { g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.08, "rgba(255,255,255,0.13)"); g.addColorStop(0.16, "rgba(255,255,255,0)"); g.addColorStop(0.5, "rgba(255,255,255,0)"); g.addColorStop(0.58, "rgba(255,255,255,0.1)"); g.addColorStop(0.66, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fill(); }
    c.fillStyle = col; c.beginPath(); c.arc(0, 0, r * 0.34, 0, TAU); c.fill();
    c.fillStyle = "rgba(0,0,0,0.25)"; c.fillRect(-r * 0.22, -r * 0.05, r * 0.44, r * 0.03);
    if (lbl) { c.fillStyle = "#0b0b0c"; c.font = `800 ${Math.round(r * 0.075)}px Poppins`; c.textAlign = "center"; c.fillText(lbl, 0, -r * 0.12); c.textAlign = "left"; }
    c.fillStyle = "#0b0b0c"; c.beginPath(); c.arc(0, 0, r * 0.03, 0, TAU); c.fill();
    c.restore();
  }
  function cassette(c, x, y, w, col, t = 0) {
    const h = w * 0.63; c.save(); c.translate(x - w / 2, y - h / 2);
    c.fillStyle = "#1a1a1d"; rr(c, 0, 0, w, h, w * 0.04); c.fill();
    c.fillStyle = col; rr(c, w * 0.06, h * 0.08, w * 0.88, h * 0.55, w * 0.02); c.fill();
    c.fillStyle = "#0e0e10"; rr(c, w * 0.24, h * 0.27, w * 0.52, h * 0.2, h * 0.1); c.fill();
    for (const cx of [0.34, 0.66]) { c.save(); c.translate(w * cx, h * 0.37); c.rotate(t * 4); c.fillStyle = "#ece6da"; c.beginPath(); c.arc(0, 0, h * 0.075, 0, TAU); c.fill(); c.fillStyle = "#0e0e10"; for (let k = 0; k < 6; k++) { c.rotate(TAU / 6); c.fillRect(-h * 0.01, h * 0.03, h * 0.02, h * 0.04); } c.restore(); }
    c.fillStyle = "#26262a"; c.beginPath(); c.moveTo(w * 0.2, h); c.lineTo(w * 0.26, h * 0.76); c.lineTo(w * 0.74, h * 0.76); c.lineTo(w * 0.8, h); c.closePath(); c.fill();
    c.restore();
  }
  function speaker(c, x, y, s, col, pulse = 0) {
    const w = s * 0.66; c.save(); c.translate(x, y);
    c.fillStyle = "#17171a"; rr(c, -w / 2, -s / 2, w, s, s * 0.05); c.fill(); c.strokeStyle = hexA(col, 0.5); c.lineWidth = 2; c.stroke();
    c.fillStyle = "#0b0b0c"; c.beginPath(); c.arc(0, -s * 0.26, s * 0.09, 0, TAU); c.fill(); c.fillStyle = col; c.beginPath(); c.arc(0, -s * 0.26, s * 0.035, 0, TAU); c.fill();
    const R = s * 0.24 * (1 + 0.05 * pulse); c.fillStyle = "#0b0b0c"; c.beginPath(); c.arc(0, s * 0.14, R, 0, TAU); c.fill();
    c.strokeStyle = col; c.lineWidth = s * 0.025; c.beginPath(); c.arc(0, s * 0.14, R * 0.92, 0, TAU); c.stroke();
    c.fillStyle = hexA(col, 0.8); c.beginPath(); c.arc(0, s * 0.14, R * 0.3, 0, TAU); c.fill();
    c.restore();
  }
  function mic(c, x, y, s, col) {
    c.save(); c.translate(x, y); const w = s * 0.3;
    c.fillStyle = "#2a2a2e"; rr(c, -w / 2, -s / 2, w, s * 0.5, w / 2); c.fill();
    c.strokeStyle = hexA(col, 0.7); c.lineWidth = 1.5; for (let q = -s / 2 + w * 0.3; q < -s * 0.04; q += s * 0.05) { c.beginPath(); c.moveTo(-w / 2 + 3, q); c.lineTo(w / 2 - 3, q); c.stroke(); }
    c.fillStyle = col; c.fillRect(-w / 2, -s * 0.06, w, s * 0.05);
    c.strokeStyle = "#3a3a3f"; c.lineWidth = s * 0.03; c.beginPath(); c.arc(0, -s * 0.18, w * 0.85, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke();
    c.fillStyle = "#3a3a3f"; c.fillRect(-s * 0.015, -s * 0.02, s * 0.03, s * 0.42); rr(c, -s * 0.16, s * 0.4, s * 0.32, s * 0.07, s * 0.03); c.fill();
    c.restore();
  }
  function guitar(c, x, y, s, col, rot = -0.5) {
    c.save(); c.translate(x, y); c.rotate(rot);
    c.fillStyle = "#3a2a1c"; c.fillRect(-s * 0.035, -s * 0.5, s * 0.07, s * 0.55); rr(c, -s * 0.06, -s * 0.62, s * 0.12, s * 0.14, s * 0.02); c.fill();
    c.fillStyle = col; c.beginPath(); c.arc(0, s * 0.12, s * 0.16, 0, TAU); c.arc(0, s * 0.32, s * 0.21, 0, TAU); c.fill();
    c.fillStyle = "#0b0b0c"; c.beginPath(); c.arc(0, s * 0.2, s * 0.065, 0, TAU); c.fill();
    c.fillStyle = "#2a1d12"; c.fillRect(-s * 0.08, s * 0.37, s * 0.16, s * 0.03);
    c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 1; for (const k of [-1, 0, 1]) { c.beginPath(); c.moveTo(k * s * 0.015, -s * 0.5); c.lineTo(k * s * 0.015, s * 0.38); c.stroke(); }
    c.restore();
  }
  function tabla(c, x, y, s, col) { // dayan (right, tall) + bayan (left, round)
    c.save(); c.translate(x, y);
    c.fillStyle = "#6b4a2e"; c.beginPath(); c.ellipse(-s * 0.28, s * 0.12, s * 0.3, s * 0.3, 0, 0, TAU); c.fill(); // bayan body (metal-ish)
    c.fillStyle = col; c.beginPath(); c.ellipse(-s * 0.28, -s * 0.12, s * 0.27, s * 0.08, 0, 0, TAU); c.fill();
    c.fillStyle = "#111"; c.beginPath(); c.ellipse(-s * 0.32, -s * 0.12, s * 0.08, s * 0.026, 0, 0, TAU); c.fill();
    c.fillStyle = "#8a5a32"; c.beginPath(); c.moveTo(s * 0.12, -s * 0.2); c.lineTo(s * 0.48, -s * 0.2); c.lineTo(s * 0.44, s * 0.42); c.lineTo(s * 0.16, s * 0.42); c.closePath(); c.fill();
    c.strokeStyle = "rgba(0,0,0,0.35)"; c.lineWidth = 2; for (let k = 0; k < 6; k++) { c.beginPath(); c.moveTo(s * (0.14 + k * 0.064), -s * 0.2); c.lineTo(s * (0.17 + k * 0.054), s * 0.42); c.stroke(); }
    c.fillStyle = col; c.beginPath(); c.ellipse(s * 0.3, -s * 0.2, s * 0.18, s * 0.055, 0, 0, TAU); c.fill();
    c.fillStyle = "#111"; c.beginPath(); c.ellipse(s * 0.3, -s * 0.2, s * 0.06, s * 0.02, 0, 0, TAU); c.fill();
    c.restore();
  }
  function keytar(c, x, y, s, col) { // small synth: keys + two knobs
    const w = s * 1.6; c.save(); c.translate(x - w / 2, y - s * 0.3);
    c.fillStyle = "#1a1a1d"; rr(c, 0, 0, w, s * 0.6, s * 0.06); c.fill(); c.fillStyle = col; c.fillRect(0, 0, w, s * 0.05);
    for (let k = 0; k < 3; k++) { c.fillStyle = PAL[k]; c.beginPath(); c.arc(s * 0.16 + k * s * 0.18, s * 0.16, s * 0.05, 0, TAU); c.fill(); }
    const kw = (w - s * 0.12) / 12; for (let k = 0; k < 12; k++) { c.fillStyle = "#ece6da"; c.fillRect(s * 0.06 + k * kw + 1, s * 0.3, kw - 2, s * 0.25); }
    for (let k = 0; k < 11; k++) { if ([2, 6, 9].includes(k)) continue; c.fillStyle = "#0b0b0c"; c.fillRect(s * 0.06 + (k + 1) * kw - kw * 0.28, s * 0.3, kw * 0.56, s * 0.15); }
    c.restore();
  }
  // colourful equaliser bars (bottom at y); heights from time
  function eq(c, t, x, y, w, h, n, a, seed = 11, gap = 4) {
    if (a <= 0) return; const R = rng(seed), bw = w / n - gap;
    for (let i = 0; i < n; i++) {
      const f1 = 1 + R() * 3, f2 = 2 + R() * 5, ph = R() * TAU;
      const v = 0.18 + 0.82 * Math.abs(0.55 * Math.sin(t * f1 + ph) + 0.45 * Math.sin(t * f2 * 0.7 + ph * 2)) * (1 - 0.5 * Math.abs(i / n - 0.4));
      const segs = Math.max(1, Math.round(v * h / 10));
      for (let k = 0; k < segs; k++) { c.globalAlpha = a; c.fillStyle = SPEC[Math.min(SPEC.length - 1, Math.floor((k * 10 / h) * SPEC.length))]; c.fillRect(x + i * (bw + gap), y - (k + 1) * 10 + 2, bw, 8); }
    }
    c.globalAlpha = 1;
  }
  // glowing text / shape helper
  function glow(c, col, blur, fn) { c.save(); c.shadowColor = col; c.shadowBlur = blur; fn(); c.restore(); }
  return { C, PAL, SPEC, rng, hexA, spectrum, rr, lights, spot, note, head, floatNotes, stave, headphones, vinyl, cassette, speaker, mic, guitar, tabla, keytar, eq, glow };
})();
