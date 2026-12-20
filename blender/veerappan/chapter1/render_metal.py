"""Render frames on the Mac GPU (Metal). Blender -b <blend> --python render_metal.py -- <out_prefix> <frames: 1,120,240 | all> [samples]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, fr = a[0], a[1]
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = True
s = bpy.context.scene; s.cycles.device = "GPU"
if len(a) > 2: s.cycles.samples = int(a[2])
frames = range(s.frame_start, s.frame_end + 1) if fr == "all" else [int(x) for x in fr.split(",")]
import os
for f in frames:
    path = f"{out}{f:04d}.png"
    if os.path.exists(path) and os.path.getsize(path) > 0: continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True)
