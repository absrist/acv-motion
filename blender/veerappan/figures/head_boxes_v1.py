"""blender -b scene.blend -y --python headbox.py -- <out.json> : for every frame the head of each person in picture parts (0 to 1): middle, half width, half height, from the top 30 cm of each figure's mesh."""
import bpy, sys, json, numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
men = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and len(o.data.vertices) > 3000 and any(k in (o.name + (o.parent.name if o.parent else "")).lower() for k in ("driver", "officer", "man", "leader", "person", "sit"))]
print("[hb] men", [(o.name, o.parent.name if o.parent else None, len(o.data.vertices), [round(x, 2) for x in o.dimensions]) for o in men]); R = {}
for o in men:
    e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); M = np.array(e.matrix_world); W = P @ M[:3, :3].T + M[:3, 3]; top = W[:, 2].max(); H = W[W[:, 2] > top - .30]; R[o.name] = {"head": H[:: max(1, len(H) // 400)].tolist(), "top": float(top), "f": {}}; e.to_mesh_clear()
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for k, r in R.items():
        Q = np.array([w2c(sc, cam, Vector(p))[:] for p in r["head"]]); r["f"][f] = [float(Q[:, 0].min()), float(Q[:, 0].max()), float(1 - Q[:, 1].max()), float(1 - Q[:, 1].min()), float(Q[:, 2].min())]
for r in R.values(): del r["head"]
json.dump(R, open(out, "w")); print("[hb] frames", sc.frame_start, sc.frame_end, {k: (r["f"][sc.frame_start], r["f"][sc.frame_end]) for k, r in R.items()})
