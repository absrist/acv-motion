"""Chapter VI: Chapter II's hut by day, from inside (PC, 26 Dec 2026). SHOT picks the picture:
  HUTDOOR  VI S45   from the blinding door down to 3 pairs of slippers on the threshold, 1 pair smaller
  HUTWALL  VI S46   the woven wall: sun through the leaves, its spots wander like music; the camera stands
  HUTMAT   VI S47   along a steel tumbler, a small box of medicine and a folded shawl, very close, in a band of sun
Nobody. No words on the box.
  SHOT=HUTDOOR FB1_RES=1920x1080 blender -b --factory-startup -y --python hutday_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "HUTDOOR"); os.environ.setdefault("FB1_FRAMES", {"HUTDOOR": "360", "HUTWALL": "312", "HUTMAT": "384"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camp6 import *
ARGS = K.args(); log = lambda *a: print("[hut]", *a, flush=True); random.seed(6); C.reset(); M = P.materials(); rs = random.Random(6); P.R.seed(6)
hx0, hy0 = -P.HW / 2, -P.HD / 2; DX = hx0 + (P.DOOR[0] + P.DOOR[1]) / 2; info = P.hut(M, tarp=False); log("hut", info, "door", round(DX, 2))
# ---------------------------------------------------------------- ground: a swept mud floor inside, forest earth outside
H = lambda X, Y_: .05 * Q.fbm(X, Y_, 4, 3, 4) * SS((np.abs(Y_ + .0) - 1.9) / 1.5 + SS((np.abs(X) - 2.4) / 1.5)) + .008 * Q.fbm(X, Y_, .8, 3, 8) + np.clip((-Y_ - 9) / 40, 0, 1) ** 1.2 * 7
earth = Q.photo_grey("ACV_hut_earth", "ms_dried_leaves_sticks", "#2f3027", "#6a6552", (.86, .98), .42, nstr=.6); mud = Q.photo_grey("ACV_hut_floor", "beige_wall_001", "#4a4236", "#857a68", (.78, .96), 1.1, nstr=1.0); ob, F_ = C.terrain("ACV_hut_ground", -30, 30, -55, 12, (360, 400), H, earth); gz = gz_of(F_); C.terrain("ACV_hut_floor", hx0 + .02, -hx0 - .02, hy0 - .25, -hy0 - .02, (110, 90), lambda X, Y_: H(X, Y_) + .014 + .006 * Q.fbm(X, Y_, .5, 3, 14), mud)
gi = lambda x, y: float(H(np.array([x]), np.array([y]))[0]) + .014 + .006 * float(Q.fbm(np.array([x]), np.array([y]), .5, 3, 14)[0]); cp = Camp(gi, M, 4); TP, LF = woods(.58)
row = [(-6.5, -8.5, 0, 11), (-2.2, -13.5, 1, 12), (5.6, -10.5, 2, 11.5), (9.5, -7.0, 0, 11), (-10.5, -5.0, 1, 11), (2.2, -19, 0, 12), (-6.5, -20, 2, 12), (11, -18, 1, 12), (-14, -14, 0, 12), (6.5, -27, 2, 12), (-2, -29, 1, 12)]; T.plant("ACV_wood_out", LF, row, gz, .15, .10, seed=3); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name.startswith("ACV_wood_out")]; T.plant("ACV_wood_outb", LF, [(-3.2, -5.4, 5, 1.6), (4.0, -5.8, 5, 1.7), (7.3, -5.5, 5, 1.6), (-.6, -9.5, 5, 1.7), (2.3, -8.2, 5, 1.5), (.9, -12.5, 5, 2.2), (-3.4, -10.5, 5, 2.0), (4.9, -11.8, 5, 2.2)], gz, .2, .05, .85, seed=4, feet=False)
log("ground, trees")
if SHOT == "HUTDOOR":      # 3 pairs, as people leave them: toes inwards, 1 pair small. The plain rubber kind: a pale sole, a blue strap
    M["rubber"] = grain(solid("ACV_sub_sole", "#b9b4a4", .72), 60, .4, .0012); M["black"] = solid("ACV_sub_strap", "#3f6273", .45)
    for i, (x, y, r, s) in enumerate(((DX - .27, hy0 + .20, .16, 1.0), (DX + .02, hy0 + .33, -.10, .80), (DX + .30, hy0 + .17, -.30, 1.04))):
        P.slippers(i, x, y, r, M, gi(x, y) + .001)
        for o in [o for o in bpy.data.objects if o.name.startswith((f"ACV_slipper_{i}_", f"ACV_slipper_strap_{i}_"))]: d = Vector(o.location) - Vector((x, y, o.location.z)); o.location = Vector((x, y, o.location.z)) + Vector((d.x * s, d.y * s, 0)); o.scale = (s, s, s); o.name = "ACV_sub_" + o.name[4:]
    P.pot("ACV_hut_pot", -1.5, .7, M, 1.0, gi(-1.5, .7)); P.flat_mat("ACV_hut_mat", -1.2, -.5, .95, 1.9, .12, M, gi(-1.2, -.5) - .012)
    az, el = 176, 31
elif SHOT == "HUTWALL": az, el = 238, 34
else:
    P.flat_mat("ACV_hut_mat", .35, .22, 1.25, 2.0, .06, M, gi(.35, .22) - .012); z = gi(.3, .2) + .012; az, el = 192, 33
    P.tumbler("sub", .10, .14, M, z)
    # a small box of medicine: white card, 1 plain band, its flap open, a strip of tablets half out
    card = solid("ACV_sub_card", "#d9d8d0", .6); band = solid("ACV_sub_band", "#6b8f8a", .6); foil = grain(solid("ACV_sub_foil", "#b7bdbb", .28, 1.0), 700, .25, .0002); BM = at(.345, .15, z, .28); a = Y.boxes("ACV_sub_medbox", [((0, 0, .013), (.098, .052, .0255))], card, .0012); b = Y.boxes("ACV_sub_medband", [((-.018, 0, .013), (.020, .0526, .0262))], band, .0012); c = K.mesh("ACV_sub_medflap", [(.049, -.025, .0252), (.049, .025, .0252), (.068, .022, .034), (.068, -.022, .034)], [(0, 1, 2, 3)], card, smooth=False); so = c.modifiers.new("t", "SOLIDIFY"); so.thickness = .0006; V = Y.boxes("ACV_sub_strip", [((.062, 0, .012), (.075, .036, .0009))], foil, .0002); tb = []
    for i in range(3):
        for j in (-1, 1): o = K.lathe("ACV_sub_tablet", [(0, .0042), (.0036, .0038), (.0052, .0018), (.0056, 0)], foil, 20); o.location = (.060 + .0145 * i, j * .009, .0124); tb.append(o)
    for o in [a, b, c, V] + tb: o.matrix_world = BM @ o.matrix_world
    wl = [weave(stripes(solid("ACV_sub_wool", "#8f8b80", .95), "#3f5254", ((.075, .115), (.128, .138)), .34), .0017)] * 2; cp.folded("ACV_sub_shawl", .66, .17, .20, 2, .34, .27, .066, 6, z=z - .002, mats=wl)
# ---------------------------------------------------------------- light: a low sun through leaves, a bright mist outside, the hut dark
su = Q.sun(E("SUN", {"HUTWALL": "9", "HUTMAT": "5"}.get(SHOT, "11")), E("EL", str(el)), E("AZ", str(az)), E("SOFT", {"HUTDOOR": ".6"}.get(SHOT, "1.3")), (1.0, .82, .58)); sd = Vector((math.sin(math.radians(E("AZ", str(az)))) * math.cos(math.radians(E("EL", str(el)))), math.cos(math.radians(E("AZ", str(az)))) * math.cos(math.radians(E("EL", str(el)))), math.sin(math.radians(E("EL", str(el))))))
C.light("night", key_energy=0, key_rot=(50, 0, 0), world_strength=.05, haze=((0, 0, 1.3), (P.HW - .1, P.HD - .1, 2.4), E("HAZE", ".020"))); Q.sky((.40, .47, .46), (.66, .72, .69), E("SKYS", {"HUTDOOR": "2.4", "HUTWALL": ".45", "HUTMAT": ".6"}.get(SHOT, "1.1")))
if SHOT in ("HUTWALL", "HUTMAT"):      # the sun may pass the roof and the other walls here (we never see them), only the leaves stop it
    for o in bpy.data.objects:
        if o.name.startswith(("ACV_thatch", "ACV_post", "ACV_wall_front", "ACV_wall_left", "ACV_daub_front", "ACV_daub_left", "ACV_wall_back", "ACV_daub_back")) or (SHOT == "HUTMAT" and o.name.startswith(("ACV_wall_right", "ACV_daub_right"))): o.visible_shadow = False
    if SHOT == "HUTWALL": B_ = Y.boxes("ACV_hut_wood", [((6.5, 0, 2.0), (.1, 16, 7))], solid("ACV_hut_wood", "#070a08", 1.0), 0)      # deep shade under the trees behind the wall
if SHOT in ("HUTWALL", "HUTMAT"):      # a branch between the sun and the door; it sways, and the light with it
    tgt = Vector((P.HW / 2, .35, 1.05)) if SHOT == "HUTWALL" else Vector((.42, .15, .05)); gob = bpy.data.objects.new("ACV_leaf_sway", None); C.col().objects.link(gob); cx = tgt + sd * E("GD", {"HUTWALL": "2.1"}.get(SHOT, "4.6")); gob.location = cx; mt = solid("ACV_leaf_gobo", "#2c3327", .9); r = random.Random(17); V, F = [], []; u_ = sd.orthogonal().normalized(); v_ = sd.cross(u_)
    for i in range(int(E("GN", {"HUTWALL": "620"}.get(SHOT, "330")))):
        a, b = r.uniform(-1.5, 1.5), r.uniform(-1.3, 1.3)
        if math.sin(a * 3.1 + 1.3 * math.sin(b * 2.3)) + math.sin(b * 3.7 + a) * .7 + r.uniform(-.7, .7) < E("GT", {"HUTWALL": "-.35"}.get(SHOT, "-.15")): continue
        kk = E("GS", {"HUTWALL": "1.5"}.get(SHOT, "1")); L_, W_ = r.uniform(.07, .13) * kk, r.uniform(.022, .040) * kk; t = r.uniform(0, 6.283); d1 = u_ * math.cos(t) + v_ * math.sin(t); d2 = sd.cross(d1); c = u_ * a + v_ * b + sd * r.uniform(-.4, .4); k = len(V); V += [tuple(c - d1 * L_), tuple(c + d2 * W_ - d1 * L_ * .2), tuple(c + d1 * L_), tuple(c - d2 * W_ - d1 * L_ * .2)]; F.append((k, k + 1, k + 2, k + 3))
    lv = K.mesh("ACV_leaf_gobo", V, F, mt, smooth=False); lv.parent = gob; lv.visible_camera = False; gob.rotation_mode = "XYZ"
    for f in range(1, FRAMES + 1): q = f / 24; k = {"HUTWALL": 1.0, "HUTMAT": .45}[SHOT]; gob.location = cx + u_ * k * (.17 * math.sin(q * .86) + .05 * math.sin(q * 2.1 + 1)) + v_ * k * (.11 * math.sin(q * .57 + .8) + .035 * math.sin(q * 1.7)); gob.rotation_euler = tuple(sd * (.10 * k * math.sin(q * .71 + .4))); gob.keyframe_insert("location", frame=f); gob.keyframe_insert("rotation_euler", frame=f)
fi = K.lamp("ACV_hutfill", "AREA", (DX, hy0 - .15, .95), E("FILL", {"HUTDOOR": "26"}.get(SHOT, "12")), (.78, .92, .90), (0, .8, .6), size=1.0); fi.visible_camera = fi.visible_glossy = False
if SHOT == "HUTDOOR": fly([(0, (DX + .18, 1.18, 1.32), (DX + .05, hy0, 1.02), (DX, hy0, 1.0)), (.36, (DX + .16, 1.10, 1.24), (DX + .04, hy0, .92), (DX, hy0, .8)), (1, (DX + .06, .02, .46), (DX + .02, hy0 + .22, .03), (DX + .02, hy0 + .25, .05))], 34, 3.5, r=.24)
elif SHOT == "HUTWALL": fly([(0, (.42, .62, 1.18), (P.HW / 2, .28, 1.02), (P.HW / 2, .3, 1.0))], 40, 5.6)
else: fly([(0, (.10, -.300, z + .150), (.115, .14, z + .050), (.10, .13, z + .055)), (.5, (.33, -.315, z + .165), (.365, .15, z + .030), (.36, .13, z + .025)), (1, (.58, -.330, z + .190), (.655, .17, z + .038), (.65, .06, z + .04))], 46, 2.8, r=.18)
wrap(["ACV_sub", "ACV_tumbler"], ["ACV_sun"], ["ACV_sun", "ACV_hutfill", "ACV_beam_haze", "ACV_key"], E("EXP", ".9"), ARGS, log, sat=.18, ssat=.55, sup=.95, green=E("GREEN", ".5"), leaves=(.3, .95), coat=.05, late=lambda: [setattr(m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"], "default_value", 0.0) for m in bpy.data.materials if m.name.startswith("ACV_sub_wool")])      # wool gets no gloss: the sun stood in it as 2 white dots (27 Dec, full size)
