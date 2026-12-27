"""Any pose for the detailed people of people3d.py (PC, 27 Dec 2026): aiming, kneeling, waiting. walk3d.py is for walks, this one is for men who stand, kneel or hold something. Only ever seen from behind.
    import people3d as PP, pose3d as PO
    f = PO.cop("ACV_cop_1", "stand_aim", height=1.72)          a man in the olive uniform, cap, rifle in his hands; feet on z = 0, he looks along +Y; f.location / f.rotation_euler.z put him anywhere
    f["muzzle"]                                                 the end of his rifle, in his own metres (for the flash)
How: a skeleton with arms, legs, spine and head goes into a clean copy of the model (Blender's automatic weights), and the new places of the joints move the skin. All lengths are shares of his height; x = right, y = forward, z = up"""
import bpy, bmesh, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
# the joints in the model's own frozen step, read off its back and side pictures
REST = {"leader-olive": dict(pelvis=(0, .022, .50), chest=(0, .010, .70), neck=(0, .030, .845), top=(0, .046, .985), LS=(-.092, -.008, .785), LE=(-.123, -.029, .622), LW=(-.141, -.012, .475), LF=(-.135, 0, .41), RS=(.098, -.002, .785), RE=(.134, .012, .652), RW=(.120, .160, .775), RF=(.112, .185, .815),
                             LH=(-.045, .022, .49), LK=(-.055, .065, .285), LA=(-.042, -.135, .120), LT=(-.040, -.125, .030), RH=(.045, .022, .49), RK=(.038, -.012, .285), RA=(.022, -.005, .065), RT=(.030, .070, .012))}
BONES = [("pelvis", "pelvis", "chest"), ("chest", "chest", "neck"), ("head", "neck", "top"), ("Lup", "LS", "LE"), ("Lfo", "LE", "LW"), ("Lha", "LW", "LF"), ("Rup", "RS", "RE"), ("Rfo", "RE", "RW"), ("Rha", "RW", "RF"), ("Lth", "LH", "LK"), ("Lsh", "LK", "LA"), ("Lft", "LA", "LT"), ("Rth", "RH", "RK"), ("Rsh", "RK", "RA"), ("Rft", "RA", "RT")]
_w = {}


def weights(kind, me):
    """automatic weights, worked out on a clean, simple copy (they fail on the TRELLIS mesh itself)"""
    if kind in _w: return _w[kind]
    J = REST[kind]; sc = bpy.context.scene; o = bpy.data.objects.new("tmpw", me.copy()); sc.collection.objects.link(o); md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = .007; dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = new; ar = bpy.data.objects.new("tmpa", bpy.data.armatures.new("tmpa")); sc.collection.objects.link(ar)
    for x in bpy.context.view_layer.objects: x.select_set(False)
    bpy.context.view_layer.objects.active = ar; ar.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for n, a, b in BONES: e = ar.data.edit_bones.new(n); e.head, e.tail = J[a], J[b]
    bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active = ar; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); names = [b[0] for b in BONES]; G = np.zeros((len(new.vertices), len(names))); ix = {g.index: names.index(g.name) for g in o.vertex_groups if g.name in names}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in ix: G[v.index, ix[g.group]] = g.weight
    s = G.sum(1); print("POSE points without a bone:", int((s < 1e-4).sum()), "of", len(s)); G[s < 1e-4, 1] = 1; kd = KDTree(len(new.vertices)); [kd.insert(v.co, v.index) for v in new.vertices]; kd.balance(); near = [kd.find_n(v.co, 4) for v in me.vertices]; ix = np.array([[q[1] for q in t] for t in near]); d = 1 / (np.array([[q[2] for q in t] for t in near]) + 1e-4); d /= d.sum(1, keepdims=True); G = (G[ix] * d[:, :, None]).sum(1); G = G ** 1.5; bpy.data.objects.remove(o); bpy.data.objects.remove(ar); _w[kind] = G / G.sum(1, keepdims=True); return _w[kind]


def turn_to(u, v, twist=0.0):
    u, v = Vector(u).normalized(), Vector(v).normalized(); R = u.rotation_difference(v).to_matrix(); return Matrix.Rotation(twist, 3, v) @ R


