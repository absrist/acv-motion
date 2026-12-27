"""Speed of every frame of a preview clip (px a frame at 1080p), for retime_camera_v1.py (Mac, 27 Dec 2026). python pace_measure_v1.py clip.mp4 out.npy  Needs OpenCV and numpy."""
import cv2, sys, numpy as np
c = cv2.VideoCapture(sys.argv[1]); G = []
while c.grab(): G.append(cv2.createCLAHE(3, (4, 4)).apply(cv2.resize(cv2.cvtColor(c.retrieve()[1], cv2.COLOR_BGR2GRAY), (320, 180), interpolation=cv2.INTER_AREA)))
v = np.zeros(len(G))
for i in range(0, len(G) - 2):
    F = cv2.calcOpticalFlowFarneback(G[i], G[i + 2], None, .5, 4, 21, 3, 5, 1.1, 0); m = np.hypot(F[..., 0], F[..., 1]) * 3; g = G[i + 1]; w = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 40; q = m[w] if w.sum() > 400 else m.ravel(); v[i + 1] = .7 * np.median(q) + .3 * np.percentile(q, 90) * .45
np.save(sys.argv[2], v); print(sys.argv[1][-50:], len(v), "by second:", [round(float(x.mean()), 1) for x in np.array_split(v, max(1, len(v) // 24))])
