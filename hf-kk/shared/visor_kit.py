"""Inside a wet helmet visor (Kannada Klub, Helmet Haakko, Jan 2 2027).
Every sung line is a breath: a patch of the glass fogs up and the words are wiped clear in it, then they drip.
Chrome sets the words (so Kannada joins), numpy rounds them like a fingertip and hangs real drips from their lowest points."""
import hashlib, json, os, math, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from sprite_kit import shoot
from story_kit import Page
G = lambda a, r: nd.gaussian_filter(a.astype(float), r)
SRC = 200; PAD = 30; TAIL = 190


def wiped(mask, seed):
    """grey text -> (letters, drips, rim light), all with TAIL px of room below for the drips"""
    rng = np.random.default_rng(seed); ys, xs = np.where(mask > 60); m = np.pad(mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((PAD, PAD + TAIL), (PAD, PAD))).astype(float); h, w = m.shape
    m = np.clip((G(m, 4.2) - 104) * 7 + 128, 0, 255); ink = m > 128; low = np.where(ink.any(0), h - 1 - np.argmax(ink[::-1], 0), 0); d = np.zeros((h, w)); Y, X = np.mgrid[0:h, 0:w]
    c = [x for x in range(PAD + 4, w - PAD - 4) if low[x] and low[x] >= low[max(x - 12, 0):x + 13].max()]; pick = []
    for x in rng.permutation(c):
        if all(abs(x - p) > 34 for p in pick): pick.append(int(x))
        if len(pick) >= max(2, w // 120): break
    for x in pick:
        y0 = int(low[x]) - 10; L = int(rng.uniform(45, TAIL - 14)); r = rng.uniform(3.0, 5.2); ph = rng.uniform(0, 6); yy = np.arange(y0, min(y0 + L, h - 14)); cx = x + np.sin(yy / 31 + ph) * 2.2
        for y, q in zip(yy, cx):
            k = r * (1 - .35 * (y - y0) / L); a, b = int(q - k - 3), int(q + k + 4); d[y, a:b] = np.maximum(d[y, a:b], np.clip((k + .7 - abs(np.arange(a, b) - q)) * 255, 0, 255))
        e = yy[-1]; R = r * 1.75; d = np.maximum(d, np.clip((R + .7 - np.hypot(X - cx[-1], (Y - e) * .82)) * 255, 0, 255))
    def rim(z):
        s = G(z, 2.0) / 255; gy, gx = np.gradient(s); hi = np.clip((gy * .85 + gx * .5) * -12, 0, 1); lo = np.clip((gy * .85 + gx * .5) * 13, 0, 1)   # wet edge: light below right, dark above left
        o = np.zeros((h, w, 4)); o[..., :3] = np.where((hi > lo)[..., None], 255, 0); o[..., 3] = np.maximum(hi * 120, lo * 110); return o.astype(np.uint8)
    return m, d, rim(m), rim(d)


class Words:
    def __init__(s, folder):
        s.d = folder; os.makedirs(folder, exist_ok=True); s.f = os.path.join(folder, "sizes.json"); s.s = json.load(open(s.f, encoding="utf-8")) if os.path.exists(s.f) else {}; s.q = {}

    def word(s, t):
        n = "v_" + hashlib.md5(t.encode()).hexdigest()[:10]
        if t in s.s: return (n, *s.s[t])
        s.q[t] = n; return n, round(len(t) * SRC * .5) + 2 * PAD, SRC + 2 * PAD + TAIL

    def draw(s):
        T = sorted(s.q, key=len); n = len(T)
        for k in range(0, n, 12):
            L = T[k:k + 12]; cw = round(SRC * 1.1 * max(map(len, L))) + 60; ch = round(SRC * 1.9); A = shoot([(t, f"font:700 {SRC}px/{ch}px AK;font-stretch:100%;padding-left:30px", cw, ch) for t in L], 1)
            with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda z: wiped(z[1], sum(map(ord, z[0])) % 997), zip(L, A)))
            for t, (m, d, r1, r2) in zip(L, R):
                f = os.path.join(s.d, s.q[t]); W = np.full(m.shape + (3,), 255, np.uint8)
                for z, e in ((m, "m"), (d, "d")): Image.fromarray(np.dstack([W, z.astype(np.uint8)]), "RGBA").save(f"{f}_{e}.png", compress_level=3)
                for z, e in ((r1, "mr"), (r2, "dr")): Image.fromarray(z, "RGBA").save(f"{f}_{e}.png", compress_level=3)
                s.s[t] = [m.shape[1], m.shape[0]]
        s.q = {}; json.dump(s.s, open(s.f, "w", encoding="utf-8"), ensure_ascii=False); return n


