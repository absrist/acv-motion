"""CH09 S03 (also CH10 S20): the forest guest house of 1986 at night (Mac, 26 Dec 2026). A tiled roof, a verandah, 1 lamp, 2 dirt roads that meet under big trees. Our own house: nobody knows the real one. Nobody in the picture.
  The camera stands still while the door is shut (frames 1-261) and when it's suddenly open (262-284); then it goes up the steps, past the lamp, into the dark room: black
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s03_guest-house_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "528"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV, house9 as HS
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[guest-house]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(4); random.seed(4); C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def dseg(X, Y_, pts):      # distance to a bent line
    d = np.full(np.shape(X), 1e9)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]): t = np.clip(((X - ax) * (bx - ax) + (Y_ - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.hypot(X - ax - t * (bx - ax), Y_ - ay - t * (by - ay)))
    return d
sp = lambda p: [q[:2] for q in Q.spline([(a, b, 0) for a, b in p], 40)]
R1 = sp([(-34, -20), (-20, -14.5), (-9, -9.2), (-1.5, -7.0), (8, -5.9), (20, -6.5), (40, -11)]); R2 = sp([(6.5, -34), (4.6, -22), (2.6, -13.5), (.6, -8.2), (0, -5.0)])
road = lambda X, Y_: np.minimum(dseg(X, Y_, R1), dseg(X, Y_, R2)); yard = lambda X, Y_: np.maximum(np.abs(X) - 6.0, np.abs(Y_ + 3.6) - 2.2)
def H(X, Y_):
    d = road(X, Y_); r = 1 - SS((d - 1.25) / 1.0); rut = np.exp(-((d - .72) / .20) ** 2); far = SS((np.hypot(X, Y_) - 26) / 60) * (5 + 5 * Q.fbm(X, Y_, 40, 3, 8)) * (Y_ > -30); return .16 * Q.fbm(X, Y_, 7, 3, 3) * (1 - r) * SS((np.maximum(np.abs(X) - 5.5, np.abs(Y_ - 1) - 6)) / 5 + .1) + .03 * Q.fbm(X, Y_, 1.1, 3, 6) - .07 * r - .045 * rut * r + far
earth = photo_grey("ACV_gh_earth", "dry_ground_01", "#5a5345", "#978b75", (.88, .98), .32, nstr=.8); HS.ground_mix(earth, "road", .36); FL_ = lambda X, Y_: np.maximum(1 - SS((road(X, Y_) + .35 * Q.fbm(X, Y_, 1.6, 3, 5) - 1.0) / .9), (1 - SS((yard(X, Y_) + .5 * Q.fbm(X, Y_, 2.2, 3, 6)) / 1.6)) * .85)
land, FL = C.terrain("ACV_gh_land", -120, 120, -45, 150, (520, 420), lambda X, Y_: H(X, Y_) - .03, earth); near, FN = C.terrain("ACV_gh_near", -19, 19, -26, 12, (620, 620), H, earth); gz = lambda x, y: float(C.ground_z(FN if abs(x) < 18.9 and -25.9 < y < 11.9 else FL, np.array([x]), np.array([y]))[0]); [HS.set_attr(o, "road", FL_) for o in (land, near)]
HO = HS.house("ACV_gh", Matrix.Translation((0, 0, 0)), posts=[-5.38, -3.0, -1.12, 1.12, 3.0, 5.38], seed=3); W = HO["W"]; HS.toggle(HO["shut"], [(1, 261)], FRAMES); HS.toggle(HO["open"], [(262, FRAMES)], FRAMES); log("house")
bench = Y.grain_wood("ACV_gh_bench", "#3a3127", "#75674f", "x", rough=(.45, .7), fine=35, long_=2); C.box("ACV_gh_benchtop", (-3.3, -.42, .55 + .44), (1.7, .36, .045), bench, .008); [C.box("ACV_gh_benchleg", (-3.3 + s * .7, -.42, .55 + .21), (.06, .30, .42), bench, .006) for s in (-1, 1)]; P.pot("ACV_gh_pot", 4.75, -.55, M, 1.1, .55)
LX, LY, LZ = .66, -1.78, .55 + 1.56; FB.lantern((LX, LY, LZ), hang=.66); P.point_flame(30); Lg = bpy.data.lights["ACV_lantern_light"]; Lg.energy = E("LANT", "80"); Lg.shadow_soft_size = .03; bpy.data.objects["ACV_lantern_light"].visible_glossy = False
# trees: 2 big ones where the roads meet, a wood behind; 1 trunk close to the lens
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_wood_near", LF, [(-8.4, -4.6, 0, 14.5), (9.2, -8.6, 2, 15), (-6.2, -13.4, 1, 13.5), (10.4, 2.5, 1, 14), (-11.5, 3.2, 2, 14.5), (5.2, 9.5, 0, 14), (-3.4, 10.5, 1, 14.5), (15.5, -3, 0, 14), (-16, -6, 1, 14), (-.2, 13.5, 2, 15)], gz, .15, .08, seed=9); q_ = random.Random(6); far = []
while len(far) < 170:
    x, y = q_.uniform(-85, 85), q_.uniform(-22, 110)
    if abs(x) < 18 and y < 15 or float(road(np.array([x]), np.array([y]))[0]) < 3.5 or y < -5 and abs(x) < 24 + (y + 5) * -.4: continue
    k = q_.choice((0, 1, 2, 3, 5, 5)); far.append((x, y, gz(x, y) - .25, k, q_.uniform(1.2, 2.0) if k == 5 else q_.uniform(9.5, 14)))
Q.put("ACV_wood_far", TP, far, 5).visible_shadow = False
gm = FB.flat("ACV_gh_grassmat", FB.srgb("#5d6455"), rough=.85); GP = Y.grass_protos(gm, 6, 3, (.10, .34), 30, .13); Y.grass("ACV_gh_grass", GP, FN, (-15, -24, 15, 10), int(E("GR", "5200")), lambda x, y: (road(x, y) > 1.5) & (yard(x, y) > .4) & ~((np.abs(x) < 6) & (y > -3) & (y < 6)), 4, (.7, 1.5), 4.0, -.3, .3)
RC.recolour(subjects=["ACV_gh_tile"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.30, sat=.14, keep=["ACV_sun", "ACV_lantern"]); P.grey_leaves(.15, .9)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith("ACV_gh"): q.inputs["Coat Weight"].default_value = 0
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; LOW, TOP, SK = (.040, .060, .061), (.011, .020, .022), E("SKY", "1.0"); Q.sky(TOP, LOW, SK, .5); s_ = Q.sun(E("SUN", "1.7"), E("EL", "62"), E("AZ", "-140"), 2, (.74, .90, .92)); s_.data.color = (.74, .90, .92); s_.visible_glossy = False
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_star", "ACV_gh_black"))], 13, 95, .95, tuple(v * .96 for v in LOW), SK)
B = (1.75, -17.4, 1.45); D0 = Vector((0, 0, 1.75)); KEYS = [(0, B, (-.05, 0, 2.35), (0, -1.5, 1.8), 0, 31), (.38, (.95, -10.2, 1.50), (0, .5, 1.95), (0, -.8, 1.8), 0, 31), (.62, (.22, -5.6, 1.78), (-.02, 1.4, 1.80), (0, .2, 1.8), 0, 31), (.80, (0, -2.5, 2.02), (0, 3.0, 1.86), (0, .4, 1.8), 0, 31), (1, (0, .75, 1.95), (0, 5.0, 1.84), (0, 4.4, 1.8), 0, 31)]
# v3 (PC, 27 Dec): the distance to the door shrinks by the same percent per frame, so the picture never rushes; v4, on the words: the door opens at 262, the camera goes in from 285, all black by 480
G0, G1, NEAR = 283, 468, 1.0; us = np.linspace(0, 1, 2001); dist = np.array([-MV.curve([k[0] for k in KEYS], [k[1] for k in KEYS], u)[1] for u in us]); w = np.array([float(np.clip((f - G0) / 30, 0, 1)) for f in range(1, FRAMES + 1)]); w = w * w * (3 - 2 * w); w[:G0] = 0; c = np.cumsum(w); rate = math.log(dist[0] / NEAR) / c[G1 - 1]; D_ = dist[0] * np.exp(-rate * c); v_ = 0
for i in range(G1, FRAMES): v_ = D_[G1 - 2] - D_[G1 - 1] if i == G1 else min(.045, v_ * 1.05); D_[i] = D_[i - 1] - v_
U_ = np.interp(-np.maximum(D_, dist[-1]), -dist, us); log("percent per frame", round(100 * rate, 2), "door plane at frame", int(np.argmax(D_ <= 0)) + 1)
cam = MV.path(FRAMES, KEYS, fstop=E("FST", "5.6"), at=lambda f: float(U_[f - 1]))
fl_ = P.area("ACV_gh_fill", (-9, -24, 10), (0, 0, 1), (14, 8), E("FILL", "900"), (.55, .80, .84)); fl_.visible_camera = False; fl_.visible_glossy = False      # v2: the roof and the yard read as shapes, not as black
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".72"), log)
