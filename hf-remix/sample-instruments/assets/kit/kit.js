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
  }
  // standard boot: GSAP timeline of length dur, render on every seek
  function boot(dur, renderAt) {
    window.__timelines = window.__timelines || {};
    const tl = gsap.timeline({ paused: true }); tl.to({}, { duration: dur });
    window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
    const ready = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    ready.then(() => { renderAt(0); window.__timelines["main"] = tl; });
  }
  return { clamp, lin, io, out, outExpo, mix, $, fmt, bucket, bars, grain, boot };
})();
