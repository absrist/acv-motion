"""Chrome and frosted glass (Kannada Klub, Yaaridu?, Jan 2 2027).
Words are inflated like balloons and polished: every pixel gets a slope, every slope looks up a studio reflection.
Two reflections per word (the studio turned a little) cross-fade, so the metal seems to flow."""
import hashlib, json, os, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from sprite_kit import shoot
from story_kit import Page
from visor_kit import fog
G = lambda a, r: nd.gaussian_filter(a.astype(float), r)
SRC = 200; PAD = 26


def studio(u, v, turn, pink):
    """colour seen in direction (u right, v up): ice sky, white horizon, dark floor, a pink softbox and a blue one"""
    v = v + .16 * np.sin(u * 3.1 + turn * 2.4) + .05 * np.sin(u * 9 + turn * 5); K = np.array([(-1.2, 20, 24, 38), (-.62, 62, 70, 96), (-.30, 150, 160, 184), (-.10, 232, 238, 246), (-.035, 26, 30, 46), (.05, 40, 50, 78), (.22, 118, 150, 198), (.48, 206, 226, 248), (.72, 255, 255, 255), (1.2, 196, 214, 240)], float)
    o = np.stack([np.interp(v, K[:, 0], K[:, c]) for c in (1, 2, 3)], -1); p = np.exp(-(((u - .55 + turn * .5) / .24) ** 2 + ((v + .34) / .30) ** 2)) * pink; q = np.exp(-(((u + .6 + turn * .4) / .2) ** 2 + ((v - .12) / .34) ** 2)) * .7
    o = o * (1 - .72 * p[..., None]) + np.array([255, 52, 150]) * .95 * p[..., None]; o = o * (1 - .5 * q[..., None]) + np.array([110, 205, 255]) * .6 * q[..., None]; return o


def metal(mask):
    """grey text -> two looks of the same chrome word (RGBA) and its soft shadow"""
    ys, xs = np.where(mask > 60); m = np.pad(mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1], PAD).astype(float); m = np.clip((G(m, 1.6) - 92) * 3.2 + 110, 0, 255); ink = m > 120; d = nd.distance_transform_edt(ink); r = 15.0
    z = np.sqrt(np.clip(1 - (1 - np.minimum(d / r, 1)) ** 2, 0, 1)) * r; z = G(z, 2.1) + .35 * G(z, 6); gy, gx = np.gradient(z); nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx * nz, gy * nz; u, v = 2 * nz * nx, 2 * nz * ny; h, w = m.shape; Y = np.mgrid[0:h, 0:w][0] / h; out = []
    for t in (0.0, .55):
        c = studio(u, v + (.5 - Y) * .55 + .12, t, 1.0); rim = np.clip(1 - d / 2.6, 0, 1) * ink; c = c * (1 - .55 * rim[..., None]); out.append(np.dstack([np.clip(c, 0, 255), G(m, .7)]).astype(np.uint8))
    return out


class Words:
    def __init__(s, folder):
        s.d = folder; os.makedirs(folder, exist_ok=True); s.f = os.path.join(folder, "sizes.json"); s.s = json.load(open(s.f, encoding="utf-8")) if os.path.exists(s.f) else {}; s.q = {}

    def word(s, t):
        n = "c_" + hashlib.md5(t.encode()).hexdigest()[:10]
        if t in s.s: return (n, *s.s[t])
        s.q[t] = n; return n, round(len(t) * SRC * .5) + 2 * PAD, SRC + 2 * PAD

    def draw(s):
        T = sorted(s.q, key=len); n = len(T)
        for k in range(0, n, 12):
            L = T[k:k + 12]; cw = round(SRC * 1.15 * max(map(len, L))) + 60; ch = round(SRC * 1.9); A = shoot([(t, f"font:800 {SRC}px/{ch}px AK;font-stretch:112%;padding-left:30px", cw, ch) for t in L], 1)
            with ThreadPoolExecutor(4) as ex: R = list(ex.map(metal, A))
            for t, r in zip(L, R):
                for e, z in zip("ab", r): Image.fromarray(z, "RGBA").save(os.path.join(s.d, f"{s.q[t]}{e}.png"), compress_level=3)
                s.s[t] = [r[0].shape[1], r[0].shape[0]]
        s.q = {}; json.dump(s.s, open(s.f, "w", encoding="utf-8"), ensure_ascii=False); return n


CSS = """.ly{position:absolute}.ly .a{position:absolute;inset:0}.ly img{display:block}.cam{position:absolute;inset:-3%}.cam img{width:100%;height:100%;object-fit:cover}.w img{position:absolute;inset:0;width:100%;height:100%}
.pane{position:absolute;inset:0;border-radius:44px;overflow:hidden}.pane .sh{position:absolute;inset:0;border-radius:44px;background:linear-gradient(115deg,#ffffff66 0%,#ffffff1f 22%,#ffffff0a 48%,#ffffff2e 78%,#ffffff12 100%);box-shadow:inset 0 2px 1px #fffffff0,inset 2px 0 1px #ffffff90,inset 0 -2px 1px #ffffff70,inset -2px 0 1px #ffffff55,inset 0 0 44px #ffffff33}.pane .sw{position:absolute;top:-30%;height:160%;width:26%;background:linear-gradient(90deg,#fff0,#ffffff70,#fff0);transform-origin:50% 50%}"""