def reach(S, W_, l1, l2, pole):
    """where the elbow or the knee is, when the shoulder is at S and the hand at W_; pole = the side it points to"""
    S, W_, p = Vector(S), Vector(W_), Vector(pole); d = W_ - S; L = min(d.length, .998 * (l1 + l2)); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - a * a)); q = (p - u * p.dot(u)).normalized(); return S + u * a + q * h, S + u * L


def press(a):
    """the cap presses his hair flat, or it comes through the cloth"""
    w = np.clip((a[:, 2] - .920) / .012, 0, 1); q = np.hypot(a[:, 0] / .0525, (a[:, 1] - .046) / .0650); k = np.where(q > 1, 1 / np.maximum(q, 1e-6), 1) * w + 1 - w; a = a.copy(); a[:, 0] *= k; a[:, 1] = .046 + (a[:, 1] - .046) * k; top = .972 - .010 * np.clip(q, 0, 1) ** 3; a[:, 2] = np.minimum(a[:, 2], top); return a


def pose(kind, T):
    """T: new places of joints (the ones that aren't named move with their parent), yaw/tilt of head in degrees. Gives the moved points and the matrix of the head"""
    J = {k: Vector(v) for k, v in REST[kind].items()}; me = PP.load(kind); G = weights(kind, me); n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(np.float64); a = press(a) if T.get("cap") else a; ln = lambda p, q: (J[p] - J[q]).length; M = {}
    drop = Vector(T.get("drop", (0, 0, 0))); lean = Matrix.Rotation(math.radians(-T.get("lean", 0)), 3, "X") @ Matrix.Rotation(math.radians(T.get("twist", 0)), 3, "Z"); P0 = J["pelvis"]; body = lambda p: P0 + drop + lean @ (Vector(p) - P0); half = lambda p: P0 + drop + Matrix.Rotation(math.radians(-T.get("lean", 0)) / 2, 3, "X") @ Matrix.Rotation(math.radians(T.get("twist", 0)) / 2, 3, "Z") @ (Vector(p) - P0)
    f4 = lambda R, h0, h1: Matrix.Translation(h1) @ R.to_4x4() @ Matrix.Translation(-h0); M["pelvis"] = f4(Matrix.Rotation(math.radians(-T.get("lean", 0)) / 2, 3, "X") @ Matrix.Rotation(math.radians(T.get("twist", 0)) / 2, 3, "Z"), P0, P0 + drop); M["chest"] = f4(lean, P0, P0 + drop); hy, ht, hn = (math.radians(v) for v in T.get("head", (0, 0, 0))); nk = body(J["neck"]); M["head"] = f4(Matrix.Rotation(hy, 3, "Z") @ Matrix.Rotation(ht, 3, "Y") @ Matrix.Rotation(-hn, 3, "X") @ lean, J["neck"], nk); J2 = {}
    for s in "LR":
        S, E, W_, F = (J[s + k] for k in "SEWF"); S2 = body(S) + Vector(T.get(s + "lift", (0, 0, 0)))
        if s + "hand" in T: E2, W2 = reach(S2, T[s + "hand"], (S - E).length, (E - W_).length, T[s + "elbow"])
        else: E2, W2 = body(E), body(W_)
        M[s + "up"] = f4(turn_to(E - S, E2 - S2, math.radians(T.get(s + "roll", 0))), S, S2); R2 = turn_to(W_ - E, W2 - E2, math.radians(T.get(s + "roll", 0))); M[s + "fo"] = f4(R2, E, E2); M[s + "ha"] = f4(turn_to(F - W_, T[s + "grip"]) if s + "grip" in T else R2, W_, W2); J2[s + "W"] = W2; J2[s + "E"] = E2
        H, K_, A, B_ = (J[s + k] for k in "HKAT"); H2 = P0 + drop + (H - P0)
        if s + "foot" in T: K2, A2 = reach(H2, T[s + "foot"], (H - K_).length, (K_ - A).length, T.get(s + "knee", (0, 1, 0)))
        else: K2, A2 = K_ + drop, A + drop
        M[s + "th"] = f4(turn_to(K_ - H, K2 - H2), H, H2); M[s + "sh"] = f4(turn_to(A - K_, A2 - K2), K_, K2); toe = Vector(T.get(s + "toe", B_ - A)); M[s + "ft"] = f4(turn_to(B_ - A, toe), A, A2)
    Q = np.zeros_like(a); h = np.column_stack([a, np.ones(n)])
    for i, (b, _, _) in enumerate(BONES): Q += (h @ np.array(M[b])[:3].T) * G[:, i:i + 1]
    Q[:, 2] = np.where(Q[:, 2] < 0, Q[:, 2] * .1, Q[:, 2]); return Q.astype(np.float32), M, J2


