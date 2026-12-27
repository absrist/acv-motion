"""CH12 S05, the drive-off with the 4 men inside (PC, 27 Dec 2026). User, 27 Dec 15:14: "when the ambulance door is closing @ 1:03 - make sure veerappan and other three men are inside the ambulance and the door closes."
"4 men get in. The doors close." We come up to the open doors: Veerappan (deep red) sits on the stretcher with his back to us, 2 dark men on the bed, 1 in front of him. The doors shut before our eyes, the van starts and leaves us standing there.
The Mac's scene CH12_S05_drive-off_v3 (packed copy) with 4 figures in it; its light, doors, lamps and drive stay, but its frame 421 is frame 1 here: doors shut at 68 to 96, tail lamps at 106, the van starts at 120, end at 228. The camera is new: nearer, or the men would be tiny.
From behind, no faces: they sit turned to the front of the van. Only their upper bodies are there (the stretcher and the bed hide the rest).
  blender -b <CH12_S05_drive-off_v3.blend> -y --python build_ch12_s05_drive-off-with-men_v1.py -- <out.blend> <still.png> <samples> [w h] [frame,frame]"""
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3")]
import people3d as PP, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); FR = [int(x) for x in (A[5] if len(A) > 5 else "40").split(",")]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[men in]", *a, flush=True); SH, FRAMES = 420, 228
for ac in bpy.data.actions:      # the scene's clock: 420 frames earlier
    for fc in (c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves):
        for k in fc.keyframe_points: k.co.x -= SH; k.handle_left.x -= SH; k.handle_right.x -= SH
        fc.update()
        for m in fc.modifiers: log("a curve with a modifier:", ac.name, fc.data_path, m.type)
sc.frame_set(1); van = bpy.data.objects["ACV_ambulance"]; M0 = van.matrix_world.copy(); inv = M0.inverted(); col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, .85)
s_ = lambda u: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, u)))
#          name        model           height colour     x     y     seat  hip   rifle  sits down (frames)  lean  yaw (degrees, + = to the left)
WHO = [("veerappan", "leader-tall",   1.80, "red_soft", E("X0", "-.26"), E("Y0", "-1.36"), 1.10, .520, False, (1, 26), 5, E("W0", "4")),
       ("a",         "gang-blanket",  1.70, "gang_dark", E("X1", "-.94"), E("Y1", "-1.62"), 1.12, .515, False, (-30, -6), 7, E("W1", "-14")),
       ("b",         "man-lungi",     1.68, "gang_dark", E("X2", "-.80"), E("Y2", "-.72"), 1.12, .515, False, (-60, -40), 3, E("W2", "-10")),
       ("c",         "gang-lungi",    1.66, "gang_dark", E("X3", "-.01"), E("Y3", "-.80"), 1.10, .515, False, (-40, -20), 4, E("W3", "8"))]
def bang(f, at, a, d=5.0, w=11.0): return a * math.exp(-d * (f - at) / 24) * math.sin(w * (f - at) / 24) if f > at else 0.0
for i, (n, kind, h, lk, x, y, seat, hip, gun, (d0, d1), lean, yaw) in enumerate(WHO):
    f = PP.person("ACV_in_" + n, kind, h, False, col); o = f.children[0]; me = o.data.copy(); me.name = f"ACV_in_{n}_half"; b = bmesh.new(); b.from_mesh(me); bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, hip - .055), plane_no=(0, 0, 1), clear_inner=True); b.to_mesh(me); b.free(); o.data = me; PP.look(f, lk); f.parent = van; f.matrix_parent_inverse = Matrix.Identity(4)
    def put(fr, le, ro, ya, up, back):      # the hips stay where they are, the upper body leans: le = forward, ro = to the right, ya = turned to the left, in degrees
        R = Matrix.Rotation(math.radians(ya), 4, "Z") @ Matrix.Rotation(math.radians(-le), 4, "X") @ Matrix.Rotation(math.radians(ro), 4, "Y"); m = inv @ (Matrix.Translation((x, y + back, seat + up)) @ R @ Matrix.Translation((0, 0, -hip * h))); f.matrix_basis = m; f.keyframe_insert("location", frame=fr); f.keyframe_insert("rotation_euler", frame=fr)
    f.rotation_mode = "XYZ"
    for fr in range(1, FRAMES + 1, 2):
        u = s_((fr - d0) / (d1 - d0)); le = lean + (1 - u) * 17 + 1.2 * math.sin(fr / 19 + 2 * i); up = (1 - u) * .10; ro = 1.0 * math.sin(fr / 27 + i); ya = yaw + 2.0 * math.sin(fr / 33 + 1.7 * i); back = 0
        if n == "a": p = s_((fr - 48) / 16) * (1 - s_((fr - 84) / 22)); le -= 15 * p; ya += 16 * p; back = -.10 * p      # he pulls the doors shut
        if n == "veerappan": ya += 5 * s_((fr - 40) / 26)
        for at, a_ in ((90, 1.4), (96, 1.8)): le += bang(fr, at, a_); up += bang(fr, at, .004)      # the doors fall shut
        le -= 5 * s_((fr - 121) / 12) * (1 - .7 * s_((fr - 150) / 30))      # the van starts: they are pressed back
        put(fr, le, ro, ya, up, back)
    log(n, "head at", [round(v, 2) for v in (o.matrix_world @ Vector((0, .02, .95)))] if (sc.frame_set(60) or True) else "")
