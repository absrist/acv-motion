import bpy, math
from bpy_extras.object_utils import world_to_camera_view as W
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera; L = [o for o in sc.objects if o.name.startswith("ACV_leaf_scrap")]; R = {o.name: [] for o in L}; prev = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for o in L:
        p = [W(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]; x = [q.x * 1920 for q in p]; y = [(1 - q.y) * 1080 for q in p]; z = min(q.z for q in p)
        q = o.matrix_world.to_quaternion(); turn = math.degrees(prev[o.name].rotation_difference(q).angle) if o.name in prev else 0; turn = min(turn, 360 - turn); prev[o.name] = q
        R[o.name].append((f, turn, max(max(x) - min(x), max(y) - min(y)), sum(x) / 8, sum(y) / 8, z > 0 and max(x) > 0 and min(x) < 1920 and max(y) > 0 and min(y) < 1080, o.hide_render))
print("FR", sc.frame_start, sc.frame_end)
for n, r in sorted(R.items()):
    v = [k for k in r if k[5] and not k[6]]
    if not v: print("LEAF", n, "never in the picture"); continue
    fast = [k for k in v if k[1] > 60]; big = max(v, key=lambda k: k[2])
    print("LEAF %s in the picture %d to %d | biggest %d px at %d | more than 60 deg a picture: %d pictures%s" % (n, v[0][0], v[-1][0], big[2], big[0], len(fast), (", %d to %d, up to %d px, worst %d deg" % (fast[0][0], fast[-1][0], max(k[2] for k in fast), max(k[1] for k in fast))) if fast else ""))
