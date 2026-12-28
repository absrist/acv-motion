"""Does the film leave a scene before its planned last moment? (PC, 29 Dec 2026: in version 8 the day never went out behind the last lamp, because the voice was faster than the plan)
  $PY -I checks/cut_off_end.py OUT.jpg [least seconds left=1] [least difference=9]      env MOD (default silent_test_v8)
For every clip: the last picture that is ever shown, beside the clip's own last picture. Big differences are printed and put on the sheet: left what the film ends on, right what nobody sees."""
import sys, os, importlib, json; sys.path.insert(0, os.getcwd())
import numpy as np, cv2
OUTF = os.path.abspath(sys.argv[1]); LEFT = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; DIF = float(sys.argv[3]) if len(sys.argv) > 3 else 9.
M = importlib.import_module(os.environ.get("MOD", "silent_test_v8")); T3 = getattr(M, "T3", None) or sys.modules["build_silent_test_v3"]; N = sys.modules["v3_pictures"]; B = sys.modules["build_silent_test_v1"]; import even_v1 as EV
for c, v in list(EV.PLACE.items()):      # a clip that isn't there yet: the old one stays
    f = str(N.MOV.get(T3.parse(v)[0], ['?'])[0])
    if f.endswith('.mp4') and not os.path.exists(f): print('not there yet:', v); del EV.PLACE[c]
def marks(n):      # when does a newspaper page get its orange marker?
    c = cv2.VideoCapture(T3.wc(n)); L = int(c.get(7)); o = []
    for i in range(0, L, 6): c.set(1, i); h = cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2HSV); o.append(float(((h[:, :, 0] > 8) & (h[:, :, 0] < 24) & (h[:, :, 1] > 95) & (h[:, :, 2] > 130)).mean() * 100))
    return [round((i + 1) / 4, 2) for i in range(len(o) - 1) if o[i + 1] - o[i] > .25]
for k in B.ORDER:
    pv = None; Y = {}
    for a, b, p, l, nr in EV.apply(T3, N, B, k, T3.segs(k)):
        m = T3.parse(p); q = T3.Mov(p, b - a, pv) if m else None; pv = q
        if m and m[0].startswith(("p_", "pg", "p4mv", "p47mv")): Y.setdefault(m[0], []).append((q.a, q.a + (b - a) * q.sp))
    for n, z in Y.items():
        no = [t for t in marks(n) if t > max(y for x, y in z) - .5]
        if no: print("THE MARKER of page %s in %s is never seen: it comes at %s s of its clip, shown are %s" % (n, k, no, [(round(x, 1), round(y, 1)) for x, y in z]))
U = {}
for k in B.ORDER:
    S = EV.apply(T3, N, B, k, T3.segs(k)); prev = None
    for a, b, p, l, nr in S:
        m = T3.parse(p)
        if not m: prev = None; continue
        q = T3.Mov(p, b - a, prev); prev = q; e = min(q.D, q.a + (b - a) * q.sp); u = U.setdefault(m[0], []); u.append((e, k, nr, B.start(k) + b, l, q.a, q.sp, q.D))
def pic(n, t): c = cv2.VideoCapture(T3.wc(n)); f = max(0, min(int(c.get(7)) - 1, int(t * 24))); c.set(1, f); ok, im = c.read(); c.release(); return cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA) if ok else np.zeros((360, 640, 3), np.uint8)
R = []
for n, u in sorted(U.items()):
    e, k, nr, t, l, a, sp, D = max(u)
    if D - e < LEFT or n in EV.OWN or n in ("C", "O"): continue
    A, Z = pic(n, e - .05), pic(n, D - .3); d = float(np.abs(cv2.GaussianBlur(A.astype(np.float32), (0, 0), 6) - cv2.GaussianBlur(Z.astype(np.float32), (0, 0), 6)).mean()); R.append((d, n, k, nr, t, D - e, l, A, Z, e, D))
R.sort(key=lambda r: -r[0]); sh = []; tc = lambda s: "%d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)
for d, n, k, nr, t, rest, l, A, Z, e, D in R:
    print("%5.1f  %-14s %-4s S%-4s cut at %s  shown to %.1f of %.1f s  | %s" % (d, n, k, nr, tc(t), e, D, l[:70]))
    if d >= DIF: x = np.hstack([A, Z]).copy(); cv2.putText(x, "%s %s S%s %s, %.1f s left" % (n, k, nr, tc(t), rest), (8, 24), 0, .7, (255, 255, 255), 2); sh.append(x)
if sh:
    while len(sh) % 2: sh.append(sh[0] * 0)
    cv2.imwrite(OUTF, np.vstack([np.hstack(sh[i:i + 2]) for i in range(0, len(sh), 2)]), [1, 88]); print("sheet", len(sh))
