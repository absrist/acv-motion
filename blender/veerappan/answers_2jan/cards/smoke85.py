"""Scene 85/86: the dim road after the shooting (the film's own picture "vandark") with drifting gun smoke, instead of black. smoke(t) gives the picture at second t.  PY -I smoke85.py <in.png> <out.png> <t>"""
import sys, numpy as np, cv2
def fbm(h, w, seed, base=3, octv=6, ax=1.0):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.0; s = 0
    for i in range(octv):
        n = base * 2 ** i; g = r.random((max(2, int(n * ax)) + 3, n + 3)).astype(np.float32); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); s += a; a *= .55
    return o / s
def smoke(im, t, k=1.0):
    H, W = im.shape[:2]; x = im.astype(np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); out = x.copy()
    for (sd, sp, base, amp, yc, yh, xc, xw, col) in ((3, 26, 2, .62, .50, .26, .47, .50, (.50, .53, .52)), (7, -17, 3, .50, .60, .20, .55, .46, (.46, .50, .50)), (12, 44, 2, .42, .72, .22, .40, .70, (.34, .40, .41))):
        n = fbm(H, W * 2, sd, base, 6, .55); warp = fbm(H, W * 2, sd + 50, 4, 3, .6) - .5; mx = (xx + sp * t + W * .3 + warp[:, :W] * 260) % (W * 2 - 2); my = np.clip(yy + warp[:, W:W * 2] * 150 - t * 5, 0, H - 1); q = cv2.remap(n, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR); q = np.clip((q - .47) * 3.6, 0, 1) ** 1.25
        m = np.exp(-((yy / H - yc) / yh) ** 2) * np.exp(-((xx / W - xc) / xw) ** 2); al = (q * m * amp * k)[..., None]; out = out * (1 - al) + np.float32(col)[::-1] * al * .74
    return np.clip(out * 255 + .5, 0, 255).astype(np.uint8)
if __name__ == "__main__": cv2.imwrite(sys.argv[2], smoke(cv2.imread(sys.argv[1]), float(sys.argv[3])))
