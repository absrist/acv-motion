"""Which lakes of a map piece hold water today? Google decides: counts Google's water colour inside each lake outline.
  blender -b --factory-startup --python google_water.py -- <piece, e.g. city_lakes> <out.json> <capture.png:lat:lon:zoom:css width> [more captures, the closest zoom first]
Writes the numbers of the lakes that are dry on Google (under 12 % water). A lake outside every capture, or too small to tell, stays water."""
import bpy, json, math, os, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stages", "lpcity", A[0] + ".npz")); M = json.loads(str(D["meta"])); g = M["grid"]; at = np.array(M["at_m"]); o = np.r_[0, np.cumsum(D["lake_n"])]
LK = [D["lake_pts"][a:b].astype(float) + at for a, b in zip(o[:-1], o[1:])]; wet = {}
def inside(x, y, p):
    r = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
for cap in A[2:]:
    f_, la0, lo0, z, css = cap.split(":"); la0, lo0, z, css = float(la0), float(lo0), int(z), float(css); im = bpy.data.images.load(os.path.abspath(f_)); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4); k = W / css; n = 256 * 2 ** z
    water = (a[..., 2] > .88) & (a[..., 0] > .45) & (a[..., 0] < .68) & (a[..., 1] > .78) & (a[..., 1] < .93); Y = lambda l: (.5 - np.log((1 + np.sin(np.radians(l))) / (1 - np.sin(np.radians(l)))) / (4 * math.pi)) * n
    for i, q in enumerate(LK):
        if i in wet: continue
        x = W / 2 + (q[:, 0] / g["mx"] + g["clon"] - lo0) / 360 * n * k; y = H / 2 - (Y(q[:, 1] / g["my"] + g["clat"]) - Y(la0)) * k
        if x.min() < 2 or y.min() < 2 or x.max() > W - 2 or y.max() > H - 2: continue
        X, Yy = np.meshgrid(np.arange(int(x.min()), int(x.max()) + 1) + .5, np.arange(int(y.min()), int(y.max()) + 1) + .5); m = inside(X, Yy, np.c_[x, y])
        if m.sum() < 60: continue
        wet[i] = float(water[int(y.min()):int(y.max()) + 1, int(x.min()):int(x.max()) + 1][m].mean())
dry = sorted(i for i, v in wet.items() if v < .12); json.dump(dry, open(A[1], "w")); print("GWATER lakes", len(LK), "seen on Google", len(wet), "dry", len(dry))
for i in sorted(wet, key=lambda i: -np.ptp(LK[i], 0).prod())[:14]: c = LK[i].mean(0); print("GWATER", i, (round(c[1] / g["my"] + g["clat"], 4), round(c[0] / g["mx"] + g["clon"], 4)), "size", np.ptp(LK[i], 0).round().tolist(), "water", round(wet[i], 2))
