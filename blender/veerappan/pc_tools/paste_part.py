"""puts re-rendered small parts into finished 16-bit pictures with a soft edge of 8 pixels: paste.py <frames folder> <parts prefix> x0 y0 x1 y1 first last [go]    without "go": only checks and writes a before/after sheet. With go: the old picture is kept in <backup>"""
import cv2, numpy as np, sys, os, shutil
R, P = sys.argv[1:3]; x0, y0, x1, y1, a, b = map(int, sys.argv[3:9]); go = len(sys.argv) > 9 and sys.argv[9] == "go"; BK = os.path.dirname(P) + "/before"; os.makedirs(BK, exist_ok=True); w, h = x1 - x0, y1 - y0; E = 8; o = []; worst = []
m = np.ones((h, w), np.float32)
for k in range(E): v = (k + 1) / (E + 1); m[:, k] *= v; m[:, w - 1 - k] *= v; m[h - 1 - k, :] *= v      # the upper edge is the picture's edge: no soft edge there
if y0 > 0:
    for k in range(E): m[k, :] *= (k + 1) / (E + 1)
for f in range(a, b + 1):
    q = f"{R}/f_{f:04d}.png"; x = cv2.imread(q, -1); y = cv2.imread(f"{P}{f:04d}.png", -1); assert x.dtype == y.dtype == np.uint16 and y.shape[:2] == (h, w) and x.shape[2] == y.shape[2] == 4, (f, x.dtype, y.dtype, y.shape)
    z = x.copy(); c = x[y0:y1, x0:x1].astype(np.float32); d = y.astype(np.float32); z[y0:y1, x0:x1, :3] = np.clip(c * (1 - m[:, :, None]) + d * m[:, :, None] + .5, 0, 65535)[:, :, :3].astype(np.uint16)
    ring = np.abs(c - d)[:, :, :3].mean(2) / 257; e = np.zeros((h, w), bool); e[:, :10] = e[:, -10:] = e[-10:] = True; worst.append((round(float(ring[e].mean()), 2), f))
    if f in (a, a + 1, (a + b) // 2, b): o.append(np.hstack([np.clip(t[0:260, 480:900, :3].astype(np.float32) / 65535 * 2.6, 0, 1) for t in (x, z)]))
    if go:
        if not os.path.exists(f"{BK}/f_{f:04d}.png"): shutil.copyfile(q, f"{BK}/f_{f:04d}.png")
        cv2.imwrite(q + ".tmp.png", z, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(q + ".tmp.png", q)
cv2.imwrite(os.path.dirname(P) + "/pairs.jpg", (np.vstack(o) * 255).astype(np.uint8), [1, 90]); print("pictures", b - a + 1, "| difference at the patch's edge: middle %.2f, worst" % np.median([w_[0] for w_ in worst]), sorted(worst)[-3:], "| written" if go else "| only checked")
