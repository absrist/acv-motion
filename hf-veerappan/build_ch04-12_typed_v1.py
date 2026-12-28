"""Veerappan Chapters IV to XII: the typed layers, the cards on black and the newspaper pages (PC, 27 Dec 2026). 24 fps.
  LAYERS  see-through: small typed labels in the film's box, big typed lines, 2 paper cards, "DENIED" on the 4 slips, 2 gold clocks. Each types itself at .5 to 1 s and then stands: hold the last frame for as long as the voice needs it.
  BLACK   on black with the film's grain: lights (1 light is 1 person, as in Chapter III), years, short lists.     PAGES  newspaper pages (kit acv_news): 1 fact a page, no paper's name.
  python build_ch04-12_typed_v1.py [name ...]     writes typed-04-12/<name>/index.html and list.txt (needs numpy: the ComfyUI python)
  bash render_typed_pc.sh [lanes]                 renders what's missing and copies it to 05 Videos/Graphics/<chapter>/Overlays, Full graphics or Pages
Rules: no real name except where the film says it, "said", never "accounts differ", no source lines."""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "_kit"); sys.path.insert(0, KIT)
import acv_news as N, acv_cards, acv_routes as R
OUT = os.path.join(HERE, "typed-04-12"); LOOK = os.path.join(KIT, "look-v1"); ONLY = sys.argv[1:]; LIST = []
FONTS = "\n".join(l for l in open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read().splitlines() if l.startswith("@font-face"))
SH = "text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55);"

