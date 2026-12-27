"""Chapter VI: the camp (PC, 26 Dec 2026). SHOT picks the picture:
  CAMPDUSK  VI S04       behind a big stone: first only a glow on the trees, then we rise over it: an empty camp, a fire just lit, a cloth shelter, a cassette player
  PLAYER    VI S13       close round the player, its keys in the fire's light, until the fire stands behind it
  DAWNUP    VI S18, S19  before dawn from straight above, the fire out, 5 empty blankets; then straight up, and there are more, and more, and a small radio (after a new build: bark_quiet_v1.py -- <out.blend> .38, else 1 lit trunk in the corner of the last picture is too bright). GUNS=1: old rifles beside the blankets (S19, version 2)
Nobody. Where this camp was isn't known, and the number of blankets is our reading.
  SHOT=CAMPDUSK FB1_RES=1920x1080 blender -b --factory-startup -y --python camp_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "CAMPDUSK"); os.environ.setdefault("FB1_FRAMES", {"CAMPDUSK": "192", "PLAYER": "240", "DAWNUP": "528"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[camp6]", *a, flush=True); random.seed(27); P.R.seed(27); C.reset(); M = P.materials(); rs = random.Random(9); UP = SHOT == "DAWNUP"; CR = 6.6 if UP else 3.3
# ---------------------------------------------------------------- land
RAD = lambda X, Y_: np.sqrt((np.asarray(X, float) / 1.25) ** 2 + (np.asarray(Y_, float) - (0 if UP else .6)) ** 2)
def H(X, Y_): r = RAD(X, Y_); return .10 * Q.fbm(X, Y_, 5, 3, 4) * SS((r - 2) / 3) * (.45 if UP else 1) + .018 * Q.fbm(X, Y_, .9, 3, 8) + .5 * Q.fbm(X, Y_, 19, 2, 6) * SS((r - 6 - 3 * UP) / 9) + np.clip((r - 14) / 60, 0, 1) ** 1.2 * 13 - .05 * np.exp(-((X ** 2 + Y_ ** 2) / .30 ** 2))
_, FL = C.terrain("ACV_forest_floor", -60, 60, -40, 80, (640, 640), H, leaf_floor()); b = CR + 4.6; _, FN = patch("ACV_camp_ground", (-b * 1.2, b * 1.2, -b, b), (420, 360), H, earth_mat(), lambda X, Y_: 1 - SS((RAD(X, Y_) + .75 * Q.fbm(X, Y_, 2.4, 3, 21) - CR) / 1.9))
gf, gn = gz_of(FL), gz_of(FN); gz = lambda x, y: gn(x, y) if RAD(x, y) < CR + .3 else gf(x, y); cp = Camp(gz, M, 9); log("land")
# ---------------------------------------------------------------- the camp's things
if UP:
    cp.ash_bed(H, ember=E("EMB", "2.4")); g_ = P.point("ACV_lantern_embers", (0, 0, gz(0, 0) + .13), E("EMBL", "3.2"), .12); g_.data.color = (1.0, .34, .08); bake(g_.data, "energy", [E("EMBL", "3.2") * (1 + .12 * math.sin(f * .05) + .06 * math.sin(f * .13 + 1)) for f in range(1, FRAMES + 1)])
    BL = [(28, 2.15, .10, 0), (97, 2.05, -.12, 1), (166, 2.25, .15, 2), (232, 2.10, -.05, 3), (303, 2.25, .12, 0)]      # the 5 we knew of: feet to the fire
    BM = [(9, 4.55, .10, 2), (19, 4.95, .02, 1), (52, 4.5, -.25, 0), (76, 4.35, .10, 3), (124, 4.6, .20, 2), (136, 5.15, .10, 0), (181, 4.65, -.12, 1), (192, 4.95, -.02, 3), (214, 5.0, .22, 2), (258, 4.45, -.10, 0), (270, 4.75, .06, 1), (327, 4.75, -.14, 3), (338, 5.2, .02, 2)]
    for i, (a, r, tw, k) in enumerate(BL + BM):
        t = math.radians(a); ex = 1.12; x, y = r * math.cos(t) * ex, r * math.sin(t); ro = math.atan2(y, x) - math.pi / 2 + tw; cp.spread(f"ACV_blanket_{i}", x, y, ro, k, seed=3 + i % 6, share=f"sp{i % 6}{k}"); hx, hy = x - math.sin(ro) * 1.02, y + math.cos(ro) * 1.02      # the head lies outside
        cp.folded(f"ACV_pillow_{i}", hx, hy, ro + rs.uniform(-.2, .2), (k + 1) % 4, .40, .25, .085, 3, share=f"pi{(k + 1) % 4}")
        if i in (0, 2, 3, 6, 9, 12, 15): sx, sy = x + math.cos(ro) * .62, y + math.sin(ro) * .62; P.slippers(i, sx, sy, ro + rs.uniform(-.5, .5), M, gz(sx, sy) + .004)
    if E("GUNS", "0"):      # version 2 (27 Dec): "A handful of men, a few old guns." 3 old rifles beside the first blankets, 8 beside the ones that come into the picture
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")); import people3d as PP; gm = PP.load("rifle"); gv = np.empty(len(gm.vertices) * 3, np.float32); gm.vertices.foreach_get("co", gv); gv = gv.reshape(-1, 3); lo, hi_ = gv.min(0), gv.max(0); k = 1.10 / float(hi_[0] - lo[0]); wood = None
        for i, (a, r, tw, _) in enumerate(BL + BM):
            if i not in (0, 2, 4, 6, 7, 8, 10, 12, 13, 15, 17): continue
            t = math.radians(a); x, y = r * math.cos(t) * 1.12, r * math.sin(t); ro = math.atan2(y, x) - math.pi / 2 + tw; d = E("GD", ".66") + rs.uniform(-.03, .05); u = rs.uniform(-.05, .22); gx, gy = x - math.cos(ro) * d - math.sin(ro) * u, y - math.sin(ro) * d + math.cos(ro) * u; o = bpy.data.objects.new(f"ACV_rifle_{i}", gm); C.col().objects.link(o); o.matrix_world = Matrix.Translation((gx, gy, gz(gx, gy) + float(hi_[1] - lo[1]) / 2 * k + .004)) @ Matrix.Rotation(ro + math.pi / 2 + rs.uniform(-.13, .13), 4, "Z") @ Matrix.Rotation(math.radians(90 if i % 3 else -90) + rs.uniform(-.04, .04), 4, "X") @ Matrix.Scale(k, 4) @ Matrix.Translation([-float(v) / 2 for v in lo + hi_])      # flat on its side
            for sl in o.material_slots:      # old dark wood, as in the hands of the figures
                if not wood: wood = sl.material.copy(); wood.name = "ACV_rifle_wood"; N, L = wood.node_tree.nodes, wood.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .55; hs.inputs["Value"].default_value = E("GV", ".75"); L.new(bc.links[0].from_socket, hs.inputs["Color"]); L.new(hs.outputs[0], bc)
                sl.link = "OBJECT"; sl.material = wood
        log("rifles", sum(o.name.startswith("ACV_rifle_") for o in bpy.data.objects), "scale", round(k, 3))
    sx, sy = E("RX", "3.35"), E("RY", ".62"); cp.round_stone("ACV_radiostone", sx, sy, gz(sx, sy) + .01, .20, 71, .40); zt, _ = drop(sx, sy); radio(sx, sy, zt - .002, .5, M, dial=E("DIAL", "7")); P.pot("ACV_camp_pot", -.95, .30, M, 1.0, gz(-.95, .30)); [P.tumbler(i, x, y, M, gz(x, y)) for i, (x, y) in enumerate(((.82, .70), (-.62, -.88), (.98, -.42)))]
    RING = [(-8.9, -2.7, 0, 11.0), (-8.6, 3.7, 1, 10.5), (-5.6, 7.7, 2, 10.0), (.7, 8.3, 0, 10.5), (6.3, 7.3, 1, 11), (9.2, 1.9, 2, 11), (8.7, -4.3, 0, 10.5), (4.7, -8.0, 1, 11), (-1.2, -8.3, 2, 10.5), (-6.4, -7.0, 0, 11), (-13.5, .5, 2, 12), (-13.0, 8.5, 0, 12), (13.6, 6.6, 0, 12), (13.8, -1.8, 1, 12), (13.4, -9.2, 1, 12), (-13.4, -7.4, 1, 11.5)]; BU = [(-11.4, 1.6, 1.6), (11.6, -1.2, 1.5)]
else:
    f0 = gz(0, 0); cp.ash_bed(H, ember=3.0, sticks=False, n=(120, 60)); firewood(cp, 0, 0, f0 + .02); hi = fire(0, 0, f0 + .05, E("FIREW", "42" if SHOT == "CAMPDUSK" else "62"), E("GAIN", "26"), scale=E("FSC", "1.0")); PX, PY = 1.10, -.58; cp.round_stone("ACV_flatstone", PX, PY, gz(PX, PY) + .02, .36, 73, .36, (1.25, 1.0, 1.0)); zt = min(drop(PX + a, PY + b)[0] for a in (-.11, 0, .11) for b in (-.06, 0, .06)); rec, kids = player((PX, PY, zt + .056), E("PROT", ".35")); names = {sl.material for o in kids for sl in o.material_slots if sl.material}
    for q in names: q.name = "ACV_player_" + q.name.replace("ACV_", "")
    cp.ridge(-3.6, 2.7, math.radians(-32)); P.flat_mat("ACV_mat_a", -3.35, 2.35, 1.0, 1.9, math.radians(58), M, gz(-3.35, 2.35) + .012); P.rolled("ACV_roll_a", -4.2, 3.1, 1.0, .12, math.radians(-38), M["mat"], gz(-4.2, 3.1), turns=4); cp.folded("ACV_blanket_0", -1.75, .35, .25, 0); cp.folded("ACV_blanket_1", -1.0, 1.75, -.35, 1); P.pot("ACV_camp_pot", .55, .95, M, 1.0, gz(.55, .95)); [P.tumbler(i, x, y, M, gz(x, y)) for i, (x, y) in enumerate(((.98, .55), (-.80, -.55)))]
    cp.round_stone("ACV_bigstone", E("SX", ".30"), E("SY", "-3.30"), gz(.3, -3.3) + E("SZ", ".28"), 1.08, int(E("SSEED", "77")), .72, (1.45, .95, 1.0))
    RING = [(-7.6, -2.6, 0, 11.5), (-6.6, 5.6, 1, 11.0), (-3.4, 8.2, 2, 10.5), (.4, 9.0, 0, 11.5), (2.6, 7.6, 1, 12.0), (5.15, 7.9, 2, 12.5), (7.0, 4.4, 0, 11.0), (7.6, .4, 1, 11.5), (6.6, -4.2, 2, 11.0), (-9.6, 2.0, 2, 12.0), (-8.8, 9.0, 0, 12.0), (8.9, 10.2, 1, 12.0), (10.8, 5.8, 0, 12.5), (-1.4, 12.6, 1, 11.0), (-6.0, 13.5, 2, 11.5), (4.6, -9.0, 0, 11.5), (-4.4, -8.6, 1, 11.0)]; BU = [(-5.6, 7.2, 2.0), (-1.6, 8.6, 1.7), (1.4, 9.4, 1.8), (6.3, 6.6, 2.0), (7.0, 2.4, 1.7), (-7.3, .6, 1.9), (-8.2, 4.6, 2.2), (6.9, -2.0, 1.5), (-6.8, -4.4, 1.6), (6.2, 8.8, 2.2), (-4.6, 10.0, 2.3)]
log("camp")
# ---------------------------------------------------------------- trees, grass
TP, LF = woods(.56); T.plant("ACV_wood_ring", LF, RING, gf, .15, .10, seed=8); T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in BU], gf, .20, .05, .85, seed=3, feet=False); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if UP and o.name.startswith(("ACV_wood_", "ACV_foot_ACV_wood"))]; R0 = 18.5 if UP else 14.5; far_woods(TP, gf, 520 if UP else 800, (-52, 52, -34, 70), lambda x, y: math.hypot(x, y) > R0 and not (not UP and y < -4 and abs(x) < 7)); GP = tuft_protos(("#4d5449", "#5a5a4c"), 1, (.10, .30)); xy = []
for i in range(26000 if not UP else 34000):
    x, y = rs.uniform(-13, 13), rs.uniform(-9 - 3 * UP, 15 - 3 * UP); r = float(RAD(x, y)) + .8 * float(Q.fbm(x, y, 2.2, 2, 5))
    if rs.random() < float(SS((r - CR + .2) / 2.2)) * (.55 + .45 * float(Q.fbm(x, y, 1.3, 2, 8))): xy.append((x, y))
tufts("ACV_grass", GP, xy, gz, 12, (.55, 1.35)); log("woods", len(xy))
# ---------------------------------------------------------------- light, camera
if UP:
    m = mood("dawn", sky=1.0, sun=1.5, a0=14, a1=60, exp=1.45); z0 = gz(0, 0); Z0, Z1 = E("Z0", "5.6"), E("Z1", "17.5"); up_ = lambda x: 0 if x < 24 / 528 else ease((x - 24 / 528) / (1 - 48 / 528), .30) if x < 1 - 24 / 528 else 1
    fly([(0, (0, 0, z0 + Z0), (0, .001, z0), (0, 0, z0)), (1, (0, 0, z0 + Z1), (0, .001, z0), (0, 0, z0))], 26, 11, warp=lambda x: (Z0 * (Z1 / Z0) ** up_(x) - Z0) / (Z1 - Z0), roll=lambda x: E("R0", "-14") + E("R1", "24") * up_(x)); m["late"] = lambda m: log("dim", dim(("ACV_leaf", "FB1_leaf", "ACV_tree", "ACV_wood"), E("LEAF", ".20"))); done(m, [], ["ACV_lantern", "ACV_ember"], [], ARGS, log, sat=.14, warm_emit=["ACV_ember"])
else:
    m = mood("dawn", low=(.105, .140, .142), top=(.040, .064, .071), sky=E("SKY", ".85"), sun=E("SUN", "1.0"), a0=8, a1=44, exp=E("EXP", ".85"))
    if SHOT == "CAMPDUSK": _, hs = halo("fire", (0, .25, f0 + .75), 3.1, E("HALO", ".16")); [(setattr(hs.inputs[1], "default_value", E("HALO", ".16") * flick(f) * (1 - .90 * float(SS((f - 26) / 84)))), hs.inputs[1].keyframe_insert("default_value", frame=f)) for f in range(1, FRAMES + 1)]
    if SHOT == "CAMPDUSK": cam = fly([(0, (.55, -5.30, gz(.5, -5.3) + E("CZ", ".86")), (.30, -3.0, 1.22), (.3, -3.4, 1.0)), (.45, (.42, -5.05, 1.50), (.24, -1.6, .98), (.3, -2.2, .7)), (1, (.18, -4.55, 2.20), (.16, .10, .38), (.45, -.2, .2))], 30, 4.0, r=.30); face(cam)
    else:
        P0 = Vector((PX, PY, zt + .045)); an = lambda a, r, z: P0 + Vector((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, z)); A0, A1 = E("A_0", "-128"), E("A_1", "-33"); ks = [(t, an(A0 + (A1 - A0) * t, .72 - .14 * t, .225 + .01 * t), P0 + Vector((0, 0, .055 - .03 * t)), P0 + Vector((0, -.02, .0))) for t in np.linspace(0, 1, 7)]; fly(ks, 42, 3.2, r=.30)
    done(m, ["ACV_player"], ["ACV_lantern", "ACV_ember"], [], ARGS, log, sat=.16, ssat=.6, warm_emit=["ACV_ember"], coat=.25)
