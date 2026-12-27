"""headsheet.py OUT.png NAMEPART ... : the cut-out heads side by side, same height, name below, 2nd row brightened x2"""
import cv2, sys, os, numpy as np
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/heads/"; out, parts = sys.argv[1], sys.argv[2:]; I = []
for n in sorted(os.listdir(S)):
    if n.endswith(".png") and any(p in n for p in parts):
        im = cv2.imread(S + n)
        if im is None: continue
        k = 420 / im.shape[0]; im = cv2.resize(im, (int(im.shape[1] * k), 420), interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA); g = np.clip(im.astype(np.float32) * 2, 0, 255).astype(np.uint8); p = np.vstack([im, g]); w = 420; q = np.zeros((870, w, 3), np.uint8); c = min(w, p.shape[1]); x = (p.shape[1] - c) // 2; q[:840, :c] = p[:, x:x + c]; t = n[:-4].split("__"); cv2.putText(q, t[0][:12] + " " + t[1].replace("ACV_", ""), (6, 860), 0, .5, (60, 220, 255), 1); I.append(q)
c = 8
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])); print(len(I))
