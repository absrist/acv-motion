# air_match_v1.py -- <out_prefix> <mode mist|sky|none> <frames ...> : makes the mist and the sky at the horizon the same colour. mist = the mist takes the sky's colour, sky = the sky's low colour takes the mist's. Stills 960x540; env SAVE=<file.blend> saves the scene
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out, mode, fr = a[0], a[1], [int(x) for x in a[2:]]; s = bpy.context.scene; w = s.world.node_tree
mx = next(n for n in w.nodes if n.type == "MIX"); bg = next(n for n in w.nodes if n.type == "BACKGROUND"); low = list(mx.inputs[6].default_value)[:3]; k = bg.inputs[1].default_value; K = float(os.environ.get("K", ".95"))
air = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.label == "ACV_air"]
anim = [d.name for d in [w] + [m.node_tree for m in bpy.data.materials if m.use_nodes] if d.animation_data and d.animation_data.action]
print("AIRFIX", len(air), "mist nodes; animated:", anim[:6], "low", [round(x, 3) for x in low], "k", round(k, 3))
if mode == "mist":
    for n in air: n.inputs[0].default_value = (*[c * K for c in low], 1); n.inputs[1].default_value = k
if mode == "sky": c = air[0].inputs[0].default_value; st = air[0].inputs[1].default_value; mx.inputs[6].default_value = (*[c[i] * st / k / K for i in range(3)], 1)
if mode == "both":       # one new colour for both: the mist's hue, M times as bright as the old mist
    M = float(os.environ.get("M", ".62")); c = air[0].inputs[0].default_value; st = air[0].inputs[1].default_value; new = [c[i] * st / k * M for i in range(3)]; mx.inputs[6].default_value = (*new, 1)
    for n in air: n.inputs[0].default_value = (*[v * K for v in new], 1); n.inputs[1].default_value = k
if os.environ.get("MOST"):      # 1 = the last hills and the bare horizon vanish wholly in the mist: no line across an empty sky
    for n in air:
        for l in n.outputs[0].links:
            f = l.to_node.inputs[0]
            if f.links and f.links[0].from_node.type == "MAP_RANGE": f.links[0].from_node.inputs[4].default_value = float(os.environ["MOST"])
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"], compress=True)
if fr:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"; s.cycles.denoising_use_gpu = True; s.cycles.samples = int(os.environ.get("SMP", "32")); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 960, 540, 100; s.render.use_motion_blur = False; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "8"
    for f in fr: s.frame_set(f); s.render.filepath = "%s_%d.png" % (out, f); bpy.ops.render.render(write_still=True)
print("AIRFIX DONE", flush=True)
