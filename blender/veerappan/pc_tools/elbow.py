# the driver's right arm: which points are there, seen from behind (x right, z up), in his own metres
import bpy, numpy as np
for o in bpy.data.objects:
    if o.name.startswith("ACV_") and o.name.endswith("_body") and o.type == "MESH":
        me = o.data; c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); print("[elbow]", o.name, "points", len(c), "x", c[:, 0].min().round(3), c[:, 0].max().round(3), "y", c[:, 1].min().round(3), c[:, 1].max().round(3), "z", c[:, 2].min().round(3), c[:, 2].max().round(3), "scale", [round(v, 3) for v in o.matrix_world.to_scale()])
        for side, sel in (("right", c[:, 0] > .135), ("left", c[:, 0] < -.135)):
            q = c[sel]; print("[elbow]  ", side, "arm points", len(q), "lowest z", q[:, 2].min().round(3) if len(q) else None)
            for z0 in np.arange(.36, .62, .02):
                w = q[(q[:, 2] >= z0) & (q[:, 2] < z0 + .02)]
                if len(w): print("[elbow]     z %.2f  n %4d  x %.3f..%.3f  y %.3f..%.3f" % (z0, len(w), w[:, 0].min(), w[:, 0].max(), w[:, 1].min(), w[:, 1].max()))
