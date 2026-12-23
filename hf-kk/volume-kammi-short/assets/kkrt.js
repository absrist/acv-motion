// Kannada Klub lyric-video runtime for HyperFrames.
// Everything is a pure function of timeline time: no randomness, no timers.
(function () {
  function num(el, k, d) { var v = el.getAttribute("data-" + k); return v === null || v === "" ? d : +v; }
  window.kkHash = function (n, seed) {
    var x = Math.sin(n * 127.1 + (seed || 1) * 311.7) * 43758.5453;
    return (x - Math.floor(x)) * 2 - 1;
  };
  window.kkOnUpdate = function (tl, fn) {
    if (!tl.__kkFns) {
      tl.__kkFns = [];
      tl.eventCallback("onUpdate", function () { for (var i = 0; i < tl.__kkFns.length; i++) tl.__kkFns[i](tl.time()); });
    }
    tl.__kkFns.push(fn);
  };
  function len(el) { try { var l = el.getTotalLength(); return l > 0 ? l : 300; } catch (e) { return 300; } }
  window.kkDraw = function (tl, els, at, dur, stagger) {
    gsap.utils.toArray(els).forEach(function (el, i) {
      var l = len(el) + 2;
      tl.fromTo(el, { strokeDasharray: l, strokeDashoffset: l }, { strokeDashoffset: 0, duration: dur, ease: "power1.inOut", immediateRender: true }, at + i * (stagger || 0));
    });
  };

  // Shrink a lyric line that is wider than its box (after fonts load too).
  function fitLines() {
    document.querySelectorAll(".ly .in").forEach(function (el) {
      var max = +el.parentNode.getAttribute("data-maxw") || 1500;
      el.style.fontSize = "";
      var w = el.scrollWidth;
      if (w > max) el.style.fontSize = (parseFloat(getComputedStyle(el).fontSize) * max / w) + "px";
    });
  }
  window.kkFit = fitLines;

  window.kkBuild = function (tl) {
    fitLines();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitLines);

    // Photos: slow push-in, crossfade in.
    document.querySelectorAll(".photo").forEach(function (p) {
      var s = num(p, "start", 0), d = num(p, "duration", 1), img = p.querySelector("img");
      tl.fromTo(img, { scale: num(p, "z0", 1) }, { scale: num(p, "z1", 1.045), duration: d, ease: "none" }, s);
      var fi = num(p, "fadein", 0);
      if (fi > 0) tl.fromTo(p.querySelector(".pin"), { opacity: 0 }, { opacity: 1, duration: fi, ease: "power1.inOut", immediateRender: false }, s);
    });

    // Lyrics: words rise in (or ink writes on), whole line drifts out.
    document.querySelectorAll(".ly").forEach(function (L) {
      var s = num(L, "start", 0), d = num(L, "duration", 1), span = num(L, "span", 1.2);
      var inner = L.querySelector(".in");
      if (L.getAttribute("data-mode") === "ink") {
        tl.fromTo(inner, { clipPath: "inset(-40% 100% -40% 0%)" }, { clipPath: "inset(-40% 0% -40% 0%)", duration: span, ease: "power1.inOut" }, s);
      } else {
        var ws = inner.querySelectorAll(".w"), step = ws.length > 1 ? span / ws.length : 0;
        ws.forEach(function (w, i) {
          tl.fromTo(w, { opacity: 0, y: 24, filter: "blur(7px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power3.out" }, s + i * step);
        });
      }
      tl.fromTo(inner, { opacity: 1, y: 0 }, { opacity: 0, y: -16, duration: 0.42, ease: "power2.in", immediateRender: false }, s + d - 0.45);
      (L.getAttribute("data-pop") || "").split(",").filter(Boolean).forEach(function (p) {
        var a = p.split(":"), w = inner.querySelectorAll(".w")[+a[0]];
        if (w) tl.fromTo(w, { scale: 1 }, { scale: 1.2, duration: 0.11, yoyo: true, repeat: 1, ease: "power2.out", transformOrigin: "50% 80%", immediateRender: false }, +a[1]);
      });
    });

    // Doodles: strokes draw on, fills pop, then motion; fade out at the end.
    document.querySelectorAll(".doodle").forEach(function (g) {
      var s = num(g, "start", 0), d = num(g, "duration", 2), dd = num(g, "draw", 0.8);
      var org = "0 0";
      var strokes = g.querySelectorAll(".d");
      kkDraw(tl, strokes, s + 0.05, dd, strokes.length > 1 ? num(g, "stagger", Math.min(0.15, dd / strokes.length)) : 0);
      var fills = g.querySelectorAll(".f");
      if (fills.length) tl.fromTo(fills, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out", stagger: num(g, "fstagger", 0.06) }, s + num(g, "fat", 0.15));
      var a = g.querySelector(".anim"), t = g.getAttribute("data-anim");
      if (t === "drift") tl.fromTo(a, { x: 0, y: 0 }, { x: num(g, "dx", 0), y: num(g, "dy", 0), duration: d, ease: "none" }, s);
      if (t === "move") tl.fromTo(a, { x: 0, y: 0 }, { x: num(g, "dx", 0), y: num(g, "dy", 0), duration: num(g, "mdur", 1.5), ease: "power2.inOut", immediateRender: false }, s + num(g, "mat", 0.5));
      if (t === "peep") tl.fromTo(a, { y: 46, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "back.out(2)" }, s);
      if (t === "fall") tl.fromTo(a, { y: num(g, "dy", -300) }, { y: 0, duration: num(g, "mdur", 0.7), ease: "power2.in" }, s);
      var pul = g.querySelector(".pulse");
      (g.getAttribute("data-pulse") || "").split(",").filter(Boolean).forEach(function (p) {
        tl.fromTo(pul, { scale: 1 }, { scale: num(g, "pscale", 1.25), duration: 0.1, yoyo: true, repeat: 1, ease: "power2.out", svgOrigin: org, immediateRender: false }, +p);
      });
      g.querySelectorAll(".spinner").forEach(function (sp) {
        tl.fromTo(sp, { rotation: 0 }, { rotation: num(sp, "deg", 360), duration: d, ease: "none", svgOrigin: org }, s);
      });
      g.querySelectorAll(".mover").forEach(function (m) {
        tl.fromTo(m, { x: 0, y: 0 }, { x: num(m, "mx", 0), y: num(m, "my", 0), duration: num(m, "mdur", d * 0.7), ease: "power1.inOut" }, s + num(m, "mat", 0));
      });
      g.querySelectorAll(".piece").forEach(function (pc, i) {
        tl.fromTo(pc, { x: 0, y: 0, rotation: 0 }, { x: num(pc, "x", 0), y: num(pc, "y", 0), rotation: num(pc, "r", 0), duration: num(g, "bdur", 1.6), ease: "power3.out", transformOrigin: "50% 50%" }, s + 0.05);
      });
      tl.fromTo(g.querySelector(".fade"), { opacity: 1 }, { opacity: 0, duration: 0.4, immediateRender: false }, s + d - 0.42);
    });
    kkBoilAll(tl);

    // Cards (title / weave / notebook): their own child timelines via data.
    document.querySelectorAll(".card").forEach(function (c) {
      var s = num(c, "start", 0), d = num(c, "duration", 3);
      var t = c.querySelector(".ctitle");
      if (t) tl.fromTo(t, { clipPath: "inset(-40% 100% -40% 0%)" }, { clipPath: "inset(-40% 0% -40% 0%)", duration: num(c, "write", 2.2), ease: "power1.inOut" }, s + num(c, "tat", 0.6));
      var sub = c.querySelector(".csub");
      if (sub) tl.fromTo(sub, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.8 }, s + num(c, "tat", 0.6) + 1.6);
      var bg = c.querySelector(".cbg");
      if (bg && c.getAttribute("data-fadein")) tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: num(c, "fadein", 1) }, s);
      var halves = c.querySelectorAll(".half");
      if (halves.length === 2) {
        var o = num(c, "open", -1), cl = num(c, "close", -1);
        if (o >= 0) { tl.fromTo(halves[0], { xPercent: 0 }, { xPercent: -101, duration: 1.4, ease: "power3.inOut", immediateRender: false }, o); tl.fromTo(halves[1], { xPercent: 0 }, { xPercent: 101, duration: 1.4, ease: "power3.inOut", immediateRender: false }, o); }
        if (cl >= 0) { tl.fromTo(halves[0], { xPercent: -101 }, { xPercent: 0, duration: 1.4, ease: "power3.inOut", immediateRender: false }, cl); tl.fromTo(halves[1], { xPercent: 101 }, { xPercent: 0, duration: 1.4, ease: "power3.inOut", immediateRender: false }, cl); }
        if (t && o >= 0) tl.to(t.parentNode, { opacity: 0, duration: 0.5 }, o - 0.3);
      }
      if (c.getAttribute("data-fadeout")) tl.fromTo(c.querySelector(".cwrap") || c.firstElementChild, { opacity: 1 }, { opacity: 0, duration: num(c, "fadeout", 1), immediateRender: false }, s + d - num(c, "fadeout", 1));
    });

    // Border band pulses on strong beats.
    var band = document.getElementById("bandglow");
    if (band) (band.getAttribute("data-beats") || "").split(",").filter(Boolean).forEach(function (b) {
      tl.fromTo(band, { opacity: 0.0 }, { opacity: 0.9, duration: 0.06, yoyo: true, repeat: 1, ease: "power1.out", immediateRender: false }, +b);
    });

    // Party light: a coloured wash that breathes on strong beats.
    var glow = document.getElementById("beatglow");
    if (glow) (glow.getAttribute("data-beats") || "").split(",").filter(Boolean).forEach(function (b) {
      tl.fromTo(glow, { opacity: 0 }, { opacity: num(glow, "peak", 0.5), duration: 0.07, ease: "power1.out", immediateRender: false }, +b);
      tl.to(glow, { opacity: 0, duration: 0.3, ease: "power2.out" }, +b + 0.08);
    });

    // Particles: dust motes / rain / petals, positions computed from time.
    document.querySelectorAll(".particles").forEach(function (parts) {
      var kind = parts.getAttribute("data-kind"), ns = "http://www.w3.org/2000/svg";
      var spans = (parts.getAttribute("data-on") || "0:99999").split(",").map(function (x) { return x.split(":").map(Number); });
      var on = function (t) { for (var i = 0; i < spans.length; i++) if (t >= spans[i][0] && t < spans[i][1]) return true; return false; };
      var N = +parts.getAttribute("data-n") || 40, items = [];
      for (var i = 0; i < N; i++) {
        var e;
        if (kind === "rain") { e = document.createElementNS(ns, "line"); e.setAttribute("x1", 0); e.setAttribute("y1", 0); e.setAttribute("x2", -7); e.setAttribute("y2", 44); e.setAttribute("stroke", "rgba(235,245,255,.5)"); e.setAttribute("stroke-width", "2"); }
        else if (kind === "petals") { e = document.createElementNS(ns, "ellipse"); e.setAttribute("rx", 9); e.setAttribute("ry", 6); e.setAttribute("fill", "#ffd23f"); }
        else if (kind === "confetti") { var cc = ["#ff4fa3", "#ffc94d", "#fff1e6", "#ff3b52"]; e = document.createElementNS(ns, "rect"); e.setAttribute("x", -6); e.setAttribute("y", -3.5); e.setAttribute("width", 12); e.setAttribute("height", 7); e.setAttribute("fill", cc[i % 4]); }
        else { e = document.createElementNS(ns, "circle"); e.setAttribute("r", 1.6 + 2.2 * (kkHash(i, 21) * 0.5 + 0.5)); e.setAttribute("fill", "rgba(255,214,140,.75)"); }
        parts.appendChild(e); items.push(e);
      }
      kkOnUpdate(tl, function (t) {
        var vis = on(t);
        parts.style.opacity = vis ? 1 : 0;
        if (!vis) return;
        items.forEach(function (e, i) {
          var h1 = kkHash(i, 3) * 0.5 + 0.5, h2 = kkHash(i, 4) * 0.5 + 0.5, h3 = kkHash(i, 5);
          var x, y, r = 0, o = 1;
          if (kind === "rain") { var sp = 1500 + 500 * h2; y = ((h1 * 1200 + sp * t) % 1200) - 60; x = h2 * 2100 - 90 - y * 0.16; }
          else if (kind === "petals") { var sp2 = 70 + 60 * h2; y = ((h1 * 1250 + sp2 * t) % 1250) - 80; x = h2 * 1920 + 60 * Math.sin(t * 0.8 + i); r = (t * 60 * h3) % 360; }
          else if (kind === "confetti") { var sp3 = 90 + 90 * h2; y = ((h1 * 1250 + sp3 * t) % 1250) - 80; x = h2 * 1920 + 46 * Math.sin(t * 1.3 + i * 2.1); r = (t * 150 * h3 + i * 47) % 360; }
          else { x = (h1 * 1920 + 18 * t * h3 + 30 * Math.sin(t * 0.3 + i)) % 1920; y = (h2 * 1080 - 10 * t * (0.5 + h2) + 2160) % 1080; o = 0.35 + 0.65 * Math.abs(Math.sin(t * 0.7 + i * 1.7)); }
          e.setAttribute("transform", "translate(" + x.toFixed(1) + " " + y.toFixed(1) + ") rotate(" + r.toFixed(0) + ")");
          if (kind === "dust") e.setAttribute("opacity", o.toFixed(2));
        });
      });
    });

    // Final fade to black.
    var end = document.getElementById("endfade");
    if (end) tl.fromTo(end, { opacity: 0 }, { opacity: 1, duration: num(end, "fd", 2.5), ease: "power1.in", immediateRender: false }, num(end, "fat", 0));
  };

  // Hand-drawn boil on every .boil group (pose changes every 3 frames).
  function kkBoilAll(tl) {
    var els = gsap.utils.toArray(".boil");
    els.forEach(function (el) { var g = el.closest(".doodle"); el.__o = "0 0"; });
    kkOnUpdate(tl, function (t) {
      var f = Math.floor(t * 10);
      els.forEach(function (el, i) {
        var s = 3 + i * 17;
        gsap.set(el, { x: kkHash(f, s) * 1.3, y: kkHash(f + 7, s) * 1.3, rotation: kkHash(f + 13, s) * 0.5, svgOrigin: el.__o });
      });
    });
  }
})();
