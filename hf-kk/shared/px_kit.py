"""A beige 1995 computer (Kannada Klub, Password Martoytu, Jan 2 2027). Everything happens on its desktop:
photo windows load in stripes from 16 colours to sharp, error boxes carry the words in pixel letters, boxes leave trails,
blue screens, loading bars, a mouse that clicks things away, a clock that hardly moves. Moves are choppy on purpose (steps)."""
from story_kit import Page
from sprite_kit import Sprites
import json, os
CSS = """img{image-rendering:pixelated}.ph img{image-rendering:auto}
.wn{position:absolute;inset:0;background:#c0c0c0;box-shadow:inset -3px -3px #000,inset 3px 3px #dfdfdf,inset -6px -6px #808080,inset 6px 6px #fff,10px 12px 0 #00000055}
.tb{position:absolute;left:9px;right:9px;top:9px;height:48px;display:flex;align-items:center;padding-left:12px;overflow:hidden}
.bx{position:absolute;top:6px;width:38px;height:36px;background:#c0c0c0;box-shadow:inset -2px -2px #000,inset 2px 2px #fff,inset -4px -4px #808080}
.bx:before,.bx:after{content:"";position:absolute;background:#000}
.bx.x:before,.bx.x:after{left:17px;top:7px;width:5px;height:21px;transform:rotate(45deg)}.bx.x:after{transform:rotate(-45deg)}
.bx.q:before{left:9px;top:7px;width:20px;height:18px;background:none;border:3px solid #000;border-top-width:6px}.bx.m:before{left:9px;top:23px;width:14px;height:5px}
.sk{position:absolute;box-shadow:inset 3px 3px #808080,inset -3px -3px #fff,inset 6px 6px #000,inset -6px -6px #dfdfdf;background:#fff;overflow:hidden}
.bt{position:absolute;background:#c0c0c0;box-shadow:inset -3px -3px #000,inset 3px 3px #fff,inset -6px -6px #808080;display:flex;align-items:center;justify-content:center}
.ln{display:flex;align-items:flex-end;justify-content:center}.ln img{display:block}
.ph{position:absolute;overflow:hidden;background:#000}.ph .cam,.ph .lo{position:absolute;inset:0}.ph .cam img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.ph .lo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;image-rendering:pixelated}
.dk{position:absolute;inset:0;background:#007a7c}
.bar{position:absolute;left:0;right:0;bottom:0;background:#c0c0c0;box-shadow:inset 0 3px #dfdfdf,inset 0 6px #fff}
"""
RED, GREY, BLUE = "#b80000", "#808080", "#0000a8"


