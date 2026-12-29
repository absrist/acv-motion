"""Small pictures of what loose_leaves.py found:  blender -b scene.blend -y --python loose_look.py -- <out prefix> FRAME X Y [FRAME X Y ...]      480x300 pixels round each spot (1080p), 32 samples, GPU"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; L = [tuple(map(int, a[i:i + 3])) for i in range(1, len(a) - 2, 3)]; s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_percentage = 100; r.use_border = r.use_crop_to_border = True; r.use_persistent_data = True; s.cycles.samples = 32; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.transparent_max_bounces = 128; s.cycles.volume_biased = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
W, H = r.resolution_x, r.resolution_y; k = W / 1920
for f, x, y in L:
    x0 = min(max(0, x - 240), 1440); y0 = min(max(0, y - 150), 780); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, (x0 + 480) / 1920, 1 - (y0 + 300) / 1080, 1 - y0 / 1080
    s.frame_set(f); r.filepath = "%s_%04d_%04d_%04d.png" % (out, f, x, y); bpy.ops.render.render(write_still=True); print("LOOK", r.filepath, flush=True)
