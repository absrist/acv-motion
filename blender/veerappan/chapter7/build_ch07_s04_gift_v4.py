"""CH07 S04, the gift: a new white dhoti and shirt, folded, on a flat stone; behind them a small round medallion on a thread, tilted away (Mac, 26 Dec 2026).
The goddess is never made out; dull plain metal, not called gold or silver. The camera skims over the white folds like over hills; behind the collar the medallion comes up. 384 frames.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s04_gift_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter3")]
import ch03_common as Q
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[gift]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(7); random.seed(7); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the ground (dry leaves, dark) and the flat stone
floor, FL = C.terrain("ACV_forest_floor", -9, 9, -7, 12, (300, 320), lambda X, Y: -.34 + .10 * Q.fbm(X, Y, 3.4, 3, 4) + .02 * Q.fbm(X, Y, .5, 3, 8), M["leaves"])
HF = lambda X, Y: -.34 + .10 * Q.fbm(X, Y, 3.4, 3, 4) + .02 * Q.fbm(X, Y, .5, 3, 8); C.terrain("ACV_forest_floor_far", -60, 60, 11.7, 75, (240, 130), lambda X, Y: HF(X, Y) - .012, M["leaves"]); gzf = lambda x, y: float(HF(np.array([x]), np.array([y]))[0])      # v4 (full-size check, 27 Dec): the ground goes on under the far trees
stone = photo_grey("ACV_flat_stone", "concrete_wall_006", "#3a3f3c", "#80847d", (.62, .9), .9, nstr=.9)
def hs(X, Y): return .004 * Q.fbm(X, Y, .5, 4, 11) + .0016 * Q.fbm(X, Y, .07, 3, 12)
nu, nv = 200, 220; V, F = [], []; RAD = lambda a: 1 + .055 * math.sin(3 * a + .6) + .035 * math.sin(5 * a + 2) + .018 * math.sin(11 * a)
for j in range(nv + 1):      # a slab: flat on top, its edge breaks off round, polar grid
    r = (j / nv) ** .8 * 1.0
    for i in range(nu):
        a = 2 * math.pi * i / nu; q = r * RAD(a); x, y = .78 * q * math.cos(a), .18 + .92 * q * math.sin(a); e = max(0.0, (r - .93) / .07); V.append((x + .02 * e * math.cos(a), y + .02 * e * math.sin(a), float(hs(np.array([x]), np.array([y]))[0]) - .36 * e ** 2.2 - .012 * max(0, (r - .86) / .07) ** 2))
for j in range(nv):
    for i in range(nu): F.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
K.mesh("ACV_flat_stone", V, F, stone); log("stone")
# ---------------------------------------------------------------- white cotton: a fine weave, a soft sheen
def cotton(name, col, stripe=()):
    m = photo_grey(name, "painted_plaster_wall", col[0], col[1], (.86, .98), 1.4, nstr=.10); N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); src = B.inputs["Base Color"].links[0].from_socket
    for a, b, c in stripe:
        c1 = N.new("ShaderNodeMath"); c1.operation = "COMPARE"; c1.inputs[1].default_value = (a + b) / 2; c1.inputs[2].default_value = (b - a) / 2; L.new(sp.outputs[0], c1.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs[7].default_value = (*lin(c), 1); L.new(c1.outputs[0], q.inputs[0]); L.new(src, q.inputs[6]); src = q.outputs[2]
    L.new(src, B.inputs["Base Color"]); wv = []
    for ax in (0, 1): mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 2 * math.pi / .00085; L.new(sp.outputs[ax], mm.inputs[0]); s_ = N.new("ShaderNodeMath"); s_.operation = "SINE"; L.new(mm.outputs[0], s_.inputs[0]); wv.append(s_)
    pr = N.new("ShaderNodeMath"); pr.operation = "MULTIPLY"; L.new(wv[0].outputs[0], pr.inputs[0]); L.new(wv[1].outputs[0], pr.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .30; bp.inputs["Distance"].default_value = .0002; L.new(pr.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); B.inputs["Sheen Weight"].default_value = .18; return m
WHITE = cotton("ACV_gift_shirt", ("#cdd1ca", "#d9dcd5")); DHOTI = cotton("ACV_gift_dhoti", ("#c6cac3", "#d3d6ce"), ((.012, .020, "#6d7068"), (.024, .0262, "#6d7068")))
def stack(name, mat, w, l, h, folds, top, y0, x0=0, yaw=0, seed=1):
    """a folded cloth: the long edges show its layers, the near edge is 1 big round fold; top(x, y) = the soft height on it"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 8); NX, NY, NH = 150, int(150 * l / w), 30; bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); per = [(-1 + 2 * i / NX, -1) for i in range(NX)] + [(1, -1 + 2 * i / NY) for i in range(NY)] + [(1 - 2 * i / NX, 1) for i in range(NX)] + [(-1, 1 - 2 * i / NY) for i in range(NY)]
    def out(a, b): m_ = max(abs(a), abs(b)) or 1; q = (abs(a / m_) ** 16 + abs(b / m_) ** 16) ** (-1 / 16) * m_; return a / m_ * q * w / 2, b / m_ * q * l / 2
    Gd = {}; rows = []
    for j in range(NH + 1):
        t = j / NH; row = []
        for i, (a, b) in enumerate(per):
            x, y = out(a, b); big = float(SS((-y / (l / 2) - .90) / .08)); lobe = abs(math.sin(math.pi * folds * t + .35 * math.sin(i * .02 + ph[0]))) ** .6; inn = .0055 * (1 - lobe) * (1 - big) + h * .30 * (1 - math.sqrt(max(0, 1 - (2 * t - 1) ** 2))) * (.25 + .75 * big) + .0022 * math.sin(i * .035 + 7 * t * folds + ph[1]) * (1 - big); dx, dy = x / (w / 2), y / (l / 2); n_ = math.hypot(dx ** 9, dy ** 9) or 1; ex, ey = (abs(dx) ** 9 / n_) * math.copysign(1, dx), (abs(dy) ** 9 / n_) * math.copysign(1, dy)
            row.append(bm.verts.new((x - ex * inn, y - ey * inn, t * (h + top(x, y)))))
        rows.append(row)
    n = len(per)
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    prev = rows[-1]; inset = [(v.co.x, v.co.y) for v in prev]
    for s in np.linspace(.985, .02, 64):
        row = []
        for (px, py) in inset: x, y = px * s, py * s; row.append(bm.verts.new((x, y, h + top(x, y) + .0012 * min(1, (1 - s) * 30))))
        for i in range(n): bm.faces.new((prev[i], prev[(i + 1) % n], row[(i + 1) % n], row[i]))
        prev = row
    bm.faces.new(prev)
    for f in bm.faces:
        for lp in f.loops: v = lp.vert.co; lp[ul].uv = (w / 2 - abs(v.x) if abs(v.x) > w / 2 - .06 else 1 + v.x, v.y + (0 if abs(f.normal.z) > .5 else v.z))
    o = FB.new_obj(name, bm, [mat], smooth=True); o.location = (x0, y0, .002); o.rotation_euler.z = yaw; return o
