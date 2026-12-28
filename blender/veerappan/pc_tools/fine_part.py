# region.py: a fine part of 1 picture:  blender -b scene.blend -y --python region.py -- <out.png> <frame> <x0> <y0> <x1> <y1> (parts of the picture, y from the top) <full width in px> [samples]
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; o, f = a[0], int(a[1]); x0, y0, x1, y1 = map(float, a[2:6]); w = int(a[6]); n = int(a[7]) if len(a) > 7 else 96; s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
k = w / r.resolution_x; r.resolution_y = round(r.resolution_y * k); r.resolution_x = w; r.resolution_percentage = 100; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
s.cycles.device = "GPU"; s.cycles.samples = n; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; r.use_motion_blur = False; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"; r.image_settings.color_mode = "RGB"; r.filepath = o; s.frame_set(f); bpy.ops.render.render(write_still=True); print("REGION", o, r.resolution_x, r.resolution_y, flush=True)
