"""The city as a train map (Kannada Klub, Eddelu Bengaluru, Dec 30 2026).
Words sit inside a fat route line that grows across the picture as they are sung and steps down at 45 degrees like on a train map.
Areas get an enamel station sign. Pictures change like train doors, or a train rushes past. On the drops the lines jump like an equalizer."""
from story_kit import Page
import json

C = dict(p=("#8b2f97", "#fff"), g=("#0f9a55", "#fff"), y=("#ffc21a", "#17110a"), k=("#ee2f7b", "#fff"), b=("#1670dc", "#fff"), o=("#ff6a1f", "#17110a"))
CSS = """.rt{position:absolute;left:0;right:0;display:flex;align-items:flex-start;font-family:AK;font-weight:800;font-stretch:100%;line-height:1;filter:drop-shadow(0 12px 14px #0009)}
.rt>*{flex:none;height:var(--h);background:var(--c);color:var(--k);border-top:7px solid #fff;border-bottom:7px solid #fff;margin-right:-1px;transform-origin:0 50%}
.rt .e{flex:1 1 40px;min-width:40px}.rt .c{display:flex;align-items:center;padding:.12em .2em 0;white-space:nowrap}.rt .st{display:flex;align-items:center;padding:0 .16em}
.rt .st i{display:block;width:.66em;height:.66em;border-radius:50%;background:#fff;border:.13em solid #15100c}
.rt .cn{border:0;background:#fff;position:relative;width:var(--s);height:calc(var(--h) + var(--s));clip-path:polygon(0 0,100% var(--s),100% 100%,0 var(--h));margin-left:-1px}
.rt .cn.up{clip-path:polygon(0 var(--s),100% 0,100% var(--h),0 100%)}
.rt .cn:after{content:"";position:absolute;inset:0;background:var(--c);clip-path:polygon(0 7px,100% calc(var(--s) + 7px),100% calc(100% - 7px),0 calc(var(--h) - 7px))}
.rt .cn.up:after{clip-path:polygon(0 calc(var(--s) + 7px),100% 7px,100% calc(var(--h) - 7px),0 calc(100% - 7px))}
.sg{position:absolute;display:flex;background:#fffdf6;color:#15100c;border-radius:14px;overflow:hidden;box-shadow:0 0 0 7px #15100c,0 22px 30px #000a;font-family:AK;line-height:1;white-space:nowrap}
.sg .bar{width:.62em;background:var(--c)}.sg .bd{padding:.24em .38em .2em .3em}.sg .kn{font-weight:800;font-size:1em;padding-right:.05em}.sg .en{font-family:UB;font-weight:700;font-size:.34em;letter-spacing:.02em;margin-top:.78em}
.sg .tag{position:absolute}
.led{position:absolute;background:#0b0906;border:6px solid #2c2620;border-radius:12px;color:#ffae1c;font-family:UB,AK;font-weight:600;white-space:nowrap;line-height:1.2;padding:.42em .7em;box-shadow:0 18px 26px #000a;background-image:radial-gradient(#0000 55%,#0b0906 60%);text-shadow:0 0 14px #ff8a00aa}
.led b{color:#ff4b3a;font-weight:700}
.big{position:absolute;font-family:AK;font-weight:800;font-stretch:125%;line-height:.96;white-space:nowrap;color:#fff}
.dr{position:absolute;top:0;bottom:0;width:50%;overflow:hidden}.dr .cam{width:200%}.dr:after{content:"";position:absolute;top:0;bottom:0;width:16px;background:linear-gradient(90deg,#d9dde0,#8b9297 45%,#f7f9fa)}
.dr.a{left:0}.dr.a:after{right:0}.dr.a .cam{left:0}.dr.b{right:0}.dr.b:after{left:0}.dr.b .cam{left:-100%}
.tr{position:absolute;top:-2%;height:104%;background:#e9ecee}
.eq{position:absolute;left:0;right:0}.eq svg{position:absolute;left:0;bottom:0;width:100%;overflow:visible}
"""


