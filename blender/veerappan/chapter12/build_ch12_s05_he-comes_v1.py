"""CH12 S05 with people (PC, 27 Dec 2026): "Then Veerappan comes." He walks out of the dark to the open doors, 3 men with him. Deep red = Veerappan, his colour in the whole film; the others dark. From behind, no face.
The Mac's scene CH12_S05_drive-off_v3 (packed copy) with 4 figures in it; its light, doors and drive stay.
  blender -b <CH12_S05_drive-off_v3.blend> -y --python build_ch12_s05_he-comes_v1.py -- <out.blend> <still.png> <samples> [w h] [frame]"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, "figures")]
import people3d as PP, walk3d as W
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); FR = int(A[5]) if len(A) > 5 else 40; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[comes]", *a, flush=True); sc.frame_set(FR)
g = bpy.data.objects["ACV_ve_near"] if "ACV_ve_near" in bpy.data.objects else bpy.data.objects["ACV_ve_land"]
def gz(x, y): ok, p, _, _ = g.ray_cast(g.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (g.matrix_world @ p).z if ok else 0.0
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); men = []
for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.80, "red", E("VX_", "-.30"), E("VY_", "-4.05"), .12, False), ("a", "gang-blanket", 1.70, "gang_dark", -1.55, -5.35, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", .78, -5.15, .86, True), ("c", "man-lungi", 1.68, "gang_dark", 2.05, -5.75, .34, False)):
    f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, lk); f.location = (x, y, gz(x, y) - .01); f.rotation_euler.z = math.atan2(x + .35, 9)
    if gun: PP.rifle(f, coll=col)
    W.walk(f, start=(x, y), frames=(1, 96), phase=ph); men.append(f); log(n, [round(v, 2) for v in f.location])
f0 = sc.frame_current; sc.frame_set(1)      # they are at the places above at frame FR, not at frame 1
for f in men: d = f.matrix_world.translation.copy(); sc.frame_set(FR); q = f.matrix_world.translation.copy(); sc.frame_set(1); dl = d - q; [setattr(kp, "co", (kp.co[0], kp.co[1] + dl[fc.array_index])) or setattr(kp, "handle_left", (kp.handle_left[0], kp.handle_left[1] + dl[fc.array_index])) or setattr(kp, "handle_right", (kp.handle_right[0], kp.handle_right[1] + dl[fc.array_index])) for fc in W.curves(f.animation_data.action) if fc.data_path == "location" and fc.array_index < 2 for kp in fc.keyframe_points]
sc.frame_set(FR); lead = men[0]; only = bpy.data.collections.new("LL_red"); [only.objects.link(o) for o in lead.children]
for nm, at, e, s in (("back", (1.5, -7.6, 2.6), E("RED", "11"), .9), ("side", (-2.4, -4.6, 2.2), E("RED2", "5"), .6)):      # a little light only for him, or his red goes black against the van
    l = bpy.data.lights.new("ACV_red_" + nm, "AREA"); l.energy = e; l.size = s; l.color = (1.0, .80, .72); o = bpy.data.objects.new("ACV_red_" + nm, l); col.objects.link(o); o.location = at; o.rotation_euler = (Vector((lead.location.x, lead.location.y, 1.2)) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); o.light_linking.receiver_collection = only; o.visible_camera = False; o.visible_volume_scatter = False
cam = sc.camera; cam.animation_data_clear(); [cam.constraints.remove(c) for c in list(cam.constraints)]; cam.parent = None; cam.location = (E("CX", "1.75"), E("CY", "-10.3"), E("CZ", "1.50")); look = Vector((E("LX", "-.10"), -2.5, E("LZ", "1.30"))); cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.animation_data_clear(); cam.data.lens = E("LENS", "36"); cam.data.dof.focus_object = None; cam.data.dof.focus_distance = (lead.matrix_world.translation - cam.location).length; cam.data.dof.aperture_fstop = E("FST", "3.2")
sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.filepath = STILL; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True); bpy.ops.render.render(write_still=True); log("RENDERED", STILL)
