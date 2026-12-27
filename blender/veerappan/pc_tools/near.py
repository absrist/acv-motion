# near.py -- x0 x1 y0 y1 [frame]: which objects stand in this box, and where the lorry, the lamps, the van are
import bpy, sys
from mathutils import Vector
a = [float(v) for v in sys.argv[sys.argv.index("--") + 1:]]; x0, x1, y0, y1 = a[:4]; bpy.context.scene.frame_set(int(a[4]) if len(a) > 4 else 700); dg = bpy.context.evaluated_depsgraph_get()
def bb(o): c = [o.matrix_world @ Vector(v) for v in o.bound_box]; return [round(f(getattr(p, k) for p in c), 2) for k in "xyz" for f in (min, max)]
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render:
        b = bb(o)
        if b[0] < x1 and b[1] > x0 and b[2] < y1 and b[3] > y0 and (b[1] - b[0] < 60): print("IN", o.name, b, "parent", o.parent and o.parent.name)
n = {}
for i in dg.object_instances:
    if i.is_instance:
        p = i.matrix_world.translation
        if x0 < p.x < x1 and y0 < p.y < y1: n.setdefault(i.object.name, []).append([round(v, 2) for v in p])
for k, v in n.items(): print("INST", k, len(v), v[:6])
for o in bpy.data.objects:
    if o.type == "LIGHT": print("LIGHT", o.name, [round(v, 2) for v in o.matrix_world.translation], round(o.data.energy, 1), o.hide_render)
    if o.parent is None and any(w in o.name.lower() for w in ("lorry", "ambulance", "pole", "tree", "sign", "stone", "sand")): print("ROOT", o.name, [round(v, 2) for v in o.location], [round(v, 3) for v in o.rotation_euler], bb(o) if o.type == "MESH" else "")