# ---- the dhoti in front: soft long ridges across it, like low hills
rd = np.random.default_rng(21); RIDGES = [(rd.uniform(-.17, .15), rd.uniform(-.45, .45), rd.uniform(.011, .021), rd.uniform(.0055, .0135), rd.uniform(0, 6)) for _ in range(9)]
def topd(x, y):
    z = .004 * float(Q.fbm(np.array([x]), np.array([y]), .16, 2, 5)[0])
    for c, tilt, wd, am, p in RIDGES: d = y - c - tilt * x - .010 * math.sin(x * 13 + p); z += am * math.exp(-(d / wd) ** 2) * (.5 + .5 * math.sin(x * 7 + p)) ** .7
    e = min(1, (.17 - abs(x)) / .03, (.165 - abs(y)) / .03); return z * float(SS(max(0, e)))
stack("ACV_gift_dhoti", DHOTI, .38, .37, .038, 4, topd, -.10, .012, math.radians(-3), 3); log("dhoti")
# ---- the shirt behind it: chest up, the button strip in the middle, the collar at the far end
SW, SL, SH, SY = .27, .32, .034, .262
def tops(x, y):
    z = .0030 * float(Q.fbm(np.array([x]), np.array([y]), .12, 3, 9)[0]) + .0045 * math.exp(-((y + .06 - .3 * x) / .016) ** 2) * (.5 + .5 * math.sin(x * 16 + 1)) + .005 * math.exp(-((y - .03 + .45 * x) / .014) ** 2) * (.5 + .5 * math.sin(x * 12 + 4)) + .009 * float(SS((y - .06) / .09)) * math.exp(-(x / .10) ** 2)
    e = min(1, (SW / 2 - abs(x)) / .02, (SL / 2 - abs(y)) / .02); return z * float(SS(max(0, e)))
