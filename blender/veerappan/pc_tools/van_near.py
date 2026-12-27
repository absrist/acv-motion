# what is inside the van at the back, in world metres (van stands at (-.35, 0), nose to +y): name, box
import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(470); dg = bpy.context.evaluated_depsgraph_get(); L = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render: continue
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]; lo = [min(q[i] for q in c) for i in range(3)]; hi = [max(q[i] for q in c) for i in range(3)]
    if hi[0] > -1.4 and lo[0] < .75 and hi[1] > -2.6 and lo[1] < 1.2 and hi[2] < 3 and (hi[0] - lo[0]) < 6: L.append((round(lo[1], 2), o.name, [round(v, 2) for v in lo], [round(v, 2) for v in hi], o.material_slots[0].name if o.material_slots else ""))
for q in sorted(L): print("[n]", *q[1:])
