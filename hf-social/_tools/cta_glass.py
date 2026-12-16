r"""Liquid Glass call-to-action button for ACVIO reels (user, 2026-12-17, Frame Rules 1.15).

Every reel is made twice from the same cut:
  kind="follow"     -> Instagram reel:  glass capsule "Follow"    -> tap -> "Following" + check
  kind="subscribe"  -> YouTube Short:   glass capsule "Subscribe" -> tap -> "Subscribed" + check, bell rings

Look: Apple iOS 26 Liquid Glass (same glass recipe as captions_apple.py, a little stronger), Inter, centred on x 540.
Motion: springs in out of a soft blur, a specular glint sweeps across, a glass fingertip taps it, the capsule fills
white with dark text (the iOS "on" state), the icon turns into a drawn check, then it rests and fades with the reel.

READY FILES (user 2026-12-17: "have that file rendered somewhere instead of generating everytime"):
    D:\ACViO\Assets\_Channel Assets\CTA\ACVIO_CTA_{follow,subscribe}_glass_v1.webm  (VP9 with alpha, for HyperFrames)
    D:\ACViO\Assets\_Channel Assets\CTA\ACVIO_CTA_{follow,subscribe}_glass_v1.mov   (ProRes 4444 with alpha, for Premiere)
    1080x1920, 6.1 s, 24 fps, button centred x 540, y 884-1002, tap at 1.7 s.
Normal use from a builder (just drops the ready file in):
    import cta_glass
    cta_glass.inject_ready(project_dir, kind="subscribe", start=<end card start + 2.1>)
Rebuild the ready files only when the button itself changes: ready_project(...) then render --format webm / mov.
inject(...) = the live version (real backdrop blur), kept for special cases.
"""
import pathlib, re

W, H = 1080, 1920
PILL_W, PILL_H = 470, 118

ICONS = {
    # 40 px stroked glyphs, white, round caps (SF Symbols feel)
    "subscribe": '<path d="M20 5.5c-5.3 0-9 4-9 9.2v6.3l-3 4.3h24l-3-4.3v-6.3c0-5.2-3.7-9.2-9-9.2z"/><path d="M16.2 29.5a3.9 3.9 0 0 0 7.6 0"/>',
    "follow": '<circle cx="16" cy="13" r="6.2"/><path d="M5 32c.8-6.2 5.2-9.6 11-9.6s10.2 3.4 11 9.6"/><path d="M31 11v10M26 16h10"/>',
}
WORDS = {"subscribe": ("Subscribe", "Subscribed"), "follow": ("Follow", "Following")}


