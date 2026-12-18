/* The film's thread (2026-12-19, user: "we adopt the motif, but we mix with what we have"; colours from ChatGPT's palette, waveform in our own style).
   One song = one strip of our mirrored rounded bars (quiet verse, loud chorus). Gold = the music, the memory, the original.
   Steel blue = the industry, copies, technology. Ash = secondary text. Rust = only in CH04 "The backlash", sparingly.
   Every form keeps the same bars, so the eye knows it is the same song wherever it turns up. */
window.TH = (() => {
  const P = { gold: "#ffc857", blue: "#2d5b7c", blue2: "#6f97b4", cream: "#ece6da", black: "#08090b", ash: "#a9a49b", rust: "#a65c50" };
  const TAU = Math.PI * 2, cl = (v) => Math.max(0, Math.min(1, v));
  const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
  // the song: loudness per bar, 0..1, stable for a seed (intro, verse, chorus, verse, chorus, bridge, big chorus, outro)
  function song(n = 120, seed = 7) {
    const R = rng(seed), sec = [0.22, 0.42, 0.78, 0.45, 0.82, 0.35, 0.95, 0.3], v = [];
    for (let i = 0; i < n; i++) {
      const p = i / n, f = p * sec.length, si = Math.min(sec.length - 1, Math.floor(f));
      const nx = sec[Math.min(sec.length - 1, si + 1)], k = f - si, base = sec[si] + (nx - sec[si]) * Math.max(0, k - 0.85) / 0.15;
      v.push(cl(base * (0.6 + 0.4 * R()) * (i % 4 === 0 ? 1 : 0.82)));
    }
    return v;
  }
  const SONG = song();
  // light for a chapter: a soft pool of colour on black (the footage's light under the overlay)
  const LIGHT = {
    open: [P.gold, 0.10], ch01: [P.gold, 0.22], ch02: [P.blue2, 0.18], ch03: [P.gold, 0.2],
    ch04: [P.ash, 0.08], ch05: [P.blue2, 0.22], ch06: [P.cream, 0.06], ch07: [P.gold, 0.12], end: [P.gold, 0.05],
  };
  function light(c, W, H, key, x = W / 2, y = H * 0.45, r = W * 0.5) {
    c.fillStyle = P.black; c.fillRect(0, 0, W, H);
    const [col, a] = LIGHT[key] || LIGHT.open; const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, hexA(col, a)); g.addColorStop(1, hexA(col, 0)); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  // the strip: bars along a straight line. o: {k reveal 0..1, fill, col (string or fn(i,n)), stretch (spacing), amp, vals, glow}
  function strip(c, x, yMid, w, hHalf, o = {}) {
    const vals = o.vals || SONG, n = vals.length, pitch = w / n, bw = Math.max(1.5, pitch * (o.fill || 0.58)), m = Math.floor(n * cl(o.k ?? 1));
    c.save(); if (o.glow) { c.shadowColor = hexA(P.gold, 0.55); c.shadowBlur = o.glow; }
    for (let i = 0; i < m; i++) {
      const h = Math.max(1.5, vals[i] * hHalf * (o.amp ? o.amp(i, n) : 1));
      c.fillStyle = typeof o.col === "function" ? o.col(i, n) : (o.col || P.gold);
      c.beginPath(); c.roundRect(x + i * pitch + (pitch - bw) / 2, yMid - h, bw, h * 2, Math.min(bw / 2, 3)); c.fill();
    }
    c.restore(); return { pitch, n };
  }
  // the same bars wrapped round a circle (a groove: the song on repeat)
  function ring(c, cx, cy, r, depth, o = {}) {
    const vals = o.vals || SONG, n = vals.length, rot = o.rot || 0;
    c.save(); if (o.glow) { c.shadowColor = hexA(P.gold, 0.5); c.shadowBlur = o.glow; }
    c.lineCap = "round"; c.lineWidth = o.lw || 4;
    for (let i = 0; i < n; i++) {
      const a = rot + (i / n) * TAU - Math.PI / 2, h = Math.max(2, vals[i] * depth);
      c.strokeStyle = typeof o.col === "function" ? o.col(i, n) : (o.col || P.gold);
      c.beginPath(); c.moveTo(cx + Math.cos(a) * (r - h), cy + Math.sin(a) * (r - h)); c.lineTo(cx + Math.cos(a) * (r + h), cy + Math.sin(a) * (r + h)); c.stroke();
    }
    c.restore();
  }
  // small spaced label
  function label(c, s, x, y, sz = 16, col = P.ash, sp = 4, wgt = 600, align = "center") {
    c.save(); c.font = `${wgt} ${sz}px Poppins`; c.fillStyle = col;
    const ch = [...s]; let w = 0; for (const q of ch) w += c.measureText(q).width + sp; w -= sp;
    let cx = align === "center" ? x - w / 2 : align === "right" ? x - w : x;
    for (const q of ch) { c.fillText(q, cx, y); cx += c.measureText(q).width + sp; }
    c.restore();
  }
  return { P, TAU, cl, hexA, rng, song, SONG, LIGHT, light, strip, ring, label };
})();
