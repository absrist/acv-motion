"""Old against new sampling: the same pictures at real quality, half size. -- <prefix> f,f,f base|none [percent]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]; out, F, W = a[0], [int(q) for q in a[1].split(",")], a[2].split(","); s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_percentage = int(a[3]) if len(a) > 3 else 50; r.use_border = False
s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
M = [m for m in bpy.data.materials if m.node_tree and m.cycles.emission_sampling != "NONE" and any((n.type == "EMISSION") or (n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].links or n.inputs["Emission Strength"].default_value > 0)) for n in m.node_tree.nodes)]
old = {m.name: m.cycles.emission_sampling for m in M}
for w in W:
    for m in M: m.cycles.emission_sampling = "NONE" if w == "none" else old[m.name]
    T = []
    for i, f in enumerate(F): r.use_persistent_data = i < len(F) - 1; s.frame_set(f); r.filepath = f"{out}_{w}_{f:04d}.png"; t = time.time(); bpy.ops.render.render(write_still=True); T.append(round(time.time() - t, 1))
    print("AB", w, "seconds", T, flush=True)
