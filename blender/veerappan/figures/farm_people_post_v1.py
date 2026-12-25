"""INTRO_S04b after Blender: the 2 tones, rain, grain and halos of the farm shots (motion/_kit/acv_twotone.py), a very slow push, and the red man stays deep red (the 2-tone step only knows orange and teal).
    python -I farm_people_post_v1.py <in folder with f_####.png | 1 png> <out folder | png> [--zoom 1.0 1.06] [--focus .44 .52] [--rain 1.0] [--first 1] [--last 384]"""
import sys, os, glob, argparse
import numpy as np, cv2
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit")); import acv_twotone as TT
def ease(t): return t * t * (3 - 2 * t)
def crop(im, z, fx, fy): h, w = im.shape[:2]; cw, ch = w / z, h / z; x0, y0 = (w - cw) * fx, (h - ch) * fy; return cv2.warpAffine(im, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def job(j):
    src, dst, t, seed, a = j; im = np.clip(crop(TT.load(src)[..., :3].astype(np.float32), a.zoom[0] + (a.zoom[1] - a.zoom[0]) * ease(t), *a.focus), 0, 1); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    m = np.clip((r / (g + .02) - 1.95) / .8, 0, 1) * np.clip((r - .05) / .08, 0, 1) * np.clip((r / (b + .02) - 2.2) / .8, 0, 1); m = cv2.GaussianBlur(m, (0, 0), im.shape[1] / 1920 * .9)[..., None]; y = (.62 * r + .30 * g + .08 * b)[..., None]
    out = TT.grade(im, np.zeros(im.shape[:2], np.float32), a.rain, seed); red = np.clip(y * np.array([1.36, .17, .125], np.float32) + np.array([.030, .020, .020], np.float32), 0, 1) * (.92 + .08 * (out.mean(-1, keepdims=True) / (y + .05)).clip(0, 2)); TT.save(dst, out * (1 - m) + red * m); return 1
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("src"); p.add_argument("dst"); p.add_argument("--zoom", type=float, nargs=2, default=(1.0, 1.06)); p.add_argument("--focus", type=float, nargs=2, default=(.44, .52)); p.add_argument("--rain", type=float, default=1.0); p.add_argument("--first", type=int, default=1); p.add_argument("--last", type=int, default=384); p.add_argument("--workers", type=int, default=8); a = p.parse_args()
    if a.src.endswith(".png"): job((a.src, a.dst, 0, 1, a)); sys.exit()
    os.makedirs(a.dst, exist_ok=True); fs = sorted(glob.glob(os.path.join(a.src, "f_*.png"))); J = []
    for f in fs: n = int(os.path.basename(f)[2:6]); J.append((f, os.path.join(a.dst, os.path.basename(f)), (n - a.first) / max(a.last - a.first, 1), n, a))
    with Pool(a.workers) as P: print(sum(P.imap_unordered(job, J)), "frames")
