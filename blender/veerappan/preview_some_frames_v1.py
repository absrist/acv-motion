# only some frames of a small preview: blender -b <scene.blend> -y --python few.py -- <out prefix> "a-b/step,c-d/step"     (frames on disk are skipped)
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; F = []
for q in a[1].split(","): r, _, st = q.partition("/"); x, _, y = r.partition("-"); F += list(range(int(x), int(y or x) + 1, int(st or 1)))
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100; r.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .08; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; r.use_motion_blur = False; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; n = 0
for f in F:
    o = f"{a[0]}{f:04d}.png"
    if os.path.exists(o) and os.path.getsize(o) > 1000: continue
    sc.frame_set(f); r.filepath = o; bpy.ops.render.render(write_still=True); n += 1
print("[few] DONE", n, "new of", len(F), flush=True)
