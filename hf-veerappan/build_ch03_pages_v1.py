"""Veerappan Chapter III "The Jail": pages, black cards, small layers (Mac, 2026-12-24). Words: script v2 and its source rows. No "says", no paper's name, 1 fact a page, no source line.
  S02b S05b S07e S08b S12 = newspaper pages (kit acv_news).   S07b S07d S10 S16 = black.   S00 S07a S12-day S09-people = see-through layers.
  python -I build_ch03_pages_v1.py      then render each folder in ch03-pages/ (24 fps; 1 s spare at both ends of every one)
Never on screen: 121, "men" for the 51 or the 50, a village's name in S05b, anything for the 11 women (S07c is plain black)."""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "_kit"); sys.path.insert(0, KIT); sys.path.insert(0, HERE)
import acv_news as N, acv_cards, acv_routes as R
OUT = os.path.join(HERE, "ch03-pages"); LOOK = os.path.join(KIT, "look-v1")
CSS = """<style>.ntext { font-size: 60px; line-height: 1.30; top: 520px; transform: translateY(-50%); }
.nkick { top: 306px; font-size: 30px; line-height: 1; color: #3a352d; white-space: nowrap; } .nquote { font-size: 70px; line-height: 1.12; top: 400px; left: 462px; width: 640px; } .nquote::before { color: #1e1b17; left: -60px; font-size: 130px; top: -20px; }</style>\n"""      # no red here: red is only the pulsing dot and the strip (PC, 24 Dec 14:50)
NEWS = {      # name: (seed, pages, marked from the first frame?)
 "S02b-ambush": (51, [dict(kind="fact", motion="push", dur=16.0, hl_at=9.6, text="14 August 1992. An ambush. 6&nbsp;policemen and an informer are killed. <hl>One is <span style='white-space:nowrap'>Sub-inspector</span> Shakeel&nbsp;Ahmed.</hl>")], False),
 "S02b-again": (51, [dict(kind="fact", motion="push", dur=13.0, hl_at=0.0, text="14 August 1992. An ambush. 6&nbsp;policemen and an informer are killed. <hl>One is <span style='white-space:nowrap'>Sub-inspector</span> Shakeel&nbsp;Ahmed.</hl>")], True),
 "S05b-two-sides": (52, [dict(kind="quote", motion="turn", dur=15.0, kicker="A villager, 1997", quote="We have come under tremendous threat from two sides.", who="")], False),
 "S07e-punished": (53, [dict(kind="fact", motion="push", dur=11.5, hl_at=6.6, text="2007. The human rights commission asks for 2.8&nbsp;crore rupees, <hl>for 89&nbsp;victims.</hl>"),
                        dict(kind="fact", motion="turn", dur=11.5, hl_at=5.4, text="2012. A court writes down what happened to the policemen. <hl>Not one had been identified.</hl>")], False),
 "S08b-tada": (54, [dict(kind="fact", motion="turn", dur=11.0, hl_at=5.6, text="TADA. A law against terrorism. <hl>It&rsquo;s so strict that you can hardly get bail.</hl>"),
                    dict(kind="fact", motion="push", dur=10.0, hl_at=4.6, text="23 May 1995. The law runs out, and nobody renews it. <hl>The cases carry on.</hl>")], False),
 "S12-answer": (55, [dict(kind="fact", motion="push", dur=12.5, hl_at=5.6, text="6 August 2000. Both governments answer him, in public. <hl>The terror charges will be dropped.</hl>"),
                     dict(kind="fact", motion="turn", dur=13.5, hl_at=5.2, text="The murder cases stay. <hl>But all 51 can ask for bail.</hl>")], False),
}
for name, (seed, pages, marked) in NEWS.items():
    path, total = N.build(pages, os.path.join(OUT, name), title=f"Veerappan CH03 {name} (build_ch03_pages_v1.py)", seed=seed)
    h = open(path, encoding="utf-8").read(); assert "</head>" in h
    x = CSS + ("<style>.ntext .hl { background-size: 100% 82% !important; } #n0 { transform: scale(1.10); transform-origin: 50% 58%; }</style>\n" if marked else "")
    open(path, "w", encoding="utf-8").write(h.replace("</head>", x + "</head>", 1)); print(name, total)

