# hoof.py: does every hoof stay on its leg, and on the ground? distance from the hoof's middle to the nearest skin of the leg, every 4th picture
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; W = {}
for f in range(1, sc.frame_end + 1, 4):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for b in [o for o in bpy.data.objects if o.name.startswith("ACV_cow") and o.name.endswith("_body")]:
        e = b.evaluated_get(dg); m = e.to_mesh(); mw = e.matrix_world; bv = BVHTree.FromPolygons([mw @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
        for h in [o for o in bpy.data.objects if o.name.startswith(b.name[:-5] + "_hoof")]:
            q = h.evaluated_get(dg); m2 = q.to_mesh(); c = np.mean([list(q.matrix_world @ v.co) for v in m2.vertices], axis=0); q.to_mesh_clear(); r = bv.find_nearest(c); W.setdefault(h.name[8:], []).append(r[3])
for k in sorted(W): print("[hoof]", k, "skin to the hoof's middle: %.1f to %.1f cm" % (min(W[k]) * 100, max(W[k]) * 100))
