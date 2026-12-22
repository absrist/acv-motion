"""FB1 v3 grading helpers (user, 22 Dec 2026: fix the S07 ground shine and the dark end of S08 in the grade, no re-render).
Writes grade_v3/tusks_ground.cube (cool brights pulled down, the warm lantern light untouched) and grade_v3/tusks_mask.png
(top of the frame only, feathered, so the ivory and the cloth keep their sheen).
  uv run --with numpy --with pillow python -I fb1_grade_v3.py <out dir>"""
import sys, os
import numpy as np
from PIL import Image
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
N = 33; g = np.linspace(0, 1, N)
B, G, R = np.meshgrid(g, g, g, indexing="ij")            # .cube order: red changes fastest
Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
knee, slope = 0.36, 0.28                                  # luma above the knee is compressed to this slope
Yc = np.where(Y > knee, knee + (Y - knee) * slope, Y)
warm = np.clip((R - B - 0.04) / 0.10, 0, 1)               # 1 = lit by the lantern: leave it
k = np.where(Y > 1e-5, Yc / np.maximum(Y, 1e-5), 1.0); k = k * (1 - warm) + warm
# clipped glare is neutral white: once darkened it reads pink beside the teal ground, so tint what was pulled down
tint = np.array([0.95, 1.015, 0.99]); a = np.clip((Y - knee) / 0.30, 0, 1) * (1 - warm)
R, G, B = (c * (1 + (tn - 1) * a) for c, tn in zip((R, G, B), tint))
with open(f"{D}/tusks_ground.cube", "w") as f:
    f.write(f"LUT_3D_SIZE {N}\n")
    for r, gg, b in zip((R * k).ravel(), (G * k).ravel(), (B * k).ravel()): f.write(f"{r:.5f} {gg:.5f} {b:.5f}\n")
def ramp(v, a, b):                                        # 1 before a, 0 after b, smooth
    t = np.clip((b - v) / (b - a), 0, 1); return t * t * (3 - 2 * t)
y = np.linspace(0, 1, 1080)[:, None]; x = np.linspace(0, 1, 1920)[None, :]
m = ramp(y, 0.42, 0.56) * ramp(x, 0.45, 0.70)             # upper left only: the glare's path; the lantern stays outside
Image.fromarray((m * 255).astype(np.uint8)).save(f"{D}/tusks_mask.png")
