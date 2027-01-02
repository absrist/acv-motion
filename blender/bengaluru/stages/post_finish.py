"""post_finish.py: lens finish on a rendered still: bloom around bright lights, a soft vignette. No grain (the edit adds it).

usage: python -I post_finish.py <in.png> <out.png> [bloom 0.35] [vignette 0.22]
16-bit PNG in and out. Bloom = bright parts (over a threshold) blurred at three sizes and added back (screen-like).
"""
import sys
import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
BLOOM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
VIG = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
a = cv2.imread(src, cv2.IMREAD_UNCHANGED)
mx = 65535.0 if a.dtype == np.uint16 else 255.0
f = a[..., :3].astype(np.float32) / mx
lum = f.mean(axis=2, keepdims=True)
bright = f * np.clip((lum - 0.55) / 0.35, 0, 1)
h, w = f.shape[:2]
glow = np.zeros_like(f)
for sig, wt in ((w / 480, 0.5), (w / 160, 0.35), (w / 50, 0.15)):
    glow += wt * cv2.GaussianBlur(bright, (0, 0), sig)
out = 1 - (1 - f) * (1 - np.clip(glow * BLOOM * 2.2, 0, 1))
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
out *= (1 - VIG * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[..., None]
res = np.clip(out * mx, 0, mx).astype(a.dtype)
cv2.imwrite(dst, res)
print("post_finish:", dst)
