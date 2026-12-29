"""One unbroken sideways journey (Kannada Klub, Full Tank, Dec 29 2026).
Every picture is a piece of the same road: it is pushed in and pushed out in the travel direction, a thing at the roadside
(lorry, palm, pillar, boat) runs with the join and hides it. Words are boards that drop from a highway sign frame."""
import os
from story_kit import Page

CSS = """@font-face{font-family:NK;src:url("assets/fonts/NotoSansKannada.ttf");font-weight:100 900;font-stretch:62.5% 100%}
@font-face{font-family:OV;src:url("assets/fonts/Overpass.ttf");font-weight:100 900}
.gan{position:absolute;left:-60px;right:-60px;height:var(--h);background:repeating-linear-gradient(60deg,#0000 0 26px,#8d979c 26px 31px,#0000 31px 52px),repeating-linear-gradient(-60deg,#0000 0 26px,#737d82 26px 31px,#0000 31px 52px);border-top:9px solid #aab3b7;border-bottom:9px solid #858f94;filter:drop-shadow(0 6px 6px #0007)}
.row{position:absolute;left:0;right:0;display:flex;align-items:flex-start;justify-content:center;gap:16px;perspective:1100px}
.bd{position:relative;transform-origin:50% -14px;font-family:OV,NK;font-weight:800;line-height:1.18;white-space:nowrap;color:#fff;background:linear-gradient(180deg,#0f7a4b,#0a6a3f);border-radius:12px;padding:.24em .42em .2em;box-shadow:inset 0 0 0 5px #0a6a3f,inset 0 0 0 9px #fff,0 14px 20px #0009}
.bd:before,.bd:after{content:"";position:absolute;top:-16px;width:7px;height:18px;background:#8a9499}.bd:before{left:16%}.bd:after{right:16%}
.bd.b{background:linear-gradient(180deg,#1b56b8,#14469c);box-shadow:inset 0 0 0 5px #14469c,inset 0 0 0 9px #fff,0 14px 20px #0009}
.bd.y{background:linear-gradient(180deg,#ffd21f,#f3b900);color:#17130a;box-shadow:inset 0 0 0 5px #f3b900,inset 0 0 0 9px #17130a,0 14px 20px #0009}
.bd.r{background:linear-gradient(180deg,#d3262a,#b3171d);box-shadow:inset 0 0 0 5px #b3171d,inset 0 0 0 9px #fff,0 14px 20px #0009}
.rs{position:absolute;border-radius:50%;background:#fbfaf5;display:flex;align-items:center;justify-content:center;text-align:center;font-family:OV,NK;font-weight:900;color:#16130f;line-height:.98;box-shadow:0 16px 26px #000a}
.rs:before{content:"";position:absolute;inset:0;border-radius:50%;border:var(--b) solid #d0161c}
.pole{position:absolute;left:50%;width:18px;margin-left:-9px;background:linear-gradient(90deg,#6f787c,#c9d0d3 45%,#7d868a)}
.wp{position:absolute;top:0;height:100%;filter:blur(5px)}
.ga text{font-family:OV;font-weight:800}
.ms{position:absolute;text-align:center;font-family:OV,NK;font-weight:800;color:#15130f;background:linear-gradient(180deg,#f2b600 0 34%,#f6f3ea 34%);box-shadow:inset 0 0 0 2px #0003,0 10px 16px #0009}
"""
T = .46  # length of one push
E = "power2.inOut"


