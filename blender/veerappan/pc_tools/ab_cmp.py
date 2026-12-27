"""python cmp.py A.png B.png ... : how far B, C ... are from A (8 bit levels): mean, the largest difference after a soft blur (light that really changed), and the noise left (fine grain in smooth places)"""
import cv2, sys, numpy as np
def rd(p): q = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED)[:, :, :3].astype(np.float32); return q / 257 if q.max() > 255 else q
A = rd(sys.argv[1]); gr = lambda q: float(np.median(np.abs(q - cv2.GaussianBlur(q, (0, 0), 1.6))))
print("   A mean", round(float(A.mean()), 2), "grain", round(gr(A), 3))
for p in sys.argv[2:]:
    b = rd(p); d = b - A; sm = cv2.GaussianBlur(d, (0, 0), 12); mse = float((d ** 2).mean()); print("  ", p.replace("\\", "/").split("/")[-1], "mean diff", round(float(d.mean()), 3), "abs", round(float(np.abs(d).mean()), 3), "| soft max", round(float(np.abs(sm).max()), 2), "| PSNR", round(10 * np.log10(255 ** 2 / mse), 1) if mse else "same", "| grain", round(gr(b), 3))
