"""A strip of deep red paper with really torn edges (2026-12-24, user: "that extra taped paper in that red", edges "more naturally torn like paper").
Opaque on purpose: the sheet's own creases are baked in, so it looks a little see-through but no text can ever show.
make(out_png, paper_jpg, w, h, crop) : w x h = the strip in page pixels, drawn at 2x with a 12 px margin all round; crop = (x, y, page_w, page_h) on the sheet."""
import numpy as np
from PIL import Image, ImageFilter
RED, FIBRE, M, K = (112, 31, 27), (222, 199, 184), 12, 2


def _noise(n, step, rng):
    k = int(n / step) + 4; p = rng.normal(size=k); x = np.arange(n) / step; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return p[i] * (1 - f) + p[i + 1] * f


def _edge(n, rng, slow=2.6):
    """how far the tear wanders, in page px"""
    return slow * _noise(n, 300, rng) + 1.5 * _noise(n, 70, rng) + .8 * _noise(n, 20, rng) + .42 * _noise(n, 7, rng) + .22 * _noise(n, 2.5, rng)


def make(out, paper, w=985, h=122, crop=(96, 760, 1180, 1500), seed=24):
    rng = np.random.default_rng(seed); W, H = (w + 2 * M) * K, (h + 2 * M) * K
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); y = y / K - M; x = x / K - M                       # page px, 0,0 = the strip's corner
    t, b = np.clip(_edge(W, rng), -7, 8), np.clip(_edge(W, rng), -8, 7); l, r = np.clip(_edge(H, rng, 1.2), -4, 5), np.clip(_edge(H, rng, 1.2), -5, 4)
    d_out = np.minimum.reduce([y - t[None], (h + b[None]) - y, x - l[:, None], (w + r[:, None]) - x])   # distance inside the torn outline
    fr = lambda n, a: np.clip(a * (.55 + .8 * _noise(n, 46, rng) + .35 * _noise(n, 9, rng)), .25, 6.2)      # the pale fringe: wide in places, nearly gone in others
    ft, fb, fl, fr_ = fr(W, 2.7), fr(W, 3.3), fr(H, 1.6), fr(H, 1.9)
    d_in = np.minimum.reduce([y - t[None] - ft[None], (h + b[None]) - fb[None] - y, x - l[:, None] - fl[:, None], (w + r[:, None]) - fr_[:, None] - x])
    fib = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32); fib = (fib - fib.mean()) / fib.std()
    a_out = np.clip((d_out + .30 * fib) * K * .8 + .5, 0, 1); a_in = np.clip((d_in + .55 * fib) * K * .55 + .5, 0, 1)
    pg = Image.open(paper).convert("L"); sx, sy = pg.width / crop[2], pg.height / crop[3]
    g = pg.crop((int((crop[0] - M) * sx), int((crop[1] - M) * sy), int((crop[0] + w + M) * sx), int((crop[1] + h + M) * sy))).resize((W, H), Image.LANCZOS)
    g = np.asarray(g, np.float32); low = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(120)), np.float32)
    sh = 1 + 2.3 * (g - low) / np.maximum(low, 1)                                                       # the creases of the sheet underneath
    own = np.asarray(Image.open(paper).convert("L").resize((W, int(W * 1.27))).crop((0, 300, W, 300 + H)), np.float32); own = 1 + .9 * (own - own.mean()) / own.mean()
    sh = np.clip(sh * own * (1 + .018 * fib), .62, 1.38)[..., None]
    face = np.array(RED, np.float32) * sh; edge = np.array(FIBRE, np.float32) * np.clip(1 + .035 * fib, .85, 1.1)[..., None]
    lift = np.clip(1 - d_in / 5, 0, 1)[..., None] * .10; face = face * (1 + lift)                      # the face catches a little light at the tear
    rgb = edge * (1 - a_in[..., None]) + face * a_in[..., None]
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a_out * 255]).astype(np.uint8), "RGBA").save(out)


if __name__ == "__main__":
    import sys; make(sys.argv[1], sys.argv[2])
