"""a small look at the whole move, on the graphics card: every 6th frame, 640x360. blender -b X.blend --python preview_move.py -- <folder>"""
import bpy, sys, os
F = sys.argv[-1]; os.makedirs(F, exist_ok=True); p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
sc = bpy.context.scene; sc.cycles.device = "GPU"; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100; sc.cycles.samples = 24; sc.render.use_persistent_data = True; sc.render.image_settings.color_depth = "8"; e = sc.frame_end
for i, f in enumerate(list(range(1, e, 6)) + [e]): sc.frame_set(f); sc.render.filepath = f"{F}/p_{i:03d}.png"; bpy.ops.render.render(write_still=True)
