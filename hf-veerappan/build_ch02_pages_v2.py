"""Chapter II, script v6 (25 Dec): only the 2 sheets that change because line 3 (Tamil) is read out now. Everything else: build_ch02_pages_v1.py.
Veerappan Chapter II "The Hut", the pages (PC, 2026-12-23): S02, S06b, S09, S09c = newspaper facts (kit acv_news),
S06, S06 again, S11 = 1 typed sheet with the 10 demands. Texts: script v2; the 10 lines are the Supreme Court's list (7 Nov 2000),
shortened by us, line 6 in the court's own words. Our own words on old paper: no masthead, no real paper's look, no source line.
"Rs" on the typed sheet: a typewriter of that time has no rupee sign (and our typewriter fonts don't either).
  python -I build_ch02_pages_v1.py      then render each folder in ch02-pages/ (24 fps; every page has 1 s spare at both ends)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_news as N; sys.path.insert(0, HERE); import torn_strip_v1
OUT = os.path.join(HERE, "ch02-pages")
CSS = "<style>.ntext { font-size: 60px; line-height: 1.30; top: 520px; transform: translateY(-50%); }</style>\n"
# ---------------------------------------------------------------- the typed sheet
LINES = ["Water from the Cauvery.", "Compensation for the Tamil victims of the 1991 riots.", "Tamil as a language of administration in Karnataka.", "Unveil the Thiruvalluvar statue in Bengaluru.",
         "Vacate the stay on the Sadashiva Commission.", "Innocent persons languishing in Karnataka<br>Jails should be released.", "Compensation for the families of 9 Dalits killed.",
         "Rs 15 a kilo for green tea leaves.", "Release 5 prisoners in Tamil Nadu.", "Rs 150 a day for estate workers."]
PW, PH, Y0, DY = 1180, 1500, 306, 96
YL = lambda i: Y0 + i * DY + (50 if i > 5 else 0)               # line 6 takes 2 lines
SHEET_CSS = f"""
.sheet {{ position: absolute; left: {(1920 - PW) // 2}px; top: 0; width: {PW}px; height: {PH}px; transform-style: preserve-3d; will-change: transform, filter; }}
.sheet .pap {{ position: absolute; inset: 0; background: url("assets/media/news_paper.jpg") center/cover; box-shadow: 0 2px 3px rgba(0,0,0,.5), 0 30px 80px rgba(0,0,0,.8); filter: url(#torn); }}
.sheet .fold {{ position: absolute; left: 0; right: 0; height: 26px; background: linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,.17) 46%, rgba(255,255,255,.20) 54%, rgba(255,255,255,0)); }}
.ty {{ position: absolute; font-family: "Special Elite"; color: {N.INK}; text-shadow: 0 0 1px rgba(30,27,23,.55); white-space: nowrap; mix-blend-mode: multiply; }}
.h {{ left: 120px; top: 132px; font-size: 62px; letter-spacing: .10em; }}
.li {{ left: 120px; font-size: 33.5px; letter-spacing: .005em; }} .li b {{ font-weight: 400; display: inline-block; width: 74px; vertical-align: top; }}
.li .ink {{ background-image: linear-gradient(100deg, rgba({N.AMBER},0) 0%, rgba({N.AMBER},.62) 2%, rgba({N.AMBER},.55) 98%, rgba({N.AMBER},0) 100%); background-repeat: no-repeat; background-size: 0% 86%; background-position: 0 40%; padding: 6px 6px 2px; margin-left: -6px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }} .li .tx {{ display: inline-block; line-height: 50px; margin-top: -9px; }}
.strip {{ position: absolute; left: 96px; top: {YL(5) - 26}px; width: 985px; height: 122px; filter: drop-shadow(0 3px 5px rgba(0,0,0,.55)) drop-shadow(0 0 1px rgba(0,0,0,.6)); 
          transform-origin: 0% 50%; }}
.strip i {{ position: absolute; inset: -12px; background: url("assets/media/strip_red_v1.png") center/100% 100%; }}   /* deep red, really torn (user, 24 Dec); text under it stays hidden: the paper is opaque */
.tape {{ position: absolute; top: {YL(5) + 2}px; width: 92px; height: 58px; background: rgba(196,180,132,.50); box-shadow: 0 1px 3px rgba(0,0,0,.35); }}
"""
def sheet(name, dur, js):
    """1 HyperFrames page: the desk, the sheet with its 10 lines, the strip over line 6; js(tl) gives this shot's moves"""
    out = os.path.join(OUT, name); N.acv_cards._copy_kit(out); media = os.path.join(out, "assets", "media")
    for f, mk in (("news_paper.jpg", N.paper_texture), ("news_desk.jpg", N.desk_texture)):
        if not os.path.exists(os.path.join(media, f)): mk(os.path.join(media, f))
    torn_strip_v1.make(os.path.join(media, "strip_red_v1.png"), os.path.join(media, "news_paper.jpg"), 985, 122, (96, YL(5) - 26, PW, PH))
    css = open(os.path.join(N.LOOK, "look_v1.css"), encoding="utf-8").read() + N.CSS + SHEET_CSS; defs = open(os.path.join(N.LOOK, "look_v1_defs.svg"), encoding="utf-8").read()
    rot = [.0, .18, -.12, .1, -.2, .05, .16, -.1, .12, -.05]                      # a typewriter never lands quite level
    li = "".join(f'<div class="ty li" id="l{i + 1}" style="top:{YL(i)}px;transform:rotate({rot[i]}deg)"><b>{i + 1}.</b><span class="tx"><span class="ink">{t}</span></span></div>' for i, t in enumerate(LINES))
    body = f'''<div id="s0" class="scene clip nscene" data-start="0" data-duration="{dur}" data-track-index="1"><div class="ndesk" id="desk"></div><div class="nstage"><div class="sheet" id="sheet"><div class="pap"></div>
<div class="fold" style="top:{PH // 3}px"></div><div class="fold" style="top:{2 * PH // 3}px"></div><div class="ty h" id="head">10 DEMANDS</div>{li}
<div class="strip" id="strip"><i></i></div><div class="tape" id="ta" style="left:52px;transform:rotate(-7deg)"></div><div class="tape" id="tb" style="left:1030px;transform:rotate(6deg)"></div><div class="nwarm"></div></div></div>
<div class="nlight" id="light"></div><div class="nlight" id="light2" style="opacity:0;background:radial-gradient(ellipse 78% 34% at 48% 52%, rgba(0,0,0,0) 22%, rgba(6,10,9,.55) 62%, rgba(6,10,9,.88) 100%)"></div><div class="nvig"></div><div class="grain" id="g"></div><div class="nblack" id="b"></div></div>'''
    base = f'''tl.fromTo("#b", {{opacity: 1}}, {{opacity: 0, duration: .6, ease: "power1.out"}}, 0); tl.to("#b", {{opacity: 1, duration: .5, ease: "power1.in"}}, {dur - .5});
  tl.fromTo("#desk", {{x: 0, scale: 1}}, {{x: -18, scale: 1.05, duration: {dur}, ease: "sine.inOut"}}, 0);
  const mark = (n, t) => tl.to("#l" + n + " .ink", {{backgroundSize: "100% 86%", duration: 1.0, ease: "power2.inOut"}}, t);
  for (let f = 0; f < {int(dur * 24)}; f += 2) tl.set("#g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, f/24);'''
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan CH02 {name} (build_ch02_pages_v1.py) --><style>{css}</style></head><body>{defs}
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{dur}" data-layout-allow-overlap>{body}</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
  window.__timelines = window.__timelines || {{}}; let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647; const tl = gsap.timeline({{ paused: true }});
  {base}
  {js}
  tl.set({{}}, {{}}, {dur}); window.__timelines["main"] = tl;
</script></body></html>'''); print(name, dur)
# immediateRender only for a move that starts at 0: a later move must not set the page before its time (24 Dec: S06 v2 stood at the bottom for 2 s, then jumped to the top)
cam = lambda a, b, t0, d, ease="sine.inOut": f'tl.fromTo("#sheet", {{{a}, force3D: true}}, {{{b}, duration: {d}, ease: "{ease}", immediateRender: {"true" if t0 == 0 else "false"}}}, {t0});'
# S06 v4 (32 s + 2): water 7.7 s, tea 10.4, wages 14.2, then "And Tamil, as a language of government. In Karnataka." at 18.1: the page stops where line 3 is still in the picture, goes up a little, and marks it
A, B_, C_ = "scale: 1.22, x: 60, y: 40, rotationZ: -1.6, rotationX: 5", "scale: 1.19, x: 26, y: -350, rotationZ: -.95, rotationX: 0", "scale: 1.21, x: 30, y: -205, rotationZ: -.85, rotationX: 0"
sheet("S06-demands-v4", 34.0, 'gsap.set("#sheet", {' + A + ', force3D: true});' + cam(A, B_, 2, 13.5) + cam(B_, C_, 16.2, 6.0) + cam(C_, "scale: 1.24, x: 32, y: -200, rotationZ: -.75, rotationX: 0", 22.2, 11.8)
      + "mark(1, 7.9); mark(8, 10.8); mark(10, 14.7); mark(3, 18.9);")
# S06 again v3 (36 s + 2): as v2, and line 3 is marked too
sheet("S06-again-v3", 38.0, 'gsap.set("#l1 .ink, #l3 .ink, #l8 .ink, #l10 .ink", {backgroundSize: "100% 86%"});' + cam("scale: .86, x: 0, y: -250, rotationZ: 1.4, rotationY: -9, rotationX: 6", "scale: .70, x: 0, y: -214, rotationZ: -.6, rotationY: 0, rotationX: 0", 0, 38))
