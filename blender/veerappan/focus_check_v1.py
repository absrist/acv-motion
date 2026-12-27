"""focus_check_v1.py : where the camera's focus lies, and how far away the named things are. Finds a sharp bench behind a blurred bell (XI S06, 27 Dec 2026: 22 cm off).
blender -b scene.blend -y --python focus_check_v1.py -- bell,bag,bowl 30 90 150   (parts of object names, then frames)"""
import bpy, sys, mathutils
from bpy_extras.object_utils import world_to_camera_view as w2c
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; c = s.camera; W = a[0].split(",")
for f in map(int, a[1:]):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ce = c.evaluated_get(dg); inv = ce.matrix_world.inverted(); o = c.data.dof.focus_object; d = -(inv @ o.evaluated_get(dg).matrix_world.translation).z if o else c.data.dof.focus_distance; r = []
    for ob in s.objects:
        if ob.type in ("MESH", "CURVE") and any(w in ob.name for w in W):
            P = [ob.evaluated_get(dg).matrix_world @ mathutils.Vector(v) for v in ob.bound_box]; q = w2c(s, ce, sum(P, mathutils.Vector()) / 8)
            if 0 < q.x < 1 and 0 < q.y < 1: r.append((abs(q.z - d), "%s %.2f m%s" % (ob.name, q.z, "" if abs(q.z - d) < .06 * d else "  <-- %.2f m %s the focus" % (abs(q.z - d), "before" if q.z < d else "behind"))))
    print("FOCUS frame", f, "at %.2f m, f/%.1f, lens %.0f |" % (d, c.data.dof.aperture_fstop, c.data.lens), " ; ".join(t for _, t in sorted(r)[:10]), flush=True)
