# the farm people shot again from its raw 16-bit pictures through the same 2-tone step (same options, same rain), but saved with 16 bits; every picture is compared with the approved 8-bit one
import sys, os, glob, argparse, importlib.util, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
cv2.setNumThreads(1); P = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures/farm_people_post_v1.py"; sp = importlib.util.spec_from_file_location("post", P); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sv = m.TT.save; m.TT.save = lambda p, rgb, bits=16: sv(p, rgb, 16)
R = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/INTRO_S04b_farm-people_v1_"; O = R + "post16"; os.makedirs(O, exist_ok=True); a = argparse.Namespace(zoom=(1.0, 1.06), focus=(.44, .52), rain=1.0); t0 = time.time()
def one(n):
    d = O + "/f_%04d.png" % n
    if not os.path.exists(d) or os.path.getsize(d) < 1e6: m.job((R + "frames/f_%04d.png" % n, d, (n - 1) / 383, n, a))
    x = cv2.imread(d, cv2.IMREAD_UNCHANGED); y = cv2.imread(R + "graded/f_%04d.png" % n); return n, x.dtype == np.uint16, float(np.abs(x[:, :, :3] / 257. - y).mean()), float(np.abs(x[:, :, :3] / 257. - y).max())
with ThreadPoolExecutor(8) as ex: Z = list(ex.map(one, range(1, 385)))
print("pictures", len(Z), "all 16 bit", all(z[1] for z in Z), "| difference to the approved ones: middle %.2f, worst %s" % (np.median([z[2] for z in Z]), [(z[0], round(z[2], 2), round(z[3], 1)) for z in sorted(Z, key=lambda z: -z[2])[:4]]), "| %.0f s" % (time.time() - t0))
