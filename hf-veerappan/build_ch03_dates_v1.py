"""Veerappan Chapter III: the date layers that were still missing (Mac, 2026-12-24), in the film's own gold date letters. See-through, 24 fps.
  S08-years      28 s, over CH03_S08_jail-wall_seasons: 1996, 1997, 1998, 1999, each on its word (0.5, 10.1, 14.6, 15.8 s after the shot starts)
  CH10S06-29aug   8 s, over the camps map when it comes back at the end: 29 AUGUST 2000, DAY 31 / 108 (the map's own date layer says 2 August)
  SW2-counter     4 s, the switch out of the flashback: the page before it shows 2001, so the film winds BACK a year: 2001, 2000, PLAY
  python -I build_ch03_dates_v1.py       then render_ch03_dates_mac.sh"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.dirname(HERE)
for p in (os.path.join(MO, "_kit"), HERE, os.path.join(MO, "blender", "veerappan", "flashback", "switch")): sys.path.insert(0, p)
import acv_cards, acv_routes as R, switch_timeline as TL
import build_switch_counter_v1 as SW
OUT = os.path.join(HERE, "ch03-pages"); YEARS = [(1996, .5), (1997, 10.1), (1998, 14.6), (1999, 15.8)]
def kit(name, frames, date=None, under=(), top=(), css=""):
    o = os.path.join(OUT, name); tr = os.path.join(o, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": frames, "pos": {}}, open(os.path.join(tr, "x_track.json"), "w"))
    acv_cards.build([dict(shot="x", date=bool(date), pins=[], under=list(under), over=[], top=list(top))], tr, o, cards_only=True, date=date, fps=24, title=f"Veerappan CH03 {name} (build_ch03_dates_v1.py)", extra_css=R.CSS + R.theme_css("final") + css)
    print(name, frames, "frames"); return os.path.join(o, "index.html")
def swap(f, pairs):
    h = open(f, encoding="utf-8").read()
    for a, b in pairs: assert h.count(a) == 1, a; h = h.replace(a, b)
    open(f, "w", encoding="utf-8").write(h)
f = kit("S08-years", 672, ("1996", "x"), css="\n.days { display: none !important; }\n")
swap(f, [('<div class="neon">1996</div>', "".join(f'<div class="neon yr" id="y{y}" style="opacity:0">{y}</div>' for y, _ in YEARS)),
         ('tl.set({}, {}, 28.0000);', "".join(f'tl.to("#y{y}", {{opacity: 1, duration: .35, ease: "power1.out"}}, {t}); ' + (f'tl.to("#y{YEARS[i - 1][0]}", {{opacity: 0, duration: .2, ease: "power1.in"}}, {t - .12:.2f}); ' if i else "") for i, (y, t) in enumerate(YEARS)) + 'tl.set({}, {}, 28.0000);')])
kit("CH10S06-29aug", 192, ("29 AUGUST 2000", "DAY 31 / 108"))
E = TL.ease; T = [TL.F(.18 + .06 * i, 2001, "pause", op=E(i / 4)) for i in range(6)] + [TL.F(1, 2001, "rew") for i in range(20)] + [TL.F(1, 2000, "rew") for i in range(28)]
T += [TL.F(0, 2000, "play", op=1 - E((i - 30) / 12)) for i in range(96 - len(T))]; assert len(T) == 96
from build_fb1_overlays_v1 import CSS
kit("SW2-counter", 96, None, [R.track_runtime(), SW.layer(T)], [R.track_kick()], CSS + SW.SW_CSS)
