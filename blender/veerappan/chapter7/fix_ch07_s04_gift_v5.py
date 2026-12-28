"""CH07 S04, the gift, v4 -> v5 (Mac, 29 Dec 2026, asked for by the PC): 1. the collar's stand reaches up to the fold of the collar, no slit through which the ground shows.
2. the medallion lies on the stone (a tilt of about 4 degrees, not 20), its shadow right under it; the thread's ends go down with its ring. Camera, light, cloth, everything else: untouched.
  blender -b CH07_S04_gift_v4.blend --python fix_ch07_s04_gift_v5.py -- <out v5.blend>"""
import bpy, math, sys
import numpy as np
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]; D = bpy.data.objects
# 1. the stand: 8 rows of 80 points; the leaf's first row (95 points) is the inner edge of the fold
st, lf = D["ACV_gift_collar_stand"].data, D["ACV_gift_collar_leaf"].data; E = np.array([v.co for v in lf.vertices[:95]]); al = np.concatenate([np.linspace(.10, math.pi, 48), 2 * math.pi - np.linspace(.10, math.pi, 48)[::-1][1:]])
S = np.array([v.co for v in st.vertices]).reshape(8, 80, 3); a = np.linspace(.05, 2 * math.pi - .05, 80); top = np.stack([np.interp(a, al, E[:, k]) for k in range(3)], 1); c = np.array([0, .118]); d = top[:, :2] - c; top[:, :2] -= d / np.linalg.norm(d, axis=1)[:, None] * .0005; top[:, 2] += .0003
gap = top[:, 2] - S[7, :, 2]; print("FIX slit before: %.1f to %.1f mm" % (gap.min() * 1000, gap.max() * 1000))
for i in (0, 79): top[i, :2] = S[7, i, :2]
for j in range(8):
    t = j / 7; n = S[0] * (1 - t) + top * t
    for i in range(80): st.vertices[j * 80 + i].co = n[i]
st.update()
# 2. the medallion
g, md, ring, th, stn = D["ACV_medal_all"], D["ACV_medal"], D["ACV_medal_ring"], D["ACV_medal_thread"], D["ACV_flat_stone"]; inv = stn.matrix_world.inverted()
def floor(x, y): return (stn.matrix_world @ stn.ray_cast(inv @ Vector((x, y, .1)), Vector((0, 0, -1)))[1]).z
R0 = Vector((0, .0165 + .0040, 0)); old = ring.matrix_world @ R0; x0, y0 = g.location.x, g.location.y; h = .012; slope = Vector((-(floor(x0 + h, y0) - floor(x0 - h, y0)) / (2 * h), -(floor(x0, y0 + h) - floor(x0, y0 - h)) / (2 * h), 1)); n = (slope + Vector((.055, -.040, 0))).normalized()
y_ = Vector((-.45, .9, 0)); y_ = (y_ - n * y_.dot(n)).normalized(); x_ = y_.cross(n); g.rotation_euler = Matrix((x_, y_, n)).transposed().to_euler(); bpy.context.view_layer.update()
P = [o.matrix_world @ v.co for o in [md] + [q for q in D if q.name.startswith("ACV_medal_relief")] for v in o.data.vertices]; low = min(p.z - floor(p.x, p.y) for p in P); g.location.z -= low + .0003; bpy.context.view_layer.update(); new = ring.matrix_world @ R0; dv = new - old
Z = [(md.matrix_world @ v.co) for v in md.data.vertices]; H = [p.z - floor(p.x, p.y) for p in Z]; print("FIX tilt %.1f deg, disc %.1f to %.1f mm over the stone, ring moved %s mm" % (math.degrees(n.angle(Vector((0, 0, 1)))), min(H) * 1000, max(H) * 1000, [round(v * 1000, 1) for v in dv]))
k = 0
for v in th.data.vertices:
    q = (v.co - old).length / .032
    if q < 1:
        w = (1 - q) ** 2 * (1 + 2 * q); f = floor(v.co.x, v.co.y); p = v.co + dv * w; p.z = max(p.z, min(v.co.z, f + .0004)); v.co = p; k += 1
th.data.update(); print("FIX thread points moved", k); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("FIX saved", OUT)
