"""Tear-off wall calendar (Kannada Klub, Naaleyinda, Dec 30 2026). Every picture is one day's page. At the cut the page is torn off the
tin binding, swings and falls, and the next day is already lying under it. Words are printed on the page's own paper.
Real rule of an Indian wall calendar: Sundays (and given days) are printed in red."""
import datetime, math, os, random
from story_kit import Page
DAY = ["ಸೋಮವಾರ", "ಮಂಗಳವಾರ", "ಬುಧವಾರ", "ಗುರುವಾರ", "ಶುಕ್ರವಾರ", "ಶನಿವಾರ", "ಭಾನುವಾರ"]
MON = ["ಜನವರಿ", "ಫೆಬ್ರವರಿ", "ಮಾರ್ಚ್", "ಏಪ್ರಿಲ್", "ಮೇ", "ಜೂನ್", "ಜುಲೈ", "ಆಗಸ್ಟ್", "ಸೆಪ್ಟೆಂಬರ್", "ಅಕ್ಟೋಬರ್", "ನವೆಂಬರ್", "ಡಿಸೆಂಬರ್"]
PAPER = dict(c="#f5eedb", p="#f6d6cf", m="#d3e8d6", b="#d0e2ec", y="#f9e08e", w="#fbfaf6", r="#c6142b", n="#16254a")
RED, INK = "#c6142b", "#16254a"
CSS = """@font-face{font-family:NK;src:url("assets/fonts/NotoSansKannada.ttf");font-weight:100 900;font-stretch:62.5% 100%}
@font-face{font-family:OV;src:url("assets/fonts/Overpass.ttf");font-weight:100 900}
.pg{position:absolute;inset:0;overflow:hidden}.pg img{width:100%;height:100%;object-fit:cover;display:block}
.pn{position:absolute;overflow:hidden}.pn:after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(3deg,#0000 0 5px,#6b4a1a09 5px 6px),radial-gradient(ellipse at 50% 40%,#fff3,#7a551a22);pointer-events:none}
.ph{position:absolute;overflow:hidden}.ph .cam{position:absolute;inset:0}
.dt{position:absolute;font-family:OV,NK;line-height:1}.dt .no{font-family:OV;font-weight:900;letter-spacing:-.05em;line-height:.76;display:block}
.dt .wk{font-family:NK;font-weight:800;display:flex;justify-content:space-between;align-items:center;white-space:nowrap}
.tg{display:inline-block;font-family:NK;font-weight:900;color:#fff;border-radius:6px;padding:.3em .42em .16em;line-height:1}
.ly{position:absolute;font-family:NK;font-weight:900;font-stretch:86%;line-height:1.17;white-space:nowrap}.ly .w{display:inline-block;white-space:pre;transform-origin:0 80%}
.bar{position:absolute;left:0;right:0;top:0;background:linear-gradient(180deg,#5d0f18,#a11c2b 30%,#7c1420 75%,#3f0a10);box-shadow:0 6px 14px #0009}
.bar i{position:absolute;top:50%;width:15px;height:15px;margin:-8px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,#a9adb3 45%,#4e5358)}
"""


def rag(w, h, seed, amp=15, step=26, top=0):
    """a page whose top edge was torn along the binding"""
    r = random.Random(seed); P = []; x = 0
    while x < w: P.append(f"{x}px {top + r.uniform(0, amp):.0f}px"); x += step * r.uniform(.5, 1.5)
    return "polygon(" + ",".join(P + [f"{w}px {top + amp / 2:.0f}px", f"{w}px {h}px", f"0px {h}px"]) + ")"


