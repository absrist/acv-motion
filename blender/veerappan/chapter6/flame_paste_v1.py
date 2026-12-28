"""Puts a small part that was rendered again (flame_layers_v2.py with PART="x0 y0 x1 y1") into the finished layers of Ending S13 (PC, 29 Dec 2026). Blender's own Python:
  PART="x0 y0 x1 y1" blender -b --factory-startup --python flame_paste_v1.py -- <finished layers> <folder with the parts> <new folder>"""
import sys, os, numpy as np, OpenImageIO as oi
L, P, O = sys.argv[sys.argv.index("--") + 1:][:3]; os.makedirs(O, exist_ok=True); x0, y0, x1, y1 = map(float, os.environ["PART"].split()); n = 0
def rd(f): i = oi.ImageInput.open(f); assert i, f; x = i.read_image(oi.FLOAT)[:, :, :3]; i.close(); return np.ascontiguousarray(x, np.float32)
for q in sorted(os.listdir(L)):
    if not q.endswith(".exr"): continue
    a = rd(f"{L}/{q}")
    if os.path.exists(f"{P}/{q}"):
        b = rd(f"{P}/{q}"); h, w = a.shape[:2]; assert b.shape == a.shape, (q, a.shape, b.shape); X0, X1, Y0, Y1 = round(x0 * w) + 2, round(x1 * w) - 2, round(y0 * h) + 2, round(y1 * h) - 2; m = np.zeros((h, w), np.float32); m[Y0:Y1, X0:X1] = 1
        for k in range(6): m[Y0 + k, :] *= (k + 1) / 7; m[Y1 - 1 - k, :] *= (k + 1) / 7; m[:, X0 + k] *= (k + 1) / 7; m[:, X1 - 1 - k] *= (k + 1) / 7
        a = a * (1 - m[:, :, None]) + b * m[:, :, None]; n += 1
    s = oi.ImageSpec(a.shape[1], a.shape[0], 3, oi.HALF); s.attribute("compression", "zip"); o = oi.ImageOutput.create(f"{O}/{q}"); o.open(f"{O}/{q}", s); o.write_image(np.ascontiguousarray(a, np.float32)); o.close()
print("PASTED", n, "pictures", flush=True)
