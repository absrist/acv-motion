"""Veerappan: the flashback switch's COUNTER layer, icon + year top left, in the film's real gold date style (22 Dec 2026).
The triangle is the one in the channel's logo. Timing: blender/veerappan/flashback/switch/switch_timeline.py
  python -I build_switch_counter_v1.py  -> switch-ov/SWITCH_FB<n>_<in|back>_counter_v1/index.html
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.dirname(HERE)
for p in (os.path.join(MO, "_kit"), HERE, os.path.join(MO, "blender", "veerappan", "flashback", "switch")): sys.path.insert(0, p)
import acv_cards, acv_routes as R, switch_timeline as TL  # noqa: E402
from build_fb1_overlays_v1 import CSS  # noqa: E402
s = 34.; tri = lambda x, d: (f"M{x + s * .86:.1f} 0V{s}L{x:.1f} {s / 2}Z" if d < 0 else f"M{x:.1f} 0V{s}L{x + s * .86:.1f} {s / 2}Z")
ICON = dict(rew=tri(0, -1) + tri(s * .92, -1), ff=tri(0, 1) + tri(s * .92, 1), play=tri(s * .46, 1), pause=f"M{s * .5} 0H{s * .74}V{s}H{s * .5}ZM{s * 1.05} 0H{s * 1.29}V{s}H{s * 1.05}Z")
SW_CSS = """
.swi { position: absolute; left: 30px; top: 17px; width: 150px; height: 114px; overflow: visible; filter: url(#acvGlowDate); }
.swi path { fill: #FFD49A; stroke: #FFA238; stroke-width: 1.3px; stroke-linejoin: round; }
"""


def layer(T):
    def lay(sid, t0, fps):
        g = f"{sid}sw"; V = [[f["txt"], f["icon"], round(f["slide"], 4), round(f["op"], 4), round(f["ic"], 4)] for f in T]
        html = (f'<div id="{g}" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><div class="dateback"></div>'
                f'<svg class="swi" id="{g}i" viewBox="-40 -40 150 114"><path id="{g}p" d=""/></svg><div class="fbn" id="{g}n"></div></div>')
        js = [f"{{ const V = {json.dumps(V, separators=(',', ':'))}, I = {json.dumps(ICON)}; const q = (k) => document.getElementById('{g}' + k); "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: V.length, fps: {fps}, draw: (k) => {{ const v = V[k]; q('n').textContent = v[0]; q('p').setAttribute('d', I[v[1]]); "
              "q('i').style.opacity = v[4]; q('n').style.transform = 'translateX(' + 88 * v[2] + 'px)'; q('').style.opacity = v[3]; } }); }"]
        return html, js
    return lay


if __name__ == "__main__":
    for n in TL.YEARS:
        for way in ("in", "back"):
            T = TL.get(n, way); name = f"SWITCH_FB{n}_{way}_counter_v1"; proj = os.path.join(HERE, "switch-ov", name); tr = os.path.join(proj, "tracks"); os.makedirs(tr, exist_ok=True)
            json.dump({"frames": len(T), "pos": {}}, open(os.path.join(tr, name + "_track.json"), "w"))
            sc = dict(shot=name, date=False, pins=[], under=[R.track_runtime(), layer(T)], over=[], top=[R.track_kick()])
            _, total = acv_cards.build([sc], tr, proj, cards_only=True, date=None, fps=24, title=f"Veerappan {name} (build_switch_counter_v1.py)", extra_css=R.CSS + R.theme_css("final") + CSS + SW_CSS)
            print(name, len(T), "frames", round(total, 2), "s")