# ---------------------------------------------------------------- the poses. gun = butt, direction, turn of the rifle
R35 = math.radians(33); DIR = (-math.sin(R35), math.cos(R35), .0)      # he stands turned to the right behind his rifle: in his own frame it points to the left. cop() turns him back, so he shoots along +Y
B = Vector((.088, .062, .800)); at = lambda k, dz=0.0: B + Vector(DIR) * k + Vector((0, 0, dz))
SIDE = Vector((DIR[1], -DIR[0], 0))
AIM = dict(turn=-33, head=(33, 11, 6), Rhand=at(.185, -.020), Relbow=(1, -.25, -.45), Rgrip=(-.5, .7, .3), Lhand=at(.345, -.006) - SIDE * .016, Lelbow=(-.35, 0, -1), Lgrip=(.10, .30, .95), Rlift=(-.008, .012, .012), Llift=(.012, .030, .006), gun=(B, DIR))
POSES = {
    "stand_aim": dict(AIM, lean=5, Lfoot=(-.075, .105, .064), Ltoe=(-.01, .075, -.052), Rfoot=(.070, -.105, .064), Rtoe=(.045, .060, -.052)),
    "kneel_aim": dict(AIM, drop=(0, 0, -.232), lean=7, Lfoot=(-.072, .185, .064), Lknee=(-.1, 1, .6), Ltoe=(-.01, .075, -.052), Rfoot=(.075, -.190, .050), Rknee=(.15, 1, -.7), Rtoe=(.01, -.02, -.075)),
    "ready": dict(turn=-12, lean=2, head=(12, 0, 2), gun=(Vector((.110, .045, .690)), (-.46, .62, -.50)), Rhand=Vector((.110, .045, .690)) + Vector((-.46, .62, -.50)).normalized() * .175, Relbow=(.8, -.8, -.4), Rgrip=(-.4, .5, -.6), Lhand=Vector((.110, .045, .690)) + Vector((-.46, .62, -.50)).normalized() * .345, Lelbow=(-.8, -.3, -.6), Lgrip=(.4, .4, -.2),
                  Lfoot=(-.070, .035, .064), Ltoe=(-.02, .075, -.052), Rfoot=(.070, -.035, .064), Rtoe=(.035, .068, -.052)),
}
for k in ("kneel_aim",):      # what he holds goes down with him
    p = POSES[k]; d = Vector(p["drop"]); p["Rhand"], p["Lhand"], p["gun"] = p["Rhand"] + d, p["Lhand"] + d, (p["gun"][0] + d, p["gun"][1])


def torn(me, Q):
    """where 2 parts touched in the frozen step (shoe on shoe, hand on hip) the new pose pulls thin strips of skin between them: those faces go"""
    n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); l0, l1 = (np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1) for p in (a, Q)); bad = (l1 > .022) & (l1 > 3.2 * l0); me.vertices.foreach_set("co", Q.ravel()); b = bmesh.new(); b.from_mesh(me); b.edges.ensure_lookup_table(); fs = {f for i in np.nonzero(bad)[0] for f in b.edges[i].link_faces}; bmesh.ops.delete(b, geom=list(fs), context="FACES"); b.to_mesh(me); b.free(); me.update(); print("POSE strips gone:", len(fs))


