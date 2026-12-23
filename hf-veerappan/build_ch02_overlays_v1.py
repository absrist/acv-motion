"""Veerappan Chapter II "The Hut", see-through layers (PC, 2026-12-23), each in ch02-ov/<name>, rendered as .mov with alpha:
  S13-viewfinder   what a 1990s video camera writes in its finder: corner marks, REC, SP, battery, the tape's counter (white: old finders were black and white,
                   and red stays the pin on the map).  No date and no place in it: we don't know the hour of the taping.
  S00-chapter      the chapter card, II / THE HUT, typed
  S01-date, S01-calls, S05-days, S08-walk-end   made with the kit (theme "final")
  python build_ch02_overlays_v1.py"""
import os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LOOK = os.path.join(HERE, "..", "_kit", "look-v1"); OUT = os.path.join(HERE, "ch02-ov")
def page(name, dur, css, body, js):
    o = os.path.join(OUT, name); os.makedirs(o, exist_ok=True); shutil.copytree(os.path.join(LOOK, "fonts"), os.path.join(o, "assets", "fonts"), dirs_exist_ok=True)
    for f in ("package.json", "hyperframes.json"): shutil.copy(os.path.join(LOOK, f), o)
    fonts = "\n".join(l for l in open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read().splitlines() if l.startswith("@font-face"))
    open(os.path.join(o, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan CH02 {name} (build_ch02_overlays_v1.py) --><style>{fonts}
html, body {{ margin: 0; background: transparent; }} #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }} .layer {{ position: absolute; inset: 0; }}
{css}</style></head><body><div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{dur}" data-layout-allow-overlap><div id="s0" class="layer clip" data-start="0" data-duration="{dur}" data-track-index="1">{body}</div></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {dur}); window.__timelines["main"] = tl;
</script></body></html>'''); print(name, dur)

D = 40.0                                                         # 38 s + 1 s at both ends
page("S13-viewfinder", D, """
.vf { font-family: "Courier Prime"; font-weight: 700; font-size: 40px; letter-spacing: .06em; color: #E5E3DC; opacity: .86; text-shadow: 0 0 1px #071C1A, 0 2px 5px rgba(7,28,26,.75), 0 0 14px rgba(229,227,220,.22); position: absolute; white-space: pre; }
.c { position: absolute; width: 74px; height: 54px; border: 0 solid rgba(229,227,220,.62); filter: drop-shadow(0 1px 2px rgba(7,28,26,.7)); }
.tl { left: 118px; top: 92px; border-width: 4px 0 0 4px; } .tr { right: 118px; top: 92px; border-width: 4px 4px 0 0; } .bl { left: 118px; bottom: 92px; border-width: 0 0 4px 4px; } .br { right: 118px; bottom: 92px; border-width: 0 4px 4px 0; }
.dot { position: absolute; left: 172px; top: 144px; width: 22px; height: 22px; border-radius: 50%; background: #E5E3DC; box-shadow: 0 0 12px rgba(229,227,220,.35), 0 1px 4px rgba(7,28,26,.8); }
.bat { position: absolute; right: 176px; top: 142px; width: 58px; height: 25px; border: 3px solid rgba(229,227,220,.86); border-radius: 4px; box-shadow: 0 1px 4px rgba(7,28,26,.6); } .bat:after { content: ""; position: absolute; right: -10px; top: 6px; width: 5px; height: 13px; background: rgba(229,227,220,.86); }
.bat i { position: absolute; top: 4px; bottom: 4px; width: 13px; background: rgba(229,227,220,.86); } .sc { position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(7,28,26,.16) 0 1px, rgba(7,28,26,0) 1px 3px); }
.vg { position: absolute; inset: 0; background: radial-gradient(ellipse 74% 76% at 50% 50%, rgba(7,28,26,0) 62%, rgba(7,28,26,.62) 100%); }
""", '<div class="vg"></div><div class="sc"></div><div class="c tl"></div><div class="c tr"></div><div class="c bl"></div><div class="c br"></div><div class="dot" id="dot"></div><div class="vf" style="left:210px;top:134px">REC</div><div class="vf" style="left:172px;bottom:134px">SP</div><div class="vf" id="tc" style="right:172px;bottom:134px">0:00:00</div><div class="bat"><i style="left:5px"></i><i style="left:22px"></i><i id="b3" style="left:39px"></i></div>',
f"""for (let t = 0; t < {D}; t += 1) {{ tl.set("#dot", {{opacity: .95}}, t); tl.set("#dot", {{opacity: .12}}, t + .5); }}
// the counter jumps ahead twice: 2 hours of talking, a few minutes of tape
const cut = [[0, 134], [14, 811], [27, 1586]];
for (let t = 0; t < {D}; t += 1) {{ let b = cut[0]; for (const c of cut) if (t >= c[0]) b = c; const s = b[1] + t - b[0]; tl.set("#tc", {{textContent: Math.floor(s / 3600) + ":" + String(Math.floor(s / 60) % 60).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0")}}, t); }}
tl.set("#b3", {{opacity: 0}}, 27);""")

# the chapter card, over the hut in the rain (S04's first seconds): typed, as Chapter I's title is typed on the cassette's label. Off-white: gold stays for dates
T = "THE HUT"
page("S00-chapter", 10.0, """
.ch { position: absolute; left: 1130px; width: 640px; text-align: center; color: #F2F0E9; white-space: pre; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); }
#num { top: 178px; font-family: "Courier Prime"; font-weight: 700; font-size: 46px; letter-spacing: .10em; opacity: 0; } #rule { position: absolute; left: 1406px; top: 252px; width: 88px; height: 2px; background: #D8D7D1; opacity: 0; box-shadow: 0 1px 6px rgba(7,28,26,.8); }
#ttl { top: 278px; font-family: "Special Elite"; font-size: 104px; letter-spacing: .05em; } #ttl span { opacity: 0; }
""", '<div id="card" class="layer"><div class="ch" id="num">II</div><div id="rule"></div><div class="ch" id="ttl">' + "".join(f'<span id="k{i}">{c}</span>' for i, c in enumerate(T)) + '</div></div>',
"""tl.to("#num", {opacity: 1, duration: .6, ease: "power1.out"}, 1.0); tl.to("#rule", {opacity: .8, duration: .6, ease: "power1.out"}, 1.3);
[1.90, 2.08, 2.22, 2.40, 2.66, 2.82, 3.02].forEach((t, i) => tl.set("#k" + i, {opacity: 1}, t));
tl.to("#card", {opacity: 0, duration: 1.1, ease: "power1.in"}, 8.0);""")

# ---------------------------------------------------------------- dates, days, calls: the film's own kit (theme "final": gold for the date and the day only)
import json; sys.path.insert(0, os.path.join(HERE, "..", "_kit"))
import acv_cards, acv_routes as R
def days(vals):
    """the DAY counter, one step at a time: [(seconds, day)]"""
    def lay(sid, t0, fps):
        h = "".join(f'<div class="tag small days" id="{sid}n{d}" style="opacity:0"><div class="row"><div class="edge"></div><span class="t">DAY {d} / 108</span></div></div>' for _, d in vals); js = []
        for k, (t, d) in enumerate(vals):
            if k: js.append(f'tl.set("#{sid}n{vals[k - 1][1]}", {{opacity: 0}}, {t0 + t:.4f}); tl.set("#{sid}n{d}", {{opacity: 1}}, {t0 + t:.4f});')
            else: js.append(f'tl.to("#{sid}n{d}", {{opacity: 1, duration: .5, ease: "power1.out"}}, {t0 + t:.4f});')
        return '<div class="dateback" style="transform:scaleX(-1)"></div>' + h, js
    return lay
def calls(x, y, vals, sub, t_sub):
    """1 box, 1 number that climbs: [(seconds, calls)], then whose count it is"""
    def lay(sid, t0, fps):
        g = f"{sid}cl"; h = f'<div class="ecard" id="{g}" style="left:{x}px;top:{y}px;opacity:0;min-width:236px;text-align:center"><div class="et" id="{g}n">1 call</div><div class="es" id="{g}s" style="opacity:0">{sub}</div></div>'
        js = [f'tl.to("#{g}", {{opacity: 1, duration: .4, ease: "power1.out"}}, {t0 + vals[0][0]:.4f});', f'tl.to("#{g}s", {{opacity: 1, duration: .5, ease: "power1.out"}}, {t0 + t_sub:.4f});']
        js += [f'tl.set("#{g}n", {{textContent: "{n} call{"s" if n > 1 else ""}"}}, {t0 + t:.4f});' for t, n in vals]; return h, js
    return lay
def kit(name, dur, date=None, top=()):
    o = os.path.join(OUT, name); tr = os.path.join(o, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": int(dur * 24), "pos": {}}, open(os.path.join(tr, "x_track.json"), "w"))
    acv_cards.build([dict(shot="x", date=bool(date), pins=[], under=[], over=[], top=list(top))], tr, o, cards_only=True, date=date, fps=24, title=f"Veerappan CH02 {name} (build_ch02_overlays_v1.py)", extra_css=R.CSS + R.theme_css("final")); print(name, dur)
kit("S01-date", 13.0, ("31 JULY 2000", "DAY 2 / 108"))
kit("S01-calls", 16.0, None, [calls(1330, 300, [(1.0, 1), (4.2, 2), (5.6, 3)] + [(6.6 + i * .42, 4 + i) for i in range(10)], "By Gopal's count", 11.6)])
kit("S05-days", 24.0, None, [days([(.5, 4), (8.9, 5), (15.9, 6), (22.4, 7)])])
kit("S08-walk-end", 14.0, None, [R.ecard("w1", 1848, 132, "4 days on foot", start=1.0, out=6.4), R.ecard("w2", 1848, 132, "400 metres away", start=7.0)])
