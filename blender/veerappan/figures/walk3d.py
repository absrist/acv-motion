"""Makes the detailed people from people3d.py walk (Mac, 25 Dec 2026). They are only ever seen from behind.
    import people3d as PP, walk3d as W
    f = PP.person("ACV_man", "elder-white-dhoti", height=1.70); PP.look(f, "gold"); PP.rifle(f) or PP.rope(f, ...)      before walk(), so they go along
    W.walk(f, start=(0, 0), frames=(1, 240), phase=.3)        walks along its own +Y, the feet stay where they are put down
    W.walk(f, start=(x, y), frames=(1, 240), phase=.3, speed=.80, ground=gz)      everybody equally fast, on ground that goes up and down; gz = a function z(x, y)
How: each model is 1 frozen step. A walk is worked out for the leg bones (hip, knee, ankle), 24 poses for 1 cycle (2 steps), and stored as shape keys.
    way "cloth"   (old; walk() now takes dhoti3d.py for these men) for a long dhoti or lungi: bare feet follow the bones; cloth never belongs to 1 leg: at each height it is stretched from the leg behind to the leg in front
    way "bones"   for bare legs, a short lungi or trousers: an ordinary skeleton with Blender's automatic weights (a long cloth is torn to pieces by it)
    way "sway"    no leg movement, only a small sway and bob: only for men far off, whose feet can't be seen
MEN says which way fits which man; a new model needs a new line there.
Lengths are shares of the man's height; x = right, y = forward, z = up; L = left leg, R = right leg."""
import bpy, bmesh, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gait_human as GH
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

