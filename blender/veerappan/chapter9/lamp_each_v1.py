"""IX S04b and S04c: each small lamp lights only its own cassette and the table. Before, Blender kept trying the 5 lamps that never reach a cassette: the white shells sparkled from picture to picture (28 Dec 2026).
  blender -b <packed.blend> -y --python lamp_each_v1.py -- <new.blend>"""
import bpy, sys
from mathutils import Vector
new = sys.argv[sys.argv.index("--") + 1]; s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
bodies = [o for o in s.objects if o.name.startswith("Cas_body")]; keys = sorted((o for o in s.objects if o.type == "LIGHT" and o.name.startswith("ACV_light_key")), key=lambda o: o.name); used = []
def tree(o): return [o] + [q for c in o.children for q in tree(c)]
for k in keys:
    m = k.matrix_world; d = m.to_quaternion() @ Vector((0, 0, -1)); p = m.translation; b = min(bodies, key=lambda q: abs((q.matrix_world.translation - p).cross(d).length)); used.append(b.name); root = b.parent
    c = bpy.data.collections.new("LL_" + k.name)
    for o in tree(root):
        if o.type in ("MESH", "CURVE", "FONT"): c.objects.link(o)
    c.objects.link(s.objects["Table_top"]); k.light_linking.receiver_collection = c; print("LINK", k.name, "->", root.name, len(c.objects), "things")
assert len(set(used)) == len(keys), used
bpy.ops.wm.save_as_mainfile(filepath=new, compress=True, copy=True); print("SAVED", new)
