"""PY -I seqcheck.py <folder> <out sheet.png> <cols> [every n-th]: a picture sequence on 1 sheet + brightness and the biggest jumps between neighbours"""
import sys, glob, os, numpy as np, cv2
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 else None
fs = sorted(glob.glob(d + "/f_*.png")); print(len(fs), "pictures", os.path.basename(fs[0]), "to", os.path.basename(fs[-1]))
ims = [cv2.imread(f) for f in fs]; bad = [os.path.basename(f) for f, i in zip(fs, ims) if i is None]; print("broken:", bad)
g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).astype(np.float32) for i in ims]; m = [float(x.mean()) for x in g]; print("brightness first %.1f last %.1f min %.1f max %.1f" % (m[0], m[-1], min(m), max(m)))
df = np.array([float(np.abs(cv2.GaussianBlur(b, (0, 0), 2) - cv2.GaussianBlur(a, (0, 0), 2)).mean()) for a, b in zip(g, g[1:])]); med = np.array([np.median(df[max(0, i - 6):i + 7]) for i in range(len(df))]); r = df / (med + .15); top = np.argsort(-r)[:6]; print("jumps:", [(os.path.basename(fs[i + 1])[2:-4], round(float(df[i]), 2), "x%.1f" % r[i]) for i in top])
step = n or max(1, len(ims) // (cols * 4)); pick = list(range(0, len(ims), step)); pick = pick if pick[-1] == len(ims) - 1 else pick + [len(ims) - 1]; t = []
for i in pick:
    q = cv2.resize(ims[i], (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(q, os.path.basename(fs[i])[2:-4], (8, 260), cv2.FONT_HERSHEY_SIMPLEX, .55, (90, 210, 255), 1, cv2.LINE_AA); t.append(q)
while len(t) % cols: t.append(np.zeros_like(t[0]))
cv2.imwrite(out, np.vstack([np.hstack(t[i:i + cols]) for i in range(0, len(t), cols)])); print(out)