class Line(Page):
    def __init__(self, *a, beat=.45795, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.m = 0; self.B = beat; self.prev = None

    def nn(self, t): return max(round(t - self.t0, 3), 0)

    def pic(self, img, a, b, tin="cut", cam=(1.0, 1.08), ox=50, oy=50, pan=(0, 0), pos="50% 50%", kick=0, to2=None):
        """tin: cut | doors | train.  kick: how much the picture jumps on every beat.  to2 = (time, scale, ox, oy) a punch-in on the beat"""
        v = self.vis(a, b)
        if not v: return
        first = a <= self.t0 + .02; i = self.uid("s"); self.m += 1; src = f"assets/img/{img}"; dr = ""
        if tin == "doors" and self.prev and not first:
            ps, ppos, pc = self.prev
            dr = "".join(f'<div class="dr {s}"><div class="cam" style="transform:scale({pc});"><img src="{ps}" style="object-position:{ppos}"></div></div>' for s in "ab")
        self.html.append(f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.m % 2}" style="inset:0;z-index:{2 + self.m}"><div class="in"><div class="kk" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="{src}" style="object-position:{pos}"></div></div></div>{dr}</div>')
        end = to2[0] if to2 else b
        self.tw(f"#{i} .in .cam", dict(scale=cam[0], x=0, y=0), dict(scale=cam[1], x=pan[0], y=pan[1]), a, end - a)
        if to2:
            t, s, x, y = to2; self.js.append(f'tl.set("#{i} .in .cam",{{transformOrigin:"{x}% {y}%"}},{self.nn(t)});'); self.tw(f"#{i} .in .cam", dict(scale=s, x=0, y=0), dict(scale=s + .07, x=0, y=0), t, b - t)
        if dr:
            for s, x in (("a", -101), ("b", 101)): self.js.append(f'tl.fromTo("#{i} .dr.{s}",{{xPercent:0}},{{xPercent:{x},duration:.42,ease:"power3.inOut"}},{self.nn(a)});')
        if tin == "train" and not first: self.train(a)
        if kick: self.beats(f"#{i} .kk", dict(scale=1 + kick), dict(scale=1), a, b)
        self.prev = (src, pos, cam[1] if not to2 else to2[1]); return i

    def beats(self, sel, f, t, a, b, ease="power2.out", every=1):
        import math
        q = self.B * every; k0 = math.ceil((max(a, self.t0) - .04) / q); r = int((min(b, self.t0 + self.dur) - k0 * q) / q)
        if r < 1: return
        self.js.append(f'tl.fromTo("{sel}",{json.dumps(f)},{{...{json.dumps(t)},duration:{q:.5f},ease:"{ease}",repeat:{r - 1},immediateRender:false}},{self.nn(k0 * q)});')

    def train(self, t, col="p", d=.62):
        """a train rushes past and hides the cut at t"""
        W, H = self.W, self.H; w = W * 2.2; x0 = t - d / 2; v = self.vis(x0, x0 + d)
        if not v: return
        i = self.uid("t"); c = C[col][0]; n = 7; cw = w / n
        win = "".join(f'<rect x="{k * cw + cw * .1:.0f}" y="{H * .2:.0f}" width="{cw * .56:.0f}" height="{H * .36:.0f}" rx="26" fill="url(#{i}g)" stroke="#23282c" stroke-width="12"/><rect x="{k * cw + cw * .72:.0f}" y="{H * .14:.0f}" width="{cw * .22:.0f}" height="{H * .7:.0f}" rx="12" fill="#cfd5d9" stroke="#23282c" stroke-width="8"/><rect x="{k * cw + cw * .755:.0f}" y="{H * .22:.0f}" width="{cw * .15:.0f}" height="{H * .3:.0f}" rx="10" fill="#ffe9b0"/>' for k in range(n))
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="9" style="inset:0;z-index:300"><div class="tr" style="left:0;width:{w:.0f}px"><svg width="{w:.0f}" height="{H * 1.04:.0f}"><defs><linearGradient id="{i}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c9"/><stop offset="1" stop-color="#ffb64a"/></linearGradient></defs><rect width="100%" height="100%" fill="#eceff1"/><rect y="{H * .1:.0f}" width="100%" height="{H * .045:.0f}" fill="{c}"/><rect y="{H * .66:.0f}" width="100%" height="{H * .13:.0f}" fill="{c}"/><rect y="{H * .88:.0f}" width="100%" height="{H * .16:.0f}" fill="#262b2f"/>{win}</svg></div></div>')
        self.js.append(f'tl.fromTo("#{i} .tr",{{x:{W}}},{{x:{-w:.0f},duration:{d},ease:"none"}},{self.nn(x0)});')

    def route(self, words, a, b, y, size=84, col="p", step=None, st=True, z=100, h=None, up=False):
        """words: [(text, time)] or None = the line steps to the next level here. Grows from the left edge, leaves to the right."""
        v = self.vis(a, b)
        if not v: return
        i = self.uid("r"); h = h or round(size * 1.52); s = step or round(size * .92); lv = 0; H = []
        lo = s if up else 0
        top = lambda: (lo - s * lv) if up else (s * lv)
        def cell(cls, inner, t, d, extra=""):
            j = self.uid("c"); H.append(f'<div class="{cls}" id="{j}" style="margin-top:{top() if "cn" not in cls else 0}px;{extra}">{inner}</div>'); self.tw("#" + j, dict(scaleX=0), dict(scaleX=1), t, d, "power2.out")
        cell("e", "", a, .22)
        t = a
        for k, w in enumerate(words):
            if w is None:
                nt = words[k + 1][1]; cell("cn" + (" up" if up else ""), "", nt - .2, .1); lv = 1; continue
            if st and (k == 0 or words[k - 1] is None): cell("st", "<i></i>", w[1] - .16, .1)
            cell("c", w[0], w[1] - .08, .15); t = w[1]
        cell("e", "", t + .16, .3)
        c, kc = C[col]
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane("r")}" style="left:0;top:{y}px;width:{self.W}px;height:{h + s + 40}px;z-index:{z}"><div class="rt" style="font-size:{size}px;--h:{h}px;--s:{s}px;--c:{c};--k:{kc}">{"".join(H)}</div></div>')
        self.js.append(f'tl.fromTo("#{i} .rt",{{x:0}},{{x:{self.W * 1.1:.0f},duration:.24,ease:"power3.in"}},{self.nn(b - .25)});')

    def lane(self, k):
        self.ln = getattr(self, "ln", 0) + 1; return 20 + self.ln % 40

    def sign(self, kn, en, a, b, x, y, size=104, col="p", rot=0, right=False):
        v = self.vis(a, b)
        if not v: return
        i = self.uid("g"); side = f"right:{x}px" if right else f"left:{x}px"
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane("g")}" style="inset:0;overflow:visible;z-index:120"><div class="sg" style="{side};top:{y}px;font-size:{size}px;--c:{C[col][0]}"><div class="bar"></div><div class="bd"><div class="kn">{kn}</div><div class="en">{en}</div></div></div></div>')
        self.js.append(f'tl.fromTo("#{i} .sg",{{y:{-self.H * .5:.0f},rotation:{rot - 9}}},{{y:0,rotation:{rot},duration:.42,ease:"back.out(1.5)"}},{self.nn(a)});tl.to("#{i} .sg",{{y:{-self.H * .6:.0f},duration:.22,ease:"power2.in"}},{self.nn(b - .24)});')

    def led(self, txt, a, b, x, y, size=38, right=True):
        v = self.vis(a, b)
        if not v: return
        i = self.uid("e"); side = f"right:{x}px" if right else f"left:{x}px"
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane("e")}" style="inset:0;z-index:125"><div class="led" style="{side};top:{y}px;font-size:{size}px">{txt}</div></div>')
        self.js.append(f'tl.fromTo("#{i} .led",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.2,ease:"steps(4)"}},{self.nn(a)});tl.to("#{i} .led",{{opacity:0,duration:.16}},{self.nn(b - .18)});')

    def big(self, txt, a, b, x, y, size, col="#fff", rot=0, css="", lead=.05, center=False):
        v = self.vis(a - lead, b)
        if not v: return
        i = self.uid("b"); pos = f"left:0;right:0;text-align:center" if center else f"left:{x}px"
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane("b")}" style="inset:0;z-index:110"><div class="big" style="{pos};top:{y}px;font-size:{size}px;color:{col};{css}">{txt}</div></div>')
        self.js.append(f'tl.fromTo("#{i} .big",{{scale:1.5,opacity:0,rotation:{rot}}},{{scale:1,opacity:1,rotation:{rot},duration:.16,ease:"power3.out"}},{self.nn(a - lead)});')

    def equal(self, a, b, base=0, hh=300, cols="pgykb", z=90, w=20):
        """train lines that jump on the beat, at the bottom edge"""
        v = self.vis(a, b)
        if not v: return
        import random
        r = random.Random(int(a * 10)); i = self.uid("q"); W = self.W; out = []
        for k, c in enumerate(cols):
            x = -40; y = r.choice([.2, .5]) * hh; P = [(x, y)]
            while x < W + 40:
                x += r.choice([50, 80, 110]); P.append((x, y)); ny = r.choice([.08, .3, .5, .72, .95]) * hh
                x += abs(ny - y); y = ny; P.append((x, y))
            d = " ".join(f"{p[0]:.0f},{hh - p[1]:.0f}" for p in P); off = (len(cols) - 1 - k) * (w + 9)
            out.append(f'<svg class="l{k}" style="height:{hh}px;bottom:{off}px;transform-origin:50% 100%" viewBox="0 0 {W} {hh}"><polyline points="{d}" fill="none" stroke="#fff" stroke-width="{w + 9}" stroke-linejoin="round"/><polyline points="{d}" fill="none" stroke="{C[c][0]}" stroke-width="{w}" stroke-linejoin="round"/></svg>')
            self.beats(f"#{i} .l{k}", dict(scaleY=1 - .09 * k), dict(scaleY=.16 + .05 * k), a, b, "power1.out", every=1 if k % 2 == 0 else .5)
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane("q")}" style="left:0;top:{self.H - base - hh - 160}px;width:{W}px;height:{hh + 160}px;z-index:{z}"><div class="eq" style="height:{hh + 160}px;bottom:0;top:0">{"".join(out)}</div></div>')
        self.js.append(f'tl.fromTo("#{i} .eq",{{y:{hh + 160}}},{{y:0,duration:.25,ease:"power3.out"}},{self.nn(a)});tl.to("#{i} .eq",{{y:{hh + 170},duration:.22,ease:"power2.in"}},{self.nn(b - .23)});')
