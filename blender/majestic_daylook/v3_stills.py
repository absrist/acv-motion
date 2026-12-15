"""Stills of the v3 scene.

blender -b CH01_majestic_blender_v3.blend --python v3_stills.py -- <out_dir> <tag> <percent> <samples> <frames,...> [detail]
Frames are shot frames; 'detail' adds a low oblique close-up over a main road near the bus station
and one of the station from the south-east (same as v2's detail still).
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out, tag, pct, samples, frames = argv[0], argv[1], int(argv[2]), int(argv[3]), [int(f) for f in argv[4].split(",") if f]
detail = len(argv) > 5 and argv[5] == "detail"
os.makedirs(out, exist_ok=True)

sc = bpy.context.scene
cp = bpy.context.preferences.addons["cycles"].preferences
GPU = "METAL" if sys.platform == "darwin" else "OPTIX"
cp.compute_device_type = GPU
cp.get_devices()
for d in cp.devices:
    d.use = d.type == GPU
sc.cycles.device = "GPU"
sc.cycles.samples = samples
sc.render.resolution_percentage = pct
sc.render.use_persistent_data = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "8"

for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"{tag}_f{f:03d}.png")
    bpy.ops.render.render(write_still=True)

if detail:
    sc.frame_set(1)
    cam_d = bpy.data.cameras.new("v3_detail")
    cam_d.lens = 30
    ob = bpy.data.objects.new("v3_detail", cam_d)
    sc.collection.objects.link(ob)
    sc.camera = ob
    centre = Vector((100, 184, 0))
    best = None
    splines = [s for n in ("ACV_v3_line_primary", "ACV_v3_line_primary_oneway")
               if bpy.data.objects.get(n) for s in bpy.data.objects[n].data.splines]
    for s in splines:
        pts = [Vector(p.co[:3]) for p in s.points]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if (b - a).length < 25:
                continue
            m = (a + b) / 2
            d = (Vector((m.x, m.y, 0)) - centre).length
            if 120 < d < 260 and (best is None or d < best[0]):
                best = (d, m, (b - a).normalized())
    _, m, t = best
    side = Vector((-t.y, t.x, 0))
    shots = {
        "road": (m + side * 26 - t * 34 + Vector((0, 0, 16)), m + t * 18),
        "station": (Vector((150, 20, 70)), Vector((96, 170, 0))),
    }
    for name, (eye, look) in shots.items():
        ob.location = eye
        ob.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = 30 if name == "road" else 28
        sc.render.filepath = os.path.join(out, f"{tag}_detail_{name}.png")
        bpy.ops.render.render(write_still=True)
print("STILLS DONE")