sc.frame_set(1)
for i, (at, lean) in enumerate((((.045, -1.10, 1.60), (4, 5)), ((-1.10, -1.30, 1.66), (-3, -7)))):      # they came with rifles: 1 stands between his knees, the barrel over his shoulder; 1 leans at the wall behind the man on the bed. Muzzle up
    r = bpy.data.objects.new(f"ACV_in_rifle_{i}", PP.load("rifle")); col.objects.link(r); r.parent = van; r.matrix_parent_inverse = Matrix.Identity(4); r.matrix_basis = inv @ (Matrix.Translation(at) @ Matrix.Rotation(math.radians(lean[0]), 4, "X") @ Matrix.Rotation(math.radians(lean[1]), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Scale(1.08, 4))
    for sl in r.material_slots:      # old wood in weak light: darker and less orange
        m = bpy.data.materials.get("PPL_rifle_dark")
        if not m: m = sl.material.copy(); m.name = "PPL_rifle_dark"; N, L = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); bc = b.inputs["Base Color"]; hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .45; hs.inputs["Value"].default_value = .45; (L.new(bc.links[0].from_socket, hs.inputs["Color"]), L.new(hs.outputs[0], bc)) if bc.links else None
        sl.link = "OBJECT"; sl.material = m
for m in bpy.data.materials:      # a dry night: no wet shine on hair and shoulders (the lamp stood as a white spot on his head)
    if m.name.startswith("PPL_") and "_ACV_in_" in m.name:
        for q in m.node_tree.nodes:
            if q.type == "MAP_RANGE" and abs(q.inputs[1].default_value - .66) < 1e-4 and abs(q.inputs[2].default_value - .90) < 1e-4: q.inputs[4].default_value = .86
            if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = .22; q.inputs["Coat Weight"].default_value = 0
# the roof lamp is 30 cm over his head: it would burn his hair white and turn his red to orange. The men get their own light from the same side, much weaker; they still throw shadows on the walls
dn = bpy.data.objects["ACV_lantern_domelight"]; no = bpy.data.collections.new("LL_not-the-men"); only = bpy.data.collections.new("LL_the-men"); red = bpy.data.collections.new("LL_red"); dark = bpy.data.collections.new("LL_dark")
for o in col.objects:
    if o.type == "MESH": no.objects.link(o); only.objects.link(o); (red if "veerappan" in o.parent.name else dark).objects.link(o)
dn.light_linking.receiver_collection = no; [setattr(c.light_linking, "link_state", "EXCLUDE") for c in no.collection_objects]
for nm, at, to, e, size, rc, c_ in (("back_red", (.95, -4.30, 2.55), (-.26, -1.36, 1.50), E("RED", "2.6"), .5, red, (1.0, .84, .78)), ("top_dark", (-.35, -1.60, 2.24), (-.75, -1.1, 1.6), E("DARK", "3.0"), .5, dark, (1.0, .76, .52)), ("rim", (-.35, .30, 2.15), (-.45, -1.4, 1.8), E("RIM", "1.6"), .6, only, (1.0, .74, .48))):
    l = bpy.data.lights.new("ACV_men_" + nm, "AREA"); l.energy = e; l.size = size; l.color = c_; o = bpy.data.objects.new("ACV_men_" + nm, l); col.objects.link(o); o.parent = van; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = inv @ (Matrix.Translation(at) @ (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); o.light_linking.receiver_collection = rc; o.light_linking.blocker_collection = only; o.visible_camera = o.visible_glossy = False; o.visible_volume_scatter = False
# the camera: up to the doors, still while they shut, then its eyes go with the van
vp = {}
for fr in (130, 160, 190, FRAMES): sc.frame_set(fr); vp[fr] = van.matrix_world.translation.copy()
P = lambda k: (E(f"CX{k}", ("1.25", ".62", ".55")[k]), E(f"CY{k}", ("-7.1", "-5.75", "-5.65")[k]), E(f"CZ{k}", ("1.60", "1.62", "1.62")[k])); t = lambda fr: (fr - 1) / (FRAMES - 1); L = E("LENS", "36")
keys = [(t(1), P(0), (-.44, -1.2, 1.50), (-.35, -1.9, 1.5), 0, L), (t(74), P(1), (-.40, -1.2, 1.50), (-.35, -1.9, 1.5), 0, L), (t(118), P(2), (-.38, -1.2, 1.48), (-.35, -2.4, 1.5), 0, L)]
for fr in (150, 190, FRAMES): q = vp[min(vp, key=lambda k: abs(k - fr))]; keys.append((t(fr), (P(2)[0], P(2)[1], P(2)[2] + {150: .02, 190: .12, FRAMES: .22}[fr]), (q.x * .9 - .06, q.y, 1.42), (q.x, q.y - 2.4, 1.4), 0, L))
MV.path(FRAMES, keys, fstop=E("FST", "2.8"), clip=.02, at=t)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
