"""New pictures out of finished scenes, with people (PC, 2 Jan 2027), after the user's answers on version 8. SHOT:
  BOAT    XI, 51:44   "Lets show that model we created in that boat. that red model leaving": behind the coracle, the red figure sits in it, his back to us, the other bank ahead. Base: final/CH11_S03_light-crosses-the-river_v2.blend
  MIRROR  XI, 53:04   the officer who'll join the gang, from behind, before the mirror: a recorder runs beside him, his uniform hangs on the wall behind him (seen in the mirror). Base: final/CH11_S10_room-in-the-mirror_v2.blend. His head hides his own reflection: no face.
  QUEUE   End, 60:22  the line of people at the hospital in Dharmapuri, from behind. Base: final/ENDING_S03_rope-at-the-gate_v1.blend
  TENT    II, 10:10   what Gopal sees: far off, between dark trunks, a white shirt, 2 folded hands. Base: final/CH02_S08_tent-in-white_v3.blend
  SHOT=BOAT blender -b <base.blend> -y --python answers_2jan_v1.py -- <out.blend or -> <still.png> <samples> <percent>      env FRAME, CAMP="x y z  x y z  lens", FST, EXP"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter6", "chapter3", "chapter2", "flashback")]
import people3d as PP, seat3d as ST, walk3d as W, facecheck as FC
def standing(kind):
    m = W.MEN[kind]; out = dict(bob=0, sway=0, yaw=0, arm=.2); full = {k: sum(W.lengths(m, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; low = min(m[k]["hip"][2] - (.050 + .994 * same) for k in "LR"); out["low"] = low; ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
    for k, dy in (("L", .030), ("R", -.025)):
        h0, k0, a0 = (np.array(m[k][j][1:]) for j in ("hip", "knee", "ankle")); h = h0 - [0, low]; a = np.array([h0[0] + dy, .050]); l1, l2 = (v * same / full[k] for v in W.lengths(m, k)); d = a - h; n = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); out[k] = dict(h=h, k=kn, a=a, thigh=ang(k0 - h0, kn - h), shin=ang(a0 - k0, a - kn), foot=-math.radians(0 - m[k]["pitch"]), size=same / full[k])
    return [out] * W.POSES


def stand_still(f):
    """the walker's model with his feet side by side"""
    o = next(c for c in f.children if c.name.endswith("_body")); k = f["kind"]; src = W.ready(k, o.data, False); old = W.bones; W.bones = lambda q, st=None: standing(q)
    try: P = W.bake(k, src, "bones", .0131)
    finally: W.bones = old
    me = src.copy(); me.vertices.foreach_set("co", P[0].ravel()); me.update(); o.data = me; return f


