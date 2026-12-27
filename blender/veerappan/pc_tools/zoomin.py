"""zoomin.py: a small part of 1 picture, rendered larger than it will ever be seen (to see what a dark spot really is)
  blender -b scene.blend -y --python zoomin.py -- OUT.png FRAME x0 y0 x1 y1 SCALE [samples]      x, y in 1080p pixels from the top left; SCALE 4 = 4 times larger. env CPU=1"""
import bpy, sys, os
O, F, x0, y0, x1, y1, K, *S = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r = sc.render; x0, y0, x1, y1, K = (float(v) for v in (x0, y0, x1, y1, K))
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, int(100 * K); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
r.use_motion_blur = False; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.filepath = O; sc.cycles.samples = int(S[0]) if S else 48
if os.environ.get("CPU"): sc.cycles.device = "CPU"
else: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"
sc.frame_set(int(F)); bpy.ops.render.render(write_still=True); print("ZOOM", O)
