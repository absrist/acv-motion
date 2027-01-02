"""Everything through a glass of water (Kannada Klub, Tale Novu Guru, Jan 2 2027).
Words are clear glass letters: the picture behind them shows inside, bigger and moved, with a water line that swings.
A tall real glass of water slides across the screen: what is inside it is the next picture, mirrored and bigger, as real water does,
and when it has passed, the next picture is there. It can also stand still in front of a picture."""
from story_kit import Page
import json, math, unicodedata, html as _h

CSS = """.gl{position:absolute;inset:0}
.gt{position:absolute;white-space:nowrap;font-family:AK,UB;font-weight:800;line-height:1.3;display:flex;gap:.24em;justify-content:center}
.gt.en{font-family:UB;font-weight:900;letter-spacing:-.01em}
.g{position:relative;display:block;padding:0 .05em}.g b{display:block;font-weight:inherit}
.g .s,.g .e,.g .h{position:absolute;inset:0;padding:0 .05em}
.g .s{color:#04141fcc;transform:translate(.02em,.07em);filter:blur(.045em)}
.g .e{color:var(--rim);-webkit-text-stroke:.042em var(--rim);paint-order:stroke;stroke-linejoin:round}
.g .f{position:relative;filter:url(#gls);color:transparent;-webkit-background-clip:text;background-clip:text}
.g .h{color:transparent;-webkit-background-clip:text;background-clip:text;background-image:linear-gradient(172deg,#fff 0%,#fff9 13%,#fff0 30%,#fff0 74%,#ffffff4d 90%,#fffc 100%)}
.gs{position:absolute;overflow:hidden}.gs .mg{position:absolute;inset:0;overflow:hidden}.gs img{position:absolute}
.ov{position:absolute;inset:0;mix-blend-mode:screen}
"""
FILT = """<svg width="0" height="0" style="position:absolute"><filter id="gls" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="5" result="b"/>
<feSpecularLighting in="b" surfaceScale="9" specularConstant="1.5" specularExponent="22" lighting-color="#ffffff" result="l"><feDistantLight azimuth="236" elevation="42"/></feSpecularLighting><feComposite in="l" in2="SourceAlpha" operator="in" result="l1"/>
<feSpecularLighting in="b" surfaceScale="8" specularConstant=".8" specularExponent="30" lighting-color="#bfeaff" result="m"><feDistantLight azimuth="52" elevation="36"/></feSpecularLighting><feComposite in="m" in2="SourceAlpha" operator="in" result="m1"/>
<feComposite in="SourceGraphic" in2="l1" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="q"/><feComposite in="q" in2="m1" operator="arithmetic" k1="0" k2="1" k3=".8" k4="0"/></filter></svg>"""
# tint of the glass: (upper, below the water line), rim
TINT = dict(day=("#0d33468a", "#0a4a66c4", "#ffffff"), sun=("#4a370090", "#8a6400c4", "#fff8d2"), ice=("#083a5c90", "#0577a8c8", "#eafaff"), night=("#04212c86", "#00657cc4", "#e9fdff"), hot=("#c98a00a0", "#ffc400d8", "#fffbe6"), red=("#7c0d08a8", "#c81e12d8", "#fff1ec"))


def wide(t):
    n = 0; vir = False
    for ch in t:
        c = unicodedata.category(ch)
        if ch == "\u0ccd": vir = True; continue
        if ch in "\u0cbe\u0cc1\u0cc2\u0cc0\u0cca\u0ccb": n += .36; continue
        if c[0] == "M": continue
        if vir and "\u0c80" <= ch <= "\u0cff": n += .2; vir = False; continue
        vir = False; n += 1.03 if "\u0c80" <= ch <= "\u0cff" else .3 if ch in " ,.!?“”-'" else .6
    return n


def wave(c1, c2, h=100, w=200):
    """a strip: tint above, water below a wavy line in the middle, drawn once as svg"""
    s = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 400' preserveAspectRatio='none'><path d='M0 0H200V204Q150 188 100 204T0 204Z' fill='{c1}'/><path d='M0 204Q50 220 100 204T200 204V400H0Z' fill='{c2}'/><path d='M0 204Q50 220 100 204T200 204' fill='none' stroke='#ffffff' stroke-opacity='.85' stroke-width='5'/></svg>"
    return "url('data:image/svg+xml," + s.replace("'", "%27").replace("#", "%23").replace("<", "%3C").replace(">", "%3E") + "')"


