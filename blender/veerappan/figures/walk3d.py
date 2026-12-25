"""Makes the detailed people from people3d.py walk (Mac, 25 Dec 2026). They are only ever seen from behind.
    import people3d as PP, walk3d as W
    f = PP.person("ACV_man", "elder-white-dhoti", height=1.70); PP.look(f, "gold"); PP.rifle(f) or PP.rope(f, ...)      before walk(), so they go along
    W.walk(f, start=(0, 0), frames=(1, 240), phase=.3)        walks along its own +Y, the feet stay where they are put down
How: each model is 1 frozen step. A walk is worked out for the leg bones (hip, knee, ankle), 24 poses for 1 cycle (2 steps), and stored as shape keys.
    way "cloth"   for a long dhoti or lungi: bare feet follow the bones; cloth never belongs to 1 leg: at each height it is stretched from the leg behind to the leg in front
    way "bones"   for bare legs, a short lungi or trousers: an ordinary skeleton with Blender's automatic weights (a long cloth is torn to pieces by it)
    way "sway"    no leg movement, only a small sway and bob: only for men far off, whose feet can't be seen
MEN says which way fits which man; a new model needs a new line there.
Lengths are shares of the man's height; x = right, y = forward, z = up; L = left leg, R = right leg."""
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

POSES = 24
# joints in the frozen step, read off the side and back pictures; hem = no cloth below this; side = how much the cloth moves over to the leg behind; pitch = how far the heel is up, in degrees; stride = 2 steps
MEN = {
    "elder-white-dhoti": dict(way="cloth", stride=.50, cloth="light", hem=.075, side=.8, arm=None,
        L=dict(hip=(-.045, .033, .50), knee=(-.050, .085, .275), ankle=(-.047, .092, .050), ball=(-.047, .165, .012), heel=(-.047, .062, .010), pitch=0),
        R=dict(hip=(.045, .033, .50), knee=(.020, -.050, .290), ankle=(.004, -.142, .100), ball=(.004, -.120, .015), heel=(.004, -.213, .085), pitch=34)),
    "gang-lungi": dict(way="bones", stride=.58, cloth="grey", hem=.215, side=.2, arm=dict(top=(-.150, .070, .740), side=-1, swing=13),
        L=dict(hip=(-.060, .055, .50), knee=(-.075, .110, .275), ankle=(-.080, .117, .060), ball=(-.085, .195, .012), heel=(-.080, .083, .010), pitch=0),
        R=dict(hip=(.060, .055, .50), knee=(.083, -.085, .295), ankle=(.080, -.200, .085), ball=(.080, -.185, .020), heel=(.080, -.258, .115), pitch=47)),
}
_baked = {}


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def turn(v, ang): c, s = np.cos(ang), np.sin(ang); return np.stack([v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c], -1)      # in the (y, z) plane


def foot_path(q, D, mid, leg):
    """1 foot, seen from the hip: q = 0 the heel lands, 0 to .62 on the ground, then it swings. Gives (ankle y, z) and the pitch"""
    P = np.interp(q, [0, .08, .34, .62, .68, .90, 1], [-10, 0, 0, 38, 44, -4, -10]); on = .62
    up = np.radians(-leg["pitch"]); a, b, h = (np.array(leg[k][1:]) for k in ("ankle", "ball", "heel"))      # the foot's own shape, laid flat
    ab, ah = turn(a - b, -up), turn(a - h, -up)
    def ground(q, P):
        y = mid + D * (on / 2 - q)      # where the ankle would be with a flat foot
        ball, heel = np.array([y - ab[0], .012]), np.array([y - ah[0], .010]); r = np.radians(-P)
        return ball + turn(ab, r) if P >= 0 else heel + turn(ah, r)
    if q <= on: return ground(q, P), P
    A, B = ground(on, 38), ground(0, -10); t = (q - on) / (1 - on); T = 1 - on
    m0, m1 = (ground(on, 38) - ground(on - .01, np.interp(on - .01, [.34, .62], [0, 38]))) / .01 * T, np.array([-D * T, -.05 * T])
    p = (2 * t**3 - 3 * t**2 + 1) * A + (t**3 - 2 * t**2 + t) * m0 + (-2 * t**3 + 3 * t**2) * B + (t**3 - t**2) * m1
    return p + np.array([0, .018 * math.sin(math.pi * t)]), P


