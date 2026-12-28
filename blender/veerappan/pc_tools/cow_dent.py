# dent.py -- out_prefix: 1 cow, pure side; how deep is the dent in front of the hind leg, over 1 whole step? several variants; small grey pictures from a depth map with light
import bpy, sys, math, numpy as np; sys.path.insert(0, r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter6"); import cow6
from mathutils import Vector; from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index("--") + 1]; X = np.arange(-.75, .75, .01); Z = np.arange(.45, 1.35, .01)
def boxmax(a, r, f):
    b = a.copy()
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r: b = f(b, np.roll(np.roll(a, dx, 1), dz, 0))
    return b
E0 = dict(cow6.EDGE); VAR = [("edge 10", E0, [], (.5, 12)), ("edge 6", dict(E0, hf=(-.02, .06), ff=(-.02, .06), fb=(-.02, .06)), [], (.5, 12)), ("edge 16", dict(E0, hf=(-.02, .16)), [], (.5, 12)), ("edge 10 less smooth", E0, [], (.5, 5)), ("edge 10 more smooth", E0, [], (.5, 25)), ("edge 4 in", dict(E0, hf=(-.05, .10), ff=(-.04, .08), fb=(-.04, .08)), [], (.5, 12))]
for vi, (nm, ba, fk, sk) in enumerate(VAR):
    bpy.ops.wm.read_factory_settings(use_empty=True); cow6._CACHE.clear(); cow6.EDGE = ba; cow6.FLANK = fk; cow6.SKIN = sk; mk = lambda n: bpy.data.materials.new(n); sc = bpy.context.scene
    arm = cow6.cow("ACV_cow_0", mk("a"), mk("b"), mk("c"), 0, 0, 0, lambda x, y: 0.0, 40, .85, 0, 1, 1); o = bpy.data.objects["ACV_cow_0_body"]; r = []; pics = []
    for f in range(1, 38, 3):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); mw = e.matrix_world; px = arm.location.x; bv = BVHTree.FromPolygons([mw @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); H = np.full((len(Z), len(X)), -.2)
        for i, z in enumerate(Z):
            for j, x in enumerate(X):
                h = bv.ray_cast(Vector((px + x, -2, z)), Vector((0, 1, 0)), 4)
                if h[0]: H[i, j] = -h[0].y
        clo = boxmax(boxmax(H, 5, np.maximum), 5, np.minimum); q = np.where(H > .03, clo - H, 0)[int((.70 - .45) / .01):int((1.0 - .45) / .01), int((-.50 + .75) / .01):int((.05 + .75) / .01)]; r.append((f, float(q.max()) * 100)); gx = np.gradient(H, .01, axis=1); gz = np.gradient(H, .01, axis=0); n = np.sqrt(1 + gx ** 2 + gz ** 2); L = np.clip((-gx * -.45 + -gz * .75 + .55) / n, 0, 1); L[H < -.15] = .1; pics.append(L)
    w = max(r, key=lambda t: t[1]); print("[dent] %-12s worst %.1f cm in picture %d | mean of the step %.1f cm" % (nm, w[1], w[0], np.mean([t[1] for t in r])), [round(t[1], 1) for t in r], flush=True); k = max(range(len(r)), key=lambda i: r[i][1]); np.save(out + f"_{vi}.npy", np.stack([pics[k], pics[(k + 3) % len(pics)], pics[(k + 6) % len(pics)]]))
