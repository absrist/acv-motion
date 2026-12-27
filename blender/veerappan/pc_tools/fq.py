import bpy, os, time
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s = bpy.context.scene; s.cycles.device = "GPU"; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; s.render.image_settings.color_depth = "8"
for f in [int(v) for v in os.environ["FR"].split(",")]: t = time.time(); s.frame_set(f); s.render.filepath = os.environ["OUTP"] + f"{f:04d}.png"; bpy.ops.render.render(write_still=True); print("[fq]", os.path.basename(s.render.filepath), round(time.time() - t, 1), "s", flush=True)
