"""160 against 96 and 64 samples (PC, 24 Dec 23:20, point 6a): 24 frames in a row from 3 scenes. The 160 ones are the real clips' frames, 96 and 64 are rendered by samples_test.sh.
Per part of the picture (dark, fine texture like leaves, smooth like mist and walls): flicker = how far a frame is from the middle of its 2 neighbours (levels of 255; the camera's own move is the same in all 3, so only the difference between the columns counts), and blotches = the same after a 6 px blur (what the eye sees as crawling).
  python -I samples_test.py <out folder> name=folder160,folder96,folder64,first ..."""
import sys, os, numpy as np, cv2
O = sys.argv[1]; os.makedirs(O, exist_ok=True); L = ["| Scene | Samples | Seconds a frame | Flicker: dark | texture | smooth | Blotches: dark | texture | smooth | Difference to 160 (mean, worst 0.1 %) |", "|---|---|---|---|---|---|---|---|---|---|"]
for a in sys.argv[2:]:
    n, r = a.split("="); *dirs, f0 = r.split(","); f0 = int(f0); fs = range(f0, f0 + 24); g = lambda d, f: cv2.cvtColor(cv2.imread(f"{d}/f_{f:04d}.png"), cv2.COLOR_BGR2GRAY).astype(np.float32); ref = g(dirs[0], f0 + 12)
    tex = cv2.GaussianBlur(np.abs(ref - cv2.GaussianBlur(ref, (0, 0), 3)), (0, 0), 12); M = dict(dark=ref < np.percentile(ref, 25), texture=tex > np.percentile(tex, 80), smooth=tex < np.percentile(tex, 30)); crops = []
    y, x = np.unravel_index(cv2.GaussianBlur((tex > np.percentile(tex, 80)).astype(np.float32), (0, 0), 60).argmax(), tex.shape); y, x = np.clip(y - 180, 0, 720), np.clip(x - 320, 0, 1280)
    dk = cv2.GaussianBlur(M["dark"].astype(np.float32), (0, 0), 60); y2, x2 = np.unravel_index(dk.argmax(), dk.shape); y2, x2 = np.clip(y2 - 180, 0, 720), np.clip(x2 - 320, 0, 1280)
    for d, s in zip(dirs, (160, 96, 64)):
        im = [g(d, f) for f in fs]; t = [os.path.getmtime(f"{d}/f_{f:04d}.png") for f in fs]; dt = np.median(np.diff(t)); D = [im[i] - (im[i - 1] + im[i + 1]) / 2 for i in range(1, 23)]; B = [cv2.GaussianBlur(q, (0, 0), 6) for q in D]
        fl = [np.mean([np.abs(q[m]).mean() for q in D]) for m in M.values()]; bl = [np.mean([np.abs(q[m]).mean() for q in B]) for m in M.values()]; e = np.abs(im[12] - ref)
        L.append(f"| {n} | {s} | {dt:.1f} | " + " | ".join(f"{v:.3f}" for v in fl + bl) + f" | {e.mean():.2f}, {np.percentile(e, 99.9):.0f} |"); c = cv2.imread(f"{d}/f_{f0 + 12:04d}.png"); q = np.vstack([c[y:y + 360, x:x + 640], np.clip(c[y2:y2 + 360, x2:x2 + 640].astype(np.float32) * 2.2, 0, 255).astype(np.uint8)]); cv2.putText(q, str(s), (14, 40), 0, 1.1, (255, 255, 255), 2); crops.append(q)
    cv2.imwrite(f"{O}/samples_{n}_160-96-64.png", np.hstack(crops))
open(f"{O}/samples test.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