POSES = 24
# joints in the frozen step, read off the side and back pictures. hem = no cloth below this; side = how much the cloth moves over to the leg behind; pitch = how far the heel is up, in degrees; stride = 2 steps
# arms = the ones that swing: shoulder, which side, where the arm starts (x at the hand's height), how far it swings, where in its swing it is frozen (-1 back, 0 hanging, 1 forward). bag = a box that stays with the body
MEN = {
    "elder-white-dhoti": dict(way="cloth", stride=.50, cloth="light", hem=.075, side=.8, arms=(),
        L=dict(hip=(-.045, .033, .50), knee=(-.050, .085, .275), ankle=(-.047, .092, .050), ball=(-.047, .165, .012), heel=(-.047, .062, .010), pitch=0),
        R=dict(hip=(.045, .033, .50), knee=(.020, -.050, .290), ankle=(.004, -.142, .100), ball=(.004, -.120, .015), heel=(.004, -.213, .085), pitch=34)),
    "man-dhoti": dict(way="cloth", stride=.56, cloth="light", hem=.045, side=.8, arms=(((-.130, .020, .760), -1, .108, 11, 0), ((.130, .020, .760), 1, .108, 11, 0)),
        L=dict(hip=(-.050, .020, .50), knee=(-.065, -.060, .285), ankle=(-.072, -.225, .110), ball=(-.072, -.180, .020), heel=(-.072, -.280, .100), pitch=40),
        R=dict(hip=(.050, .020, .50), knee=(.040, .110, .290), ankle=(.007, .150, .065), ball=(.007, .235, .012), heel=(.007, .130, .010), pitch=0)),
    "man-lungi": dict(way="cloth", stride=.56, cloth="grey", hem=.045, side=.8, arms=(((-.130, .035, .760), -1, .115, 11, 0), ((.130, .035, .760), 1, .115, 11, 0)),
        L=dict(hip=(-.050, .035, .50), knee=(-.060, -.050, .285), ankle=(-.062, -.212, .105), ball=(-.062, -.180, .020), heel=(-.062, -.265, .100), pitch=40),
        R=dict(hip=(.050, .035, .50), knee=(.035, .115, .290), ankle=(-.005, .150, .065), ball=(-.005, .235, .012), heel=(-.005, .130, .010), pitch=0)),
    "man-trousers": dict(way="bones", stride=.56, arms=(((-.135, .020, .760), -1, .122, 11, 0), ((.135, .020, .760), 1, .122, 11, 0)),
        L=dict(hip=(-.055, .025, .50), knee=(-.068, -.045, .285), ankle=(-.043, -.185, .105), ball=(-.040, -.140, .020), heel=(-.043, -.235, .100), pitch=38),
        R=dict(hip=(.055, .025, .50), knee=(.045, .075, .285), ankle=(.002, .115, .060), ball=(-.005, .190, .012), heel=(.002, .085, .010), pitch=0)),
    "leader-olive": dict(way="bones", stride=.56, arms=(((-.118, .020, .760), -1, .104, 12, 0),),
        L=dict(hip=(-.045, .022, .50), knee=(-.055, .065, .285), ankle=(-.042, -.135, .120), ball=(-.040, -.125, .030), heel=(-.042, -.190, .135), pitch=57),
        R=dict(hip=(.045, .022, .50), knee=(.038, -.012, .285), ankle=(.022, -.005, .065), ball=(.030, .070, .012), heel=(.022, -.040, .010), pitch=0)),
    "leader-tall": dict(way="bones", stride=.56, arms=(((-.118, .015, .760), -1, .106, 12, 0),),
        L=dict(hip=(-.045, .018, .50), knee=(-.058, .090, .300), ankle=(-.047, -.115, .120), ball=(-.050, -.112, .028), heel=(-.045, -.170, .135), pitch=62),
        R=dict(hip=(.045, .018, .50), knee=(.035, .000, .285), ankle=(.015, -.005, .065), ball=(.022, .072, .012), heel=(.018, -.040, .010), pitch=0)),
    "gang-blanket": dict(way="bones", stride=.56, arms=(((-.125, .030, .740), -1, .110, 12, 0),), bag=dict(box=(.028, .140, .33, .56), light=.20),
        L=dict(hip=(-.050, .030, .50), knee=(-.070, -.005, .285), ankle=(-.032, -.155, .115), ball=(-.038, -.130, .022), heel=(-.035, -.195, .142), pitch=61),
        R=dict(hip=(.045, .030, .50), knee=(.020, .055, .285), ankle=(.002, .052, .060), ball=(.003, .135, .012), heel=(.000, .030, .010), pitch=0)),
    "gang-lungi": dict(way="bones", stride=.58, arms=(((-.150, .070, .740), -1, .118, 13, -1),),
        L=dict(hip=(-.060, .055, .50), knee=(-.075, .122, .275), ankle=(-.080, .117, .060), ball=(-.085, .195, .012), heel=(-.080, .083, .010), pitch=0),
        R=dict(hip=(.060, .055, .50), knee=(.083, -.072, .295), ankle=(.080, -.200, .085), ball=(.080, -.185, .020), heel=(.080, -.241, .126), pitch=62)),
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
    """for each of the 24 poses: hip, knee, ankle of both legs, the foot's pitch, and the body's own movement. Since 25 Dec 2026, 21:45 from gait_human.py: straight standing legs, hips that ride over them (user: "His knees seem bent more and he is walking like that. Make it more natural")"""
    M = MEN[kind]; D = stride or M["stride"]; full = {k: sum(lengths(M, k)) for k in "LR"}; low_ = {k: float(GH.flat(M[k])[0](np.array([0.]))[0, 1]) for k in "LR"}; same = sum(full[k] + low_[k] for k in "LR") / 2; fac = {k: (same - low_[k]) / full[k] for k in "LR"}; hy = M["L"]["hip"][1]; hz = (M["L"]["hip"][2] + M["R"]["hip"][2]) / 2; cx = (M["L"]["hip"][0] + M["R"]["hip"][0]) / 2; out = []      # the models' 2 legs are not equally long: here they are, from the hip down to the sole
    G = {k: GH.human(D, *(v * fac[k] for v in lengths(M, k)), M[k], POSES) for k in "LR"}
    for i in range(POSES):
        p = i / POSES; g = {k: G[k][i] for k in "LR"}; up = (g["L"]["hz"] + g["R"]["hz"]) / 2; b = dict(bob=up - hz, low=0.0, surge=g["L"]["hy"], sway=-.012 * math.sin(2 * math.pi * (p - .05)), yaw=math.radians(-4.5) * math.cos(2 * math.pi * p), tip=math.radians(2.2) * math.sin(2 * math.pi * (p - .05)), arm=math.cos(2 * math.pi * (p - .02)))
        for k in "LR":
            H, K, A = (np.array(M[k][j][1:]) for j in ("hip", "knee", "ankle")); hx = M[k]["hip"][0] - cx; h = np.array([H[0] + b["surge"] + hx * math.sin(b["yaw"]), up - hx * math.sin(b["tip"])]); y, z, pitch = g[k][k]; a = np.array([hy + y, z]); l1, l2 = (v * fac[k] for v in lengths(M, k)); d = a - h; m = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); t = math.acos(np.clip((l1**2 + m**2 - l2**2) / (2 * l1 * m), -1, 1)); kn = h + l1 * np.array([math.cos(base + t), math.sin(base + t)])      # the knee bends forward
            ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v); side = math.copysign(M.get("lane", .030), hx) + cx * .5 + b["sway"] * .15 - M[k]["ankle"][0]      # the feet land close to the middle line
            b[k] = dict(h=h, k=kn, a=a, thigh=ang(K - H, kn - h), shin=ang(A - K, a - kn), foot=-math.radians(pitch - M[k]["pitch"]), size=fac[k], side=side, bend=math.degrees(ang(a - kn, kn - h)))
        out.append(b)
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
    raw = ((lum > .30) & (sat < .35)) if MEN[kind]["cloth"] == "light" else (sat < .30); raw = raw & (a[:, 2] > MEN[kind]["hem"]) & (np.minimum(*(seg(a, np.array(MEN[kind][k]["ball"]), np.array(MEN[kind][k]["heel"])) for k in "LR")) > .030)
    raw = raw | (lum < .20) & (np.minimum(*(np.minimum(seg(a, np.array(M["ball"]), np.array(M["heel"])), seg(a, np.array(M["ball"]), np.array(M["ball"]) + [0, .05, 0])) for M in (MEN[kind]["L"], MEN[kind]["R"]))) > .034) & (a[:, 2] > .03)      # nearly black and not a sandal: the inside of the cloth
    m = spread(raw.astype(np.float32), E, 25); m = m > .5
    foot = np.minimum(*(np.minimum(seg(a, np.array(M["ankle"]), np.array(M["ankle"]) + .45 * np.subtract(M["knee"], M["ankle"])) - .040, np.minimum(seg(a, np.array(M["ankle"]), np.array(M["ball"])), np.minimum(seg(a, np.array(M["ankle"]), np.array(M["heel"])), seg(a, np.array(M["ball"]), np.array(M["ball"]) + [0, .05, 0]))) - .055) for M in (MEN[kind]["L"], MEN[kind]["R"]))); return m | (foot > 0) & (a[:, 2] > .045) | (a[:, 2] > .20)      # the dark inside of the cloth is not skin: skin is only close to the foot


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
    """where the leg is at height z: y at the back, y in front, x. Cloth hangs straight from hip to ankle, it never follows a knee inwards"""
    zs = np.array([a[1], k[1], h[1]]); zs = np.maximum.accumulate(zs + np.arange(3) * 1e-4); y, line = np.interp(z, zs, [a[0], k[0], h[0]]), np.interp(z, [a[1], h[1]], [a[0], h[0]]); return np.minimum(y, line), np.maximum(y, line), np.interp(z, zs, ax)


