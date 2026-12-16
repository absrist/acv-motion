"""Apple-style captions for ACVIO reels (2026-12-16, user: "check how it looks on Apple phones/mac, try like that").

Look: an iOS 26 / macOS Tahoe Liquid Glass capsule (clear glass, very light tint, a slight liquid bend of what is
behind it, a bright specular rim that is strongest top-left and bottom-right) holding the line like Apple Music's
live lyrics: every word starts dim and fills to bright white, left to right, while it is spoken; spoken words stay
lit. No sliding highlight. Font: Inter (closest bundled face to SF Pro).

Use: import captions_apple; nk.glass_captions = lambda: captions_apple.html_for(nk.CFG, b, top=1160)
"""
import html, json, pathlib

W, H = 1080, 1920


def html_for(cfg, b, top=1160, size=44, light=()):
    """light: (start, end) spans of light backgrounds (paper cards): glass turns light, text dark, as on iOS."""
    b.WORDS[cfg["vo"]] = json.loads(pathlib.Path(cfg["words_json"]).read_text())[cfg["vo"]]
    groups = b.caption_groups(cfg)
    lines = []
    for gi, (ws, ends, start, endt) in enumerate(groups):
        spans = []
        for k, ((w, t, _), e) in enumerate(zip(ws, ends)):
            nxt = ws[k + 1][1] if k + 1 < len(ws) else e
            fill = max(0.12, min(0.55, nxt - t))
            spans.append(f'<span class="cw" data-t="{t:.2f}" data-f="{fill:.2f}">{html.escape(w)}</span>')
        mid = (start + endt) / 2
        cls = " onlight" if any(a <= mid < z for a, z in light) else ""
        lines.append(f'    <div id="cap-g{gi}" class="clip capgroup{cls}" data-start="{start}" data-duration="{round(endt - start, 2)}" data-track-index="0">'
                     f'<div class="lg"><div class="capline">{" ".join(spans)}</div></div></div>')
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capgroup {{ position: absolute; left: 120px; width: 768px; top: {top}px; height: 160px; display: flex; align-items: flex-start; justify-content: center; overflow: visible; }}
    .lg {{ position: relative; max-width: 768px; padding: 13px 28px 15px; border-radius: 999px; isolation: isolate;
      background: linear-gradient(180deg, rgba(255,255,255,0.13) 0%, rgba(255,255,255,0.04) 48%, rgba(255,255,255,0.08) 100%), rgba(16,18,22,0.16);
      backdrop-filter: url(#acv-lg) blur(9px) saturate(190%) brightness(1.04); -webkit-backdrop-filter: blur(9px) saturate(190%) brightness(1.04);
      box-shadow: 0 14px 40px rgba(0,0,0,0.30), 0 2px 6px rgba(0,0,0,0.18), inset 0 0 22px rgba(255,255,255,0.10); }}
    .lg::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1.6px; pointer-events: none;
      background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.28) 22%, rgba(255,255,255,0.06) 50%, rgba(255,255,255,0.22) 78%, rgba(255,255,255,0.75) 100%);
      -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; }}
    .lg::after {{ content: ""; position: absolute; left: 7%; right: 7%; top: 2px; height: 42%; border-radius: 999px; pointer-events: none;
      background: linear-gradient(180deg, rgba(255,255,255,0.22), rgba(255,255,255,0)); }}
    .capline {{ position: relative; z-index: 1; text-align: center; font-family: "Inter", sans-serif; font-weight: 700; font-size: {size}px; line-height: 1.32; letter-spacing: -0.012em;
      filter: drop-shadow(0 1px 2px rgba(0,0,0,0.28)); }}
    .cw {{ display: inline-block; padding: 0 5px; color: transparent; -webkit-background-clip: text; background-clip: text;
      background-image: linear-gradient(90deg, #ffffff 0%, #ffffff 46%, rgba(255,255,255,0.42) 54%, rgba(255,255,255,0.42) 100%);
      background-size: 220% 100%; background-position: 100% 0; }}
    .onlight .lg {{ background: linear-gradient(180deg, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0.30) 100%);
      box-shadow: 0 10px 30px rgba(60,40,20,0.16), 0 1px 4px rgba(60,40,20,0.12), inset 0 0 18px rgba(255,255,255,0.35); }}
    .onlight .lg::before {{ background: linear-gradient(135deg, rgba(255,255,255,1) 0%, rgba(255,255,255,0.5) 30%, rgba(120,100,80,0.18) 60%, rgba(255,255,255,0.9) 100%); }}
    .onlight .capline {{ filter: none; }}
    .onlight .cw {{ background-image: linear-gradient(90deg, #1d1d1f 0%, #1d1d1f 46%, rgba(29,29,31,0.34) 54%, rgba(29,29,31,0.34) 100%); }}
  </style>
  <svg width="0" height="0" style="position:absolute">
    <filter id="acv-lg" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.022" numOctaves="2" seed="7" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </svg>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(lines)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .capgroup").forEach((g) => {{
      const s = parseFloat(g.dataset.start), d = parseFloat(g.dataset.duration), end = s + d;
      if (s === 0) tl.set(g, {{ opacity: 1, y: 0, scale: 1 }}, 0);
      else tl.fromTo(g, {{ opacity: 0, y: 12, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.24, ease: "power3.out" }}, s);
      g.querySelectorAll(".cw").forEach((w) => {{
        const t = parseFloat(w.dataset.t), f = parseFloat(w.dataset.f);
        tl.fromTo(w, {{ backgroundPosition: "100% 0%" }}, {{ backgroundPosition: "0% 0%", duration: f, ease: "none" }}, Math.max(s, t - 0.03));
      }});
      tl.to(g, {{ opacity: 0, y: -6, duration: 0.14, ease: "power2.in" }}, end - 0.14);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
