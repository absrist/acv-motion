"""Chosen frames of a scene at full size, for the check before a long render (PC and Mac, 27 Dec 2026): 1920x1080, 64 samples, noise limit .05, no motion blur.
  blender -b scene.blend -y --python full_frame_v1.py -- <out prefix, a full path> [frame or share ...]        .62 = the frame at 62% of the shot (the default), 145 = frame 145"""
import bpy, os, sys, time
o, *F = sys.argv[sys.argv.index("--") + 1:]; assert os.path.isabs(o), "give a full path: Blender puts a relative one in the root of the disk"
s = bpy.context.scene; p = bpy.context.preferences.addons["cycles"].preferences; kind = "METAL" if sys.platform == "darwin" else "OPTIX"; p.compute_device_type = kind; p.get_devices()
for d in p.devices: d.use = d.type == kind
s.cycles.device = "GPU"; s.cycles.denoising_use_gpu = True; s.cycles.samples = int(os.environ.get("SMP", "64")); s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.render.use_motion_blur = False
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "8"
for q in F or [".62"]:
    f = max(1, round(s.frame_end * float(q))) if "." in q else int(q); t = time.time(); s.frame_set(f); s.render.filepath = "%s_%04d.png" % (o, f); bpy.ops.render.render(write_still=True); print("FULL frame %d of %d, %.1f s, %s" % (f, s.frame_end, time.time() - t, s.render.filepath), flush=True)