def body_move(P, b, M):
    z = P[:, 2]; Q = P.copy(); hy = M["L"]["hip"][1]; w = b["yaw"] * (1 - 1.9 * ease(.50, .80, z)) * (1 - .5 * ease(.83, .90, z)); r = b["sway"] * .9
    x, y = P[:, 0], P[:, 1] - hy; Q[:, 0] = x * np.cos(w) - y * np.sin(w) + b["sway"] - r * (z - .5); Q[:, 1] = x * np.sin(w) + y * np.cos(w) + hy + b.get("surge", 0); Q[:, 2] = z + b["bob"] - b["low"] - x * math.sin(b.get("tip", 0)) * (1 - 1.25 * ease(.50, .72, z)) * (1 - ease(.80, .88, z)); return Q


def bake(kind, me, way="cloth", stride=None):
    """24 x all points"""
    key = (me.name, way, stride)
    if key in _baked: return _baked[key]
    M = MEN[kind]; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(np.float64); B = bones(kind, stride); out = []
    if way == "sway":
        for b in B: out.append(body_move(a, dict(b, low=0, yaw=b["yaw"] * .6), M))
        _baked[key] = np.array(out, np.float32); return _baked[key]
    L, R = M["L"], M["R"]; x, y, z = a.T; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    low = .020 * ease(.47, .42, z) * (way == "cloth"); arms = [spread(ease(at, at + .018, x * sd - low) * ease(.74, .60, z) * (z > (.375 if way == "cloth" else .33)), E, 4) for _, sd, at, _, _ in M["arms"]]; w = np.maximum.reduce([np.zeros(n)] + arms)      # beside the hand there is long cloth: that is not the arm
    if "bag" in M: x0, x1, z0, z1 = M["bag"]["box"]; c = colour(me).mean(1); g = spread(((c > M["bag"]["light"]) & (x > x0) & (x < x1) & (z > z0) & (z < z1)).astype(np.float64), E, 10) > .45; w = np.maximum(w, spread(g.astype(np.float64), E, 3)); print("BAG", int(g.sum()), "points")
    if way == "bones":
        W = auto_weights(kind, me)
        if kind != "gang-lungi":      # trousers: a point belongs to 1 leg, never to both; where the 2 legs touch in the frozen step the skin is cut open, so nothing stretches from knee to knee (28 Dec 2026: for the man whose shirt hangs outside only under the shirt's hem, or the hem gets a notch in the middle)
            l, r = W[:, :3].sum(1), W[:, 3:6].sum(1); sh = l / np.maximum(l + r, 1e-6); one = 1 / (1 + np.exp(-(sh - .5) * 40)); one = np.where(spread(one, E, 12) > .5, 1., 0.); low_ = ease(.455, .425, z); sh2 = sh * (1 - low_) + one * low_; tot = l + r
            for j0, a_, b_ in ((0, l, sh2), (3, r, 1 - sh2)): own = W[:, j0:j0 + 3] / np.maximum(a_, 1e-6)[:, None]; near_ = np.eye(3)[np.where(z > .285, 0, np.where(z > .075, 1, 2))]; own = np.where((a_ > .02)[:, None], own, near_); W[:, j0:j0 + 3] = own * (b_ * tot)[:, None]
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); lim = {"man-trousers": float(os.environ.get("ACV_PART", ".398"))}.get(kind, .425); bad = [f for f in bm.faces if f.calc_center_median().z < lim and 0 < sum(one[v.index] > .5 for v in f.verts) < len(f.verts)]; cut = {e for f in bad for e in f.edges}; bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY"); shut = close_legs(bm, [e for e in cut if e.is_valid and len(e.link_faces) == 1], one); bm.to_mesh(me); bm.free(); print("LEGS parted:", len(bad), "faces, closed with", shut)
        hand = np.maximum(ease(.44, .53, z), np.clip(w * 3, 0, 1))[:, None]; W = W * (1 - hand); W[:, 6] += hand[:, 0]; W /= W.sum(1, keepdims=True)
    else:
        cl, isL = np.empty(n, np.float32), np.empty(n, np.float32); me.attributes["cloth"].data.foreach_get("value", cl); me.attributes["leg"].data.foreach_get("value", isL); isL = 1 - isL
        zz = np.linspace(.06, .52, 47); sel = (cl > .9) & (z < .54) & (np.abs(x) < .13); back, front = np.empty(47), np.empty(47)
        for i, h in enumerate(zz): s = y[sel & (np.abs(z - h) < .014)]; back[i], front[i] = np.percentile(s, [3, 97]) if len(s) > 40 else (np.nan, np.nan)
        ok = ~np.isnan(back); soft = lambda v: np.convolve(np.pad(np.interp(zz, zz[ok], v[ok]), 3, "edge"), np.ones(7) / 7, "valid"); u = ease(0, 1, (y - np.interp(z, zz, soft(back))) / (np.interp(z, zz, soft(front)) - np.interp(z, zz, soft(back))))
        # the 2 legs at every height, in every pose: the one behind and the one in front. Soft in time, so the cloth comes a little late, as cloth does
        def pair(h):
            v = [leg_at(zz, *(h[k][j] for j in "hka"), [M[k][j][0] for j in ("ankle", "knee", "hip")]) for k in "LR"]; (bl, fl, xl), (br, fr, xr) = v; d = (bl + fl - br - fr) / 2; f = .5 + .5 * np.tanh(d / .045); return np.array([(bl + br - np.sqrt((bl - br)**2 + .03**2)) / 2, (fl + fr + np.sqrt((fl - fr)**2 + .03**2)) / 2, xl * (1 - f) + xr * f, xl * f + xr * (1 - f)])
        rest = pair({k: dict(h=np.array(M[k]["hip"][1:]), k=np.array(M[k]["knee"][1:]), a=np.array(M[k]["ankle"][1:])) for k in "LR"}); C = np.array([pair(b) for b in B]) - rest; F = np.fft.rfft(C, axis=0); fr = np.arange(F.shape[0])[:, None, None]; C = np.fft.irfft(F * np.exp(-2 * (math.pi * fr * .028)**2 - 2j * math.pi * fr * .020), POSES, axis=0)
    for i, b in enumerate(B):
        T = body_move(a, b, M)
        for wa, (top, sd, _, swing, frozen) in zip(arms, M["arms"]): t = np.array(top); T[:, 1:] = t[1:] + turn(T[:, 1:] - t[1:], math.radians(swing) * (sd * b["arm"] - frozen) * wa)      # the arm goes forward with the other leg
        if way == "bones":
            Q = T * W[:, 6:7]
            for j, k in enumerate("LR"):
                H, K, A = (np.array(M[k][s][1:]) for s in ("hip", "knee", "ankle")); yz = a[:, 1:]; q = np.clip((H[1] - z) / (H[1] - A[1]), 0, 1); side = b[k].get("side", 0) * q + b["sway"] * (1 - q)
                for g, v in enumerate((b[k]["h"] + turn(yz - H, b[k]["thigh"]) * b[k]["size"], b[k]["k"] + turn(yz - K, b[k]["shin"]) * b[k]["size"], b[k]["a"] + turn(yz - A, b[k]["foot"]))): Q += np.column_stack([x + side, v]) * W[:, j * 3 + g:j * 3 + g + 1]
        else:
            skin = np.column_stack([x, leg_move(a, L, b["L"]) * isL[:, None] + leg_move(a, R, b["R"]) * (1 - isL[:, None])]); g = [np.interp(z, zz, C[i, j]) for j in range(4)]
            cloth = np.column_stack([x + M["side"] * (g[2] * (1 - u) + g[3] * u) + b["sway"] * ease(.10, .5, z), y + g[0] * (1 - u) + g[1] * u, z + b["bob"] - b["low"]]); up = (np.maximum(ease(.44, .53, z), w) * cl)[:, None]; low = skin * (1 - cl[:, None]) + cloth * cl[:, None]; Q = low * (1 - up) + T * up
        Q[:, 2] = np.where(Q[:, 2] < 0, Q[:, 2] * .1, Q[:, 2]); out.append(Q)      # the toes bend on the ground, they don't go into it
    _baked[key] = np.array(out, np.float32); return _baked[key]


