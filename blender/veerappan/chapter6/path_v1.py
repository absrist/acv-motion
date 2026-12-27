"""One forest path, 3 times of day (PC, 26/27 Dec 2026). SHOT picks the picture:
  PATH       VI S39  the last light: at a man's pace out of the dark, the trees open, a road, the evening sky. We stop at the road
  PATHDAY    X S03   the edge of the forest from inside, by day. The camera stands, the sun's spots wander over the ground: an hour goes by. Nobody comes
  PATHNIGHT  X S18   the path at night in the light of 1 torch: we walk, we stop, we go back, and the trees close in front of us. Then the torch goes out (S19)
  TORCHPOOL  XI S11  straight from above: a pool of torch light walks over roots, stones and leaves. Whoever holds the torch stays below the picture
  UNTILSIX   XI S12  a stone beside the path, a torch lying on it, switched off. SHOT=UNTILSIX4, 5, 6: 3 stills from the same place, only the sky gets lighter. The path stays empty
Nobody in any of them.
  SHOT=PATH FB1_RES=1920x1080 blender -b --factory-startup -y --python path_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "PATH"); HOUR_ = SHOT[8:9] or "4"; SHOT = "UNTILSIX" if SHOT.startswith("UNTILSIX") else SHOT; os.environ.setdefault("FB1_FRAMES", {"PATH": "432", "PATHDAY": "408", "PATHNIGHT": "456", "TORCHPOOL": "240", "UNTILSIX": "1"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[path]", *a, flush=True); random.seed(39); P.R.seed(39); C.reset(); M = P.materials(); rs = random.Random(39); RY = 27.0
px = lambda y: 1.05 * np.sin(np.asarray(y, float) * .135 + .35) + .28 * np.sin(np.asarray(y, float) * .41 + 1.2)
def H(X, Y_):
    d = np.abs(X - px(Y_)); wood = SS((RY - 2.6 - Y_) / 3); far = SS((Y_ - RY - 3.4) / 6); bank = SS((d - .7) / 1.5) * wood; return .16 * bank + .30 * Q.fbm(X, Y_, 5, 3, 4) * bank + .028 * Q.fbm(X, Y_, .9, 3, 8) * wood + .8 * Q.fbm(X, Y_, 16, 2, 6) * SS((d - 3) / 7) * wood - .34 * far + .22 * Q.fbm(X, Y_, 22, 2, 9) * far
_, FL = C.terrain("ACV_forest_floor", -46, 46, -22, 150, (520, 960), H, leaf_floor(dark="#2f3027", light="#69654f")); edge = lambda X, Y_: (1 - SS((np.abs(X - px(Y_)) + .34 * Q.fbm(X, Y_, 1.6, 3, 21) - .42) / .46)); _, FN = patch("ACV_path_ground", (-4.4, 4.4, -12, RY - 1.6), (260, 1100), H, earth_mat("ACV_path_earth", dark="#48433a", light="#867d6c"), edge); gf = gz_of(FL); gz = gf
road = Q.photo_grey("ACV_road", "asphalt_02", "#2c2f2f", "#5d605d", (.55, .85) if SHOT == "PATHDAY" else (.26, .50), .5, nstr=.6); C.plane("ACV_road", -60, 60, RY - 1.75, RY + 1.75, .035, road, 80, 2); dirt = earth_mat("ACV_road_earth", dark="#4a463c", light="#837b6d")
for s in (-1, 1): patch(f"ACV_road_edge{s}", (-46, 46, RY + s * 1.75 - 1.2, RY + s * 1.75 + 1.2), (700, 40), lambda X, Y_: H(X, Y_) * 0 + .0245 - .06 * SS((np.abs(Y_ - RY) - 1.75) / 1.0), earth_mat(f"ACV_road_earth{s}", dark="#4a463c", light="#837b6d"), lambda X, Y_, s=s: SS((np.abs(Y_ - RY) - 1.50 + .22 * Q.fbm(X, Y_, 1.1, 3, 5 + s)) / .30) * (1 - SS((np.abs(Y_ - RY) - 2.5) / .45)), up=.012)
log("land")
# ---------------------------------------------------------------- the trees: a row on both sides, never on the path, the last 2 as a gate
TP, LF = woods(.56); ROW = []; y = -13.0; k = 0
while y < RY - 4.2:
    for s in (-1, 1): d = 2.0 + rs.random() ** 1.6 * 2.1; ROW.append((float(px(y)) + s * d, y + rs.uniform(-.7, .7), rs.choice((0, 1, 2)), rs.uniform(10.0, 12.5)))
    y += rs.uniform(2.1, 3.1)
GATE = [(float(px(RY - 3.2)) - 2.15, RY - 3.4, 1, 11.5), (float(px(RY - 3.0)) + 2.35, RY - 3.1, 0, 12)]; 
if SHOT == "PATHNIGHT": ROW = [q for q in ROW if not 6.4 < q[1] < 10.2]; GATE += [(float(px(8.0)) - .80, 8.0, 0, 11.5), (float(px(8.7)) + .80, 8.7, 2, 12.0), (float(px(9.6)) - 2.7, 9.8, 1, 11.5), (float(px(9.9)) + 3.0, 9.9, 0, 11.5), (float(px(7.0)) + 2.9, 7.0, 1, 11), (float(px(6.9)) - 3.0, 6.8, 2, 11.5)]
T.plant("ACV_wood_row", LF, ROW, gf, .15, .09, seed=8); T.plant("ACV_wood_row_gate", LF, GATE, gf, .34, .05, seed=18); IN = []
for i in range(4000):
    x, y = rs.uniform(-15, 15), rs.uniform(-18, RY - 3.4)
    if abs(x - float(px(y))) > 4.4 and all((x - a) ** 2 + (y - b) ** 2 > 2.5 ** 2 for a, b, *_ in IN): IN.append((x, y, rs.choice((0, 1, 2)), rs.uniform(9.5, 12.5)))
    if len(IN) >= 95: break
T.plant("ACV_wood_in", LF, IN, gf, .15, .10, seed=5); BU = [(float(px(y)) + s * d, y, 5, h) for y, s, d, h in ((-1.5, 1, 1.9, 1.0), (2.8, -1, 1.7, .9), (6.0, 1, 2.1, 1.2), (8.6, -1, 2.2, 1.3), (11.5, 1, 1.8, 1.0), (14.4, -1, 1.9, 1.1), (17.0, 1, 2.4, 1.4), (19.6, -1, 2.0, 1.2), (21.8, 1, 2.0, 1.1), (23.0, -1, 2.9, 1.5), (4.3, 1, 3.4, 1.7), (12.8, -1, 3.6, 1.8), (16.0, 1, 4.2, 1.9), (-5.0, -1, 2.0, 1.1), (-8.0, 1, 2.3, 1.3))]; T.plant("ACV_wood_bush", LF, BU, gf, .18, .05, .85, seed=3, feet=False); far_woods(TP, gf, 520, (-45, 45, -21, RY - 3.5), lambda x, y: abs(x - float(px(y))) > 13, name="ACV_wood_side")
far_woods(TP, gf, 330, (-45, 45, RY + 62, 146), lambda x, y: True, 33, name="ACV_wood_over"); GP = tuft_protos(("#5f6a49", "#7c7858"), 1, (.10, .32), root=E("ROOT", ".09" if SHOT == "PATHNIGHT" else "0")); xy = []
for _ in range(26000):
    x, y = rs.uniform(-7, 7), rs.uniform(-12, RY - 2.4); d = abs(x - float(px(y)))
    if rs.random() < float(SS((d - .62) / .9)) * (.22 + .62 * float(Q.fbm(x, y, 1.7, 2, 8))): xy.append((x, y))
over = [(rs.uniform(-30, 30), RY + rs.uniform(2.5, 9) ** 1.0) for _ in range(6000)]; xy += over if SHOT != "PATHNIGHT" else []      # beyond the road: in torch light it would be a floating strip
tufts("ACV_grass", GP, xy, gf, 12, (.5, 1.25)); log("woods", len(ROW), len(IN), len(xy))
if SHOT == "PATHNIGHT":      # grass round the feet of the 2 trunks beside the path (27 Dec): in the torch's light their bare feet looked like lampshades standing on the ground
    rr = random.Random(77); ft = []
    for a, b in ((float(px(8.0)) - .80, 8.0), (float(px(8.7)) + .80, 8.7)):
        for i in range(90):
            w = rr.uniform(0, 2 * math.pi); r = rr.uniform(.36, .72); x, y = a + r * math.cos(w), b + r * math.sin(w)
            if abs(x - float(px(y))) > .24 + .34 * rr.random(): ft.append((x, y))
    near = [(q[0], q[1]) for q in ROW + GATE if abs(q[0] - float(px(q[1]))) < 4.6 and 2.0 < q[1] < RY - 2.4 and min((q[0] - a) ** 2 + (q[1] - b) ** 2 for a, b in ((float(px(8.0)) - .80, 8.0), (float(px(8.7)) + .80, 8.7))) > .01]      # and every other trunk the torch can reach: the 3rd one had the same hard edge
    for a, b in near:
        for i in range(110):
            w = rr.uniform(0, 2 * math.pi); r = rr.uniform(.36, .80); x, y = a + r * math.cos(w), b + r * math.sin(w)
            if abs(x - float(px(y))) > .34 + .34 * rr.random(): ft.append((x, y))
    tufts("ACV_grass_foot", GP, ft, gf, 14, (.30, .85)); log("feet", len(near) + 2, "trunks", len(ft))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_row", "ACV_wood_in", "ACV_foot_ACV_wood")) and SHOT != "PATHDAY": o.visible_shadow = False
at_ = lambda y, h, dx=0.0: Vector((float(px(y)) + dx, y, gz(float(px(y)), y) + h)); bob = lambda f, w: Vector((.011 * math.sin(f * .118 * 2 * math.pi * .5), 0, .013 * math.sin(f * .118 * 2 * math.pi))) * w
# ---------------------------------------------------------------- light and camera
if SHOT == "PATH":      # after sunset: the sky at the end of the path is the lamp
    m = mood("dusk" if False else "dawn", low=(.66, .455, .285), top=(.105, .165, .182), soft=E("SOFT", ".30"), sky=E("SKY", ".66"), sun=E("SUN", ".42"), el=62, az=350, ang=70, a0=28, a1=230, am=.86, mist=E("MIST", ".80"), exp=E("EXP", ".70")); Y0, Y1 = E("Y0", "2.5"), E("Y1", "21.4"); n = FRAMES; stop = 384 / 432; vz = lambda x: ease(min(1, x / stop), .16)
    ks = [(t, at_(Y0 + (Y1 - Y0) * t, 1.60), at_(Y0 + (Y1 - Y0) * t + 7.0 + 3 * t, 1.42 + .95 * t * t), at_(Y0 + (Y1 - Y0) * t + 6.0, 1.3)) for t in np.linspace(0, 1, 13)]; walk_ = lambda f: float(SS((f - 1) / 20)) * (1 - float(SS((f - 350) / 34))); fly(ks, 30, 5.6, warp=vz, shake=lambda f: bob(f, walk_(f))); subj, wm, kp = [], [], []; gr = .25
elif SHOT == "PATHDAY":
    m = mood("day", low=(.72, .78, .74), top=(.46, .55, .55), sky=E("SKY", ".58"), sun=E("KEY", ".5"), a0=16, a1=90, exp=E("EXP", ".62")); hs = Q.sun(E("SUN", "9"), 56, 150, .6, (1.0, .87, .66)); hs.name = "ACV_sun_hard"; hs.rotation_mode = "QUATERNION"
    for o in bpy.data.objects:
        if o.name.startswith(("ACV_wood_row", "ACV_wood_in", "ACV_wood_side", "ACV_wood_bush")): o.visible_shadow = False
    gobo("canopy", (0, 9, 8.6), (0, .001, 1), 62000, (13, 19), (.15, .052), 2.0, E("THR", "-.62"))
    for f in range(1, FRAMES + 1): q = (f - 1) / (FRAMES - 1); hs.rotation_quaternion = sundir(56 - 5 * q, 146 + E("TURN", "15") * q).to_track_quat("Z", "Y"); hs.keyframe_insert("rotation_quaternion", frame=f)
    fly([(0, at_(12.6, 1.30, -.35), at_(22.5, .98, .1), at_(16.5, .3))], 32, 5.6); subj, wm, kp = [], ["ACV_sun"], ["ACV_sun"]; gr = .5
elif SHOT == "TORCHPOOL":
    m = mood("night", sky=E("SKY", ".22"), sun=E("SUN", ".26"), el=52, az=120, ang=8, a0=12, a1=60, exp=E("EXP", "1.10")); Y0, V_, ZC, BACK = E("Y0", "1.2"), E("V", ".84"), E("ZC", "4.5"), E("BACK", "3.4"); rt = grain(solid("ACV_root", "#6a604d", .85), 60, .5, .006); sto = Q.photo_grey("ACV_path_stone", "concrete_wall_008", "#57564f", "#9a968a", (.6, .95), .7, nstr=.8); cp = Camp(gz, M, 11); rn = np.random.default_rng(11)
    for i, (y, s, w_, r) in enumerate(((2.2, 1, .5, .036), (3.6, -1, .3, .024), (4.5, 1, -.4, .045), (5.9, -1, .5, .030), (7.0, 1, .3, .040), (8.1, -1, -.5, .026), (9.2, 1, .4, .044), (10.6, -1, .5, .034), (11.8, 1, -.3, .038))):      # roots over the path, from the trees beside it
        pts = []
        for k, u in enumerate(np.linspace(0, 1, 9)): x = float(px(y)) + s * (1.75 - 2.75 * u); yy_ = y + w_ * u + .09 * math.sin(u * 7 + i) + rs.uniform(-.10, .10); pts.append((x, yy_, gz(x, yy_) + r * (.55 + .35 * math.sin(u * 9 + i)) - (.10 if k in (0, 8) else 0)))
        K.tube(f"ACV_root_{i}", pts, r, rt, 6, False, "NURBS"); a = Vector(pts[4]); b_ = [(a.x - s * d, a.y + .30 * d ** .8 * (1 if i % 2 else -1), 0) for d in (0, .25, .55, .9, 1.2)]; K.tube(f"ACV_root_{i}b", [(x, y_, gz(x, y_) + r * (.30 if k < 4 else -1.5)) for k, (x, y_, _) in enumerate(b_)], r * .55, rt, 5, False, "NURBS")
    for i in range(46): y = rs.uniform(-2, 15); d = rs.choice((-1, 1)) * (.15 + 1.6 * rs.random() ** .8); x = float(px(y)) + d; r = rs.uniform(.03, .10) * (1.6 if abs(d) > .9 else 1); o_ = cp.round_stone(f"ACV_path_stone{i}", x, y, gz(x, y) - r * .10, r * 1.25, 100 + i, .46, None, sto); o_.scale = (rs.uniform(1.1, 1.7), rs.uniform(.75, 1.0), 1)      # flat, longish, half in the ground: round ones look like eggs from above
    q = np.stack([rn.uniform(-4.2, 4.2, 5200), rn.uniform(-3, 16, 5200)], 1); dq = np.abs(q[:, 0] - px(q[:, 1])); q = q[rn.random(len(q)) < .25 + .75 * SS((dq - .3) / .8)]; Y.leaves("ACV_deadleaf", np.array([(x, y, gz(x, y) + .016) for x, y in q]), .095, Y.leaf_mat("ACV_deadleaf", "#6b5f4a", "#7a6c52"), rn, 2.4); yc = lambda f: Y0 + V_ * (f - 1) / 24; ks = []
    for t in np.linspace(0, 1, 13): y = yc(1 + t * (FRAMES - 1)); x = .8 * float(px(y)); g = gz(0, y); ks.append((t, (x, y, g + ZC), (x + .0004, y + .02, g), (x, y, g)))
    cam = fly(ks, E("LENS", "18"), 5.6, warp=lambda x: x, shake=lambda f: Vector((.010 * math.sin(f * .19), 0, 0))); L_ = bpy.data.lights.new("ACV_lantern_torch", "SPOT"); L_.spot_size = math.radians(E("CONE", "42")); L_.spot_blend = 1.0; L_.use_nodes = True; fo = L_.node_tree.nodes.new("ShaderNodeLightFalloff"); fo.inputs[0].default_value = E("NEAR", ".22"); L_.node_tree.links.new(fo.outputs["Linear"], next(n for n in L_.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]); L_.shadow_soft_size = .03; L_.color = (1.0, .80, .53); L_.energy = E("TORCH", "900"); t_ = bpy.data.objects.new("ACV_lantern_torch", L_); C.col().objects.link(t_); t_.rotation_mode = "QUATERNION"
    for f in range(1, FRAMES + 1):
        y = yc(f); st_ = f * .118 * math.pi; p = Vector((float(px(y - BACK)) + .24 + .02 * math.sin(st_), y - BACK, gz(0, y - BACK) + 1.12 + .018 * math.sin(2 * st_))); tg = Vector((float(px(y)) + .34 * math.sin(f * .034 + .4) + .06 * math.sin(f * .13) + .03 * math.sin(st_), y + .15 + .26 * math.sin(f * .027) + .05 * math.sin(2 * st_), gz(0, y))); t_.location = p; t_.rotation_quaternion = (tg - p).to_track_quat("-Z", "Y"); t_.keyframe_insert("location", frame=f); t_.keyframe_insert("rotation_quaternion", frame=f)
    subj, wm, kp = [], ["ACV_lantern"], ["ACV_lantern"]; gr = 0
elif SHOT == "UNTILSIX":
    HR_ = int(E("HOUR", HOUR_)); m = mood("night" if HR_ == 4 else "dawn", **{4: dict(low=(.021, .036, .039), top=(.0062, .0112, .0132), sky=.85, sun=.40, el=48, az=238, ang=10, a0=9, a1=58, am=.92, mist=.96, exp=1.15), 5: dict(low=(.150, .205, .215), top=(.034, .058, .070), soft=.30, sky=.76, sun=1.25, el=62, az=350, ang=60, a0=10, a1=90, am=.92, mist=.94, exp=1.0), 6: dict(low=(.62, .66, .60), top=(.20, .28, .30), soft=.30, sky=.80, sun=2.9, el=60, az=350, ang=70, a0=10, a1=100, am=.92, mist=.93, exp=.82)}[HR_]); sto = Q.photo_grey("ACV_path_stone", "concrete_wall_008", "#57564f", "#9a968a", (.6, .95), .7, nstr=.8); SX, SY = float(px(11.4)) + E("SDX", ".27"), 11.4; top = gz(SX, SY) + .40; flat_stone("ACV_path_stone_wait", SX, SY, .50, .36, top, 5, sto, .5, .03)
    stl_ = FB.flat("ACV_torch_steel", FB.srgb("#9aa19e"), rough=.26, metal=1.0, coat=(0, .3)); grain(stl_, 60, .10, .0006); blk = solid("ACV_torch_black", "#0f1212", .5); T0 = [K.lathe("ACV_torch_body", [(0, 0), (.016, 0), (.019, .003), (.019, .014), (.0178, .016), (.0178, .112), (.0195, .116), (.0195, .124), (.0185, .127), (.029, .158), (.0305, .162), (.0305, .180), (.028, .182), (.0268, .178), (.0262, .172), (0, .170)], stl_, 64), K.lathe("ACV_torch_glass", [(0, .177), (.0268, .177)], solid("ACV_torch_glass", "#131a1b", .06), 48)] + [K.lathe(f"ACV_torch_ring{i}", [(.0182, z - .002), (.0192, z - .001), (.0192, z + .001), (.0182, z + .002)], blk, 48) for i, z in enumerate((.030, .040, .050, .092, .102))] + [C.box("ACV_torch_switch", (0, -.0190, .076), (.010, .006, .022), blk, .002)]; zt_ = max(drop(SX + a, SY - .06 + b, top + 1)[0] for a in (-.08, 0, .08) for b in (-.02, 0, .02)); mt = Matrix.Translation((SX + .085, SY - .075, zt_ + .029)) @ Matrix.Rotation(math.radians(E("TROT", "18")), 4, "Z") @ Matrix.Rotation(math.radians(-91.5), 4, "Y"); bpy.context.view_layer.update()
    for o in T0: o.matrix_world = mt @ o.matrix_world
    fly([(0, at_(9.35, E("CZ", ".86"), E("CX", "-.20")), at_(17.5, E("TZ", ".62"), E("TX", ".16")), (SX, SY - .1, top))], E("LENS", "32"), 5.6); subj, wm, kp = ["ACV_torch"], [], ["ACV_torch"]; gr = {4: 0, 5: .15, 6: .35}[HR_]
else:
    m = mood("night", sky=E("SKY", ".34"), sun=E("SUN", ".16"), a0=7, a1=34, exp=E("EXP", "1.10")); Y0, Y1, Y2 = 1.0, 11.4, 5.6; F1, F2, F3 = 190, 300, 418
    def yy(f): return Y0 + (Y1 - Y0) * ease((f - 1) / (F1 - 1), .20) if f <= F1 else Y1 if f <= F2 else Y1 + (Y2 - Y1) * ease((f - F2) / (F3 - F2), .32) if f <= F3 else Y2
    back = lambda f: float(SS((f - F2) / (F3 - F2))); wk = lambda f: float(SS((f - 1) / 18)) * (1 - float(SS((f - F1 + 26) / 26))) + float(SS((f - F2) / 20)) * (1 - float(SS((f - F3 + 24) / 24))); ks = []
    for f in range(1, FRAMES + 1): y = yy(f); b = back(f); s_ = float(SS((f - F1) / 40)) * (1 - float(SS((f - F2) / 40))); a = at_(y, 1.58, E("SIDE", "-.12") * b); ks.append(((f - 1) / (FRAMES - 1), a + bob(f, wk(f)), at_(y + 5.6, .95 + .28 * s_, .55 * math.sin(max(0, f - F1) / 34) * s_ + .10 * b) + bob(f, wk(f) * .5), at_(y + 4.6, .6)))
    cam = fly(ks[::4] + [ks[-1]] if (len(ks) - 1) % 4 else ks[::4], 30, 4.0, warp=lambda x: x); L_ = bpy.data.lights.new("ACV_lantern_torch", "SPOT"); L_.spot_size = math.radians(E("CONE", "46")); L_.spot_blend = 1.0; L_.use_nodes = True; fo = L_.node_tree.nodes.new("ShaderNodeLightFalloff"); fo.inputs[0].default_value = E("NEAR", ".22"); L_.node_tree.links.new(fo.outputs["Linear"], next(n for n in L_.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]); L_.shadow_soft_size = .025; L_.color = (1.0, .80, .53); t_ = bpy.data.objects.new("ACV_lantern_torch", L_); C.col().objects.link(t_); t_.rotation_mode = "QUATERNION"; OFF = 424      # in the right hand, behind the lens
    for f in range(1, FRAMES + 1):
        sc = bpy.context.scene; sc.frame_set(f); mw = cam.matrix_world.copy(); p = mw @ Vector((.30, -.34, .10)); tg = mw @ Vector((.22 * math.sin(f * .031 + .5) + .06 * math.sin(f * .11), -.42 + .16 * math.sin(f * .023) + .05 * math.sin(f * .147), -4.4)); t_.location = p; t_.rotation_quaternion = (tg - p).to_track_quat("-Z", "Y"); t_.keyframe_insert("location", frame=f); t_.keyframe_insert("rotation_quaternion", frame=f); L_.energy = 0 if f >= OFF else E("TORCH", "1450") * (1 + .03 * math.sin(f * 1.7) + .02 * math.sin(f * .6)); L_.keyframe_insert("energy", frame=f)
    [setattr(k, "interpolation", "CONSTANT") for c in W3.curves(L_.animation_data.action) for k in c.keyframe_points if k.co.x >= OFF - 1]; bpy.context.scene.frame_set(1); subj, wm, kp = [], ["ACV_lantern"], ["ACV_lantern"]; gr = .15
m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), E("LEAF", {"PATH": ".5", "PATHDAY": ".62", "PATHNIGHT": ".7"}.get(SHOT, ".55"))), dim(("ACV_trunk",), E("TRUNK", ".55" if SHOT == "PATHDAY" else ".8"))); done(m, subj, wm, kp, ARGS, log, sat=.16, green=gr, leaves=(.25, .9))
