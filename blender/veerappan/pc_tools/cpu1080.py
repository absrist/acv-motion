import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; sc.cycles.samples = 40; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .08; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = False; sc.cycles.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 10; r.use_motion_blur = a[2] == "blur"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
sc.frame_set(int(a[1])); r.filepath = a[0]; bpy.ops.render.render(write_still=True); print("[cpu]", a, "blur", r.use_motion_blur, "blend saved", bpy.data.filepath)
L = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render]
for o in L: print("   light", o.name, o.data.type, round(o.data.energy, 1), [round(v, 1) for v in o.matrix_world.translation])