def close_legs(bm, edges, one):
    """each leg gets its own inside where the skin was cut, so nobody looks into the trousers. No new points: the numbers of the points must stay"""
    made = 0
    for side in (0, 1):
        todo = {e for e in edges if all((one[v.index] > .5) == bool(side) for v in e.verts)}
        while todo:
            e = todo.pop(); part, grow = {e}, [e]
            while grow:
                for v in grow.pop().verts:
                    for q in v.link_edges:
                        if q in todo: todo.discard(q); part.add(q); grow.append(q)
            v0 = max((v for q in part for v in q.verts), key=lambda v: v.co.z)      # a fan from the highest point of the cut
            for q in part:
                if v0 in q.verts: continue
                old = q.link_faces[0]; lp = next(l for l in old.loops if l.edge == q); a, b = lp.link_loop_next.vert, lp.vert
                try: f = bm.faces.new((a, b, v0))
                except ValueError: continue
                f.material_index, f.smooth = old.material_index, True; made += 1
                for uv in bm.loops.layers.uv.values():
                    c = {l.vert: l[uv].uv.copy() for l in old.loops}
                    for l in f.loops: l[uv].uv = c.get(l.vert, lp[uv].uv)
    return made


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


def curves(ac): return ac.fcurves if hasattr(ac, "fcurves") else [c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]


