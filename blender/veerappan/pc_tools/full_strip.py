import cv2, sys, numpy as np
c = cv2.VideoCapture(sys.argv[1]); n = int(c.get(7)); fps = c.get(5); print(n, fps, c.get(3), c.get(4)); fr = [int(x * (n - 1)) for x in (0, .2, .4, .6, .8, 1)]; I = []
for f in fr:
    c.set(1, f); ok, im = c.read(); I.append(cv2.resize(im, (640, 360)) if ok else np.zeros((360, 640, 3), np.uint8))
o = np.vstack([np.hstack(I[:3]), np.hstack(I[3:])]); cv2.imwrite(sys.argv[2], o); print([round(float(np.abs(I[i + 1].astype(int) - I[i]).mean()), 2) for i in range(5)])
