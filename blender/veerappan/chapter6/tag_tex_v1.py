"""The face of an evidence tag (PC, 29 Dec 2026): old manila paper, 3 faint printed lines, 1 typed word. No number, no court, no name.
  <venv python> -I tag_tex_v1.py CASSETTE tag_cassette.png      92 x 46 mm at 26 px a mm; the hole's middle is 10 mm from the left edge"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W_, OUT = sys.argv[1], sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); K = 26; w, h = 92 * K, 46 * K; r = np.random.default_rng(12)
def noise(s, seed):      # soft noise with blobs of s pixels, 0..1
    g = np.random.default_rng(seed).random((max(2, h // s + 2), max(2, w // s + 2))).astype(np.float32); a = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)); return (a - a.min()) / (a.max() - a.min())
a = .55 * noise(300, 1) + .28 * noise(90, 2) + .17 * noise(24, 3); fib = np.asarray(Image.fromarray(np.clip(128 + 40 * r.normal(0, 1, (h, w)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3))).astype(np.float32); fib = (fib - fib.mean()) / fib.std(); v = .965 + .10 * (a - .5) + .010 * fib
im = Image.new("L", (w * 1, h * 1), 0); d = ImageDraw.Draw(im)      # long pale and dark fibres in the paper
for i in range(900): x, y, t, l = r.uniform(0, w), r.uniform(0, h), r.normal(0, .5), r.uniform(20, 90); d.line([(x, y), (x + l * np.cos(t), y + l * np.sin(t))], fill=int(r.uniform(60, 200)), width=1)
v = v - .030 * np.asarray(im.filter(ImageFilter.GaussianBlur(.8))) / 255.; y, x = np.mgrid[0:h, 0:w]; e = np.minimum.reduce([x, w - 1 - x, y, h - 1 - y]) / K; v = v - .10 * np.exp(-e / 1.1) * (.5 + noise(60, 5)) - .05 * np.exp(-e / 6)      # worn, darker edges
rgb = np.stack([v * 206, v * 190, v * 154], -1)
ink = Image.new("L", (w, h), 0); d = ImageDraw.Draw(ink); x0, x1 = int(20.5 * K), int(86 * K); rows = (14.2, 27.4, 37.4)
for q in rows: d.line([(x0, int(q * K)), (x1, int(q * K))], fill=150, width=5)
g = np.asarray(ink.filter(ImageFilter.GaussianBlur(1.1))) / 255. * (.55 + .45 * noise(40, 6)); rgb = rgb * (1 - .55 * g[..., None]) + np.array([96, 74, 58]) * .55 * g[..., None]
# the typed word: every letter a little higher or lower, darker or paler, as from an old machine
f = ImageFont.truetype(os.path.join(H, "..", "silent_test", "SpecialElite-Regular.ttf"), int(12.4 * K)); step = 7.35 * K; xm = (x0 + x1) / 2 - step * (len(W_) - 1) / 2; t = np.zeros((h, w), np.float32); q = np.random.default_rng(3)
for i, c in enumerate(W_):
    l = Image.new("L", (w, h), 0); ImageDraw.Draw(l).text((xm + i * step + q.normal(0, .10 * K), (rows[1] - .9) * K + q.normal(0, .16 * K)), c, font=f, fill=255, anchor="ms"); l = l.rotate(q.normal(0, .5), center=(xm + i * step, rows[1] * K), resample=Image.BICUBIC); t = np.maximum(t, np.asarray(l.filter(ImageFilter.GaussianBlur(1.5))) / 255. * q.uniform(.80, 1.0))
t = np.clip(t * (.74 + .42 * noise(9, 8)) * (.86 + .28 * noise(70, 9)), 0, 1); rgb = rgb * (1 - .93 * t[..., None]) + np.array([30, 27, 27]) * .93 * t[..., None]
Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(OUT); print(OUT, w, h)
