# for each small picture of the final scene: which picture of the approved preview is most like it, and how alike (0 = the same)
import cv2, numpy as np, glob, os
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; g = lambda x: (lambda y: (y - y.mean()) / (y.std() + 3))(cv2.GaussianBlur(cv2.cvtColor(cv2.resize(x, (240, 135), interpolation=cv2.INTER_AREA), 6).astype(np.float32), (0, 0), 1.5)); rows = []
for c in ("ridge9", "razor", "answers", "lampout", "mic12", "sunrise", "player16"):
    L = sorted(glob.glob(S + f"pathtest/{c}/f_*.png"))
    if not L or not os.path.exists(S + f"v3/clips/{c}.mp4"): print(c, "nothing"); continue
    v = cv2.VideoCapture(S + f"v3/clips/{c}.mp4"); P = []
    while True:
        ok, x = v.read()
        if not ok: break
        P.append(x)
    G = np.stack([g(x) for x in P[::4]]); o = []; r = []
    for p in L:
        y = cv2.imread(p); d = np.abs(G - g(y)).mean((1, 2)); k = int(d.argmin()); r.append((int(p[-8:-4]), k * 4 + 1, round(float(d[k]), 2))); o.append(np.vstack([cv2.resize(y, (256, 144)), cv2.resize(P[k * 4], (256, 144))]))
    print(c, "preview", len(P), "| new picture -> most alike in the preview (difference):", "  ".join("%d->%d (%.2f)" % q for q in r)); w = np.hstack(o[:9]); cv2.putText(w, c, (6, 20), 0, .6, (90, 220, 255), 2); rows.append(w if w.shape[1] == 2304 else np.hstack([w, np.zeros((288, 2304 - w.shape[1], 3), np.uint8)]))
cv2.imwrite(S + "pathtest/match.jpg", np.vstack(rows), [1, 88])
