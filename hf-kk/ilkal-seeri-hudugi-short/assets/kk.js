// Kannada Klub helpers for HyperFrames: seek-safe, no randomness, no timers.
(function () {
  // Seeded hash -> [-1, 1]
  window.kkHash = function (n, seed) {
    var x = Math.sin(n * 127.1 + (seed || 1) * 311.7) * 43758.5453;
    return (x - Math.floor(x)) * 2 - 1;
  };
  // One onUpdate dispatcher per timeline
  window.kkOnUpdate = function (tl, fn) {
    if (!tl.__kkFns) {
      tl.__kkFns = [];
      tl.eventCallback("onUpdate", function () {
        for (var i = 0; i < tl.__kkFns.length; i++) tl.__kkFns[i](tl.time());
      });
    }
    tl.__kkFns.push(fn);
  };
  // Hand-drawn boil: re-pose every `drop` frames (30 fps). Owns x/y/rotation of the targets.
  window.kkBoil = function (tl, sel, opts) {
    opts = opts || {};
    var amp = opts.amp || 1.4, rot = opts.rot || 0.6, drop = opts.drop || 3, seed = opts.seed || 1;
    var els = gsap.utils.toArray(sel);
    window.kkOnUpdate(tl, function (t) {
      var f = Math.floor((t * 30) / drop);
      els.forEach(function (el, i) {
        var s = seed + i * 17;
        gsap.set(el, { x: kkHash(f, s) * amp, y: kkHash(f + 7, s) * amp, rotation: kkHash(f + 13, s) * rot });
      });
    });
  };
  // Draw a stroke on: path/line/polyline/circle elements, staggered.
  window.kkDraw = function (tl, sel, at, dur, stagger) {
    var els = gsap.utils.toArray(sel);
    els.forEach(function (el, i) {
      var len = el.getTotalLength ? el.getTotalLength() : 400;
      gsap.set(el, { strokeDasharray: len + 1, strokeDashoffset: len + 1 });
      tl.to(el, { strokeDashoffset: 0, duration: dur, ease: "power1.inOut" }, at + i * (stagger || 0));
    });
  };
  // Lyric line: words rise in one by one across [at, at+span]
  window.kkWords = function (tl, sel, at, span, opts) {
    opts = opts || {};
    var els = gsap.utils.toArray(sel);
    var step = els.length > 1 ? span / els.length : 0;
    els.forEach(function (el, i) {
      tl.fromTo(el, { opacity: 0, y: opts.y || 18, filter: "blur(6px)" },
        { opacity: 1, y: 0, filter: "blur(0px)", duration: opts.dur || 0.45, ease: "power3.out" }, at + i * step);
    });
  };
})();
