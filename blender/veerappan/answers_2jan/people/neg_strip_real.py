"""the strip of negatives with a real photo in every frame (2 Jan 2027): the photo is only cropped, turned, toned and inverted (that's what a negative is); python -I neg_strip_real.py <photo> <out.png> [x0 y0 x1 y1]"""
import sys, cv2, numpy as np
src, out = sys.argv[1:3]; box = [float(v) for v in sys.argv[3:7]] or [0, 0, 1, .955]; rn = np.random.default_rng(6); a = cv2.imread(src, 0); h, w = a.shape; a = a[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]; print("own size", a.shape[1], "x", a.shape[0])
FW, FH, PW, n = 900, 600, 950, 6; W, HH = PW * n, 875; s = np.full((HH, W), 176.0, np.float32); h, w = a.shape; r = 600 / 900
if w / h > r: c = int(h * r); a = a[:, (w - c) // 2:(w - c) // 2 + c]
else: c = int(w / r); a = a[:c]
g = cv2.GaussianBlur(cv2.resize(a, (600, 900), interpolation=cv2.INTER_CUBIC), (0, 0), 1.2).astype(np.float32); lo, hi = np.percentile(g, (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1)
for i in range(n):
    e = (1.0, .86, 1.10, .93, 1.04, .80)[i]; d = (0, 7, -9, 4, -5, 10)[i]; f = np.clip(1 - g ** e, 0, 1); f = 26 + 206 * f ** 1.05; f = np.roll(np.rot90(f, 1), d, 1); s[137:137 + FH, 25 + PW * i:25 + PW * i + FW] = f
s = cv2.GaussianBlur(s, (0, 0), .8) + rn.normal(0, 4.5, s.shape); s = np.clip(s, 0, 236); m = np.zeros((HH, W), np.uint8)
for k in range(int(W / 118.75)):
    x0 = int(118.75 * k + 34)
    for yy in (42, HH - 112): cv2.rectangle(m, (x0 + 11, yy), (x0 + 38, yy + 70), 255, -1); cv2.rectangle(m, (x0, yy + 11), (x0 + 49, yy + 59), 255, -1); [cv2.circle(m, (cx, cy), 11, 255, -1) for cx in (x0 + 11, x0 + 38) for cy in (yy + 11, yy + 59)]
s = np.where(cv2.GaussianBlur(m, (0, 0), .7) > 127, 255, s); cv2.imwrite(out, s.astype(np.uint8))