class Glass(Page):
    def __init__(self, *a, beat=.685, b0=.22, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.html.append(FILT); self.B, self.B0 = beat, b0; self.m = 0; self.sc = []; self.ln = 0
        self.gw = round(self.H * .80) if self.W > self.H else round(self.W * .78)

    def nn(self, t): return max(round(t - self.t0, 3), 0)

    def lane(self): self.ln += 1; return 20 + self.ln % 70

    def beats(self, sel, f, t, a, b, ease="power2.out", every=1):
        q = self.B * every; k0 = math.ceil((max(a, self.t0) - .04 - self.B0) / q); s = self.B0 + k0 * q; r = int((min(b, self.t0 + self.dur) - s) / q)
        if r < 1: return
        self.js.append(f'tl.fromTo("{sel}",{json.dumps(f)},{{...{json.dumps(t)},duration:{q:.5f},ease:"{ease}",repeat:{r - 1},immediateRender:false}},{self.nn(s)});')

    # ---- pictures
    def pic(self, img, a, b, tin="cut", cam=(1.0, 1.08), ox=50, oy=45, pos="50% 50%", kick=0, hit=None, d=.62, stand=None, rot=0):
        """tin: cut | glass (the water glass passes, right to left) | glassr (left to right). hit: times when the picture shakes.
        stand: (t0, t1, x%, zoom, flip) the glass stands in front of the picture, showing it bigger."""
        lead = 0 if tin == "cut" or a <= self.t0 + .02 else d / 2
        v = self.vis(a - lead, b)
        if not v: return
        W, H = self.W, self.H; i = self.uid("s"); self.m += 1; z = 2 + self.m; self.sc.append((a, b, img))
        self.html.append(f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.m % 3}" style="left:0;top:0;width:{W}px;height:{H}px;z-index:{z}"><div class="in"><div class="kk" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="assets/img/{img}" style="object-position:{pos}"></div></div></div></div>')
        self.tw(f"#{i} .cam", dict(scale=cam[0], rotation=rot), dict(scale=cam[1], rotation=-rot), a - lead, b - a + lead)
        if kick: self.beats(f"#{i} .kk", dict(scale=1 + kick), dict(scale=1), a, b)
        for t in hit or ():
            if a - .01 <= t < b: self.js.append(f'tl.fromTo("#{i} .kk",{{scale:1.12,x:-22,y:12}},{{scale:1.0,x:0,y:0,duration:.55,ease:"elastic.out(1.1,0.22)",immediateRender:false}},{self.nn(t)});')
        if lead:
            f = "inset(0% 0% 0% 100%)" if tin == "glass" else "inset(0% 100% 0% 0%)"
            self.tw(f"#{i} .in", dict(clipPath=f), dict(clipPath="inset(0% 0% 0% 0%)"), a - lead, d, "power1.inOut")
            G = self.gw; x0, x1 = (W - G / 2, -G / 2) if tin == "glass" else (-G / 2, W - G / 2)
            j = self.glass(img, a - lead - .1, a + lead + .1, x0, z + 1, 1.3, True, pos)
            if j:
                e = G * .62; s = -1 if tin == "glass" else 1
                k = d / 2 * 1.0; self.js.append(f'tl.set("#{j} .gs",{{x:{-s * G}}},0);')
                self.tw(f"#{j} .gs", dict(x=-s * 0), dict(x=x1 - x0), a - lead, d, "power1.inOut")
                self.tw(f"#{j} .gs", dict(x=x1 - x0), dict(x=x1 - x0 + s * e), a + lead, .1, "none")
                self.tw(f"#{j} .gs", dict(x=-s * e), dict(x=0), a - lead - .1, .1, "none")
        if stand:
            t0, t1, xp, zm, fl = stand; G = self.gw; x = W * xp / 100 - G / 2
            j = self.glass(img, t0, t1, x, z + 1, zm, fl, pos)
            if j:
                self.tw(f"#{j} .mg img", dict(x=-26), dict(x=26), t0, t1 - t0)
                if t0 > a + .1: self.tw(f"#{j} .gs", dict(x=W - x), dict(x=0), t0, .6, "power3.out")
        return i

    def glass(self, img, a, b, x, z, zoom, flip, pos="50% 50%"):
        """the real glass: highlights on black (screen) over a bigger, mirrored piece of the picture"""
        v = self.vis(a, b)
        if not v: return
        W, H, G = self.W, self.H, self.gw; i = self.uid("g"); h = round(G * 1.42) if W < H else round(H * 1.04); y = (H - h) / 2 if W > H else H * .3
        iw = W * zoom if W > H else W * zoom; ih = H * zoom
        cx = x + G / 2; L = (G - iw) / 2 if flip else -(cx * zoom - G / 2)
        L = min(0, max(G - iw, L)) if not flip else L
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="inset:0;z-index:{z};overflow:visible"><div class="gs" style="left:{x:.0f}px;top:{y:.0f}px;width:{G}px;height:{h}px;overflow:visible"><div class="mg" style="clip-path:{self.shape}"><img src="assets/img/{img}" style="left:{L:.0f}px;top:{(h - ih) / 2:.0f}px;width:{iw:.0f}px;height:{ih:.0f}px;object-fit:cover;object-position:{pos};{"scale:-1 1;" if flip else ""}filter:brightness(1.08) saturate(1.1)"><div style="position:absolute;inset:0;background:linear-gradient(90deg,#06202e99,#06202e00 16%,#fff2 30%,#fff0 45%,#06202e00 80%,#06202eaa)"></div></div><div class="ov" style="background:url(assets/img/glass.jpg) center/100% 100%"></div></div></div>')
        return i

    shape = "polygon(5% 2%,95% 2%,86% 96%,80% 98%,20% 98%,14% 96%)"

    # ---- words
    def line(self, rows, a, b, img, tint="day", size=130, y=None, x=None, z=300, maxw=None, en=False, thump=(), hit=(), rise=True):
        """rows: [[(word, time), ...], ...]; y = bottom edge of the block; x = centre"""
        v = self.vis(a, b)
        if not v: return
        W, H = self.W, self.H; i = self.uid("w"); c1, c2, rim = TINT[tint]; maxw = maxw or W * .9; x = x or W / 2; y = y or H - 70; wv = wave(c1, c2); Z = []
        for r in rows:
            k = 1.06 if en else 1; em = sum(wide(w) * k for w, _ in r) + .24 * (len(r) - 1); Z.append(min(size, maxw / em))
        out = []; cy = y - sum(s * 1.3 for s in Z); nw = 0
        for r, s in zip(rows, Z):
            sp = []; em = sum(wide(w) for w, _ in r) + .24 * (len(r) - 1); xx = x - em * s / 2
            for w, t in r:
                j = self.uid("c"); ww = wide(w) * s; bx = -((xx + ww / 2) * 1.5 - ww / 2); by = -((cy + s * .65) * 1.5 - s * .65) + H * .12; tx = _h.escape(w); xx += ww + .24 * s; nw += 1
                sp.append(f'<span class="g" id="{j}"><b class="s">{tx}</b><b class="e">{tx}</b><b class="f" style="background-image:{wv},url(assets/img/r_{img});background-size:{s * 1.5:.0f}px {s * 2.6:.0f}px,{W * 1.5:.0f}px {H * 1.5:.0f}px;background-position:0 {-s * .58:.0f}px,{bx:.0f}px {by:.0f}px">{tx}</b><b class="h">{tx}</b></span>')
                self.tw("#" + j, dict(opacity=0, y=round(s * .28), scale=.86), dict(opacity=1, y=0, scale=1), t - .07, .16, "back.out(2.2)")
                e0 = max(t - .07, self.t0); dd = min(b, self.t0 + self.dur) - e0
                if dd > .2: self.js.append(f'tl.fromTo("#{j} .f",{{backgroundPosition:"0px {-s * .5:.0f}px,{bx:.0f}px {by:.0f}px"}},{{backgroundPosition:"{(-1) ** nw * s * 1.5 * max(1, round(dd / 1.6)):.0f}px {-s * .62:.0f}px,{bx + 30:.0f}px {by:.0f}px",duration:{dd:.3f},ease:"none"}},{self.nn(e0)});')
            out.append(f'<div class="gt{" en" if en else ""}" style="position:relative;font-size:{s:.0f}px;height:{s * 1.3:.0f}px">{"".join(sp)}</div>'); cy += s * 1.3
        h = sum(s * 1.3 for s in Z)
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="left:0;top:{y - h:.0f}px;width:{W}px;height:{h:.0f}px;z-index:{z};overflow:visible"><div class="th" style="position:absolute;inset:0;--rim:{rim}"><div style="position:absolute;left:{x - W / 2:.0f}px;width:{W}px;top:0">{"".join(out)}</div></div></div>')
        self.tw(f"#{i} .th", dict(opacity=1), dict(opacity=0), b - .14, .14)
        for s0, e0 in thump:
            if s0 < b and e0 > a: self.beats(f"#{i} .th", dict(y=-20, scale=1.03), dict(y=0, scale=1), max(a, s0), min(b, e0))
        for t in hit:
            if a <= t < b - .2: self.js.append(f'tl.fromTo("#{i} .th",{{x:-26,rotation:-1.6}},{{x:0,rotation:0,duration:.7,ease:"elastic.out(1.2,0.16)",immediateRender:false}},{self.nn(t)});')
        return i

    def splash(self, t, d=.5, flip=False):
        v = self.vis(t, t + d)
        if not v: return
        i = self.uid("q")
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="inset:0;z-index:260;mix-blend-mode:screen"><div class="sp" style="position:absolute;inset:0;background:url(assets/img/splash.jpg) center/cover;{"scale:-1 1" if flip else ""}"></div></div>')
        self.tw(f"#{i} .sp", dict(scale=.7, opacity=1), dict(scale=1.7, opacity=0), t, d, "power2.out")
