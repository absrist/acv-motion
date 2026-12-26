"""The lights of a town through his eyes (PC, 27 Dec 2026): XI S04. "And he can't see properly. / How bad is it? That depends on who you ask. / The officer who'd meet him that October said the left eye saw nothing. The right one was weak."
A dark hilltop, 2 dark trunks close by, far down in the plain a town. Only the focus moves: near bark and big soft discs of light, then sharp, then soft again. The black left half is a layer of the cut.
The camera stands. The discs are cards (a small lamp seen through a wide open lens gives only noise), their size follows the lens: size = f * f / N * (1 / s) for a focus at s metres.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python town4_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "528"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[town]", *a, flush=True); random.seed(4); P.R.seed(4); C.reset(); M = P.materials(); rs = random.Random(4); rn = np.random.default_rng(4); LENS, FST = 70.0, E("FST", "1.6"); CAM = Vector((0, 0, 1.62)); NEAR = E("NEAR", "2.75")
# when the focus goes where: 0 = on the bark, 1 = far away on the town, .x = in between (frames of the shot, 1 s spare at both ends)
KEY = [(1, 0), (int(E("K1", "150")), 0), (int(E("K2", "214")), 1), (int(E("K3", "420")), 1), (int(E("K4", "480")), E("WEAK", ".34")), (FRAMES, E("WEAK", ".34"))]
def foc(f):
    for (a, x), (b, y) in zip(KEY[:-1], KEY[1:]):
        if a <= f <= b: return x + (y - x) * float(SS((f - a) / max(1, b - a)))
    return KEY[-1][1]
D0 = lambda q: (1 - q) / NEAR + q / 4000.0                                                      # 1 / focus distance
disc = lambda q: LENS ** 2 / FST * D0(q) / 1000 / 36 * 1920                                      # the diameter of a far point of light, in pixels of a 1920 picture
# ---------------------------------------------------------------- the hilltop falls away in front of us, the plain is dark
def H(X, Y_): return .05 * Q.fbm(X, Y_, 2, 3, 5) - 230 * SS((Y_ - 4) / 230) - .25 * SS((Y_ - 1.5) / 5) * (Y_ > 0) + 1.2 * Q.fbm(X, Y_, 22, 2, 7) * SS((Y_ - 12) / 20)
_, FL = C.terrain("ACV_forest_floor", -260, 260, -12, 700, (420, 560), H, leaf_floor()); gf = gz_of(FL); C.plane("ACV_plain_ground", -9000, 9000, 380, 16000, -232, solid("ACV_plain_ground", "#1c211f", .95)); TP, LF = woods(.62); T.plant("ACV_wood_near", LF, [(E("TX0", "-.60"), 2.22, 0, 11.0), (E("TX1", ".80"), 2.62, 1, 11.5)], gf, .15, .05, seed=6, feet=False); far_woods(TP, gf, 700, (-150, 150, 60, 520), lambda x, y: abs(x) < 20 + y * .4)
for o in bpy.data.objects:
    if o.name.startswith("ACV_wood_"): o.visible_shadow = False
# ---------------------------------------------------------------- the town: streets with lamps at even steps, houses with weak windows, thinner towards its edge
PT = []; Z = -230.0; TY = E("TOWNY", "1750"); ang = math.radians(13); rot = lambda x, y: (x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang))
def add(x, y, h, kind, e): x, y = rot(x, y); PT.append((x + E("TOWNX", "10"), TY + y, Z + h, kind, e))
for yy, L0, L1 in ((-420, -210, 260), (-235, -330, 350), (-60, -430, 420), (120, -380, 460), (330, -300, 330), (610, -180, 240)):
    [add(x + rs.uniform(-4, 4), yy + .05 * x + rs.uniform(-4, 4), 7, "sod" if rs.random() < .72 else "tube", rs.uniform(.7, 1.25)) for x in np.arange(L0, L1, 52) if rs.random() < .92]
for xx, L0, L1 in ((-250, -330, 420), (-70, -440, 640), (110, -430, 660), (290, -300, 420)): [add(xx + rs.uniform(-4, 4), y + rs.uniform(-4, 4), 7, "sod" if rs.random() < .6 else "tube", rs.uniform(.6, 1.1)) for y in np.arange(L0, L1, 74) if rs.random() < .85]
for _ in range(330):
    a = rs.uniform(0, 6.28); r = abs(rs.gauss(0, .55)); add(470 * r * math.cos(a), 620 * r * math.sin(a), rs.uniform(2, 9), rs.choice(("bulb", "bulb", "win", "tube")), rs.uniform(.12, .50))
[add(x, -520 - 16 * i, 7, "sod", .8) for i, x in enumerate(np.arange(-620, -250, 61))]; [add(x, 260 + 24 * i, 7, "sod", .6) for i, x in enumerate(np.arange(470, 980, 70))]; add(150, 40, 46, "red", .9)      # 2 roads out of town, a mast
log("lamps", len(PT))
# all on 1 shell round the camera: the camera stands, so nothing shifts, and every disc has the same size there
R_ = 60.0; PXM = R_ * 36 / LENS / 1920; COL = {"sod": (1, .55, .20), "tube": (.62, .95, .92), "bulb": (1, .68, .36), "win": (1, .78, .50), "red": (1, .16, .08)}; SMX = {}; UNIT = bmesh.new(); bmesh.ops.create_circle(UNIT, cap_ends=True, segments=48, radius=1); um = bpy.data.meshes.new("ACV_lantern_disc"); UNIT.to_mesh(um)
def disc_mat(kind, e):
    key = (kind, round(e * 6) / 6 or .1)
    if key in SMX: return SMX[key]
    m = bpy.data.materials.new(f"ACV_lantern_{kind}_{key[1]:.2f}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); t = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (*COL[kind], 1); tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeVectorMath"); gr.operation = "LENGTH"; L.new(tc.outputs["Object"], gr.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .80; mr.inputs[2].default_value = 1.0; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(gr.outputs["Value"], mr.inputs[0]); rim = N.new("ShaderNodeMath"); rim.operation = "MULTIPLY_ADD"; rim.inputs[1].default_value = .35; rim.inputs[2].default_value = .72; L.new(gr.outputs["Value"], rim.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(mr.outputs[0], mu.inputs[0]); L.new(rim.outputs[0], mu.inputs[1]); st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; L.new(mu.outputs[0], st.inputs[0]); L.new(st.outputs[0], em_.inputs[1]); L.new(t.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], ou.inputs[0]); m["e"] = key[1]
    for f in range(1, FRAMES + 1):
        if f > 1 and f < FRAMES and foc(f) == foc(f - 1) == foc(f + 1): continue
        d = max(disc(foc(f)), E("CORE", "3.2")); st.inputs[1].default_value = key[1] * (E("GAIN", "3.4") * float(1 - SS((d - 3.2) / 12)) + E("DISC", ".21") * float(SS((d - 3.2) / 12)) * (60 / d) ** .8); st.inputs[1].keyframe_insert("default_value", frame=f)
    SMX[key] = m; return m
act = None; MES = {}; SHELL = bpy.data.objects.new("ACV_shell", None); C.col().objects.link(SHELL); SHELL.location = CAM      # the shell of the cards always lies in the focus of the lens, so the lens adds no blur of its own
for f in range(1, FRAMES + 1):
    if f > 1 and f < FRAMES and foc(f) == foc(f - 1) == foc(f + 1): continue
    SHELL.scale = (min(1 / D0(foc(f)) * 1.01, 95) / R_,) * 3; SHELL.keyframe_insert("scale", frame=f)
for i, (x, y, z, kind, e) in enumerate(PT):
    v = Vector((x, y, z)) - CAM; mt = disc_mat(kind, e)
    if mt.name not in MES: q = um.copy(); q.materials.clear(); q.materials.append(mt); MES[mt.name] = q
    o = bpy.data.objects.new(f"ACV_lantern_far_{i}", MES[mt.name]); C.col().objects.link(o); o.parent = SHELL; o.location = v.normalized() * (R_ + i * .012); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-v).to_track_quat("Z", "Y"); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    if act is None:
        for f in range(1, FRAMES + 1):
            if f > 1 and f < FRAMES and foc(f) == foc(f - 1) == foc(f + 1): continue
            o.scale = (max(disc(foc(f)), E("CORE", "3.2")) / 2 * PXM * (1.06 if disc(foc(f)) > 8 else 1.0),) * 3; o.keyframe_insert("scale", frame=f)
        act = o.animation_data.action; slot = o.animation_data.action_slot if hasattr(o.animation_data, "action_slot") else None
    else:
        o.animation_data_create(); o.animation_data.action = act
        if slot is not None: o.animation_data.action_slot = slot
GLW = {}      # in focus every lamp has a small glow of its own colour
for i, (x, y, z, kind, e) in enumerate(PT):
    key = (kind, round(e * 4) / 4 or .12)
    if key not in GLW:
        h0, hn = halo(f"pt_{kind}_{key[1]:.2f}", (0, 0, 0), E("PGR", "11") / 2 * PXM, 0, COL[kind], 3.2); h0.location = (0, -500, -500); GLW[key] = h0.data
        for f in range(1, FRAMES + 1):
            if f > 1 and f < FRAMES and foc(f) == foc(f - 1) == foc(f + 1): continue
            hn.inputs[1].default_value = E("PG", ".55") * key[1] * float(1 - SS((disc(foc(f)) - 2) / 9)); hn.inputs[1].keyframe_insert("default_value", frame=f)
    v = Vector((x, y, z)) - CAM; o = bpy.data.objects.new(f"ACV_lantern_halo_p{i}", GLW[key]); C.col().objects.link(o); o.parent = SHELL; o.location = v.normalized() * (R_ + 6 + i * .012); o.scale = (E("PGR", "26") / 2 * PXM * (.7 + .5 * e),) * 3; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-v).to_track_quat("Z", "Y"); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
glow_, gn = halo("town", tuple(CAM + (Vector((10, TY + 60, Z + 40)) - CAM).normalized() * (R_ + 6)), 1, E("GLOW", ".060"), (1, .66, .36), 2.2); glow_.scale = (E("GX", "15"), E("GY", "3.4"), 1)      # the town lights up the haze above it
# ---------------------------------------------------------------- light, camera
m = mood("night", low=(.019, .032, .036), top=(.0055, .0100, .0122), soft=.30, sky=E("SKY", ".90"), sun=E("SUN", ".55"), el=34, az=-120, ang=10, a0=E("A0", "40"), a1=E("A1", "3600"), am=.97, mist=.98, exp=E("EXP", "1.10")); pt = E("PITCH", "-5.2"); cam = fly([(0, tuple(CAM), tuple(CAM + Vector((E("PAN", ".02"), 1, math.tan(math.radians(pt)))) * 50), None)], LENS, FST); face(cam); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_object = None
for f in range(1, FRAMES + 1): cd.dof.focus_distance = 1 / D0(foc(f)); cd.dof.keyframe_insert("focus_distance", frame=f)
bpy.context.scene.cycles.transparent_max_bounces = 48; 
m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .4)); done(m, [], ["ACV_lantern"], ["ACV_lantern"], ARGS, log, sat=.12, warm_emit=["ACV_lantern"], leaves=(.12, .8))
