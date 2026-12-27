import cv2, sys, os, re, numpy as np
d, pre, out, gain = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); c = int(sys.argv[5]) if len(sys.argv) > 5 else 9; I = []
for n in sorted(x for x in os.listdir(d) if re.fullmatch(pre + r"\d{4}\.png", x)):
    im = cv2.imread(f"{d}/{n}"); k = 900 / im.shape[0]; h0 = im.shape[0]; im = cv2.resize(im, (int(im.shape[1] * k), 900), interpolation=cv2.INTER_CUBIC); im = np.clip(im.astype(np.float32) * gain, 0, 255).astype(np.uint8); w = 420; x = max(0, (im.shape[1] - w) // 2); p = im[:, x:x + w]; q = np.zeros((900, w, 3), np.uint8); q[:, :p.shape[1]] = p; cv2.putText(q, f"{n[-8:-4]} {h0}px", (8, 890), 0, .7, (60, 220, 255), 2); I.append(q)
while len(I) % c: I.append(I[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])); print(len(I))
