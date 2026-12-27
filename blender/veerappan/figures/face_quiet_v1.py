"""Lamp light that catches the side of a dark face, taken out on the finished pictures (no new render). Rule of 27 Dec 2026, 18:19: a face is only a black outline.
  1. blender -b scene.blend -y --python head_boxes_v1.py -- heads.json        where each head is, in every frame
  2. python face_quiet_v1.py <frames folder> <new folder> <heads.json> <name part of the figure> [first last [step]]
Inside the head's box every WARM pixel (red well above blue) goes down to the head's own dark. Everything outside, and everything cool or grey, stays bit for bit. 16 bit in, 16 bit out."""
import cv2, sys, os, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
src, dst, js, who = sys.argv[1:5]; rng = [int(x) for x in sys.argv[5:]]; H = next(r["f"] for k, r in json.load(open(js)).items() if who in k); os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1)
F = [f for f in sorted(int(x[2:6]) for x in os.listdir(src) if x.endswith(".png")) if not rng or (rng[0] <= f <= rng[1] and (f - rng[0]) % (rng[2] if len(rng) > 2 else 1) == 0)]
def one(f):
    im = cv2.imread(f"{src}/f_{f:04d}.png", cv2.IMREAD_UNCHANGED); assert im is not None and im.dtype == np.uint16, f; h, w = im.shape[:2]; x0, x1, y0, y1, z = H[str(f)]; o = im.copy()
    X0, X1, Y0, Y1 = max(0, int((x0 - .012) * w)), min(w, int((x1 + .012) * w)), max(0, int((y0 - .01) * h)), min(h, int((y1 + .015) * h)); n = 0
    if z > 0 and X1 - X0 > 8 and Y1 - Y0 > 8:
        a = im[Y0:Y1, X0:X1, :3].astype(np.float32) / 65535; b, r = a[..., 0], a[..., 2]; lum = a.max(-1)
        warm = np.clip((r - b * 1.12 - .010) / .020, 0, 1); m = cv2.GaussianBlur(cv2.dilate(warm, np.ones((5, 5), np.uint8)), (0, 0), 1.6); m = np.clip(m * 1.4, 0, 1)
        fade = np.ones_like(m); k = max(6, int(.012 * h)); fade[-k:] = np.linspace(1, 0, k)[:, None]; m *= fade      # soft at the neck, so the collar keeps its light
        dark = (lum < .075) & (warm < .02); d = np.median(a[dark], 0) if dark.sum() > 200 else np.array([.03, .032, .028], np.float32)
        q = a * (1 - m[..., None]) + np.minimum(a, d) * m[..., None]; n = int((m > .5).sum()); o[Y0:Y1, X0:X1, :3] = np.where(m[..., None] > .004, np.round(q * 65535).astype(np.uint16), im[Y0:Y1, X0:X1, :3])
    cv2.imwrite(f"{dst}/f_{f:04d}.png", o); return f, n
with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, F))
print("[quiet]", len(R), "pictures, changed pixels: most", max(R, key=lambda t: t[1]), "frames with a change", sum(n > 0 for _, n in R))
