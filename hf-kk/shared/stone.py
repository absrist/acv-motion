"""Concrete 3D words (Kannada Klub, Yaavoor Guru Nindu, Jan 2 2027): text set by Chrome (so Kannada joins), then PIL/numpy
pushes it out into thick letters: pale concrete front with pores and chipped edges, sides painted in the town's colour."""
import hashlib, json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
from sprite_kit import shoot
G = lambda a, r: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)
_r = np.random.default_rng(7); _N = {}


def noise(n, r):
    if (n, r) not in _N:
        a = G(_r.integers(0, 256, (n, n)), r); _N[n, r] = (a - a.mean()) / (a.std() + 1e-6)
    return _N[n, r]


def tile(a, h, w, o): return np.take(np.take(a, (np.arange(h) + o) % a.shape[0], 0), (np.arange(w) + o * 3) % a.shape[1], 1)


def stone(mask, depth, side, face="#f0e7d6", seed=0):
    """mask: grey array (255 = ink) -> RGBA picture, pushed down by depth px"""
    ys, xs = np.where(mask > 60); P = 18; m = np.pad(mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((P, P + depth + 22), (P, P))).astype(float); h, w = m.shape
    n1, n2, n3 = (tile(noise(900, r), h, w, seed * 37 % 800) for r in (1, 5, 40))
    m = np.clip((G(m, 1.6) + n2 * 17 - 128) * 3 + 128, 0, 255)   # chipped edge
    c = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
    rgb = np.zeros((h, w, 3)); A = np.zeros((h, w)); sd = c(side)
    sh = np.clip(np.maximum(G(np.roll(m, depth + 8, 0), 9), G(np.roll(m, depth // 2, 0), 11)) * 1.5, 0, 255) * .72; A = np.maximum(A, sh)
    for d in range(depth, 0, -2):
        s = np.roll(m, d, 0) / 255; k = (1.0 - .62 * d / depth) * (1 + .05 * n2); rgb = rgb * (1 - s[..., None]) + (sd * k[..., None]) * s[..., None]; A = np.maximum(A, s * 255)
    b = G(m, 3); gy, gx = np.gradient(b); lit = np.clip((gy * .8 + gx * .6) / 9, -1, 1)     # light from above left
    f = c(face) * (1 + .035 * n3 + .03 * n2 + .035 * n1)[..., None] + lit[..., None] * 38
    pore = (tile(noise(900, 2), h, w, seed * 91 % 700) > 2.55); f[pore] *= .72
    s = (m / 255)[..., None]; rgb = rgb * (1 - s) + f * s; A = np.maximum(A, m)
    A[A < 12] = 0; A[:, :5] = 0; A[:, -5:] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), A]).astype(np.uint8), "RGBA")


class Stones:
    def __init__(self, folder):
        self.d = folder; os.makedirs(folder, exist_ok=True); self.f = os.path.join(folder, "sizes.json"); self.s = json.load(open(self.f, encoding="utf-8")) if os.path.exists(self.f) else {}; self.q = {}

    def word(self, t, side, size=210, depth=46, stretch=100, weight=800, fam="AK"):
        """-> (file, width, height) at font size `size`; scale it on the page"""
        k = f"{t}|{side}|{size}|{depth}|{stretch}|{weight}|{fam}"; n = "st_" + hashlib.md5(k.encode()).hexdigest()[:10] + ".png"
        if k in self.s: return (n, *self.s[k])
        self.q[k] = (n, t, side, size, depth, stretch, weight, fam); return (n, round(len(t) * size * .55), round(size * 1.3))

    def draw(self):
        g = {}
        for k, v in self.q.items(): g.setdefault((v[3], len(v[1]) // 5), []).append((k, v))
        for (size, _), L in g.items():
            cw = round(size * 1.1 * max(len(v[1]) for _, v in L)) + 60; ch = round(size * 1.9)
            A = shoot([(v[1], f"font:{v[6]} {size}px/{ch}px {v[7]};font-stretch:{v[5]}%;padding-left:30px", cw, ch) for _, v in L], 1)
            with ThreadPoolExecutor(4) as ex: ims = list(ex.map(lambda z: stone(z[1], z[0][1][4], z[0][1][2], seed=sum(map(ord, z[0][1][1])) % 97), zip(L, A)))
            for (k, v), im in zip(L, ims): im.save(os.path.join(self.d, v[0]), compress_level=3); self.s[k] = list(im.size)
        n = len(self.q); self.q = {}; json.dump(self.s, open(self.f, "w", encoding="utf-8"), ensure_ascii=False); return n


if __name__ == "__main__":
    import sys, time
    S = Stones(sys.argv[1]); T = [("ಯಾವೂರ್", "#7a2f14"), ("ಗುರು", "#7a2f14"), ("ನಿಂದು?", "#7a2f14"), ("ಬೆಂಗಳೂರು,", "#1746d1"), ("“ಸ್ವಲ್ಪ", "#1746d1"), ("adjust", "#1746d1"), ("ಮಾಡಿ”", "#1746d1"), ("ಮಾಡ್ಕೋಬ್ಯಾಡ,", "#1f8a3b"), ("ಕರ್ಗ್ತೇವೆ", "#e0a800"), ("ಚಿತ್ರದುರ್ಗ!", "#d4202a"), ("ಅಡ್ಗಿಮನ್ಯಾಗ", "#d77f1e"), ("KA", "#0f6d4d"), ("sixty", "#d4202a")]
    for t in T: S.word(*t)
    a = time.time(); print(S.draw(), round(time.time() - a, 1), "s"); W = Image.new("RGB", (1900, 1300), "#c8603a"); x = y = 10
    for t in T:
        n, w, h = S.word(*t); i = Image.open(os.path.join(S.d, n)); i = i.resize((w * 7 // 10, h * 7 // 10), Image.LANCZOS)
        if x + i.width > 1890: x = 10; y += 240
        W.paste(i, (x, y), i); x += i.width + 10
    W.crop((0, 0, 1900, y + 260)).save(sys.argv[2])
