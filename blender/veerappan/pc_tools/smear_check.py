"""finds single pictures in which one part of the picture is suddenly smeared (a figure jumps inside the open shutter). smear.py clip [clip ...]: one line per clip, then the worst pictures"""
import cv2, sys, numpy as np, os, threading, queue
W, H, T = 960, 540, 30
def run(p):
    c = cv2.VideoCapture(p); E = []
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32); l = np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), .8), cv2.CV_32F)); E.append(cv2.resize(l, (W // T, H // T), interpolation=cv2.INTER_AREA))
    E = np.array(E); n = len(E); out = []
    if n < 9: return p, n, []
    for k in range(2, n - 2):
        nb = np.minimum(E[k - 2] * .5 + E[k - 1] * .5, E[k + 1] * .5 + E[k + 2] * .5); m = nb > 1.2; drop = np.where(m, 1 - E[k] / np.maximum(nb, 1e-3), 0); q = (drop > .38); cnt = cv2.connectedComponentsWithStats(q.astype(np.uint8), connectivity=8)[2][1:, 4]; big = int(cnt.max()) if len(cnt) else 0
        if big >= 4: out.append((big, k))
    return p, n, sorted(out, reverse=True)
q = queue.Queue(); [q.put(p) for p in sys.argv[1:]]; res = []
def w():
    while True:
        try: p = q.get_nowait()
        except queue.Empty: return
        try: res.append(run(p))
        except Exception as e: res.append((p, 0, [("error", str(e))]))
th = [threading.Thread(target=w) for _ in range(8)]; [t.start() for t in th]; [t.join() for t in th]
for p, n, o in sorted(res): print("%-48s %4d pictures, smeared %3d: %s" % (os.path.basename(p)[:48], n, len(o), " ".join(f"{k}({b})" for b, k in sorted(o[:14], key=lambda z: z[1]))))
