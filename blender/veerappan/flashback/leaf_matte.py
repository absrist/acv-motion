"""A cutout of the leaves for a finished clip, to give its grey trees some green without rendering the picture again (user, 23 Dec: half green trees).
R = how much leaf is seen (mist in front takes some away), G = the tree's own random number (the same one green_leaves() uses) x R.
  blender -b <scene.blend> -y --python leaf_matte.py -- <out_prefix> <first> <last> [step] [percent] [samples]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out, f0, f1 = a[0], int(a[1]), int(a[2]); step = int(a[3]) if len(a) > 3 else 1; pct = int(a[4]) if len(a) > 4 else 100; smp = int(a[5]) if len(a) > 5 else 16
s = bpy.context.scene; dev = "METAL" if sys.platform == "darwin" else "OPTIX"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = dev; p.get_devices()
for d in p.devices: d.use = d.type == dev
s.cycles.device = "GPU"; s.cycles.samples = smp; s.cycles.max_bounces = 1; s.cycles.diffuse_bounces = 0; s.cycles.glossy_bounces = 1; s.cycles.transmission_bounces = 0; s.cycles.volume_bounces = 0; s.cycles.transparent_max_bounces = 48; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.volume_biased = True; s.render.resolution_percentage = pct; s.render.use_persistent_data = True; s.render.use_compositing = False; s.render.use_sequencer = False
s.view_settings.view_transform = "Raw"; s.view_settings.look = "None"; s.view_settings.exposure = 0; s.view_settings.gamma = 1; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.image_settings.color_depth = "8"
for l in bpy.data.lights: l.energy = 0
for w in bpy.data.worlds:
    if w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == "BACKGROUND":
                for k in list(n.inputs["Strength"].links): w.node_tree.links.remove(k)
                n.inputs["Strength"].default_value = 0
miss = []
for im in bpy.data.images:                                     # a scene saved on the other machine: point its pictures at this one
    if im.source != "FILE" or im.packed_file: continue
    q = im.filepath.replace("\\", "/")
    if not os.path.exists(bpy.path.abspath(q)):
        for k in ("ACV-CLAUDE-Tools/", "ACViO/"):
            if k in q:
                r = os.path.join("S:/ACViO" if k == "ACViO/" else os.path.abspath(__file__).replace("\\", "/").split("ACV-CLAUDE-Tools")[0] + "ACV-CLAUDE-Tools", q.split(k, 1)[1])
                if os.path.exists(r): im.filepath = r; im.reload(); break
        else: miss.append(q)
        if not os.path.exists(bpy.path.abspath(im.filepath)): miss.append(q)
print("PICTURES not found:", [os.path.basename(x) for x in set(miss)], flush=True)
leaf = 0
for m in bpy.data.materials:
    if not m.use_nodes: continue
    m.cycles.emission_sampling = "NONE"                      # the leaves light nothing else
    N, L = m.node_tree.nodes, m.node_tree.links; is_leaf = m.name.startswith("ACV_leaf")
    for n in list(N):
        if n.type == "EMISSION":
            for k in list(n.inputs["Strength"].links): L.remove(k)
            n.inputs["Strength"].default_value = 0
        if n.type in ("BSDF_PRINCIPLED", "PRINCIPLED_VOLUME"):
            for k in list(n.inputs["Emission Strength"].links): L.remove(k)
            n.inputs["Emission Strength"].default_value = 0
        if is_leaf and n.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT"):      # both halves of the leaf shine with the same flat light
            oi = N.new("ShaderNodeObjectInfo"); cc = N.new("ShaderNodeCombineColor"); cc.inputs[0].default_value = 1; L.new(oi.outputs["Random"], cc.inputs[1]); leaf += 1
            if n.type == "BSDF_PRINCIPLED":
                for k in list(n.inputs["Emission Color"].links): L.remove(k)
                L.new(cc.outputs[0], n.inputs["Emission Color"]); n.inputs["Emission Strength"].default_value = 1
            else:
                e = N.new("ShaderNodeEmission"); L.new(cc.outputs[0], e.inputs["Color"])
                for k in list(n.outputs[0].links): t = k.to_socket; L.remove(k); L.new(e.outputs[0], t)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True); print("LEAF nodes", leaf, "range", s.frame_start, s.frame_end, s.render.resolution_x, s.render.resolution_y, flush=True)
for f in range(f0, f1 + 1, step):
    if os.environ.get("VEER_STOP") and os.path.exists(os.environ["VEER_STOP"]): print("STOPPED before", f, flush=True); break      # stop switch: ends cleanly between 2 frames
    path = f"{out}{f:04d}.png"
    if os.path.exists(path) and os.path.getsize(path) > 0: continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
