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
.g .s,.g .e,.g .h{position:absolute;inset:0 -.3em -.4em -.3em;padding:0 .35em}
.g .s{color:#02101acc;-webkit-text-stroke:.05em #02101acc;transform:translate(.01em,.06em);filter:blur(.07em)}
.g .e{color:var(--rim);-webkit-text-stroke:.075em var(--rim);paint-order:stroke;stroke-linejoin:round}
.g .f{position:relative;padding:0 .35em .4em;margin:0 -.35em -.4em;filter:url(#gls);color:transparent;-webkit-background-clip:text;background-clip:text}
.g .h{color:transparent;-webkit-background-clip:text;background-clip:text;background-image:linear-gradient(172deg,#fff 0%,#fff9 13%,#fff0 30%,#fff0 78%,#ffffff33 92%,#fff8 100%)}
.gs{position:absolute;overflow:hidden}.gs .mg{position:absolute;inset:0;overflow:hidden}.gs img{position:absolute}
.ov{position:absolute;inset:0;mix-blend-mode:screen}
"""
FILT = """<svg width="0" height="0" style="position:absolute"><filter id="gls" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="5" result="b"/>
<feSpecularLighting in="b" surfaceScale="9" specularConstant="1.1" specularExponent="22" lighting-color="#ffffff" result="l"><feDistantLight azimuth="236" elevation="42"/></feSpecularLighting><feComposite in="l" in2="SourceAlpha" operator="in" result="l1"/>
<feSpecularLighting in="b" surfaceScale="8" specularConstant=".8" specularExponent="30" lighting-color="#bfeaff" result="m"><feDistantLight azimuth="52" elevation="36"/></feSpecularLighting><feComposite in="m" in2="SourceAlpha" operator="in" result="m1"/>
<feComposite in="SourceGraphic" in2="l1" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="q"/><feComposite in="q" in2="m1" operator="arithmetic" k1="0" k2="1" k3=".8" k4="0"/></filter></svg>"""
# tint of the glass: (upper, below the water line), rim
TINT = dict(day=("#fffffff0", "#0a8fd6e0", "#04405f"), sun=("#fffbe6f0", "#ff9d00e6", "#5c2c00"), ice=("#fffffff0", "#12b3e6e0", "#04405f"), night=("#fffffff0", "#00a5b8e6", "#032c38"), hot=("#fffbe0f5", "#ffb300f0", "#6b2e00"), red=("#fffffff5", "#e6231af0", "#5e0703"))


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
        self.gw = round(self.H * .62) if self.W > self.H else round(self.W * .78)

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
            if a - .01 <= t < b: self.js.append(f'tl.fromTo("#{i} .kk",{{scale:1.12}},{{scale:1.0,duration:.7,ease:"power2.out",immediateRender:false}},{self.nn(t)}).fromTo("#{i} .kk",{{x:-22,y:12}},{{x:0,y:0,duration:.55,ease:"elastic.out(1.1,0.22)",immediateRender:false}},{self.nn(t)});')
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
        W, H, G = self.W, self.H, self.gw; i = self.uid("g"); h = round(G * 2.8); y = (H - h) * .42
        iw = W * zoom if W > H else W * zoom; ih = H * zoom
        cx = x + G / 2; L = (G - iw) / 2 if flip else -(cx * zoom - G / 2)
        L = min(0, max(G - iw, L)) if not flip else L
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="inset:0;z-index:{z};overflow:visible"><div class="gs" style="left:{x:.0f}px;top:{y:.0f}px;width:{G}px;height:{h}px;overflow:visible"><div class="mg" style="clip-path:{self.shape}"><img src="assets/img/{img}" style="left:{L:.0f}px;top:{(h - ih) / 2:.0f}px;width:{iw:.0f}px;height:{ih:.0f}px;object-fit:cover;object-position:{pos};{"scale:-1 1;" if flip else ""}filter:brightness(1.08) saturate(1.1)"><div style="position:absolute;inset:0;background:linear-gradient(90deg,#06202e99,#06202e00 16%,#fff2 30%,#fff0 45%,#06202e00 80%,#06202eaa)"></div></div><div class="ov" style="background:url(assets/img/glass.jpg) center/100% 100%"></div></div></div>')
        return i

    shape = "inset(1.5% 1.5% 1.5% 1.5% round 0 0 5% 5%)"

    # ---- words
    def line(self, rows, a, b, img, tint="day", size=130, y=None, x=None, z=300, maxw=None, en=False, thump=(), hit=(), nar=1):
        """rows: [[(word, time), ...], ...]; y = bottom edge of the block; x = centre"""
        v = self.vis(a, b)
        if not v: return
        W, H = self.W, self.H; i = self.uid("w"); c1, c2, rim = TINT[tint]; maxw = maxw or W * .9; x = x or W / 2; y = y or H - 70; wv = wave(c1, c2); Z = []
        for r in rows:
            k = 1.06 if en else 1; em = sum(wide(w) * k * nar for w, _ in r) + .24 * (len(r) - 1); Z.append(min(size, maxw / em))
        out = []; cy = y - sum(s * 1.3 for s in Z); nw = 0
        for r, s in zip(rows, Z):
            sp = []; em = sum(wide(w) for w, _ in r) + .24 * (len(r) - 1); xx = x - em * s / 2
            for w, t in r:
                j = self.uid("c"); ww = wide(w) * s; bx = -((xx + ww / 2) * 1.5 - ww / 2); by = -((cy + s * .65) * 1.5 - s * .65) + H * .12; tx = _h.escape(w); xx += ww + .24 * s; nw += 1
                sp.append(f'<span class="g" id="{j}"><b data-layout-allow-occlusion data-layout-allow-overlap class="s">{tx}</b><b data-layout-allow-occlusion data-layout-allow-overlap class="e">{tx}</b><b data-layout-allow-occlusion data-layout-allow-overlap class="f" style="background-image:{wv},url(assets/img/r_{img});background-size:{s * 1.5:.0f}px {s * 2.6:.0f}px,{W * 1.5:.0f}px {H * 1.5:.0f}px;background-position:0 {-s * .68:.0f}px,{bx:.0f}px {by:.0f}px">{tx}</b><b data-layout-allow-occlusion data-layout-allow-overlap class="h">{tx}</b></span>')
                self.tw("#" + j, dict(opacity=0, y=round(s * .28), scale=.86), dict(opacity=1, y=0, scale=1), t - .07, .16, "back.out(2.2)")
                e0 = max(t - .07, self.t0); dd = min(b, self.t0 + self.dur) - e0
                if dd > .2: self.js.append(f'tl.fromTo("#{j} .f",{{backgroundPosition:"0px {-s * .62:.0f}px,{bx:.0f}px {by:.0f}px"}},{{backgroundPosition:"{(-1) ** nw * s * 1.5 * max(1, round(dd / 1.6)):.0f}px {-s * .72:.0f}px,{bx + 30:.0f}px {by:.0f}px",duration:{dd:.3f},ease:"none"}},{self.nn(e0)});')
            out.append(f'<div class="gt{" en" if en else ""}" style="position:relative;font-stretch:{75 if nar < 1 else 100}%;font-size:{s:.0f}px;height:{s * 1.3:.0f}px">{"".join(sp)}</div>'); cy += s * 1.3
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

    # ---- the Short: the screen is the glass. Scene above, water below
    def tank(self, img, a, b, y=1000, pos=(50, 50), oy=40, warm=False, kick=0, hit=(), cam=(1.0, 1.08)):
        """scene in the top part (slow pan pos[0] -> pos[1] in %), its mirror image under water in the lower part"""
        W, H = self.W, self.H; d = b - a; self.m += 1; z = 2 + self.m * 2; tr = 1 + self.m % 2
        for k, box, ic, cm in (("t", (0, 0, W, y + 30), "", cam), ("w", (0, y - 30, W, H - y + 30), "scale:1 -1;filter:blur(7px) saturate(1.3) brightness(.72);", (1.12, 1.2))):
            i = self.shot(img, a, b, cam=(cm[0], cm[1], 50, oy, 0, 0), box=box, pos=f"{pos[0]}% 50%", z=z, track=tr + (0 if k == "t" else 3), imgcss=ic)
            if not i: continue
            self.tw(f"#{i} img", dict(objectPosition=f"{pos[0]}% 50%"), dict(objectPosition=f"{pos[1]}% 50%"), a, d)
            if kick and k == "t": self.beats(f"#{i} .in", dict(scale=1 + kick), dict(scale=1), a, b)
            for t in hit: self.js.append(f'tl.fromTo("#{i} .in",{{scale:1.1}},{{scale:1,duration:.7,ease:"power2.out",immediateRender:false}},{self.nn(t)}).fromTo("#{i} .in",{{x:-20}},{{x:0,duration:.55,ease:"elastic.out(1.1,0.22)",immediateRender:false}},{self.nn(t)});')

    def water(self, a, b, y, c1, c2, hits=(), beat=None):
        """the water body with a swinging surface; jumps at every hit"""
        v = self.vis(a, b); i = self.uid("t"); W, H = self.W, self.H; n = 6
        pt = "".join(f"Q{k * 360 + 90} {18 if k % 2 else -18} {k * 360 + 180} 0T{k * 360 + 360} 0" for k in range(n))
        svg = lambda c, o, st: f"<svg class='wv' viewBox='0 -60 2160 1060' width='2160' height='1060' style='position:absolute;left:0;top:-60px;opacity:{o}'><defs><linearGradient id='{i}g{st}' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='{c1}' stop-opacity='.30'/><stop offset='.5' stop-color='{c2}' stop-opacity='.58'/><stop offset='1' stop-color='{c2}' stop-opacity='.9'/></linearGradient></defs><path d='M0 0{pt}V1000H0Z' fill='url(#{i}g{st})'/><path d='M0 0{pt}' fill='none' stroke='#fff' stroke-opacity='.9' stroke-width='{6 if st else 3}'/></svg>"
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="left:0;top:{y}px;width:{W}px;height:{H - y}px;z-index:200;overflow:visible"><div class="sw" style="position:absolute;inset:0;transform-origin:50% 0"><div class="w1" style="position:absolute;left:-360px;top:-14px">{svg(c1, .55, 0)}</div><div class="w2" style="position:absolute;left:-360px;top:0">{svg(c1, 1, 1)}</div></div></div>')
        import random; rr = random.Random(7); bb = []
        for q in range(34):
            r = rr.choice((7, 9, 12, 16, 22, 34)); x = rr.randint(20, W - 50); per = rr.uniform(3.2, 7); off = rr.random(); j = f"{i}b{q}"
            bb.append(f'<div id="{j}" style="position:absolute;left:{x}px;top:0;width:{r}px;height:{r}px;border-radius:50%;background:radial-gradient(circle at 32% 28%,#fffe,#fff5 30%,#fff1 62%,#fff9 100%)"></div>')
            rep = int((v[1] - off * per) / per)
            if rep >= 1: self.js.append(f'tl.fromTo("#{j}",{{y:{H - y}}},{{y:30,duration:{per:.3f},ease:"none",repeat:{rep - 1}}},{v[0] + off * per:.3f});tl.fromTo("#{j}",{{x:-12}},{{x:12,duration:{v[1] / max(1, round(v[1] / .8)):.3f},ease:"sine.inOut",yoyo:true,repeat:{max(1, round(v[1] / .8)) - 1}}},{v[0]});tl.set("#{j}",{{y:{H - y + 60}}},{v[0]});')
            else: bb.pop()
        self.html[-1] = self.html[-1].replace('<div class="sw"', f'<div style="position:absolute;inset:0;overflow:hidden;z-index:2">{"".join(bb)}</div><div class="sw"', 1)
        d = v[1]; self.tw(f"#{i} .w2", dict(x=0), dict(x=-360 * 0 + 360), a, d, "none"); self.tw(f"#{i} .w1", dict(x=300), dict(x=-360), a, d, "none")
        r = int(d / 2.743); 
        if r: self.js.append(f'tl.fromTo("#{i} .sw",{{rotation:-1.1}},{{rotation:1.1,duration:{d / (r + 1):.3f},ease:"sine.inOut",repeat:{r},yoyo:true}},{v[0]});')
        for t in hits: self.js.append(f'tl.fromTo("#{i} .sw",{{y:-70}},{{y:0,duration:.9,ease:"elastic.out(1.2,0.25)",immediateRender:false}},{self.nn(t)});')
        if beat: self.beats(f"#{i} .sw", dict(y=-26), dict(y=0), *beat)
