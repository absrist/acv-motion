# two.py -- <out prefix> <frame> <frame> ... : 1280x720, 40 samples on the graphics card, with the scene's own motion blur off; pictures on disk are skipped
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r = sc.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100; sc.cycles.samples = 40; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; r.use_motion_blur = False; r.use_persistent_data = True; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93; r.image_settings.color_mode = "RGB"
for f in a[1:]:
    o = f"{a[0]}_{int(f):04d}.jpg"
    if os.path.exists(o): continue
    sc.frame_set(int(f)); r.filepath = o; bpy.ops.render.render(write_still=True); print("[two]", o, flush=True)
