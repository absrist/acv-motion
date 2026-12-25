"""v2 (25 Dec, 23:30): the glow grows with him as the camera comes closer, a wider soft halo, the rest of the picture a little darker round the edges.
CH07 S16: the soft white glow round him, laid on the finished frames (PC, 25 Dec 2026). User: "we show his attire in White Glow... he is finally free".
Only his white cloth gives the glow (a small oval that follows him), so the runway lines and the helicopter stay as they are. Another strength = run it again on the same frames, nothing is rendered.
    python -I runway_glow_post_v2.py <track.json> <frames in, f_####.png> <folder out> [strength 1.0] [first last]
track.json comes from:  blender -b <scene.blend> -y --python runway_glow_post_v2.py -- <track.json>"""
import sys, os, json
if "--" in sys.argv:
    import bpy; from bpy_extras.object_utils import world_to_camera_view as wv; from mathutils import Vector
    sc = bpy.context.scene; o = bpy.data.objects["ACV_him_body"]; out = {}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); p = [wv(sc, sc.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]; x = [q.x * 1920 for q in p]; y = [(1 - q.y) * 1080 for q in p]; out[f] = [min(x), min(y), max(x), max(y)]
    json.dump(out, open(sys.argv[sys.argv.index("--") + 1], "w")); print("TRACK", out[1], out[sc.frame_end]); sys.exit()
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
tr, src, dst = sys.argv[1:4]; K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; VG = float(os.environ.get("VG", ".38")); T = {int(k): v for k, v in json.load(open(tr)).items()}; a, b = (int(v) for v in sys.argv[5:7]) if len(sys.argv) > 6 else (min(T), max(T)); os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1)
def one(f):
    im = cv2.imread(f"{src}/f_{f:04d}.png", -1); q = 65535. if im.dtype == np.uint16 else 255.; im = im[..., :3].astype(np.float32) / q; h, w = im.shape[:2]; s = w / 1920; lin = im ** 2.2
    x0, y0, x1, y1 = (v * s for v in T[f]); cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * .56, (y1 - y0) * .62; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); oval = np.clip((1.15 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) / .15, 0, 1)
    lum = im.mean(2); white = np.clip((lum - .60) / .14, 0, 1) * np.clip(1 - (im.max(2) - im.min(2) - .07) / .08, 0, 1) * oval; m = white[..., None] * np.array([.93, .975, 1.0], np.float32); z = (x1 - x0) / 162; ds = lambda im_, r_: cv2.resize(cv2.GaussianBlur(cv2.resize(im_, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), r_ / 4), (w, h), interpolation=cv2.INTER_CUBIC) if r_ > 12 else cv2.GaussianBlur(im_, (0, 0), r_); g = lambda r: np.clip(ds(m, r * z * s ** 0), 0, None); vg = 1 - VG * np.clip(np.sqrt(((xx - cx) / (.62 * w)) ** 2 + ((yy - cy) / (.72 * h)) ** 2) - .35, 0, 1.2)[..., None] ** 1.3; lin = lin * np.clip(vg, 0, 1)      # B, G, R: a breath of warmth
    lin = 1 - (1 - np.clip(lin, 0, 1)) * (1 - np.clip(K * (.22 * g(3) + .30 * g(12) + .42 * g(32) + .40 * g(75)), 0, 1)); out = np.clip(lin, 0, 1) ** (1 / 2.2); cv2.imwrite(f"{dst}/f_{f:04d}.png", (out * q + .5).astype(np.uint16 if q > 255 else np.uint8)); return f
with ThreadPoolExecutor(8) as ex: n = len(list(ex.map(one, [f for f in range(a, b + 1) if os.path.exists(f"{src}/f_{f:04d}.png")])))
print("glow on", n, "frames, strength", K)
