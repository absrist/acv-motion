"""Lay a re-rendered band (rows 400 to 1010) over finished raw frames, with soft edges and a slow start (PC, 26 Dec 2026; the night walk's mist steps).
    python mist_band_patch_v1.py <raw frames folder> <band frames folder> <out folder> [first 151] [ramp in frames 60] [last 432]
Frames before <first> are copied as they are. 16 bit stays 16 bit. Prints the largest difference inside the soft edges (blurred, of 255): under 4 is fine."""
import cv2, sys, os, shutil, numpy as np
A, B, O = sys.argv[1:4]; F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 151; RAMP = int(sys.argv[5]) if len(sys.argv) > 5 else 60; F1 = int(sys.argv[6]) if len(sys.argv) > 6 else 432; os.makedirs(O, exist_ok=True)
Y0, Y1, E = 400, 1010, 36; y = np.arange(1080, dtype=np.float32); s = lambda q: q * q * (3 - 2 * q); W = s(np.clip((y - Y0 - 2) / E, 0, 1)) * s(np.clip((Y1 - 2 - y) / E, 0, 1)); worst = (0, 0)
for f in range(1, F1 + 1):
    n = f"f_{f:04d}.png"; o = os.path.join(O, n)
    if not os.path.exists(os.path.join(A, n)): continue
    if f < F0: shutil.copyfile(os.path.join(A, n), o); continue
    a = cv2.imread(os.path.join(A, n), -1)[..., :3]; b = cv2.imread(os.path.join(B, n), -1)[..., :3]; assert a.shape == b.shape and a.dtype == b.dtype, (n, a.shape, a.dtype, b.shape, b.dtype)
    k = s(min(1., (f - F0 + 1) / RAMP)) if RAMP else 1.; w = (W * k)[:, None, None]; m = 65535 if a.dtype == np.uint16 else 255; c = a * (1 - w) + b.astype(np.float32) * w; cv2.imwrite(o, np.clip(c + .5, 0, m).astype(a.dtype))
    d = np.abs(cv2.GaussianBlur((b.astype(np.float32) - a) * (255 / m), (0, 0), 6)).max(2); e = max(float(d[Y0 + 12:Y0 + E].max()), float(d[Y1 - E:Y1 - 12].max())); worst = max(worst, (e, f))
print("DONE to", F1, "largest edge difference %.2f at frame %d" % worst)