class Glass(Page):
    def __init__(s, name, W, H, dur, words, t0=0.0, **k): k["css"] = CSS + k.get("css", ""); super().__init__(name, W, H, dur, t0, bg="#0a0d16", **k); s.wd = words; s.ln = 0; s.pics = []; s.hits = []

    def lay(s, inner, a, b, box, z, css="", cls=""):
        v = s.vis(a, b)
        if not v: return None
        i = s.uid("l"); x, y, w, h = box; s.ln += 1
        s.html.append(f'<div class="clip ly {cls}" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + s.ln % 90}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;z-index:{z};{css}">{inner}</div>'); return i

    def look(s, img, a, b, cam, how="cut", pos="50% 50%"):
        """how: cut | lift (two doors part) | slats (six mirror strips turn) | frost (sharpens out of frosted glass)"""
        W, H = s.W, s.H; s0, s1, x0, x1, y0, y1 = cam; s.pics.append((a, b, img, pos)); pic = f'<div class="cam"><img src="assets/img/{img}.jpg" style="object-position:{pos}"></div>'; t = a > s.t0 + .05
        n = {"lift": 2, "slats": 6}.get(how, 1) if t else 1; w = W / n; z = 2 + len(s.pics)
        if n == 1: i = s.lay(f'<div class="a k" style="overflow:hidden">{pic}</div>', a, b, (0, 0, W, H), z)
        else: i = s.lay("".join(f'<div class="a k k{q}" style="left:{w * q:.1f}px;width:{w + 1:.1f}px;right:auto;overflow:hidden"><div style="position:absolute;left:{-w * q:.1f}px;top:0;width:{W}px;height:{H}px">{pic}</div></div>' for q in range(n)), a, b, (0, 0, W, H), z, "overflow:hidden")
        if not i: return
        s.tw(f"#{i} .cam", dict(scale=s0, x=x0, y=y0), dict(scale=s1, x=x1, y=y1), a, b - a, "sine.inOut")
        if n == 2: s.tw(f"#{i} .k0", dict(x=-w), dict(x=0), a, .42, "power3.out"); s.tw(f"#{i} .k1", dict(x=w), dict(x=0), a, .42, "power3.out"); s.seam(a, W / 2, 1)
        if n == 6:
            for q in range(6): s.tw(f"#{i} .k{q}", dict(scaleX=0), dict(scaleX=1), a + .035 * q, .26, "power2.out")
        if how == "frost" and t: s.tw(f"#{i} .k", dict(opacity=0, filter="blur(30px) brightness(1.5)"), dict(opacity=1, filter="blur(0px) brightness(1)"), a, .6, "power2.out")
        for h in s.hits:
            if a + .5 <= h < b - .15: s.js.append(f'tl.fromTo("#{i}",{{scale:1.018}},{{scale:1,duration:.3,ease:"power2.out",immediateRender:false}},{h - s.t0:.3f});')

    def seam(s, a, x, z):
        i = s.lay('<div class="a" style="background:linear-gradient(90deg,#fff0,#fff 45%,#bfe6ff 55%,#fff0)"></div>', a + .2, a + .75, (x - 7, 0, 14, s.H), 60)
        if i: s.tw(f"#{i} .a", dict(opacity=1, scaleX=2.4), dict(opacity=0, scaleX=.3), a + .2, .5, "power2.out")

    def line(s, rows, a, b, at, maxw, fs, gap=.22, pane=True):
        """rows of (word, time) in chrome on one frosted pane. at = (cx, cy)"""
        W, H = s.W, s.H; p = [q for q in s.pics if q[0] <= a + .2][-1]; img, pos = p[2], p[3]; cx, cy = at; M = [[s.wd.word(t) for t, _ in r] for r in rows]; iw = lambda m: m[1] - 2 * PAD; full = lambda r: sum(map(iw, r)) + gap * SRC * (len(r) - 1)
        k = min([fs / SRC] + [maxw / full(r) for r in M]); lh = SRC * 1.2 * k; pw = max(full(r) for r in M) * k + 110; ph = lh * len(rows) + 64; x0, y0 = cx - pw / 2, cy - ph / 2
        if pane:
            i = s.lay(f'<div class="pane"><div class="bl" style="position:absolute;left:{-x0:.1f}px;top:{-y0:.1f}px;width:{W}px;height:{H}px;background:url(assets/img/{img}_f.jpg) {pos}/cover;filter:brightness(.5) saturate(1.5) contrast(1.15)"></div><div class="sh"></div><div class="sw"></div></div>', a - .12, b, (x0, y0, pw, ph), 40, "filter:drop-shadow(0 22px 34px #0007)")
            if i: s.tw(f"#{i} .pane", dict(scale=.86, opacity=0, y=34), dict(scale=1, opacity=1, y=0), a - .12, .28, "power3.out"); s.tw(f"#{i} .sw", dict(x=-pw * .5, rotation=18), dict(x=pw * 1.3, rotation=18), a + .1, max(min(b - a, 1.6), .6), "power1.inOut")
        for n, (r, m) in enumerate(zip(rows, M)):
            x = cx - full(m) * k / 2; yc = y0 + 32 + lh * (n + .5)
            for (t, at_), (f, w, h) in zip(r, m):
                hh = min(h - 2 * PAD, SRC * 1.0); i = s.lay(f'<div class="a w"><img src="assets/img/ch/{f}a.png"><img class="g" src="assets/img/ch/{f}b.png"></div>', at_ - .05, b, (x - PAD * k, yc - (PAD + hh / 2) * k, w * k, h * k), 46 + n, "filter:drop-shadow(0 6px 7px #0008)")
                if i: s.tw(f"#{i} .w", dict(scale=.4, opacity=0, rotation=-7), dict(scale=1, opacity=1, rotation=0), at_ - .05, .22, "back.out(1.7)"); s.tw(f"#{i} .g", dict(opacity=0), dict(opacity=1), at_ + .05, max(b - at_ - .1, .3), "sine.inOut")
                x += (iw((f, w, h)) + gap * SRC) * k