YAW = math.radians(4); Tsh = Matrix.Translation((-.012, SY, .002)) @ Matrix.Rotation(YAW, 4, "Z"); stack("ACV_gift_shirt", WHITE, SW, SL, SH, 5, tops, SY, -.012, YAW, 8)
def cloth(name, pts, thick=.0011, mat=WHITE):      # pts[j][i] = local points on the shirt
    G = pts; bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); vs = [[bm.verts.new(p) for p in row] for row in G]
    for j in range(len(G) - 1):
        for i in range(len(G[0]) - 1):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp in f.loops: lp[ul].uv = (lp.vert.co.x + .3, lp.vert.co.y)
    o = FB.new_obj(name, bm, [mat], smooth=True); o.matrix_world = Tsh; s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = 1; b = o.modifiers.new("b", "BEVEL"); b.width = thick * .35; b.segments = 2; return o
zt = lambda x, y: SH + tops(x, y) + .0012
cloth("ACV_gift_placket", [[(x, y, zt(x, y) + .0004) for x in np.linspace(-.0155, .0155, 8)] for y in np.linspace(-SL / 2 + .006, .108, 90)], .0010)
but = grain(solid("ACV_gift_button", "#c9c9bf", .28), 300, .1, .0001)
for y in (-.125, -.058, .009, .076):
    b = P.lathe("ACV_gift_button", [(0, .0017), (.0034, .0017), (.0042, .0019), (.0050, .0024), (.0056, .0021), (.0058, .0012), (.0056, 0)], but, (0, 0, 0), 28); hol = solid("ACV_gift_buttonhole", "#2a2a26", .9); tw = solid("ACV_gift_buttonthread", "#b9bab0", .9); xt = [C.cyl("ACV_gift_buttonhole", (sx * .0013, sy * .0013, .0015), (sx * .0013, sy * .0013, .00176), .00055, hol, 12) for sx in (-1, 1) for sy in (-1, 1)] + [K.tube("ACV_gift_buttonthread", [(-.0013, -s_ * .0013, .0016), (0, 0, .00205), (.0013, s_ * .0013, .0016)], .00028, tw, 2) for s_ in (-1, 1)]; bpy.context.view_layer.update()      # v3 (PC, 27 Dec): flat on the cloth, found by a ray, tilted with it, a hair sunk in
    dg_ = bpy.context.evaluated_depsgraph_get(); wp = Tsh @ Vector((0, y, SH + .06)); pk = bpy.data.objects["ACV_gift_placket"]; ok, lo_, no_, _ = pk.evaluated_get(dg_).ray_cast(pk.matrix_world.inverted() @ wp, Vector((0, 0, -1))); assert ok; no_ = no_ if no_.z > 0 else -no_
    b.matrix_world = pk.matrix_world @ Matrix.Translation(lo_ - no_ * .0007) @ no_.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for q_ in xt: q_.matrix_world = b.matrix_world @ q_.matrix_world
# collar: a round stand, 2 leaves folded over it, their points towards us
def neck(a, k): return (.062 * math.sin(a) * k, .118 + .030 * -math.cos(a) * k)      # an oval, open in front
st = [[(*neck(a, 1 - .06 * v), zt(0, .118) - .004 + .019 * v * (1 + .10 * math.sin(a * 3 + 1) + .07 * math.sin(a * 7)) * (.62 + .38 * (1 - math.cos(a)) / 2 + .0)) for a in np.linspace(.05, 2 * math.pi - .05, 80)] for v in np.linspace(0, 1, 8)]; cloth("ACV_gift_collar_stand", st, .0014)
G = []
for v in np.linspace(0, 1, 26):      # v4: the collar is 1 piece of cloth, no step at the back
    full = []
    for s in (1, -1):
        row = []
        for a in np.linspace(.10, math.pi, 48):
            k = a / math.pi; nx, ny = neck(a, .925); top_z = zt(0, .118) + .0155 * (1 + .10 * math.sin(s * a * 3 + 1) + .07 * math.sin(s * a * 7)) * (.62 + .38 * (1 - math.cos(a)) / 2) + .0035; reach = .040 * (1 + (.07 * math.sin(s * a * 5 + 1) + .04 * math.sin(s * a * 11 + 2)) * min(1, k / .30) ** 1.5) + .030 * max(0, 1 - k / .30) ** 1.5; ox, oy = math.sin(a), -math.cos(a) * (1 if a > .5 else 1); L_ = math.hypot(ox, oy); ox, oy = ox / L_, oy / L_
            if k < .30: q = (1 - k / .30); ox, oy = ox * (1 - q) + .52 * q, oy * (1 - q) - .85 * q
            up = .005 * math.sin(math.pi * min(1, v * 2.4)) if v < .42 else 0; x, y = nx + ox * reach * v, ny + oy * reach * v; low = zt(max(-.12, min(.12, x)), max(-.15, min(.15, y))) + .0030; z = max(low, top_z + up - (top_z - low) * float(SS((v - .10) / .62))); row.append((s * x, y, z + .0015 * math.sin(k * 9) * v))
        full += row if s > 0 else row[::-1][1:]
    G.append(full)