class Side(Page):
    def __init__(self, *a, beat=.3488, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.beat = beat; self.m = 0

    def scene(self, img, a, b, din=1, dout=1, qi=T, qo=T, ei=E, eo=E, pan=70, zoom=1.12, pos="50% 50%", jolt=0, first=False, last=False, inner="", oy=50, ox=50, cam=None, drift=None):
        """din/dout: which way the world runs at the cut in / the cut out (1: to the right, the car drives left; -1: the way home)."""
        t0 = a if first else a - qi / 2; t1 = b if last else b + qo / 2
        v = self.vis(t0, t1)
        if not v: return None
        i = self.uid("s"); self.m += 1; W = self.W
        im = f'<img src="assets/img/{img}" style="object-position:{pos}">'
        self.html.append(f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.m % 3}" style="inset:0;z-index:{2 + self.m % 2}"><div class="in"><div class="jo" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%">{im}</div></div>{inner}</div></div>')
        s0, s1 = cam or (zoom, zoom); d = dout if drift is None else drift
        self.tw(f"#{i} .cam", {"scale": s0, "x": -pan * d}, {"scale": s1, "x": pan * d}, t0, t1 - t0, "sine.inOut" if cam else "none")
        if not first: self.tw(f"#{i} .in", {"x": -W * din}, {"x": 0}, t0, qi, ei)
        if not last:
            self.js.append(f'tl.fromTo("#{i} .in",{{x:0}},{{x:{W * dout},duration:{qo},ease:"{eo}",immediateRender:false}},{t1 - qo - self.t0:.3f});')
        if jolt:
            n = max(1, int((b - a) / (self.beat / 2)) - 1); n -= 1 - n % 2
            self.js.append(f'tl.fromTo("#{i} .jo",{{y:0}},{{y:{-jolt},duration:{self.beat / 2:.4f},ease:"sine.inOut",repeat:{n},yoyo:true}},{max(a - self.t0, 0):.3f});')
        return i

    def wipe(self, img, t, w, dr=1, z=9, q=T):
        """a thing at the roadside that runs with the join of two pictures"""
        v = self.vis(t - q / 2, t + q / 2)
        if not v or t - q / 2 < self.t0: return
        i = self.uid("w"); W = self.W
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="7" style="inset:0;z-index:{z}"><div class="in"><img class="wp" src="assets/img/{img}" style="left:{-w / 2:.0f}px;width:{w}px;height:112%;top:-6%;object-fit:fill"></div></div>')
        a, b = (-w * .5, W + w * .5) if dr > 0 else (W + w * .5, -w * .5)  # comes in and goes out whole; the join stays behind it all the way
        self.tw(f"#{i} .in", {"x": a}, {"x": b}, t - q / 2, q, E)

    def boards(self, groups, h=40, top=0, gap=14, left=0, right=0):
        """groups: [(size, [[(word, time, colour)...] row, ...])] all hang in the same place: the next group flips the last one away"""
        out, g0 = [f'<div class="gan" style="--h:{h}px;top:{top}px"></div>'], None
        for n, (size, rows) in enumerate(groups):
            j = self.uid("r"); y = 0; inn = []
            for r in rows:
                c = []
                for w in r:
                    k = self.uid("b"); c.append(f'<div class="bd {w[2] if len(w) > 2 else ""}" id="{k}" style="font-size:{size}px">{w[0]}</div>'); self.pend.append((k, w[1]))
                inn.append(f'<div class="row" style="top:{y}px">{"".join(c)}</div>'); y += round(size * 1.62) + gap
            out.append(f'<div id="{j}" style="position:absolute;left:{left}px;right:{right}px;top:{top + h + 28}px;height:10px;transform-origin:50% -20px">{"".join(inn)}</div>')
            if n + 1 < len(groups): self.off.append((j, groups[n + 1][1][0][0][1]))
        return "".join(out)

    off = []
    pend = []

    def flush(self):
        for j, t in self.pend:
            at = t - .09 - self.t0
            if at < 0: continue
            self.js.append(f'tl.fromTo("#{j}",{{rotationX:-96,opacity:0}},{{rotationX:0,opacity:1,duration:.34,ease:"back.out(2.4)"}},{at:.3f});')
        for j, t in self.off:
            at = max(t - .17 - self.t0, 0)
            self.js.append(f'tl.fromTo("#{j}",{{y:0,opacity:1}},{{y:-260,opacity:0,duration:.11,ease:"power2.in",immediateRender:false}},{at:.3f});')
        self.pend.clear(); self.off.clear()


def gauge(p, a, b, fuel, km, x, y, s=1.0, z=30, place=()):
    """fuel dial (fuel: [(time, 0..1)]) and a milestone that counts (km: [(time, number)]); place: [(time, name)]"""
    v = p.vis(a, b); i = p.uid("g")
    if not v: return
    ang = lambda f: -64 + 128 * f
    import math
    tick = "".join(f'<line x1="{120 + 92 * math.sin(math.radians(q)):.1f}" y1="{124 - 92 * math.cos(math.radians(q)):.1f}" x2="{120 + (74 if n % 2 == 0 else 82) * math.sin(math.radians(q)):.1f}" y2="{124 - (74 if n % 2 == 0 else 82) * math.cos(math.radians(q)):.1f}" stroke="{"#ff5a3c" if n < 2 else "#f7f3e6"}" stroke-width="{6 if n % 2 == 0 else 3}"/>' for n, q in enumerate(range(-64, 65, 16)))
    names = "".join(f'<div class="nm" id="{i}n{n}" style="position:absolute;left:0;right:0;top:0;height:34%;display:flex;align-items:center;justify-content:center;font-size:{27 if len(q[1]) < 6 else 19}px;opacity:{1 if n == 0 else 0}">{q[1]}</div>' for n, q in enumerate(place))
    p.html.append(f'''<div class="clip layer ga" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="8" style="left:{x}px;top:{y}px;width:420px;height:180px;z-index:{z};overflow:visible"><div class="in" style="transform:none"><div class="gs" style="position:absolute;left:0;top:0;width:420px;height:180px;zoom:{s}">
<svg viewBox="0 0 240 150" style="position:absolute;left:0;top:0;width:270px;filter:drop-shadow(0 10px 12px #000a)"><path d="M12 146 A112 112 0 1 1 228 146 Z" fill="#14161a" stroke="#c9ced2" stroke-width="5"/>{tick}
<text x="33" y="138" font-size="27" fill="#ff5a3c">E</text><text x="191" y="138" font-size="27" fill="#f7f3e6">F</text><g transform="translate(105,62) scale(1.25)" fill="#f7f3e6"><path d="M2 2h12v20H2z M4.5 5v6h7V5z" fill-rule="evenodd"/><path d="M15 8l4 3v8a2 2 0 0 0 3 0V9l-4-4" fill="none" stroke="#f7f3e6" stroke-width="2"/></g>
<circle class="lamp" cx="120" cy="112" r="0" fill="#ffb000"/><g class="nd" style="transform-origin:120px 124px"><path d="M116.5 128 L119 40 L121 40 L123.5 128 Z" fill="#ff7a1a"/></g><circle cx="120" cy="124" r="11" fill="#2b2f35" stroke="#8d9499" stroke-width="3"/></svg>
<div class="ms" style="position:absolute;left:284px;top:4px;width:128px;height:164px;border-radius:64px 64px 6px 6px">{names}<div class="kmn" style="position:absolute;left:0;right:0;top:40%;font-size:54px;line-height:1">{km[0][1]}</div><div style="position:absolute;left:0;right:0;top:75%;font-size:24px;line-height:1">km</div></div></div></div></div>''')
    p.js.append(f'tl.set("#{i} .nd",{{rotation:{ang(fuel[0][1]):.1f},svgOrigin:"120 124"}},0);')
    for (t0, f0), (t1, f1) in zip(fuel, fuel[1:]):
        if t1 <= t0 or t1 < p.t0: continue
        p.js.append(f'tl.fromTo("#{i} .nd",{{rotation:{ang(f0):.1f},svgOrigin:"120 124"}},{{rotation:{ang(f1):.1f},svgOrigin:"120 124",duration:{t1 - max(t0, p.t0):.3f},ease:"{"elastic.out(1,.45)" if t1 - t0 < 1.6 else "sine.inOut"}",immediateRender:false}},{max(t0 - p.t0, 0):.3f});')
    for (t0, k0), (t1, k1) in zip(km, km[1:]):
        if t1 <= t0 or t1 < p.t0 or k0 == k1: continue
        p.js.append(f'tl.fromTo("#{i} .kmn",{{textContent:{k0}}},{{textContent:{k1},snap:{{textContent:1}},duration:{t1 - max(t0, p.t0):.3f},ease:"none",immediateRender:false}},{max(t0 - p.t0, 0):.3f});')
    for n in range(1, len(place)):
        at = place[n][0] - p.t0
        p.js.append(f'tl.set("#{i}n{n - 1}",{{opacity:0}},{max(at, 0):.3f});tl.set("#{i}n{n}",{{opacity:1}},{max(at, 0):.3f});')
    return i
