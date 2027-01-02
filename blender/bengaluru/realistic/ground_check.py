# ground_check.py: does everything stand on its ground? (Mac, 3 Jan 2027; user: "Check everything carefully and fix them")
#   blender -b scene.blend --python ground_check.py -- x y radius      measures inside a circle around a camera: roads, houses, trees, lamps, tanks against what lies under them
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
X, Y, RAD = (float(v) for v in sys.argv[sys.argv.index("--") + 1:][:3]); UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
def tree(pre, no=()):
    V, F = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(pre) and not o.name.startswith(no or ("~",)) and not o.hide_render and len(o.data.polygons): k = len(V); M = o.matrix_world; V += [tuple(M @ v.co) for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F) if F else None
def co(o): c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)
def near(c): return c[(np.hypot(c[:, 0] - X, c[:, 1] - Y) < RAD) & (c[:, 2] > -500)]
def show(n, d): d = np.array(d); print("GC %-22s %6d points  over the ground: lowest %6.2f  5%% %6.2f  middle %6.2f  95%% %6.2f  highest %6.2f m" % (n, len(d), d.min(), np.percentile(d, 5), np.median(d), np.percentile(d, 95), d.max()) if len(d) else f"GC {n}: none here", flush=True)
land = tree(("UL_land", "UL_ground")); surf = tree(("UL_land", "UL_ground", "UL_road", "UL_lane", "UL_foot", "UL_median", "UL_path", "VS_lawn", "VS_yard")); z = lambda t, p: (lambda h: None if h[0] is None else h[0].z)(t.ray_cast(Vector((float(p[0]), float(p[1]), 900.)), DN))
rng = np.random.default_rng(1); names = sorted({o.name for o in bpy.data.objects if o.type == "MESH"}); print("GC objects:", [n for n in names if n.startswith(("UL_", "VS_")) and not n.startswith(("UL_w.", "UL_word"))][:70])
for n in names:
    o = bpy.data.objects[n]
    if o.hide_render: continue
    if n.startswith(("UL_road", "UL_lane", "UL_foot", "UL_path")) and "face" not in n and "marks" not in n:
        c = near(co(o)); c = c[rng.permutation(len(c))[:4000]]; show(n, [p[2] - g for p in c if (g := z(land, p)) is not None])
    elif n.startswith("UL_T_"): c = near(co(o)); c = c[rng.permutation(len(c))[:1500]]; show(n, [p[2] - g for p in c if (g := z(surf, p)) is not None])
bl = bpy.data.objects.get("UL_buildings")
if bl:
    c = co(bl); a = np.empty(len(bl.data.polygons), np.float32); bl.data.attributes["bid"].data.foreach_get("value", a); ls = np.empty(len(bl.data.loops), np.int32); bl.data.loops.foreach_get("vertex_index", ls); ls = ls.reshape(-1, 4); q = c[ls]; lo = q[:, :, 2].min(1); mid = q.mean(1); u, inv = np.unique(a, return_inverse=True); base = np.full(len(u), 1e9); np.minimum.at(base, inv, lo); k = (lo < base[inv] + .05) & (np.hypot(mid[:, 0] - X, mid[:, 1] - Y) < RAD) & (lo > -500); idx = np.where(k)[0]; idx = idx[rng.permutation(len(idx))[:6000]]; d = []
    for i in idx:
        b_ = q[i][q[i][:, 2] < lo[i] + .05]
        for p in b_: g = z(land, p); d.append(p[2] - g) if g is not None else None
    show("walls, bottom edge", d); d = np.array(d); print("GC walls that start in the air (over 5 cm):", int((d > .05).sum()), "of", len(d))
for nm in ("UL_lamps", "UL_poles"):
    o = bpy.data.objects.get(nm)
    if o:
        c = co(o); e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); l = np.arange(len(c))
        while True:
            m = np.minimum(l[e[:, 0]], l[e[:, 1]]); l2 = l.copy(); np.minimum.at(l2, e[:, 0], m); np.minimum.at(l2, e[:, 1], m); l2 = l2[l2]
            if (l2 == l).all(): break
            l = l2
        u, inv = np.unique(l, return_inverse=True); lo = np.full(len(u), 1e9); np.minimum.at(lo, inv, c[:, 2]); i = np.where((c[:, 2] < lo[inv] + .02) & (np.hypot(c[:, 0] - X, c[:, 1] - Y) < RAD))[0]; show(nm + " (each part)", [c[j][2] - g for j in i if (g := z(surf, c[j])) is not None and lo[inv[j]] < g + 3])