cloth("ACV_gift_collar_leaf", G, .0013)
log("shirt")
# ---------------------------------------------------------------- the medallion: a small round piece, dull metal, leaning away from us on its own thread
met = grain(solid("ACV_medal", "#e2ddcd", .36, metal=1.0), 900, .16, .0001); MX, MY = E("MX", ".040"), E("MY", ".535"); R_ = .0165; prof = [(0, .0006), (.0070, .0006), (.0074, .0003), (.0080, .0006), (.0120, .0004), (.0126, .0011), (.0148, .0014), (.0160, .0010), (.0165, .0002), (.0165, -.0006), (.0158, -.0012), (0, -.0012)]; md = P.lathe("ACV_medal", prof, met, (0, 0, 0), 96)
rel = []      # a worn relief on the far side: only soft lumps
for i in range(22): a, q = rn.uniform(0, 6.283), rn.uniform(0, .0085); e_ = C.box("ACV_medal_relief", (q * math.cos(a), q * math.sin(a), -.0013), (rn.uniform(.0015, .0045), rn.uniform(.0010, .0022), .0008), met, .0003, rn.uniform(0, 3)); rel.append(e_)
ring = K.tube("ACV_medal_ring", [(0, R_ + .0022 + .0026 * math.cos(a), .0026 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .00055, met, 2, True); TILT = E("TILT", "52")
rock = K.mesh("tmp_", [(0, 0, 0)], [], stone); bpy.data.objects.remove(rock)
gm = K.group("ACV_medal_all", [md, ring, *rel], (MX, MY, .0), (0, 0, 0)); n_ = Vector((E("NX", ".30"), E("NY", "-.20"), 1)).normalized(); y_ = Vector((-.45, .9, 0)); y_ = (y_ - n_ * y_.dot(n_)).normalized(); x_ = y_.cross(n_)      # it lies on its face: we see only the plain back; its ring end rests on the thread
gm.rotation_euler = Matrix((x_, y_, n_)).transposed().to_euler(); bpy.context.view_layer.update(); mw = md.matrix_world; lo = min((mw @ v.co).z for v in md.data.vertices); gm.location.z = .0016 - lo; bpy.context.view_layer.update(); top = ring.matrix_world @ Vector((0, R_ + .0040, 0)); log("ring at", tuple(round(v, 4) for v in top))
thr = solid("ACV_medal_thread", "#54524a", .9)
def strand(pts, r=.0009):
    pts = [pts[0]] + [(x, y, float(hs(np.array([x]), np.array([y]))[0]) + .0009 + max(0, z - .0022)) for x, y, z in pts[1:]]      # a twisted cotton thread
    p = np.array(Q.spline(pts, 700)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(a, d); return [([tuple(q) for q in p + (a * np.cos(s * 900 + k * math.pi)[:, None] + b * np.sin(s * 900 + k * math.pi)[:, None]) * r * .5], r * .62, r * .62, 6) for k in (0, 1)]
g0 = .0022; T_ = tuple(top); runs = strand([T_, (MX + .010, MY + .034, g0 + .001), (MX + .050, MY + .042, g0), (MX + .105, MY + .010, g0), (MX + .118, MY - .040, g0), (MX + .070, MY - .062, g0), (MX + .045, MY - .030, g0 + .001), (MX + .078, MY + .020, g0 + .0025), (MX + .150, MY + .060, g0), (MX + .19, MY + .13, g0)]) + strand([T_, (MX - .020, MY + .036, g0), (MX - .050, MY + .050, g0), (MX - .098, MY + .024, g0), (MX - .120, MY - .030, g0), (MX - .165, MY - .020, g0), (MX - .185, MY + .040, g0), (MX - .12, MY + .12, g0), (MX + .02, MY + .15, g0), (MX + .19, MY + .13, g0)])
Q.tubes("ACV_medal_thread", runs, thr); log("medal")
# ---------------------------------------------------------------- the lantern, behind on the right; big dark trunks in mist
LX, LY = E("LX", ".245"), E("LY", ".66"); FB.lantern((LX, LY, .002)); P.point_flame(30); Lg = bpy.data.lights["ACV_lantern_light"]; Lg.shadow_soft_size = .02; bpy.data.objects["ACV_lantern_light"].visible_glossy = False; fill = P.point("ACV_lantern_fill", (LX - .03, LY - .06, .20), 1, .04); fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False
bpy.data.objects["ACV_lantern_flame"].visible_glossy = False      # v4: no 2nd flame mirrored in the glass
for i in range(4):      # v4: the 4 guard wires reach from the tank to the cap
    a_ = i * math.pi / 2 + math.pi / 4; o_ = bpy.data.objects[f"ACV_lantern_guard_{i}"]; bpy.data.objects.remove(o_); C.cyl(f"ACV_lantern_guard_{i}", (LX + .068 * math.cos(a_), LY + .068 * math.sin(a_), .066), (LX + .056 * math.cos(a_), LY + .056 * math.sin(a_), .262), .0022, bpy.data.materials["ACV_lantern_tin"], 10)
TP = C.tree_protos(); q_ = random.Random(4); fr_ = []      # v2: the film's real trees, with bark and a taper; far enough to be shapes in the mist, bushes at their feet
while len(fr_) < 46:
    y = 8.5 + 30 * q_.random() ** 1.2; x = q_.uniform(-1, 1) * (3 + y * .85)
    if any(math.hypot(x - a, y - b) < 2.6 for a, b, *_ in fr_): continue
    fr_.append((x, y, gzf(x, y) - .12, q_.choice((0, 1, 2, 3)), q_.uniform(9.5, 13)))
bu_ = [(x + q_.uniform(-.7, .7), y - q_.uniform(.35, .8), 0, 5, q_.uniform(.7, 1.3)) for x, y, *_ in fr_ for _ in range(3)]; fr_ += [(x, y, gzf(x, y) - .20 * s_, k, s_) for x, y, _, k, s_ in bu_]; Q.put("ACV_wood_gift", TP, fr_, 5)
fo_ = bpy.data.objects["ACV_lantern_flame"]; fs = fo_.modifiers.new("s", "SUBSURF"); fs.levels = fs.render_levels = 2
C.box("ACV_lantern_wickholder", (LX, LY, .002 + .103), (.022, .010, .010), bpy.data.materials["ACV_lantern_tin"], .001); C.box("ACV_wick", (LX, LY, .002 + .109), (.014, .0035, .006), solid("ACV_wick_dark", "#1a1512", .95), .0005)      # v2: the flame stands on a wick
for v in fo_.data.vertices: h_ = (v.co.z + .016) / .032; v.co = Vector((v.co.x * 1.15 * (1.25 - .8 * h_ ** 1.5), v.co.y * 1.1, v.co.z * 1.15))
fo_.location.z = .002 + .111 + .0165
RC.recolour(subjects=["ACV_gift", "ACV_medal", "ACV_lantern"], warm=["ACV_lantern", "ACV_medal"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.45, sat=.14, keep=["ACV_sun"]); P.grey_leaves()
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith(("ACV_gift", "ACV_dry", "ACV_flat_stone")): q.inputs["Coat Weight"].default_value = 0
Q.sky((.010, .018, .020), (.040, .062, .062), E("SKY", ".8"), .5); Q.sun(E("MOON", ".55"), 40, 215, 18, (.78, .95, .95)).visible_glossy = False; tm_ = {sl.material.name for o in TP.all_objects for sl in o.material_slots if sl.material}; Q.air([m for m in bpy.data.materials if m.name in tm_ or m == M["leaves"] or m.name.startswith(("ACV_pole", "ACV_dry", "ACV_forest"))], 3.5, 30, .95, (.036, .058, .058), 1.0)
for f in range(1, FRAMES + 3, 3):
    fl = 1 + .035 * math.sin(f * .31) + .025 * math.sin(f * .173 + 1) + .02 * math.sin(f * .57 + 2)
    for o, e in ((Lg, E("LAMP", "4")), (fill.data, E("FILL", "2.6"))): o.energy = e * fl; o.keyframe_insert("energy", frame=f)
gl = P.area("ACV_medal_glint", (MX + .20, MY + .26, .22), (MX, MY, .01), (.10, .10), E("GLINT", ".32"), (1.0, .72, .42)); gl.visible_glossy = True; col_ = bpy.data.collections.new("ACV_medal_only"); [col_.objects.link(o) for o in (md, ring)]; gl.light_linking.receiver_collection = col_      # a glint on the medallion alone
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
MV.path(FRAMES, [(0, (-.085, -.335, .088), (.02, .02, .050), (0, -.10, .05)), (.52, (-.030, .000, .112), (.012, .36, .052), (0, .34, .055)), (1, (.020, .318, .190), (MX + .006, MY - .004, .012), (MX, MY, .014), 0, 38)], lens=30, fstop=E("FST", "16")); sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1,200,384", E("EXP", ".3"), log)
