import cv2, sys, numpy as np
S = sys.argv[1]; out = sys.argv[2]; cols = int(sys.argv[3]); T = sys.argv[4:]
v = cv2.VideoCapture(S + "/v10/film_v3.mp4"); im = []
for t in T:
    p = [float(x) for x in t.split(":")]; s = sum(x * 60 ** i for i, x in enumerate(reversed(p)))
    v.set(cv2.CAP_PROP_POS_MSEC, s * 1000); ok, x = v.read(); assert ok, t
    x = x[0:585, 120:1160].copy(); cv2.putText(x, t, (12, 570), 0, .8, (0, 200, 255), 2); im.append(x)
while len(im) % cols: im.append(np.zeros_like(im[0]))
sh = np.vstack([np.hstack(im[i:i + cols]) for i in range(0, len(im), cols)]); k = 2400 / sh.shape[1]
cv2.imwrite(S + "/cards/" + out, cv2.resize(sh, None, fx=min(1, k), fy=min(1, k), interpolation=cv2.INTER_AREA), [1, 88]); print(sh.shape)
