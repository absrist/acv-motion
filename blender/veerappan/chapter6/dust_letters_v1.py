"""Chapter IX S05b (PC, 28 Dec 2026, night): "And he tries to teach Veerappan Kannada." A patch of forest floor, swept clean by hand. In the dust, drawn with a stick: the first letter of the Kannada alphabet,
and beside it the same letter by somebody who never wrote it before. The stick lies where the last stroke ended. It answers Chapter X S05 (the slate: there he's the teacher, and the letter is Tamil).
Nobody in the picture, nothing else to read. The letter's lines were taken from the middle of a font's strokes (Nirmala UI) and are drawn in the order a hand writes them.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python dust_letters_v1.py -- <out.blend> <still.png> <samples> <frame,frame>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "132"); os.environ.setdefault("SHOT", "DUSTLETTERS"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[dust]", *a, flush=True); random.seed(31); P.R.seed(31); C.reset(); M = P.materials(); rs = random.Random(31); rn = np.random.default_rng(31)
S1 = [(272, 352), (279, 398), (304, 434), (350, 451), (393, 437), (416, 405), (419, 368), (404, 332), (374, 312), (338, 307), (300, 318), (266, 346), (243, 388), (229, 436), (226, 484), (234, 534), (254, 582), (291, 627), (346, 663), (416, 684), (497, 690), (580, 682), (654, 655), (710, 612), (747, 556), (768, 500), (775, 446), (769, 396), (751, 355), (723, 326), (691, 311), (660, 309), (630, 319), (610, 341), (604, 368), (611, 397), (631, 426), (660, 446)]; S2 = [(484, 450), (560, 450), (640, 450), (706, 449)]
HL = E("SIZE", ".150"); PX = HL / 383.0
def strokes(cx, cy, warp, press, seed):
    """points of the 2 strokes on the ground: x, y, how hard the stick pressed"""
    R_ = []
    for i, pts in enumerate((S1, S2)):
        q = np.array([p[:2] for p in Q.spline([(x, y, 0) for x, y in pts], 520 if i == 0 else 130)], float); t = np.linspace(0, 1, len(q)); X, Y_ = warp((q[:, 0] - 500) * PX, -(q[:, 1] - 499) * PX, i, t); pr = press(i, t); R_.append(np.stack([cx + X, cy + Y_, pr], 1))
    return np.concatenate(R_)
w_ = lambda t, f, k: np.sin(f * t * 6.283 + PH[k]); PH = rn.uniform(0, 6.28, 16)
def neat(x, y, i, t): return x + .0011 * w_(t, 2.1, 0) + .0005 * w_(t, 6, 1), y + .0011 * w_(t, 1.7, 2) + .0005 * w_(t, 5, 3)
def pupil(x, y, i, t):
    a = math.radians(E("TILT", "-8")); f = .3 if i else 1.0; X = x * 1.04 + .0052 * w_(t * f, 2.2, 4) + .0021 * w_(t * f, 6.3, 5) + .0009 * w_(t * f, 15, 6); Y_ = y * .90 + .0050 * w_(t * f, 1.8, 7) + .0022 * w_(t * f, 5.7, 8) + .0009 * w_(t * f, 17, 9)
    if i == 0: X = X + .013 * np.clip((.14 - t) / .14, 0, 1); Y_ = Y_ - .016 * np.clip((t - .84) / .16, 0, 1) + .010 * np.clip((.10 - t) / .10, 0, 1)
    else: X, Y_ = X * .92 + .012, Y_ + .013 * t - .012
    return X * math.cos(a) - Y_ * math.sin(a), X * math.sin(a) + Y_ * math.cos(a)
GAP = E("GAP", ".142"); L1 = strokes(-GAP, .004, neat, lambda i, t: .92 + .10 * w_(t, 3.1, 10), 1); L2 = strokes(GAP + .004, -.006, pupil, lambda i, t: .86 + .30 * w_(t, 4.3, 11) + .12 * w_(t, 13, 12), 2); PT = np.concatenate([L1, L2]).astype(np.float32); log("points", len(PT), "x", PT[:, 0].min().round(3), PT[:, 0].max().round(3), "y", PT[:, 1].min().round(3), PT[:, 1].max().round(3))
def near_line(X, Y_):
    """distance to the nearest line, and the pressure there"""
    sh = X.shape; x, y = X.ravel().astype(np.float32), Y_.ravel().astype(np.float32); D_ = np.full(len(x), 9.0, np.float32); Pr = np.zeros(len(x), np.float32); idx = np.nonzero((np.abs(x) < .33) & (np.abs(y) < .14))[0]
    for s in range(0, len(idx), 20000): j = idx[s:s + 20000]; d = (x[j, None] - PT[None, :, 0]) ** 2 + (y[j, None] - PT[None, :, 1]) ** 2; k = d.argmin(1); D_[j] = np.sqrt(d[np.arange(len(j)), k]); Pr[j] = PT[k, 2]
    return D_.reshape(sh), Pr.reshape(sh)
# ---------------------------------------------------------------- the ground: the wide forest floor, and the swept patch in the middle (1.7 mm a cell)
WD, DP = E("WIDTH", ".0080"), E("DEEP", ".0050"); SW = lambda X, Y_: 1 - SS((np.hypot((X - .03) / E("PX", ".50"), (Y_ - .01) / E("PY", ".31")) - .84 + .16 * Q.fbm(X, Y_, .22, 3, 6)) / .30)      # 1 inside the swept place
big = lambda X, Y_: .030 * Q.fbm(X, Y_, 1.7, 3, 4) * SS((np.hypot(X, Y_) - .5) / .9) + .5 * Q.fbm(X, Y_, 14, 2, 6) * SS((np.hypot(X, Y_) - 3) / 8) + np.clip((Y_ - 7) / 40, 0, 1) ** 1.1 * 9
def fine(X, Y_):
    d, pr = near_line(X, Y_); n1, n2 = Q.fbm(X, Y_, .021, 3, 9), Q.fbm(X + 5, Y_, .006, 2, 11); q = d / WD + .10 * n1 + .02 * n2; k = 1 - SS((q + .10) / 1.30); rim = np.exp(-((q - 1.70) / .62) ** 2) * (.55 + .75 * np.clip(n1 + .35, 0, 1.2)); s = SW(X, Y_); arc = np.sin((np.hypot(X - .62, Y_ + .75) + .010 * Q.fbm(X, Y_, .2, 2, 14)) / .0235 * 6.283)      # the traces of the hand that swept it
    sm = .0052 * Q.fbm(X, Y_, .30, 3, 3) + .0016 * Q.fbm(X, Y_, .055, 3, 5) + .00055 * n2 + E("ARC", ".0010") * arc * np.clip(Q.fbm(X, Y_, .16, 2, 21) + .25, 0, 1) * (1 - k) * SS((d - .02) / .03); return big(X, Y_) + sm + (1 - s) * (.010 + .006 * Q.fbm(X, Y_, .07, 3, 8)) - DP * pr * k + DP * E("RIM", ".34") * pr * rim * (1 - k)
soil = Q.photo_grey("ACV_dust_soil", "gravelly_sand", "#5a5243", "#a5987f", (.90, .99), E("GSC", "1.7"), nstr=E("GN", ".55")); floor_ = leaf_floor(dark="#37362c", light="#7c7560"); BX, BY0, BY1 = .78, -.62, .62
hole = lambda X, Y_: big(X, Y_) + .010 - .08 * SS((BX - .03 - np.abs(X)) / .05) * SS((BY1 - .03 - np.abs(Y_)) / .05); o1, F1 = C.terrain("ACV_dust_near", -BX, BX, BY0, BY1, (920, 730), fine, soil); _, FL = C.terrain("ACV_forest_floor", -40, 40, -8, 60, (640, 600), hole, floor_); gz = gz_of(FL); z1 = gz_of(F1)
v = np.empty(len(o1.data.vertices) * 3, np.float32); o1.data.vertices.foreach_get("co", v); z = v.reshape(-1, 3); d, pr = near_line(z[:, 0], z[:, 1]); o1.data.attributes.new("damp", "FLOAT", "POINT").data.foreach_set("value", np.clip(E("DARK", ".62") * (1 - SS((d / WD - .3) / 1.0)) * np.minimum(pr, 1), 0, 1).astype(np.float32)); damp(soil, .50, .96)
# ---------------------------------------------------------------- crumbs beside the lines, pebbles, the stick
def clod(seed, sub=2):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); r_ = np.random.default_rng(seed); p = np.array([v.co for v in b.verts]); n = Q.fbm(p[:, 0] * 1.3 + seed * 3.1, p[:, 1] * 1.3 + p[:, 2] * 1.7, 1.0, 3, seed); p = p * (1 + .42 * n[:, None]) * np.array([1, r_.uniform(.7, .95), r_.uniform(.55, .85)]); f = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); return p, f
PR = [clod(i) for i in range(8)]
def bits(name, places, mat):
    VV_, FF_, k = [], [], 0
    for x, y, r in places: p, f = PR[rs.randrange(8)]; a = rs.uniform(0, 6.28); ca, sa = math.cos(a), math.sin(a); VV_.append(p @ np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]) * r + np.array([x, y, z1(x, y) + r * .30])); FF_.append(f + k); k += len(p)
    o = K.mesh(name, [tuple(map(float, v)) for v in np.concatenate(VV_)], [tuple(map(int, v)) for v in np.concatenate(FF_)], mat, smooth=False); C.uv_metres(o)
pl = []
for i in range(int(E("CRUMBS", "340"))): j = rs.randrange(len(PT) - 1); t = PT[j + 1, :2] - PT[j, :2]; n = np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-9); s = rs.choice((-1, 1)) * WD * (1.25 + abs(rs.gauss(0, .75))); pl.append((float(PT[j, 0] + n[0] * s), float(PT[j, 1] + n[1] * s), min(.0032, .0007 + rs.expovariate(1 / .0006))))
bits("ACV_dust_crumbs", pl, Q.photo_grey("ACV_dust_crumb", "gravelly_sand", "#4a4337", "#82765f", (.85, .98), 1.2, nstr=.6))
pb = [(rs.uniform(-.74, .74), rs.uniform(-.55, .58), min(.011, .0012 + rs.expovariate(1 / .0016))) for _ in range(420)]; dd, _ = near_line(np.array([p[0] for p in pb]), np.array([p[1] for p in pb])); bits("ACV_dust_pebbles", [p for p, d_ in zip(pb, dd) if d_ > .022 + p[2]], Q.photo_grey("ACV_dust_pebble", "concrete_wall_006", "#4c473d", "#9a917e", (.70, .95), .8, nstr=.8))
tip = L2[-1, :2] + np.array([.012, .002]); bark = Q.photo_grey("ACV_sub_stickbark", "dark_wooden_planks", "#4b3a28", "#8b7355", (.7, .92), .30, nstr=.9); ln = np.array([.40, -.917]); sx = lambda u: (float(tip[0] + ln[0] * .40 * u + .006 * math.sin(u * 5)), float(tip[1] + ln[1] * .40 * u + .004 * math.sin(u * 7 + 1)))
pts = []
for u in np.linspace(0, 1, 26): a, b = sx(u); pts.append((a, b, max(z1(a, b) + .0062, z1(*tip) + .0050 + .0085 * u) + .0008 * math.sin(u * 21)))
st = K.tube("ACV_sub_stick", pts, .0056, bark, 6, False); st.data.use_fill_caps = True
for sp in st.data.splines:
    for i, q in enumerate(sp.points): q.radius = (.55 if i == 0 else .82 if i == 1 else 1.0) * (1 + .10 * math.sin(i * 1.9) + .10 * (i % 7 == 3))
for u, dx, dy, dz, r in ((.36, .020, .016, .012, .0021), (.71, -.022, -.004, .016, .0018)): i = int(u * 25); a = Vector(pts[i]); K.tube(f"ACV_sub_stub{i}", [tuple(a), tuple(a + Vector((dx * .5, dy * .5, dz * .6))), tuple(a + Vector((dx, dy, dz)))], r, bark, 4, False).data.use_fill_caps = True
# ---------------------------------------------------------------- dry leaves, pushed to the side; the forest behind
dry = [grain(solid(f"ACV_dryleaf{i}", c, .9), 260, .45, .0004) for i, c in enumerate(("#7d6646", "#5f5039", "#8c7a58"))]; V, F_, MI = [], [], []
for i in range(int(E("DRY", "520"))):
    a = rs.uniform(0, 6.283); q = rs.uniform(.92, 1.50) if i % 3 else rs.uniform(.90, 1.06); x, y = .03 + E("PX", ".50") * q * math.cos(a), .01 + E("PY", ".31") * q * math.sin(a)
    L_ = rs.uniform(.026, .058); cu = rs.uniform(.05, .36); yw = rs.uniform(0, 6.28); R3 = Matrix.Translation((x, y, (z1(x, y) if abs(x) < BX - .03 and BY0 + .03 < y < BY1 - .03 else gz(x, y)) + .003 + .007 * rs.random())) @ Matrix.Rotation(yw, 4, "Z") @ Matrix.Rotation(rs.gauss(0, .20), 4, "X") @ Matrix.Rotation(rs.gauss(0, .20), 4, "Y"); k0 = len(V); pr_ = ((0, 0), (.12, .11), (.3, .23), (.5, .26), (.7, .20), (.87, .10), (1, 0)); mi = rs.randrange(3)
    for aa, w in pr_: u = (aa - .5) * L_; h = cu * L_ * (2 * aa - 1) ** 2 * .5; V += [tuple(R3 @ Vector(p)) for p in ((u, -w * L_, h + w * L_ * .45), (u, 0, h), (u, w * L_, h + w * L_ * .45))]
    for j in range(len(pr_) - 1): k = k0 + 3 * j; F_ += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]; MI += [mi, mi]
lv = K.mesh("ACV_dryleaves", V, F_, dry[0]); [lv.data.materials.append(m_) for m_ in dry[1:]]; lv.data.polygons.foreach_set("material_index", MI); lv.modifiers.new("t", "SOLIDIFY").thickness = .0006
TP, LF = woods(.56); T.plant("ACV_wood_ring", LF, [(-3.2, 5.4, 0, 11), (2.7, 6.4, 1, 11.5), (-.6, 9.0, 2, 11), (6.0, 5.2, 2, 11), (-6.6, 6.8, 1, 11.5)], gz, .15, .10, seed=8); T.plant("ACV_wood_bush", LF, [(-1.9, 3.0, 5, .9), (2.1, 3.4, 5, 1.0), (.3, 4.6, 5, 1.2)], gz, .20, .05, .85, seed=3, feet=False); GP = tuft_protos(("#6f7a52", "#8a8660"), 1, (.05, .16)); xy = [(x, y) for x, y in ((rs.uniform(-3, 3), rs.uniform(-.6, 5)) for _ in range(2600)) if math.hypot(x / .74, y / .56) > 1.0 and rs.random() < .55]; tufts("ACV_grass", GP, xy, gz, 12, (.4, .9))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_", "ACV_foot_ACV_wood")): o.visible_shadow = False
# ---------------------------------------------------------------- morning sun through the leaves, low, so the lines get a dark side; the camera goes from the neat letter to the other one
EL, AZ = E("EL", "27"), E("AZ", "-48"); m = mood("day", low=(.50, .57, .54), top=(.34, .42, .42), sky=E("SKY", ".50"), sun=E("KEY", ".5"), a0=3, a1=26, exp=E("EXP", ".60")); warm = Q.sun(E("SUN", "7.5"), EL, AZ, .7, (1.0, .82, .58)); warm.name = "ACV_sun_hard"; gb = gobo("canopy", Vector((E("GX", "0"), E("GY", "0"), 0)) + sundir(EL, AZ) * 3.0, sundir(EL, AZ), int(E("GNUM", "1300")), (2.6, 2.4), (.15, .052), 1.2, E("THR", "-.10"), int(E("GSEED", "17")))
go = next(o for o in bpy.data.objects if o.parent == gb); sd_ = sundir(EL, AZ); bm = bmesh.new(); bm.from_mesh(go.data); kill = []      # the light falls where the letters are
for f_ in bm.faces:
    w = Vector(gb.location) + f_.calc_center_median(); q_ = w - sd_ * (w.z / sd_.z)
    if ((q_.x - .035) / E("LX", ".47")) ** 2 + ((q_.y - .0) / E("LY", ".27")) ** 2 < 1 + .30 * math.sin(q_.x * 21) + .22 * math.sin(q_.y * 33 + 1): kill.append(f_)
log("open for the sun", len(kill), "of", len(bm.faces)); bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(go.data); bm.free()
try:
    for o in [gb]:
        b0 = Vector(o.location)
        for f in range(1, FRAMES + 1): t = f / 24; o.location = b0 + Vector((.020 * math.sin(t * .9) + .006 * math.sin(t * 2.3 + 1), .012 * math.sin(t * .7 + .6), 0)); o.keyframe_insert("location", frame=f)
except Exception as e: log("canopy", e)
xx_ = np.linspace(0, 1, 2001); vv_ = SS(xx_ / .10) * (1 - .985 * SS((xx_ - E("SLOW", ".52")) / .40)); ww_ = np.concatenate([[0], np.cumsum((vv_[1:] + vv_[:-1]) / 2)]); ww_ /= ww_[-1]      # off at once, there by second 4 (the line has 5), then it only drifts
fly([(0, (-.150, -.372, .276), (-.132, -.006, .0), None), (1, (.085, -.590, .520), (.052, -.022, .0), None)], E("LENS", "42"), E("FST", "5.6"), warp=lambda x: float(np.interp(x, xx_, ww_))); 
def late(m):      # dust doesn't shine: no glints on the steep little edges
    dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .6)
    for q in bpy.data.materials:
        if q.name.startswith(("ACV_dust", "ACV_slope_soil")):
            for n in q.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Specular IOR Level"].default_value = .04; n.inputs["Coat Weight"].default_value = 0
m["late"] = late
done(m, ["ACV_sub", "ACV_dust", "ACV_dryleaf"], ["ACV_sun"], ["ACV_sun"], ARGS, log, sat=.18, ssat=.45, green=.5, leaves=(.3, .95), coat=0.0)