def glow_disc(name, at, r, k, colour, p=3.2):
    """a soft round glow that only adds light; it turns to the camera at the end of the script because its name holds 'halo'"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); ad = n.new("ShaderNodeAddShader"); tr = n.new("ShaderNodeBsdfTransparent"); e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*colour, 1); tc = n.new("ShaderNodeTexCoord"); le = n.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; l.new(tc.outputs["Object"], le.inputs[0]); mr = n.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; l.new(le.outputs["Value"], mr.inputs[0]); pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = p; l.new(mr.outputs[0], pw.inputs[0]); mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k; l.new(pw.outputs[0], mu.inputs[0]); l.new(mu.outputs[0], e.inputs[1]); l.new(tr.outputs[0], ad.inputs[0]); l.new(e.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON", location=at); q = bpy.context.object; q.name = name; q.scale = (r,) * 3; q.data.materials.append(m); q.visible_diffuse = q.visible_glossy = q.visible_shadow = False; return q


A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP, PCT = A[0], A[1], int(A[2]), int(A[3]); E = lambda k, d: float(os.environ.get(k, d)); SHOT = os.environ["SHOT"]; sc = bpy.context.scene; D = bpy.data; FR = int(E("FRAME", "1")); sc.frame_set(FR); rs = random.Random(12); col = D.collections.new("ACV_people2"); sc.collection.children.link(col); log = lambda *a: print("[" + SHOT + "]", *a, flush=True)
PP.DRY = True; PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, .85)
def gz(x, y, names):
    z = [-9]
    for n in names:
        o = D.objects[n]; ok, p, _, _ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 60)), Vector((0, 0, -1)))
        if ok: z.append((o.matrix_world @ p).z)
    return max(z)
def only(name, objs): c = D.collections.new(name); [c.objects.link(o) for o in objs]; return c
def light(n, kind, loc, to, power, colour, size, rec=None, spread=None):
    l = D.lights.new(n, kind); l.energy = power; l.color = colour
    if kind == "AREA": l.size = size; l.spread = math.radians(spread or 180)
    else: l.shadow_soft_size = size
    o = D.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if rec: o.light_linking.receiver_collection = rec
    return o
fixed = []
def back_of_head(f, cam, most=26, deg=0.0):
    """before walk / stand_still: turns his head so that we look at the back of it (at most `most` degrees away from where his body looks)"""
    bpy.context.view_layer.update(); t = FC.away(f, cam, deg); t = max(-most, min(most, t)); PP.head_turn(f, t); log(f.name, "head turned", round(t, 1)); return t
CQ = Vector([float(v) for v in os.environ["CAMP"].split()][:3]) if os.environ.get("CAMP") else None
if SHOT == "BOAT":
    b = D.objects["ACV_boat"]; p0 = b.matrix_world.translation.copy(); sc.frame_set(sc.frame_end); p1 = b.matrix_world.translation.copy(); sc.frame_set(FR); way = (p1 - p0).normalized(); log("boat", [round(v, 2) for v in p0], "->", [round(v, 2) for v in p1]); b.animation_data_clear()
    g = Vector((E("BX", "-6"), E("BY", "34"), 0)); way = Vector((E("WX", ".12"), 1, 0)).normalized(); b.location = g; b.rotation_euler.z += math.radians(E("ROT", "0")); bpy.context.view_layer.update(); side = Vector((way.y, -way.x, 0))
    f = ST.man("ACV_red", "leader-tall-sitting", 1.80, "red_soft", E("SEAT", ".36"), col, turn=E("HEAD", "-16")); f.location = g + way * E("FW", ".10") + side * E("SD", ".06") + Vector((0, 0, E("FLOOR", ".06"))); f.rotation_euler.z = math.atan2(-way.x, way.y); ST.key(f, FR, lean=E("LEAN", "7"), nod=4); me = [q for q in f.children_recursive if q.type == "MESH"]; rec = only("only_red", me)
    for l in [o for o in D.objects if o.name.startswith("ACV_lantern_far")]:      # a red figure beside a warm lamp turns orange: it doesn't reach him, a weak red-white one of his own does
        l.light_linking.receiver_collection = only("not_red", [o for o in sc.objects if o.type == "MESH" and o not in me])
    # ---- close to the lens the coracle needs its weave, a rim of cane, a real lantern and bundles (in the far shot they were plain shapes)
    hull = D.objects["ACV_boat_hull"]; hull.data = hull.data.copy(); [hull.modifiers.remove(m) for m in list(hull.modifiers) if m.type not in ("SOLIDIFY",)]; bpy.context.view_layer.objects.active = hull; hull.hide_set(False); m_ = hull.modifiers.new("fine", "SUBSURF"); m_.subdivision_type = "SIMPLE"; m_.levels = m_.render_levels = 4; dg = bpy.context.evaluated_depsgraph_get(); me2 = D.meshes.new_from_object(hull.evaluated_get(dg)); hull.modifiers.clear(); hull.data = me2; n_ = len(me2.vertices); P = np.empty(n_ * 3, np.float32); me2.vertices.foreach_get("co", P); P = P.reshape(-1, 3); N_ = np.empty(n_ * 3, np.float32); me2.vertices.foreach_get("normal", N_); N_ = N_.reshape(-1, 3); th = np.arctan2(P[:, 1], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 1]) + P[:, 2] * 1.1; k1, k2 = np.sin(34 * th), np.sin(rr * 92); ov = np.where(np.sign(k1) * np.sign(k2) > 0, np.abs(k2) ** .6, np.abs(k1) ** .6); me2.vertices.foreach_set("co", (P + N_ * ((ov - .6) * .0075)[:, None]).astype(np.float32).ravel()); at_ = me2.color_attributes.new("weave", "FLOAT_COLOR", "POINT"); at_.data.foreach_set("color", np.stack([ov, ov, ov, np.ones_like(ov)], -1).astype(np.float32).ravel()); [setattr(p_, "use_smooth", True) for p_ in me2.polygons]
    hm = D.materials.new("ACV_boat_cane"); hm.use_nodes = True; nt = hm.node_tree; pb = nt.nodes["Principled BSDF"]; pb.inputs["Roughness"].default_value = .74; an = nt.nodes.new("ShaderNodeAttribute"); an.attribute_name = "weave"; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (.006, .005, .004, 1); rp.color_ramp.elements[1].color = (.13, .105, .070, 1); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 6; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; nt.links.new(an.outputs["Fac"], ml.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .3, .7, .45, 1.1; nt.links.new(nz.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], ml.inputs[1]); nt.links.new(ml.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], pb.inputs["Base Color"]); me2.materials.clear(); me2.materials.append(hm); hull.data.polygons.foreach_set("material_index", np.zeros(len(me2.polygons), np.int32))
    top = float(P[:, 2].max()); R_ = float(np.hypot(P[:, 0], P[:, 1]).max()) - .02; V_, F_ = [], []; NA, NB = 420, 10
    for i in range(NA):
        t = 2 * math.pi * i / NA
        for j in range(NB): a_ = 2 * math.pi * j / NB; q_ = .028 * (1 + .16 * math.sin(t * 60 + a_ * 2)); V_.append(((R_ + q_ * math.cos(a_)) * math.cos(t), (R_ + q_ * math.cos(a_)) * math.sin(t), top + q_ * math.sin(a_)))
    F_ = [(i * NB + j, i * NB + (j + 1) % NB, ((i + 1) % NA) * NB + (j + 1) % NB, ((i + 1) % NA) * NB + j) for i in range(NA) for j in range(NB)]; rm = D.meshes.new("ACV_boat_rim"); rm.from_pydata(V_, [], F_); [setattr(p_, "use_smooth", True) for p_ in rm.polygons]; rmm = hm.copy(); rmm.node_tree.nodes["Color Ramp"].color_ramp.elements[0].color = (.07, .055, .036, 1) if "Color Ramp" in rmm.node_tree.nodes else (.07, .055, .036, 1); rm.materials.append(rmm); ro = D.objects.new("ACV_boat_rim", rm); sc.collection.objects.link(ro); ro.parent = b; ro.matrix_basis = hull.matrix_basis.copy()
    for o in [o for o in D.objects if o.name.startswith(("ACV_boat_load", "ACV_lantern_core"))]: o.hide_render = True
    src_ = os.path.join(V, "renders", "CH05_S08_lantern_v4.blend")
    with D.libraries.load(src_) as (a_, b2): b2.objects = [n for n in a_.objects if n.startswith(("ACV_blanket", "ACV_lantern_cap", "ACV_lantern_glow", "ACV_lantern_tank", "ACV_lantern_bow", "lampA")) and "open" not in n]
    new = [o for o in b2.objects if o]; [sc.collection.objects.link(o) for o in new if o.name not in sc.objects]; fl_ = float(E("FLOOR", ".06")); bl = [o for o in new if o.name.startswith("ACV_blanket")]
    for o, (u, v_, z_, a_) in zip(bl, ((-.30, -.50, .0, 20), (-.26, -.46, .15, 34), (.42, -.34, .0, -28), (.10, .52, .0, 10), (.12, .50, .15, -12))): o.parent = None; o.animation_data_clear(); o.location = g + way * v_ + side * u + Vector((0, 0, fl_ + z_)); o.rotation_euler = (0, 0, f.rotation_euler.z + math.radians(a_))
    lp = next(o for o in new if o.name.startswith("lampA")); lp.animation_data_clear(); lp.parent = None; st_ = next(o for o in D.objects if o.name.startswith("ACV_boat_stick")); bpy.context.view_layer.update(); tp = max(((st_.matrix_world @ v.co) for v in st_.data.vertices), key=lambda q: q.z); lp.location = tp + Vector((0, 0, -.16)); bpy.context.view_layer.update(); log("lantern at", [round(x_, 2) for x_ in lp.matrix_world.translation], "stick top", [round(x_, 2) for x_ in tp])
    for o in [o for o in D.objects if o.name.startswith("ACV_lantern_far")]: o.parent = None; o.location = tp + Vector((0, 0, -.16)); o.light_linking.receiver_collection = only("not_red2", [q_ for q_ in sc.objects if q_.type == "MESH" and q_ not in me])
    # ---- a paddle, drawn in: its handle on the floor among the bundles, the stick on the rim, the blade up in the air outside: how the boat got here
    pw = D.materials.new("ACV_paddle"); pw.use_nodes = True; pb_ = pw.node_tree.nodes["Principled BSDF"]; pb_.inputs["Base Color"].default_value = (.085, .055, .030, 1); pb_.inputs["Roughness"].default_value = .7; rm_ = max((ro.matrix_world @ v.co for v in rm.vertices), key=lambda q: (q - g).dot((side * .93 - way * .36).normalized())); log('rim there', [round(x_, 2) for x_ in rm_ - g]); a_ = g + side * E('PA', '.22') - way * E('PB', '.30') + Vector((0, 0, fl_ + .05)); d_ = (rm_ + Vector((0, 0, .045)) - a_).normalized(); b_ = rm_ + Vector((0, 0, .045)) + d_ * E('POUT', '.26')
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.019, depth=(b_ - a_).length, location=(a_ + b_) / 2); q = bpy.context.object; q.name = "ACV_paddle_stick"; q.rotation_mode = "QUATERNION"; q.rotation_quaternion = d_.to_track_quat("Z", "Y"); q.data.materials.append(pw)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=b_ + d_ * .15); q = bpy.context.object; q.name = "ACV_paddle_blade"; q.scale = (.082, .012, .20); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = d_.to_track_quat("Z", "Y") @ Matrix.Rotation(math.radians(E("BLADE", "62")), 4, "Z").to_quaternion(); q.data.materials.append(pw); [setattr(p_, "use_smooth", True) for p_ in q.data.polygons]
    light("ACV_onred", "AREA", g - way * 2.6 - side * 1.6 + Vector((0, 0, 2.3)), g + Vector((0, 0, .9)), E("RED", "34"), (1.0, .93, .88), .8, rec)
    ca = g - way * E("DIST", "5.6") + side * E("OFF", ".9") + Vector((0, 0, E("UP", "1.62"))); la = g + way * 2.2 + Vector((0, 0, E("LUP", ".86"))); lens, fst, foc = E("LENS", "38"), 2.8, g + Vector((0, 0, .9))
    glow_disc("ACV_lantern_warm_halo", tp + Vector((0, 0, -.02)), E("HR", ".95"), E("HALO", ".30"), (1, .62, .30))
elif SHOT == "MIRROR":
    for o in [o for o in D.objects if o.name.startswith("ACV_uni") and o.parent is None]: o.location.x = E("UX", "-.42")
    for o in D.objects:
        if o.name.startswith("ACV_rm_hook"): o.location.x = E("UX", "-.42")
    px, py = E("PX", ".0"), E("PY", "-.98"); f = ST.man("ACV_officer", "man-lungi-sitting", 1.72, "pale_dim", .445, col) if "pale_dim" in PP.LOOKS else None
    if f is None: PP.LOOKS["officer"] = ((.34, .36, .33), .78, .75, .0, .9); f = ST.man("ACV_officer", "man-lungi-sitting", 1.72, "officer", .445, col)
    f.location = (px, py, D.objects["ACV_rm_floor"].matrix_world.translation.z + .0); f.rotation_euler.z = 0; ST.key(f, FR, lean=6, turn=E("TURN", "-6"), nod=E("NOD", "0"))
    mv = E("RX", ".72") - D.objects["Recorder"].matrix_world.translation.x, E("RY", "-1.02") - D.objects["Recorder"].matrix_world.translation.y; grp = [o for o in sc.objects if o.parent is None and abs(o.matrix_world.translation.x + .28) < .5 and abs(o.matrix_world.translation.y + 1.72) < .5 and o.name.startswith(("Recorder", "ACV_chair", "ACV_rm_chair", "ACV_ct"))]; log("moved with the recorder:", [o.name for o in grp][:12])
    zt = E("RZ", ".84"); old = D.objects["Recorder"].matrix_world.translation.z
    for o in grp: o.location.x += mv[0]; o.location.y += mv[1]; o.location.z += zt - old
    DT = E("DT", ".052"); wood = next((m for m in D.materials if "wood" in m.name.lower() and m.users), None); rx_, ry_ = E("RX", ".72"), E("RY", "-1.02")
    for c_, s_ in (((rx_, ry_, zt - .018 - DT), (.62, .50, .036)), ((rx_ - .26, ry_ - .2, zt / 2 - .02 - DT / 2), (.05, .05, zt - .04 - DT)), ((rx_ + .26, ry_ - .2, zt / 2 - .02 - DT / 2), (.05, .05, zt - .04 - DT)), ((rx_ - .26, ry_ + .2, zt / 2 - .02 - DT / 2), (.05, .05, zt - .04 - DT)), ((rx_ + .26, ry_ + .2, zt / 2 - .02 - DT / 2), (.05, .05, zt - .04 - DT))): bpy.ops.mesh.primitive_cube_add(size=1, location=c_); q = bpy.context.object; q.name = "ACV_small_table"; q.scale = s_; q.data.materials.append(wood); bv = q.modifiers.new("b", "BEVEL"); bv.width = .004
    for o in D.objects:
        if o.name.startswith("ACV_bulb_light"): o.data.energy *= E("BULB", ".7"); o.light_linking.receiver_collection = only("not_officer", [q for q in sc.objects if q.type == "MESH" and q not in f.children_recursive])
    light("ACV_on_officer", "AREA", (px - 1.5, py - 1.2, 2.5), (px, py, 1.15), E("LOFF", "9"), (1.0, .90, .76), .9, only("only_officer", [q for q in f.children_recursive if q.type == "MESH"]))
    bo_ = next(c for c in f.children if c.name.endswith("_body")); bpy.context.view_layer.update(); me_ = bo_.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q_ = np.array([(bo_.matrix_world @ v.co)[:] for v in me_.vertices]); hz = Q_[:, 2].max(); H_ = Q_[Q_[:, 2] > hz - .20]; hx, hy = float((H_[:, 0].min() + H_[:, 0].max()) / 2), float(H_[:, 1].mean()); log("head at", round(hx, 3), round(hy, 3), "top", round(float(hz), 3))
    for q in f.children_recursive: q.visible_glossy = False      # the mirror hangs right behind his head: his own reflection was a dark lump beside his ear (2 Jan)
    for o in D.objects:      # the recorder stands on the small table now, its old chair would only stand in front of the lens
        q = o.matrix_world.translation
        if o.type == "MESH" and "chair" in o.name.lower() or (o.type == "MESH" and not o.hide_render and -2.9 < q.y < -1.3 and abs(q.x) < 1.3 and q.z < 1.1 and max(o.dimensions) < 1.3 and not o.name.startswith(("ACV_small_table", "Recorder", "ACV_officer")) and o not in f.children_recursive): o.hide_render = True; log("away", o.name)
    ca, la, lens, fst, foc = Vector((hx + E("OFF", ".0"), E("CY", "-3.05"), E("CZ", "1.10"))), Vector((hx + .16, 0, E("LZ", "1.10"))), E("LENS", "36"), 3.2, Vector((px, py, 1.2))
elif SHOT == "QUEUE":
    GN = ["ACV_strip_ground", "ACV_yard_land", "ACV_side_land"]; GN = [n for n in GN if n in D.objects]; posts = sorted([tuple((o.matrix_world @ Vector(np.mean([v.co[:] for v in o.data.vertices], 0)))[:2]) for o in D.objects if o.name.startswith("ACV_line_post")], key=lambda p: p[1]); log("posts", [(round(a, 1), round(b_, 1)) for a, b_ in posts])
    PP.LOOKS.update({"q_a": ((.22, .23, .21), .8, .55, .0, .9), "q_b": ((.12, .15, .15), .8, .5, .0, .9), "q_c": ((.30, .28, .24), .8, .6, .0, .9), "q_d": ((.17, .18, .16), .8, .5, .0, .9)}); ps = np.array(posts); xs = lambda y: float(np.interp(y, ps[:, 1], ps[:, 0])); protos = []
    for k, (kind, lk, h) in enumerate((("man-lungi", "q_a", 1.66), ("man-dhoti", "q_b", 1.69), ("man-trousers", "q_c", 1.71), ("gang-blanket", "q_d", 1.67), ("man-lungi", "q_c", 1.62), ("man-trousers", "q_b", 1.68), ("man-dhoti", "q_a", 1.64))): q = PP.person(f"ACV_q{k}", kind, h, coll=col); PP.look(q, lk); q.location = (0, -60, 0); protos.append(q)
    y = E("Y0", "3.1"); n = 0
    while y < E("Y1", "40"):
        for lane in range(1 if y < E("TWO", "9") else 2):
            p = protos[(n * 3 + lane * 2) % len(protos)]; x = (xs(min(y, ps[-1, 1])) if y < 27 else xs(ps[-1, 1]) + (y - 27) * .02) - E("SIDE", ".62") - lane * .72 + rs.uniform(-.13, .13); yy = y + rs.uniform(-.1, .1) + lane * .33; e = D.objects.new(f"ACV_queue_{n}", None); col.objects.link(e); e.location = (x, yy, gz(x, yy, GN)); e.rotation_euler.z = math.radians(rs.uniform(-13, 13) + E("TURN", "0")); s = rs.uniform(.95, 1.05)
            for c in p.children: q = c.copy(); col.objects.link(q); q.parent = e; q.matrix_parent_inverse = Matrix(); q.matrix_basis = c.matrix_local.copy(); e.scale = (s,) * 3
            n += 1
        y += rs.uniform(.62, .80)
    log("people", n); ca, la, lens, fst, foc = Vector((1.05, -1.4, 2.35)), Vector((-.55, 14, 1.25)), 34, 4.0, Vector((-.5, 6, 1.4))
elif SHOT == "TENT":
    for o in sc.objects:
        if o.name.startswith(("ACV_cam_", "ACV_cassette", "ACV_cam")) and o.type != "CAMERA": o.hide_render = True
    dg_ = bpy.context.evaluated_depsgraph_get(); wet_ = set()      # dry ground: the lamp made a wet streak on it
    for x_, y_ in ((-1.4, -1.0), (-.9, 1.0), (-1.2, -3.0), (-.5, 2.2)):
        ok, p_, n_, i_, o_, _ = sc.ray_cast(dg_, Vector((x_, y_, .9)), Vector((0, 0, -1)))
        if ok: wet_.add(o_.name)
    log("ground under the streak", wet_)
    for m in {sl.material for n in wet_ for sl in D.objects[n].material_slots if sl.material}:
        for b_ in [q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]:
            for l_ in list(b_.inputs["Roughness"].links): m.node_tree.links.remove(l_)
            b_.inputs["Roughness"].default_value = .95; b_.inputs["Specular IOR Level"].default_value = .15; b_.inputs["Coat Weight"].default_value = 0; log("dry", m.name)
        for b_ in [q for q in m.node_tree.nodes if q.type == "BSDF_GLOSSY"]: b_.inputs["Roughness"].default_value = .9; log("glossy made dull", m.name)
    wb = [q for q in D.objects["ACV_white_elder"].children_recursive if q.type == "MESH" and "noface" in q.data.attributes]; t_ = FC.away(D.objects["ACV_white_elder"], CQ or Vector((-2.6, -7.5, 1.55))); log("elder, away", round(t_, 1)); og = PP.load("elder-namaste"); co_ = np.empty(len(og.vertices) * 3, np.float32); og.vertices.foreach_get("co", co_)
    for q in wb:      # his untouched shape again: in the finished scene his fingertips had bent a little with the turned head
        if len(q.data.vertices) == len(og.vertices): q.data.vertices.foreach_set("co", co_); q.data.update(); log("fresh shape", q.name)
        else: log("OTHER MESH", len(q.data.vertices), len(og.vertices))
    [(FC.smooth_baked(q), FC.turn_baked(q, max(-34, min(34, t_)), E("NOD", "6"), hands=True)) for q in wb]
    el = D.objects["ACV_white_elder"].matrix_world.translation; log("elder", [round(v, 2) for v in el]); ca, la, lens, fst, foc = Vector((-2.6, -7.5, 1.55)), Vector((el.x - .55, el.y, 1.12)), 88, 2.2, el + Vector((0, 0, 1.1))
elif SHOT == "TAKEN":      # VI, 28:23: "In December 1994, he takes a police officer." The track at dusk of V S18 (renders/CH05_S18_track_v1.blend), other men on it: the red one in front, the officer, pale, between 2 dark men with rifles; they walk away from us into the mist
    import dhoti3d as DH
    for o in [o for o in D.objects if o.name.startswith(("ACV_fig_", "ACV_light_srinivas"))]: D.objects.remove(o)
    GN = ["ACV_slope", "ACV_track"]; G_ = lambda x, y: gz(x, y, GN); PP.LOOKS["officer_pale"] = PP.LOOKS["pale"]; way = Vector((E("WX", ".02"), 1)).normalized()
    for n, kind, lk, h, x, y, ph, gun in (("red", "leader-tall", "red_soft", 1.80, .30, 15.1, .10, True), ("pale", "man-trousers", "officer_pale", 1.72, .58, 12.7, .62, False), ("dark_a", "gang-lungi", "gang_dark", 1.66, -.35, 13.3, .35, True), ("dark_b", "gang-blanket", "gang_dark", 1.70, 1.15, 10.9, .85, True)):
        f = PP.person("ACV_" + n, kind, h, coll=col); PP.look(f, lk); f.location = (x, y, G_(x, y)); f.rotation_euler.z = math.atan2(-way.x, way.y); back_of_head(f, CQ or Vector((-.85, 5.6, 1.55)), 24); PP.rifle(f, coll=col) if gun else None
        try: (DH if kind in DH.KINDS else W).walk(f, start=(x, y), frames=(1, int(E("N", "384")) + 3 if E("MOVE", "0") else 40), phase=ph, speed=.80, ground=G_)
        except Exception as ex: log("walk", n, ex)
        if n in ("red", "pale"): light("ACV_on_" + n, "AREA", (x - 1.8, y - 3.4, 3.4), (x, y, 1.1), E("LRED", "30") if n == "red" else E("LPALE", "34"), (1.0, .95, .90) if n == "red" else (.84, .96, .94), 1.2, only("only_" + n, [q for q in f.children_recursive if q.type == "MESH"]))
    sc.frame_set(FR); ca, la, lens, fst, foc = Vector((-.85, 5.6, 1.55)), Vector((.45, 14.5, 1.05)), 40, 2.8, Vector((.45, 13.2, 1.1))
elif SHOT == "HERO":      # VI, 28:34: "And the right to make a film about his life. With himself as the hero." The red figure from behind before a film camera and a film lamp, at night in a clearing (renders/CH05_S08_lantern_v4.blend)
    for o in [o for o in D.objects if o.name.startswith(("lampA", "ACV_lantern", "ACV_fig", "ACV_blanket", "ACV_mat", "ACV_roll", "ACV_tarp", "ACV_tent", "ACV_peg", "ACV_stick", "ACV_ash", "ACV_burnt", "ACV_char", "ACV_stone", "ACV_ember", "ACV_bag", "ACV_pot", "ACV_kettle"))]: D.objects.remove(o)
    for o in [o for o in sc.objects if o.type == "MESH" and o.matrix_world.translation.length < 2.2 and max(o.dimensions) < 1.2]: o.hide_render = True
    GN = ["ACV_forest_floor", "ACV_camp_ground"]; G_ = lambda x, y: gz(x, y, GN); fx, fy = E("FX", "1.35"), E("FY", "1.35"); f = PP.person("ACV_red", "leader-tall", 1.80, coll=col); PP.look(f, "red_soft"); f.location = (fx, fy, G_(fx, fy)); f.rotation_euler.z = math.radians(E("FT", "-4")); back_of_head(f, CQ or Vector((.62, -2.55, 1.42)), E("MOST", "24")); me = [q for q in f.children_recursive if q.type == "MESH"]
    bl = D.materials.new("ACV_filmcam"); bl.use_nodes = True; b_ = bl.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.012, .014, .014, 1); b_.inputs["Roughness"].default_value = .42; gl = bl.copy(); gl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .05; wd = bl.copy(); wd.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.10, .065, .035, 1)
    def cyl(a, b2, r, m, seg=40, r2=None): a, b2 = Vector(a), Vector(b2); bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b2 - a).length, location=(a + b2) / 2); q = bpy.context.object; q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (b2 - a).to_track_quat("Z", "Y"); q.data.materials.append(m); bv = q.modifiers.new("b", "BEVEL"); bv.width = .006; bv.segments = 2; bv.limit_method = "ANGLE"; return q
    def box(c_, s_, m): bpy.ops.mesh.primitive_cube_add(size=1, location=c_); q = bpy.context.object; q.scale = s_; q.data.materials.append(m); bv = q.modifiers.new("b", "BEVEL"); bv.width = .012; bv.segments = 3; return q
    cx, cy = E("CX", "-.15"), E("CYY", "4.3"); z0 = G_(cx, cy); ct = D.objects.new("ACV_filmcam_root", None); sc.collection.objects.link(ct); parts = [box((0, 0, 1.46), (.19, .42, .24), bl), cyl((0, -.205, 1.47), (0, -.36, 1.47), .052, bl), cyl((0, -.355, 1.47), (0, -.362, 1.47), .046, gl), box((0, -.40, 1.47), (.21, .10, .17), bl), cyl((-.04, -.06, 1.71), (.04, -.06, 1.71), .135, bl, 56), cyl((-.04, .19, 1.70), (.04, .19, 1.70), .135, bl, 56), cyl((.10, .02, 1.50), (.10, .30, 1.53), .028, bl), cyl((0, 0, 1.34), (0, 0, 1.22), .07, bl), cyl((.02, .10, 1.30), (.20, .55, 1.16), .011, bl)]
    for a_ in (90, 212, 328): r_ = math.radians(a_); parts.append(cyl((.05 * math.cos(r_), .05 * math.sin(r_), 1.24), (.52 * math.cos(r_), .52 * math.sin(r_), 0), .020, wd))
    for q in parts: q.parent = ct
    ct.location = (cx, cy, z0); ct.rotation_euler.z = math.atan2(fx - cx, -(fy - cy)) * 1.0
    lx, ly = E("LX", "-1.45"), E("LY", "4.75"); z1 = G_(lx, ly); stand = [cyl((lx, ly, z1 + .1), (lx, ly, z1 + 2.15), .016, bl)] + [cyl((lx, ly, z1 + .75), (lx + .5 * math.cos(t), ly + .5 * math.sin(t), z1), .012, bl) for t in (.4, 2.5, 4.6)]; hd = Vector((lx, ly, z1 + 2.28)); to = (Vector((fx, fy, G_(fx, fy) + 1.25)) - hd).normalized(); cyl(hd - to * .26, hd + to * .12, .13, bl, 48, .185); lm = D.materials.new("ACV_filmlamp"); lm.use_nodes = True; lm.node_tree.nodes.clear(); eo = lm.node_tree.nodes.new("ShaderNodeOutputMaterial"); em = lm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, .78, .50, 1); em.inputs[1].default_value = E("LAMPE", "26"); lm.node_tree.links.new(em.outputs[0], eo.inputs[0]); q = cyl(hd + to * .122, hd + to * .128, .165, lm, 48)
    hm_ = D.materials.new("ACV_filmhalo"); hm_.use_nodes = True; n_, l_ = hm_.node_tree.nodes, hm_.node_tree.links; n_.clear(); oo = n_.new("ShaderNodeOutputMaterial"); ad = n_.new("ShaderNodeAddShader"); tr = n_.new("ShaderNodeBsdfTransparent"); e2 = n_.new("ShaderNodeEmission"); e2.inputs[0].default_value = (1, .66, .36, 1); tc_ = n_.new("ShaderNodeTexCoord"); le = n_.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; l_.new(tc_.outputs["Object"], le.inputs[0]); mr_ = n_.new("ShaderNodeMapRange"); mr_.inputs[1].default_value = 0; mr_.inputs[2].default_value = 1; mr_.inputs[3].default_value = 1; mr_.inputs[4].default_value = 0; l_.new(le.outputs["Value"], mr_.inputs[0]); pw = n_.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.2; l_.new(mr_.outputs[0], pw.inputs[0]); mu_ = n_.new("ShaderNodeMath"); mu_.operation = "MULTIPLY"; mu_.inputs[1].default_value = E("HALO", ".55"); l_.new(pw.outputs[0], mu_.inputs[0]); l_.new(mu_.outputs[0], e2.inputs[1]); l_.new(tr.outputs[0], ad.inputs[0]); l_.new(e2.outputs[0], ad.inputs[1]); l_.new(ad.outputs[0], oo.inputs[0])
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON", location=hd + to * .25); hq = bpy.context.object; hq.name = "ACV_film_halo"; hq.scale = (E("HR", "1.9"),) * 3; hq.data.materials.append(hm_); hq.visible_diffuse = hq.visible_glossy = hq.visible_shadow = False
    for s_ in (-1, 1): d_ = box(hd + to * .20 + Vector((to.y, -to.x, 0)).normalized() * .20 * s_, (.008, .17, .30), bl); d_.rotation_euler.z = math.atan2(-to.x, to.y) + s_ * .45
    sp = D.lights.new("ACV_filmlight", "SPOT"); sp.energy = E("SPOT", "700"); sp.color = (1.0, .80, .56); sp.spot_size = math.radians(64); sp.spot_blend = .6; sp.shadow_soft_size = .12; so = D.objects.new("ACV_filmlight", sp); sc.collection.objects.link(so); so.location = hd + to * .14; so.rotation_euler = to.to_track_quat("-Z", "Y").to_euler()
    light("ACV_onred", "AREA", (fx - 1.6, fy - 2.6, 2.6), (fx, fy, 1.15), E("RED", "20"), (1.0, .92, .88), 1.0, only("only_red", me)); ca, la, lens, fst, foc = Vector((.62, -2.55, 1.42)), Vector((.18, 4.4, 1.30)), 33, 4.0, Vector((fx, fy + .8, 1.4))
elif SHOT == "RIVER":      # X, 48:52: "1989. A girl's fetching water from the river. Veerappan notices her." The red figure on the near bank, from straight behind (user, 2 Jan 18:05: "No faces please"); further down the river, on a stone, only her brass pot. She is not shown (renders/final/CH10_S04_river-1989_v1.blend)
    GN = ["ACV_river_bank", "ACV_forest_floor"]; G_ = lambda x, y: gz(x, y, GN); ca = CQ or Vector((E("CX", "-1.75"), E("CYY", "-1.7"), E("CZ", ".80"))); fx, fy = E("FX", "-3.02"), E("FY", "3.9"); pn = Vector((E("POTX", ".14"), E("POTY", "9.6"), 0)); po, st = D.objects["ACV_sub_pot"], D.objects["ACV_step_2"]; mv = pn - po.matrix_world.translation; mv.z = 0
    for o in (po, st): o.animation_data_clear(); o.location = o.location + mv
    bpy.context.view_layer.update(); pot = po.matrix_world.translation; f = PP.person("ACV_red", "leader-tall", 1.80, coll=col, mirror=E("MIR", "0") > 0); PP.look(f, "red_soft"); f.location = (fx, fy, G_(fx, fy) - .02); f.rotation_euler.z = math.atan2(-(pot.x - fx), pot.y - fy) + math.radians(E("FT", "26")); back_of_head(f, ca, E("MOST", "9")); stand_still(f); PP.rifle(f, coll=col); me = [q for q in f.children_recursive if q.type == "MESH"]; log("red at", [round(v, 2) for v in f.location], "pot", [round(v, 2) for v in pot])
    light("ACV_onred", "AREA", (fx - .6, fy - 3.4, 3.0), (fx, fy, 1.1), E("RED", "26"), (1.0, .90, .84), 1.4, only("only_red", me)); sc.frame_set(FR); la, lens, fst, foc = Vector((E("LKX", "-1.05"), 9.0, E("LKZ", "1.22"))), E("LENS", "36"), 5.0, Vector((fx, fy, 1.0))
# ---------------------------------------------------------------- camera and render
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; ca, la, lens = Vector(q[:3]), Vector(q[3:6]), q[6]
cam = sc.camera; cam.animation_data_clear(); cam.data.animation_data_clear(); [cam.constraints.remove(c) for c in list(cam.constraints)]; cam.parent = None; cam.rotation_mode = "QUATERNION"; cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.scale = (1, 1, 1); cam.data.lens = lens; cam.data.shift_x = cam.data.shift_y = 0; cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = (foc - ca).dot((la - ca).normalized()); cam.data.dof.aperture_fstop = E("FST", str(fst)); sc.view_settings.exposure = E("EXP", str(sc.view_settings.exposure)); bpy.context.view_layer.update()
for o in sc.objects:      # glow discs look at the camera again
    if "halo" in o.name and o.type == "MESH": o.animation_data_clear(); o.rotation_mode = "XYZ"; q_ = o.matrix_world.translation; par = o.parent; o.parent = None; o.location = q_; o.rotation_euler = (cam.location - q_).to_track_quat("Z", "Y").to_euler()
if E("MOVE", "0"): exec(compile(open(os.path.join(HERE, "answers_2jan_moves.py"), encoding="utf8").read(), "answers_2jan_moves", "exec"))
if OUTB != "-": bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
if STILL == "-": FC.check(log=log) if E("CHECK", "0") else None; print("SAVED", OUTB, flush=True); sys.exit()
cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in cp.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = PCT; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.use_motion_blur = False
if os.environ.get("SWEEP"):      # seated men: which turn of the head shows least of the front? ("SWEEP=-10,-20,-30 SHOT=MIRROR")
    for t_ in os.environ["SWEEP"].split(","): ST.key(f, FR, turn=float(t_)); sc.frame_set(FR); bpy.context.view_layer.update(); r_ = FC.check(log=lambda *a: None); log("turn", t_, [(round(q[1] * 100, 1), q[2]) for q in r_]); sc.render.filepath = STILL.replace(".png", "_%s.png" % t_); bpy.ops.render.render(write_still=True)
    sys.exit()
FC.check(log=log); sc.render.filepath = STILL; bpy.ops.render.render(write_still=True); print("DONE", STILL, flush=True)
