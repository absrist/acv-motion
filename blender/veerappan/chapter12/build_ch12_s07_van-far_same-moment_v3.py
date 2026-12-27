"""CH12 S07, the van from far, v3 (PC, 27 Dec 2026, 17:30). Words: "This is what the police chief told the reporters the next day. They called on him to surrender. Twice."
v2 (Mac) showed the van 72 m away on an empty road, without the lorry and without the police, right after S06 where we had just seen both. The user, 27 Dec 15:14, about the lorry: "The intro scene and this scene should match." So now it's the same second as the end of S06, only from far behind: the lorry on the right with its nose to us, the van behind it with its lights on, the 5 men black against them.
The move stays the Mac's: we lie on the tar with a white dash close to the lens, the sharpness goes to the van, the camera rises to standing height and stays. 437 frames.
  QUIET=1: "When it's quiet, 4 men are dead.": the last frame of the same shot, the van's lights out, nobody to be seen. A 4K still.
  blender -b CH12_C_police-road_base-for-people_v1.blend -y --python build_ch12_s07_van-far_same-moment_v3.py -- <out.blend> <still.png> <samples> <w> <h> frame,frame"""
import bpy, os, sys, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3", "chapter6")]
import people3d as PP, pose3d as PO, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])); FR = [int(x) for x in A[5].split(",")]; E = lambda k, d: float(os.environ.get(k, d)); QUIET = os.environ.get("QUIET") == "1"; FRAMES = 437; sc = bpy.context.scene; log = lambda *a: print("[far]", *a, flush=True)
# ---------------------------------------------------------------- the van stands where it stopped in S06, its lights on (or out)
sc.frame_set(700); van = next(o for o in bpy.data.objects if o.animation_data and o.name.startswith("ACV_ambulance") and o.parent is None); vs = [van] + list(van.children_recursive); keep = {o: o.data.energy for o in vs if o.type == "LIGHT"}; ems = {}
for o in vs:
    if o.type == "MESH":
        for sl in o.material_slots:
            if sl.material and sl.material.node_tree:
                for n in sl.material.node_tree.nodes:
                    if n.type == "EMISSION": ems[n] = (n.inputs[1].default_value, sl.material.node_tree)
for o in vs: o.animation_data_clear(); o.hide_render = False
on = 0 if QUIET else 1
for o, e in keep.items(): o.data.animation_data_clear(); o.data.energy = e * E("HEAD", ".24") * on; o.data.spot_size *= E("SPOT", ".72") if o.data.type == "SPOT" else 1
for nt in {q[1] for q in ems.values()}: nt.animation_data_clear()
for n, (e, _) in ems.items(): n.inputs[1].default_value = e * on
Y1 = 17.0; van.location = (1.15, Y1, 0); van.rotation_euler = (van.rotation_euler.x, 0, math.radians(-86)); lo = bpy.data.objects["ACV_lorry"]; lo.location = (3.35, 2.5, -.04); lo.rotation_euler = (math.radians(-1.6), 0, math.radians(-90))
# ---------------------------------------------------------------- the 5 men of S06, their rifles up; only their breath moves
fld = bpy.data.objects.get("ACV_fields")
def gz(x, y):
    if abs(x) < 2.55: return 0.0
    ok, p, _, _ = fld.ray_cast(fld.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (fld.matrix_world @ p).z if ok else 0.0
if not QUIET:
    MEN = [(1.40, -3.6, "stand_aim", 1.74), (.46, -4.55, "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.50, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]; col = bpy.data.collections.new("ACV_police"); sc.collection.children.link(col); rn = random.Random(5)
    for i, (x, y, how, h) in enumerate(MEN):
        f, to = PO.mover(f"ACV_cop_{i}", "kneel_ready" if how.startswith("kneel") else "ready", how, h, coll=col); a1 = math.atan2(-(1.15 - x), Y1 - 1 - y); f.location = (x, y, gz(x, y) - .012); ph = rn.uniform(0, 6)
        for fr in range(1, FRAMES + 1, 4): to(fr, .990 + .010 * math.sin(fr / 24 * 1.5 + ph)); f.rotation_euler = (math.radians(.25) * math.sin(fr / 24 * 1.6 + ph), math.radians(.35) * math.sin(fr / 24 * .55 + ph), a1 + math.radians(.15) * math.sin(fr / 24 * .42 + ph)); f.keyframe_insert("rotation_euler", frame=fr)
# ---------------------------------------------------------------- behind the police the road goes on: 2 more dashes, and trees that S06 never saw (all outside its picture)
def copy(o, **k):
    c = o.copy(); (o.users_collection[0] if o.users_collection else sc.collection).objects.link(c)
    for a, v in k.items(): setattr(c, a, v)
    return c
D = sorted((min((o.matrix_world @ Vector(q)).y for q in o.bound_box), o.name) for o in bpy.data.objects if o.name.startswith("ACV_dash")); step = D[1][0] - D[0][0]; log("dashes from", round(D[0][0], 2), "every", round(step, 2))
for k in (1, 2): d = bpy.data.objects[D[k - 1][1]]; copy(d, location=d.location - Vector((0, step * (k if k == 1 else 3), 0)))
for name, x, y, turn, s in (("1", -7.4, E("TA", "-8"), 140, 1.0), ("2", 8.2, E("TB", "-2.0"), 35, 1.0), ("3", -11.5, E("TC", "-19"), 250, .95), ("1", 13.0, E("TD", "-14"), 300, 1.0)):
    for p in ("ACV_road_trees_", "ACV_foot_ACV_road_trees_"):
        o = bpy.data.objects[p + name]; c = copy(o); z = gz(x, y) - gz(o.location.x, o.location.y); c.location = (x, y, o.location.z + z); c.rotation_euler.z += math.radians(turn); c.scale = [q * s for q in o.scale]; c.visible_shadow = c.visible_diffuse = c.visible_glossy = False      # they frame the picture, but the road under them keeps the light it has in S06
hz = bpy.data.objects["ACV_beam_haze"]; y0, y1 = -25.0, 145.0; n0 = E("HAZE", "-62"); hz.scale.y *= (y1 - n0) / (y1 - y0); hz.location.y = (y1 + n0) / 2      # the thin haze reaches behind the camera, as in S06: without it the blacks near us are holes
# ---------------------------------------------------------------- the camera: the Mac's move, 27 m further back
for o in bpy.data.objects:
    if o.name.startswith("ACV_mist_"): o.visible_shadow = False
Y = E("CY", "-31.5"); MV.path(FRAMES, [(0, (E("CX", "-.42"), Y, .10), (.62, Y + 20, .10 + E("P0", ".45")), (0, Y + 2.2, .1), 0, 38), (.45, (-.30, Y - .8, .66), (.70, Y + 20, 1.05), (.5, Y + 30, 1), 0, 40), (1, (E("DX", "-.10"), Y - 2.0, 2.05), (.78, Y + 20, 1.98), (1.1, 6, 1.4), 0, E("LENS", "44"))], fstop=5.6, clip=.02, a=.22, hold=48)
if QUIET: cam = sc.camera; sc.frame_set(FRAMES); m = cam.matrix_world.copy(); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.matrix_world = m; cam.data.dof.focus_distance = 44; cam.data.dof.aperture_fstop = 5.6; cam.data.lens = E("LENS", "44")
sc.view_settings.exposure = E("EXP", str(sc.view_settings.exposure)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(q, "use", q.type == "OPTIX") for q in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
