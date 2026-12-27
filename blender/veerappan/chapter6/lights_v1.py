"""The forest hid everybody else (PC, 27 Dec 2026): the Ending S09, S10, S11. 1 light in the dark forest, then 1 more for each line of the voice. Nobody is seen.
SHOT HIDE    S09 + the elephants' light: sideways past near trunks; the first light is hidden, seen, hidden again ("Where is he?"); the camera stops; then a 2nd light comes up deeper in
SHOT OTHERS  S10: backwards between the trunks; with every line a new light comes up in the place we've just left: the people the gang killed, the people the police beat, the prisoners
SHOT ABOVE   S10 + S11: the camera goes up through the crowns: 9 small lights close together (the 9 men), 1 for the villagers; then far more lights than we counted. "Not just 1 man": the first light goes out, all the others stay
No light is bigger than another; "the 9 men" are the only ones to count. The times are from the silent test; the recording decides.
  SHOT=HIDE FB1_RES=1920x1080 blender -b --factory-startup -y --python lights_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "HIDE"); os.environ.setdefault("FB1_FRAMES", {"HIDE": "536", "OTHERS": "560", "ABOVE": "808"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[lights]", *a, flush=True); random.seed(9); P.R.seed(9); C.reset(); M = P.materials(); rs = random.Random(9); UP = SHOT == "ABOVE"
def H(X, Y_): return .16 * Q.fbm(X, Y_, 7, 3, 4) + .9 * Q.fbm(X, Y_, 38, 2, 6) + .03 * Q.fbm(X, Y_, 1.1, 3, 8)
fl = leaf_floor(dark="#34352b", light="#6f6a55"); _, FL = C.terrain("ACV_forest_floor", -70, 70, -22, 110, (700, 660), H, fl); gfn = gz_of(FL)
if UP: _, FF = C.terrain("ACV_far_land", -420, 420, 100, 900, (240, 220), lambda X, Y_: H(X, Y_) - .05 + 46 * SS((Y_ - 260) / 420) * (.5 + .9 * Q.fbm(X, Y_, 170, 2, 9)), leaf_floor("ACV_ground_far", "#34352b", "#6f6a55")); C.terrain("ACV_side_land", -420, 420, -60, 112, (120, 40), lambda X, Y_: H(X, Y_) - .30, bpy.data.materials["ACV_ground_far"]); gff = gz_of(FF); gf = lambda x, y: gfn(x, y) if abs(x) < 69 and -21 < y < 109 else (gff(x, y) if y >= 101 else float(H(np.array([x]), np.array([y]))[0]) - .3)
else: gf = gfn
log("land")
# ---------------------------------------------------------------- the lights. F(sec) = frame of a second of the voice in this shot (1 s spare in front)
F = lambda s: int(round(24 * (s + 1))) + 1; L1, L2, L3, L4, L5 = (.6, 24.0), (8.6, 33.0), (-15.6, 24.5), (-12.0, 18.6), (-18.0, 14.2); N9 = [(-3.4 + dx, 40.0 + dy) for dx, dy in ((-4.6, -.8), (-2.7, 2.6), (-1.9, -2.7), (-.2, .5), (1.0, 4.3), (1.9, -1.9), (3.7, 1.9), (4.9, -1.2), (.1, -5.2))]; VI_ = (12.5, 47.0)
if SHOT == "HIDE": LT = [(L1, 0, 0), (L2, F(13.9), 0)]
elif SHOT == "OTHERS": LT = [(L1, 0, 0), (L2, 0, 0), (L3, F(.5), 0), (L4, F(6.0), 0), (L5, F(13.0), 0)]
else: LT = [(p, 0, 0) for p in (L2, L3, L4, L5)] + [(L1, 0, F(25.7 + 3.9))] + [(p, F(.7 + .42 * i), 0) for i, p in enumerate(N9)] + [(VI_, F(8.2), 0)]
CAM = {"HIDE": [(0, (-7.4, 0, 1.55), (-2.4, 24, 1.30), (*L1, .8)), (.34, (-1.55, .05, 1.55), (-.2, 24, 1.30), (*L1, .8)), (.44, (-.15, .1, 1.55), (.6, 24, 1.30), (*L1, .8)), (.60, (.25, .1, 1.55), (.9, 24, 1.30), (*L1, .8)), (1, (5.0, 0, 1.62), (4.6, 28, 1.35), (*L2, .8))],
       "OTHERS": [(0, (-14.9, 17.2, 1.30), (-15.5, 26, .95), (*L3, .6)), (.5, (-15.0, 8.8, 1.50), (-15.0, 26, .85), (*L4, .6)), (1, (-14.4, -1.6, 1.85), (-14.2, 26, .75), (*L5, .6))],
       "ABOVE": [(0, (1.5, -2.5, 8.8), (-1.0, 40, -5.5), None), (.62, (1.2, -7.0, 17.0), (-.6, 40, -3.0), None), (1, (.6, -15.0, 32.0), (.2, 60, 1.0), None)]}[SHOT]
eye = [Vector(k[1]) for k in CAM]; MORE = []
if UP:      # the ones we didn't count
    r3 = random.Random(77)
    while len(MORE) < 78:
        y = 20 + 200 * r3.random() ** .8; x = r3.uniform(-.62, .62) * (y + 18)
        if all(math.hypot(x - a, y - b) > 6.5 + .03 * y for a, b in MORE + [q[0] for q in LT]): MORE.append((x, y))
    LT += [(p, 0, 0) for p in MORE]
def light_(i, p, on, off):
    x, y = p; z = gf(x, y); s9 = UP and on and i < 14; k0 = .60 if s9 else 1.0; un = UP and p in MORE; c = Vector((x, y, z + .42)); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=E("BR", ".055") * (1.9 if UP else 1) * k0); mt = emit(f"ACV_lantern_drop{i}", "#ffc27a", 1); o = FB.new_obj(f"ACV_lantern_drop{i}", bm, [mt]); o.location = c; o.scale = (1, 1, 1.35); o.visible_shadow = False; em_ = next(n for n in mt.node_tree.nodes if n.type == "EMISSION")
    l = K.lamp(f"ACV_lantern_lamp{i}", "POINT", tuple(c + Vector((0, 0, .15))), 1, (1.0, .56, .22), shadow_soft_size=.06); h1, n1 = halo(f"g{i}", tuple(c + Vector((0, 0, .15 if not un else 4.4))), (E("HR", "2.1") if not UP else E("HRU", "3.4") * (1.35 if un else 1)) * k0 * (.72 if s9 else 1), 1, (1, .50, .18), 2.6); h2, n2 = halo(f"c{i}", tuple(c), (.42 if not UP else .95) * k0, 1, (1, .66, .32), 2.0); pw = E("POW", "150") * k0 * (1.0 if not UP else 1.5) * (.30 if s9 else (2.4 if un else 1)); G1, G2, SD = E("G1", ".17") if not UP else E("G1U", ".20") * (.7 if s9 else (1.5 if un else 1)), E("G2", ".75") * (.8 if s9 else 1), i * 1.7
    st = 1 if (on or off or i < 6) else 3
    for f in range(1, FRAMES + 1, st):
        v = (1.0 if not on else float(SS((f - on) / 40))) * (1.0 if not off else float(1 - SS((f - off) / 14))) * flick(f * .5, SD); l.data.energy = pw * v; l.data.keyframe_insert("energy", frame=f); em_.inputs[1].default_value = E("HOT", "30") * v; em_.inputs[1].keyframe_insert("default_value", frame=f); n1.inputs[1].default_value = G1 * v; n1.inputs[1].keyframe_insert("default_value", frame=f); n2.inputs[1].default_value = G2 * v; n2.inputs[1].keyframe_insert("default_value", frame=f)
for i, (p, on, off) in enumerate(LT): light_(i, p, on, off)
# each one is a lantern on a flat stone: a light never hangs in the air. From above they are bigger, so that they can be seen; the far ones nobody counts have no frame
lst = Q.photo_grey("ACV_lampstone_rock", "concrete_wall_006", "#23251f", "#55554b", (.62, .92), .9, nstr=.8)
for i, (p, on, off) in enumerate(LT[:15] if UP else LT): z = gf(*p); lamp_body(str(i), (p[0], p[1], z + .42), 1.25 if not UP else (1.9 if i < 5 else 1.35), lst, i, z)
log("lights", len(LT))
# ---------------------------------------------------------------- the trees: never in the way of a counted light where it has to be seen
TP, LF = woods(.56); SEE = [q[0] for q in LT[:len(LT) - len(MORE)]] if UP else [q[0] for q in LT]
def blocks(x, y, h, rad, eyes, pts):
    for e in eyes:
        for p in pts:
            dx, dy = p[0] - e.x, p[1] - e.y; ll = dx * dx + dy * dy; t = ((x - e.x) * dx + (y - e.y) * dy) / ll
            if 0 < t < 1.03 and math.hypot(x - e.x - t * dx, y - e.y - t * dy) < rad and e.z + (.7 - e.z) * t < h: return True
    return False
T_ = []
if SHOT == "HIDE":
    T.plant("ACV_wood_near", LF, [(-6.1, 2.9, 0, 11.5), (-3.3, 3.6, 1, 11), (-.75, 2.7, 2, 11.5), (2.75, 3.4, 0, 11), (6.6, 3.0, 1, 11.5), (9.8, 3.8, 2, 11)], gf, .15, .06, seed=8); T_ += [(-6.1, 2.9), (-3.3, 3.6), (-.75, 2.7), (2.75, 3.4), (6.6, 3.0), (9.8, 3.8)]; stop = [Vector((-.15, .1, 1.55)), Vector((.25, .1, 1.55))]; ends = [Vector((3.6, 0, 1.6)), Vector((5.0, 0, 1.6))]
if SHOT == "OTHERS": T_ += [(-14.9, y) for y in range(-3, 24, 2)]; stop = [Vector((-15.0, 8.8, 1.5)), Vector((-14.4, -1.6, 1.85))]
IN = []; n_ = 230 if not UP else 620; bx = (-34, 34, 5.5, 62) if SHOT == "HIDE" else ((-46, 18, -4, 62) if SHOT == "OTHERS" else (-66, 66, -20, 107))
for _ in range(40000):
    x, y = rs.uniform(bx[0], bx[1]), rs.uniform(bx[2], bx[3]); gap = 2.9 if not UP else 3.9; h = rs.uniform(9.5, 13) if not UP else rs.uniform(7.5, 11.5)
    if any((x - a) ** 2 + (y - b) ** 2 < gap ** 2 for a, b in T_) or any(math.hypot(x - q[0], y - q[1]) < (1.5 if not UP else 2.6) for q in SEE): continue
    if SHOT == "HIDE" and (blocks(x, y, 99, .75, stop, [L1]) or blocks(x, y, 99, .75, ends, [L2])): continue
    if SHOT == "OTHERS" and (abs(x + 14.9) < 1.7 and y < 23 or blocks(x, y, 99, .75, stop, [L3, L4, L5])): continue
    if UP and (blocks(x, y, h, 2.4, eye, SEE) or blocks(x, y, h, 1.7, [eye[-1], eye[-2].lerp(eye[-1], .55)], [q for q in MORE if abs(q[0] - x) < 16 and -2 < q[1] - y < 34 and q[1] < 112]) or math.hypot(x - 1.2, y + 4) < 6 or math.hypot(x - .8, y + 12) < 5): continue
    T_.append((x, y)); IN.append((x, y, rs.choice((0, 1, 2)), h))
    if len(IN) >= n_: break
if not UP: T.plant("ACV_wood_in", LF, IN, gf, .15, .10, seed=5); far_woods(TP, gf, 260, (-66, 66, 60, 106), lambda x, y: True, 31, big=(9, 13), name="ACV_wood_far")
else:
    X, Y_, S_ = (np.array(v, np.float32) for v in zip(*[(x, y, h) for x, y, k, h in IN])); C.scatter("ACV_wood_up", TP, X, Y_, np.array([k for _, _, k, _ in IN], np.int32), S_, np.random.default_rng(3).uniform(0, 6.283, len(X)).astype(np.float32), z=np.array([gf(float(a), float(b)) - .2 for a, b in zip(X, Y_)], np.float32)); EV = [q for q in MORE if q[1] > 60][:40]
    far_woods(TP, gf, 5200, (-300, 300, 100, 560), lambda x, y: rs.random() < .85 and not any(math.hypot(x - a, y - b) < 3.2 or blocks(x, y, 9, 2.0, eye[-1:], [(a, b)]) for a, b in EV if abs(a - x) < 14 and -40 < b - y < 40), 31, big=(8, 12), small=(3, 6), name="ACV_wood_far"); far_woods(TP, gf, 300, (-160, 160, 0, 100), lambda x, y: abs(x) > 68, 7, big=(8, 12), small=(3, 6), name="ACV_wood_side")
T.plant("ACV_wood_bush", LF, [(x, y, 5, rs.uniform(.7, 1.6)) for x, y in ((rs.uniform(bx[0], bx[1]), rs.uniform(max(bx[2], 4), 48)) for _ in range(70 if not UP else 0)) if all(math.hypot(x - q[0], y - q[1]) > 2.4 for q in SEE) and (SHOT != "OTHERS" or abs(x + 14.9) > 1.8) and not (SHOT == "HIDE" and y < 7)], gf, .18, .05, .85, seed=3, feet=False); log("trees", len(IN))
if not UP:
    GP = tuft_protos(("#6a6f50", "#968b66"), 1, (.14, .42)); xy = [(rs.uniform(bx[0], bx[1]), rs.uniform(1.5, 40)) for _ in range(9000)]; xy = [q for q in xy if rs.random() < float(Q.fbm(np.array([q[0]]), np.array([q[1]]), 3.0, 2, 8)[0]) + .35 and all(math.hypot(q[0] - l_[0][0], q[1] - l_[0][1]) > .42 for l_ in LT)]; tufts("ACV_grass", GP, xy, gf, 12, (.5, 1.2))
for o in bpy.data.objects:
    if UP and o.name.startswith(("ACV_wood_bush", "ACV_foot_ACV_wood")): o.visible_shadow = False
m = mood("night", low=(.030, .050, .053), top=(.0070, .0125, .0150), soft=.26, sky=E("SKY", ".72"), sun=E("SUN", ".34" if not UP else ".62"), el=48, az=30 if not UP else 20, ang=8, a0=E("A0", "7" if not UP else "40"), a1=E("A1", "62" if not UP else "420"), am=E("AM", ".93"), mist=E("MIST", ".80" if not UP else ".86"), exp=E("EXP", "1.15"))
cam = fly(CAM, E("LENS", {"HIDE": "40", "OTHERS": "32", "ABOVE": "30"}[SHOT]), 2.8 if not UP else 11, r=.20 if not UP else .30); face(cam)
done(m, [], ["ACV_lantern"], ["ACV_lantern"], ARGS, log, sat=.12, ssat=.3, warm_emit=["ACV_lantern_drop", "ACV_lantern_halo"], leaves=(.15, .9))
