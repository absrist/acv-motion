# crops.py OUT.png SIZE picture:x,y ... : close-ups side by side (x,y in the full picture)
import sys, cv2, numpy as np
o, n = sys.argv[1], int(sys.argv[2]); t = []
for a in sys.argv[3:]:
    p, q = a.rsplit(":", 1); x, y = (int(v) for v in q.split(",")); i = cv2.imread(p); h, w = i.shape[:2]; x0 = min(max(0, x - n // 2), w - n); y0 = min(max(0, y - n // 2), h - n); c = cv2.resize(i[y0:y0 + n, x0:x0 + n], (480, 480), interpolation=cv2.INTER_CUBIC); t.append(c)
while len(t) % 4: t.append(np.zeros_like(t[0]))
cv2.imwrite(o, np.vstack([np.hstack(t[k:k + 4]) for k in range(0, len(t), 4)]))
