"""Sets the pieces of patch_people_v1.py into the finished 16-bit pictures, soft at the edge (28 px).      (ComfyUI's Python)
  python patch_people_paste_v1.py <folder of the finished pictures> <folder with the pieces> <new folder> [first last]      prints how well the edges fit: a big number means the pieces don't belong to these pictures"""
import sys, os, glob, re, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
A, P, O = (q.rstrip("/") for q in sys.argv[1:4]); os.makedirs(O, exist_ok=True); a, b = (int(q) for q in sys.argv[4:6]) if len(sys.argv) > 5 else (1, 99999); S = 28
pc = {int(re.search(r"p_(\d+)_", os.path.basename(q))[1]): q.replace("\\", "/") for q in glob.glob(P + "/p_*.png") if not q.endswith(".tmp.png")}
def one(f):
    i = int(re.search(r"(\d+)\.png$", f)[1])
    if not a <= i <= b: return None
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED); assert im.dtype == np.uint16, f   # the see-through channel stays, or the clip has 2 kinds of pictures
    if i not in pc: cv2.imwrite(f"{O}/f_{i:04d}.png", im); return i, None, None
    x0, y0, x1, y1 = map(int, re.search(r"p_\d+_(\d+)_(\d+)_(\d+)_(\d+)\.png", pc[i]).groups()); q = cv2.imread(pc[i], cv2.IMREAD_UNCHANGED)[:, :, :3]; assert q.shape[:2] == (y1 - y0, x1 - x0) and q.dtype == np.uint16, (pc[i], q.shape)
    h, w = q.shape[:2]; X, Y = np.arange(w) + .5, np.arange(h) + .5; dx = np.minimum(X if x0 > 0 else 1e6, w - X if x1 < 1920 else 1e6); dy = np.minimum(Y if y0 > 0 else 1e6, h - Y if y1 < 1080 else 1e6); m = np.clip(np.minimum(dx[None, :], dy[:, None]) / S, 0, 1); m = (m * m * (3 - 2 * m))[:, :, None]
    old = im[y0:y1, x0:x1, :3].astype(np.float64); ring = (m[:, :, 0] < 1); e = np.abs(old - q).max(2)[ring] / 257; im[y0:y1, x0:x1, :3] = np.round(old + (q - old) * m).astype(np.uint16); cv2.imwrite(f"{O}/f_{i:04d}.png", im); return i, float(e.mean()) if e.size else 0, float(np.percentile(e, 99)) if e.size else 0
F = sorted(glob.glob(A + "/f_*.png"))
with ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(one, F) if r]
g = [r for r in R if r[1] is not None]; print("pictures", len(R), "with a piece", len(g), "| edge: average difference %.2f, 99%% under %.2f, worst picture %s" % (np.mean([r[1] for r in g]), np.max([r[2] for r in g]), max(g, key=lambda r: r[2])[0]) if g else "NO PIECES")
