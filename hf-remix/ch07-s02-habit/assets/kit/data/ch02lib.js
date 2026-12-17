/* Chapter 2 "The remake machine" (built on the PC, 2026-12-17). Uses C1 (ch01lib.js) for the year keyboard + panel.
   Only CH02 shots load this file. Everything is drawn from time alone. */
window.C2 = (() => {
  const { $, lin, io, out, mix } = K;
  const TAU = Math.PI * 2;
  const tex = {};
  function T(c, name) { // cached patterns
    if (tex[name]) return tex[name];
    const def = {
      desk: [512, 512, 23, 80, [26, 22, 20], 10, [1, 0.9, 0.8]],
      paper: [256, 256, 29, 3, [236, 229, 214], 14, [1, 1, 0.95]],
      oldpaper: [256, 256, 41, 5, [214, 196, 160], 26, [1, 0.92, 0.75]],
      wall: [512, 512, 57, 22, [52, 46, 42], 22, [1, 0.95, 0.9]],
      card: [256, 256, 61, 4, [22, 22, 24], 8, [1, 1, 1]],
    }[name];
    return (tex[name] = c.createPattern(C1.noiseTex(...def), "repeat"));
  }
  // fade a set of tags: [[id, t0, t1], ...]
  function tags(t, list) { for (const [id, a, b] of list) { const e = $(id); if (e) e.style.opacity = (out(lin(t, a, a + 0.45)) * (1 - lin(t, b - 0.4, b))).toFixed(3); } }
  // a number that rolls like a counter: each digit column scrolls into place
  function counter(c, x, y, val, sz, col, align = "center", wgt = 800) {
    const s = Math.round(val).toLocaleString("en-US");
    c.font = `${wgt} ${sz}px Poppins`; c.fillStyle = col;
    const w = c.measureText(s).width; let cx = align === "center" ? x - w / 2 : align === "right" ? x - w : x;
    const a = c.textAlign; c.textAlign = "left";
    for (const ch of s) { c.fillText(ch, cx, y); cx += c.measureText(ch).width; }
    c.textAlign = a; return w;
  }
  function shadow(c, x, y, w, h, blur = 18, a = 0.55) { c.fillStyle = `rgba(0,0,0,${a})`; c.filter = `blur(${blur}px)`; c.fillRect(x + blur * 0.5, y + blur, w, h); c.filter = "none"; }
  // soft cone of light from (x, y) downwards
  function beam(c, x, y, ang, len, spread, col, a) {
    c.save(); c.translate(x, y); c.rotate(ang); c.globalAlpha = a;
    const g = c.createLinearGradient(0, 0, 0, len); g.addColorStop(0, col); g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g; c.beginPath(); c.moveTo(-6, 0); c.lineTo(6, 0); c.lineTo(spread, len); c.lineTo(-spread, len); c.closePath(); c.fill(); c.restore(); c.globalAlpha = 1;
  }
  // centred letter-spaced label
  function label(c, txt, x, y, sz, col, sp = 4, wgt = 600) { c.font = `${wgt} ${sz}px Poppins`; c.fillStyle = col; C1.spacedC(c, txt, x, y, sp); }
  return { TAU, T, tags, counter, shadow, beam, label };
})();
