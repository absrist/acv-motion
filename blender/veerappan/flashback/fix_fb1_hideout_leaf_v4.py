"""FB1-S06 hut v4 (2026-12-22): the two leaf sprigs in front of the right log pile go (user, on review cut v3:
"There's a leaf on the frame in the middle(sandal hut)"). They are ACV_leafcard_2 and _3, 1.5-1.8 m from the lens; both have
left the frame by frame 210. They are only hidden from the camera, so light and shadow stay exactly as they were and the new
frames 1-210 join the finished frames 211-384 of v3 without a jump. Nothing else changes; v3 is not touched.
  blender -b fb1_hideout_v3.blend --python fix_fb1_hideout_leaf_v4.py -- fb1_hideout_v4.blend"""
import bpy, os, sys
from bpy_extras.object_utils import world_to_camera_view as w2c
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); s = bpy.context.scene
last = {}
for nm in ("ACV_leafcard_2", "ACV_leafcard_3"):
    ob = bpy.data.objects[nm]
    for f in range(1, 385):
        s.frame_set(f); q = [w2c(s, s.camera, ob.matrix_world @ v.co) for v in ob.data.vertices]
        if min(p.z for p in q) > 0 and max(p.x for p in q) > 0 and min(p.x for p in q) < 1 and max(p.y for p in q) > 0 and min(p.y for p in q) < 1: last[nm] = f
    ob.visible_camera = False
s.frame_set(1)
print("LAST FRAME IN VIEW", last, "size", s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, "samples", s.cycles.samples)
assert max(last.values()) <= 210, last
bpy.ops.wm.save_as_mainfile(filepath=out); print("SAVED", out)
