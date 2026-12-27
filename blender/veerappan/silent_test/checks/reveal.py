"""reveal.py OUT.jpg [min seconds over] : scenes whose clip is longer than the film shows: start, middle of the seen part, LAST SEEN picture, halfway to the end, real end; with the words over them"""
import sys, os, cv2, numpy as np
sys.argv, A = [sys.argv[0]], sys.argv[1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import need as D
T3, B, N = D.T3, D.B, D.N; out, lim = A[0], float(A[1]) if len(A) > 1 else 3.5; rows = []; W, H = 420, 236
code = {}
for k in B.ORDER:
    for a, b, c, w, *_ in T3.segs(k):
        if c[:2] in ("S:", "T:", "G:") or c in ("K", ""): continue
        n = T3.parse(c)[0]; s = D.scene(n)
        if s: code.setdefault(s, []).append((n, k, a, b, w))
for bn, e in D.live.items():
    if D.st.get(e["name"]) in ("done", "running") or bn not in code: continue
    u = D.U[bn]; last = max(x[1] for x in u); full = e["frames"] / 24
    if full - last < lim or full - last > float(os.environ.get('MAX', 99)): continue
    n = code[bn][0][0]; c = cv2.VideoCapture(T3.wc(n)); tot = int(c.get(7)); I = []
    for lab, t in (("start", min(x[0] for x in u)), ("middle of what is seen", last / 2), ("LAST SEEN", last), ("", (last + full) / 2), ("real end", full)):
        c.set(1, max(0, min(tot - 1, int(t * 24) - 1))); ok, f = c.read(); f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) if ok else np.zeros((H, W, 3), np.uint8); cv2.putText(f, f"{lab} {t:.1f}s", (6, H - 8), 0, .5, (0, 230, 255) if lab != "LAST SEEN" else (80, 80, 255), 2); I.append(f)
    bar = np.zeros((22, W * 5, 3), np.uint8); cv2.putText(bar, f"{e['name']}  {e['frames']} frames   " + " / ".join(f"{k} {D.mm(a)} ({b - a:.0f}s) {w[:55]}" for _, k, a, b, w in code[bn]), (4, 16), 0, .45, (235, 235, 235), 1); rows.append((full - last, np.vstack([bar, np.hstack(I)])))
rows.sort(key=lambda r: -r[0]); per = 8
for i in range(0, len(rows), per): p = out.replace(".jpg", f"_{i // per}.jpg"); cv2.imwrite(p, np.vstack([r[1] for r in rows[i:i + per]]), [1, 88]); print(p, len(rows[i:i + per]))
