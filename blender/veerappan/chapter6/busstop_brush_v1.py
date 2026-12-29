"""XI S06, the 4 things: the shoe brush lay with the box's handle running through it (30 Dec). Now it lies inside the box, in front of the handle, its wooden back a bit above the rim.
  blender -b renders/final/CH11_S06_bus-stop_v2.blend -y --python chapter6/busstop_brush_v1.py -- <out.blend>"""
import bpy, sys, math
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view as wc
O = bpy.data.objects; sc = bpy.context.scene; out = sys.argv[sys.argv.index("--") + 1]
bb = lambda n: [O[n].matrix_world @ Vector(c) for c in O[n].bound_box]; g, f, b, fl = bb("ACV_thing_cb_grip"), bb("ACV_thing_cb_f"), bb("ACV_thing_cb_b"), bb("ACV_thing_cb_in")
x = sum(p.x for p in g) / 8; y0 = max(p.y for p in f); y1 = min(p.y for p in g); floor = max(p.z for p in fl); rim = max(p.z for p in f)
half = .026 + .085 * math.sin(.07); y = (y0 + y1) / 2; print("room in front of the handle", round(y1 - y0, 4), "needed", round(2 * half, 4)); assert y1 - y0 > 2 * half
mt = Matrix.Translation((x - .035, y, floor + .0325)) @ Matrix.Rotation(.07, 4, "Z")
for n in ("ACV_thing_brush0", "ACV_thing_bristle0"): O[n].matrix_world = mt
bpy.context.view_layer.update(); top = max(p.z for p in bb("ACV_thing_brush0")); print("back above the rim", round(top - rim, 4), "under the handle's lower edge", round(min(p.z for p in g) - top, 4))
see = []
for k in range(sc.frame_start, sc.frame_end + 1):
    for s in (0, .5):
        sc.frame_set(k, subframe=s); q = [wc(sc, sc.camera, p) for p in bb("ACV_thing_brush0") + g + f]
        if any(-.06 < c.x < 1.06 and -.06 < c.y < 1.06 and c.z > 0 for c in q) or (min(c.x for c in q) < 0 < 1 < max(c.x for c in q)): see.append(k); break
print("the box is in the picture", see[0], "to", see[-1], len(see)); sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("SAVED", out)