FONTS = "\n".join(l for l in open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read().splitlines() if l.startswith("@font-face"))
def page(name, dur, css, body, js, black=True):
    o = os.path.join(OUT, name); acv_cards._copy_kit(o)
    g = '<div class="gr" id="g"></div>' if black else ""; gj = f'let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647; for (let f = 0; f < {int(dur * 24)}; f += 2) tl.set("#g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, f/24);' if black else ""
    open(os.path.join(o, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan CH03 {name} (build_ch03_pages_v1.py) --><style>{FONTS}
html, body {{ margin: 0; background: {"#000" if black else "transparent"}; }} #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }} .layer {{ position: absolute; inset: 0; }}
.gr {{ position: absolute; inset: 0; background: url("assets/grain.png"); opacity: .045; mix-blend-mode: screen; }}
{css}</style></head><body><div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{dur}" data-layout-allow-overlap><div id="s0" class="layer clip" data-start="0" data-duration="{dur}" data-track-index="1">{body}{g}</div></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{js}
{gj}
tl.set({{}}, {{}}, {dur}); window.__timelines["main"] = tl;
</script></body></html>'''); print(name, dur)

# ---------------------------------------------------------------- S07b: 3 lines on black, one at a time; the last one keeps its light
L3 = [("THE TASK FORCE", "It&rsquo;s all made up, for money.", 1.8), ("THE PANEL", "Some of it could be exaggerated.", 9.0), ("ITS FINDING", "Villagers were beaten, and given electric shocks.", 17.6)]
page("S07b-answer", 26.0, """
.ln { position: absolute; left: 330px; width: 1300px; opacity: 0; } .ln .k { font-family: "Courier Prime"; font-weight: 700; font-size: 26px; letter-spacing: .14em; color: #8f938d; } .ln .v { font-family: "Special Elite"; font-size: 50px; line-height: 1.25; color: #F2F0E9; margin-top: 12px; white-space: nowrap; }
""", "".join(f'<div class="ln" id="l{i}" style="top:{282 + 190 * i}px"><div class="k">{k}</div><div class="v">{v}</div></div>' for i, (k, v, _) in enumerate(L3)),
"".join(f'tl.to("#l{i}", {{opacity: 1, duration: .9, ease: "power1.out"}}, {t});' + (f'tl.to("#l{i - 1}", {{opacity: .34, duration: 1.4, ease: "sine.inOut"}}, {t - .3});' if i else "") for i, (_, _, t) in enumerate(L3)) + 'tl.to(".ln", {opacity: 0, duration: .8, ease: "power1.in"}, 25.0);')

# ---------------------------------------------------------------- the lights: 1 light is 1 person; every light the same size
def lights(name, dur, n, cols, amber, t_in, t_amber, labels, seed):
    """n small lights in rows; `amber` of them turn, one after another; labels = [(id, html, css class, in, out or None)]"""
    rows = -(-n // cols); sx, sy = 92, 84; x0 = 960 - (cols - 1) * sx / 2; y0 = 400 - (rows - 1) * sy / 2; rn = random.Random(seed); pick = sorted(rn.sample(range(n), amber)); order = pick[:]; rn.shuffle(order)
    dots = "".join(f'<i class="d" id="d{i}" style="left:{x0 + (i % cols) * sx:.0f}px;top:{y0 + (i // cols) * sy:.0f}px"><b></b><u></u></i>' for i in range(n)); assert dots.count('class="d"') == n and len(set(order)) == amber
    js = "".join(f'tl.fromTo("#d{i}", {{opacity: 0}}, {{opacity: 1, duration: .5, ease: "power1.out"}}, {t_in[0] + (t_in[1] - t_in[0]) * i / (n - 1):.3f});' for i in range(n))
    js += "".join(f'tl.to("#d{i} u", {{opacity: 1, duration: .7, ease: "sine.inOut"}}, {t_amber[0] + (t_amber[1] - t_amber[0]) * k / max(1, amber - 1):.3f}); tl.to("#d{i} b", {{opacity: 0, duration: .7, ease: "sine.inOut"}}, {t_amber[0] + (t_amber[1] - t_amber[0]) * k / max(1, amber - 1):.3f});' for k, i in enumerate(order))
    js += f'tl.to(".d:not({",".join(f"#d{i}" for i in pick)})", {{opacity: .38, duration: 1.6, ease: "sine.inOut"}}, {t_amber[1] + .3});'
    js += "".join(f'tl.fromTo("#{i}", {{opacity: 0}}, {{opacity: 1, duration: .6, ease: "power1.out"}}, {a});' + (f'tl.to("#{i}", {{opacity: 0, duration: .5, ease: "power1.in"}}, {b});' if b else "") for i, _, _, a, b in labels) + f'tl.to("#all", {{opacity: 0, duration: .8, ease: "power1.in"}}, {dur - 1.0});'
    page(name, dur, """
.d { position: absolute; width: 0; height: 0; } .d b, .d u { position: absolute; left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 50%; }
.d b { background: #F2F0E9; box-shadow: 0 0 8px 1px rgba(226,236,232,.55), 0 0 26px 6px rgba(190,210,204,.20); } .d u { opacity: 0; background: #FFC97A; box-shadow: 0 0 9px 2px rgba(244,163,64,.85), 0 0 32px 9px rgba(244,140,40,.34); }
.nm { position: absolute; left: 0; width: 1920px; text-align: center; opacity: 0; } .big { font-family: "Special Elite"; font-size: 92px; line-height: 1; } .wh { color: #F2F0E9; } .am { color: #F6B45C; } .sm { font-family: "Courier Prime"; font-weight: 700; font-size: 30px; letter-spacing: .10em; color: #a9ada6; margin-top: 16px; }
""", f'<div id="all" class="layer">{dots}' + "".join(f'<div class="nm" id="{i}" style="{c}">{h}</div>' for i, h, c, _, _ in labels) + "</div>", js)
lights("S07d-the-dead", 16.0, 66, 11, 36, (1.2, 5.0), (8.8, 11.4), [("a", '<div class="big wh">66</div><div class="sm">KILLED IN SHOOT-OUTS WITH THE TASK FORCE</div>', "top:800px", 4.4, 8.3), ("b", '<div class="big am">36</div><div class="sm">SUSPICIOUS, THE PANEL FOUND</div>', "top:800px", 9.0, None)], 66)
lights("S10-landmine", 13.0, 50, 10, 4, (1.0, 3.6), (7.0, 8.2), [("a", '<div class="big wh">50</div><div class="sm">TRIED FOR THE LANDMINE</div>', "top:790px", 3.4, 6.5), ("b", '<div class="big am">4</div><div class="sm">CONVICTED, 2001</div>', "top:790px", 7.4, None)], 50)

# ---------------------------------------------------------------- see-through: the chapter card, typed, as II / THE HUT
T = "THE JAIL"; CX = 960
page("S00-chapter", 10.0, f"""
.ch {{ position: absolute; left: {CX - 400}px; width: 800px; text-align: center; color: #F2F0E9; white-space: pre; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); }} .bk {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(4,7,7,0) 50%, rgba(4,7,7,.86) 64%, rgba(4,7,7,.94) 100%); opacity: 0; }}
#num {{ top: 690px; font-family: "Courier Prime"; font-weight: 700; font-size: 46px; letter-spacing: .10em; opacity: 0; }} #rule {{ position: absolute; left: {CX - 44}px; top: 764px; width: 88px; height: 2px; background: #D8D7D1; opacity: 0; box-shadow: 0 1px 6px rgba(7,28,26,.8); }}
#ttl {{ top: 790px; font-family: "Special Elite"; font-size: 104px; letter-spacing: .05em; }} #ttl span {{ opacity: 0; }}
""", '<div id="card" class="layer"><div class="bk" id="bk"></div><div class="ch" id="num">III</div><div id="rule"></div><div class="ch" id="ttl">' + "".join(f'<span id="k{i}">{c}</span>' for i, c in enumerate(T)) + '</div></div>',
"""tl.to("#bk", {opacity: 1, duration: 1.0, ease: "sine.inOut"}, 0.2); tl.to("#num", {opacity: 1, duration: .6, ease: "power1.out"}, 1.0); tl.to("#rule", {opacity: .8, duration: .6, ease: "power1.out"}, 1.3);
[1.90, 2.08, 2.22, 2.40, 2.66, 2.82, 3.02, 3.18].forEach((t, i) => tl.set("#k" + i, {opacity: 1}, t));
tl.to("#card", {opacity: 0, duration: 1.1, ease: "power1.in"}, 8.0);""", black=False)
def kit(name, dur, date=None, top=()):
    o = os.path.join(OUT, name); tr = os.path.join(o, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": int(dur * 24), "pos": {}}, open(os.path.join(tr, "x_track.json"), "w"))
    acv_cards.build([dict(shot="x", date=bool(date), pins=[], under=[], over=[], top=list(top))], tr, o, cards_only=True, date=date, fps=24, title=f"Veerappan CH03 {name} (build_ch03_pages_v1.py)", extra_css=R.CSS + R.theme_css("final")); print(name, dur)
kit("S12-day", 26.0, ("6 AUGUST 2000", "DAY 8 / 108")); kit("S07a-heard", 8.0, None, [R.ecard("h1", 1848, 132, "243 people heard", start=1.0)]); kit("S09-people", 18.0, None, [R.ecard("p1", 1848, 132, "51 people", start=1.6)])
# S16: the date alone on black, in the film's own date letters (Courier Prime Bold, gold, the tight grainy glow)
kit("S16-delhi", 10.0, ("29 AUGUST 2000", "DAY 31 / 108")); f = os.path.join(OUT, "S16-delhi", "index.html"); h = open(f, encoding="utf-8").read(); z = 'tl.set({}, {}, 10.0000);'; assert h.count(z) == 1 and h.count("</head>") == 1
h = h.replace("</head>", "<style>html, body, #root { background: #000 !important; } .dateback, .days { display: none !important; } .neon { left: 0; width: 1920px; top: 500px; text-align: center; font-size: 78px; opacity: 0; }</style>\n</head>")
open(f, "w", encoding="utf-8").write(h.replace(z, 'tl.to(".neon", {opacity: 1, duration: .8, ease: "power1.out"}, 1.0); tl.to(".neon", {opacity: 0, duration: 1.2, ease: "power1.in"}, 4.6); ' + z))
