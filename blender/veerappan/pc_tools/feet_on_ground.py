import bpy, sys, numpy as np
from mathutils import Vector
sc = bpy.context.scene; A = sys.argv[sys.argv.index("--") + 1:]
rd = [bpy.data.objects[n] for n in ("ACV_roads", "ACV_ground", "ACV_field_plots") if n in bpy.data.objects]
for fr in [int(x) for x in A[0].split(",")]:
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
    def ground(x, y):
        z = -9
        for o in rd:
            ok, loc, n, i = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1)), distance=20)
            if ok: z = max(z, (o.matrix_world @ loc).z)
        return z
    print("FEET frame", fr)
    for o in sc.objects:
        if o.type != "MESH" or not o.name.startswith("ACV_") or "_body" not in o.name or o.hide_render: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); M = np.array(ev.matrix_world); w = a @ M[:3, :3].T + M[:3, 3]; ev.to_mesh_clear()
        lo = w[w[:, 2] < w[:, 2].min() + .12]
        if not len(lo): continue
        g = ground(float(lo[:, 0].mean()), float(lo[:, 1].mean())); i = w[:, 2].argmin()
        # two feet: split by the longer direction
        c = lo[:, :2] - lo[:, :2].mean(0); u, s, vt = np.linalg.svd(c, full_matrices=False); t = c @ vt[0]; l, r = lo[t < 0], lo[t >= 0]
        print("FEET  %-26s lowest %.3f  ground %.3f  gap %+.1f cm   half 1 %+.1f  half 2 %+.1f cm" % (o.name[:26], w[i, 2], g, (w[i, 2] - g) * 100, (l[:, 2].min() - ground(*map(float, l[l[:, 2].argmin(), :2]))) * 100, (r[:, 2].min() - ground(*map(float, r[r[:, 2].argmin(), :2]))) * 100))
