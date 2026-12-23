"""CH02_S08_camera-and-tent: a 1999 video camera on its tripod, the lens cap hanging; far behind, soft, a plastic sheet over a rope with a
lantern under it and something white (Mac, 2026-12-23). The focus goes from the camera to the tent. Night, mist between thin trees.
No figure: what's under the sheet stays a soft white shape (a cloth over a bundle). The camera slides 14 cm, so the tent comes clear. 16 s."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch02_mac_common as K
from ch02_mac_common import *
import ch02_common as P
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[tent]", *a, flush=True)
rng = random.Random(99); C.reset(); M = P.materials()
M["grey"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*FB.srgb("#5a6061"), 1)
for k_, s_ in (("grey", 260), ("black", 260), ("rubber", 200)): grain(M[k_], s_, 0.18, 0.0004)

rs = np.random.RandomState(5); PH = rs.uniform(0, 6.28, (12, 2)); FQ = rs.uniform(.4, 2.6, (12, 2)) * rs.choice([-1, 1], (12, 2))
def H(X, Y): return sum(.05 / (1 + abs(a) + abs(b)) * np.sin(X * a + p) * np.cos(Y * b + q) for (a, b), (p, q) in zip(FQ, PH)) + .35 * np.clip((Y - 17) / 25, 0, 1)
g, FIELD = C.terrain("ACV_floor", -50, 50, -6, 80, (560, 520), H, M["leaves"]); gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])

# ---------------------------------------------------------------- the video camera and its tripod
CX, CY, CZ, TH = -.150, .95, 1.170, math.radians(56); root = P.camcorder((CX, CY, CZ), TH, M)
def child(o): o.parent = root; return o
cap = child(K.lathe("ACV_cam_cap", [(0, .004), (.029, .004), (.0345, .001), (.0345, -.006), (.031, -.006), (.031, -.001), (0, -.001)], M["black"], 40)); cap.location = (.043, -.116, -.052); cap.rotation_euler = (math.radians(82), 0, math.radians(38))
child(K.tube("ACV_cam_cord", [(.036, -.118, .070), (.042, -.119, .045), (.044, -.117, .010), (.0405, -.1125, -.022)], .0011, M["strap"], 2, kind="NURBS"))
child(K.tube("ACV_cam_strap", [(-.0485, .110, .116), (-.085, .135, .06), (-.10, .12, -.06), (-.095, .05, -.115), (-.085, -.02, -.05), (-.0485, -.050, .103)], .0042, M["strap"], 2, kind="NURBS"))
T_ = lambda n, y, r, w, m_: child(K.tube("ACV_cam_" + n, [(.004 + r * math.cos(a), y, .078 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], w, m_, 2, True))
def bx(n, c, s, m_, r=.0008): return child(C.box("ACV_cam_" + n, c, s, m_, rnd=r))
def cy(n, a, b, r, m_, seg=20): return child(C.cyl("ACV_cam_" + n, a, b, r, m_, seg=seg))
for i in range(6): T_(f"rib{i}", -.0835 - i * .0038, .0342, .0012, M["rubber"])      # the focus ring's rubber ribs, the zoom ring's lines, the hood's lip
for i in range(5): T_(f"zrib{i}", -.1285 - i * .0040, .0342, .0011, M["black"])
T_("lip", -.1862, .0408, .0013, M["rubber"]); T_("seam", -.1525, .0367, .0008, M["grey"])
mark = solid("ACV_cam_mark", "#c9cec9", .5)
for i in range(9): a = math.radians(100 + i * 18); cy(f"tick{i}", (.004 + .0362 * math.cos(a), -.1185, .078 + .0362 * math.sin(a)), (.004 + .0369 * math.cos(a), -.1185, .078 + .0369 * math.sin(a)), .0007 if i % 3 else .0012, mark, 10)
for i in range(7): bx(f"vent{i}", (-.0428, -.0655 + i * .0048, .112), (.0014, .0020, .016), M["black"], .0004)      # cooling slots
for i, (y, z) in enumerate(((-.070, .034), (-.070, .092), (.112, .034), (.112, .121), (.022, .1215))):      # screws, each with its slot
    cy(f"screw{i}", (-.0418, y, z), (-.0434, y, z), .0027, M["steel"], 18); bx(f"slot{i}", (-.0436, y, z), (.0006, .0040, .0007), M["black"], .0001)
for n, c, s in (("doorA", (-.0525, .035, .1205), (.0008, .119, .0010)), ("doorB", (-.0525, .035, .0860), (.0008, .119, .0008)), ("doorC", (-.0525, .035, .0985), (.0010, .062, .015)), ("latch", (-.0530, .088, .1100), (.0022, .013, .006))): bx(n, c, s, M["grey"] if n != "doorC" else M["glass"])
bx("seam1", (-.0427, -.043, .075), (.0008, .0009, .084), M["black"], .0002); bx("seam2", (0, -.0802, .032), (.056, .0008, .0009), M["black"], .0002); bx("seam3", (-.0427, .02, .0262), (.0008, .196, .0009), M["black"], .0002)
for i in range(3): cy(f"key{i}", (-.018 + i * .013, -.056, .1262), (-.018 + i * .013, -.056, .1300), .0042, M["black"], 20)
bx("mike1", (.012, -.066, .1385), (.012, .010, .016), M["black"], .002); [child(K.tube(f"ACV_cam_micrib{i}", [(.012 + .0107 * math.cos(a), -.078 - i * .005, .145 + .0107 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], .0007, M["rubber"], 1, True)) for i in range(7)]
bx("tally", (.030, -.0806, .118), (.006, .0012, .004), M["glass"]); bx("sensor", (-.024, -.0806, .040), (.016, .0014, .009), M["glass"])
for n, y, z in (("lugA", .110, .118), ("lugB", -.050, .105)): cy(n, (-.040, y, z), (-.0545, y, z), .0062, M["steel"], 20); cy(n + "c", (-.0545, y, z), (-.0565, y, z), .0076, M["black"], 20)
tri = []; top = Vector((CX, CY, CZ))
tri.append(C.box("ACV_cam_plate", (CX, CY, CZ + .012), (.062, .092, .016), M["black"], rnd=.004)); tri.append(C.cyl("ACV_cam_head", (CX, CY, CZ - .055), (CX, CY, CZ + .004), .024, M["grey"], seg=28)); tri.append(C.cyl("ACV_cam_neck", (CX, CY, CZ - .30), (CX, CY, CZ - .05), .0125, M["grey"], seg=24))
tri.append(C.cyl("ACV_cam_collar", (CX, CY, CZ - .135), (CX, CY, CZ - .095), .033, M["black"], seg=28)); tri.append(C.cyl("ACV_cam_knob", (CX + .02, CY - .02, CZ - .028), (CX + .042, CY - .042, CZ - .028), .011, M["black"], seg=18))
hd = Vector((-math.sin(TH), math.cos(TH), 0)); a = top + Vector((0, 0, -.03)); tri.append(C.cyl("ACV_cam_arm", tuple(a + hd * .02), tuple(a + hd * .21 + Vector((0, 0, -.085))), .0048, M["grey"], seg=14)); tri.append(C.cyl("ACV_cam_armgrip", tuple(a + hd * .15 + Vector((0, 0, -.058))), tuple(a + hd * .235 + Vector((0, 0, -.096))), .0095, M["rubber"], seg=16))
for i in range(3):
    an = .5 + i * 2.094; d = Vector((math.cos(an), math.sin(an), 0)); p0 = top + d * .030 + Vector((0, 0, -.115)); p1 = Vector((CX, CY, 0)) + d * .46; p1.z = gz(p1.x, p1.y); m_ = p0.lerp(p1, .48)
    tri.append(C.cyl(f"ACV_cam_leg{i}", tuple(p0), tuple(m_), .0125, M["black"], seg=18)); tri.append(C.cyl(f"ACV_cam_leglow{i}", tuple(m_), tuple(p1), .0088, M["grey"], seg=16)); tri.append(C.cyl(f"ACV_cam_clip{i}", tuple(p0.lerp(p1, .455)), tuple(p0.lerp(p1, .495)), .0165, M["grey"], seg=18))
log("camera")

# ---------------------------------------------------------------- the sheet over a rope: open towards us, a lantern under it, something white
TX, TY, YAW = 2.15, 13.0, math.radians(-24); RZ = Matrix.Translation((TX, TY, 0)) @ Matrix.Rotation(YAW, 4, "Z"); W = lambda x, y, z: RZ @ Vector((x, y, z))
sheet = bpy.data.materials.new("ACV_sheet"); sheet.use_nodes = True; N, L = sheet.node_tree.nodes, sheet.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.42, .52, .55, 1); B.inputs["Roughness"].default_value = .34
tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (.55, .60, .58, 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .42; L.new(B.outputs[0], mx.inputs[1]); L.new(tl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 6; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .03; L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); L.new(bp.outputs[0], tl.inputs["Normal"])
nu, nv = 70, 54; V, Fc = [], []; HR, HE, HW_ = 1.92, .42, 1.62
for j in range(nv + 1):
    for i in range(nu + 1):
        s = -1 + 2 * i / nu; y = -1.35 + 2.7 * j / nv; a = abs(s); tie = .5 + .5 * math.cos(2 * math.pi * (y + 1.35) / 1.35)      # pulled out at 3 ties, slack between
        x = s * HW_ * (1 - .07 * (1 - tie) * a); z = HR - .05 * (1 - (y / 1.35) ** 2) - (HR - HE) * (a ** .92) - .16 * math.sin(math.pi * a) * (.75 + .25 * tie) + .10 * (1 - tie) * a ** 3 + .012 * math.sin(17 * y + 6 * s) * a + .010 * math.sin(29 * a + 5 * y)
        V.append(W(x, y, z))
for j in range(nv):
    for i in range(nu): k = j * (nu + 1) + i; Fc.append((k, k + 1, k + nu + 2, k + nu + 1))
K.mesh("ACV_sheet", V, Fc, sheet)
jr = M["jute"]; TR = [W(.06, -2.75, 0), W(-.05, 2.7, 0)]
K.tube("ACV_rope_ridge", [tuple(W(.05 * -y / 2.7, y, HR + .012 - .05 * (1 - (y / 2.7) ** 2) + .035 * (abs(y) / 2.7))) for y in np.linspace(-2.72, 2.68, 15)], .008, jr, 2)
for s in (-1, 1):
    for y in (-1.35, 0, 1.35): e = W(s * HW_, y, HE); p = W(s * (HW_ + .55), y * 1.15, 0); p.z = gz(p.x, p.y); K.tube("ACV_rope_tie", [tuple(e), tuple(p)], .005, jr, 2); C.cyl("ACV_peg", (p.x, p.y, p.z - .05), (p.x + s * .05, p.y, p.z + .16), .016, M["pole"], seg=8)
for i, p in enumerate(TR): C.cyl(f"ACV_tent_tree_{i}", (p.x, p.y, gz(p.x, p.y) - .1), (p.x + .18, p.y + .05, 6.4), .062, M["pole"], seg=14, r2=.03)
P.flat_mat("ACV_mat_tent", *W(.05, .15, 0)[:2], 1.5, 2.1, YAW, M, gz(TX, TY) + .03)
lp = W(.22, -1.02, 1.08); FB.lantern((lp.x, lp.y, lp.z), hang=.62); P.point_flame(); Lg = bpy.data.lights["ACV_lantern_light"]; P.point("ACV_lantern_fill", (lp.x, lp.y, lp.z - .12), 26.0)
# v2 (PC, 23 Dec): the white thing is what the script says: a white shirt and a white dhoti, on a line across the tent. Nobody is shown.
white = solid("ACV_white_shirt", "#cfd1c9", 0.9); grain(white, 420, .22, .0008); wdh = solid("ACV_white_dhoti", "#c6c8c0", 0.9); grain(wdh, 420, .22, .0008); edge = solid("ACV_white_border", "#6d716c", 0.9)
LY, LZ = .35, 1.27; K.tube("ACV_line", [tuple(W(x, LY, LZ - .018 * (1 - (x / .60) ** 2))) for x in np.linspace(-.60, .60, 13)], .0032, jr, 2)
def loft(rows, n):
    V = [p for r in rows for p in r]; return V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
def smooth(o): o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
N1 = 72; ang = [2 * math.pi * i / N1 for i in range(N1)]; rows = []
for v in np.linspace(0, 1, 40):      # the body: neck, sloping shoulders, chest, open hem; soft folds that grow towards the hem
    w = np.interp(v, [0, .05, .10, .16, .5, 1], [.070, .150, .212, .228, .222, .246]); d = np.interp(v, [0, .06, .16, .5, 1], [.050, .046, .060, .064, .070]); z = np.interp(v, [0, .05, .10, .16, 1], [0, -.022, -.050, -.105, -.72]); k = np.clip((v - .16) / .84, 0, 1)
    rows.append([(w * math.cos(a) * (1 + .02 * k * math.sin(9 * a)), d * math.sin(a) * (1 + .34 * k * math.sin(6 * a + 2.2 * v) + .20 * k * math.sin(11 * a - 3 * v)) , z + .012 * k * math.sin(3 * a + 1)) for a in ang])
shirt = [K.mesh("ACV_white_shirt_body", *loft(rows, N1), white)]
shirt.append(K.mesh("ACV_white_shirt_collar", *loft([[(r * math.cos(a), r * .72 * math.sin(a), z + .010 * math.sin(a)) for a in ang] for r, z in ((.071, -.004), (.070, .020), (.074, .036), (.082, .030), (.089, .004))], N1), white))
for s_ in (-1, 1):                    # long sleeves, empty, hanging
    pth = [(.185, -.075), (.235, -.135), (.268, -.24), (.284, -.37), (.288, -.50), (.284, -.60)]; rr = []
    for j in range(26):
        t = j / 25 * (len(pth) - 1); i = min(int(t), len(pth) - 2); f = t - i; px, pz = [pth[i][q] * (1 - f) + pth[i + 1][q] * f for q in (0, 1)]; tx_, tz_ = pth[i + 1][0] - pth[i][0], pth[i + 1][1] - pth[i][1]; l_ = math.hypot(tx_, tz_); nx, nz_ = -tz_ / l_, tx_ / l_; r = np.interp(j / 25, [0, .3, .85, 1], [.078, .066, .052, .056]); q = .010 * math.sin(j * .9) * (j / 25)
        rr.append([(s_ * (px + nx * r * math.cos(a) + q), .50 * r * math.sin(a) * (1 + .3 * math.sin(3 * a + j * .35)) - .006, pz + nz_ * r * math.cos(a)) for a in ang[::3]])
    shirt.append(K.mesh("ACV_white_shirt_sleeve", *loft(rr, N1 // 3), white))
shirt.append(K.tube("ACV_white_shirt_placket", [(.004, -np.interp(v, [0, .06, .16, .5, 1], [.052, .049, .064, .070, .078]) * 1.0, np.interp(v, [0, .05, .10, .16, 1], [0, -.022, -.050, -.105, -.70])) for v in np.linspace(.02, 1, 16)], .0022, edge, 1)); shirt.append(K.tube("ACV_hanger", [(-.19, 0, -.052), (-.10, 0, -.022), (0, 0, .012), (.10, 0, -.022), (.19, 0, -.052)], .006, M["pole"], 2)); shirt.append(K.tube("ACV_hanger_hook", [(0, 0, .012), (0, 0, .050), (.012, 0, .068), (0, 0, .080), (-.010, 0, .072)], .0018, M["steel"], 2, kind="NURBS"))
[smooth(o) for o in shirt if o.type == "MESH"]
NX, NZ, W2 = 60, 46, .205; V, Fc = [], []      # the dhoti: folded lengthways, thrown over the line, a thin border at both long edges
for j in range(NZ + 1):
    t = -.52 + (.52 + .78) * j / NZ; dr = abs(t); front = 1 if t > 0 else -1
    for i in range(NX + 1): u = -1 + 2 * i / NX; k = min(1, dr / .35); V.append((u * W2 * (1 - .10 * k * (.5 + .5 * math.sin(4 * t))), -front * (.010 + .012 * k) - .020 * k * math.sin(7.5 * u + 1.2 * front) - .010 * k * math.sin(17 * u + 3 * t), .006 - dr - .014 * k * math.sin(2.2 * u + front)))
for j in range(NZ): Fc += [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for i in range(NX)]
dh = smooth(K.mesh("ACV_white_dhoti", V, Fc, wdh)); dh.data.materials.append(edge); [setattr(p, "material_index", 1) for p in dh.data.polygons if p.index % NX in (2, NX - 3)]
for n, obs, x, zt, yw, ph in (("shirt", shirt, .24, LZ - .078, -8, 0), ("dhoti", [dh], -.40, LZ - .012, 5, 40)):      # a breath of wind: 1 degree, still at the last frame
    e = K.group("ACV_hang_" + n, obs, tuple(W(x, LY, zt)), (0, 0, math.degrees(YAW) + yw))
    for f in range(0, FRAMES + 1, 16): e.rotation_euler.x = math.radians(1.1) * math.sin(2 * math.pi * (f - 32 - ph) / 128) * min(1, (FRAMES - f) / 90); e.keyframe_insert("rotation_euler", index=0, frame=max(1, f))
P.pot("ACV_pot_tent", *W(.85, -.55, 0)[:2], M, .9, gz(TX, TY)); P.rolled("ACV_roll_tent", *W(.55, .8, 0)[:2], .8, .09, YAW + .2, M["mat"], gz(TX, TY) + .03)
log("tent")

# ---------------------------------------------------------------- thin trees, brush, mist behind the tent
TP = C.tree_protos()
def clear(x, y):
    if math.hypot(x - TX, y - TY) < 3.3 or y < 3.5: return False
    if y < 10.5 and -3.2 < x < 3.2: return False
    f = (x - (TX * y / TY)); return not (y < TY + 1 and abs(f) < .35 + 1.75 * y / TY)      # an open line from us to the tent
P.forest(FIELD, 70, (-13, 15, 5, 22), clear, seed=21, scale=(6.5, 10.0), kinds=(0, 1, 2, 3, 4), TP=TP); P.forest(FIELD, 1500, (-42, 44, 22, 65), clear, seed=22, scale=(7, 12), TP=TP); P.forest(FIELD, 120, (-13, 15, 6, 20), clear, seed=23, scale=(1.2, 2.4), kinds=(5, 5, 1), TP=TP)
for i in range(60):
    y = rng.uniform(5, 20); x = rng.uniform(-8, 10)
    if not clear(x, y): continue
    h = rng.uniform(3, 6); lx = rng.gauss(0, .4); z0 = gz(x, y) - .05; o = K.tube("ACV_stem", [(x + lx * t ** 1.4 + .05 * math.sin(5 * t + i), y + .2 * t, z0 + h * t) for t in np.linspace(0, 1, 8)], rng.uniform(.014, .035), M["pole"], 2)
try: ms.scatter("Dry Grass", 260, area=(-7, 3, 9, 17), seed=8, lod=1, scale=(0.5, 1.0), avoid=[(TX, TY, 2.0)])
except Exception as e: log("grass", e)
log("forest")

# ---------------------------------------------------------------- light: the lantern under the sheet; the night sky's soft light on the camera
C.light("night", key_energy=2.2, key_rot=(50, 0, -38), world_strength=1.1, haze=((0, 24, 4), (90, 40, 10), .012)); Lg.energy = 130; Lg.shadow_soft_size = .03
P.area("ACV_sky_rim", (-1.5, 2.6, 2.6), (CX, CY, CZ), (1.6, 1.0), 26); P.area("ACV_sky_front", (1.4, -.6, 2.3), (CX, CY, CZ), (1.6, 1.2), 9)
P.mist_cards((0, 0, 1.3), (-.1, 13, 1.3), ((16.0, .22, .40, 4.2), (19.5, .36, .55, 6.0), (24.0, .55, .75, 8.0), (30.0, .80, .95, 12.0)))
log("recolour", RC.recolour(subjects=["ACV_cam", "ACV_grey_plastic", "ACV_black_plastic", "ACV_lens", "ACV_lantern"], warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_mist", "ACV_sheet", "ACV_white", "ACV_key", "ACV_sky"]))
RC.green_leaves(.5)      # user, 23 Dec: half green in the trees, "lets use the same tone"
C.camera_move("camA", (-.10, 0, 1.31), (.04, 0, 1.31), (.0, 3, 1.235), (.10, 3, 1.235), 50.0, focus=(CX + .04, CY - .06, CZ + .08), fstop=2.8, frames=FRAMES); bpy.data.cameras["camA"].clip_start = .03
fo = bpy.data.objects["camA_focus"]; fo.keyframe_insert("location", frame=130); fo.location = (TX - .3, TY - 1.0, 1.0); fo.keyframe_insert("location", frame=250)
bpy.context.scene.frame_set(1); K.finish(OUTB, STILL, SMP, FR, 1.0, log)
