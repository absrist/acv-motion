"""Pictures for rooms11_v1.py (PIL): the board of an eye test (E's that point 4 ways), the small screen of an old mobile phone.
  python rooms11_tex_v1.py      -> tex/e_board.png, tex/mobile_lcd.png"""
import os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); rn = np.random.default_rng(3)
# 1. the board: 1 px = .5 mm (520 x 780 mm). An E is 5 x 5 parts: 3 bars and a back
W, H = 1040, 1560; im = Image.new("L", (W * 2, H * 2), 236); d = ImageDraw.Draw(im)
def E(cx, cy, s, way):
    k = s / 5; r = [(0, 0, 1, 5), (1, 0, 5, 1), (1, 2, 5, 3), (1, 4, 5, 5)]      # opens to the right
    for x0, y0, x1, y1 in r:
        c = [(x0, y0), (x1, y1)]
        for _ in range(way): c = [(5 - y, x) for x, y in c]
        xs, ys = sorted(q[0] for q in c), sorted(q[1] for q in c); d.rectangle([2 * (cx - s / 2 + xs[0] * k), 2 * (cy - s / 2 + ys[0] * k), 2 * (cx - s / 2 + xs[1] * k), 2 * (cy - s / 2 + ys[1] * k)], fill=16)
for s, y, ways in ((300, 230, (0,)), (176, 545, (3, 1)), (126, 768, (2, 0, 1)), (92, 948, (1, 3, 0, 2)), (66, 1092, (0, 2, 1, 3, 0)), (46, 1206, (3, 0, 2, 2, 1, 0)), (32, 1296, (1, 2, 0, 3, 1, 2, 3)), (22, 1370, (0, 3, 1, 1, 2, 0, 3, 2))):
    n = len(ways); gap = min(s * 2.05, (W - 150) / max(1, n)); [E(W / 2 + (i - (n - 1) / 2) * gap, y, s, w) for i, w in enumerate(ways)]
im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)); a = np.asarray(im, float); y, x = np.mgrid[0:H, 0:W]; a *= 1 - .20 * (((x / W - .5) * 1.6) ** 2 + ((y / H - .5) * 1.5) ** 2); a = np.clip(a + rn.normal(0, 1.4, a.shape), 0, 255); c = np.stack([a * .98, a, a * .955], -1); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(os.path.join(T, "e_board.png"))
# 2. the phone's screen: 84 x 60 big pixels; bars for signal and battery, a bell, CALL
w, h, k = 84, 60, 12; g = np.zeros((h, w), bool)
def box(x0, y0, x1, y1, v=True): g[y0:y1, x0:x1] = v
for i, n in enumerate((3, 5, 8, 11)): box(3, 50 - 10 * i - 6, 3 + n, 50 - 10 * i)
for i in range(4): box(84 - 3 - (3, 5, 8, 11)[i], 50 - 10 * i - 6, 81, 50 - 10 * i)
bell = ["......##......", ".....####.....", "....######....", "...########...", "...########...", "..##########..", "..##########..", "..##########..", "..##########..", ".############.", "##############", "..............", ".....####.....", "......##......"]
for j, r in enumerate(bell):
    for i, q in enumerate(r):
        if q == "#": g[11 + j, 35 + i] = True
for s in (-1, 1):
    for rr in (11, 15):
        for t in np.linspace(-.62, .62, 40): X = 42 + s * (rr * np.cos(t)); Y = 18 + rr * np.sin(t); g[int(round(Y)), int(round(X - .5))] = True
F = {"C": ["0111", "1000", "1000", "1000", "1000", "1000", "0111"], "A": ["0110", "1001", "1001", "1111", "1001", "1001", "1001"], "L": ["1000", "1000", "1000", "1000", "1000", "1000", "1111"]}; x = 28
for ch in "CALL":
    for j, r in enumerate(F[ch]):
        for i, q in enumerate(r):
            if q == "1": g[38 + j * 1, x + i] = True
    x += 7
im = np.where(g, .10, 1.0); big = np.kron(im, np.ones((k, k))); m = np.ones((h * k, w * k)); m[::k] *= .90; m[:, ::k] *= .90; big = 1 - (1 - big) * 1.0; big = big * m; yy, xx = np.mgrid[0:h * k, 0:w * k]; big *= 1 - .22 * (((xx / (w * k) - .5) * 1.7) ** 2 + ((yy / (h * k) - .5) * 1.7) ** 2); Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).save(os.path.join(T, "mobile_lcd.png")); print("ok")
