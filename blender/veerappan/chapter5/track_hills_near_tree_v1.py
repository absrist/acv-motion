"""Chapter V S16, the track between the hills: the tree on the left stood in the camera's way (leaves over half the picture, frames 88 to 145). It moves to the left edge of the picture.
blender -b CH05_S16_track-hills_v1_packed.blend -y --python track_hills_near_tree_v1.py -- <out.blend> [x=-19 y=66]"""
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; out, *R = sys.argv[sys.argv.index("--") + 1:]; A = dict(r.split("=") for r in R); x, y = float(A.get("x", -19)), float(A.get("y", 66)); dg = bpy.context.evaluated_depsgraph_get()
def ground(x, y):
    o = Vector((x, y, 60.0))
    for _ in range(40):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not ok: return 0.0
        if ob.name.startswith(("ACV_land", "ACV_village_ground", "ACV_track")): return loc.z
        o = loc - Vector((0, 0, .02))
    return 0.0
T = [o for o in sc.objects if o.name in ("ACV_wood_village_9", "ACV_foot_ACV_wood_village_9")]; assert len(T) == 2, T
z0, z1 = ground(*T[0].location[:2]), ground(x, y)
for o in T: o.location = (x, y, o.location.z - z0 + z1)
print("MOVED", [o.name for o in T], "ground", round(z0, 2), "->", round(z1, 2)); bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
