# how much 2 pictures differ: whole, blurred (what the eye sees), and per block
import sys, numpy as np, cv2
a, b = (cv2.imread(p, cv2.IMREAD_UNCHANGED)[:, :, :3].astype(np.float32) for p in sys.argv[1:3]); k = 257. if a.max() > 255 else 1.; a, b = a / k, b / k
d = np.abs(a - b); print("size", a.shape, "mean a %.2f b %.2f" % (a.mean(), b.mean()), "diff mean %.2f, 99%% %.1f, max %.0f" % (d.mean(), np.percentile(d, 99), d.max()))
g = lambda x: cv2.GaussianBlur(x, (0, 0), 6); e = np.abs(g(a) - g(b)).max(2); print("after a soft blur: mean %.2f, 99%% %.2f, max %.2f" % (e.mean(), np.percentile(e, 99), e.max()))
h, w = e.shape; q = [(round(float(e[y:y + 108, x:x + 192].mean()), 2), x, y) for y in range(0, h, 108) for x in range(0, w, 192)]; print("worst blocks", sorted(q)[::-1][:5])
if len(sys.argv) > 3: cv2.imwrite(sys.argv[3], np.vstack([np.hstack([a[200:740, 500:1460], b[200:740, 500:1460]])]).clip(0, 255).astype(np.uint8))
