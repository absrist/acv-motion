"""Take 1 small dark spot out of a warm cloth on finished frames (PC, 26 Dec 2026). The gold dhoti model has a dark spot of about 5 pixels near the hem, left of the middle; it swings with the step.
    python cloth_speck_v1.py <frames folder> <out folder> <track> <period> <phases> [last frame]
track = frame:x:y of the hem's middle, e.g. 1:1153:800,192:1116:728,384:1060:692 ; period = frames of a whole step ; phases = when the spot shows, counted from frame 1, and where, in pixels from the cloth's left edge, e.g. 0-5@3-17,13-19@20-37
Only the strongest small dark spot inside the cloth is filled with the cloth around it. Every other pixel stays as it is; frames without the spot are copied."""
import cv2, sys, os, shutil, numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); A, O, TR, PER, PH = sys.argv[1:6]; PER = float(PER); PH = [tuple(float(v) for v in q.replace("@", "-").split("-")) for q in PH.split(",")]; T = np.array([[float(v) for v in q.split(":")] for q in TR.split(",")]); N = int(sys.argv[6]) if len(sys.argv) > 6 else int(T[-1, 0]); os.makedirs(O, exist_ok=True)
def one(f):
    n = f"f_{f:04d}.png"; src, dst = os.path.join(A, n), os.path.join(O, n); p = (f - 1) % PER
    hit = [q for q in PH if q[0] <= p <= q[1]]
    if not hit: shutil.copyfile(src, dst); return f, 0, 0, 0
    a = cv2.imread(src, -1); al = a[..., 3:]; a = a[..., :3]; x, y = int(np.interp(f, T[:, 0], T[:, 1])), int(np.interp(f, T[:, 0], T[:, 2])); y0, y1, x0, x1 = y - 110, y + 50, x - 95, x + 95
    c = a[y0:y1, x0:x1].astype(np.float32); s = 257. if a.dtype == np.uint16 else 1.; R, B = c[..., 2] / s, c[..., 0] / s; ref = np.percentile(R[:60], 80); cloth = ((R > .42 * ref) & (R - B > .17 * ref)).astype(np.uint8)
    n1, l1, s1, _ = cv2.connectedComponentsWithStats(cloth, connectivity=4); q = max([i for i in range(1, n1) if s1[i][1] <= 2], key=lambda i: s1[i][4]); d = (l1 == q).astype(np.uint8); E = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    full = cv2.morphologyEx(cv2.copyMakeBorder(d, 12, 12, 12, 12, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, E(11))[12:-12, 12:-12]; ys, xs = np.where(d[60:] > 0); ys = ys + 60; L, W0, bot = xs.min(), xs.max() - xs.min(), ys.max()
    g = lambda q, r=3.5: cv2.GaussianBlur(q, (0, 0), r); lit = ((R > .6 * ref) & (d == 1)).astype(np.float32); loc = g(R * d, 6) / np.maximum(g(d.astype(np.float32), 6), 1e-3); dark = np.clip(1 - R / np.maximum(loc, 1), 0, 1) * full
    k, l, st, ce = cv2.connectedComponentsWithStats((dark > .2).astype(np.uint8), connectivity=8); best = None
    for i in range(1, k):
        X, Y, W, H, S = st[i]
        if not (2 <= S <= 80 and W <= 11 and H <= 12 and Y > bot - 45 and hit[0][2] <= ce[i][0] - L <= hit[0][3]): continue
        v = dark[l == i].max(); ring = (cv2.dilate((l == i).astype(np.uint8), np.ones((7, 7), np.uint8)) - cv2.dilate((l == i).astype(np.uint8), np.ones((3, 3), np.uint8))) == 1
        cov = d[ring].mean(); score = v * cov ** 2      # cloth on all sides counts more than a notch in the hem
        if v > .24 and cov > .42 and (best is None or score > best[0]): best = (score, i)
    if best is None: shutil.copyfile(src, dst); return f, 0, 0, 0
    hole = (l == best[1]).astype(np.uint8); big = cv2.dilate(hole, np.ones((5, 5), np.uint8)); ok = ((d == 1) & (big == 0)).astype(np.float32); w = g(ok, 2.5); fill = g(c * ok[..., None], 2.5) / np.maximum(w, 1e-4)[..., None]
    m = np.maximum(cv2.GaussianBlur(big.astype(np.float32), (0, 0), .8) * full, cv2.dilate(hole, np.ones((3, 3), np.uint8)) * full)[..., None]
    a = a.copy(); a[y0:y1, x0:x1] = np.clip(c * (1 - m) + fill * m + .5, 0, 65535 if s > 1 else 255).astype(a.dtype); cv2.imwrite(dst, np.dstack([a, al]) if al.shape[2] else a); cx, cy = ce[best[1]]; return f, int(hole.sum()), int(cx) - L, int(cy) + y0
r = list(ThreadPoolExecutor(8).map(one, range(1, N + 1))); q = [v for v in r if v[1]]; print("filled in", len(q), "of", N, "frames, largest", max([v[1] for v in q], default=0), "pixels"); print("frame:from the left edge,y", " ".join(f"{f}:{x},{y}" for f, _, x, y in q))
