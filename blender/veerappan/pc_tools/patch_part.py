"""Only a small part of finished pictures again, with exactly the loop's quality (16 bit, noise .05, GPU cleaning, blur as in the file, fast mist): blender -b scene.blend -y --python patch.py -- <out prefix> x0 y0 x1 y1 first last   (1080p pixels from the top left). Skips what is there; STOP_PC stops it"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; x0, y0, x1, y1, f0, f1 = map(int, a[1:7]); s = bpy.context.scene; r = s.render; stop = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv/STOP_PC"
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_percentage = 100; assert (r.resolution_x, r.resolution_y) == (1920, 1080); r.use_border = r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.transparent_max_bounces = max(128, s.cycles.transparent_max_bounces); s.cycles.volume_biased = True; r.use_persistent_data = True; r.image_settings.color_depth = "16"
bl = open(bpy.data.filepath + ".blur").read().strip() if os.path.exists(bpy.data.filepath + ".blur") else ""
if bl: r.use_motion_blur = float(bl) > 0; r.motion_blur_shutter = float(bl) or .5; r.motion_blur_position = "START"
print("PATCH samples", s.cycles.samples, "blur", r.use_motion_blur, r.motion_blur_shutter, r.motion_blur_position, flush=True); os.makedirs(os.path.dirname(out), exist_ok=True)
for f in range(f0, f1 + 1):
    q = f"{out}{f:04d}.png"
    if os.path.exists(stop): print("STOPPED before", f, flush=True); break
    if os.path.exists(q) and os.path.getsize(q) > 1000: continue
    s.frame_set(f); r.filepath = q; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
print("PATCH DONE", flush=True)
