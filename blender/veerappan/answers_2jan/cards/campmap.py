"""Scene 67: the camp map with its words (test still)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; J = json.load(open(S + "campmap/full.json")); kx, ky, _ = J["KAMAGERE"]; gx, gy, _ = J["GUNDAL"]
ring = J["ring"]; cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring); R = [(cx + (x - cx) * 1.25, cy + (y - cy) * 1.25) for x, y in ring]
el = f'<ellipse cx="{gx - 6:.0f}" cy="{gy + 4:.0f}" rx="128" ry="45" ATTR/>'      # the exact place inside the area isn't known: a soft zone, no dot
# the line between them, a soft arc over the land
ax, ay = kx + 62, ky - 34; bx, by = gx - 138, gy + 12; mx, my = (ax + bx) / 2, (ay + by) / 2 - 62
svg = f'''<svg style="left:0;top:0" width="1920" height="1080"><defs><filter id="zg" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="9"/></filter><radialGradient id="zf"><stop offset="0" stop-color="#6FC9BB" stop-opacity=".62"/><stop offset=".65" stop-color="#397F78" stop-opacity=".46"/><stop offset="1" stop-color="#397F78" stop-opacity=".30"/></radialGradient></defs>
{el.replace("ATTR", 'fill="#6FC9BB" opacity=".30" filter="url(#zg)"')}{el.replace("ATTR", 'fill="url(#zf)" stroke="#9FE3D7" stroke-width="2" stroke-opacity=".8"')}
<path d="M{ax} {ay} Q{mx} {my} {bx} {by}" fill="none" stroke="#FF982E" stroke-width="9" opacity=".28" filter="url(#zg)"/><path d="M{ax} {ay} Q{mx} {my} {bx} {by}" fill="none" stroke="#FFD69A" stroke-width="3.2" stroke-dasharray="2 13" stroke-linecap="round"/></svg>'''
nb = 'font:30px/1 "Special Elite";color:#F2F0E9;white-space:pre'
def box(x, y, html, w=""): return f'<div class="box" style="left:{x}px;top:{y}px;padding:11px 18px 9px;{w}">{html}</div>'
mid = (ax + 2 * mx + bx) / 4, (ay + 2 * my + by) / 4
red = f'<div class="pl" style="left:{kx-10:.0f}px;top:{ky-12:.0f}px"><div class="nm" style="font-size:20px;padding:0;width:20px;height:24px"></div></div>'
D = {"camp": svg + red + box(kx - 84, ky + 62, f'<div style=\'{nb}\'>Kamagere</div>') + box(mid[0] - 46, mid[1] - 64, f'<div style=\'{nb};font-size:34px;color:#FFD69A\'>6 km</div>')
     + f'<div class="box" style="left:{gx+150:.0f}px;top:{gy-176:.0f}px"><div class="nm">Task force camp</div><div class="rl" style="font-size:31px;color:#F2F0E9">200 men</div></div>'
     + f'<svg style="left:0;top:0" width="1920" height="1080"><path d="M{gx+74:.0f} {gy-20:.0f} L{gx+150:.0f} {gy-72:.0f}" stroke="rgba(242,240,233,.75)" stroke-width="2"/></svg>'}
out = S + "cards/v9/map67"; K.render(D, out); K.put(S + "campmap/full.png", out + "/camp.png", out + "/camp_mix.png"); print("ok")