def lengths(M, k): H, K, A = (np.array(M[k][j][1:]) for j in ("hip", "knee", "ankle")); return np.linalg.norm(K - H), np.linalg.norm(A - K)


def bones(kind, stride=None):
    """for each of the 24 poses: hip, knee, ankle of both legs, the foot's pitch, and the body's own movement"""
    M = MEN[kind]; D = stride or M["stride"]; mid = M["L"]["hip"][1] - .030; out = []
    for i in range(POSES):
        p = i / POSES; b = dict(bob=-.008 * math.cos(4 * math.pi * (p - .06)), sway=-.011 * math.sin(2 * math.pi * (p - .03)), yaw=math.radians(-4) * math.cos(2 * math.pi * p), arm=math.cos(2 * math.pi * (p - .02)))
        for k, q in (("L", p), ("R", (p + .5) % 1)): b[k] = foot_path(q, D, mid, M[k])
        out.append(b)
    low = 0.0
    full = {k: sum(lengths(M, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2      # the models' 2 legs are not equally long: here they are
    def reach(low): return max(np.linalg.norm(np.array(M[k]["hip"][1:]) + [0, b["bob"] - low] - b[k][0]) / same for b in out for k in "LR")
    while reach(low) > .997 and low < .05: low += .001
    for b in out:
        b["low"] = low
        for k in "LR":
            H, K, A = (np.array(M[k][j][1:]) for j in ("hip", "knee", "ankle")); h = H + [0, b["bob"] - low]; a, pitch = b[k]; l1, l2 = (v * same / full[k] for v in lengths(M, k)); d = a - h; n = min(np.linalg.norm(d), .999 * (l1 + l2)); base = math.atan2(d[1], d[0]); kn = h + l1 * np.array([math.cos(base + (g := math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)))), math.sin(base + g)])      # the knee bends forward
            ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
            b[k] = dict(h=h, k=kn, a=a, thigh=ang(K - H, kn - h), shin=ang(A - K, a - kn), foot=-math.radians(pitch - M[k]["pitch"]), size=same / full[k])
    return out


def colour(me):
    """the model's own colour at every point"""
    im = next(n.image for m in me.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" or l.to_node.type in ("MIX", "RGBTOBW") for l in n.outputs[0].links)); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    c = np.zeros((len(me.vertices), 3), np.float32); c[vi] = px[np.clip((uv[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((uv[:, 0] % 1 * w).astype(int), 0, w - 1), :3]; return c


def spread(v, E, n):
    """softens a value over the skin of the model, n times"""
    N = len(v); deg = np.bincount(E.ravel(), minlength=N) + 1
    for _ in range(n): v = (v + np.bincount(E[:, 0], v[E[:, 1]], N) + np.bincount(E[:, 1], v[E[:, 0]], N)) / deg
    return v


def is_cloth(kind, me, a, E):
    c = colour(me); lum = c.mean(1); sat = (c.max(1) - c.min(1)) / (c.max(1) + 1e-4)
    raw = ((lum > .30) & (sat < .35)) if MEN[kind]["cloth"] == "light" else (sat < .30); raw = raw & (a[:, 2] > MEN[kind]["hem"])
    m = spread(raw.astype(np.float32), E, 25); m = (m > .5); return m | (a[:, 2] > .39)


def ready(kind, me, cut):
    """the model made ready to walk. TRELLIS models are many small pieces that only touch: they are welded. With cut, the skin is parted from the cloth at the hem, so nothing tears"""
    name = me.name + ("_cut" if cut else "_weld")
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    M = MEN[kind]; m = me.copy(); m.name = name; b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); b.to_mesh(m)
    if not cut: b.free(); return m
    n = len(m.vertices); a = np.empty(n * 3, np.float32); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3); E = np.empty(len(m.edges) * 2, np.int32); m.edges.foreach_get("vertices", E); cl = is_cloth(kind, m, a, E.reshape(-1, 2))
    at = m.attributes.new("cloth", "FLOAT", "POINT"); at.data.foreach_set("value", cl.astype(np.float32)); at = m.attributes.new("leg", "FLOAT", "POINT")
    J = {k: [np.array(M[k][j]) for j in ("hip", "knee", "ankle", "ball", "heel")] for k in "LR"}; near = {k: np.minimum.reduce([seg(a, J[k][1], J[k][2]), seg(a, J[k][2], J[k][3]), seg(a, J[k][2], J[k][4])]) for k in "LR"}; at.data.foreach_set("value", (near["R"] < near["L"]).astype(np.float32))
    b.free(); b = bmesh.new(); b.from_mesh(m); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if 0 < sum(cl[v.index] for v in f.verts) < len(f.verts)], context="FACES")
    todo = set(b.faces); bits = []; big = []
    while todo:      # loose scraps left by the cut
        isl, st = [], [todo.pop()]
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in todo: todo.remove(g); st.append(g)
        if len(isl) < 300 and max(v.co.z for f in isl for v in f.verts) < .40: bits += isl
        else: big.append(len(isl))
    print("WALK", kind, "pieces kept", sorted(big)[::-1][:8], "scraps gone:", len(bits), "faces"); bmesh.ops.delete(b, geom=bits, context="FACES"); b.to_mesh(m); b.free(); return m


