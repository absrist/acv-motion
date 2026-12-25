"""CH05 S18 + S20, the track and the creek near Gopinatham, 10 November 1991, about 5 in the morning (Mac, 25 Dec 2026). 1 scene, 2 cameras:
  SHOT=S18  5 men from behind on a sand track (P. Srinivas pale, 4 villagers grey, no weapons), they go round the bend; the camera follows slowly. 600 frames
  SHOT=S20  the creek, EMPTY: the camera arrives (4 s) and stops. Nothing happens. 600 frames, the water moves
Facts: dark blue sky, no sun, no moon, no hard shadows (sunrise about 6:20). Not in the picture: memorials, fence, paving. Nothing shows a killing. The user said "ok" to the figures here (25 Dec).
  SHOT=S18 FB1_FRAMES=600 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch05_s18-s20_track-creek_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "600")
sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T
from ch03_common import *
import people3d as PP, walk3d as W3, dhoti3d as DH
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[creek]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); SHOT = os.environ.get("SHOT", "S18"); random.seed(18)
C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the land: a sand track in a narrow valley, a bend to the right, then down to the creek
def px(y): y = np.asarray(y, float); return .5 * np.sin(y * .13) + 9.5 * SS((y - 23) / 25) + .35 * np.sin(y * .31 + 1)
PXf = lambda y: float(px(y))
yc = lambda x: 72 + 1.4 * np.sin((np.asarray(x, float) - 9) * .10) + .10 * (np.asarray(x, float) - 9); WL = -.62
def base(X, Y):
    d = X - px(Y); c = np.abs(Y - yc(X)); wide = 1 + 1.1 * np.exp(-(d / 2.6) ** 2)      # the banks are flatter where the track goes through
    hill = np.clip((np.abs(d + 1.5) - 9) / 60, 0, 1) ** 1.15 * 34 * SS((c - 7) / 30); bank = -1.12 * (1 - SS((c - 1.7) / (2.4 * wide)))
    return hill + bank + .16 * Q.fbm(X, Y, 7, 3, 4) * SS((np.abs(d) - 1.2) / 2.5) + 1.3 * Q.fbm(X, Y, 24, 2, 6) * SS((np.abs(d) - 8) / 12) * SS((c - 6) / 10)
def track(X, Y): d = X - px(Y); return base(X, Y) + .03 * Q.fbm(X, Y, 1.6, 3, 9) - .045 * (np.exp(-((d - .62) / .22) ** 2) + np.exp(-((d + .62) / .22) ** 2)) + .035 * np.exp(-(d / .30) ** 2) - .16 * SS((np.abs(d) - 2.3) / .8)
def slope(X, Y): d = np.abs(X - px(Y)); c = np.abs(Y - yc(X)); edge = 1.55 + .30 * np.sin(Y * .9) * np.cos(Y * .37 + 1) + .12 * np.sin(Y * 3.1 + X); return base(X, Y) - .07 * (1 - SS((d - 2.0) / .7)) + .02 * Q.fbm(X, Y, 1.1, 3, 12)
sand = photo_grey("ACV_track_sand", "gravelly_sand", "#625d51", "#9d9581", (.8, .95), .30, nstr=.5); soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", os.environ.get("SOIL0", "#45453a"), os.environ.get("SOIL1", "#6f6a58"), (.92, 1), E("SOILS", ".30"), nstr=E("SOILN", ".40"))      # calm: hard little leaves shimmer when the camera moves
near, FN = C.terrain("ACV_track", -5, 16, -6, 92, (210, 980), track, sand); land, FL = C.terrain("ACV_slope", -95, 110, -25, 210, (820, 940), slope, soil)
# the sand melts into the forest floor at its edges, and the 2 wheel tracks are paler
v_ = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3).astype(float); d_ = v_[:, 0] - px(v_[:, 1]); w_ = 1.35 + .16 * Q.fbm(v_[:, 0], v_[:, 1], 2.6, 2, 21) + .55 * SS(1 - np.abs(v_[:, 1] - yc(v_[:, 0])) / 7)
for n_, a_ in (("edge", 1 - SS((np.abs(d_) - w_) / .75 + .5)), ("rut", np.exp(-((np.abs(d_) - .62) / .24) ** 2))): near.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", a_.astype(np.float32))
N, L = sand.node_tree.nodes, sand.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); src = B.inputs["Base Color"].links[0].from_socket; at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "rut"; mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .66; mr.inputs[4].default_value = 1.18; L.new(at_.outputs["Fac"], mr.inputs[0]); cc = N.new("ShaderNodeCombineColor"); [L.new(mr.outputs[0], cc.inputs[i]) for i in range(3)]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(src, mx.inputs[6]); L.new(cc.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5; ns.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.7; ad.inputs[2].default_value = -.85; L.new(ns.outputs[0], ad.inputs[0]); a2 = N.new("ShaderNodeMath"); a2.operation = "ADD"; L.new(at_.outputs["Fac"], a2.inputs[0]); L.new(ad.outputs[0], a2.inputs[1]); m3 = N.new("ShaderNodeMapRange"); m3.interpolation_type = "SMOOTHSTEP"; m3.inputs[1].default_value = .30; m3.inputs[2].default_value = .70; L.new(a2.outputs[0], m3.inputs[0]); ms_ = N.new("ShaderNodeMixShader"); L.new(m3.outputs[0], ms_.inputs[0]); L.new(tr.outputs[0], ms_.inputs[1]); L.new(B.outputs[0], ms_.inputs[2]); L.new(ms_.outputs[0], out.inputs["Surface"])
gz = lambda x, y: max(float(C.ground_z(FN, np.array([x]), np.array([y]))[0]) if -4.9 < x < 15.9 and -5.9 < y < 91.9 else -9, float(C.ground_z(FL, np.array([x]), np.array([y]))[0]))
def soft(x, y): return float(np.mean([gz(x + a, y + b) for a in (-.05, .05) for b in (-.12, -.04, .04, .12)]))
# the creek's bed is stones and sand, wet at the edge
wat = bpy.data.materials.new("ACV_creek_water"); wat.use_nodes = True; N, L = wat.node_tree.nodes, wat.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.034, .030, .022, 1); B.inputs["Roughness"].default_value = .07; B.inputs["IOR"].default_value = 1.33
tc = N.new("ShaderNodeTexCoord"); hs = []
for sc_, sp, amt, st in ((1.1, .28, 1.0, (.55, 1.5, 1)), (3.6, .45, .35, (.6, 1.4, 1))):      # slow water: long ripples across the flow, they drift from left to right
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = st; L.new(tc.outputs["Object"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 2; L.new(mp.outputs[0], nz.inputs["Vector"])
    for fr, t in ((1, 0), (FRAMES + 2, (FRAMES + 1) / 24)):
        mp.inputs["Location"].default_value = (-sp * t * st[0], 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=fr); nz.inputs["W"].default_value = .22 * t; nz.inputs["W"].keyframe_insert("default_value", frame=fr)
    ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = amt; L.new(nz.outputs["Fac"], ml.inputs[0]); hs.append(ml)
for c in W3.curves(wat.node_tree.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
ad = N.new("ShaderNodeMath"); L.new(hs[0].outputs[0], ad.inputs[0]); L.new(hs[1].outputs[0], ad.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .95; bp.inputs["Distance"].default_value = .035; L.new(ad.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
C.plane("ACV_creek_water", -95, 110, 55, 92, WL, wat); log("land")
# ---------------------------------------------------------------- round stones: a few big ones, more small ones, half sunk
stone = photo_grey("ACV_creek_stone", "concrete_wall_006", "#4b4d49", "#8f8f86", (.6, .9), .9, nstr=.8); STN = []
for k in range(6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); r = np.random.default_rng(50 + k); dirs = r.normal(size=(7, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; am = r.uniform(-.16, .16, 7)
    cut = r.normal(size=(9, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; cd_ = r.uniform(.74, .93, 9)
    for v in bm.verts:      # a round stone with a few worn flat sides
        n_ = np.array(v.co) * (1 + float((am * np.clip(dirs @ np.array(v.co), 0, 1) ** 2).sum()))
        for c_, q_ in zip(cut, cd_): n_ = n_ - c_ * max(0.0, float(c_ @ n_) - q_) * .92
        v.co = Vector(n_); v.co.z *= .66
    me = bpy.data.meshes.new(f"ACV_stone_{k}"); bm.to_mesh(me); bm.free(); me.materials.append(stone); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); STN.append(me)
rs = random.Random(5)
def put_stone(x, y, s, sink=.30): o = bpy.data.objects.new(f"ACV_stone_{len(bpy.data.objects)}", STN[rs.randrange(6)]); C.col().objects.link(o); o.location = (x, y, gz(x, y) + s * (.62 - 2 * .62 * sink)); o.rotation_euler = (rs.uniform(-.12, .12), rs.uniform(-.12, .12), rs.uniform(0, 6.28)); o.scale = (s * rs.uniform(.9, 1.25), s, s * rs.uniform(.85, 1.1))
for dx, dy, s in ((-4.4, 2.6, 1.0), (-5.9, 2.0, .60), (-3.0, 1.9, .48), (-2.5, -2.5, .40), (-3.6, -2.9, .66), (-5.2, -2.6, .95), (-6.6, -3.2, .50), (3.9, 2.8, .80), (5.6, 3.1, 1.25), (2.7, 2.1, .44), (7.4, 2.5, .60), (4.6, -2.9, 1.05), (3.1, -2.6, .42), (6.3, -2.3, .62), (-8.8, .6, .60), (-1.7, .9, .30), (2.4, .2, .26), (-3.4, .3, .34), (9.8, -2.4, .8), (-11.5, 2.9, .9)): x = 9 + dx; put_stone(x, float(yc(x)) + dy, s)
for i in range(130):
    x = 9 + rs.uniform(-22, 22); sd = rs.choice((-1, 1)); y = float(yc(x)) + sd * rs.gauss(2.9, .8)
    if abs(x - PXf(y)) > 1.5: put_stone(x, y, rs.uniform(.07, .24), .34)
for i in range(46):
    y = rs.uniform(2, 62); sd = rs.choice((-1, 1)); put_stone(PXf(y) + sd * rs.uniform(1.7, 3.4), y, rs.uniform(.06, .20) * (2.1 if i % 9 == 0 else 1), .36)
# ---------------------------------------------------------------- thorn trees: slim bare ones and some with leaves, low bushes. The inside of the bend is closed: there the men go out of sight
TP = C.tree_protos(); LF = T.tidy(TP); bark = FB.photo_mat("ACV_bare_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (.5, .5, 1), rough=(.7, .95), bump=(.7, .006), coat=(0, .3), gain=1.0); [o.data.materials.__setitem__(0, bark) for o in LF]; BR = T.bare(bark)
at = lambda L_: [(PXf(y) + d, y, k, s) for y, d, k, s in L_]
T.plant("ACV_wood_bare", BR, at(((9, -4.6, 0, 6.2), (15, 4.9, 4, 5.6), (22, -4.2, 2, 6.6), (30, 4.4, 1, 6.0), (36, -4.8, 5, 6.4), (43, 3.9, 0, 6.2), (52, -4.4, 3, 6.0), (57, 4.8, 2, 6.6), (64, -6.2, 4, 6.4), (66, 7.6, 5, 6.8), (80, -5.0, 1, 6.6), (82, 4.8, 3, 6.2), (90, -4.6, 0, 7.0), (26, -7.8, 3, 7.0), (12, 8.6, 5, 6.8), (-2, -4.6, 3, 6.0))), gz, .15, .22, seed=4)
T.plant("ACV_wood_leafy", LF, at(((12, -8.5, 0, 6.6), (19, 7.8, 1, 6.4), (27, 6.6, 2, 5.8), (33, 5.0, 0, 5.6), (37, 6.4, 1, 6.2), (32, -8.4, 2, 6.8), (41, -7.6, 0, 6.6), (47, 6.8, 2, 6.4), (54, 8.0, 0, 6.4), (58, -8.0, 1, 6.8), (65.5, -9.6, 2, 6.8), (67, 11.5, 0, 7.2), (79, -8.6, 0, 7.0), (81, 8.8, 1, 7.0), (88, 6.4, 2, 7.2), (95, -7.0, 1, 7.4), (97, 6.0, 0, 7.2))), gz, .15, .10, seed=8)
T.plant("ACV_wood_bush", LF, [(PXf(y) + d, y, 5, s) for y, d, s in ((6, 3.6, 1.0), (13, -3.4, 1.3), (14.5, -4.4, 1.7), (20, 3.6, 1.4), (24.5, 3.3, 1.5), (27.5, 2.8, 2.0), (30, 2.7, 2.5), (32.5, 2.7, 2.4), (35, 2.9, 2.5), (31, 4.6, 2.6), (28, -3.9, 1.4), (39, 3.6, 1.8), (44, -3.6, 1.7), (50, 3.6, 1.6), (56, -3.9, 1.6), (60.5, -5.6, 1.7), (61, 5.8, 1.8), (78, -4.0, 1.7), (78.5, 4.2, 1.9), (84, -3.6, 1.6), (86, 3.8, 1.8))], gz, .20, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); up = []
while len(up) < 620:
    x, y = rn.uniform(-75, 90), rn.uniform(4, 175); d = abs(x - PXf(y)); c = abs(y - float(yc(x)))
    if d > 11 and c > 8 or y > 104 and d > 4: up.append((x, y, gz(x, y) - .25, int(rn.choice((0, 1, 2, 3, 5, 5))), rn.uniform(5.0, 8.0))); up[-1] = up[-1][:4] + ((rn.uniform(1.4, 2.4),) if up[-1][3] == 5 else (up[-1][4],))
Q.put("ACV_wood_far", TP, up, 6); log("trees", len(up))
# ---------------------------------------------------------------- the people (only in S18)
where = {}
if SHOT == "S18":
    col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); SPD = E("WALK_SPEED", ".95")
    for i, (n, y, dx, kind, h, mir, lk) in enumerate((("srinivas", 15.6, .06, "man-trousers", 1.73, 0, "pale"), ("man_a", 20.4, .30, "man-dhoti", 1.66, 0, "guard"), ("man_b", 21.6, -.40, "man-lungi", 1.70, 1, "guard"), ("man_c", 17.6, .82, "man-lungi", 1.64, 0, "guard"), ("man_d", 17.9, -.78, "man-dhoti", 1.69, 1, "guard"))):
        f = PP.person("ACV_fig_" + n, kind, h, bool(mir), col); x = PXf(y) + dx; f.location = (x, y, gz(x, y) - .012); PP.look(f, lk); where[n] = (x, y, f.location.z + h); (DH.walk(f, frames=(1, FRAMES + 2), phase=(.17 + i * .39) % 1, speed=SPD, ground=soft, path=PXf, sink={"man_a": -.016, "man_b": -.010, "man_c": -.003, "man_d": .001}[n]) if kind in DH.KINDS else W3.walk(f, frames=(1, FRAMES + 2), phase=(.17 + i * .39) % 1, speed=SPD, ground=soft, path=PXf, cycle=27 + (i * 5 % 4) * .7))
    q = P.point("ACV_light_srinivas", (where["srinivas"][0] - .9, where["srinivas"][1] - 2.6, 2.7), E("SRI", "75"), .8); q.data.color = (.92, .98, 1.0); q.visible_camera = False; q.visible_glossy = False; r = bpy.data.collections.new("LL_srinivas"); [r.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_fig_srinivas_")]; q.light_linking.receiver_collection = r
    act = {c.array_index: c for c in W3.curves(bpy.data.objects["ACV_fig_srinivas"].animation_data.action) if c.data_path == "location"}; p0 = q.location.copy()
    for fr in range(1, FRAMES + 3, 6): q.location = p0 + Vector((act[0].evaluate(fr) - act[0].evaluate(1), act[1].evaluate(fr) - act[1].evaluate(1), 0)); q.keyframe_insert("location", frame=fr)
    for m in bpy.data.materials:
        if m.name.startswith("PPL_guard"):
            b_ = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); so = b_.inputs["Base Color"].links[0].from_socket; mu = m.node_tree.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (.42, .44, .46, 1); m.node_tree.links.new(so, mu.inputs[6]); m.node_tree.links.new(mu.outputs[2], b_.inputs["Base Color"])
    log("5 men walk", SPD, "m/s, to y", round(15.6 + SPD * FRAMES / 24, 1))
# ---------------------------------------------------------------- before dawn: a dark blue sky, a little lighter low down; soft light from behind us (the east), stars
LOW, TOP = (.080, .112, .116), (.017, .029, .032)      # PC, 25 Dec: the film's teal-green night, only a hint of blue
SK = E("SKY", ".80"); Q.sky(TOP, LOW, SK, .60); s = Q.sun(E("SUN", "1.05"), 24, 200, 35, (.80, .95, .95)); s.visible_glossy = False
star = emit("ACV_star", "#dfeaff", 1.6); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); sm = bpy.data.meshes.new("ACV_star"); bm.to_mesh(sm); bm.free(); sm.materials.append(star)
for i in range(90):
    a, e = math.radians(rs.uniform(-60, 60)), math.radians(rs.uniform(7, 24)); o = bpy.data.objects.new(f"ACV_star_{i}", sm); C.col().objects.link(o); o.location = (900 * math.sin(a) * math.cos(e), 900 * math.cos(a) * math.cos(e), 900 * math.sin(e)); o.scale = (rs.choice((.32, .4, .5, .75)),) * 3; o.visible_shadow = False
log("recolour", RC.recolour(subjects=[], warm=[], sat=.14, support_dim=.95, keep=["ACV_creek_water", "ACV_star", "ACV_sun", "PPL_", "ACV_light"])); P.grey_leaves(.2, .95); Q.green(.5)
MIST = tuple(v * E("MIST", "1.02") for v in LOW); Q.air([m for m in bpy.data.materials if m.name not in ("ACV_star", "ACV_creek_water")], E("A0", "12"), E("A1", "85"), .93, MIST, SK); Q.air([wat], 18, 110, .7, MIST, SK)
# ---------------------------------------------------------------- cameras
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 32 if SHOT == "S18" else 28); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; cam.data.dof.use_dof = False; sc.frame_start, sc.frame_end = 1, FRAMES; qp = None
for fr in range(1, FRAMES + 3):
    t = (fr - 1) / 24
    if SHOT == "S18": y = E("CAM_SPEED", ".60") * t; u = (fr - 1) / (FRAMES - 1); ca = Vector((PXf(y) * .6 - .35, y, 2.35)); la = Vector((PXf(y) * .4 + .3 + 2.6 * float(SS(u)), y + 19, 1.10))
    else: u = min(1.0, t / 5.0); go = 3.2 * (u - .5 * u * u) * 2 * .5; y = 57.6 + go; ca = Vector((PXf(y) - .25, y, 2.45)); la = Vector((9.3, y + 13, -.15))      # walking, slower and slower, then it stands still for good
    qt = (la - ca).to_track_quat("-Z", "Y"); qt = qt if qp is None or qt.dot(qp) > 0 else -qt; qp = qt; cam.location = ca; cam.rotation_quaternion = qt; cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_quaternion", frame=fr)
if SHOT == "S20":      # the trees behind us don't throw their shade on the near bank and its stones
    for o in bpy.data.objects:
        if o.name.startswith(("ACV_wood_bare_", "ACV_wood_leafy_", "ACV_foot_ACV_wood")) and o.matrix_world.translation.y < 63: o.visible_shadow = False
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", "1.25"), log)
