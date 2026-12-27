"""-- <prefix> f,f,f way,way ... : the same pictures (half size) with other settings; files <prefix>-<way>_base_####.png"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]; out, F, W = a[0], [int(q) for q in a[1].split(",")], a[2].split(","); s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_percentage = int(a[3]) if len(a) > 3 else 50; r.use_border = False; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
L = [o for o in s.objects if o.type == "LIGHT" and not o.hide_render]; print("LAMPS", [(o.name, o.data.type, round(o.data.energy, 1), round(getattr(o.data, "shadow_soft_size", 0), 3), round(o.data.specular_factor, 2)) for o in L], "clamp", s.cycles.sample_clamp_direct, s.cycles.sample_clamp_indirect, "smp", s.cycles.samples, "glossy filter", s.cycles.blur_glossy, "caustics", s.cycles.caustics_reflective, s.cycles.caustics_refractive, flush=True)
for w in W:
    S0 = (s.cycles.samples, s.cycles.adaptive_threshold); old = [o.data.specular_factor for o in L]; ind, bg = s.cycles.sample_clamp_indirect, s.cycles.blur_glossy
    if w == "s256": s.cycles.samples, s.cycles.adaptive_threshold = 256, .02
    if w == "s96t02": s.cycles.adaptive_threshold = .02
    if w == "spec0":
        for o in L: o.data.specular_factor = 0
    if w == "ind1": s.cycles.sample_clamp_indirect = 1; s.cycles.blur_glossy = 2
    T = []
    for i, f in enumerate(F): r.use_persistent_data = i < len(F) - 1; s.frame_set(f); r.filepath = f"{out}-{w}_base_{f:04d}.png"; t = time.time(); bpy.ops.render.render(write_still=True); T.append(round(time.time() - t, 1))
    print("VAR", w, T, flush=True); s.cycles.samples, s.cycles.adaptive_threshold = S0; s.cycles.sample_clamp_indirect, s.cycles.blur_glossy = ind, bg
    for o, v in zip(L, old): o.data.specular_factor = v
