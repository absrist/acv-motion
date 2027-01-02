"""Where things are in the picture, every 4th frame: for the thin line of a name card that follows somebody.
  blender -b <scene.blend> -y --python track.py -- list                       all roots and big objects with their place in the picture (frames 1, middle, last)
  blender -b <scene.blend> -y --python track.py -- <out.json> name=object[+dx,dy,dz] ...      (offset in metres, world)"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W2C
A = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; f0, f1 = sc.frame_start, sc.frame_end
def xy(p): v = W2C(sc, sc.camera, p); return [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), round(v.z, 2)]
if A[0] == "list":
    R = {}
    for f in (f0, (f0 + f1) // 2, f1):
        sc.frame_set(f); bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.hide_render or (o.type == "EMPTY" and o.parent) or o.type not in ("EMPTY", "MESH", "ARMATURE"): continue
            if o.type == "MESH" and (o.parent or max(o.dimensions) > 30): continue
            R.setdefault(o.name, []).append(xy(o.matrix_world.translation))
    for n, v in R.items():
        if any(0 < q[0] < 1920 and 0 < q[1] < 1080 and 0 < q[2] < 60 for q in v): print("[t]", n, v)
else:
    N = []
    for a in A[1:]: n, o = a.split("="); o, _, d = o.partition("+"); N.append((n, bpy.data.objects[o.rstrip("^")], Vector([float(v) for v in d.split(",")] if d else (0, 0, 0)) if o[-1] != "^" else None))      # name^ = the top of a moving body, 12 cm down: his head
    out = {n: [] for n, _, _ in N}
    for f in range(f0, f1 + 1, 4):
        sc.frame_set(f); bpy.context.view_layer.update()
        for n, o, d in N:
            if d is None: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = [e.matrix_world @ Vector(c) for c in e.bound_box]; p = sum(q, Vector()) / 8; p.z = max(c.z for c in q) - .12
            else: p = o.matrix_world.translation + d
            out[n].append([f] + xy(p))
    json.dump(out, open(A[0], "w")); print("[t] saved", A[0], {n: (v[0], v[-1]) for n, v in out.items()})
