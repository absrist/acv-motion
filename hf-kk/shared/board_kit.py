"""Bengaluru as a board game (Kannada Klub, Hatte Nimisha, Dec 29 2026).
Words are painted road squares at the bottom edge; the family's car hops onto a square when its word is sung.
Pictures change by a board that unfolds, by squares that turn over, or by a big dice that rolls across. Trouble comes as game cards."""
from story_kit import Page

CSS = """@font-face{font-family:NK;src:url("assets/fonts/NotoSansKannada.ttf");font-weight:100 900;font-stretch:62.5% 100%}
@font-face{font-family:BR;src:url("assets/fonts/BricolageGrotesque.ttf");font-weight:200 800}
.road{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:7px}
.sq{position:relative;display:flex;align-items:center;justify-content:center;height:var(--h);min-width:var(--h);padding:.06em .36em 0;font-family:BR,NK;font-weight:800;line-height:1;white-space:nowrap;background-size:100% 100%;box-shadow:0 0 0 7px #17110c,0 16px 26px #000b}
.sq.c,.sq.y{color:#1d120b}.sq.g,.sq.r{color:#fff4dc}
.c{background-image:url("assets/img/sq_c.jpg")}.g{background-image:url("assets/img/sq_g.jpg")}.r{background-image:url("assets/img/sq_r.jpg")}.y{background-image:url("assets/img/sq_y.jpg")}
.car{position:absolute;left:50%;bottom:calc(var(--h) - 20px);width:var(--cw);margin-left:calc(var(--cw) / -2);filter:drop-shadow(0 9px 7px #000a);opacity:0}
.sh{position:absolute;display:flex;align-items:center;justify-content:center;font-family:BR,NK;font-weight:900;color:#fff4dc;background-size:100% 100%;line-height:1;padding:.34em .4em .28em;box-shadow:0 0 0 8px #fff4dc,0 22px 30px #000b}
.cd{position:absolute;perspective:1500px}.cd .t{position:absolute;inset:0;transform-style:preserve-3d}.cd .f{position:absolute;inset:0;backface-visibility:hidden;filter:drop-shadow(0 24px 24px #000b)}
.cd .f img{position:absolute;inset:0;width:100%;height:100%}.cd .b{transform:rotateY(180deg)}
.cd .m{position:absolute;left:15%;right:15%;top:16%;bottom:16%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:BR,NK;font-weight:800;color:#a3221a;line-height:1.04;gap:.5em}
.cd .k{color:#1d120b;line-height:1.25}
.half{position:absolute;top:0;bottom:0;width:50%;overflow:hidden;backface-visibility:hidden}.half img{position:absolute;top:0;height:100%;width:200%;object-fit:cover}
.vh{position:absolute;left:0;right:0;height:50%;overflow:hidden;backface-visibility:hidden}.vh img{position:absolute;left:0;width:100%;height:200%;object-fit:cover}
.tl{position:absolute;backface-visibility:hidden;background-repeat:no-repeat}
"""
COL = "cgyr"


