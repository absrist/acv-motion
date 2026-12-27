"""A part of the picture at real full quality (same settings as the render loop: noise .05, blur, cleaning), for many frames.
  blender -b <packed.blend> -y --python region.py -- <out prefix> x0 y0 x1 y1 f,f,f [samples]   (1080p pixels from the top left)"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; x0, y0, x1, y1 = map(int, a[1:5]); F = [int(q) for q in a[5].split(",")]; s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.use_border = r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; r.use_persistent_data = True; r.image_settings.color_depth = "8"
if len(a) > 6: s.cycles.samples = int(a[6])
print("SMP", s.cycles.samples, "BLUR", r.use_motion_blur, r.motion_blur_shutter, flush=True)
for f in F: s.frame_set(f); r.filepath = f"{out}{f:04d}.png"; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
