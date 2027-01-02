"""The card layouts of version 9 (approved as stills on the answers page, 2 Jan 2027): every function gives HTML for a see-through 1920 x 1080 layer. Basis: kit.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit as K; from kit import date, person, place, quote, E
import cv2, numpy as np
sm = lambda t: t * t * (3 - 2 * t)
def shade(kind="left", a=.86, w=78):
    n = 14; st = ", ".join(f"rgba(4,9,8,{a * (1 - sm(i / (n - 1))):.3f}) {w * i / (n - 1):.1f}%" for i in range(n)); d = {"left": "90deg", "low": "0deg", "right": "270deg", "top": "180deg"}[kind]; return f'<div style="inset:0;background:linear-gradient({d}, {st})"></div>'
K.shade = shade
K.CSS = K.CSS.replace('.rl {{ font: 700 25px/1.2'.replace("{{","{"), '.rl { font: 700 27px/1.2')
K.CSS += """.bn { font: 190px/.92 "Special Elite"; color:#F2F0E9; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); white-space:pre; } .bl { font:700 30px/1.28 "Courier Prime"; letter-spacing:.09em; text-transform:uppercase; color:#F2F0E9; white-space:pre; text-shadow:0 0 1px #071C1A, 0 2px 8px rgba(7,28,26,.9); } .bl.s { color:#C3C5BF; }
.yr { font:700 46px/1 "Courier Prime"; letter-spacing:.05em; color:#FFD49A; -webkit-text-stroke:1.1px #FFA238; filter:url(#acvGlowDate); white-space:pre; } .yt { font:42px/1.16 "Special Elite"; color:#F2F0E9; white-space:pre; text-shadow:0 0 1px #071C1A, 0 2px 8px rgba(7,28,26,.9); } .dim { opacity:.46; }
.sl { font:700 27px/1.2 "Courier Prime"; letter-spacing:.09em; text-transform:uppercase; color:#D3D4CE; white-space:pre; text-shadow:0 0 1px #071C1A, 0 2px 8px rgba(7,28,26,.9); } .sw { font:52px/1.24 "Special Elite"; color:#F2F0E9; white-space:pre; text-shadow:0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); margin-top:10px; }
.fd { font:700 26px/1 "Courier Prime"; letter-spacing:.09em; color:#FFD49A; text-shadow:0 0 8px rgba(255,150,50,.55); margin-bottom:12px; white-space:pre; } .ft { font:40px/1.28 "Special Elite"; color:#F2F0E9; white-space:pre; }
.fm .t { font:54px/1.14 "Special Elite"; color:#F2F0E9; white-space:pre; } .fm .r { font:700 25px/1.42 "Courier Prime"; letter-spacing:.07em; color:#C3C5BF; white-space:pre; margin-top:12px; } .fm .r b { color:#F2F0E9; }"""
def big(n, lines, x=120, y=400, size=190): return f'<div style="left:{x}px;top:{y}px"><div class="bn" style="font-size:{size}px">{E(n)}</div>' + "".join(f'<div class="bl{" s" if i and len(lines) > 1 and l.startswith("~") else ""}" style="margin-top:{14 if not i else 0}px">{E(l.lstrip("~"))}</div>' for i, l in enumerate(lines)) + '</div>'
def steps(rows, x=150, y=250, cur=None, gap=34, yw=190):
    cur = len(rows) - 1 if cur is None else cur; h = "".join(f'<div class="{"dim" if i < cur else ""}" style="display:flex;align-items:baseline;margin-bottom:{gap}px"><div class="yr" style="width:{yw}px">{E(a)}</div><div class="yt">{"<br>".join(E(q) for q in b.split("|"))}</div></div>' for i, (a, b) in enumerate(rows) if i <= cur); return f'<div style="left:{x}px;top:{y}px">{h}</div>'
def point(px, py, x, y, name, sub="", ax=None, ay=None, red=False):
    """a name box at x, y (its top left) with a thin line from ax, ay (its edge) to the person at px, py"""
    ax = x + 60 if ax is None else ax; ay = y + 118 if ay is None else ay
    return f'<svg style="left:0;top:0" width="1920" height="1080"><path d="M{ax} {ay} L{px} {py}" stroke="rgba(6,12,11,.55)" stroke-width="5"/><path d="M{ax} {ay} L{px} {py}" stroke="rgba(242,240,233,.85)" stroke-width="2.2"/><circle cx="{px}" cy="{py}" r="6" fill="#F2F0E9" stroke="rgba(6,12,11,.6)" stroke-width="1.5"/></svg>' + f'<div class="box" style="left:{x}px;top:{y}px;{"border-color:rgba(226,70,50,.85);" if red else ""}"><div class="nm" style="font-size:42px;{"color:#FF8A72;" if red else ""}">{E(name)}</div>' + (f'<div class="rl">{E(sub)}</div>' if sub else "") + '</div>'
def stmt(who, lines, x=150, y=300, size=52, dim=False): return f'<div class="{"dim" if dim else ""}" style="left:{x}px;top:{y}px"><div class="sl">{E(who)}</div><div class="sw" style="font-size:{size}px">' + "<br>".join(E(l) for l in lines) + '</div></div>'
def words(lines, x=150, y=300, size=52, dims=()): return f'<div style="left:{x}px;top:{y}px">' + "".join(f'<div class="sw {"dim" if i in dims else ""}" style="font-size:{size}px;margin-top:{0 if not i else 22}px">{E(l)}</div>' for i, l in enumerate(lines)) + '</div>'
def fact(dt, lines, x=119, y=None, bottom=94, w=None, dim=False): return f'<div class="box {"dim" if dim else ""}" style="left:{x}px;{"top:%dpx" % y if y is not None else "bottom:%dpx" % bottom};{"width:%dpx" % w if w else ""}"><div class="fd">{E(dt)}</div><div class="ft">' + "<br>".join(E(l) for l in lines) + '</div></div>'
def ptop(name, role, x=119, top=160): return f'<div class="box" style="left:{x}px;top:{top}px"><div class="nm">{E(name)}</div><div class="rl">{E(role)}</div></div>'
def film(yr, title, rows, x=119, y=250, size=54): return f'<div class="box fm" style="left:{x}px;top:{y}px;padding:22px 32px 20px"><div class="fd">{E(yr)}</div><div class="t" style="font-size:{size}px">{E(title)}</div><div class="r">' + "<br>".join(r if "<b>" in r else E(r) for r in rows) + '</div></div>'
b_ = lambda t: f"<b>{E(t)}</b>"
def num(n): return f'<div style="right:74px;bottom:58px;font:700 30px/1 &quot;Courier Prime&quot;;letter-spacing:.06em;color:#D8D7D1;text-shadow:0 0 1px #071C1A,0 2px 8px rgba(7,28,26,.95),0 0 18px rgba(7,28,26,.8)">[{n}]</div>'
def dark(a): return f'<div style="inset:0;background:rgba(4,9,8,{a})"></div>'
def label(t): return f'<div style="left:119px;bottom:94px;font:34px/1.2 &quot;Special Elite&quot;;letter-spacing:.05em;color:#F2F0E9;white-space:pre;text-shadow:0 0 1px #071C1A,0 2px 8px rgba(7,28,26,.95),0 0 26px rgba(7,28,26,.8)">{E(t)}</div>'
def namebox(name, sub, x, y, red=False): return f'<div class="box" style="left:{x}px;top:{y}px;{"border-color:rgba(226,70,50,.85);" if red else ""}"><div class="nm" style="font-size:42px;{"color:#FF8A72;" if red else ""}">{E(name)}</div>' + (f'<div class="rl">{E(sub)}</div>' if sub else "") + '</div>'      # its line is drawn per picture (track)
def qright(lines, who, when="", exact=True, x=1010, size=50, a=.95, w=92):
    L = [E(l) for l in lines]
    if exact: L[0] = '<span class="m">\u201c</span>' + L[0]; L[-1] += "\u201d"
    return shade("right", a, w) + f'<div style="left:{x}px;top:50%;transform:translateY(-50%)"><div class="q" style="font-size:{size}px">' + "<br>".join(L) + f'</div><div class="ln" style="margin:26px 0 20px"></div><div class="w"><b>{E(who)}</b>' + (f'<br>{E(when)}' if when else "") + '</div></div>'
def huge(t, who, x=120, y=400, size=112): return f'<div style="left:{x}px;top:{y}px"><div class="q" style="font-size:{size}px">{E(t)}</div><div class="ln" style="margin:20px 0 20px"></div><div class="w">' + "<br>".join(f"<b>{E(q)}</b>" if not i else E(q) for i, q in enumerate(who)) + '</div></div>'
def row(a, b, x=150, y=300, yw=190): return f'<div style="left:{x}px;top:{y}px"><div style="display:flex;align-items:baseline"><div class="yr" style="width:{yw}px">{E(a)}</div><div class="yt">{"<br>".join(E(q) for q in b.split("|"))}</div></div></div>'
def three(title, R): return f'<div class="box" style="left:119px;bottom:94px;padding:22px 34px 20px"><div class="fd">{title}</div>' + "".join(f'<div style="display:flex;align-items:baseline;margin-top:12px"><div class="nm" style="font-size:40px;width:390px">{a}</div><div class="rl" style="margin:0">{b}</div></div>' for a, b in R) + '</div>'
def date2(a, b, day=None): return f'<div class="date" style="left:44px;line-height:1.16">{E(a)}<br>{E(b)}</div>' + (f'<div class="day">{E(day)}</div>' if day else "")      # beside a page that fills the top left corner