def fog(src, dst, seed=1, lift=.42):
    """the same picture through a fogged glass: blurred, a little paler, full of tiny beads"""
    i = Image.open(src).convert("RGB"); w = 1280; h = round(i.height * w / i.width); a = np.asarray(i.resize((w, h), Image.LANCZOS)).astype(float); b = np.dstack([G(a[..., c], 17) for c in range(3)]); g = np.dstack([G(a[..., c], 90) for c in range(3)])
    rng = np.random.default_rng(seed); n = G(rng.normal(size=(h, w)), 1.1); n /= n.std(); big = G(rng.normal(size=(h, w)), 26); big /= big.std()
    o = b * .86 + (g * .7 + 52) * (lift + .05 * big)[..., None] + (np.clip(n, 0, 4) * 7 - 2)[..., None] * (.5 + b.mean(-1) / 140)[..., None]; Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(dst, quality=88)


def beads(path, W, H, n, seed):
    """still drops on the glass: each one a tiny upside-down lens, dark on top, bright at the bottom, one white glint"""
    if os.path.exists(path): return
    rng = np.random.default_rng(seed); im = np.zeros((H, W, 4))
    for _ in range(n):
        r = 1.6 + 13 * rng.random() ** 5; x, y = rng.uniform(0, W), rng.uniform(0, H); k = int(r * 1.5) + 3; x0, x1, y0, y1 = max(int(x) - k, 0), min(int(x) + k, W), max(int(y) - k, 0), min(int(y) + k, H)
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(float); u, v = (X - x) / r, (Y - y) / (r * rng.uniform(1.0, 1.3)); d = np.hypot(u, v); a = np.clip((1 - d) * r, 0, 1); t = np.clip((v + .15) * 1.1, 0, 1); L = 235 * t ** 2; A = a * np.where(v < 0, .5 * np.clip(d * 1.2, 0, 1), .22 + .5 * t ** 2); g = np.exp(-((u + .32) ** 2 + (v + .38) ** 2) / .03) * (r > 3)
        L = np.maximum(L, g * 255); A = np.maximum(A, g * .9 * a); c = im[y0:y1, x0:x1]; s = A > c[..., 3] / 255; c[s] = np.dstack([L, L, L, A * 255])[s]
    Image.fromarray(im.astype(np.uint8), "RGBA").save(path, compress_level=4)


def drop(path, R=26):
    """one running drop, 2.4 times as tall as wide"""
    if os.path.exists(path): return
    H, W = int(R * 3.0), R * 2 + 6; Y, X = np.mgrid[0:H, 0:W].astype(float); cy = H - R - 3; u = (X - W / 2) / R; v = np.where(Y > cy, (Y - cy) / R, (Y - cy) / (H - R - 6)); w = np.where(Y > cy, 1, np.clip(1 + v, 0, 1) ** .6); d = np.hypot(u / np.maximum(w, .05), np.where(Y > cy, v, 0)); a = np.clip((1 - d) * 12, 0, 1); t = np.clip((Y - cy + R * .2) / R, 0, 1); L = np.where(t > 0, 90 + 165 * t ** 1.5, 20); A = a * (.30 + .5 * t ** 2 + .25 * np.clip(d - .55, 0, 1)); g = np.exp(-(((X - W * .38) / 4) ** 2 + ((Y - cy + R * .35) / 7) ** 2)); L = np.maximum(L, 255 * g); A = np.maximum(A, g * a * .95)
    Image.fromarray(np.dstack([L, L, L, A * 255]).astype(np.uint8), "RGBA").save(path)


def streaks(path, W, H, n, seed=3):
    """falling rain, seamless top to bottom"""
    if os.path.exists(path): return
    rng = np.random.default_rng(seed); a = np.zeros((H, W))
    for _ in range(n):
        L = int(rng.uniform(50, 190)); x = rng.uniform(0, W - 2); y = int(rng.uniform(0, H)); o = rng.uniform(.10, .5)
        for k in range(L): xx = int(x - k * .06) % W; a[(y + k) % H, xx] = max(a[(y + k) % H, xx], o * math.sin(math.pi * k / L))
    a = nd.gaussian_filter(a, (1.5, .8), mode="wrap") * 1.6; Image.fromarray(np.dstack([np.full((H, W, 3), 235, np.uint8), np.clip(a * 255, 0, 255).astype(np.uint8)]), "RGBA").save(path, compress_level=4)


