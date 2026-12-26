"""One forest path, 3 times of day (PC, 26/27 Dec 2026). SHOT picks the picture:
  PATH       VI S39  the last light: at a man's pace out of the dark, the trees open, a road, the evening sky. We stop at the road
  PATHDAY    X S03   the edge of the forest from inside, by day. The camera stands, the sun's spots wander over the ground: an hour goes by. Nobody comes
  PATHNIGHT  X S18   the path at night in the light of 1 torch: we walk, we stop, we go back, and the trees close in front of us. Then the torch goes out (S19)
Nobody in any of them.
  SHOT=PATH FB1_RES=1920x1080 blender -b --factory-startup -y --python path_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "PATH"); os.environ.setdefault("FB1_FRAMES", {"PATH": "432", "PATHDAY": "408", "PATHNIGHT": "456"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
far_woods(TP, gf, 330, (-45, 45, RY + 62, 146), lambda x, y: True, 33, name="ACV_wood_over"); GP = tuft_protos(("#5f6a49", "#7c7858"), 1, (.10, .32)); xy = []
for _ in range(26000):
    x, y = rs.uniform(-7, 7), rs.uniform(-12, RY - 2.4); d = abs(x - float(px(y)))
    if rs.random() < float(SS((d - .62) / .9)) * (.22 + .62 * float(Q.fbm(x, y, 1.7, 2, 8))): xy.append((x, y))
xy += [(rs.uniform(-30, 30), RY + rs.uniform(2.5, 9) ** 1.0) for _ in range(6000)]; tufts("ACV_grass", GP, xy, gf, 12, (.5, 1.25)); log("woods", len(ROW), len(IN), len(xy))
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
else:
    m = mood("night", sky=E("SKY", ".34"), sun=E("SUN", ".16"), a0=7, a1=34, exp=E("EXP", "1.10")); Y0, Y1, Y2 = 1.0, 11.4, 5.6; F1, F2, F3 = 190, 300, 418
    def yy(f): return Y0 + (Y1 - Y0) * ease((f - 1) / (F1 - 1), .20) if f <= F1 else Y1 if f <= F2 else Y1 + (Y2 - Y1) * ease((f - F2) / (F3 - F2), .32) if f <= F3 else Y2
    back = lambda f: float(SS((f - F2) / (F3 - F2))); wk = lambda f: float(SS((f - 1) / 18)) * (1 - float(SS((f - F1 + 26) / 26))) + float(SS((f - F2) / 20)) * (1 - float(SS((f - F3 + 24) / 24))); ks = []
    for f in range(1, FRAMES + 1): y = yy(f); b = back(f); s_ = float(SS((f - F1) / 40)) * (1 - float(SS((f - F2) / 40))); a = at_(y, 1.58, E("SIDE", "-.12") * b); ks.append(((f - 1) / (FRAMES - 1), a + bob(f, wk(f)), at_(y + 5.6, .95 + .28 * s_, .55 * math.sin(max(0, f - F1) / 34) * s_ + .10 * b) + bob(f, wk(f) * .5), at_(y + 4.6, .6)))
    cam = fly(ks[::4] + [ks[-1]] if (len(ks) - 1) % 4 else ks[::4], 30, 4.0, warp=lambda x: x); L_ = bpy.data.lights.new("ACV_lantern_torch", "SPOT"); L_.spot_size = math.radians(E("CONE", "46")); L_.spot_blend = 1.0; L_.use_nodes = True; fo = L_.node_tree.nodes.new("ShaderNodeLightFalloff"); fo.inputs[0].default_value = E("NEAR", ".22"); L_.node_tree.links.new(fo.outputs["Linear"], next(n for n in L_.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]); L_.shadow_soft_size = .025; L_.color = (1.0, .80, .53); t_ = bpy.data.objects.new("ACV_lantern_torch", L_); C.col().objects.link(t_); t_.rotation_mode = "QUATERNION"; OFF = 424      # in the right hand, behind the lens
    for f in range(1, FRAMES + 1):
        sc = bpy.context.scene; sc.frame_set(f); mw = cam.matrix_world.copy(); p = mw @ Vector((.30, -.34, .10)); tg = mw @ Vector((.22 * math.sin(f * .031 + .5) + .06 * math.sin(f * .11), -.42 + .16 * math.sin(f * .023) + .05 * math.sin(f * .147), -4.4)); t_.location = p; t_.rotation_quaternion = (tg - p).to_track_quat("-Z", "Y"); t_.keyframe_insert("location", frame=f); t_.keyframe_insert("rotation_quaternion", frame=f); L_.energy = 0 if f >= OFF else E("TORCH", "1450") * (1 + .03 * math.sin(f * 1.7) + .02 * math.sin(f * .6)); L_.keyframe_insert("energy", frame=f)
    [setattr(k, "interpolation", "CONSTANT") for c in W3.curves(L_.animation_data.action) for k in c.keyframe_points if k.co.x >= OFF - 1]; bpy.context.scene.frame_set(1); subj, wm, kp = [], ["ACV_lantern"], ["ACV_lantern"]; gr = .15
m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), E("LEAF", {"PATH": ".5", "PATHDAY": ".62", "PATHNIGHT": ".7"}[SHOT])), dim(("ACV_trunk",), E("TRUNK", ".55" if SHOT == "PATHDAY" else ".8"))); done(m, subj, wm, kp, ARGS, log, sat=.16, green=gr, leaves=(.25, .9))
