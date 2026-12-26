"""The farm at Gajanur by day, about 5 in the evening, end of September (PC, 26 Dec 2026). For CH05_S04 ("And at 5 that evening...") and Chapter VIII D. Runs on the cold open's farm, same camera, new light:
the sun stands about 17 degrees high in the west and sets at about 10 past 6 (worked out in the shot list). Every lamp and the TV are off. Leaves half green, everything else grey and white, warm only from the sun.
    VEER_GPU=1 blender -b ../kidnap/farm/farm_v1.blend -y --python farm_day_v1.py -- <out.png | out.blend> <w> <h> <samples> [camA|camB] [push in m over the shot] [frame]"""
import sys, os, bpy, math, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); sys.path[:0] = [os.path.join(VEER, "chapter3")]
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; W, H, S = (int(v) for v in A[1:4]); CAM = A[4] if len(A) > 4 else "camB"; PUSH = float(A[5]) if len(A) > 5 else 0; FR = int(A[6]) if len(A) > 6 else 1; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene
_a = sys.argv; sys.argv = sys.argv[:1]; import ch03_common as Q; sys.argv = _a
for o in bpy.data.objects:      # all lamps off
    if o.type == "LIGHT": o.data.energy = 0; o.hide_render = True
for n in ("ACV_bulb", "ACV_room_tube", "ACV_room_warm", "ACV_sodium", "ACV_tube", "ACV_tv_screen"):
    m = bpy.data.materials.get(n)
    if m:
        for q in m.node_tree.nodes:
            if q.type == "EMISSION": q.inputs["Strength"].default_value = .02 if "room" in n or "tv" in n else .25; q.inputs["Color"].default_value = (.5, .55, .53, 1); [m.node_tree.links.remove(l) for l in list(q.inputs["Strength"].links)]
DRY = {"ACV_village_ground": ("gravelly_sand", "#5f5c54", "#97938a", .34), "ACV_lane_dirt": ("dry_ground_01", "#66635b", "#a5a196", .40), "ACV_mud_shoulder": ("gravelly_sand", "#54524a", "#8a867c", .34), "ACV_gravel_road": ("gravelly_sand", "#6c6a62", "#a8a59b", .40), "ACV_tar": ("asphalt_02", "#4c4d4a", "#7c7c76", .40), "ACV_fields": ("ms_dried_leaves_sticks", "#4f5440", "#868a68", .5), "ACV_bund": ("ms_dried_leaves_sticks", "#585b49", "#8e8f73", .5), "ACV_sand": ("gravelly_sand", "#7d7a71", "#b4b0a6", .5)}
for n, (tx, lo, hi, sc_) in DRY.items():      # the scene was made wet for the night of the kidnap: here every ground is a dry one
    m = bpy.data.materials.get(n)
    if m: m.user_remap(Q.photo_grey(n + "_dry", tx, lo, hi, (.85, 1), sc_, nstr=.55))
    else: print("no", n)
for m in bpy.data.materials:      # after the rain of July: dry now
    if not m.use_nodes: continue
    for q in m.node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            for k in ("Coat Weight", "Roughness"): [m.node_tree.links.remove(l) for l in list(q.inputs[k].links)]
            q.inputs["Coat Weight"].default_value = 0; q.inputs["Roughness"].default_value = max(q.inputs["Roughness"].default_value, .82)
            if m.name in ("ACV_tile", "ACV_asbestos", "ACV_wall", "ACV_new_paint") and q.inputs["Base Color"].links: mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.42, .38, .34, 1) if "tile" in m.name else (.80, .78, .73, 1); m.node_tree.links.new(q.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], q.inputs["Base Color"])
LOW, TOP, SK = (.74, .70, .60), (.42, .53, .55), E("SKY", ".80"); Q.sky(TOP, LOW, SK, .40)
d = bpy.data.lights.new("ACV_sun", "SUN"); d.energy = E("SUN", "6.0"); d.angle = math.radians(1.0); d.color = (1.0, .80, .55); o = bpy.data.objects.new("ACV_sun", d); sc.collection.objects.link(o); e, a = math.radians(E("ELEV", "17")), math.radians(E("AZ", "262")); v = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
GREEN = {"ACV_leaf_neem": (.62, .80, .42), "ACV_leaf_tamarind": (.60, .78, .42), "ACV_coconut_frond": (.60, .76, .40), "ACV_banana_leaf": (.62, .84, .40), }
for n, g in GREEN.items():
    m = bpy.data.materials.get(n)
    if not m: print("no", n); continue
    N, L = m.node_tree.nodes, m.node_tree.links
    for q in [x for x in N if x.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT")]:
        s = q.inputs["Base Color"] if q.type == "BSDF_PRINCIPLED" else q.inputs["Color"]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*g, 1)
        if s.links: L.new(s.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = s.default_value
        L.new(mx.outputs[2], s)
Q.air([m for m in bpy.data.materials if m.users], E("A0", "45"), E("A1", "420"), .85, tuple(x * E("MIST", ".80") for x in (.70, .66, .57)), SK)
cam = bpy.data.objects[CAM]; sc.camera = cam; sc.frame_start, sc.frame_end = 1, 384
if PUSH:
    p0 = cam.location.copy(); f = cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); cam.animation_data_clear()
    for fr in range(1, 385, 1): u = (fr - 1) / 383; u = u * u * (3 - 2 * u); cam.location = p0 + f * PUSH * u; cam.keyframe_insert("location", frame=fr)
sc.view_settings.exposure = E("EXP", ".30"); r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; c = sc.cycles; c.samples = S; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; sc.frame_set(FR)
if OUT.endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)
else:
    if os.environ.get("VEER_GPU") == "1":
        pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"; pf.get_devices(); c.device = "GPU"
        for q in pf.devices: q.use = q.type == pf.compute_device_type
    r.image_settings.file_format = "PNG"; r.filepath = OUT; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDERED", OUT, "%.1f s" % (time.time() - t))
