"""CH12 S05 with people (PC, 27 Dec 2026): "Then Veerappan comes." He walks out of the dark to the open doors, 3 men with him. Deep red = Veerappan, his colour in the whole film; the others dark. From behind, no face.
The Mac's scene CH12_S05_drive-off_v3 (packed copy) with 4 figures in it; its light, doors and drive stay.
v2 = the moving shot (216 frames): the camera walks behind him first, his dark red back fills the picture; then it falls back, he goes on into the light of the van, and the 3 men come past us on both sides.
  blender -b <CH12_S05_drive-off_v3.blend> -y --python build_ch12_s05_he-comes_v1.py -- <out.blend> <still.png> <samples> [w h] [frame]"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, "figures")]
import people3d as PP, walk3d as W
sys.path[:0] = [os.path.join(V, k) for k in ("chapter7", "chapter2", "flashback", "chapter3")]; import ch07_cam as MV; FRAMES = 216
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); FR = [int(x) for x in (A[5] if len(A) > 5 else "40").split(",")]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[comes]", *a, flush=True); sc.frame_set(1)
g = bpy.data.objects["ACV_ve_near"] if "ACV_ve_near" in bpy.data.objects else bpy.data.objects["ACV_ve_land"]
def gz(x, y): ok, p, _, _ = g.ray_cast(g.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (g.matrix_world @ p).z if ok else 0.0
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, PP.LOOKS["red"][4]); men = []      # red_soft: less glow at the edges, he is close to the lens
for n, kind, h, lk, x, y, ph, gun, tx, ty in (("veerappan", "leader-tall", 1.80, "red_soft", E("VX_", ".10"), E("VY_", "-10.4"), .12, True, -.35, -3.4), ("a", "gang-blanket", 1.70, "gang_dark", -1.35, -12.3, .55, True, -2.05, -5.0), ("b", "gang-lungi", 1.66, "gang_dark", 2.0, -13.0, .86, True, 1.15, -5.4), ("c", "man-lungi", 1.68, "gang_dark", -.75, -14.4, .34, False, -1.15, -6.4)):      # tx, ty = where he is heading: nobody walks in front of Veerappan
    f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, lk); f.location = (x, y, gz(x, y) - .01); f.rotation_euler.z = math.atan2(x - tx, ty - y)
    if gun: PP.rifle(f, coll=col)
    W.walk(f, start=(x, y), frames=(1, FRAMES + 8), phase=ph, speed=E("SP", ".80"), ground=gz); men.append(f); log(n, [round(v, 2) for v in f.location])
dl = bpy.data.objects["ACV_lantern_domelight"].data; dl.animation_data_clear(); dl.energy = E("DOME", "46"); ln = next(n for m in bpy.data.materials if m.name == "ACV_ambulance_domelens" for n in m.node_tree.nodes if n.type == "EMISSION"); ln.id_data.animation_data_clear(); ln.inputs[1].default_value = 7      # nobody is in the van yet: its light is full
sc.frame_set(1); lead = men[0]; only = bpy.data.collections.new("LL_red"); [only.objects.link(o) for o in lead.children]
for nm, at, e, s in (("back", (1.7, -3.4, 2.7), E("RED", "10"), .9), ("side", (-2.1, -.6, 2.3), E("RED2", "4"), .6)):      # a little light only for him, or his red goes black against the van
    l = bpy.data.lights.new("ACV_red_" + nm, "AREA"); l.energy = e; l.size = s; l.color = (1.0, .80, .72); o = bpy.data.objects.new("ACV_red_" + nm, l); col.objects.link(o); o.parent = lead; o.location = at; o.rotation_euler = (Vector((0, 0, 1.2)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()      # it goes with him
    o.light_linking.receiver_collection = only; o.visible_camera = o.visible_glossy = False; o.visible_volume_scatter = False
MV.path(FRAMES, [(0, (E("CX0", ".62"), E("CY0", "-12.35"), 1.52), (-.02, -4.0, 1.42), (.08, -10.0, 1.3), 0, E("L0", "40")), (.45, (E("CX1", ".95"), E("CY1", "-11.2"), 1.50), (-.10, -3.2, 1.38), (-.05, -7.4, 1.3), 0, 37), (1, (E("CX2", "1.45"), E("CY2", "-10.6"), 1.48), (-.18, -2.6, 1.34), (-.30, -4.4, 1.3), 0, E("L2", "36"))], fstop=E("FST", "2.8"), a=.12, clip=.02)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
