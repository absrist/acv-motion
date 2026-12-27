"""-- <out prefix> <root object> <frames a,b,c> [samples] : the whole man cut out at 1080p, GPU"""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view as W2
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, rn = a[:2]; F = [int(x) for x in a[2].split(",")]; smp = int(a[3]) if len(a) > 3 else 48; s = bpy.context.scene; r = s.render; o = bpy.data.objects[rn]; h = float(o["height"])
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.samples = smp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .06; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; r.use_motion_blur = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.use_border = r.use_crop_to_border = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.use_persistent_data = True
for f in F:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(dg).matrix_world; q = [W2(s, s.camera, m @ Vector((x * h, y * h, z * h))) for x in (-.24, .24) for y in (-.2, .2) for z in (-.02, 1.03)]
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(min(v.x for v in q), 0), min(max(v.x for v in q), 1), max(min(v.y for v in q), 0), min(max(v.y for v in q), 1); r.filepath = f"{out}{f:04d}.png"; bpy.ops.render.render(write_still=True); print("[mc]", f, flush=True)
