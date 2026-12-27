"""-- <prefix> frame [percent] : the same picture with 3 seeds = pure noise; files <prefix>_base_0001..3.png"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; r = s.render
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; r.resolution_percentage = int(a[2]) if len(a) > 2 else 50; r.use_border = False; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
print("SEED animated:", s.cycles.use_animated_seed, "seed", s.cycles.seed, flush=True); s.frame_set(int(a[1]))
def shoot(tag):
    for k in (1, 2, 3): s.cycles.use_animated_seed = False; s.cycles.seed = 100 * k; r.filepath = f"{a[0]}{tag}_base_{k:04d}.png"; bpy.ops.render.render(write_still=True)
    print("SHOT", tag, flush=True)
if len(a) < 4: shoot("")
else:
    PB = [n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]; lam = {o.name: o for o in s.objects if o.type == "LIGHT"}
    print("MATS", [(n.id_data.name, m.name, round(n.inputs["Subsurface Weight"].default_value, 2), round(n.inputs["Transmission Weight"].default_value, 2), round(n.inputs["Coat Weight"].default_value, 2), round(n.inputs["Roughness"].default_value, 2)) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][:16], flush=True)
    for w in a[3].split(","):
        keep = []
        def put(sock, v):
            keep.append((sock, sock.default_value, [l.from_socket for l in sock.links]))
            for l in list(sock.links): sock.id_data.links.remove(l)
            sock.default_value = v
        for n in PB:
            if w == "sss0": put(n.inputs["Subsurface Weight"], 0)
            if w == "coat0": put(n.inputs["Coat Weight"], 0)
            if w == "matt": put(n.inputs["Specular IOR Level"], 0); put(n.inputs["Coat Weight"], 0)
        hid = [o for k, o in lam.items() if (w == "nomoon" and "oon" in k) or (w == "nokeys" and "key" in k) or (w == "norim" and "rim" in k)]
        for o in hid: o.hide_render = True
        shoot("-" + w)
        for o in hid: o.hide_render = False
        for sock, v, ls in keep:
            sock.default_value = v
            for l in ls: sock.id_data.links.new(l, sock)

