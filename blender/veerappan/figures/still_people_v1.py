"""Stills with people for the places outside Chapter XII (PC, 27 Dec 2026). The finished empty scene stays as it is: people go in, they get the scene's own mist, 1 or more frames are rendered.
  SHOT=CAMERA  VI S06   the reporter's camera on the rock is sharp; behind it, far out of focus, Veerappan
  SHOT=OUT     VI S39   "2 days later, 1 man comes out."  Govindaraj walks out of the forest, alone, into the last light
  SHOT=TORCH   X S18    "And he comes. About 20 kilometres away, he stops. And he turns back."  1 torch, his dark red back
  SHOT=STOP    XI S06   "Bus conductors. Cobblers. Cowherds. Beggars. Some of them are policemen."  4 men wait for the bus, from behind
  SHOT=GROUP   VII S01  "After dark, Nedumaran's group goes into the forest."  Dark backs in a line behind 1 torch
  SHOT=CROP    IX S01   "That night, he has 1 guard."  Men come out of the tall crop, the red one in front, towards the lit window
  SHOT=GUEST   IX S03   "They hold Veerappan in a forest guest house."  2 policemen walk him to the door. (Then the same picture, the door open, nobody)
  The frames of the stills shown to the user on 27 Dec (numbers 8 to 14): CAMERA 180, OUT 300, GROUP 75, CROP 420, GUEST 120, TORCH 120, STOP 1 (+ 2 labels: label_on_still_v1.py)
  Bases: renders/final/CH06_S06…, CH06_S39…, CH10_S18… and stills/CH11_S06…; the Mac's packed CH07_S01 v4, CH09_S01 v2, CH09_S03 v4 in renders/from_mac/blend
  blender -b <base.blend> -y --python still_people_v1.py -- <out.blend> <still.png> <samples> <w> <h> frame,frame"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3", "ambulance")]
import people3d as PP, walk3d as W, pose3d
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])); FR = [int(x) for x in A[5].split(",")]; SHOT = os.environ["SHOT"]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[people]", *a, flush=True)
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, PP.LOOKS["red"][4]); PP.LOOKS["plain"] = ((.30, .31, .29), .72, .62, .0, .85); PP.LOOKS["police"] = ((.30, .33, .27), .80, E("PGAIN", "1.5"), .0, .85); PP.LOOKS["red_day"] = (*PP.LOOKS["red"][:2], E("GAIN", ".42"), .0, .50); PP.LOOKS["pale_dusk"] = ((.74, .70, .60), .80, E("GAIN", "1.6"), .0, .80)
GROUND = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("ACV_path_ground", "ACV_forest_floor", "ACV_road", "ACV_camp_ground", "ACV_fh_land", "ACV_fh_near", "ACV_fh_field", "ACV_gh_land", "ACV_gh_near", "ACV_ve_near", "ACV_ve_land", "ACV_fields")) and "edge" not in o.name]


def gz(x, y):
    z = [-9.0]
    for o in GROUND:
        ok, p, _, _ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 6)), Vector((0, 0, -1)))
        if ok: z.append((o.matrix_world @ p).z)
    return max(z)


def eye(f):
    """the lens at frame f: place, look along the ground, to the right of it"""
    sc.frame_set(f); m = sc.camera.matrix_world; d = m.to_quaternion() @ Vector((0, 0, -1)); d.z = 0; d.normalize(); return m.translation.copy(), d, Vector((d.y, -d.x, 0))


def standing(kind):
    m = W.MEN[kind]; out = dict(bob=0, sway=0, yaw=0, arm=.2); full = {k: sum(W.lengths(m, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; low = min(m[k]["hip"][2] - (.050 + .994 * same) for k in "LR"); out["low"] = low; ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
    for k, dy in (("L", .030), ("R", -.025)):
        h0, k0, a0 = (np.array(m[k][j][1:]) for j in ("hip", "knee", "ankle")); h = h0 - [0, low]; a = np.array([h0[0] + dy, .050]); l1, l2 = (v * same / full[k] for v in W.lengths(m, k)); d = a - h; n = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); out[k] = dict(h=h, k=kn, a=a, thigh=ang(k0 - h0, kn - h), shin=ang(a0 - k0, a - kn), foot=-math.radians(0 - m[k]["pitch"]), size=same / full[k])
    return [out] * W.POSES


def dark_face(me):
    """from the ears forward his head is only a shadow, also in the sun and from the side (the plain front that people3d.no_face made)"""
    m = bpy.data.materials.get("PPL_face_shadow") or bpy.data.materials.new("PPL_face_shadow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .011, .010, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    w = np.empty(len(me.vertices), np.float32); me.attributes["noface"].data.foreach_get("value", w); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); st, nt = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", nt); top = np.maximum.reduceat(w[lv], st); ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", ix); ix[top > .01] = len(me.materials); me.materials.append(m); me.polygons.foreach_set("material_index", ix); me.update(); log("dark face:", int((top > .01).sum()), "of", len(ix), "faces")


def stand(n, kind, h, look, x, y, turn, gun=False):
    """a man who stands still. turn in degrees: 0 = he looks along +Y, 90 = along -X"""
    f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, look); o = next(c for c in f.children if c.name.endswith("_body")); src = W.ready(kind, o.data, False); old = W.bones; W.bones = lambda k, st=None: standing(k)
    try: P = W.bake(kind, src, "bones", .0131)
    finally: W.bones = old
    me = src.copy(); me.vertices.foreach_set("co", P[0].ravel()); me.update(); dark_face(me); o.data = me
    if gun: PP.rifle(f, coll=col)
    f.location = (x, y, gz(x, y) - .012); f.rotation_euler.z = math.radians(turn); log(n, [round(v, 2) for v in f.location], "turn", turn); return f


def cap_on(f, name):
    """the field cap of the policemen of Chapter XII; his hair is pressed flat under it. Before he starts walking"""
    import pose3d as PO
    o = next(c for c in f.children if c.name.endswith("_body")); me = o.data.copy(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = PO.press(a.reshape(-1, 3).astype(np.float64)); me.vertices.foreach_set("co", a.astype(np.float32).ravel()); me.update(); o.data = me; m = bpy.data.materials.get("PPL_cap") or bpy.data.materials.new("PPL_cap"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.040, .046, .036, 1); b.inputs["Roughness"].default_value = .85; c = bpy.data.objects.new(name + "_cap", PO.cap(name + "_cap", m)); col.objects.link(c); c.parent = f; c.scale = (f["height"],) * 3; c.location = (0, .046 * f["height"], .944 * f["height"])


def walker(n, kind, h, look, x, y, tx, ty, at, speed=1.0, phase=0.0, gun=False, path=None):
    """a man who walks and is at (x, y) in frame `at`, on his way to (tx, ty)"""
    yaw = math.atan2(x - tx, ty - y); back = speed * (at - 1) / 24; s = (x + math.sin(yaw) * back, y - math.cos(yaw) * back) if not path else (path(y - back), y - back); f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, look); f.location = (*s, gz(*s)); f.rotation_euler.z = yaw if not path else -math.atan2(path(s[1] + .25) - path(s[1] - .25), .5)
    if look == "police": cap_on(f, "ACV_" + n)
    if gun: PP.rifle(f, coll=col)
    W.walk(f, start=s, frames=(1, sc.frame_end + 8), phase=phase, speed=speed, ground=gz, path=path); return f


def mist_on(objs):
    """the people stand in the same mist as the trees: the numbers are read off a tree"""
    import ch03_common as Q
    src = next(m for m in bpy.data.materials if m.use_nodes and not m.name.startswith("PPL_") and any(n.label == "ACV_air" for n in m.node_tree.nodes)); em = next(n for n in src.node_tree.nodes if n.label == "ACV_air"); mr = em.outputs[0].links[0].to_node.inputs[0].links[0].from_node; ms = {s.material for o in objs for s in o.material_slots if s.material}; Q.air(list(ms), mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value, tuple(em.inputs[0].default_value[:3]), em.inputs[1].default_value); log("mist like", src.name, [round(mr.inputs[k].default_value, 2) for k in (1, 2, 4)], "on", len(ms))


def only_him(f, name, at, energy, size=.8, colour=(1.0, .80, .72)):
    """a small light that only he gets, and that goes with him"""
    ll = bpy.data.collections.new("LL_" + name); [ll.objects.link(o) for o in f.children]; l = bpy.data.lights.new("ACV_" + name, "AREA"); l.energy = energy; l.size = size; l.color = colour; o = bpy.data.objects.new("ACV_" + name, l); col.objects.link(o); o.parent = f; o.location = at; o.rotation_euler = (Vector((0, 0, 1.2)) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); o.light_linking.receiver_collection = ll; o.visible_camera = o.visible_glossy = False; return o


def left_hand(f, at):
    """middle of his hanging left hand in frame `at`, in his own metres"""
    sc.frame_set(at); bpy.context.view_layer.update(); o = next(c for c in f.children if c.name.endswith("_body")); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); ev.to_mesh_clear(); q = a[(a[:, 0] < -.088) & (a[:, 2] < .56) & (a[:, 2] > .30)]; lo = q[:, 2].min(); h = q[q[:, 2] < lo + .055]; m = h.mean(0) * f["height"]; log("left hand", [round(float(v), 3) for v in m], "points", len(h), "lowest", round(float(lo), 3)); return m


def torch(f, x, y, z, down, out):
    """the old steel torch of Chapter XI (S12) in his hand; its glass sits just behind the lamp"""
    with bpy.data.libraries.load(os.environ.get("TORCHBLEND", os.path.join(V, "renders", "final", "stills", "CH11_S12_until-six_4.blend")), link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith("ACV_torch")]
    e = bpy.data.objects.new("ACV_torch_hold", None); col.objects.link(e); e.parent = f; e.location = (x, y, z); e.rotation_euler = (math.radians(-90) - down, 0, out)
    for o in b.objects: col.objects.link(o); o.parent = e; o.matrix_parent_inverse.identity(); o.location = (0, 0, -.19); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); log("torch part", o.name, [round(v, 3) for v in o.dimensions])


px = lambda y: 1.05 * math.sin(.135 * y + .35) + .28 * math.sin(.41 * y + 1.2)      # the line of the forest path (chapter6/path_v1.py)
F0 = FR[int(E("FK", "0"))]; p, d, r = eye(F0); log(SHOT, "lens at", [round(v, 2) for v in p], "looks", [round(v, 2) for v in d])
if SHOT == "CAMERA":
    c = sc.camera; up = math.radians(E("UP", "7")); q = p + d * E("D", "7.0") + r * E("S", "-.55")
    for f in range(1, sc.frame_end + 1): sc.frame_set(f); c.rotation_quaternion = c.rotation_quaternion @ Quaternion((1, 0, 0), up); c.keyframe_insert("rotation_quaternion", frame=f)      # the lens looks a little higher now: there is somebody to see
    sc.frame_set(F0); v = stand("veerappan", "leader-tall", 1.80, "red_day", q.x, q.y, math.degrees(math.atan2(-d.x, d.y)) + E("TURN", "168"), True); log("trunks near him", sorted((round((Vector(o.matrix_world.translation[:2]) - Vector((q.x, q.y))).length, 2), o.name) for o in bpy.data.objects if o.name.startswith("ACV_wood_ring") and "foot" not in o.name)[:3])
elif SHOT == "OUT":
    y = p.y + E("D", "4.6"); v = walker("govindaraj", "man-trousers", 1.70, os.environ.get("LOOK", "pale_dusk"), px(y), y, px(y + 1), y + 1, F0, E("SP", "1.0"), E("PH", ".10"), path=px); only_him(v, "last_light", (-1.8, 2.2, 2.7), E("RIM", "10"), 1.2, (1.0, .82, .66)); only_him(v, "sky_back", (1.2, -2.6, 2.8), E("BACK", "5"), 1.4, (.80, .93, .92))
elif SHOT == "TORCH":
    y = p.y + E("D", "3.5"); v = walker("veerappan", "leader-tall", 1.80, "red_soft", px(y) + E("S", "0"), y, px(y + 1), y + 1, F0, E("SP", ".80"), E("PH", ".12"), True, path=lambda t: px(t) + E("S", "0")); T = bpy.data.objects["ACV_lantern_torch"]; T.animation_data_clear(); T.data.animation_data_clear(); T.data.energy = E("TORCH", "1450"); T.parent = v; T.rotation_mode = "XYZ"; hx, hy, hz = (float(q) for q in left_hand(v, F0)); hx += E("TX", "0"); hy += E("TY", ".16"); hz += E("TZ", ".03"); T.location = (hx, hy, hz); T.rotation_euler = (math.radians(90 - E("DOWN", "7")), 0, math.radians(E("OUT", "4"))); torch(v, hx, hy, hz, math.radians(E("DOWN", "7")), math.radians(E("OUT", "4"))); only_him(v, "red_back", (E("RX", "1.5"), -2.4, 2.4), E("RED", "7")); only_him(v, "night_back", (-1.3, -1.7, 3.2), E("COOL", "5"), 1.2, (.80, .93, .92))
elif SHOT == "STOP":
    for n, kind, h, x, y, t in (("conductor", "man-trousers", 1.70, -1.22, 1.05, -5), ("cobbler", "man-lungi", 1.64, -.28, 1.35, -17), ("cowherd", "gang-lungi", 1.68, .62, 1.00, -12), ("beggar", "man-dhoti", 1.60, 1.42, 1.30, -24)): stand(n, kind, h, "plain", x + E("DX", "0"), y + E("DY", "0"), t)
elif SHOT == "GROUP":      # they walk where the lens will walk later: that line lies on the path
    ln = [eye(f)[0] for f in range(1, sc.frame_end + 1, 12)]; ys, xs = np.array([q.y for q in ln]), np.array([q.x for q in ln]); ord_ = np.argsort(ys); line = lambda y: float(np.interp(y, ys[ord_], xs[ord_])) + E("S", "0"); sc.frame_set(F0); D = E("D", "4.0")
    for i, (n, kind, h, dy, dx, ph) in enumerate((("last", "man-trousers", 1.72, 0, .12, .05), ("third", "man-lungi", 1.66, 1.5, -.16, .48), ("second", "man-dhoti", 1.68, 3.1, .10, .80), ("first", "gang-lungi", 1.70, 4.7, -.06, .30))): y = p.y + D + dy; v = walker(n, kind, h, "plain", line(y) + dx, y, 0, 0, F0, E("SP", ".80"), ph, path=lambda t, dx=dx: line(t) + dx)
    T = bpy.data.objects["ACV_torch"]; T.animation_data_clear(); T.data.animation_data_clear(); [T.constraints.remove(c) for c in list(T.constraints)]; T.parent = v; T.matrix_parent_inverse.identity(); hx, hy, hz = (float(q) for q in left_hand(v, F0)); T.rotation_mode = "XYZ"; T.location = (hx, hy + .18, hz + .03); T.rotation_euler = (math.radians(90 - E("DOWN", "6")), 0, math.radians(E("OUT", "-3"))); T.data.energy = E("TORCH", "900"); T.data.spot_size = math.radians(E("CONE", "50")); log("torch", T.data.energy)
elif SHOT == "CROP":
    for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.80, "red_soft", E("VX_", ".10"), E("VY_", "-10.8"), .12, True), ("a", "gang-blanket", 1.70, "gang_dark", -1.75, -13.3, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", 1.55, -12.4, .86, True)):
        f = walker(n, kind, h, lk, x, y, x * .55 + E("HX", ".2"), -2.0, F0, E("SP", ".80"), ph, gun); v = f if n == "veerappan" else v
    only_him(v, "red_back", (1.6, -2.6, 2.6), E("RED", "8")); only_him(v, "red_side", (-2.0, .4, 2.2), E("RED2", "3"))
elif SHOT == "GUEST":
    y0 = E("VY_", "-10.6"); xs = [(o.matrix_world @ Vector(c)).x for o in bpy.data.objects if o.name.startswith("ACV_gh_step") for c in o.bound_box]; xs = (min(xs) + max(xs)) / 2; log("steps at x", round(xs, 2))
    for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.78, "red_soft", E("VX_", ".42"), y0, .12, False), ("left", "leader-olive", 1.74, "police", E("VX_", ".42") - .86, y0 - .35, .60, True), ("right", "leader-olive", 1.72, "police", E("VX_", ".42") + E("RX_", ".50"), y0 - E("RY_", ".40"), .30, True)):
        f = walker(n, kind, h, lk, x, y, x - E("VX_", ".42") + xs, -3.2, F0, E("SP", ".80"), ph, gun); v = f if n == "veerappan" else v
    only_him(v, "red_back", (1.4, -2.6, 2.6), E("RED", "7"))
bpy.context.view_layer.update(); mist_on([o for o in col.all_objects if o.type == "MESH"])
sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(q, "use", q.type == "OPTIX") for q in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.frame_set(F0); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
