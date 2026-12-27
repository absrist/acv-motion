"""Which light makes the sparks on the wet shirts? The same 3 pictures, each time with something switched off."""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; x0, y0, x1, y1 = map(int, a[1:5]); F = [int(q) for q in a[5].split(",")]; W = a[6].split(","); s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.use_border = r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; r.use_persistent_data = True; r.image_settings.color_depth = "8"
glow = [(m, n, n.inputs[1].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "EMISSION" and n.inputs[1].default_value > 0]
lamps = [o for o in s.objects if o.type == "LIGHT" and not o.hide_render]; mine = ("ACV_key", "ACV_L_tube_five", "ACV_L_five")
B = [n for m in bpy.data.materials if m.name.startswith("PPL_") and m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
def shoot(tag):
    for f in F: s.frame_set(f); r.filepath = f"{out}{tag}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
    print("DONE", tag, flush=True)
for w in W:
    if w == "base": shoot(w)
    if w == "noglow":
        for m, n, v in glow: n.inputs[1].default_value = 0
        shoot(w)
        for m, n, v in glow: n.inputs[1].default_value = v
    if w.startswith("no:"):
        L = [o for o in lamps if o.name == w[3:]]
        for o in L: o.hide_render = True
        shoot(w[3:])
        for o in L: o.hide_render = False
    if w == "onlymine":
        for o in lamps:
            if o.name not in mine: o.hide_render = True
        shoot(w)
        for o in lamps: o.hide_render = False
    if w == "dry":
        K = [(n, k, n.inputs[k].default_value, [l.from_socket for l in n.inputs[k].links]) for n in B for k in ("Specular IOR Level", "Coat Weight")]
        for n, k, v, l in K:
            for q in list(n.inputs[k].links): n.id_data.links.remove(q)
            n.inputs[k].default_value = 0
        shoot(w)
        for n, k, v, l in K:
            n.inputs[k].default_value = v
            for q in l: n.id_data.links.new(q, n.inputs[k])
    if w == "clamp1": s.cycles.sample_clamp_indirect = 1; shoot(w); s.cycles.sample_clamp_indirect = 10
    if w == "nogloss": g = s.cycles.glossy_bounces; s.cycles.glossy_bounces = 0; shoot(w); s.cycles.glossy_bounces = g
    if w == "smp384": s.cycles.samples = 384; s.cycles.adaptive_threshold = .02; shoot(w); s.cycles.samples = 96; s.cycles.adaptive_threshold = .05
    if w in ("sampnone", "sampnone_nodiff", "sampfront"):
        old = {m.name: m.cycles.emission_sampling for m, n, v in glow}
        for m, n, v in glow: m.cycles.emission_sampling = "NONE"
        obs = [o for o in s.objects if o.type == "MESH" and any(k.material and k.material.name in old for k in o.material_slots)]; print("GLOW OBJECTS", [(o.name, [k.material.name for k in o.material_slots if k.material][:3]) for o in obs][:20], flush=True)
        if w.endswith("nodiff"):
            for o in obs: o.visible_diffuse = False
        shoot(w)
        for m, n, v in glow: m.cycles.emission_sampling = old[m.name]
        for o in obs: o.visible_diffuse = True
    if w == "allgloss0":
        for m, n, v in glow: m.cycles.emission_sampling = "NONE"
        s.cycles.sample_clamp_indirect = 3; shoot(w); s.cycles.sample_clamp_indirect = 10