def html_for(kind, dur, top=884, tap=1.7, baked=False):
    """baked=True: for the ready transparent files (no live backdrop to blur), so the glass gets a denser tint of its own."""
    a, b = WORDS[kind]
    icon = ICONS[kind]
    left = (W - PILL_W) // 2
    glint = round(PILL_W * 1.6)
    pill_bg = ("linear-gradient(180deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.07) 50%, rgba(255,255,255,0.13) 100%), rgba(22,24,28,0.58)"
               if baked else
               "linear-gradient(180deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.06) 50%, rgba(255,255,255,0.12) 100%), rgba(18,20,24,0.22)")
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #cta-wrap {{ position: absolute; left: {left}px; top: {top}px; width: {PILL_W}px; height: {PILL_H}px; }}
    #cta-pill {{ position: absolute; inset: 0; border-radius: 999px; isolation: isolate; overflow: hidden;
      background: {pill_bg};
      backdrop-filter: url(#cta-lg) blur(14px) saturate(200%) brightness(1.06); -webkit-backdrop-filter: blur(14px) saturate(200%) brightness(1.06);
      box-shadow: 0 22px 60px rgba(0,0,0,0.45), 0 3px 10px rgba(0,0,0,0.25), inset 0 0 26px rgba(255,255,255,0.12); }}
    #cta-rim {{ position: absolute; inset: 0; border-radius: 999px; padding: 2px; pointer-events: none; z-index: 5;
      background: linear-gradient(135deg, rgba(255,255,255,1) 0%, rgba(255,255,255,0.30) 24%, rgba(255,255,255,0.05) 50%, rgba(255,255,255,0.25) 76%, rgba(255,255,255,0.85) 100%);
      -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; }}
    #cta-sheen {{ position: absolute; left: 8%; right: 8%; top: 3px; height: 44%; border-radius: 999px; z-index: 2;
      background: linear-gradient(180deg, rgba(255,255,255,0.26), rgba(255,255,255,0)); }}
    #cta-glint {{ position: absolute; top: -20%; height: 140%; width: 34%; left: -40%; z-index: 3; }}
    #cta-glint .gl {{ position: absolute; inset: 0; transform: skewX(-18deg);
      background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.38) 50%, rgba(255,255,255,0) 100%); }}
    #cta-fill {{ position: absolute; inset: 0; border-radius: 999px; z-index: 1; opacity: 0;
      background: linear-gradient(180deg, #ffffff 0%, #f1f1f4 100%); }}
    .row {{ position: absolute; inset: 0; z-index: 4; display: flex; align-items: center; justify-content: center; gap: 20px; }}
    .disc {{ width: 76px; height: 76px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex: none; }}
    #cta-row-a .disc {{ background: rgba(255,255,255,0.16); box-shadow: inset 0 1px 0 rgba(255,255,255,0.45), inset 0 -1px 0 rgba(255,255,255,0.08); }}
    #cta-row-b .disc {{ background: #1d1d1f; }}
    .disc svg {{ width: 48px; height: 48px; fill: none; stroke-width: 2.8; stroke-linecap: round; stroke-linejoin: round; overflow: visible; }}
    #cta-row-a svg {{ stroke: #ffffff; }}
    #cta-row-b svg {{ stroke: #ffffff; }}
    .word {{ font-family: "Inter", sans-serif; font-weight: 650; font-size: 46px; letter-spacing: -0.02em; line-height: 1; white-space: nowrap; }}
    #cta-row-a .word {{ color: #ffffff; filter: drop-shadow(0 1px 2px rgba(0,0,0,0.30)); }}
    #cta-row-b .word {{ color: #1d1d1f; }}
    #cta-row-b {{ opacity: 0; }}
    #cta-tap {{ position: absolute; width: 112px; height: 112px; border-radius: 50%; left: {left + PILL_W - 150}px; top: {top + PILL_H // 2 - 56}px; opacity: 0;
      background: radial-gradient(circle, rgba(255,255,255,0.30) 0%, rgba(255,255,255,0.10) 62%, rgba(255,255,255,0) 72%);
      box-shadow: inset 0 0 0 2px rgba(255,255,255,0.55); }}
    #cta-check {{ stroke-dasharray: 30; stroke-dashoffset: 30; }}
  </style>
  <svg width="0" height="0" style="position:absolute">
    <filter id="cta-lg" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.02" numOctaves="2" seed="11" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="26" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </svg>
  <div id="root" data-composition-id="cta" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    <div id="cta-wrap">
      <div id="cta-pill">
        <div id="cta-fill"></div>
        <div id="cta-sheen"></div>
        <div id="cta-glint"><div class="gl"></div></div>
        <div id="cta-row-a" class="row"><div class="disc"><svg id="cta-icon" viewBox="0 0 40 40">{icon}</svg></div><div class="word">{a}</div></div>
        <div id="cta-row-b" class="row"><div class="disc"><svg viewBox="0 0 40 40"><path id="cta-check" d="M10.5 20.5l6.5 6.5 13-14"/></svg></div><div class="word">{b}</div></div>
      </div>
      <div id="cta-rim"></div>
    </div>
    <div id="cta-tap"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const T = {tap};
    // in: out of a soft blur, a gentle spring
    tl.fromTo("#cta-wrap", {{ opacity: 0, scale: 0.82, y: 18, filter: "blur(14px)" }},
      {{ opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.7, ease: "back.out(1.5)" }}, 0);
    // a specular glint crosses the glass
    tl.set("#cta-glint", {{ x: 0, opacity: 1 }}, 0);
    tl.to("#cta-glint", {{ x: {glint}, duration: 0.9, ease: "power2.inOut" }}, 0.55);
    // fingertip tap
    tl.fromTo("#cta-tap", {{ opacity: 0, scale: 1.35 }}, {{ opacity: 1, scale: 1, duration: 0.24, ease: "power2.out" }}, T - 0.3);
    tl.to("#cta-wrap", {{ scale: 0.95, duration: 0.12, ease: "power2.out" }}, T - 0.04);
    tl.to("#cta-tap", {{ scale: 0.82, duration: 0.12, ease: "power2.out" }}, T - 0.04);
    tl.to("#cta-wrap", {{ scale: 1, duration: 0.5, ease: "back.out(2.2)" }}, T + 0.08);
    tl.to("#cta-tap", {{ opacity: 0, scale: 1.5, duration: 0.45, ease: "power2.out" }}, T + 0.08);
    // on state: white fill, dark word, drawn check
    tl.to("#cta-fill", {{ opacity: 1, duration: 0.22, ease: "power1.out" }}, T);
    tl.to("#cta-row-a", {{ opacity: 0, duration: 0.14, ease: "power1.out" }}, T);
    tl.fromTo("#cta-row-b", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.26, ease: "power2.out" }}, T + 0.06);
    tl.to("#cta-check", {{ strokeDashoffset: 0, duration: 0.32, ease: "power2.out" }}, T + 0.16);
    tl.set("#cta-glint", {{ x: 0, opacity: 0.6 }}, T + 0.49);
    tl.to("#cta-glint", {{ x: {glint}, duration: 0.7, ease: "power2.inOut" }}, T + 0.5);
    // rest, then ease out with the reel
    tl.to("#cta-wrap", {{ opacity: 0, y: -8, duration: 0.35, ease: "power2.in" }}, {dur} - 0.4);
    window.__timelines["cta"] = tl;
  </script>
