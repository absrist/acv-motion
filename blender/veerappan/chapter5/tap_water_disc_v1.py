"""the water disc in the brass pot stays inside the brass. blender -b tap_v3.blend -y --python this -- <new.blend>"""
import bpy, sys
from mathutils import Vector
p, w = bpy.data.objects["ACV_brass_pot"], bpy.data.objects["ACV_water_pot"]; dg = bpy.context.evaluated_depsgraph_get(); pe = p.evaluated_get(dg); P = [p.matrix_world @ v.co for v in pe.data.vertices]; W = [w.matrix_world @ v.co for v in w.data.vertices]
c = sum(W, Vector()) / len(W); z = c.z; rw = max((v.xy - c.xy).length for v in W); near = [(v.xy - c.xy).length for v in P if abs(v.z - z) < .006]; rp = min(near); print("DISC z %.3f r %.4f, brass there from %.4f to %.4f" % (z, rw, rp, max(near)))
k = (rp - .003) / rw
if k < 1:
    i = w.matrix_world.inverted()
    for v, q in zip(w.data.vertices, W): v.co = i @ Vector((c.x + (q.x - c.x) * k, c.y + (q.y - c.y) * k, q.z))
    if w.data.shape_keys: print("HAS SHAPE KEYS")
print("SCALE %.3f" % k, "ANIM", bool(w.animation_data), [m.type for m in w.modifiers]); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], copy=True); print("SAVED")
