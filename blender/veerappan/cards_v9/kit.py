"""The look of the new cards (2 Jan 2027): every function gives HTML for a see-through 1920 x 1080 layer, in the film's own letters and colours."""
import os, sys, json, subprocess, html
MO = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion"; sys.path.insert(0, MO + "/_kit")
import acv_routes as R
FO = "file:///" + MO + "/_kit/look-v1/fonts/"; HERE = os.path.dirname(os.path.abspath(__file__)); NODE = "C:/Program Files/nodejs/node.exe"
CSS = f"""@font-face {{ font-family: "Special Elite"; src: url("{FO}SpecialElite-Regular.ttf"); }} @font-face {{ font-family: "Courier Prime"; font-weight: 700; src: url("{FO}CourierPrime-Bold.ttf"); }} @font-face {{ font-family: "Courier Prime"; font-weight: 400; src: url("{FO}CourierPrime-Regular.ttf"); }}
html, body {{ margin: 0; background: transparent; }} #r {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }} #r > * {{ position: absolute; }}
.date {{ left: 74px; top: 56px; font: 700 50px/1 "Courier Prime"; letter-spacing: .06em; white-space: pre; color: #FFD49A; -webkit-text-stroke: 1.3px #FFA238; filter: url(#acvGlowDate); }}
.day {{ right: 72px; top: 62px; font: 700 30px/1 "Courier Prime"; letter-spacing: .10em; white-space: pre; color: #FFD49A; -webkit-text-stroke: 1px #FFA238; filter: url(#acvGlowDay); }}
.dback {{ inset: 0; background: radial-gradient(ellipse at 13% 14%, rgba(5,9,8,.50) 0%, rgba(5,9,8,.22) 40%, rgba(0,0,0,0) 66%); }}
.box {{ background: rgba(17,25,23,.90); border: 1.5px solid rgba(242,240,233,.42); border-radius: 4px; box-shadow: 0 4px 18px rgba(0,0,0,.42); padding: 18px 28px 15px; }}
.nm {{ font: 46px/1.08 "Special Elite"; letter-spacing: .01em; color: #F2F0E9; white-space: pre; }} .rl {{ font: 700 25px/1.2 "Courier Prime"; letter-spacing: .085em; color: #B9BBB5; margin-top: 9px; white-space: pre; text-transform: uppercase; }}
.pl .nm {{ font-size: 42px; padding-left: 40px; position: relative; }} .pl .rl {{ padding-left: 40px; }} .pl .nm::before {{ content: ""; position: absolute; left: 4px; top: .36em; width: 13px; height: 13px; border-radius: 50%; background: radial-gradient(circle at 50% 50%, #fff 0%, #fff3ec 20%, #ff9a80 40%, #ff3a26 64%, #d8160c 100%); box-shadow: 0 0 0 1px rgba(70,0,0,.30), 0 0 5px 2px rgba(255,50,32,.95), 0 0 14px 5px rgba(255,36,20,.48); }} .pl .nm::after {{ content: ""; position: absolute; left: -6px; top: calc(.36em - 10px); width: 29px; height: 29px; border-radius: 50%; border: 2px solid rgba(255,58,38,.55); }}
.q {{ color: #F2F0E9; font: 54px/1.26 "Special Elite"; letter-spacing: .005em; white-space: pre; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); }} .q .m {{ position: absolute; transform: translateX(-100%); margin-left: -4px; }}
.w {{ font: 700 27px/1.25 "Courier Prime"; letter-spacing: .09em; color: #C3C5BF; white-space: pre; text-transform: uppercase; text-shadow: 0 0 1px #071C1A, 0 2px 8px rgba(7,28,26,.9); }} .w b {{ color: #F2F0E9; }} .ln {{ width: 64px; height: 3px; background: #F2F0E9; opacity: .75; border-radius: 2px; }}
.bk {{ font: 40px/1.2 "Special Elite"; color: #F2F0E9; }}"""
E = lambda s: html.escape(s, quote=False)
def date(t, day=None, back=True): return ('<div class="dback"></div>' if back else "") + f'<div class="date">{E(t)}</div>' + (f'<div class="day">{E(day)}</div>' if day else "")
def person(name, role, x=119, bottom=94, right=None): return f'<div class="box" style="{"right:%dpx" % right if right else "left:%dpx" % x};bottom:{bottom}px"><div class="nm">{E(name)}</div><div class="rl">{E(role)}</div></div>'
def place(name, sub="", x=119, bottom=94): return f'<div class="box pl" style="left:{x}px;bottom:{bottom}px"><div class="nm">{E(name)}</div>' + (f'<div class="rl">{E(sub)}</div>' if sub else "") + '</div>'
def shade(kind="left", a=.86): return {"left": f'<div style="inset:0;background:linear-gradient(90deg, rgba(4,9,8,{a}) 0%, rgba(4,9,8,{a*.86:.2f}) 30%, rgba(4,9,8,{a*.42:.2f}) 56%, rgba(4,9,8,0) 78%)"></div>',
    "low": f'<div style="inset:0;background:linear-gradient(0deg, rgba(4,9,8,{a}) 0%, rgba(4,9,8,{a*.80:.2f}) 26%, rgba(4,9,8,{a*.30:.2f}) 50%, rgba(4,9,8,0) 68%)"></div>'}[kind]
def quote(lines, who, when="", exact=True, x=150, top=None, bottom=None, sh="left", a=.86, size=54):
    """lines: the words, one entry for each line on screen. exact: quotation marks. who, when: under it."""
    L = [E(l) for l in lines]
    if exact: L[0] = '<span class="m">\u201c</span>' + L[0]; L[-1] += "\u201d"
    pos = f"bottom:{bottom}px" if bottom is not None else f"top:{top}px" if top is not None else "top:50%;transform:translateY(-50%)"
    return (shade(sh, a) if sh else "") + f'<div style="left:{x}px;{pos}"><div class="q" style="font-size:{size}px">' + "<br>".join(L) + f'</div><div class="ln" style="margin:26px 0 20px"></div><div class="w"><b>{E(who)}</b>' + (f'<br>{E(when)}' if when else "") + '</div></div>'
def quote_box(lines, who, x=119, bottom=94): return f'<div class="box" style="left:{x}px;bottom:{bottom}px;padding:22px 32px 18px"><div class="rl" style="margin:0 0 14px">{E(who)}</div><div class="nm" style="line-height:1.26;font-size:44px">' + "<br>".join(E(l) for l in lines) + '</div></div>'
def page(body): return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{R.GLOW_DEFS}<div id="r">{body}</div></body></html>'
def render(D, out):
    """D: {name: html body} -> out/name.png (see-through)"""
    os.makedirs(out, exist_ok=True); L = []
    for n, b in D.items(): p = f"{out}/{n}.html"; open(p, "w", encoding="utf-8").write(page(b)); L.append([p, f"{out}/{n}.png"])
    json.dump(L, open(out + "/list.json", "w")); r = subprocess.run([NODE, HERE + "/shot.mjs", out + "/list.json"], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[:600])
def put(bg, layer, out=None):
    import cv2, numpy as np
    a = cv2.imread(bg) if isinstance(bg, str) else bg; l = cv2.imread(layer, cv2.IMREAD_UNCHANGED).astype(np.float32); q = l[:, :, 3:] / 255; r = np.clip(a * (1 - q) + l[:, :, :3] * q + .5, 0, 255).astype(np.uint8)
    if out: cv2.imwrite(out, r)
    return r
