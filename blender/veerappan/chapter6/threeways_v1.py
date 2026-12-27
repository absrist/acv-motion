"""3 ways leave the forest (PC, 27 Dec 2026): Chapter XI. SHOT picks the picture:
  WAYSDOWN   S13  "So what do you offer a man who trusts nobody?" The camera sinks from the height of the crowns to the height of a man. 3 tracks run out into open land, at the end of each a post with a lamp. All off
                  the last frame stands; the 3 lamps go on 1 by 1 as stills over it (LAMPS=1, 2, 3 and frame 288), so the voice sets the time
  WAYSOUT    S14  "3 stories. And all 3 come from the police." Out between the last trunks, and we stop at the edge. The 3 lamps are the same kind of lamp
  WALLNIGHT  S17  "We only know the answer. / Yes." The black wall of the forest from outside. LAMPS=0 nothing, LAMPS=1 a small light deep between the trunks (2 stills)
Nobody in any of them. The place is made up: it stands for a choice, not for a real spot.
  SHOT=WAYSDOWN FB1_RES=1920x1080 blender -b --factory-startup -y --python threeways_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "WAYSDOWN"); os.environ.setdefault("FB1_FRAMES", {"WAYSDOWN": "288", "WAYSOUT": "456", "WALLNIGHT": "1"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[ways]", *a, flush=True); random.seed(13); P.R.seed(13); C.reset(); M = P.materials(); rs = random.Random(13); NIGHT = SHOT == "WALLNIGHT"
ENDS = [(-18.0, 29.0), (1.6, 39.0), (18.6, 28.0)]; F0 = Vector((0, 4.5))
def way(k, u): e = Vector(ENDS[k]); p = F0.lerp(e, u); s = (-1, .35, 1)[k]; b = Vector((0, 1)) * 3.4 * (4 * u * (1 - u)) * (1 if k != 1 else 0) + Vector((1, 0)) * (1.5 * math.sin(u * 6.0) if k == 1 else -s * .9 * math.sin(u * 7)); return p + b * (.75 if k != 1 else 1)
WAY = [[way(k, u) for u in np.linspace(0, 1, 60)] for k in range(3)]; TRUNK = [Vector((.25 * math.sin(y * .4), y)) for y in np.linspace(-26, 4.5, 40)]
def dist_(X, Y_, line):
    X, Y_ = np.asarray(X, float), np.asarray(Y_, float); d = np.full(X.shape, 1e9)
    for a, b in zip(line[:-1], line[1:]): vx, vy = b.x - a.x, b.y - a.y; t = np.clip(((X - a.x) * vx + (Y_ - a.y) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - a.x - t * vx, Y_ - a.y - t * vy))
    return d
def dw(X, Y_): return np.minimum.reduce([dist_(X, Y_, w) for w in WAY + [TRUNK]])
# behind the lamps the 3 paths run on, thinner and thinner, and get lost in the open land: a path never stops at an edge
def on_(k):
    e = Vector(ENDS[k]); d = (WAY[k][-1] - WAY[k][-5]).normalized(); q = Vector(((-34.5, 41.0), (-.6, 56.0), (34.5, 40.0))[k]); n = (q - e).length * .5
    return [(1 - u) ** 2 * e + 2 * u * (1 - u) * (e + d * n) + u * u * q for u in (i / 39 for i in range(40))]
ON = [on_(k) for k in range(3)]
def dwx(X, Y_):
    d = dw(X, Y_)
    for w in ON:
        for i, (a, b) in enumerate(zip(w[:-1], w[1:])): d = np.minimum(d, dist_(X, Y_, [a, b]) + .85 * (i / (len(w) - 1)) ** 1.3)
    return d
EDGE = lambda x: 1.0 + 2.2 * np.sin(np.asarray(x, float) * .17 + .6) + 1.2 * np.sin(np.asarray(x, float) * .43)      # the forest ends about here
def base(X, Y_): o = SS((Y_ - EDGE(X)) / 8); return .10 * Q.fbm(X, Y_, 5, 3, 4) + .6 * Q.fbm(X, Y_, 24, 2, 6) * SS((np.abs(Y_) + np.abs(X) * .5 - 6) / 12) - 1.4 * SS((Y_ - 4) / 46) + 14 * SS((Y_ - 95) / 190) * (.4 + 1.2 * Q.fbm(X, Y_, 90, 2, 9))
def H(X, Y_): d = dwx(X, Y_); return base(X, Y_) - .10 * (1 - SS((d - .5) / 1.0)) + .02 * Q.fbm(X, Y_, .8, 3, 8)
fl = leaf_floor(dark="#36382d", light="#746f58"); _, FL = C.terrain("ACV_forest_floor", -62, 62, -96 if NIGHT else -34, 76, (900, 800), H, fl); _, FF = C.terrain("ACV_far_land", -420, 420, 70, 520, (300, 200), lambda X, Y_: base(X, Y_) - .04, leaf_floor("ACV_ground_far", "#36382d", "#746f58")); gfl, gff = gz_of(FL), gz_of(FF); gf = lambda x, y: gfl(x, y) if abs(x) < 61.5 and y < 75.5 else gff(x, y)
inside = lambda X, Y_: 1 - SS((dwx(X, Y_) + .42 * Q.fbm(X, Y_, 1.9, 3, 21) - .62) / .50); patch("ACV_path_ground", (-36, 36, -26, 57), (620, 1000), H, earth_mat("ACV_path_earth", dark="#5a5345", light="#a3987f"), inside, up=.016); log("land")
# ---------------------------------------------------------------- the forest: tall trunks to both sides of the path, a dark wall behind; the last 2 trunks are a gate
TP, LF = woods(.56); RW = []; DOWN = SHOT == "WAYSDOWN"
for y in (-22.5, -19.6, -17.0, -14.2, -11.6, -8.8, -6.0): RW += [(s * ((5.6 if DOWN and y > -16 else 2.3) + rs.random() * 1.5), y + rs.uniform(-.8, .8), rs.choice((0, 1, 2)), rs.uniform(10.5, 12.5)) for s in (-1, 1)]
GATE = [(-3.0, -1.6, 1, 11.5), (3.3, -1.0, 0, 12.0)] if not DOWN else [(-6.2, -1.6, 1, 11.5), (6.6, -1.0, 0, 12.0)]; T.plant("ACV_wood_row", LF, RW, gf, .15, .09, seed=8); T.plant("ACV_wood_row_gate", LF, GATE, gf, .25, .05, seed=18); IN = []
for i in range(6000):
    x, y = rs.uniform(-34, 34), rs.uniform(-30, 3)
    if y < float(EDGE(x)) - .8 and abs(x) > (7.5 if DOWN else 5.0) and all((x - a) ** 2 + (y - b_) ** 2 > 2.9 ** 2 for a, b_, *_ in IN): IN.append((x, y, rs.choice((0, 1, 2)), rs.uniform(9.5, 13)))
    if len(IN) >= 130: break
T.plant("ACV_wood_in", LF, IN, gf, .15, .10, seed=5); BU = [(rs.uniform(-33, 33), 0, 5, rs.uniform(1.0, 2.1)) for _ in range(64)]; BU = [(x, float(EDGE(x)) + rs.uniform(-2.4, 1.6), k, h) for x, _, k, h in BU if abs(x) > 3.6]; BU += [(x, y, 5, rs.uniform(.7, 1.5)) for x, y in ((rs.uniform(-55, 55), rs.uniform(7, 70)) for _ in range(190)) if float(dw(np.array([x]), np.array([y]))[0]) > 2.6]; BU = [q for q in BU if q[1] < 20 or float(dwx(np.array([q[0]]), np.array([q[1]]))[0]) > 1.3 + .5 * q[3]]; T.plant("ACV_wood_bush", LF, BU, gf, .18, .05, .85, seed=3, feet=False)
far_woods(TP, gf, 900, (-400, 400, 96, 500), lambda x, y: rs.random() < .8, big=(8, 12), small=(4, 8)); far_woods(TP, gf, 200, (-60, 60, -33, -6), lambda x, y: abs(x) > 12, name="ACV_wood_side"); NIGHT and far_woods(TP, gf, 520, (-60, 60, -95, -24), lambda x, y: True, 41, big=(9, 13), name="ACV_wood_deep"); GP = tuft_protos(("#6a6f50", "#968b66"), 1, (.16, .46)); xy = []
for _ in range(60000):
    x, y = rs.uniform(-46, 46), -6 + 70 * rs.random() ** 1.7
    xy.append((x, y))
A_ = np.array(xy); dd = dwx(A_[:, 0], A_[:, 1]); kq = Q.fbm(A_[:, 0], A_[:, 1], 3.0, 2, 8); ok = (dd > .75 + .5 * rs.random()) & (np.random.default_rng(2).random(len(A_)) < SS((dd - .6) / 1.2) * (.25 + .75 * kq) * SS((A_[:, 1] + 6) / 8)); tufts("ACV_grass", GP, [tuple(v) for v in A_[ok]], gf, 12, (.55, 1.35)); log("woods", len(IN), int(ok.sum()))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_", "ACV_foot_ACV_wood")): o.visible_shadow = False
# ---------------------------------------------------------------- 3 posts, 3 lamps, all alike
NL = int(E("LAMPS", {"WAYSDOWN": "0", "WAYSOUT": "3", "WALLNIGHT": "0"}[SHOT])); wd = Y.grain_wood("ACV_post_wood", "#3a352b", "#6c6353", "z", rough=(.7, .9)); irn = solid("ACV_post_iron", "#20262a", .5, .4); on = emit("ACV_lantern_core", "#ffb866", E("CORE", "34")); off = solid("ACV_post_glass", "#1c2424", .15)
def lamp_post(i, x, y, z, lit, e):
    C.cyl(f"ACV_post_{i}", (x, y, z - .4), (x + .04, y, z + 2.75), .060, wd, seg=10, r2=.045); K.tube(f"ACV_post_hook_{i}", [(x, y, z + 2.60), (x + .28, y, z + 2.74), (x + .46, y, z + 2.62)], .012, irn, 3); c = (x + .46, y, z + 2.30); C.cyl(f"ACV_post_wire_{i}", (c[0], y, z + 2.62), (c[0], y, z + 2.44), .006, irn, seg=6); C.cyl(f"ACV_post_cap_{i}", (c[0], y, c[2] + .13), (c[0], y, c[2] + .18), .085, irn, seg=20, r2=.03); C.cyl(f"ACV_post_foot_{i}", (c[0], y, c[2] - .16), (c[0], y, c[2] - .12), .080, irn, seg=20)
    g = C.cyl(f"ACV_{'lantern_glass' if lit else 'post_glass'}_{i}", (c[0], y, c[2] - .12), (c[0], y, c[2] + .13), .062, on if lit else off, seg=20)
    if lit: l = K.lamp(f"ACV_lantern_far_{i}", "POINT", (c[0], y - .02, c[2]), e, (1, .60, .26), shadow_soft_size=.10); halo(f"way{i}", (c[0], y - .35, c[2]), E("HR", "3.0"), E("HALO", ".34"), (1, .60, .26), 4.6)
if not NIGHT: [lamp_post(i, x + (1.3 if i < 2 else -1.6), y, gf(x + (1.3 if i < 2 else -1.6), y), i < NL, E("LAMP", "420")) for i, (x, y) in enumerate(ENDS)]
elif NL:
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cy, cx = E("CY", "20"), E("CX", "9.5"); eye = Vector((cx, cy, gf(cx, cy) + 1.62)); best = []      # the light must be seen between the trunks: we look for a place with a free line to the camera
    for yy_ in np.arange(-11, -20, -.5):
        for xx_ in np.arange(-9, 9, .3):
            q = Vector((float(xx_), float(yy_), gf(float(xx_), float(yy_)) + 1.2)); free = 0
            for a, b in ((0, 0), (.16, 0), (-.16, 0), (.30, .05), (-.30, .05), (0, .22), (0, -.15)): d = q + Vector((a, 0, b)) - eye; free += not bpy.context.scene.ray_cast(dg, eye, d.normalized(), distance=d.length - .05)[0]
            if free >= 6: u = (q.x - eye.x) / (eye.y - q.y) - (E("TX", "4.5") - eye.x) / eye.y; best.append((abs(u - E("WANT", "-.12")) - .012 * abs(yy_ + 11), free, q))
    best.sort(key=lambda t: (t[0], -t[1])); log("free places", len(best), best[0][2][:] if best else None); x, y, z = best[0][2] if best else (2.6, -15.5, gf(2.6, -15.5) + 1.2); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.045); o = FB.new_obj("ACV_lantern_core", bm, [on]); o.location = (x, y, z); o.visible_shadow = False; K.lamp("ACV_lantern_far", "POINT", (x, y, z), E("LAMP", "120"), (1, .60, .26), shadow_soft_size=.10); halo("deep", (x, y + .3, z), E("HR", "1.5"), E("HALO", ".30"), (1, .60, .26), 4.6)
# ---------------------------------------------------------------- light, camera
if NIGHT:
    m = mood("night", low=(.030, .048, .050), top=(.0075, .0130, .0150), sky=E("SKY", ".80"), sun=E("SUN", ".32"), el=40, az=-35, ang=14, a0=E("A0", "24"), a1=E("A1", "120"), am=.92, mist=.97, exp=E("EXP", "1.15")); cy = E("CY", "20"); cx = E("CX", "9.5"); fly([(0, (cx, cy, gf(cx, cy) + 1.62), (E("TX", "4.5"), 0, gf(0, 0) + 3.2), None)], E("LENS", "35"), 8)
else:
    m = mood("dawn", low=(.25, .305, .300), top=(.055, .092, .104), soft=E("SOFT", ".34"), sky=E("SKY", ".72"), sun=E("SUN", ".45"), el=48, az=-20, ang=60, a0=E("A0", "24"), a1=E("A1", "250"), am=.90, mist=E("MIST", ".90"), exp=E("EXP", ".95")); g0 = gf(0, -6)
    if DOWN: Z0 = E("Z0", "8.6"); fly([(0, (.5, -9.0, g0 + Z0), (.6, 13.5, -.6), (.5, 12, 0)), (.55, (.35, -8.2, g0 + 4.6), (.5, 22, .2), (.4, 14, 0)), (1, (.2, -6.4, g0 + 1.66), (.5, 40, gf(0, 40) + 2.3), (.3, 24, .5))], E("LENS", "28"), 5.6, warp=lambda x: min(1, ease(min(1, x / .93), .30)))
    else:
        stop = 380 / 456; bob = lambda f: Vector((.011 * math.sin(f * .118 * math.pi), 0, .013 * math.sin(f * .118 * 2 * math.pi))) * (float(SS((f - 1) / 20)) * (1 - float(SS((f - 350) / 34)))); Y0, Y1 = E("Y0", "-17.5"), E("Y1", "-2.4"); ks = [(t, (.25 * math.sin((Y0 + (Y1 - Y0) * t) * .4) + .1, Y0 + (Y1 - Y0) * t, gf(0, Y0 + (Y1 - Y0) * t) + 1.62), (.4 + .4 * t, 34 + 6 * t, gf(0, 38) + 2.6), (.2, Y0 + (Y1 - Y0) * t + 9 + 14 * t, 1)) for t in np.linspace(0, 1, 9)]; fly(ks, E("LENS", "28"), 5.6, warp=lambda x: ease(min(1, x / stop), .16), shake=bob)
face(bpy.context.scene.camera); m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), E("LEAF", ".45")), dim(("ACV_trunk",), .75)); done(m, [], ["ACV_lantern"], ["ACV_lantern"], ARGS, log, sat=.15, warm_emit=["ACV_lantern_core", "ACV_lantern_halo"], green=.2 if not NIGHT else 0, leaves=(.22, .9))
