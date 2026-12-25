"""Lays small re-rendered boxes (a man's head) over finished frames, with a soft edge (PC, 26 Dec 2026). For the night walk: the mirror copy turned the lower half of Rajkumar's hair gold (see mirror_twin in people3d.py).
    python -I head_box_patch_v1.py <raw frames f_####.png> <boxes folder: raj_####.png + boxes.json> <out folder> [first last]
Boxes are full-size pictures with only the box in them; boxes.json = {"1": [min x, max x, min y, max y], ...}, 0 to 1, y from below, as Blender's border. The old frames stay as they are."""
import sys, os, json
import numpy as np, cv2
SRC, BOX, OUT = sys.argv[1:4]; a, b = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (1, 432); os.makedirs(OUT, exist_ok=True); J = json.load(open(os.path.join(BOX, "boxes.json"))); worst = 0
rd = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED)
for n in range(a, b + 1):
    f, p = rd(os.path.join(SRC, "f_%04d.png" % n)), rd(os.path.join(BOX, "raj_%04d.png" % n)); assert f.dtype == p.dtype == np.uint16 and f.shape[:2] == p.shape[:2], (n, f.dtype, p.dtype, f.shape, p.shape)
    h, w = f.shape[:2]; x0, x1, y0, y1 = J[str(n)]; X0, X1, Y0, Y1 = int(np.ceil(x0 * w)) + 2, int(x1 * w) - 2, int(np.ceil((1 - y1) * h)) + 2, int((1 - y0) * h) - 2; fw = max(6, int((X1 - X0) * .10))      # 2 px in from the box's edge, then a soft edge
    yy, xx = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(xx - X0, X1 - xx), np.minimum(yy - Y0, Y1 - yy)); m = np.clip(d / fw, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; o = f[..., :3] * (1 - m) + p[..., :3] * m
    ring = ((d >= 0) & (d < fw)); worst = max(worst, float(np.abs(f[..., :3].astype(float) - p[..., :3])[ring].mean() / 257)); g = f.copy(); g[..., :3] = np.clip(o + .5, 0, 65535).astype(np.uint16); ok, e = cv2.imencode(".png", g); e.tofile(os.path.join(OUT, "f_%04d.png" % n))
print("PATCHED", b - a + 1, "frames; largest difference at the soft edge %.2f of 255 (under 4 is fine)" % worst)
