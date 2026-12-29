"""a finished clip has another length than the preview the film was cut with: is it evenly slower/faster, or only cut at the end? Best matching picture for every 12th picture of the preview.
   even_or_cut.py <preview.mp4 (scratchpad v3/clips/CODE.mp4)> <finished clip.mp4>        about 15 s
   evenly slower -> put its code with the preview's pictures into EVEN in silent_test_v7.py; cut at the end -> nothing to do"""
import cv2, numpy as np, sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(2)
def small(x): return cv2.GaussianBlur(cv2.cvtColor(cv2.resize(x, (240, 135), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
def read(p, step):
    c = cv2.VideoCapture(p); A = []; k = 0
    while c.grab():
        if k % step == 0: A.append(small(c.retrieve()[1]))
        k += 1
    return np.stack(A), k
with ThreadPoolExecutor(2) as ex: (P, n), (A, m) = ex.map(lambda a: read(*a), [(sys.argv[1], 12), (sys.argv[2], 1)])
X, Y, D = [], [], []
for i, x in enumerate(P):
    d = np.abs(A[:, 6:-10, 6:-6] - x[6:-10, 6:-6]).mean((1, 2)); k = int(d.argmin())
    if d[k] < 8 and np.r_[d[:max(0, k - 40)], d[k + 40:], 99].min() > d[k] * 1.25: X.append(i * 12); Y.append(k); D.append(float(d[k]))
if len(X) < 6: print("not clear: only", len(X), "of", len(P), "places found; look at the pictures"); sys.exit()
r, b = np.polyfit(X, Y, 1); off = np.abs(np.array(Y) - (r * np.array(X) + b)); print(f"preview {n} pictures, finished {m}; clear places {len(X)} of {len(P)}; the finished clip runs {r:.3f} pictures for each picture of the preview, start at {b:.0f}; off by at most {off.max():.0f} pictures, middle {np.median(off):.1f}")
print("-> CUT at the end, same pace: nothing to do" if abs(r - 1) < .02 and abs(b) < 6 else f"-> EVENLY {'slower' if r > 1 else 'faster'} (lengths say {m / n:.3f}): EVEN[code] = {n}" if off.max() < 9 and abs(r - m / n) < .03 else "-> NOT even: needs its own table of times")
