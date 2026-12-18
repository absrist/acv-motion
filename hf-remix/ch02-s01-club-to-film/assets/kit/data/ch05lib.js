/* Chapter 5 "The internet remixed it back" (built on the PC, 2026-12-17). Uses C1 (year keyboard + panel), C2, C4 (type, cards), M (music drawings).
   Two colours only: gold #ffc857 (A) and steel blue #2d5b7c (B), on black, cream text.
   Real logos: PlayStation (Simple Icons, CC0), Vh1 India and DJ Mag (Wikimedia Commons), YouTube (Simple Icons). Trademarks belong to their owners.
   DJ NYK, Chetas and Debb are voice only: no names, faces or channel names on screen. */
window.C5 = (() => {
  const { lin, io, out, mix } = K;
  const A = "#ffc857", B = "#2d5b7c", B2 = "#6f97b4", CREAM = "#ece6da", DIM = "#8d8a83", INK = "#0b0b0c";
  const TAU = Math.PI * 2, cl = (v) => Math.max(0, Math.min(1, v));
  const hexA = (h, a) => M.hexA(h, a);
  const IMG = {};
  function load(name, src) { const im = new Image(); im.src = src; IMG[name] = im; return im.decode().catch(() => {}); }
  const READY = Promise.all([
    C4.READY,
    load("ps", "assets/kit/data/logos/playstation.svg"),
    load("vh1", "assets/kit/data/logos/vh1.svg"),
    load("djmag", "assets/kit/data/logos/djmag.svg"),
    ...(document.fonts ? ["300 40px Poppins", "400 40px Poppins", "600 40px Poppins", "700 40px Poppins", "800 40px Poppins", "700 40px Caveat"].map((f) => document.fonts.load(f).catch(() => {})) : []),
  ]);
  // draw a logo fitted inside a box (keeps its shape), centred
  function logo(c, name, x, y, w, h, a = 1) {
    const im = IMG[name]; if (!im || !im.naturalWidth || a <= 0) return;
    const s = Math.min(w / im.naturalWidth, h / im.naturalHeight), dw = im.naturalWidth * s, dh = im.naturalHeight * s;
    c.globalAlpha = a; c.drawImage(im, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh); c.globalAlpha = 1;
  }
  // a song's loudness shape: quiet verse, loud chorus, n values 0..1 (seeded, stable)
  function song(seed, n, o = {}) {
    const R = C1.rng(seed), v = [], sec = o.sec || [0.35, 0.55, 0.4, 0.9, 0.5, 0.95, 0.3];
    for (let i = 0; i < n; i++) {
      const p = i / n, si = Math.min(sec.length - 1, Math.floor(p * sec.length)), base = sec[si];
      const beat = o.kick ? (i % o.kick === 0 ? 1 : 0.55 + 0.25 * ((i % o.kick) % 2)) : 1;
      v.push(cl(base * (0.55 + 0.45 * R()) * beat * (o.amp || 1)));
    }
    return v;
  }
  // mirrored bars, revealed left to right up to k (0..1); colour can be a function of i
  function wave(c, vals, x, yMid, w, hHalf, col, k = 1, o = {}) {
    const n = vals.length, pitch = w / n, bw = Math.max(1.5, pitch * (o.fill || 0.62)), m = Math.floor(n * cl(k));
    for (let i = 0; i < m; i++) {
      const h = Math.max(1.5, vals[i] * hHalf * (o.scale ? o.scale(i) : 1));
      c.fillStyle = typeof col === "function" ? col(i, n) : col;
      c.beginPath(); c.roundRect(x + i * pitch + (pitch - bw) / 2, yMid - h, bw, h * 2, Math.min(bw / 2, 3)); c.fill();
    }
    return x + m * pitch;
  }
  // a stat: big number + small spaced label under it, centred at x; rises in with a
  function stat(c, x, y, big, small, a, col = A, sz = 88, sub2) {
    if (a <= 0) return; c.save(); c.globalAlpha = a; const dy = (1 - a) * 16;
    C4.text(c, big, x, y + dy, sz, col, 800, "center");
    C2.label(c, small, x, y + dy + sz * 0.5, 17, DIM, 4, 600);
    if (sub2) C2.label(c, sub2, x, y + dy + sz * 0.5 + 30, 17, hexA(CREAM, 0.8), 4, 700);
    c.restore();
  }
  // a pill with text, centred at (x, y); returns its width
  function pill(c, txt, x, y, a, o = {}) {
    if (a <= 0) return 0; const sz = o.sz || 20, padX = sz * 1.0, h = sz * 2.1;
    c.save(); c.globalAlpha = a; c.font = `${o.wgt || 700} ${sz}px Poppins`;
    const w = C1.spacedW(c, txt, o.sp ?? 3) + padX * 2;
    C1.rr(c, x - w / 2, y - h / 2, w, h, h / 2); c.fillStyle = o.fill || "#141416"; c.fill();
    if (o.edge !== false) { c.strokeStyle = o.edge || hexA(A, 0.75); c.lineWidth = 1.5; c.stroke(); }
    c.fillStyle = o.ink || A; C1.spacedC(c, txt, x, y + sz * 0.36, o.sp ?? 3);
    c.restore(); return w;
  }
  // a numbered step chip of the mashup recipe: state 0 = waiting, 1 = now, 2 = done
  function step(c, x, y, n, txt, state, a = 1) {
    if (a <= 0) return; const w = 250, h = 54; c.save(); c.globalAlpha = a;
    C1.rr(c, x, y, w, h, 27); c.fillStyle = state === 1 ? "#1d1806" : "#111113"; c.fill();
    c.strokeStyle = state === 0 ? "rgba(236,230,218,0.14)" : A; c.lineWidth = state === 1 ? 2 : 1.5; c.stroke();
    c.fillStyle = state === 0 ? "#2a2a2e" : A; c.beginPath(); c.arc(x + 27, y + 27, 17, 0, TAU); c.fill();
    C4.text(c, state === 2 ? "✓" : String(n), x + 27, y + 34, 18, state === 0 ? DIM : INK, 800, "center");
    C4.text(c, txt, x + 56, y + 35, 19, state === 0 ? DIM : CREAM, 700, "left", 2.5);
    c.restore();
  }
  // big centred line of text, fades and rises in; hi = list of words drawn in gold
  function line(c, s, x, y, sz, a, o = {}) {
    if (a <= 0) return; c.save(); c.globalAlpha = a; c.font = `${o.wgt || 800} ${sz}px Poppins`;
    const ws = s.split(" "), sp = c.measureText(" ").width; let tot = 0; for (const w of ws) tot += c.measureText(w).width; tot += sp * (ws.length - 1);
    let cx = x - tot / 2; const dy = (1 - a) * 14;
    ws.forEach((w, i) => { c.fillStyle = (o.hi || []).includes(i) ? A : (o.col || CREAM); c.fillText(w, cx, y + dy); cx += c.measureText(w).width + sp; });
    c.restore();
  }
  // background: near-black with a soft coloured glow
  function bg(c, W, H, gx, gy, gcol = "rgba(45,91,124,0.9)", ga = 0.3) {
    c.fillStyle = "#060607"; c.fillRect(0, 0, W, H);
    if (ga > 0) C1.dot(c, gcol, gx, gy, W * 0.55, ga);
  }
  // a 16:9 video tile from a feed (no titles or channel names: blurred text lines only)
  function tile(c, x, y, w, i, a = 1, o = {}) {
    if (a <= 0) return; const h = w * 0.5625; c.save(); c.globalAlpha = a;
    C4.thumb(c, x, y, w, i, 1, o.hi || 0);
    c.fillStyle = "rgba(236,230,218,0.22)"; C1.rr(c, x, y + h + w * 0.04, w * 0.86, w * 0.035, 3); c.fill();
    c.fillStyle = "rgba(236,230,218,0.12)"; C1.rr(c, x, y + h + w * 0.1, w * 0.52, w * 0.03, 3); c.fill();
    if (o.badge) { C1.rr(c, x + w * 0.05, y + h * 0.07, w * 0.2, w * 0.075, w * 0.015); c.fillStyle = A; c.fill(); c.fillStyle = INK; c.font = `800 ${Math.round(w * 0.05)}px Poppins`; c.fillText("NEW", x + w * 0.075, y + h * 0.07 + w * 0.057); }
    c.restore();
  }
  return { A, B, B2, CREAM, DIM, INK, TAU, cl, hexA, READY, IMG, logo, song, wave, stat, pill, step, line, bg, tile };
})();
