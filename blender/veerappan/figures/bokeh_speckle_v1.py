"""Take render speckles out of a warm, out-of-focus background (Mac, 26 Dec 2026; the tent shot CH02_S08).
    python bokeh_speckle_v1.py <raw frames> <out folder> [full until 150] [zero from 178] [only frames, 1,80,...]
Only warm pixels (red over blue) are smoothed, edge-preserving, so the grey video camera in front stays sharp. The strength fades out while the background comes into focus; frames after that are copied as they are. 16 bit stays 16 bit."""
import cv2, sys, os, shutil, numpy as np
from concurrent.futures import ThreadPoolExecutor
A, O = sys.argv[1:3]; F1 = int(sys.argv[3]) if len(sys.argv) > 3 else 150; F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 178; os.makedirs(O, exist_ok=True)
names = sorted(n for n in os.listdir(A) if n.startswith("f_") and n.endswith(".png"))
if len(sys.argv) > 5: names = [f"f_{int(x):04d}.png" for x in sys.argv[5].split(",")]
s = lambda q: q * q * (3 - 2 * q)
def one(n):
    f = int(n[2:6]); o = os.path.join(O, n); k = s(float(np.clip((F0 - f) / (F0 - F1), 0, 1)))
    if k <= 0: shutil.copyfile(os.path.join(A, n), o); return
    a = cv2.imread(os.path.join(A, n), -1)[..., :3].astype(np.float32) / 65535
    b = cv2.GaussianBlur(a, (0, 0), 5); warm = (b[..., 2] - b[..., 0]) / (b[..., 2] + .02); w = s(np.clip((warm - .10) / .20, 0, 1))
    g = np.sqrt(a); m = cv2.medianBlur(g, 5)
    for _ in range(3): m = cv2.bilateralFilter(m, 0, .085, 4)
    w = cv2.GaussianBlur(w, (0, 0), 3)[..., None] * k; c = a * (1 - w) + m * m * w
    cv2.imwrite(o, np.clip(c * 65535 + .5, 0, 65535).astype(np.uint16))
with ThreadPoolExecutor(4) as p: list(p.map(one, names))
print("DONE", len(names))