class Board(Page):
    def __init__(self, *a, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.m = 0; self.ci = 0

    def pic(self, img, a, b, tin="fold", cam=(1.0, 1.08), ox=50, oy=50, pan=(0, 0), inner="", shake=0, q=.44):
        """tin: fold | vfold | turn | dice | cut"""
        lead = {"cut": 0, "first": 0, "dice": .3}.get(tin, .2); t0 = max(a - lead, 0)
        v = self.vis(t0, b + .3)          # stays under the next one until that one has landed
        if not v: return
        if a <= self.t0 + .02: tin = "first"; t0 = self.t0
        i = self.uid("s"); self.m += 1; W, H = self.W, self.H; src = f"assets/img/{img}"; z = 2 + self.m
        parts = ""
        if tin == "fold": parts = "".join(f'<div class="half {c}" style="{s}:0"><img src="{src}" style="{s}:0"></div>' for c, s in (("ha", "left"), ("hb", "right")))
        if tin == "vfold": parts = "".join(f'<div class="vh {c}" style="{s}:0"><img src="{src}" style="{s}:0"></div>' for c, s in (("ha", "top"), ("hb", "bottom")))
        nx, ny = (6, 4) if W > H else (4, 6)
        if tin == "turn":
            w, h = W / nx, H / ny
            parts = "".join(f'<div class="tl" id="{i}q{x + y * nx}" style="left:{x * w:.1f}px;top:{y * h:.1f}px;width:{w + .6:.1f}px;height:{h + .6:.1f}px;background-image:url({src});background-size:{W}px {H}px;background-position:{-x * w:.1f}px {-y * h:.1f}px"></div>' for y in range(ny) for x in range(nx))
        land = t0 + (q if tin in ("fold", "vfold") else .62 if tin == "turn" else 0)
        self.html.append(f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.m % 3}" style="inset:0;z-index:{z};perspective:2200px"><div class="in"><div class="jo" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="{src}"></div></div></div>{parts}</div>')
        s = cam[0] if not parts else 1.0
        self.tw(f"#{i} .cam", {"scale": s, "x": 0, "y": 0}, {"scale": cam[1] if not parts else 1 + abs(cam[1] - cam[0]), "x": pan[0], "y": pan[1]}, land, min(b + .3, self.t0 + self.dur) - land, "none")
        n = lambda t: max(t - self.t0, 0)
        if parts:
            self.js.append(f'tl.set("#{i} .in",{{opacity:0}},{n(t0):.3f});tl.set("#{i} .in",{{opacity:1}},{n(land):.3f});')
        if tin in ("fold", "vfold"):
            ax, o = ("rotationY", ("100% 50%", "0% 50%")) if tin == "fold" else ("rotationX", ("50% 100%", "50% 0%")); sg = 1 if tin == "fold" else -1
            for c, og, r in (("ha", o[0], 88 * sg), ("hb", o[1], -88 * sg)):
                self.js.append(f'tl.fromTo("#{i} .{c}",{{{ax}:{r},transformOrigin:"{og}"}},{{{ax}:0,duration:{q},ease:"power3.out"}},{n(t0):.3f});tl.set("#{i} .{c}",{{opacity:0}},{n(land) + .05:.3f});')
        if tin == "turn":
            for y in range(ny):
                for x in range(nx):
                    d = (x + y) / (nx + ny - 2) * .36; k = f"#{i}q{x + y * nx}"
                    self.js.append(f'tl.fromTo("{k}",{{rotationY:-90}},{{rotationY:0,duration:.26,ease:"power2.out"}},{n(t0) + d:.3f});tl.set("{k}",{{opacity:0}},{n(land) + .05:.3f});')
        if tin == "dice":
            D = W * .62 if W > H else W * 1.05; j = self.uid("d"); q2 = .62
            self.js.append(f'tl.fromTo("#{i}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:{q2},ease:"none"}},{n(t0):.3f});')
            self.html.append(f'<div class="clip layer" id="{j}" data-start="{n(t0):.3f}" data-duration="{q2 + .3:.3f}" data-track-index="8" style="inset:0;z-index:{z + 60}"><div class="in"><img class="dd" src="assets/img/dice.png" style="position:absolute;left:{-D / 2:.0f}px;top:{(H - D) / 2:.0f}px;width:{D:.0f}px;height:{D:.0f}px;object-fit:contain"></div></div>')
            X = D * .75
            self.js.append(f'tl.fromTo("#{j} .dd",{{x:0,rotation:-300}},{{x:{W},rotation:0,duration:{q2},ease:"none"}},{n(t0):.3f});tl.to("#{j} .dd",{{x:{W + X:.0f},rotation:120,duration:.24,ease:"none"}},{n(t0) + q2:.3f});')
            self.js.append(f'tl.fromTo("#{j} .in",{{y:0}},{{y:{-H * .12:.0f},duration:{q2 / 4},ease:"power2.out",repeat:3,yoyo:true}},{n(t0):.3f});')
        if shake:
            k = max(1, int((b - a) / .2542) - 1); k -= 1 - k % 2
            self.js.append(f'tl.fromTo("#{i} .jo",{{y:0,rotation:0}},{{y:{-shake},rotation:{shake * .03:.2f},duration:.2542,ease:"sine.inOut",repeat:{k},yoyo:true}},{n(a):.3f});')
        return i

    def road(self, rows, a, b, size=78, y=0, h=None, cw=None, stay=None, z=90, end=None, xl=0, xr=0):
        """rows: [[(word, time, kind)...]...]; kind 'stay' = the car does not move on to this square (it is stuck)"""
        v = self.vis(a, b)
        if not v: return
        h = h or round(size * 1.6); cw = cw or round(h * 2.05); j = self.uid("r"); out = []; n = lambda t: max(t - self.t0, 0); flat = [w for r in rows for w in r]; hop = []
        c = []
        for w in flat:
            k = self.uid("q"); kd = w[2] if len(w) > 2 else ""; col = COL[self.ci % 4]; self.ci += 1
            stuck = kd == "stay"
            c.append((k, f'<div class="sq {col}" id="{k}"><span>{w[0]}</span>' + ("" if stuck else '<img class="car" src="assets/img/token.png">') + "</div>"))
            if not stuck: hop.append((k, w[1]))
            self.js.append(f'tl.fromTo("#{k} span",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.16,ease:"power3.out"}},{n(w[1] - .05):.3f});')
            self.js.append(f'tl.fromTo("#{k}",{{y:0}},{{y:9,duration:.07,ease:"power2.out",repeat:1,yoyo:true}},{n(w[1] - .02):.3f});')
        m = 0
        for q, r in enumerate(rows):
            out.append(f'<div class="road" style="top:{q * (h + round(cw * .5))}px">{"".join(x[1] for x in c[m:m + len(r)])}</div>'); m += len(r)
        self.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="9" style="left:{xl}px;right:{xr}px;top:{y}px;height:{h}px;z-index:{z};overflow:visible;--h:{h}px;--cw:{cw}px;font-size:{size}px"><div class="in">{"".join(out)}</div></div>')
        self.js.append(f'tl.fromTo("#{j} .in",{{y:{self.H - y + cw}}},{{y:0,duration:.24,ease:"back.out(1.3)"}},{n(a):.3f});tl.fromTo("#{j} .in",{{y:0}},{{y:{self.H - y + cw},duration:.14,ease:"power2.in",immediateRender:false}},{n(b - .15):.3f});')
        up = 74 if len(rows) == 1 else 20      # two rows: a low hop, or the car would cover the word above
        for e, (k, t) in enumerate(hop):
            g = min(.1, (hop[e + 1][1] - t) / 2.2) if e + 1 < len(hop) else .1
            pre = min(.1, (t - hop[e - 1][1]) / 2.2) if e else .16
            sel = f"#{k} .car"
            self.js.append(f'tl.fromTo("{sel}",{{x:-120,y:{-up},rotation:-13,opacity:1}},{{x:0,y:0,rotation:0,opacity:1,duration:{pre:.3f},ease:"power2.in",immediateRender:false}},{n(t - pre):.3f});')
            if e + 1 < len(hop):
                g = min(.1, (hop[e + 1][1] - t) / 2.2); t2 = hop[e + 1][1] - 2 * g
                self.js.append(f'tl.fromTo("{sel}",{{x:0,y:0,rotation:0}},{{x:120,y:{-up},rotation:-13,duration:{g:.3f},ease:"power2.out",immediateRender:false}},{n(t2):.3f});tl.set("{sel}",{{opacity:0}},{n(t2 + g):.3f});')
            stuck = [w for w in flat if len(w) > 2 and w[2] == "stay" and w[1] > t]
            if e + 1 == len(hop) and stuck:   # engine runs, wheels don't
                r = max(1, int((b - .3 - stuck[0][1]) / .06)); r -= 1 - r % 2
                self.js.append(f'tl.fromTo("{sel}",{{x:-3,y:0}},{{x:4,y:-3,duration:.06,ease:"none",repeat:{r},yoyo:true,immediateRender:false}},{n(stuck[0][1]):.3f});')

    def shout(self, text, t, x, y, size=120, rot=-7, hold=.62, col="r", z=95):
        v = self.vis(t - .05, t + hold)
        if not v: return
        j = self.uid("h")
        self.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="10" style="left:0;top:0;width:{self.W}px;height:{self.H}px;z-index:{z};overflow:visible"><div class="in"><div class="sh {col}" style="left:{x}px;top:{y}px;font-size:{size}px;transform-origin:50% 50%">{text}</div></div></div>')
        self.tw(f"#{j} .sh", {"scale": 2.1, "opacity": 0, "rotation": rot * 2.4}, {"scale": 1, "opacity": 1, "rotation": rot}, t - .05, .13, "power3.out")

    def card(self, en, kn, a, b, x, y, w=360, rot=5, es=50, ks=38, z=80):
        v = self.vis(a, b)
        if not v: return
        j = self.uid("c"); h = round(w * 1.5); n = lambda t: max(t - self.t0, 0)
        self.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="11" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z};overflow:visible"><div class="in" style="overflow:visible"><div class="cd" style="inset:0"><div class="t"><div class="f"><img src="assets/img/card.png"><div class="m"><div style="font-size:{es}px">{en}</div><div class="k" style="font-size:{ks}px">{kn}</div></div></div><div class="f b"><img src="assets/img/cardback.png"></div></div></div></div></div>')
        self.js.append(f'tl.fromTo("#{j} .t",{{x:{self.W - x + 60},y:120,rotation:40,rotationY:-180}},{{x:0,y:0,rotation:{rot},rotationY:-180,duration:.3,ease:"power3.out"}},{n(a):.3f});tl.to("#{j} .t",{{rotationY:0,duration:.3,ease:"back.out(1.5)"}},{n(a) + .34:.3f});tl.to("#{j} .t",{{y:-{y + h + 80},rotation:{rot - 14},duration:.2,ease:"power2.in"}},{n(b - .21):.3f});')