def rim(path, W, H, col, tall=False):
    """the helmet around the eyes: black padding, a rubber seal, one thin reflection in the signal colour"""
    if os.path.exists(path): return
    Y, X = np.mgrid[0:H, 0:W].astype(float); u, v = (X - W / 2) / (W / 2), (Y - H * .5) / (H / 2); rng = np.random.default_rng(5)
    if tall: d = (abs(u / 1.01) ** 5 + abs(np.where(v < 0, v / .95, v / .955)) ** 4.2) ** .22
    else: d = (abs(u / 1.0) ** 3.6 + abs(np.where(v < 0, (v - .05 * u * u) / .955, (v + .10 * u * u) / .985)) ** 4.4) ** .25
    e = (d - .965) * 1.0; A = np.clip(e / .006, 0, 1); n = G(rng.normal(size=(H, W)), 1.6); n /= n.std(); big = G(rng.normal(size=(H, W)), 14); big /= big.std(); base = 9 + 3.0 * n + 3 * big; c = np.array(col, float)
    glow = np.exp(-((e - .012) / .006) ** 2) * (.55 + .45 * np.sin(u * 2.2 + 1.1)) * (.5 - .5 * v) + .35 * np.exp(-((e - .05) / .03) ** 2) * (.5 + .5 * v)
    rgb = np.clip(base, 0, 40)[..., None] + c * glow[..., None] * .8; sh = np.clip((d - .78) / .19, 0, 1) ** 2.2 * .62; al = np.maximum(A, sh); rgb = np.where(A[..., None] > .01, rgb, 0)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), "RGBA").save(path, compress_level=4)


CSS = """.ly{position:absolute}.ly .a{position:absolute;inset:0}.cam{position:absolute;inset:-3%}.cam img{width:100%;height:100%;object-fit:cover;display:block}.vw{position:absolute;-webkit-mask-size:100% 100%;mask-size:100% 100%}.vw.s{inset:0}.ly img.r{position:absolute;inset:0;width:100%;height:100%}"""