class Cal(Page):
    BAR = 44
    def __init__(self, *a, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.k = 0

    def ly(self, rows, x, y, size, col, red, align="left", w=None, lead=.05, out=None):
        i = self.uid("t"); L = []
        for r in rows:
            R = []
            for q in r:
                j = self.uid("w"); c = {"r": red, "y": "#ffd400", "w": "#fff"}.get(q[2] if len(q) > 2 else "", col)
                R.append(f'<span class="w" id="{j}" style="color:{c}">{q[0]}</span>')
                self.tw("#" + j, {"opacity": 0, "scale": 1.5, "rotation": -4}, {"opacity": 1, "scale": 1, "rotation": 0}, q[1] - lead, .15, "power3.in")  # stamped on
            L.append(" ".join(R))
        ww = f"width:{w}px;text-align:{align};" if w else ""
        return f'<div class="ly" id="{i}" style="left:{x}px;top:{y}px;font-size:{size}px;{ww}">{"<br>".join(L)}</div>'

    def date(self, d, tag, x, y, w, no, col, wk=40, tagcol=RED, small=False):
        n = f'<span class="no" style="font-size:{no}px;color:{col}">{d.day}</span>'
        t = f'<span class="tg" style="background:{tagcol};font-size:{wk * (1.0 if small else 1.05):.0f}px">{tag}</span>'
        mon = f'<span>{MON[d.month - 1]}</span>'
        return (f'<div class="dt" style="left:{x}px;top:{y}px;width:{w}px"><div class="wk" style="font-size:{wk}px;color:{col};margin-bottom:{wk * .55:.0f}px"><span>{DAY[d.weekday()]}</span>{"" if small else t}</div>{n}'
                f'<div class="wk" style="font-size:{wk * (1 if small else 1.15):.0f}px;color:{col};margin-top:{wk * .5:.0f}px">{mon}{t if small else ""}</div></div>')

    def page(self, img, a, b, inner, photo, cam=(1, 1.07, 50, 50, 0, 0), pos="50% 50%", tear=.5, last=False, first=False, side=1, quiet=False):
        """photo=(x,y,w,h) where the picture lies on the page; inner = paper panels, date, words"""
        W, H = self.W, self.H; under = 0 if first else (.05 if quiet else .05)
        v = self.vis(a - under, b if last else b + tear)
        if not v: return
        i = self.uid("s"); self.k += 1; x, y, w, h = photo
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.k % 3}" style="inset:0;z-index:{400 - self.k};overflow:visible">'
                         f'<div class="in" style="overflow:visible;filter:drop-shadow(0 8px 26px #000a)"><div class="pg" style="background:#f5eedb;clip-path:{rag(W, H, self.k, top=self.BAR - 22)}">'
                         f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="cam" style="transform-origin:{cam[2]}% {cam[3]}%"><img src="assets/img/{img}" style="object-position:{pos}"></div></div>{inner}</div></div></div>')
        self.tw(f"#{i} .cam", dict(scale=cam[0], x=0, y=0), dict(scale=cam[1], x=cam[4], y=cam[5]), a, b + tear - a, "none")
        if not last:  # rip: one side lets go first, then the page swings and drops
            s = side; t = b - self.t0
            self.js.append(f'tl.set("#{i} .in",{{transformOrigin:"{100 if s > 0 else 0}% 0%"}},0);')
            self.js.append(f'tl.fromTo("#{i} .in",{{rotation:0,x:0,y:0}},{{rotation:{-7 * s},y:{H * .05:.0f},duration:{tear * .34:.3f},ease:"power2.out",immediateRender:false}},{t - .02:.3f});')
            self.js.append(f'tl.to("#{i} .in",{{rotation:{-26 * s},x:{-W * .1 * s:.0f},y:{H * 1.45:.0f},duration:{tear * .66:.3f},ease:"power2.in"}},{t - .02 + tear * .34:.3f});')

    def binding(self):
        n = 5 if self.W > 1200 else 3
        nails = "".join(f'<i style="left:{(k + .5) * 100 / n:.1f}%"></i>' for k in range(n))
        self.html.append(f'<div class="clip layer" id="bar" data-start="0" data-duration="{self.dur}" data-track-index="8" style="left:0;top:0;width:{self.W}px;height:{self.BAR + 24}px;z-index:900"><div class="in"><div class="bar" style="height:{self.BAR}px">{nails}</div></div></div>')