def shade(me):
    """no face, also not half of one: from the ears forward his head is only a shadow (a 2nd material on those faces)"""
    m = bpy.data.materials.get("PPL_face_shadow")
    if not m: m = bpy.data.materials.new("PPL_face_shadow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .011, .010, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); ix = np.zeros(n, np.int32); me.polygons.foreach_get("material_index", ix); ix[(c[:, 2] > .846) & (c[:, 1] > .004)] = len(me.materials); me.materials.append(m); me.polygons.foreach_set("material_index", ix)


def cap(name, mat):
    """a plain field cap: straight sides, flat top, a short peak that grows out of its front edge. Sizes in shares of his height, 0 = the middle of his head at the hairline"""
    V, F, n = [], [], 48; ring = [(1.0, 1.0, -.012), (1.02, 1.015, .004), (1.0, 1.0, .016), (.95, .96, .0245), (.86, .88, .0295), (.62, .66, .0325)]; RX, RY = .0565, .0690
    for rx, ry, z in ring: V += [(RX * rx * math.cos(6.2832 * i / n), RY * ry * math.sin(6.2832 * i / n), z + .006 * math.sin(6.2832 * i / n)) for i in range(n)]
    for r in range(len(ring) - 1): F += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
    c = len(V); V.append((0, 0, .0335)); F += [((len(ring) - 1) * n + i, (len(ring) - 1) * n + (i + 1) % n, c) for i in range(n)]; b, m = len(V), 21
    for ex, dz in ((-.004, .003), (1, -.008), (1, -.011), (-.004, -.001)):      # inner edge above, outer edge above, outer edge below, inner edge below
        for t in np.linspace(.42, math.pi - .42, m): s = (math.sin(t) - math.sin(.42)) / (1 - math.sin(.42)); k = ex * .036 * max(0, s) ** .6 if ex > 0 else ex; V.append(((RX + (.004 if ex > 0 else -.002)) * math.cos(t), RY * math.sin(t) + k, -.008 + .006 * math.sin(t) + dz * (s if ex > 0 else 1)))
    for r in range(3): F += [(b + r * m + i, b + r * m + i + 1, b + (r + 1) * m + i + 1, b + (r + 1) * m + i) for i in range(m - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); [setattr(p, "use_smooth", True) for p in me.polygons]; return me


def cop(name, how="stand_aim", height=1.72, look="police", coll=None, gun=True, hat=True, extra=None):
    """a policeman, no badge, no face, no name"""
    if look == "police" and "police" not in PP.LOOKS: PP.LOOKS["police"] = ((.30, .33, .27), .80, .62, .0, .85)
    kind = "leader-olive"; coll = coll or bpy.context.scene.collection; T = dict(POSES[how], cap=hat, **(extra or {})); f = PP.person(name, kind, height, False, coll); o = next(c for c in f.children if c.name.endswith("_body")); me = o.data.copy(); me.name = name + "_" + how; Q, M, J2 = pose(kind, T); shade(me); torn(me, Q); o.data = me; PP.look(f, look); [setattr(s, "link", "DATA") for s in o.material_slots if s.slot_index > 0 and me.materials[s.slot_index] and me.materials[s.slot_index].name == "PPL_face_shadow"]; Rz = Matrix.Rotation(math.radians(T.get("turn", 0)), 4, "Z"); piv = bpy.data.objects.new(name + "_turn", None); coll.objects.link(piv); piv.parent = f; piv.rotation_euler.z = math.radians(T.get("turn", 0)); o.parent = piv; o.location = (0, 0, 0); f["pose"] = how
    if hat:
        m = bpy.data.materials.get("PPL_cap") or bpy.data.materials.new("PPL_cap"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.040, .046, .036, 1); b.inputs["Roughness"].default_value = .85; c = bpy.data.objects.new(name + "_cap", cap(name + "_cap", m)); coll.objects.link(c); c.parent = piv; Hm = M["head"] @ Matrix.Translation((0, .046, .944)); c.matrix_basis = Matrix.Scale(height, 4) @ Hm
    if gun:
        r = bpy.data.objects.new(name + "_rifle", PP.load("rifle")); coll.objects.link(r); r.parent = piv; bt, d = Vector(T["gun"][0]), Vector(T["gun"][1]).normalized(); ln = 1.08 / 1.70; x = -d; z = Vector((0, 0, 1)); z = (z - x * z.dot(x)).normalized(); y = z.cross(x); r.matrix_basis = Matrix.Scale(height, 4) @ Matrix.Translation(bt + d * ln / 2 - z * .070 * ln) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(ln, 4)
        for sl in r.material_slots:
            m = bpy.data.materials.get("PPL_rifle_dark")
            if not m: m = sl.material.copy(); m.name = "PPL_rifle_dark"; N, L = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); bc = b.inputs["Base Color"]; hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .35; hs.inputs["Value"].default_value = .40; (L.new(bc.links[0].from_socket, hs.inputs["Color"]), L.new(hs.outputs[0], bc)) if bc.links else None
            sl.link = "OBJECT"; sl.material = m
        mz = Rz @ ((bt + d * (ln + .012)) * height); f["muzzle"] = tuple(mz)
    return f
