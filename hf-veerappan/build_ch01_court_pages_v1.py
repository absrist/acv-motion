"""Veerappan Chapter I, "Let's assume" v3: the court ruling that says 2 different things (PC, 2026-12-23). TEST STILLS, not approved.
2 typed sheets of the same ruling, page 4 and page 47; 1 readable line each, in our words with 2-3 quoted words (Madras High Court,
25 Feb 2026, points 2.2 and 43). The rest of the page is mixed-up words, out of focus. User: "court ruling itself contradicts,
which gives us more to say it out loud."
  python -I build_ch01_court_pages_v1.py      then snapshot or render ch01-court-pages/ (24 fps)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_news as N
OUT = os.path.join(HERE, "ch01-court-pages"); D = 11.0
PAGES = [("4", "Men with guns stop them<br>on the road, <hl>&ldquo;at gun point&rdquo;.</hl><br>They are made to sit."),
         ("47", "4 of the same men admitted<br>they <hl>&ldquo;were not abducted&rdquo;.</hl><br>They went along themselves.")]
PW, PH = 1240, 1560
CSS = f"""
.sheet {{ position: absolute; left: {(1920 - PW) // 2}px; top: -150px; width: {PW}px; height: {PH}px; transform-style: preserve-3d; will-change: transform, filter; }}
.sheet .pap {{ position: absolute; inset: 0; background: url("assets/media/news_paper.jpg") center/cover; box-shadow: 0 2px 3px rgba(0,0,0,.5), 0 30px 80px rgba(0,0,0,.8); filter: url(#torn); }}
.ty {{ position: absolute; font-family: "Special Elite"; color: {N.INK}; text-shadow: 0 0 1px rgba(30,27,23,.55); mix-blend-mode: multiply; }}
.top {{ left: 130px; top: 262px; font-size: 27px; letter-spacing: .10em; }}
.no {{ right: 130px; top: 240px; font-size: 58px; letter-spacing: .04em; }}
.rule {{ position: absolute; left: 130px; right: 130px; top: 316px; height: 2px; background: rgba(30,27,23,.6); }}
.body {{ left: 130px; width: {PW - 260}px; font-size: 25px; line-height: 45px; overflow: hidden; filter: blur(2.6px); opacity: .62; text-align: justify; }}
.main {{ left: 130px; width: {PW - 260}px; top: 566px; font-size: 57px; line-height: 88px; white-space: nowrap; }}
.main .hl {{ background-image: linear-gradient(100deg, rgba({N.AMBER},0) 0%, rgba({N.AMBER},.62) 2%, rgba({N.AMBER},.55) 98%, rgba({N.AMBER},0) 100%); background-repeat: no-repeat; background-size: 0% 82%; background-position: 0 45%; padding: 6px 8px 0; margin-left: -8px; }}
"""
N.acv_cards._copy_kit(OUT); media = os.path.join(OUT, "assets", "media")
for f, mk in (("news_paper.jpg", N.paper_texture), ("news_desk.jpg", N.desk_texture)):
    if not os.path.exists(os.path.join(media, f)): mk(os.path.join(media, f))
css = open(os.path.join(N.LOOK, "look_v1.css"), encoding="utf-8").read() + N.CSS + CSS
defs = open(os.path.join(N.LOOK, "look_v1_defs.svg"), encoding="utf-8").read()
sc, js = "", ""
for i, (no, tx) in enumerate(PAGES):
    w = N.unreadable(N.FILLER, 11 + i * 7); t = i * D
    sc += f'''<div id="s{i}" class="scene clip nscene" data-start="{t}" data-duration="{D}" data-track-index="1"><div class="ndesk" id="d{i}"></div><div class="nstage"><div class="sheet" id="p{i}"><div class="pap"></div>
<div class="ty top">THE HIGH COURT, 2026</div><div class="ty no">{no}</div><div class="rule"></div><div class="ty body" style="top:346px;height:180px">{w[:900]}</div><div class="ty main" id="m{i}">{N._hl(tx)}</div>
<div class="ty body" style="top:876px;height:600px">{w[900:4200]}</div><div class="nwarm"></div></div></div><div class="nlight"></div><div class="nvig"></div><div class="grain" id="g{i}"></div><div class="nblack" id="b{i}"></div></div>'''
    a, b = (("-1.8", "-1.0") if i == 0 else ("1.5", ".8"))
    js += f'''tl.fromTo("#p{i}", {{scale: 1.0, rotationZ: {a}, y: 0, force3D: true}}, {{scale: 1.09, rotationZ: {b}, y: -14, duration: {D}, ease: "sine.inOut"}}, {t});
  tl.fromTo("#d{i}", {{x: 0, scale: 1}}, {{x: -18, scale: 1.04, duration: {D}, ease: "sine.inOut"}}, {t}); tl.to("#m{i} .hl", {{backgroundSize: "100% 82%", duration: 1.1, ease: "power2.inOut"}}, {t + 3.2});
  tl.fromTo("#b{i}", {{opacity: 1}}, {{opacity: 0, duration: .5, ease: "power1.out"}}, {t}); tl.to("#b{i}", {{opacity: 1, duration: .4, ease: "power1.in"}}, {t + D - .4});
  for (let f = 0; f < {int(D * 24)}; f += 2) tl.set("#g{i}", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, {t} + f/24);\n  '''
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan CH01 court pages, test (build_ch01_court_pages_v1.py) --><style>{css}</style></head><body>{defs}
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{2 * D}" data-layout-allow-overlap>{sc}</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
  window.__timelines = window.__timelines || {{}}; let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647; const tl = gsap.timeline({{ paused: true }});
  {js}
  tl.set({{}}, {{}}, {2 * D}); window.__timelines["main"] = tl;
</script></body></html>'''); print("ok", 2 * D)
