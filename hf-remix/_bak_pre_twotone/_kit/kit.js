// Remix film kit: small helpers shared by every shot. Everything is drawn from time alone (hf-seek).
window.K = (function () {
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lin = (t, a, b) => clamp((t - a) / (b - a));            // 0..1 between a and b
  const io = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2); // ease in-out cubic
  const out = (u) => 1 - Math.pow(1 - u, 3);                     // ease out cubic
  const outExpo = (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
  const mix = (a, b, u) => a + (b - a) * u;
  const $ = (id) => document.getElementById(id);
  const fmt = (n) => Math.round(n).toLocaleString("en-US");
  // resample an array to n values (max of each bucket)
  function bucket(arr, n, a = 0, b = arr.length) {
    const out = []; const step = (b - a) / n;
    for (let i = 0; i < n; i++) { let m = 0; const s = Math.floor(a + i * step), e = Math.max(s + 1, Math.floor(a + (i + 1) * step)); for (let j = s; j < e; j++) m = Math.max(m, arr[j] || 0); out.push(m); }
    return out;
  }
  // mirrored bar waveform on a canvas context; colour per bar from fn(i, n)
  function bars(ctx, vals, x, yMid, w, hHalf, barW, colourFn, inner) {
    const n = vals.length, pitch = w / n;
    for (let i = 0; i < n; i++) {
      const h = Math.max(1, vals[i] * hHalf); ctx.fillStyle = colourFn(i, n);
      ctx.fillRect(x + i * pitch, yMid - h, barW, h * 2);
      if (inner) { const h2 = Math.max(0.5, inner[i] * hHalf); ctx.globalAlpha = 0.9; ctx.fillRect(x + i * pitch, yMid - h2, barW, h2 * 2); ctx.globalAlpha = 1; }
    }
  }
  function grain(frame) {
    const g = $("grain-tex"); if (!g) return;
    g.style.transform = `translate(${-((frame * 7919) % 256)}px, ${-((frame * 104729) % 256)}px)`;
    const r = $("root"); if (r && /retro/.test(r.className)) { const wx = Math.sin(frame * 1.7) * 0.6 + Math.sin(frame * 0.31) * 0.5, wy = Math.cos(frame * 1.3) * 0.5; r.style.transform = `translate(${wx.toFixed(2)}px, ${wy.toFixed(2)}px)`; } // gate weave
  }
  // standard boot: GSAP timeline of length dur, render on every seek
  function boot(dur, renderAt) {
    window.__timelines = window.__timelines || {};
    const tl = gsap.timeline({ paused: true }); tl.to({}, { duration: dur });
    window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
    const ready = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    ready.then(() => { renderAt(0); window.__timelines["main"] = tl; });
  }

  // ---- the film's instrument: a piano keyboard. One rule everywhere: keys are time, the yellow pressed key is "now".
  const PI = {};
  function piano(o) { // {id, x, y, w, h, n, case:true} -> SVG markup (put inside an <svg>)
    const { id, x, y, w, h, n } = o, kw = w / n, bh = h * 0.62, bw = kw * 0.58, r = Math.min(5, kw * 0.12);
    const tp = Math.max(8, h * 0.147), sp = Math.max(6, h * 0.06), felt = Math.max(3, h * 0.033);
    PI[id] = { x, y, w, h, n, kw, dy: Math.max(1.5, h * 0.013) };
    let s = `<defs>
      <linearGradient id="${id}wk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#d9d1c2"/><stop offset="0.12" stop-color="#efe8dc"/><stop offset="1" stop-color="#e2d9c9"/></linearGradient>
      <linearGradient id="${id}wkp" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#d9a23f"/><stop offset="0.15" stop-color="#ffd987"/><stop offset="1" stop-color="#f2b84a"/></linearGradient>
      <linearGradient id="${id}bk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#050506"/><stop offset="0.85" stop-color="#1d1d20"/><stop offset="1" stop-color="#2c2c30"/></linearGradient>
      <filter id="${id}sh"><feDropShadow dx="0" dy="${(h * 0.02).toFixed(1)}" stdDeviation="${(h * 0.02).toFixed(1)}" flood-color="#000" flood-opacity="0.6"/></filter>
      <filter id="${id}gl" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="${(Math.max(8, kw * 0.35)).toFixed(1)}"/></filter></defs>`;
    s += `<g id="${id}case">`;
    if (o.case !== false) s += `<rect x="${x - sp}" y="${y - tp}" width="${w + 2 * sp}" height="${h + tp + sp * 0.8}" rx="${Math.min(10, h * 0.04)}" fill="#141416" stroke="#232326"/><rect x="${x - 4}" y="${y - felt}" width="${w + 8}" height="${felt}" fill="#5a1c1c" opacity="0.85"/>`;
    s += `</g><ellipse id="${id}glow" cx="${x}" cy="${y + h * 0.6}" rx="${Math.max(30, kw * 2.3)}" ry="${h * 0.66}" fill="#ffc857" opacity="0" filter="url(#${id}gl)"/>`;
    for (let i = 0; i < n; i++) {
      const kx = x + i * kw;
      s += `<g id="${id}k${i}"><rect id="${id}kb${i}" x="${kx + 1}" y="${y}" width="${kw - 2}" height="${h}" rx="${r}" fill="url(#${id}wk)" filter="url(#${id}sh)"/>`
        + `<rect id="${id}ko${i}" x="${kx + 1}" y="${y}" width="${kw - 2}" height="${h}" rx="${r}" fill="#ffc857" opacity="0"/>`
        + `<rect x="${kx + 1}" y="${y + h - h * 0.047}" width="${kw - 2}" height="${h * 0.047}" rx="${r}" fill="rgba(0,0,0,0.08)"/></g>`;
    }
    for (let i = 0; i < n - 1; i++) {
      if ([2, 6].includes(i % 7)) continue;
      const bx = x + (i + 1) * kw - bw / 2;
      s += `<g id="${id}b${i}"><rect x="${bx}" y="${y}" width="${bw}" height="${bh}" rx="${r * 0.6}" fill="url(#${id}bk)" filter="url(#${id}sh)"/><rect x="${bx + bw * 0.1}" y="${y + bh - bh * 0.086}" width="${bw * 0.8}" height="${bh * 0.054}" rx="2" fill="#3a3a3f" opacity="0.6"/><rect id="${id}bo${i}" x="${bx}" y="${y}" width="${bw}" height="${bh}" rx="${r * 0.6}" fill="#e6b04e" opacity="0"/></g>`;
    }
    return s;
  }
  // st(i) -> {press: bool, lit: 0..1, a: 0..1 (appear)}
  function pianoSet(id, st) {
    const P = PI[id];
    for (let i = 0; i < P.n; i++) {
      const v = st(i), a = v.a === undefined ? 1 : v.a;
      $(id + "kb" + i).setAttribute("fill", v.press ? `url(#${id}wkp)` : `url(#${id}wk)`);
      $(id + "ko" + i).setAttribute("opacity", v.press ? 0 : (v.lit || 0).toFixed(3));
      const g = $(id + "k" + i); g.setAttribute("transform", `translate(0 ${((v.press ? P.dy : 0) + (1 - a) * P.h * 0.08).toFixed(2)})`); g.setAttribute("opacity", a.toFixed(3));
      if (i < P.n - 1) { const b = $(id + "b" + i); if (b) { const a2 = Math.min(a, (st(i + 1).a === undefined ? 1 : st(i + 1).a)); b.setAttribute("opacity", a2.toFixed(3)); b.setAttribute("transform", `translate(0 ${((1 - a2) * P.h * 0.08).toFixed(2)})`); } }
    }
  }
  // Key presses that make sound: notes [[t, dur, midi], ...]; key 0 = MIDI `base` (C). Call after pianoSet in the same frame.
  // A key goes down when its note starts, stays down while it sounds, comes up over 0.12 s. Black keys too.
  const WS = [0, 2, 4, 5, 7, 9, 11], BS = { 1: 0, 3: 1, 6: 3, 8: 4, 10: 5 };
  function pianoPlay(id, t, notes, base = 48) {
    const P = PI[id]; if (!P || !notes) return;
    for (let i = 0; i < P.n - 1; i++) { const o = $(id + "bo" + i); if (o) o.setAttribute("opacity", 0); }
    for (let q = 0; q < notes.length; q++) {
      const [t0, d0, m] = notes[q];
      // the key must come up before the same key is struck again, and every press shows for at least 3 frames
      let nx = Infinity; for (let r = 0; r < notes.length; r++) if (r !== q && notes[r][2] === m && notes[r][0] > t0 && notes[r][0] < nx) nx = notes[r][0];
      const d = Math.max(0.125, Math.min(d0, nx - t0 - 0.11));
      if (t < t0 || t > t0 + d + 0.06) continue;
      const amt = t < t0 + d ? 1 : 1 - (t - t0 - d) / 0.06, k = m - base, oc = Math.floor(k / 12), sm = ((k % 12) + 12) % 12;
      if (WS.includes(sm)) { const i = oc * 7 + WS.indexOf(sm); if (i < 0 || i >= P.n) continue;
        $(id + "ko" + i).setAttribute("opacity", (0.92 * amt).toFixed(3)); $(id + "k" + i).setAttribute("transform", `translate(0 ${(P.dy * amt).toFixed(2)})`); }
      else { const i = oc * 7 + BS[sm], b = $(id + "b" + i); if (!b) continue;
        $(id + "bo" + i).setAttribute("opacity", (0.95 * amt).toFixed(3)); b.setAttribute("transform", `translate(0 ${(P.dy * amt).toFixed(2)})`); }
    }
  }
  // true while a melody phrase (2+ notes, gaps under 0.8 s) is playing: held keys step aside so only sounding keys are yellow
  function pianoBusy(t, notes) {
    if (!notes || !notes.length) return false;
    const ns = notes.filter((n) => !n[3]).sort((x, y) => x[0] - y[0]); if (!ns.length) return false; let s0 = ns[0][0], e0 = ns[0][0] + ns[0][1], c = 1;
    for (let q = 1; q <= ns.length; q++) {
      const n = ns[q];
      if (n && n[0] - e0 < 0.8) { e0 = Math.max(e0, n[0] + n[1]); c++; continue; }
      if (c > 1 && t >= s0 - 0.05 && t <= e0 + 0.3) return true;
      if (n) { s0 = n[0]; e0 = n[0] + n[1]; c = 1; }
    }
    return false;
  }
  function pianoGlow(id, cx, o) { const g = $(id + "glow"); g.setAttribute("cx", cx); g.setAttribute("opacity", o.toFixed(3)); }
  const pianoX = (id, i) => PI[id].x + (i + 0.5) * PI[id].kw; // centre of key i
  return { piano, pianoSet, pianoPlay, pianoBusy, pianoGlow, pianoX, PI, clamp, lin, io, out, outExpo, mix, $, fmt, bucket, bars, grain, boot };
})();