</template>
"""


def inject(project_dir, kind, start, dur, top=884, tap=1.7):
    p = pathlib.Path(project_dir)
    (p / "compositions" / "cta.html").write_text(html_for(kind, dur, top, tap), encoding="utf-8")
    idx = p / "index.html"
    s = idx.read_text(encoding="utf-8")
    s = re.sub(r'\n\s*<!-- CTA: glass[^\n]*\n\s*<div id="cta"[^\n]*</div>', "", s)
    host = (f'\n      <!-- CTA: glass {kind} button -->\n'
            f'      <div id="cta" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="{start}" '
            f'data-duration="{dur}" data-track-index="4" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index: 46"></div>')
    marker = '\n      <!-- Captions'
    assert marker in s, "captions host not found"
    s = s.replace(marker, host + "\n" + marker, 1)
    idx.write_text(s, encoding="utf-8")


READY_DIR = r"D:/ACViO/Assets/_Channel Assets/CTA"


def ready_project(proj_dir, kind, dur=6.1, top=884, tap=1.7):
    """A bare 1080x1920 transparent project holding only the button, for rendering the ready files."""
    p = pathlib.Path(proj_dir); (p / "compositions").mkdir(parents=True, exist_ok=True)
    (p / "compositions" / "cta.html").write_text(html_for(kind, dur, top, tap, baked=True), encoding="utf-8")
    (p / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style> * {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: transparent; }} #main {{ position: relative; width: 100%; height: 100%; background: transparent; }} </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}">
      <div id="cta" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="0" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
    </div>
    <script> const tl = gsap.timeline({{ paused: true }}); tl.to({{}}, {{ duration: {dur} }}, 0); window.__timelines["main"] = tl; </script>
  </body>
</html>
""", encoding="utf-8")


def inject_ready(project_dir, kind, start, version="v1"):
    """Drop the READY rendered button (transparent VP9 WebM from READY_DIR) into a reel project: no rebuilding.
    Button sits at x 540, y 884-1002 (pill 470x118), 6.1 s long, tap at 1.7 s. Shift it with a CSS top on the video if needed."""
    import shutil
    p = pathlib.Path(project_dir)
    name = f"ACVIO_CTA_{kind}_glass_{version}.webm"
    (p / "assets" / "media").mkdir(parents=True, exist_ok=True)
    shutil.copy2(pathlib.Path(READY_DIR) / name, p / "assets" / "media" / name)
    idx = p / "index.html"; s = idx.read_text(encoding="utf-8")
    s = re.sub(r'\n\s*<!-- CTA: (glass|ready)[^\n]*\n\s*<(div|video) id="cta"[^\n]*</(div|video)>', "", s)
    host = (f'\n      <!-- CTA: ready {kind} button ({name}) -->\n'
            f'      <video id="cta" class="clip" src="assets/media/{name}" muted playsinline data-start="{start}" data-duration="6.1" '
            f'data-track-index="4" style="position:absolute; left:0; top:0; width:{W}px; height:{H}px; z-index:46"></video>')
    marker = '\n      <!-- Captions'
    assert marker in s, "captions host not found"
    s = s.replace(marker, host + "\n" + marker, 1)
    idx.write_text(s, encoding="utf-8")
