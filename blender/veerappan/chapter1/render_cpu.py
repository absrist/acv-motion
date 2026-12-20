"""CPU render (while another chat uses the GPU). Blender -b <blend> --python render_cpu.py -- <out_prefix> <frames> [samples] [threads]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, fr = a[0], a[1]
s = bpy.context.scene; s.cycles.device = "CPU"
if len(a) > 2: s.cycles.samples = int(a[2])
s.render.threads_mode = "FIXED"; s.render.threads = int(a[3]) if len(a) > 3 else 6
frames = range(s.frame_start, s.frame_end + 1) if fr == "all" else [int(x) for x in fr.split(",")]
for f in frames:
    path = f"{out}{f:04d}.png"
    if os.path.exists(path) and os.path.getsize(path) > 0: continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True)
