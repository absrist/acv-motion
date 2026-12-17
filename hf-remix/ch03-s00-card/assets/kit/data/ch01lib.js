/* Chapter 1 shared pieces: the year keyboard (the film's clock, one key = one year, 1994..2026),
   a picture panel above it, and canvas helpers. Every scene draws from time alone. */
window.C1 = (() => {
  const { $, lin, io, out, mix } = K;
  const T0 = 1994, NK = 33, KX = 96, KW = 1728, KY = 904, KH = 100, kw = KW / NK;
  const PX = 96, PY = 118, PW = 1728, PH = 728;
  const cl = (v) => Math.max(0, Math.min(1, v));
  function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  function setup(opt = {}) {
    const st = $("stage");
    const css = `
      #c1panel { position:absolute; left:${PX}px; top:${PY}px; width:${PW}px; height:${PH}px; border-radius:14px; overflow:hidden; background:#070708; }
      #c1panel canvas { position:absolute; left:0; top:0; width:${PW}px; height:${PH}px; }
      #c1edge { position:absolute; left:${PX - 1}px; top:${PY - 1}px; width:${PW + 2}px; height:${PH + 2}px; pointer-events:none; }
      #c1keys { position:absolute; left:0; top:0; width:1920px; height:1080px; pointer-events:none; }
      .c1yl { position:absolute; top:${KY + KH + 14}px; font: 500 15px "Poppins"; letter-spacing:0.14em; color:#6a6862; transform:translateX(-50%); }
      #c1ph { position:absolute; top:${KY - 40}px; font: 600 17px "Poppins"; letter-spacing:0.16em; color:#ffc857; transform:translateX(-50%); white-space:nowrap; text-shadow:0 0 12px rgba(255,202,87,0.35); }
      #c1ph::after { content:""; position:absolute; left:50%; top:24px; margin-left:-6px; border:6px solid transparent; border-top:7px solid #ffc857; }
      .c1tag { position:absolute; font: 600 16px "Poppins"; letter-spacing:0.22em; color:#ece6da; white-space:nowrap; padding:9px 16px; border-radius:8px; background:rgba(11,11,12,0.72); border:1px solid rgba(255,255,255,0.10); backdrop-filter: blur(6px); }
      .c1tag b { color:#ffc857; font-weight:700; }`;
    document.head.insertAdjacentHTML("beforeend", `<style>${css}</style>`);
    let h = `<div id="c1panel">${opt.canvases || '<canvas id="cv" width="' + PW + '" height="' + PH + '"></canvas>'}${opt.inner || ""}</div>`;
    h += `<svg id="c1edge" viewBox="0 0 ${PW + 2} ${PH + 2}"><rect id="c1edgeR" x="0.5" y="0.5" width="${PW + 1}" height="${PH + 1}" rx="14.5" fill="none" stroke="#3a3936" stroke-width="1" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="1000"/>`
      + [[0, 0, 1, 1], [PW + 2, 0, -1, 1], [0, PH + 2, 1, -1], [PW + 2, PH + 2, -1, -1]].map(([x, y, sx, sy], i) => `<path id="c1tick${i}" d="M${x + sx * 1} ${y + sy * 30} L${x + sx * 1} ${y + sy * 1} L${x + sx * 30} ${y + sy * 1}" fill="none" stroke="#ffc857" stroke-width="2" opacity="0"/>`).join("") + `</svg>`;
    h += `<svg id="c1keys" viewBox="0 0 1920 1080">${K.piano({ id: "yk", x: KX, y: KY, w: KW, h: KH, n: NK })}</svg>`;
    [1994, 2000, 2005, 2010, 2015, 2020, 2026].forEach((y) => (h += `<div class="c1yl" id="c1y${y}" style="left:${KX + (y - T0 + 0.5) * kw}px">${y}</div>`));
    h += `<div id="c1ph"></div>`;
    st.insertAdjacentHTML("beforeend", h);
  }
  // o: { a: keyboard appear 0..1 (or fn(i)), yr: playhead year (float, may be < 1994), phA, phText, down: [years], lit: fn(i)->0..1, glow, panel: 0..1 }
  function clock(t, o) {
    const ka = o.a === undefined ? 1 : o.a;
    const kn = window.KEYNOTES && C1.shot ? window.KEYNOTES[C1.shot] : null, busy = K.pianoBusy(t, kn);
    K.pianoSet("yk", (i) => { const dn = (o.down || []).includes(T0 + i); return { a: typeof ka === "function" ? ka(i) : ka, press: dn && !busy, lit: (o.lit ? o.lit(i) : 0) + (dn && busy ? 0.22 : 0) }; });
    if (kn) K.pianoPlay("yk", t, kn, 48);
    $("ykcase").setAttribute("opacity", typeof ka === "function" ? ka(0) : ka);
    const yr = o.yr === undefined ? T0 : o.yr;
    const x = yr < T0 ? KX + kw * 0.5 : KX + (Math.min(yr, 2026) - T0 + 0.5) * kw;
    K.pianoGlow("yk", x, (o.glow || 0) * (busy ? 0.35 : 1));
    const ph = $("c1ph"); ph.style.left = x + "px"; ph.style.opacity = (o.phA || 0).toFixed(3);
    const txt = o.phText || (yr < T0 ? "BEFORE 1994" : String(Math.floor(yr + 1e-6)));
    if (ph.textContent !== txt) ph.textContent = txt;
    const la = typeof ka === "function" ? ka(16) : ka;
    document.querySelectorAll(".c1yl").forEach((e) => { const y = parseInt(e.id.slice(3)); e.style.opacity = la; e.style.color = (o.down || []).includes(y) ? "#ffc857" : ""; });
    const pa = o.panel === undefined ? 1 : o.panel;
    $("c1edgeR").setAttribute("stroke-dashoffset", (1000 * (1 - io(cl(pa)))).toFixed(1));
    for (let i = 0; i < 4; i++) $("c1tick" + i).setAttribute("opacity", (cl((pa - 0.6) / 0.4) * 0.9).toFixed(3));
    $("c1panel").style.opacity = cl(pa * 1.6).toFixed(3);
  }
  // ---- canvas helpers ----
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
  const sprites = {};
  function glow(col, r = 64) { const k = col + r; if (sprites[k]) return sprites[k]; const s = document.createElement("canvas"); s.width = s.height = r * 2; const g = s.getContext("2d"), gr = g.createRadialGradient(r, r, 0, r, r, r); gr.addColorStop(0, col); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, r * 2, r * 2); return (sprites[k] = s); }
  function dot(c, col, x, y, rad, a = 1) { c.globalAlpha = a; c.drawImage(glow(col), x - rad, y - rad, rad * 2, rad * 2); c.globalAlpha = 1; }
  // tileable value-noise texture (seeded) for paper, brick, wood, plastic
  function noiseTex(w, h, seed, scale, base, amp, tint) {
    const s = document.createElement("canvas"); s.width = w; s.height = h; const g = s.getContext("2d"), id = g.createImageData(w, h), R = rng(seed);
    const gw = Math.ceil(w / scale) + 1, gh = Math.ceil(h / scale) + 1, grid = new Float32Array(gw * gh).map(() => R());
    const sm = (v) => v * v * (3 - 2 * v);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const gx = x / scale, gy = y / scale, x0 = Math.floor(gx), y0 = Math.floor(gy), fx = sm(gx - x0), fy = sm(gy - y0);
      const v = mix(mix(grid[y0 * gw + x0], grid[y0 * gw + x0 + 1], fx), mix(grid[(y0 + 1) * gw + x0], grid[(y0 + 1) * gw + x0 + 1], fx), fy);
      const n = (v - 0.5) * amp + (R() - 0.5) * amp * 0.5, i = (y * w + x) * 4;
      id.data[i] = base[0] + n * tint[0]; id.data[i + 1] = base[1] + n * tint[1]; id.data[i + 2] = base[2] + n * tint[2]; id.data[i + 3] = 255;
    }
    g.putImageData(id, 0, 0); return s;
  }
  function spaced(c, txt, x, y, sp) { // letter-spaced text, left aligned
    let cx = x; for (const ch of txt) { c.fillText(ch, cx, y); cx += c.measureText(ch).width + sp; } return cx - x - sp;
  }
  function spacedW(c, txt, sp) { let w = 0; for (const ch of txt) w += c.measureText(ch).width + sp; return w - sp; }
  function spacedC(c, txt, x, y, sp) { const w = spacedW(c, txt, sp); const a = c.textAlign; c.textAlign = "left"; spaced(c, txt, x - w / 2, y, sp); c.textAlign = a; }
  // a vinyl record seen face on: label colour, label lines, spin angle
  function vinyl(c, x, y, r, ang, lab, o = {}) {
    c.save(); c.translate(x, y);
    const g = c.createRadialGradient(0, 0, r * 0.3, 0, 0, r); g.addColorStop(0, "#151515"); g.addColorStop(1, "#0a0a0a");
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, Math.PI * 2); c.fill();
    c.strokeStyle = "rgba(255,255,255,0.035)"; c.lineWidth = 1;
    for (let rr2 = r * 0.4; rr2 < r * 0.97; rr2 += 2.6) { c.beginPath(); c.arc(0, 0, rr2, 0, Math.PI * 2); c.stroke(); }
    c.rotate(ang);
    // sheen
    const sh = c.createConicGradient(0, 0, 0); sh.addColorStop(0, "rgba(255,255,255,0)"); sh.addColorStop(0.08, "rgba(255,255,255,0.10)"); sh.addColorStop(0.16, "rgba(255,255,255,0)"); sh.addColorStop(0.5, "rgba(255,255,255,0)"); sh.addColorStop(0.58, "rgba(255,255,255,0.08)"); sh.addColorStop(0.66, "rgba(255,255,255,0)"); sh.addColorStop(1, "rgba(255,255,255,0)");
    c.rotate(-ang); c.fillStyle = sh; c.beginPath(); c.arc(0, 0, r, 0, Math.PI * 2); c.arc(0, 0, r * 0.36, 0, Math.PI * 2, true); c.fill(); c.rotate(ang);
    c.fillStyle = lab.col; c.beginPath(); c.arc(0, 0, r * 0.34, 0, Math.PI * 2); c.fill();
    c.fillStyle = "rgba(0,0,0,0.12)"; c.beginPath(); c.arc(0, 0, r * 0.34, 0, Math.PI * 2); c.arc(0, 0, r * 0.31, 0, Math.PI * 2, true); c.fill();
    c.fillStyle = lab.ink || "#1a1714"; c.textAlign = "center";
    (lab.lines || []).forEach(([txt, sz, wgt, dy]) => { c.font = `${wgt} ${sz}px Poppins`; spacedC(c, txt, 0, dy * r * 0.34, sz * 0.08); });
    c.fillStyle = "#050505"; c.beginPath(); c.arc(0, 0, r * 0.025 + 3, 0, Math.PI * 2); c.fill();
    c.restore();
  }
  return { T0, NK, KX, KW, KY, KH, kw, PX, PY, PW, PH, cl, rng, setup, clock, rr, glow, dot, noiseTex, spaced, spacedW, spacedC, vinyl };
})();