def walk(root, start=None, frames=(1, 48), phase=0.0, cycle=30, way=None, stride=None, speed=None, ground=None, sink=.012, path=None):
    """cycle = frames for 2 steps (30 = a slow walk at 24 a second). phase 0 to 1: give everybody another one
    speed = metres a second, the same for everybody in 1 line, so nobody catches up (.80 is a slow walk); the stride follows from it; without it each man has his own
    path = a function x(y): he follows this line and turns with it, at the side step he starts with; without it he goes straight ahead
    ground = a function z(x, y): the foot that stands stays on it, sunk in by `sink` metres. Returns metres a second at 24 frames a second"""
    kind, H, sg = root["kind"], root["height"], -1 if root["mirror"] else 1
    if way is None and MEN[kind]["way"] == "cloth" and os.environ.get("ACV_LONGCLOTH", "1") == "1": import dhoti3d; return dhoti3d.walk(root, start=start, frames=frames, phase=phase, speed=speed or .55, ground=ground, sink=sink, path=path)      # long cloth: real shins and simulated cloth (28 Dec 2026: with the way "cloth" the ankles ended in the air)
    way = way or MEN[kind]["way"]; stride = stride or MEN[kind]["stride"]
    if speed: stride = round(GH.stride_for(speed, H) * float(np.clip(1 + (cycle - 34) / 34 * .6, .96, 1.05) if cycle != 30 else 1), 2); cycle = stride * H * 24 / speed      # a slow man takes shorter and slower steps, as people do
    o = next(c for c in root.children if c.name.endswith("_body")); twins = [c for c in root.children if c.name.endswith("_mirror")]; src = ready(kind, o.data, way == "cloth"); P = bake(kind, src, way, stride); me = src.copy(); o.data = me
    for c in twins: c.data = me      # the man in the wet ground walks with him
    o.shape_key_add(name="rest", from_mix=False)
    for i in range(POSES + 1): o.shape_key_add(name=f"p{i:02d}", from_mix=False).data.foreach_set("co", P[i % POSES].ravel())
    if way == "bones" and kind == "man-trousers" and os.environ.get("ACV_HEM", "1") == "1": import shirt_hem_v1; shirt_hem_v1.fix(root, stride)      # his shirt hangs over the trousers: 1 hem, not 1 half for each leg (28 Dec 2026)
    K = me.shape_keys; K.use_relative = False
    for kb in K.key_blocks: kb.interpolation = "KEY_LINEAR"
    t = [kb.frame for kb in K.key_blocks]; t0, t1 = t[1], t[-1]; f0, f1 = frames; n = math.ceil((f1 - f0) / cycle) + 1; s = f0 - phase * cycle
    for i in range(n + 1):      # .05: Blender joins 2 keys that are closer than .01, and then nobody walks
        for f, v in ((s + i * cycle, t0), (s + (i + 1) * cycle - .05, t1)): K.eval_time = v; K.keyframe_insert("eval_time", frame=f)
    D = stride * H * (0 if way == "sway" else 1); M = MEN[kind]; B = bones(kind, stride)
    if start is not None: root.location.x, root.location.y = start
    p0 = np.array(root.location); yaw0 = root.rotation_euler.z; tilt = root.rotation_euler.x
    if path:      # the line in steps of 2 cm, by its length
        ys = p0[1] + np.arange(0, D * (f1 - f0) / cycle * 1.5 + 2, .02); xs = np.array([path(y) for y in ys]); xs += p0[0] - xs[0]; ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]); hd = -np.arctan2(np.interp(ys + .25, ys, xs) - np.interp(ys - .25, ys, xs), np.interp(ys + .25, ys, ys) - np.interp(ys - .25, ys, ys)); yaw0 -= hd[0]
    def spot(f):
        """where he is at frame f, and which way he looks"""
        d = D * (f - f0) / cycle
        if path: return np.array([np.interp(d, ln, xs), np.interp(d, ln, ys), p0[2]]), yaw0 + float(np.interp(d, ln, hd))
        return p0 + np.array([-math.sin(yaw0), math.cos(yaw0), 0]) * d, yaw0
    def stand(f):
        """the slope under him, and the height at which the standing foot is on the ground; while both stand, from one to the other"""
        at, yw = spot(f); d = np.array([-math.sin(yw), math.cos(yw), 0]); R = np.array([[math.cos(yw), -math.sin(yw), 0], [math.sin(yw), math.cos(yw), 0], [0, 0, 1]]); q = ((f - s) / cycle) % 1; z, ws = 0, 0; up, dn = at + d * .30 * H, at - d * .30 * H; sl = (float(ground(up[0], up[1])) - float(ground(dn[0], dn[1]))) / (.60 * H)
        for k, u in (("L", q), ("R", (q + .5) % 1)):
            w = float(ease(-.02, .12, u) * (1 - ease(.50, .62, u))) + 1e-6; y = (M["L"]["hip"][1] + stride * (.31 - u)) * H; c = at + R @ np.array([M[k]["ankle"][0] * sg * H, y, 0]); z += w * (float(ground(c[0], c[1])) - sl * y); ws += w
        return z / ws - sink, math.atan(sl)
    for f in (range(int(f0), int(f1) + 1) if ground or path else (f0, f1)):
        root.location, yw = spot(f); a = 0
        if ground: root.location.z, a = stand(f)
        if ground or path: root.rotation_euler = (tilt + a, root.rotation_euler.y, yw); root.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("location", frame=f)
    root.location, root.rotation_euler = p0, (tilt, root.rotation_euler.y, spot(f0)[1])
    others = [c for c in root.children if c is not o and c not in twins]; bpy.context.view_layer.update()      # rifle, sling, rope: they go along with the body
    for c in others:
        base = c.matrix_basis.copy(); bb = [base @ Vector(q) for q in c.bound_box]; m = sum(bb, Vector()) / 8; m.z = .80 * H if max(q.z for q in bb) > .78 * H else m.z; pt = np.array([[m.x * sg / H, m.y / H, m.z / H]]); c.rotation_mode = "XYZ"      # what hangs on the shoulder goes with the shoulder
        for i in range(n + 1):
            for j, b in enumerate(B):
                b = dict(b, low=0, yaw=b["yaw"] * .6) if way == "sway" else b; q = body_move(pt, b, M)[0] * H; w = b["yaw"] * float((1 - 1.9 * ease(.50, .80, pt[0, 2])) * (1 - .5 * ease(.83, .90, pt[0, 2]))) * sg
                c.matrix_basis = Matrix.Translation((q[0] * sg, q[1], q[2])) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Translation(-m) @ base; f = s + (i + j / POSES) * cycle; c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    for ad in [K.animation_data, root.animation_data] + [c.animation_data for c in others]:
        for c in curves(ad.action):
            for k in c.keyframe_points: k.interpolation = "LINEAR"
    for k in list(curves(K.animation_data.action)[0].keyframe_points)[1::2]: k.interpolation = "CONSTANT"      # the end of a round is the same pose as the next beginning: no picture can fall in between
    return D / cycle * 24
