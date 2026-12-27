"""Every near head of a scene, cut out at full size and full quality: is it a clean black outline, or does a lamp catch a cheek?
blender -b scene.blend -y --python head_look_v1.py -- <out prefix> [at most n heads] [smallest height in px at 1080p]      (every 12th frame is measured, each head is rendered at its largest and at 1 other time)"""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view as W2
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; most = int(a[1]) if len(a) > 1 else 5; small = float(a[2]) if len(a) > 2 else 45; s = bpy.context.scene; r = s.render; nm = os.path.basename(bpy.data.filepath)[:-6]
men = [o for o in s.objects if "height" in o.keys() and not o.name.startswith("PROTO")]; R = {o.name: [] for o in men}; F = list(range(s.frame_start, s.frame_end + 1, 12))
for f in F:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in men:
        h = float(o["height"]); m = o.evaluated_get(dg).matrix_world; q = [W2(s, s.camera, m @ Vector((x * h, y * h, z * h))) for x in (-.07, .07) for y in (-.08, .10) for z in (.84, 1.01)]
        if min(v.z for v in q) < .15: continue
        x0, x1, y0, y1 = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q); vis = max(0, min(x1, 1) - max(x0, 0)) * max(0, min(y1, 1) - max(y0, 0)) / max(1e-9, (x1 - x0) * (y1 - y0))
        if vis > .75 and (y1 - y0) * 1080 >= small: R[o.name].append(((y1 - y0) * 1080, f, x0, x1, y0, y1))
B = sorted(((max(v), k, v) for k, v in R.items() if v), reverse=True)[:most]; print("[head]", nm, len(men), "figures, near heads:", [(k, round(b[0]), b[1]) for b, k, _ in B])
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.samples = 64; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; r.use_motion_blur = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.use_border = r.use_crop_to_border = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.use_persistent_data = True
for b, k, v in B:
    far = max(v, key=lambda t: (abs(t[1] - b[1]) > 40) * t[0]); S = [b] + ([far] if abs(far[1] - b[1]) > 40 else [])
    for hh, f, x0, x1, y0, y1 in S:
        s.frame_set(f); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; H = max(y1 - y0, .06); W = H * 9 / 16
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(cx - W, 0), min(cx + W, 1), max(cy - H, 0), min(cy + H, 1); r.filepath = f"{out}{nm}__{k}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("[head] DONE", nm, flush=True)
