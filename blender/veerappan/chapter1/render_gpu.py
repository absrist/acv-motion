"""Render a frame range on any machine. Blender -b <blend> --python render_gpu.py -- <out_prefix> <first> <last> [samples] [device]
device: OPTIX (PC 3060), METAL (Mac), CPU. Skips frames already on disk (resumable)."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2]); smp = int(a[3]) if len(a) > 3 else 0; dev = a[4] if len(a) > 4 else "OPTIX"
s = bpy.context.scene
if dev == "CPU": s.cycles.device = "CPU"
else:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = dev; p.get_devices()
    for d in p.devices: d.use = d.type != "CPU"
    s.cycles.device = "GPU"
if smp: s.cycles.samples = smp
s.render.use_persistent_data = True
for f in range(f0, f1 + 1):
    path = f"{out}{f:04d}.png"
    if os.path.exists(path) and os.path.getsize(path) > 0: continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
print("LANE DONE", flush=True)
