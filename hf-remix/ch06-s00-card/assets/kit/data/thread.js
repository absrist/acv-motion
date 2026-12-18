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
  // ---- the thread on a shot: TH.mount(key) adds a full-frame canvas behind the shot's own drawing (first child of #stage),
  // draws that chapter's light pool (none in overlay mode, so footage stays clean) and the chapter's form of the song,
  // faint, centred behind the title. A slow playhead brightens the bars as the card plays. Redraws on every hf-seek.
  const ease = (v) => { v = cl(v); return 1 - Math.pow(1 - v, 3); };
  const lin = (t, a, b) => cl((t - a) / (b - a));
  function pool(c, key, x, y, r) { const [col, a] = LIGHT[key] || LIGHT.open; const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, hexA(col, a)); g.addColorStop(1, hexA(col, 0)); c.fillStyle = g; c.fillRect(0, 0, 1920, 1080); }
  const SLOWED = Array.from({ length: 120 }, (_, i) => SONG[Math.floor(i * 0.6)] * 0.85);
  const CLUB = SONG.map((v, i) => (i % 4 === 0 ? Math.max(v, 0.75) : v * 0.35));
  const FORMS = {
    // a song: one gold strip
    open: (c, o) => strip(c, o.x, o.y, o.w, 80, { k: o.k, col: o.gold }),
    ch01: (c, o) => strip(c, o.x, o.y, o.w, 80, { k: o.k, col: o.gold }),
    // the remake machine: the gold original over a steel-blue copy
    ch02: (c, o) => { strip(c, o.x, o.y - 46, o.w, 56, { k: o.k, col: o.gold }); strip(c, o.x + 24, o.y + 64, o.w, 40, { k: o.k, col: hexA(P.blue2, 0.55 * o.a) }); },
    // why we press repeat: the song wrapped into a groove, turning
    ch03: (c, o) => ring(c, 960, o.y, 250, 46, { col: o.gold, lw: 4, rot: o.t * 0.12, vals: SONG.slice(0, Math.max(1, Math.floor(120 * o.k))) }),
    // the backlash: cut by one rust line, the rest goes grey
    ch04: (c, o) => { const cx = o.x + o.w * 0.66, g = (i, n) => (typeof o.gold === "function" ? o.gold(i, n) : o.gold);
      strip(c, o.x, o.y, o.w, 80, { k: o.k, col: (i, n) => (o.x + (i + 0.5) * o.w / n < cx ? g(i, n) : hexA(P.ash, 0.18 * o.a)), amp: (i, n) => (o.x + (i + 0.5) * o.w / n < cx ? 1 : 0.6) });
      const ca = ease(lin(o.t, 1.6, 2.0)) * Math.min(1, o.a * 3.2); if (ca > 0) { c.save(); c.strokeStyle = hexA(P.rust, 0.8 * ca); c.lineWidth = 5; c.lineCap = "round";
        c.beginPath(); c.moveTo(cx + 40, o.y - 120); c.lineTo(cx - 40, o.y + 120); c.stroke(); c.restore(); } },
    // the internet remixed it back: the same song in four treatments
    ch05: (c, o) => { const ys = [-96, -32, 32, 96];
      strip(c, o.x, o.y + ys[0], o.w, 24, { k: o.k, col: o.gold });
      strip(c, o.x, o.y + ys[1], o.w, 24, { k: o.k, vals: SLOWED, fill: 0.85, col: o.gold });
      strip(c, o.x, o.y + ys[2], o.w, 24, { k: o.k, col: (i, n) => (Math.floor(i / 8) % 2 ? hexA(P.blue2, 0.6 * o.a) : (typeof o.gold === "function" ? o.gold(i, n) : o.gold)) });
      strip(c, o.x, o.y + ys[3], o.w, 24, { k: o.k, vals: CLUB, col: hexA(P.blue2, 0.6 * o.a) }); },
    // one song, five languages: five identical lanes, one in gold
    ch06: (c, o) => { [-120, -60, 0, 60, 120].forEach((dy, j) => strip(c, o.x, o.y + dy, o.w, 22, { k: o.k, col: j === 2 ? o.gold : hexA(P.blue2, 0.55 * o.a) })); },
    // the cost: one gold song lost among copies
    ch07: (c, o) => { const cols = 9, rows = 5, cw = o.w / cols, rh = 62;
      for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) { const me = r === 2 && q === 6;
        strip(c, o.x + q * cw, o.y + (r - 2) * rh, cw - 36, 16, me ? { k: o.k, vals: song(40, 7), col: hexA(P.gold, Math.min(1, 2.6 * o.a)) } : { k: o.k, vals: song(40, 100 + r * 13 + q), col: hexA((r + q) % 3 ? P.ash : P.blue2, 0.5 * o.a) }); } },
    // the end: the song flattens to a thin line
    end: (c, o) => strip(c, o.x, o.y, o.w, 80, { k: o.k, col: o.gold, amp: () => Math.max(0.04, 1 - ease(lin(o.t, 1.5, 4.5))) }),
  };
  function mount(key, opt = {}) {
    const html = `<canvas id="thr" width="1920" height="1080" style="position:absolute;left:0;top:0;pointer-events:none"></canvas>`;
    const st = document.getElementById("stage"), bgp = document.getElementById("ovbg");
    if (bgp) bgp.insertAdjacentHTML("afterend", html);            // over the still-preview picture, under the shot
    else if (st) st.insertAdjacentHTML("afterbegin", html);
    else { const root = document.getElementById("root"); if (!root) return; root.insertAdjacentHTML("afterbegin", html); }
    const cv = document.getElementById("thr"), c = cv.getContext("2d");
    const overlay = !!document.getElementById("ovscrim");
    const y = opt.y ?? 395, w = opt.w ?? 1500, x = (1920 - w) / 2, alpha = opt.alpha ?? 0.22, t0 = opt.t0 ?? 0.3, t1 = opt.t1 ?? 1.8, dur = opt.dur ?? 6;
    function draw(t) {
      c.clearRect(0, 0, 1920, 1080);
      if (!overlay) pool(c, key, 960, y + 40, 900);
      const a = alpha * ease(lin(t, t0 - 0.2, t0 + 0.6)), k = ease(lin(t, t0, t1)); if (a <= 0) return;
      // playhead: a soft bright band moving left to right over the card's length
      const ph = x + w * lin(t, t1, dur);
      const gold = (i, n) => { const bx = x + (i + 0.5) * w / n, d = Math.abs(bx - ph); return hexA(P.gold, Math.min(1, a * (1 + 1.4 * Math.max(0, 1 - d / 140)))); };
      (FORMS[key] || FORMS.open)(c, { x, y, w, k, a, t, gold: key === "ch03" ? hexA(P.gold, a) : gold });
    }
    window.addEventListener("hf-seek", (e) => draw(e.detail.time));
    draw(0);
    return draw;
  }
  return { P, TAU, cl, hexA, rng, song, SONG, LIGHT, light, strip, ring, label, mount };
})();