def seg(p, u, v): d = v - u; t = np.clip(((p - u) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - u - t[:, None] * d, axis=1)


def leg_move(P, leg, b):
    """bare skin: thigh, shin and foot, softly joined at the knee and the ankle"""
    H, K, A = (np.array(leg[j][1:]) for j in ("hip", "knee", "ankle")); yz = P[:, 1:]; s = (A - K) / np.linalg.norm(A - K); wf = ease(-.022, .012, (yz - A) @ s); wk = ease(-.035, .035, (yz - K) @ s)[:, None]; wf = wf[:, None]
    th, sh, ft = b["h"] + turn(yz - H, b["thigh"]) * b["size"], b["k"] + turn(yz - K, b["shin"]) * b["size"], b["a"] + turn(yz - A, b["foot"]); return (th * (1 - wk) + sh * wk) * (1 - wf) + ft * wf


def leg_at(z, h, k, a, ax):
    """where the leg is at height z: y and x"""
    zs = np.array([a[1], k[1], h[1]]); zs = np.maximum.accumulate(zs + np.arange(3) * 1e-4); return np.interp(z, zs, [a[0], k[0], h[0]]), np.interp(z, zs, ax)


def body_move(P, b, M):
    z = P[:, 2]; Q = P.copy(); hy = M["L"]["hip"][1]; w = b["yaw"] * (1 - 1.9 * ease(.50, .80, z)) * (1 - .5 * ease(.83, .90, z)); r = b["sway"] * .9
    x, y = P[:, 0], P[:, 1] - hy; Q[:, 0] = x * np.cos(w) - y * np.sin(w) + b["sway"] - r * (z - .5); Q[:, 1] = x * np.sin(w) + y * np.cos(w) + hy; Q[:, 2] = z + b["bob"] - b["low"]; return Q


def bake(kind, me, way="cloth", stride=None):
    """24 x all points"""
    key = (me.name, way, stride)
    if key in _baked: return _baked[key]
    M = MEN[kind]; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(np.float64); B = bones(kind, stride); out = []
    if way == "sway":
        for b in B: out.append(body_move(a, dict(b, low=0, yaw=b["yaw"] * .6), M))
        _baked[key] = np.array(out, np.float32); return _baked[key]
    L, R = M["L"], M["R"]; x, y, z = a.T; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    w = np.zeros(n)
    if M["arm"]: am = M["arm"]; w = spread(ease(.118, .140, x * am["side"]) * ease(.74, .60, z) * (z > .33), E, 4)
    if way == "bones":
        W = auto_weights(kind, me); hand = np.maximum(ease(.44, .53, z), np.clip(w * 3, 0, 1))[:, None]; W = W * (1 - hand); W[:, 6] += hand[:, 0]; W /= W.sum(1, keepdims=True)
    else:
        cl, isL = np.empty(n, np.float32), np.empty(n, np.float32); me.attributes["cloth"].data.foreach_get("value", cl); me.attributes["leg"].data.foreach_get("value", isL); isL = 1 - isL
        zz = np.linspace(.06, .52, 47); sel = (cl > .9) & (z < .54) & (np.abs(x) < .13); back, front = np.empty(47), np.empty(47)
        for i, h in enumerate(zz): s = y[sel & (np.abs(z - h) < .014)]; back[i], front[i] = np.percentile(s, [3, 97]) if len(s) > 40 else (np.nan, np.nan)
        ok = ~np.isnan(back); soft = lambda v: np.convolve(np.pad(np.interp(zz, zz[ok], v[ok]), 3, "edge"), np.ones(7) / 7, "valid"); u = ease(0, 1, (y - np.interp(z, zz, soft(back))) / (np.interp(z, zz, soft(front)) - np.interp(z, zz, soft(back))))
        # the 2 legs at every height, in every pose: the one behind and the one in front. Soft in time, so the cloth comes a little late, as cloth does
        def pair(h):
            v = [leg_at(zz, *(h[k][j] for j in "hka"), [M[k][j][0] for j in ("ankle", "knee", "hip")]) for k in "LR"]; (yl, xl), (yr, xr) = v; d = yl - yr; f = .5 + .5 * np.tanh(d / .045); s = np.sqrt(d * d + .03**2); return np.array([(yl + yr - s) / 2, (yl + yr + s) / 2, xl * (1 - f) + xr * f, xl * f + xr * (1 - f)])
        rest = pair({k: dict(h=np.array(M[k]["hip"][1:]), k=np.array(M[k]["knee"][1:]), a=np.array(M[k]["ankle"][1:])) for k in "LR"}); C = np.array([pair(b) for b in B]) - rest; F = np.fft.rfft(C, axis=0); fr = np.arange(F.shape[0])[:, None, None]; C = np.fft.irfft(F * np.exp(-2 * (math.pi * fr * .028)**2 - 2j * math.pi * fr * .020), POSES, axis=0)
    for i, b in enumerate(B):
        T = body_move(a, b, M)
        if M["arm"]:
            am = M["arm"]; t = np.array(am["top"]); d = turn(T[:, 1:] - t[1:], math.radians(am["swing"]) * (b["arm"] - 1) * -1 * w); T[:, 1:] = t[1:] + d
        if way == "bones":
            Q = T * W[:, 6:7]
            for j, k in enumerate("LR"):
                H, K, A = (np.array(M[k][s][1:]) for s in ("hip", "knee", "ankle")); yz = a[:, 1:]
                for g, v in enumerate((b[k]["h"] + turn(yz - H, b[k]["thigh"]) * b[k]["size"], b[k]["k"] + turn(yz - K, b[k]["shin"]) * b[k]["size"], b[k]["a"] + turn(yz - A, b[k]["foot"]))): Q += np.column_stack([x, v]) * W[:, j * 3 + g:j * 3 + g + 1]
        else:
            skin = np.column_stack([x, leg_move(a, L, b["L"]) * isL[:, None] + leg_move(a, R, b["R"]) * (1 - isL[:, None])]); g = [np.interp(z, zz, C[i, j]) for j in range(4)]
            cloth = np.column_stack([x + M["side"] * (g[2] * (1 - u) + g[3] * u) + b["sway"] * ease(.10, .5, z), y + g[0] * (1 - u) + g[1] * u, z + b["bob"] - b["low"]]); up = (np.maximum(ease(.44, .53, z), w) * cl)[:, None]; low = skin * (1 - cl[:, None]) + cloth * cl[:, None]; Q = low * (1 - up) + T * up
        out.append(Q)
    _baked[key] = np.array(out, np.float32); return _baked[key]


def auto_weights(kind, me):
    """Blender's own automatic weights, worked out on a clean, simple copy (they fail on the TRELLIS mesh itself), for thigh, shin, foot (left, right) and the body"""
    M = MEN[kind]; sc = bpy.context.scene; o = bpy.data.objects.new("tmpw", me.copy()); sc.collection.objects.link(o); md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = .008; dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = new; ar = bpy.data.objects.new("tmpa", bpy.data.armatures.new("tmpa")); sc.collection.objects.link(ar)
    for x in bpy.context.view_layer.objects: x.select_set(False)
    bpy.context.view_layer.objects.active = ar; ar.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); names = []
    for k in "LR":
        for nme, p, q in (("thigh", "hip", "knee"), ("shin", "knee", "ankle"), ("foot", "ankle", "ball")): e = ar.data.edit_bones.new(k + nme); e.head, e.tail = M[k][p], M[k][q]; names.append(k + nme)
    e = ar.data.edit_bones.new("body"); e.head, e.tail = (0, .04, .5), (0, .06, .95); names.append("body"); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active = ar; print("AUTO", bpy.ops.object.parent_set(type="ARMATURE_AUTO"))
    W = np.zeros((len(new.vertices), 7)); ix = {g.index: names.index(g.name) for g in o.vertex_groups if g.name in names}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in ix: W[v.index, ix[g.group]] = g.weight
    s = W.sum(1); print("AUTO points without a bone:", int((s < 1e-4).sum()), "of", len(s)); W[s < 1e-4, 6] = 1; Er = np.empty(len(new.edges) * 2, np.int32); new.edges.foreach_get("vertices", Er); Er = Er.reshape(-1, 2); W = np.column_stack([spread(W[:, j], Er, 8) for j in range(7)]); kd = KDTree(len(new.vertices))
    for v in new.vertices: kd.insert(v.co, v.index)
    kd.balance(); near = [kd.find_n(v.co, 4) for v in me.vertices]; ix = np.array([[q[1] for q in t] for t in near]); g = 1 / (np.array([[q[2] for q in t] for t in near]) + 1e-4); g /= g.sum(1, keepdims=True); W = (W[ix] * g[:, :, None]).sum(1); bpy.data.objects.remove(o); bpy.data.objects.remove(ar); return W / W.sum(1, keepdims=True)