class Desk(Page):
    def __init__(self, name, W, H, dur, sp, t0=0.0, mp=None, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(name, W, H, dur, t0, bg="#007a7c", **k); self.sp = sp; self.ln = 0; self.zz = 10; self.cur = []
        self.lay('<div class="dk"></div>', t0, t0 + dur, (0, 0, W, H), z=0)

    def lane(self): self.ln += 1; return 1 + self.ln % 90

    def lay(self, inner, a, b, box, z, css="", cls=""):
        v = self.vis(a, b)
        if not v: return None
        i = self.uid("l"); x, y, w, h = box
        self.html.append(f'<div class="clip layer {cls}" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:{z};overflow:visible;{css}"><div class="wr" style="position:absolute;inset:0">{inner}</div></div>')
        return i

    def set(self, sel, to, at): self.js.append(f'tl.set("{sel}",{json.dumps(to)},{max(round(at - self.t0, 3), 0)});')

    # --- letters
    def px(self, t, k=4, size=32, color="#000000", fam="AK", weight=700, idd="", css=""):
        n, w, h = self.sp.px(t, size, color, weight, 100, fam); return f'<img {idd} src="assets/img/px/{n}" style="width:{w * k}px;height:{h * k}px;{css}">', w * k, h * k

    def ui(self, t, color="#000000", k=3): return self.px(t, k, 14, color, "AK", 600)

    def icon(self, n, s=96, css=""): return f'<img src="assets/img/ic_{n}.png" style="width:{s}px;height:{s}px;{css}">'

    def rows(self, rows, maxw, k=5, size=26, color="#000000", gap=.26, b=None, lead=.05):
        """rows of (word, time): words appear one by one. returns html, width, height"""
        W = []
        for r in rows:
            ws = [self.sp.px(w, size, color, 700, 100, "AK") for w, _ in r]; W.append(sum(x[1] for x in ws) + gap * size * (len(r) - 1))
        while k > 2 and max(W) * k > maxw: k -= .5
        out = []; h = round(size * 1.45) * k
        for r in rows:
            c = []
            for w, t in r:
                j = self.uid("w"); im, _, _ = self.px(w, k, size, color, idd=f'id="{j}"'); c.append(im)
                if t - lead > self.t0 + .02: self.set("#" + j, dict(opacity=0), 0); self.set("#" + j, dict(opacity=1), t - lead)
            out.append(f'<div class="ln" style="gap:{gap * size * k:.0f}px;height:{h:.0f}px">{"".join(c)}</div>')
        return "".join(out), max(W) * k, h * len(rows)

    # --- windows
    def win(self, a, b, box, title, body, z=None, col=RED, op="zoom", icon=None, shake=(), q=True, out=True):
        """a grey window. op: how it opens (zoom = jumps open in steps, pop, none)"""
        self.zz += 1; z = z or self.zz; x, y, w, h = box; t, _, _ = self.ui(title, "#ffffff")
        ic = self.icon(icon, 36, "margin-right:12px") if icon else ""
        btn = '<div class="bx x" style="right:6px"></div>' + ('<div class="bx q" style="right:48px"></div><div class="bx m" style="right:88px"></div>' if q else "")
        i = self.lay(f'<div class="wn"><div class="tb" style="background:{col}">{ic}{t}{btn}</div>{body}</div>', a, b, box, z)
        if not i: return None
        if op == "zoom" and a > self.t0 + .05: self.tw(f"#{i} .wr", dict(scale=.25), dict(scale=1), a, .17, "steps(4)")
        if op == "pop" and a > self.t0 + .05: self.tw(f"#{i} .wr", dict(scale=.8), dict(scale=1), a, .1, "steps(2)")
        for s in shake:
            if a <= s < b - .1: self.js.append(f'tl.fromTo("#{i} .wr",{{x:-16}},{{x:16,duration:.05,ease:"steps(1)",repeat:5,yoyo:true,immediateRender:false}},{round(s - self.t0, 3)}).set("#{i} .wr",{{x:0}},{round(s - self.t0 + .31, 3)});')
        return i

    def photo(self, img, a, b, box, title, cam=(1.0, 1.1), ox=50, oy=45, pos="50% 50%", icon="note", load=.34, z=None, op="zoom", kick=(), col=RED, full=False):
        """a photo window. The picture comes in as 16-colour stripes, then sharp"""
        x, y, w, h = box; i = None; pb = (9, 57, w - 18, h - 66)
        body = f'<div class="ph" style="left:{pb[0]}px;top:{pb[1]}px;width:{pb[2]}px;height:{pb[3]}px"><div class="kk" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="assets/img/{img}.jpg" style="object-position:{pos}"></div><div class="lo"><img src="assets/img/lo_{img}.png" style="object-position:{pos}"></div></div></div>'
        i = self.win(a, b, box, title, body, z=z, op=op, icon=icon, col=col)
        if not i: return None
        self.tw(f"#{i} .cam", dict(scale=cam[0]), dict(scale=cam[1]), a, b - a)
        if load and a > self.t0 + .05:
            self.tw(f"#{i} .kk", dict(clipPath="inset(0% 0% 88% 0%)"), dict(clipPath="inset(0% 0% 0% 0%)"), a + .02, load * .6, "steps(7)")
            self.tw(f"#{i} .lo", dict(clipPath="inset(0% 0% 0% 0%)"), dict(clipPath="inset(100% 0% 0% 0%)"), a + load * .6, load, "steps(9)")
        else: self.set(f"#{i} .lo", dict(opacity=0), 0)
        for s in kick:
            if a - .01 <= s < b - .05: self.js.append(f'tl.fromTo("#{i} .kk",{{scale:1.09}},{{scale:1,duration:.34,ease:"power2.out",immediateRender:false}},{round(max(s - self.t0, 0), 3)});')
        return i

    def box(self, rows, a, b, cx, cy, title="error", icon="err", k=5, size=26, maxw=1100, btn="OK", col=RED, shake=(), color="#000000", pad=44, op="pop", click=True, z=None, trail=None, minw=0, ic=None):
        """a message box with the words; (cx, cy) = its middle. trail = (n, dx, dy, t0, dt): copies left behind"""
        ic = ic or (132 if icon else 0); body, tw, th = self.rows(rows, maxw - ic - pad * 2 - (26 if ic else 0), k, size, color); bh = 78 if btn else 0
        w = max(tw + ic + pad * 2 + (26 if ic else 0), minw, 420); h = 57 + 20 + max(th, ic) + 14 + bh + (16 if btn else 6); x, y = cx - w / 2, cy - h / 2
        if z is None: y = min(y, self.H - 72 - 18 - h)  # never under the bar at the bottom
        ih = f'<div style="position:absolute;left:{pad - 4}px;top:{77 + (max(th, ic) - ic) / 2:.0f}px">{self.icon(icon, ic)}</div>' if icon else ""
        inner = ih + f'<div style="position:absolute;left:{pad + (ic + 22 if ic else 0):.0f}px;right:{pad}px;top:{77 + (max(th, ic) - th) / 2:.0f}px">{body}</div>'
        bid = ""
        if btn:
            t, bw, _ = self.ui(btn); bw = max(bw + 70, 190); bid = self.uid("b"); inner += f'<div class="bt" id="{bid}" style="left:{w / 2 - bw / 2:.0f}px;bottom:22px;width:{bw}px;height:62px">{t}</div>'
        if trail:
            n, dx, dy, t0, dt = trail
            for m in range(1, n + 1): self.win(t0 + m * dt, b, (x + dx * m, y + dy * m, w, h), title, inner_static(inner), op="none", icon=None, q=False, col=col)
        i = self.win(a, b, (x, y, w, h), title, inner, z=z, op=op, icon=None, q=False, col=col, shake=shake)
        if btn and click: self.cur.append((b - .2, x + w / 2 + bw * .18, y + h - 48)); self.set("#" + bid, dict(boxShadow="inset 3px 3px #000,inset -3px -3px #fff,inset 6px 6px #808080"), b - .12)
        return i, (x, y, w, h)

    def blue(self, rows, a, b, small=(), k=6, size=32, tail=None):
        """the blue screen"""
        W, H = self.W, self.H; self.zz += 1; body, tw, th = self.rows(rows, W * .88, k, size, "#ffffff"); s = ""
        for t in small: im, _, _ = self.ui(t, "#c8d0ff", 3); s += f'<div style="margin-top:12px">{im}</div>'
        hd, hw, hh = self.ui(tail or " ERROR ", BLUE, 4)
        i = self.lay(f'<div style="position:absolute;inset:0;background:{BLUE};display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="background:#c0c0c0;padding:0 26px;margin-bottom:44px">{hd}</div>{body}<div style="margin-top:40px;display:flex;flex-direction:column;align-items:center">{s}</div></div>', a, b, (0, 0, W, H), 400 + self.zz)
        self.tw(f"#{i} .wr", dict(clipPath="inset(0% 0% 90% 0%)"), dict(clipPath="inset(0% 0% 0% 0%)"), a, .1, "steps(5)"); return i

    def bars(self, a, b, box, title, label, p0=0, p1=1, n=22, col=BLUE, icon="glass", stick=None):
        """a loading bar made of blocks. stick = (time, share): it stops there"""
        x, y, w, h = box; t, _, _ = self.ui(label, "#000000", 4); bw = (w - 110) / n; idd = self.uid("p")
        bl = "".join(f'<div style="position:absolute;left:{10 + m * bw:.1f}px;top:10px;width:{bw - 5:.1f}px;bottom:10px;background:{col}"></div>' for m in range(n))
        i = self.win(a, b, box, title, f'<div style="position:absolute;left:44px;top:72px;display:flex;align-items:center;gap:22px">{self.icon(icon, 72)}{t}</div><div class="sk" style="left:44px;right:44px;bottom:34px;height:58px"><div id="{idd}" style="position:absolute;inset:0">{bl}</div></div>', q=False, icon=None)
        if i: self.tw(f"#{idd}", dict(clipPath=f"inset(0% {100 - p0 * 100:.1f}% 0% 0%)"), dict(clipPath=f"inset(0% {100 - p1 * 100:.1f}% 0% 0%)"), a + .15, (b - a) * .8, f"steps({max(2, round(n * abs(p1 - p0)))})")
        return i

    def taskbar(self, clock, tasks, h=72, k=3, lift=0):
        """clock: [(t, '9:00')], tasks: [(a, b, name)]"""
        W = self.W; H = self.H; y = H - h - lift; lab, lw, _ = self.px("ಶುರು", k, 17, "#000000", "AK", 800)
        self.lay(f'<div class="bar" style="height:{h + lift}px"></div><div class="bt" style="left:10px;top:12px;width:{lw + 90}px;height:{h - 20}px;gap:10px">{self.icon("computer", 42)}{lab}</div><div class="sk" style="right:10px;top:12px;width:250px;height:{h - 20}px;background:#c0c0c0;box-shadow:inset 3px 3px #808080,inset -3px -3px #fff"><div style="position:absolute;left:12px;top:7px">{self.icon("mute", 38)}</div></div>', self.t0, self.t0 + self.dur, (0, y, W, h + lift), 300)
        for n, (t, c) in enumerate(clock):
            e = clock[n + 1][0] if n + 1 < len(clock) else self.t0 + self.dur + 1; im, w, hh = self.ui(c); self.lay(im, t, e, (W - 26 - w, y + 12 + (h - 20 - hh) / 2, w, hh), 301)
        x0 = lw + 120
        for a, b, n, ic in tasks:
            im, w, hh = self.ui(n); w = min(w + 90, W - 290 - x0); self.lay(f'<div class="bt" style="inset:0;justify-content:flex-start;padding-left:14px;gap:12px;overflow:hidden;background:#dcdcdc;box-shadow:inset 3px 3px #000,inset -3px -3px #fff">{self.icon(ic, 38)}{im}</div>', a, b, (x0, y + 12, w, h - 20), 301)

    def mouse(self, pts, ics=()):
        """pts: [(time, x, y)] the pointer is there at that time. ics: [(a, b, 'glass')] the pointer is an hourglass"""
        pts = sorted(p for p in pts if self.t0 - 3 <= p[0] <= self.t0 + self.dur + 1); i = self.lay(f'<div class="ar">{self.icon("arrow", 84)}</div><div class="gl" style="position:absolute;left:0;top:0">{self.icon("glass", 76)}</div>', self.t0, self.t0 + self.dur, (0, 0, 90, 90), 900)
        px, py = self.W * .6, self.H * .7; self.js.append(f'tl.set("#{i} .wr",{{x:{px:.0f},y:{py:.0f}}},0);')
        last = self.t0
        for t, x, y in pts:
            d = min(.42, max(.12, t - last - .02)); self.js.append(f'tl.to("#{i} .wr",{{x:{x:.0f},y:{y:.0f},duration:{d:.3f},ease:"power2.inOut"}},{max(t - d - self.t0, 0):.3f});'); last = t
        self.set(f"#{i} .gl", dict(opacity=0), 0)
        for a, b, _ in ics: self.set(f"#{i} .gl", dict(opacity=1), a); self.set(f"#{i} .ar", dict(opacity=0), a); self.set(f"#{i} .gl", dict(opacity=0), b); self.set(f"#{i} .ar", dict(opacity=1), b)


def inner_static(h):
    """copies of a box: same look, no ids"""
    import re
    return re.sub(r' ?id="[^"]*"', "", h)
