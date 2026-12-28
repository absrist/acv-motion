"""The film's last picture (Ending S13) in 2 layers of light, so the voice sets the times (PC, 27 Dec 2026). Version 2 (29 Dec): the brass lamp has a light of its own; by day the lamp isn't in the picture.
  blender -b ENDING_S13_temple-flame_v1.blend -y --python flame_layers_v1.py -- <folder> day                        1 picture: the temple by day, no flame (192 samples)
  blender -b ENDING_S13_temple-flame_v1.blend -y --python flame_layers_v1.py -- <folder> flame <first> <last>       only what the flame lights, everything else black (frames 268 to 986)
Both are written as EXR in scene light (no view transform). Light adds up: picture = day x how much day is left + flame. flame_comp_v1.py does that and puts the film's look on it (AgX).
The flame moves in whole rounds of about 67 frames between 355 and 712: rounds can be cut out or repeated there. Frames on disk are skipped; VEER_STOP = stop switch."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out, kind = a[0], a[1]; s = bpy.context.scene; os.makedirs(out, exist_ok=True)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX" if os.name == "nt" else "METAL"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
s.cycles.device = "GPU"; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.render.use_persistent_data = True; s.render.use_motion_blur = kind == "flame"
if kind == "day":
    for o in s.objects:
        if o.name.startswith(("ACV_flame", "ACV_brass_lamp", "ACV_brass_plate", "ACV_lantern_halo_fl")): o.hide_render = True
if kind == "flame":      # the day goes out completely: sun, sky, the lit air. Only the flame, its lamp and its 2 glows stay
    n = 0
    for l in bpy.data.lights:
        if not l.name.startswith("ACV_flame_lamp"): l.animation_data_clear(); l.energy = 0; n += 1
    for m in bpy.data.materials:
        if m.name in ("ACV_flame_hot", "ACV_lantern_halo_fl1", "ACV_lantern_halo_fl2") or not m.node_tree: continue
        m.node_tree.animation_data_clear()
        for k in m.node_tree.nodes:
            if k.type == "EMISSION" and not k.inputs[1].links: k.inputs[1].default_value = 0; n += 1
    w = s.world.node_tree; w.animation_data_clear()
    for k in w.nodes:
        if k.type == "BACKGROUND": k.inputs[1].default_value = 0; n += 1
    from mathutils import Vector; s.frame_set(400); c = bpy.data.objects["ACV_flame_root"].matrix_world.translation.copy(); far = 0      # what stands more than 9 m away gets no light a viewer could see: out, 3 times faster
    for o in s.objects:
        if o.type not in ("MESH", "CURVE", "EMPTY") or o.name.startswith(("ACV_flame", "ACV_brass", "ACV_lantern")): continue
        b = [o.matrix_world @ Vector(q) for q in o.bound_box]; lo = [min(q[i] for q in b) for i in range(3)]; hi = [max(q[i] for q in b) for i in range(3)]; d = Vector([max(lo[i] - c[i], 0, c[i] - hi[i]) for i in range(3)]).length
        if d > float(os.environ.get("NEAR", "9")): o.hide_render = True; far += 1
    print("DARK", n, "far things out", far, "of", len(s.objects), flush=True)
im = s.render.image_settings
if hasattr(im, "media_type"): im.media_type = "IMAGE"
im.file_format = "OPEN_EXR"; im.color_mode = "RGB"; im.color_depth = "16"; im.exr_codec = "ZIP"; s.cycles.samples = 192 if kind == "day" else int(os.environ.get("SMP", "96")); s.cycles.adaptive_threshold = float(os.environ.get("NOISE", ".02"))
s.render.resolution_percentage = int(os.environ.get("PCT", "100"))
if kind == "flame" and os.environ.get("BOX", "1") == "1":      # the flame's light reaches only the porch, the steps and the ground before them: x 400 to 1560, y 330 to 1080 of 1920x1080. The rest of the file stays black
    r = s.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 400 / 1920, 1560 / 1920, 0, 750 / 1080
if os.environ.get("PART"):      # only a small part of the picture again, "x0 y0 x1 y1" as parts of it, y from the top; flame_paste_v1.py puts it into the finished layers
    r = s.render; x0, y0, x1, y1 = map(float, os.environ["PART"].split()); r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
if os.environ.get("BLUR") == "0": s.render.use_motion_blur = False
def whole(q): return os.path.exists(q) and os.path.getsize(q) > (900 if os.environ.get("PART") else 20000)
for f in ([1] if kind == "day" else range(int(a[2]), int(a[3]) + 1)):
    if os.environ.get("VEER_STOP") and os.path.exists(os.environ["VEER_STOP"]): print("STOPPED before", f, flush=True); break
    q = f"{out}/{kind}_{f:04d}.exr"
    if whole(q): continue
    s.frame_set(f); s.render.filepath = q + ".part.exr"; bpy.ops.render.render(write_still=True); os.replace(q + ".part.exr", q); print("FRAME", f, flush=True)
print("DONE", flush=True)
