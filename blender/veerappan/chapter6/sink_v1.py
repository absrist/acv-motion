"""sink_v1.py (PC, 2 Jan 2027): the film's last picture, Ending S13. After the last words the shrine sinks into the dark, only the lamp and its glow are left, then the picture fades out (approved by the user on 30 Dec 2026).
  python -I sink_v1.py <folder with f_0001.png ...> <out folder> [pictures=552]
Works on the finished pictures of ENDING_S13_temple-flowers-evening_v3 (16 bit), so nothing is rendered again when the voice changes. A preview folder with gaps works too: the newest picture counts.
env, picture numbers of the clip: SINK 352-470 (starts after the last word) | OUTF 482-520 (fade out) | LAMP .506,.612 (where the flame stands, share of width and height) | SIZE .066 (radius of the glow, share of the width)"""
import sys, os, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 552; E = os.environ.get; two = lambda k, d: tuple(map(int, E(k, d).split("-"))); s0, s1 = two("SINK", "352-470"); o0, o1 = two("OUTF", "482-520"); lx, ly = map(float, E("LAMP", ".506,.612").split(",")); SZ = float(E("SIZE", ".066")); os.makedirs(out, exist_ok=True)
F = sorted((int(m[1]), f) for f in os.listdir(src) if (m := re.match(r"f_(\d+)\.png$", f))); assert F; ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def one(n):
    i = cv2.imread(os.path.join(src, [f for q, f in F if q <= n][-1]), cv2.IMREAD_UNCHANGED)[:, :, :3]; x = i.astype(np.float32) / (65535 if i.dtype == np.uint16 else 255); h, w = x.shape[:2]; u = float(ss((n - s0) / (s1 - s0)))
    if u > 0:
        yy, xx = np.mgrid[:h, :w].astype(np.float32); d = np.hypot(xx - lx * w, yy - ly * h) / w; g = cv2.GaussianBlur(x, (0, 0), w / 420); warm = np.clip((g[:, :, 2] - g[:, :, 0]) / np.maximum(g[:, :, 2], .02) * 2.2 - .55, 0, 1)
        m = np.maximum(ss((.020 - d) / .010), ss((SZ - d) / (SZ * .55)) * warm)[:, :, None]; f = (1 - u) ** 1.2; x = np.maximum(x, 0) ** 2.2 * (f + (1 - f) * m); x = x ** (1 / 2.2)
    x = x * (1 - float(ss((n - o0) / (o1 - o0)))); cv2.imwrite(os.path.join(out, f"f_{n:04d}.png"), (x * 65535 + .5).astype(np.uint16)); return n
with ThreadPoolExecutor(int(E("JOBS", "6"))) as ex: r = list(ex.map(one, range(1, N + 1)))
print("SINK", len(r), "pictures ->", out)