def walk(root, start=None, frames=(1, 48), phase=0.0, cycle=30, way=None, stride=None):
    """cycle = frames for 2 steps (30 = a slow walk at 24 a second). phase 0 to 1, give everybody another one. Returns metres a second at 24 frames a second"""
    kind = root["kind"]; way = way or MEN[kind]["way"]; o = next(c for c in root.children if c.name.endswith("_body")); src = ready(kind, o.data, way == "cloth"); P = bake(kind, src, way, stride); me = src.copy(); o.data = me
    o.shape_key_add(name="rest", from_mix=False)
    for i in range(POSES + 1): o.shape_key_add(name=f"p{i:02d}", from_mix=False).data.foreach_set("co", P[i % POSES].ravel())
    K = me.shape_keys; K.use_relative = False
    for kb in K.key_blocks: kb.interpolation = "KEY_LINEAR"
    t = [kb.frame for kb in K.key_blocks]; t0, t1 = t[1], t[-1]; f0, f1 = frames; n = math.ceil((f1 - f0) / cycle) + 1; s = f0 - math.floor(phase * cycle) - .5      # rounds change between 2 pictures, never on one
    for i in range(n + 1):      # .05: Blender joins 2 keys that are closer than .01, and then nobody walks
        for f, v in ((s + i * cycle, t0), (s + (i + 1) * cycle - .05, t1)): K.eval_time = v; K.keyframe_insert("eval_time", frame=f)
    D = (stride or MEN[kind]["stride"]) * root["height"] * (0 if way == "sway" else 1)
    if start is not None: root.location.x, root.location.y = start
    d = np.array(root.matrix_basis.to_3x3().normalized().col[1]); p0 = np.array(root.location)
    for f in (f0, f1): root.location = p0 + d * D * (f - f0) / cycle; root.keyframe_insert("location", frame=f)
    others = [c for c in root.children if c is not o]; H = root["height"]; sg = -1 if root["mirror"] else 1; B = bones(kind, stride); bpy.context.view_layer.update()      # rifle, sling, rope: they go along with the body
    for c in others:
        base = c.matrix_basis.copy(); bb = [base @ Vector(q) for q in c.bound_box]; m = sum(bb, Vector()) / 8; pt = np.array([[m.x * sg / H, m.y / H, m.z / H]]); c.rotation_mode = "XYZ"
        for i in range(n + 1):
            for j, b in enumerate(B):
                b = dict(b, low=0, yaw=b["yaw"] * .6) if way == "sway" else b; q = body_move(pt, b, MEN[kind])[0] * H; w = b["yaw"] * float((1 - 1.9 * ease(.50, .80, pt[0, 2])) * (1 - .5 * ease(.83, .90, pt[0, 2]))) * sg
                c.matrix_basis = Matrix.Translation((q[0] * sg, q[1], q[2])) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Translation(-m) @ base; f = s + (i + j / POSES) * cycle; c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    acts = [(K.animation_data, "eval_time"), (root.animation_data, "location")] + [(c.animation_data, "") for c in others]
    for ad, _ in acts:
        ac = ad.action; cs = ac.fcurves if hasattr(ac, "fcurves") else [c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
        for c in cs:
            for k in c.keyframe_points: k.interpolation = "LINEAR"
    return D / cycle * 24
