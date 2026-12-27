"""Is something sharp at every moment of a shot?   sharp_check_v1.py <folder with frames> [folder ...]    (needs PIL and numpy)
Prints the stretches where the sharpest thing of the picture falls under 45% of the shot's usual sharpness. Then LOOK at them: a focus pull, a leaf passing the lens or a star
in an empty sky is meant to be soft; a car that drives out of a fixed focus isn't (27 Dec 2026: the car shot of VI S57 was wholly blurred for 2 seconds, and no still showed it)."""
import sys, os, glob, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor


def one(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32).mean(2); a = np.log(a + 6)
    return float(np.percentile(abs(a[2:, 2:] + a[:-2, :-2] - 2 * a[1:-1, 1:-1]), 99.5))


with ThreadPoolExecutor(10) as ex:
    for d in sys.argv[1:]:
        F = sorted(glob.glob(d.rstrip("/\\") + "/*.png")); F = F[::max(1, len(F) // 40)]
        if len(F) < 4: print(d, "too few frames"); continue
        v = np.array(list(ex.map(one, F))); m = np.percentile(v, 80); low = [os.path.basename(f)[:-4] for f, x in zip(F, v) if x < .45 * m]
        print("%-28s best %.2f lowest %.2f%s" % (os.path.basename(d.rstrip("/\\")), m, v.min(), "   <-- soft at " + ", ".join(low) if low else "   ok"))
