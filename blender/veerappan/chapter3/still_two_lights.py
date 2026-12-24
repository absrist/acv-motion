"""1 camera, the light of several moments: the camera stands where it is at frame C, the scene's light (and everything else) is that of frame L. For stills that melt into each other (dusk goes on falling).
  blender -b <file.blend> --python still_two_lights.py -- <out prefix> <C> <L1,L2> <samples> <percent> <wider, e.g. 1.04 = 4 % spare round the frame>      -> <prefix>c0240_l0240.png ..."""
import bpy, sys, os
out, C, Ls, smp, pct, wide = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; C = int(C)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
s.cycles.device = "GPU"; s.cycles.samples = int(smp); s.render.resolution_percentage = int(pct); s.render.use_persistent_data = True; s.render.image_settings.color_depth = "8"
cam = s.camera; s.frame_set(C); bpy.context.view_layer.update(); M = cam.matrix_world.copy(); cam.constraints.clear(); cam.animation_data_clear(); cam.parent = None; cam.matrix_world = M; cam.data.lens /= float(wide)
for L in map(int, Ls.split(",")):
    f = f"{out}c{C:04d}_l{L:04d}.png"
    if os.path.exists(f): continue
    s.frame_set(L); s.render.filepath = f; bpy.ops.render.render(write_still=True); print("STILL", f, flush=True)
