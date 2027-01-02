# 9 small pictures of a scene on the processor, before or beside its full render: blender -b -y scene.blend --python small_preview.py -- OUTFOLDER [WIDTH] [SAMPLES] [frames,comma]   (Mac, 3 Jan 2027)
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; r = s.render; w = int(a[1]) if len(a) > 1 else 800; c = s.cycles; r.engine = "CYCLES"; c.device = "CPU"; c.samples = int(a[2]) if len(a) > 2 else 12; c.use_adaptive_sampling = False; c.use_denoising = True; r.threads_mode = "FIXED"; r.threads = 10; r.use_motion_blur = False
r.resolution_x, r.resolution_y, r.resolution_percentage = w, w * 9 // 16, 100; r.image_settings.file_format = "PNG"; r.use_persistent_data = True; n = s.frame_end
F = [int(x) for x in a[3].split(",")] if len(a) > 3 else [max(1, round(1 + (n - 1) * i / 8)) for i in range(9)]
for i, f in enumerate(F): s.frame_set(f); r.filepath = f"{a[0]}/p_{i}.png"; bpy.ops.render.render(write_still=True); print("PRE", f, flush=True)
