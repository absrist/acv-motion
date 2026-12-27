import cv2, sys, numpy as np
O = sys.argv[1]; I = []
for a in sys.argv[2:]:
    p, f = a.rsplit("@", 1); c = cv2.VideoCapture(p); c.set(1, int(f)); ok, im = c.read(); I.append(cv2.resize(im, (960, 540)) if ok else np.zeros((540, 960, 3), np.uint8)); print(p[-50:], int(c.get(7)), ok)
while len(I) % 2: I.append(np.zeros((540, 960, 3), np.uint8))
cv2.imwrite(O, np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I), 2)]))
