import cv2, numpy as np, sys, os
from concurrent.futures import ThreadPoolExecutor
d = sys.argv[1]; fs = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
def rd(f):
    x = cv2.imread(os.path.join(d, f), cv2.IMREAD_UNCHANGED)
    if x is None: return f, None
    x = x[:, :, :3].astype(np.float32); x = x / 257 if x.max() > 255 else x
    return f, cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(6) as ex: A = list(ex.map(rd, fs))
print(len(A), "pictures, unreadable:", [f for f, x in A if x is None]); X = [x for f, x in A if x is not None]; D = np.array([np.abs(a - b).mean() for a, b in zip(X, X[1:])]); M = np.array([x.mean() for x in X]); md = np.median(D)
print("change median %.3f max %.3f at %d | brightness %.1f to %.1f, biggest step %.3f at %d" % (md, D.max(), D.argmax() + 1, M.min(), M.max(), np.abs(np.diff(M)).max(), np.abs(np.diff(M)).argmax() + 1))
R = np.array([D[i] / np.median(D[max(0, i - 6):i + 7]) for i in range(len(D))]); o = np.argsort(-R)[:8]; print("biggest against its neighbours:", [(int(i) + 1, round(float(R[i]), 2)) for i in o])