def page(name, dur, css, body, js, kind="ov", defs=""):
    LIST.append((name, round(dur * 24), kind))
    if ONLY and name not in ONLY: return
    o = os.path.join(OUT, name); acv_cards._copy_kit(o); black = kind == "black"
    g = '<div class="gr" id="g"></div>' if black else ""; gj = f'let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647; for (let f = 0; f < {int(dur * 24)}; f += 2) tl.set("#g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, f/24);' if black else ""
    open(os.path.join(o, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan {name} (build_ch04-12_typed_v1.py) --><style>{FONTS}
html, body {{ margin: 0; background: {"#000" if black else "transparent"}; }} #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }} .layer {{ position: absolute; inset: 0; }}
.gr {{ position: absolute; inset: 0; background: url("assets/grain.png"); opacity: .045; mix-blend-mode: screen; }} .c {{ opacity: 0; }} .cr {{ opacity: 0; }}
{css}</style></head><body>{defs}<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{dur}" data-layout-allow-overlap><div id="s0" class="layer clip" data-start="0" data-duration="{dur}" data-track-index="1">{body}{g}</div></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{js}
{gj}
tl.set({{}}, {{}}, {dur}); window.__timelines["main"] = tl;
</script></body></html>''')

def typed(gid, text, t, seed, lo=.055, hi=.10, caret=True, blinks=3):
    """letters that land one by one with an uneven hand; a thin caret goes with them, blinks and leaves. Returns html, js, the second of the last letter"""
    r = random.Random(seed); h, j = "", []
    for i, c in enumerate(text):
        h += f'<span class="c" id="{gid}{i}">{c}</span>'; j.append(f'tl.set("#{gid}{i}", {{opacity: 1}}, {t:.3f});'); last = t; t += r.uniform(lo, hi) + (.07 if c == " " else .16 if c in ".," else 0)
    if caret:
        j.append(f'tl.set("#{gid}k", {{opacity: 1}}, {last + .02:.3f});')
        for b in range(blinks): j.append(f'tl.set("#{gid}k", {{opacity: 0}}, {last + .45 + b * .9:.3f}); ' + (f'tl.set("#{gid}k", {{opacity: 1}}, {last + .90 + b * .9:.3f});' if b < blinks - 1 else ""))
        h += f'<i class="cr" id="{gid}k"></i>'
    return h, " ".join(j), last

# ---------------------------------------------------------------- 1. small labels: the box comes, the words type themselves in it
LAB = """.lb { position: absolute; white-space: pre; font-family: "Special Elite"; font-size: 34px; line-height: 1; letter-spacing: .05em; color: #F2F0E9; padding: 15px 22px 11px; background: rgba(17,25,23,.88); border: 1.5px solid rgba(242,240,233,.42); border-radius: 4px; box-shadow: 0 3px 12px rgba(0,0,0,.38); opacity: 0; }
.cr { display: inline-block; width: 3px; height: .92em; margin: 0 -7px 0 4px; background: #F2F0E9; vertical-align: -.10em; }"""
def label(name, items, dur=8.0):       # items: (text, x, y in parts of the picture, "l" | "m" | "r", in, out or None)
    b, js = "", ""
    for i, (tx, x, y, al, a, z) in enumerate(items):
        h, j, _ = typed(f"a{i}_", tx, a + .32, sum(map(ord, tx)) + i, blinks=2 if z else 3)
        tr = {"l": "0", "m": "-50%", "r": "-100%"}[al]; b += f'<div class="lb" id="b{i}" style="left:{x * 1920:.0f}px;top:{y * 1080:.0f}px;transform:translate({tr},-50%)">{h}</div>'
        js += f'tl.to("#b{i}", {{opacity: 1, duration: .28, ease: "power1.out"}}, {a}); {j}' + (f' tl.to("#b{i}", {{opacity: 0, duration: .25, ease: "power1.in"}}, {z});' if z else "") + "\n"
    page(name, dur, LAB, b, js)
label("CH09_S03_10-km_typed", [("10 KM TO GAJANUR", .062, .885, "l", .6, None)]); label("CH09_S06_changadi-forest_typed", [("CHANGADI FOREST", .062, .885, "l", .6, None)])
label("CH10_S17_cook-police_typed", [("COOK: POLICE", .42, .76, "m", .5, None)]); label("CH10_S17_firewood-police_typed", [("FIREWOOD: POLICE", .83, .78, "m", .5, None)])
label("CH10_S18_about-20-km-away_typed", [("ABOUT 20 KM AWAY", .062, .885, "l", .6, None)]); label("CH10_S22_northern-star_typed", [("NORTHERN STAR", .5, .80, "m", .6, None)])
label("CH11_S06_police-x4_typed", [("POLICE", .76, .84, "m", a / 24, z / 24 if z < 240 else None) for a, z in ((12, 62), (80, 114), (130, 164), (180, 240))], 10.0)      # lies on CH11_S06_bus-stop frame for frame: 1 label at each thing
label("CH11_S06_police-x2_typed", [("POLICE", 545 / 1920, 352 / 1080, "m", .5, None), ("POLICE", 1013 / 1920, 352 / 1080, "m", 1.7, None)])      # lies on the 4K still with the 4 men (CH11_S06_bus-stop-wide): 2 of them are policemen (27 Dec)
label("CH11_S13_his-eyes_typed", [("HIS EYES", .13, .66, "m", .5, None)]); label("CH11_S13_salem_typed", [("SALEM", .547, .66, "m", .5, None)]); label("CH11_S13_sri-lanka_typed", [("SRI LANKA", .875, .66, "m", .5, None)])
label("CH12_S04_the-officers-account_typed", [("THE OFFICER&rsquo;S ACCOUNT, A WEEK LATER".replace("&rsquo;", "\u2019"), .062, .885, "l", .6, None)])
for n, tx, x, y in (("his-wife", "HIS WIFE", .335, .83), ("a-reporter", "A REPORTER", .335, .90), ("the-police", "THE POLICE", .665, .83), ("the-court", "THE COURT", .665, .90)): label(f"CH12_S13_{n}_typed", [(tx, x, y, "m", .5, None)])

# X S12 "Roughly where he is.": a soft zone on the hills, drawn over the last picture of X S02 (chapter6/hills_v1.py, frame 360); its points: data/ch10_s12_zone.json, a ring of about 150 m laid on the land
import json
ZP = json.load(open(os.path.join(HERE, "data", "ch10_s12_zone.json"))); zn = len(ZP); sw = lambda i, c: sum(ZP[(i + k) % zn][c] * (9 - abs(k)) for k in range(-8, 9)) / 81; zd = "M" + "L".join(f"{sw(i, 0):.1f} {sw(i, 1):.1f}" for i in range(zn)) + "Z"        # softened: the rays hit single tree tops
page("CH10_S12_roughly-here_zone", 6.0, "svg { position: absolute; left: 0; top: 0; }", f'''<svg width="1920" height="1080"><defs><pattern id="h" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><line x1="0" y1="0" x2="0" y2="14" stroke="#8fd6ca" stroke-width="1.3" opacity=".42"/></pattern><filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter></defs>
<g id="f" opacity="0"><path d="{zd}" fill="rgba(20,60,56,.34)"/><path d="{zd}" fill="url(#h)"/></g><path id="g" d="{zd}" pathLength="1" fill="none" stroke="#6FC9BB" stroke-width="7" opacity=".5" filter="url(#b)" stroke-dasharray="1 1" stroke-dashoffset="1"/><path id="l" d="{zd}" pathLength="1" fill="none" stroke="#8fd6ca" stroke-width="2.2" stroke-dasharray="1 1" stroke-dashoffset="1"/></svg>''',
     'tl.fromTo("#l", {attr: {"stroke-dashoffset": 1}}, {attr: {"stroke-dashoffset": 0}, duration: 1.0, ease: "power2.inOut"}, .25); tl.fromTo("#g", {attr: {"stroke-dashoffset": 1}}, {attr: {"stroke-dashoffset": 0}, duration: 1.0, ease: "power2.inOut"}, .25); tl.to("#f", {attr: {opacity: 1}, duration: .7, ease: "power1.out"}, .75);')

# X S22: the name types itself beside the star on the words "Northern Star" and goes up the picture's sky with it (the star's place in every frame: data/ch10_s22_star.json); it leaves on "It failed."
ST = json.load(open(os.path.join(HERE, "data", "ch10_s22_star.json"))); h, j, _ = typed("ns", "NORTHERN STAR", 4.3, 11, blinks=2)
page("CH10_S22_northern-star_goes-with-the-star", 10.0, """#n { position: absolute; left: 0; top: 0; font: 34px 'Special Elite'; letter-spacing: .10em; color: #F2F0E9; white-space: nowrap; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); } .c { opacity: 0 }""", f'<div id="n">{h}</div>',
     "".join(f'tl.set("#n", {{x: {x + 30:.1f}, y: {y - 17:.2f}}}, {k / 24:.4f});' for k, (x, y) in enumerate(ST[:240])) + j + ' tl.to("#n", {opacity: 0, duration: .6, ease: "power1.in"}, 8.1);')

# ---------------------------------------------------------------- 2. Chapter VII's 4 answers: big typed lines without a box, and the empty 5th line with its cursor
BIG = ".big { position: absolute; white-space: pre; font-family: \"Special Elite\"; font-size: 58px; line-height: 1; letter-spacing: .04em; color: #F2F0E9; " + SH + " transform: translateY(-50%); } .cr { display: inline-block; width: 4px; height: .95em; margin-left: 8px; background: #F2F0E9; vertical-align: -.10em; box-shadow: 0 0 8px rgba(7,28,26,.8); }"
for i, (n, tx) in enumerate((("an-act", "AN ACT."), ("a-promise", "A PROMISE."), ("fear", "FEAR."), ("victory", "VICTORY."))):
    h, j, _ = typed("a", tx, .6, 70 + i, .11, .18, caret=False); page(f"CH07_S09_{i + 1}_{n}_typed", 8.0, BIG, f'<div class="big" style="left:691px;top:{(.17 + .12 * i) * 1080:.0f}px">{h}</div>', j)
page("CH07_S09_5_empty-line_typed", 12.0, BIG, f'<div class="big" style="left:691px;top:{.65 * 1080:.0f}px">\u200b<i class="cr" id="k" style="margin-left:0;background:#A8AAA5"></i></div>', " ".join(f'tl.set("#k", {{opacity: 1}}, {.6 + b * 1.1:.2f}); tl.set("#k", {{opacity: 0}}, {1.15 + b * 1.1:.2f});' for b in range(10)))

# ---------------------------------------------------------------- 3. a name on a white card (VI), and a name nobody gives (XI): a black bar goes over it
CARD = """.cd { position: absolute; left: 960px; top: 540px; width: 1010px; height: 236px; margin: -118px 0 0 -505px; transform-origin: 50% 50%; opacity: 0; }
.pp { position: absolute; inset: 0; background: url("assets/media/news_paper.jpg") 50% 42%/1500px auto; filter: url(#torn) brightness(1.02) saturate(.55); box-shadow: 0 2px 3px rgba(0,0,0,.55), 0 26px 60px rgba(0,0,0,.75); } .lt { position: absolute; inset: 0; background: radial-gradient(ellipse 72% 120% at 42% 30%, rgba(255,226,180,.20), rgba(20,16,10,.34) 100%); mix-blend-mode: multiply; }
.nm { position: absolute; left: 0; right: 0; top: 50%; text-align: center; transform: translateY(-44%); white-space: pre; font-family: "Special Elite"; font-size: 78px; line-height: 1; letter-spacing: .06em; color: #1e1b17; text-shadow: 0 0 1px rgba(30,27,23,.55); } .bar { position: absolute; top: 74px; height: 88px; background: #0b0d0c; transform-origin: 0 50%; }"""
DEFS = open(os.path.join(LOOK, "look_v1_defs.svg"), encoding="utf-8").read()
def card(name, dur, text, seed, bar=None, t=1.2, lo=.10, hi=.17):
    h, j, last = typed("a", text, t, seed, lo, hi, caret=False); j += ' tl.to("#cd", {opacity: 1, duration: .45, ease: "power1.out"}, .1); tl.fromTo("#cd", {scale: 1.0, rotation: -.7}, {scale: 1.035, rotation: -.35, duration: %s, ease: "sine.inOut"}, 0);' % dur
    b = f'<div class="cd" id="cd"><div class="pp"></div><div class="nm">{h}</div>'
    if bar: b += f'<div class="bar" id="bar" style="left:{bar[0]}px;width:{bar[1]}px;transform:rotate(.35deg) scaleX(0)"></div>'; j += f' tl.fromTo("#bar", {{rotation: .35, scaleX: 0}}, {{rotation: .35, scaleX: 1, duration: .42, ease: "power2.inOut"}}, {bar[2]});'
    page(name, dur, CARD, b + '<div class="lt"></div></div>', j, defs=DEFS); f = os.path.join(OUT, name, "assets", "media", "news_paper.jpg")
    if not os.path.exists(f): N.paper_texture(f)
card("CH06_S01_pazha-nedumaran_card", 12.0, "PAZHA NEDUMARAN", 61, None, .55, .045, .085); card("CH11_S09_the-trader_card", 12.0, "\u201cTHE TRADER\u201d", 119, (172, 666, 5.2))

# ---------------------------------------------------------------- 4. DENIED, typed on each of the 4 slips (over the last frame of CH08_A_slips_v1, hold it)
DEN = ".dn { position: absolute; white-space: pre; font-family: \"Special Elite\"; font-size: 36px; line-height: 1; letter-spacing: .16em; color: rgba(62,22,18,.92); text-shadow: 0 0 1.5px rgba(62,22,18,.6); filter: blur(.35px); transform-origin: 0 50%; }"
for i, (n, x, y, a) in enumerate((("16-crore", .156, .567, -2.6), ("40-crore", .590, .531, 1.6), ("30-crore", .122, .858, 1.2), ("20-crore", .610, .845, -2.6), ("20-crore-when-3-slips", .357, .853, -2.3))):
    h, j, _ = typed("a", "DENIED", .5, 250 + i, .09, .15, caret=False); page(f"CH08_S25_{i + 1}_denied-{n}_typed", 6.0, DEN, f'<div class="dn" style="left:{x * 1920:.0f}px;top:{y * 1080 - 17:.0f}px;transform:rotate({a}deg)">{h}</div>', j)

# ---------------------------------------------------------------- 5. IX: who fired it? 2 cards of the same size; XII: 2 clocks in the film's gold, a small line under each
QA = """.q { position: absolute; width: 560px; height: 132px; background: rgba(17,25,23,.90); border: 1.5px solid rgba(242,240,233,.42); border-radius: 4px; box-shadow: 0 4px 18px rgba(0,0,0,.42); opacity: 0; } .q .k { position: absolute; left: 30px; top: 28px; font-family: "Courier Prime"; font-weight: 700; font-size: 22px; line-height: 1; letter-spacing: .09em; color: #A8AAA5; white-space: pre; } .q .v { position: absolute; left: 30px; top: 70px; font-family: "Special Elite"; font-size: 38px; line-height: 1; color: #F2F0E9; white-space: pre; }"""
for n, x, k, v in (("veerappan", 330, "VEERAPPAN SAID", "The Tamil Nadu police."), ("chief-minister", 1030, "TAMIL NADU\u2019S CHIEF MINISTER SAID", "Veerappan.")):
    h, j, _ = typed("a", v, 1.3, len(v), .06, .11, caret=False); page(f"CH09_S06_who-fired_{n}_card", 10.0, QA, f'<div class="q" id="q" style="left:{x}px;top:790px"><div class="k">{k}</div><div class="v">{h}</div></div>', f'tl.fromTo("#q", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: .45, ease: "power2.out"}}, .5); {j}')
CK = """.ck { position: absolute; width: 700px; margin-left: -350px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 84px; line-height: 1; letter-spacing: .06em; white-space: pre; color: #FFD49A; -webkit-text-stroke: 1.6px #FFA238; filter: url(#acvGlowDate); } .cs { position: absolute; width: 700px; margin-left: -350px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 28px; line-height: 1; letter-spacing: .08em; color: #F2F0E9; opacity: 0; """ + SH + "}"
for n, x, t, s in (("10-50-pm_police-chief", 610, "10.50 PM", "THE POLICE CHIEF"), ("11-45-pm_karnatakas-chief", 1310, "11.45 PM", "KARNATAKA\u2019S CHIEF")):
    h, j, l = typed("a", t, .6, len(s), .10, .17, caret=False); page(f"CH12_S09_{n}_clock", 10.0, CK, f'<div class="ck" style="left:{x}px;top:300px">{h}</div><div class="cs" id="s" style="left:{x}px;top:408px">{s}</div>', f'{j} tl.to("#s", {{opacity: 1, duration: .6, ease: "power1.out"}}, {l + .5:.2f}); for (let f = 0; f < 240; f += 2) tl.set("#acvGrainN", {{attr: {{seed: 1 + (f * 7919) % 9973}}}}, f/24);', defs=R.GLOW_DEFS)

# XII S08, over the black with the red flashes: who fired first, by 2 men (28 Dec). Same letters, same size, same height, same pace; no box. They stand until it's quiet
FW = """.fw { position: absolute; width: 900px; margin-left: -450px; top: 846px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 27px; line-height: 1; letter-spacing: .10em; color: #A8AAA5; opacity: 0; """ + SH + """} .fl { position: absolute; width: 900px; margin-left: -450px; top: 900px; text-align: center; font-family: "Special Elite"; font-size: 50px; line-height: 1; letter-spacing: .02em; color: #F2F0E9; white-space: pre; """ + SH + "}"
for n, x, who, tx in (("police-chief_gang-fired-first", .26, "THE POLICE CHIEF", "The gang fired first."), ("officer_grenade-came-first", .74, "THE OFFICER IN THE VAN", "The grenade came first.")):
    h, j, _ = typed("a", tx, .6, 26, .05, .09, caret=False); page(f"CH12_S08_{n}_typed", 10.0, FW, f'<div class="fw" id="w" style="left:{x * 1920:.0f}px">{who}</div><div class="fl" style="left:{x * 1920:.0f}px">{h}</div>', f'tl.to("#w", {{opacity: 1, duration: .4, ease: "power1.out"}}, .1); {j}')

# ---------------------------------------------------------------- 6. on black: 1 light is 1 person (Chapter III's piece), every light the same size
LIGHT = """.d { position: absolute; width: 0; height: 0; } .d b, .d u { position: absolute; left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 50%; } .d b { background: #F2F0E9; box-shadow: 0 0 8px 1px rgba(226,236,232,.55), 0 0 26px 6px rgba(190,210,204,.20); } .d u { opacity: 0; background: #FFC97A; box-shadow: 0 0 9px 2px rgba(244,163,64,.85), 0 0 32px 9px rgba(244,140,40,.34); }
.nm { position: absolute; left: 0; width: 1920px; text-align: center; opacity: 0; } .bg { font-family: "Special Elite"; font-size: 92px; line-height: 1; } .wh { color: #F2F0E9; } .am { color: #F6B45C; } .sm { font-family: "Courier Prime"; font-weight: 700; font-size: 30px; letter-spacing: .10em; color: #a9ada6; margin-top: 16px; }"""
def dots(n, cols, sx=92, sy=84, cy=400):
    rows = -(-n // cols); last = n - cols * (rows - 1); x0 = 960 - (cols - 1) * sx / 2; y0 = cy - (rows - 1) * sy / 2
    return "".join(f'<i class="d" id="d{i}" style="left:{x0 + (i % cols) * sx + ((cols - last) * sx / 2 if i // cols == rows - 1 else 0):.0f}px;top:{y0 + (i // cols) * sy:.0f}px"><b></b><u></u></i>' for i in range(n))
def words(L): return "".join(f'<div class="nm" id="{i}" style="top:{y}px">{h}</div>' for i, h, y, _, _ in L), "".join(f'tl.fromTo("#{i}", {{opacity: 0}}, {{opacity: 1, duration: .6, ease: "power1.out"}}, {a});' + (f' tl.to("#{i}", {{opacity: 0, duration: .5, ease: "power1.in"}}, {z});' if z else "") for i, _, _, a, z in L)
amber = lambda i, t, d=.7: f'tl.to("#d{i} u", {{opacity: 1, duration: {d}, ease: "sine.inOut"}}, {t:.3f}); tl.to("#d{i} b", {{opacity: 0, duration: {d}, ease: "sine.inOut"}}, {t:.3f});'
on = lambda i, t: f'tl.fromTo("#d{i}", {{opacity: 0}}, {{opacity: 1, duration: .5, ease: "power1.out"}}, {t:.3f});'
out = lambda d: f'tl.to("#all", {{opacity: 0, duration: .8, ease: "power1.in"}}, {d - 1.0});'
# IV S07: an ambush, 7 dead: the chief, the informer, 4 men from the lorry, and Shakeel. 1 s of black in front; "7 dead" is spoken at 6.3 s
page("CH04_S07_7-lights", 17.0, LIGHT, f'<div id="all" class="layer">{dots(7, 7, 150, 84, 540)}</div>', "".join(on(i, t) for i, t in enumerate((7.7, 9.0, 10.2, 10.6, 11.0, 11.4, 12.7))) + amber(6, 12.9, 1.0) + 'tl.to(".d:not(#d6)", {opacity: .42, duration: 1.6, ease: "sine.inOut"}, 13.4);' + out(17.0), "black")
# V S15: from over 40 men to 8 or 10, by one count: 40 lights, 31 go out, 9 stay
r = random.Random(40); gone = r.sample(range(40), 31); h, j = words([("a", '<div class="bg wh">Over 40</div>', 770, 3.0, 5.2), ("b", '<div class="bg wh">8 to 10 left</div><div class="sm">BY ONE COUNT</div>', 770, 6.2, None)])
page("CH05_S15_40-lights", 13.0, LIGHT, f'<div id="all" class="layer">{dots(40, 10)}{h}</div>', "".join(on(i, 1.0 + 1.3 * i / 39) for i in range(40)) + "".join(f'tl.to("#d{i}", {{opacity: 0, duration: .45, ease: "power1.in"}}, {4.3 + 2.2 * (k / 30) ** .8:.3f});' for k, i in enumerate(gone)) + j + out(13.0), "black")
# VI S16: 119 people killed by his gang, by the task force's count in 1997; 64 of them were from Tamil Nadu
r = random.Random(119); pick = r.sample(range(119), 64); h, j = words([("a", '<div class="bg wh">119</div><div class="sm">PEOPLE KILLED, BY THE TASK FORCE&rsquo;S COUNT IN 1997</div>', 816, 6.0, 8.6), ("b", '<div class="bg am">64</div><div class="sm">WERE FROM TAMIL NADU</div>', 816, 9.1, None)])
page("CH06_S16_119-lights", 17.0, LIGHT, f'<div id="all" class="layer">{dots(119, 17, 74, 74, 420)}{h}</div>', "".join(on(i, 1.2 + 4.8 * i / 118) for i in range(119)) + "".join(amber(i, 8.8 + 2.6 * k / 63) for k, i in enumerate(pick)) + f'tl.to(".d:not({",".join(f"#d{i}" for i in pick)})", {{opacity: .38, duration: 1.6, ease: "sine.inOut"}}, 11.8);' + j + out(17.0), "black")

# ---------------------------------------------------------------- 7. on black: short lists, 1 line at a time
LN = """.ln { position: absolute; left: 0; width: 1920px; text-align: center; font-family: "Special Elite"; font-size: 60px; line-height: 1; letter-spacing: .03em; color: #F2F0E9; white-space: pre; } .st { position: absolute; left: 0; width: 1920px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 28px; line-height: 1; letter-spacing: .10em; color: #A8AAA5; opacity: 0; } .lf { left: 560px; width: 1300px; text-align: left; }"""
def lines(name, dur, L, small=None, step=116, top=None, left=False, dim=.40, keep=False):      # L: (text, second)
    y0 = top or 540 - step * (len(L) - 1) / 2 - 30; b, js = "", ""
    for i, (tx, t) in enumerate(L):
        h, j, _ = typed(f"l{i}_", tx, t, 30 + i + len(tx), .06, .11, caret=False); b += f'<div class="ln{" lf" if left else ""}" id="l{i}" style="top:{y0 + step * i:.0f}px">{h}</div>'; js += j + (f' tl.to("#l{i - 1}", {{opacity: {dim}, duration: 1.0, ease: "sine.inOut"}}, {t - .2:.2f});' if i and not keep else "") + "\n"
    if small: b += f'<div class="st{" lf" if left else ""}" id="st" style="top:{y0 + step * len(L) + 34:.0f}px">{small[0]}</div>'; js += f'tl.to("#st", {{opacity: 1, duration: .8, ease: "power1.out"}}, {small[1]});'
    page(name, dur, LN, f'<div id="all" class="layer">{b}</div>', js + out(dur), "black")
lines("CH04_S14_the-deal-in-3-steps", 16.0, [("1.  The 5 in Tamil Nadu.", 1.2), ("2.  The hostages.", 4.4), ("3.  Everybody in Mysuru.", 7.2)], ("THE DEAL, BY ONE ACCOUNT", 10.0), left=True)
lines("CH05_S07_his-story-changes", 20.0, [("He slipped away in the dark.", 1.2), ("He fought 1 of the gang.", 5.6), ("There was a bear.", 14.2)], None)
lines("CH06_S10_the-demands", 21.0, [("A PARDON", 1.1), ("1,000 CRORE RUPEES", 2.6), ("A GRANITE QUARRY, FOR 100 YEARS", 4.7), ("A FILM ABOUT HIS LIFE", 10.2)], None, step=124, keep=True)
# IV S08: the years go by, faster and faster, and stop hard on the day the first witness speaks (the film's gold date letters)
Y = [(str(y), t) for y, t in zip((1992, 1993, 1994, 1995, 1996, 1997, 1998), (1.4, 3.6, 5.5, 7.0, 8.2, 9.2, 10.0))] + [("25 NOVEMBER 1999", 11.6)]
page("CH04_S08_the-years", 17.0, """.y { position: absolute; left: 0; width: 1920px; top: 492px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 96px; line-height: 1; letter-spacing: .06em; color: #FFD49A; -webkit-text-stroke: 1.8px #FFA238; filter: url(#acvGlowDate); opacity: 0; } .st { position: absolute; left: 0; width: 1920px; top: 640px; text-align: center; font-family: "Courier Prime"; font-weight: 700; font-size: 28px; letter-spacing: .10em; color: #A8AAA5; opacity: 0; }""",
     '<div id="all" class="layer">' + "".join(f'<div class="y" id="y{i}">{a}</div>' for i, (a, _) in enumerate(Y)) + '<div class="st" id="st">THE FIRST WITNESS SPEAKS</div></div>',
     "".join(f'tl.set("#y{i}", {{opacity: 1}}, {t}); ' + (f'tl.set("#y{i}", {{opacity: 0}}, {Y[i + 1][1] - (.10 if i < 6 else .55):.2f}); ' if i < 7 else "") for i, (_, t) in enumerate(Y)) + 'tl.to("#st", {opacity: 1, duration: .8, ease: "power1.out"}, 13.0); for (let f = 0; f < 408; f += 2) tl.set("#acvGrainN", {attr: {seed: 1 + (f * 7919) % 9973}}, f/24);' + out(17.0), "black", R.GLOW_DEFS)

# ---------------------------------------------------------------- 8. Chapter IV's newspaper pages: the page tells it plainly, the marker goes on the point
GREY = "#3a352d"; NCSS = f"""<style>.nkick {{ display: none; }} .nsrc {{ font-size: 30px; line-height: 1.3; color: {GREY}; white-space: nowrap; top: 742px; }} .ntext {{ font-size: 58px; line-height: 1.32; top: 500px; transform: translateY(-50%); }}</style>\n"""
def news(name, seed, pages, marks=None):
    d = sum(p["dur"] for p in pages); LIST.append((name, round(d * 24), "page"))
    if ONLY and name not in ONLY: return
    path, total = N.build(pages, os.path.join(OUT, name), title=f"Veerappan {name} (build_ch04-12_typed_v1.py)", seed=seed); h = open(path, encoding="utf-8").read().replace("</head>", NCSS + "</head>", 1); assert abs(total - d) < 1e-6
    if marks:      # several markers on 1 page, each at its own second (the kit moves them all at once)
        old = f'tl.to("#n0t .hl", {{backgroundSize: "100% 82%", duration: 1.1, ease: "power2.inOut"}}, {pages[0]["hl_at"]:.4f});'; assert h.count(old) == 1 and h.count('<span class="hl">') == len(marks)
        for i in range(len(marks)): h = h.replace('<span class="hl">', f'<span id="hl{i}" class="hl" >', 1)
        h = h.replace(old, " ".join(f'tl.to("#hl{i}", {{backgroundSize: "100% 82%", duration: 1.1, ease: "power2.inOut"}}, {t});' for i, t in enumerate(marks)))
    open(path, "w", encoding="utf-8").write(h)
news("CH04_S02_the-chief-ministers-answer_page", 41, [dict(kind="fact", motion="push", dur=16.0, hl_at=7.4, text="Bail is the prisoners&rsquo; own business, the Chief Minister answers. <hl>But something had gone wrong that day.</hl>", src="The Assembly, November 2000")])
news("CH04_S09_no-right-to-object_page", 42, [dict(kind="fact", motion="turn", dur=15.0, hl_at=8.2, text="The government has given in to Veerappan, a father writes to the court. <hl>He has no right to object, the judge decides.</hl>")])
news("CH04_S11_the-judges-ask_page", 43, [dict(kind="fact", motion="push", dur=20.0, hl_at=3.6, text="<hl>So why would he let Rajkumar&nbsp;go?</hl><br><br><hl>And what&rsquo;s left to bargain with?</hl>", src="From the judges&rsquo; 8 questions")], (6.6, 11.4))
news("CH04_S17_her-question_page", 44, [dict(kind="fact", motion="turn", dur=20.0, hl_at=13.2, text="December 1999. India frees 3&nbsp;prisoners, for the passengers of a hijacked plane. <hl>So why not for my husband, his wife asks.</hl>")])
# ---------------------------------------------------------------- 9. Chapter VIII: page 4 and page 47 of the same ruling (the sheets of "Let's assume", build_ch01_court_pages_v1.py), 1 clip each, the marker on its word
def ruling(name, i, dur, mark):
    LIST.append((name, round(dur * 24), "page"))
    if ONLY and name not in ONLY: return
    s = open(os.path.join(HERE, "build_ch01_court_pages_v1.py"), encoding="utf-8").read()
    for x, y in (('OUT = os.path.join(HERE, "ch01-court-pages"); D = 11.0', f'OUT = {os.path.join(OUT, name)!r}; D = {dur}'), ("for i, (no, tx) in enumerate(PAGES):", f"PAGES = [PAGES[{i}]]\nfor i, (no, tx) in enumerate(PAGES):"), ("{t + 3.2});", "{t + %s});" % mark), ("data-duration=\"{2 * D}\"", "data-duration=\"{D}\""), ("tl.set({{}}, {{}}, {2 * D});", "tl.set({{}}, {{}}, {D});"), ("if i == 0 else", f"if {i} == 0 else"), ("11 + i * 7", f"11 + {i} * 7"), ('print("ok", 2 * D)', "")):
        assert s.count(x) == 1, x; s = s.replace(x, y)
    exec(compile(s, name, "exec"), {"__file__": os.path.join(HERE, "build_ch01_court_pages_v1.py"), "__name__": "ruling"})
ruling("CH08_S19_page-4_page", 0, 15.0, 7.2); ruling("CH08_S20_page-47_page", 1, 16.0, 3.8)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); assert len({n for n, _, _ in LIST}) == len(LIST); open(os.path.join(OUT, "list.txt"), "w", newline="\n").write("".join(f"{n} {f} {k}\n" for n, f, k in LIST)); print(len(LIST), "pieces,", sum(f for _, f, _ in LIST) / 24, "s")