class Visor(Page):
    """shot(): one look through the glass. line(): one breath with words in it."""
    def __init__(s, name, W, H, dur, words, t0=0.0, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(name, W, H, dur, t0, bg="#000", **k); s.wd = words; s.ln = 0; s.now = None; s.pics = []

    def lay(s, inner, a, b, box, z, css=""):
        v = s.vis(a, b)
        if not v: return None
        i = s.uid("l"); x, y, w, h = box; s.ln += 1
        s.html.append(f'<div class="clip ly" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + s.ln % 90}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:{z};{css}">{inner}</div>'); return i

    def look(s, img, a, b, cam, pos="50% 50%", how="cut", blink=.22):
        """cam = scale0, scale1, x0, x1, y0, y1 (px), a head that moves a little"""
        s0, s1, x0, x1, y0, y1 = cam; s.pics.append((a, b, img, pos)); i = s.lay(f'<div class="a k"><div class="cam"><img src="assets/img/{img}.jpg" style="object-position:{pos}"></div></div>', a, b, (0, 0, s.W, s.H), 2, "overflow:hidden")
        if not i: return
        s.tw(f"#{i} .cam", dict(scale=s0, x=x0, y=y0), dict(scale=s1, x=x1, y=y1), a, b - a, "sine.inOut")
        if how == "fade" and a > s.t0 + .05: s.tw(f"#{i} .k", dict(opacity=0), dict(opacity=1), a, .9, "sine.inOut")
        if how == "melt" and a > s.t0 + .05: s.tw(f"#{i} .k", dict(opacity=0, filter="blur(26px)"), dict(opacity=1, filter="blur(0px)"), a, 1.1, "power1.out")

    def line(s, rows, a, b, at, maxw, fs, gap=.20):
        """rows of (word, time); at = (cx, cy, rx, ry) of the breath"""
        W, H = s.W, s.H; p = [q for q in s.pics if q[0] <= a + .25][-1]; img, pos = p[2], p[3]; cx, cy, rx, ry = at
        f = s.lay(f'<div class="a" style="background:url(assets/img/{img}_f.jpg) {pos}/cover;-webkit-mask-image:radial-gradient(ellipse {rx}px {ry}px at {cx}px {cy}px,#000 52%,#000b 70%,#0000 100%);mask-image:radial-gradient(ellipse {rx}px {ry}px at {cx}px {cy}px,#000 52%,#000b 70%,#0000 100%)"></div>', a - .55, b + .55, (0, 0, W, H), 12)
        if f: s.tw(f"#{f} .a", dict(opacity=0), dict(opacity=1), a - .55, .75, "sine.out"); s.tw(f"#{f} .a", dict(opacity=1), dict(opacity=0), b - .1, .6, "sine.in")
        M = [[s.wd.word(t) for t, _ in r] for r in rows]; iw = lambda m: m[1] - 2 * PAD; k = min([fs / SRC] + [maxw / (sum(map(iw, r)) + gap * SRC * (len(r) - 1)) for r in M]); lh = SRC * 1.16 * k; top = cy - lh * len(rows) / 2
        for n, (r, m) in enumerate(zip(rows, M)):
            x = cx - (sum(map(iw, m)) + gap * SRC * (len(r) - 1)) * k / 2; base = top + lh * n + lh * .5
            for (t, at_), (f, w, h) in zip(r, m):
                inkh = h - 2 * PAD - TAIL; y = base - (PAD + min(inkh, SRC * .9) / 2) * k; bx = (x - PAD * k, y, w * k, h * k); bg = f"background:url(assets/img/{img}.jpg) {pos};background-size:cover"
                def piece(e, br): return f'<div class="vw s" style="-webkit-mask-image:url(assets/img/vz/{f}_{e}.png);mask-image:url(assets/img/vz/{f}_{e}.png);overflow:hidden"><div style="position:absolute;left:{-bx[0]:.1f}px;top:{-bx[1]:.1f}px;width:{W}px;height:{H}px;{bg};filter:brightness({br}) saturate(1.15)"></div></div><img class="r" src="assets/img/vz/{f}_{e}r.png">'
                i = s.lay(f'<div class="a m">{piece("m", s.dark)}</div><div class="a d">{piece("d", s.dark * 1.2)}</div>', at_ - .08, b + .35, bx, 14 + n)
                if i:
                    d = min(.16 + .05 * len(t), .55); s.tw(f"#{i} .m", dict(clipPath="inset(0% 100% 0% 0%)"), dict(clipPath="inset(0% 0% 0% 0%)"), at_ - .08, d, "power1.inOut"); s.tw(f"#{i} .d", dict(clipPath="inset(0% 0% 62% 0%)"), dict(clipPath="inset(0% 0% 0% 0%)"), at_ + d * .7, max(b - at_, 1.2), "power2.out"); s.tw(f"#{i}", dict(opacity=1), dict(opacity=0), b - .05, .38, "sine.in")
                x += (iw((f, w, h)) + gap * SRC) * k

    dark = .42; art = ""

    def weather(s, a, b, lvl, seed):
        """lvl 0 = dry, 1 = after rain, 2 = rain, 3 = heavy"""
        W, H = s.W, s.H
        if not lvl: return
        n = "b" if lvl > 1 else "a"; s.lay(f'<img class="r" src="assets/img/{s.art}beads_{n}{seed % 3}.png" style="transform:scaleX({-1 if seed % 2 else 1})">', a, b, (0, 0, W, H), 8)
        if lvl > 1:
            i = s.lay(f'<div class="a" style="top:{-H}px;height:{2 * H}px;background:url(assets/img/{s.art}streaks.png) 0 0/{W}px {H}px"></div>', a, b, (0, 0, W, H), 6, f"overflow:hidden;opacity:{.5 if lvl == 2 else .85}")
            if i:
                c = .62; k = max(1, math.ceil((b - a) / c)); s.js.append(f'tl.fromTo("#{i} .a",{{y:0}},{{y:{H},duration:{c},ease:"none",repeat:{k - 1}}},{max(a - s.t0, 0):.3f});')
        rng = np.random.default_rng(seed * 31 + 7); t = a + rng.uniform(0, .8)
        while t < b - .6 and lvl > 1:
            x = rng.uniform(W * .06, W * .94); z = rng.uniform(.35, .85); d = rng.uniform(1.6, 3.4); y0, y1, y2 = -90, H * rng.uniform(.2, .55), H + 60; e = min(t + d + .1, b); i = s.lay(f'<img class="r" src="assets/img/{s.art}drop.png">', t, e, (x, 0, 58 * z, 78 * z), 9); t += rng.uniform(.5, 1.5) / (lvl - 1)
            if i: u = max(t - t, 0); T = s.html[-1]; g = float(T.split('data-start="')[1].split('"')[0]); s.js.append(f'tl.fromTo("#{i} img",{{y:{y0}}},{{y:{y1:.0f},duration:{d * .55:.2f},ease:"power1.in"}},{g:.3f});tl.to("#{i} img",{{y:{y2},x:{rng.uniform(-14, 14):.0f},duration:{d * .4:.2f},ease:"power2.in"}},{g + d * .58:.3f});')


def assets(folder, W=1920, H=1080, tall=False):
    """everything that doesn't belong to one picture"""
    os.makedirs(folder, exist_ok=True); j = lambda n: os.path.join(folder, n); k = W * H / (1920 * 1080)
    for q in range(3): beads(j(f"beads_a{q}.png"), W, H, int(260 * k), 40 + q); beads(j(f"beads_b{q}.png"), W, H, int(950 * k), 50 + q)
    drop(j("drop.png")); streaks(j("streaks.png"), W, H, int(420 * k))
    for n, c in dict(R=(255, 46, 38), A=(255, 166, 48), G=(38, 255, 150), W=(200, 214, 226)).items(): rim(j(f"rim_{n}.png"), W, H, c, tall)
