"""Chapter V: Nagappa's escape (PC, 2 Jan 2027). User: "Lets show his escape a bit more clearly." "2 in the morning. He gets up." Opens the night camp of CH05_S08_lantern_v4.blend: the men sleep under their blankets round the last embers, 1 pale figure,
seen from behind, steps past them and is gone between the trees. Only what is certain: he got away in the dark. No fight, no bear, no face. Nobody counts the sleepers: our reading.
  VIEW=UP (he steps past the sleepers) | AWAY (far off, between the trunks)
  VIEW=UP blender -b CH05_S08_lantern_v4.blend -y --python escape_v1.py -- <out.blend> <still.png> <samples> <percent>"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter3", "chapter2", "flashback")]
import people3d as PP, walk3d as W
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP, PCT = A[0], A[1], int(A[2]), int(A[3]); E = lambda k, d: float(os.environ.get(k, d)); VIEW = os.environ.get("VIEW", "UP"); sc = bpy.context.scene; sc.frame_set(1); rs = random.Random(28); D = bpy.data
fl, cg = D.objects["ACV_forest_floor"], D.objects["ACV_camp_ground"]
def gz(x, y):
    z = [-9]
    for o in (cg, fl):
        ok, p, _, _ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 60)), Vector((0, 0, -1)))
        if ok: z.append((o.matrix_world @ p).z)
    return max(z)
for o in list(D.objects):      # the lantern and the man who carries it come later in the story
    if o.name.startswith(("lampA", "ACV_lantern", "ACV_fig")): D.objects.remove(o)
for o in [o for o in D.objects if o.name.startswith("ACV_blanket") and "open" not in o.name]: D.objects.remove(o)
# ---------------------------------------------------------------- men asleep round the embers, their backs to us (figures/sleeper.py)
import sleeper as SLP
CAMP0 = [float(v) for v in os.environ.get("CAMP", "-.75 -3.75 1.02 1.55 2.2 .70 30").split()] if VIEW == "UP" else (1.15, -.9, 1.25); wool = [D.materials[n] for n in ("ACV_wool_0", "ACV_wool_1", "ACV_wool_2", "ACV_wool_3") if n in D.materials] or [D.materials["ACV_wool_open"]]
if VIEW == "UP":
    for i, (x, y, r, kind) in enumerate(((-.42, 2.30, 169, "gang-lungi"), (3.70, 1.20, -22, "man-dhoti"))): SLP.man(f"ACV_sleeper_{i}", kind, x, y, r, CAMP0, wool[i % len(wool)], gz, 1.66 + .03 * i, 3 + i, wool[(i + 1) % len(wool)], cover=True)
# ---------------------------------------------------------------- Nagappa: pale like everybody he took, from behind, in the middle of a step
MOVE = int(E("MOVE", "0")); N = int(E("N", "288")); px, py, ph = ((E("PX", "2.25"), E("PY", "1.55"), E("PH", ".10")) if MOVE else (E("PX", "2.55"), E("PY", "2.35"), E("PH", ".62"))) if VIEW == "UP" else (E("PX", "4.75" if MOVE else "5.1"), E("PY", "10.2" if MOVE else "9.6"), E("PH", ".20")); tx, ty = E("TX", "4.9"), E("TY", "11.5")
if VIEW != "UP": tx, ty = E("TX", "6.4"), E("TY", "18")
f = PP.person("ACV_nagappa", os.environ.get("KIND", "man-trousers"), 1.70); PP.look(f, "pale"); f.location = (px, py, gz(px, py)); f.rotation_euler.z = math.atan2(-(tx - px), ty - py); import facecheck as FC; bpy.context.view_layer.update(); t_ = FC.away(f, CAMP0[:3]); PP.head_turn(f, max(-24, min(24, t_)), 5); print("[escape] head", round(t_, 1)); W.walk(f, start=(px, py), frames=(1, N + 3 if MOVE else 48), phase=ph, speed=(.50 if VIEW == "UP" else .62) if MOVE else .62, ground=gz, path=(lambda y: px + .34 * (y - py) + .05 * (y - py) ** 2) if MOVE and VIEW == "AWAY" else None)      # AWAY: on this line a trunk hides him from picture 260 on, then the forest is empty; sc.frame_set(1)
g = D.lights.new("ACV_onhim", "AREA"); g.energy = E("HIM", "0" if VIEW == "UP" else "26"); g.color = (.80, .95, .93); g.size = 1.6; go = D.objects.new("ACV_onhim", g); sc.collection.objects.link(go); go.location = f.location + Vector((-2.6, -4.2, 2.6)); go.rotation_euler = (f.location + Vector((0, 0, 1)) - go.location).to_track_quat("-Z", "Y").to_euler(); lc = D.collections.new("only_him"); [lc.objects.link(q) for q in f.children_recursive if q.type == "MESH"]; go.light_linking.receiver_collection = lc      # he stays pale also far from the fire
# ---------------------------------------------------------------- the last embers: a low warm light on the blankets and on his back
l = D.lights.new("ACV_embers", "POINT"); l.energy = E("EMB", "16"); l.color = (1.0, .40, .13); l.shadow_soft_size = .14; o = D.objects.new("ACV_embers", l); sc.collection.objects.link(o); o.location = (0, 0, gz(0, 0) + .30)
for m in D.materials:
    if m.name.startswith("ACV_ember") and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION" and not n.inputs[1].links: n.inputs[1].default_value *= E("EMK", "1.6")
# ---------------------------------------------------------------- camera
cam = D.objects["cam"]; sc.camera = cam; cam.animation_data_clear(); [cam.constraints.remove(c) for c in list(cam.constraints)]; cam.parent = None; cam.rotation_mode = "QUATERNION"
c0, l0, lens, fst = {"UP": ((-.55, -3.55, .80), (1.75, 2.2, .78), 32, 3.2), "AWAY": ((1.15, -.9, 1.25), (4.3, 8.5, 1.15), 38, 4.0)}[VIEW]
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; c0, l0, lens = q[:3], q[3:6], q[6]
ca, la = Vector(c0), Vector(l0); ca.z += gz(ca.x, ca.y); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = (f.location + Vector((0, 0, 1)) - ca).length; cam.data.dof.aperture_fstop = fst
if MOVE:      # the camera hardly moves while he gets away; the embers breathe; far off he goes on and the dark takes him
    import move_cam as MC
    K_ = [D.lights["ACV_embers"]]; e0 = K_[0].energy; sc.frame_start, sc.frame_end = 1, N
    for k in range(1, N + 3, 3): t = k / 24; K_[0].energy = e0 * (1 + .10 * math.sin(2 * math.pi * t / 2.3) + .07 * math.sin(2 * math.pi * t / .9 + 1) + .05 * math.sin(2 * math.pi * t / .47 + 2)); K_[0].keyframe_insert("energy", frame=k)
    if VIEW == "UP": MC.ride(cam, [(0, ca, la, f.location + Vector((0, 0, 1))), (1, ca + Vector((.34, .30, .10)), la + Vector((.62, 1.6, .10)), Vector((3.5, 6.2, 1.0)))], N, lens, fst, r=.3)
    else:
        MC.hold(go, f); MC.ride(cam, [(0, ca, la, f.location + Vector((0, 0, 1))), (1, ca + Vector((1.5, 3.5, .12)), Vector((6.5, 15.4, 1.05)), Vector((8.0, 15.6, 1.0)))], N, lens, fst, r=.15)
sc.view_settings.exposure = E("EXP", "1.25"); bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True) if OUTB != "-" else None
if STILL == "-": print("SAVED", OUTB, flush=True); sys.exit(0)
cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in cp.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = PCT; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.use_motion_blur = False; import facecheck as FC; FC.check(); sc.render.filepath = STILL; bpy.ops.render.render(write_still=True); print("DONE", STILL, flush=True)
