"""The river at the end of the day, `1989` (PC, 27 Dec 2026): X S04, and the stills S07 and S09. "A girl's fetching water from the river." 3 flat stones, 1 brass pot, the low sun on the water. Nobody.
SHOT RIVER: just over the water, from stone to stone, and the pot comes up against the light. SHOT RIVERDUSK: the same place in late dusk, the pot is gone (4K still; CLOSE=1 = closer, S09).
  SHOT=RIVER FB1_RES=1920x1080 blender -b --factory-startup -y --python river_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "RIVER"); DUSK = SHOT.startswith("RIVERDUSK"); os.environ.setdefault("FB1_FRAMES", "384"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[river]", *a, flush=True); random.seed(89); P.R.seed(89); C.reset(); M = P.materials(); rs = random.Random(89); WL = 0.0
# the river comes from far ahead, about 11 m wide here, wider behind; we are near the left bank
cl = lambda y: 2.6 + 2.2 * np.sin(np.asarray(y, float) * .030 + .2) + .060 * np.asarray(y, float); wd_ = lambda y: 5.6 + .7 * np.sin(np.asarray(y, float) * .11) + .035 * np.clip(np.asarray(y, float), 0, 200)
def H(X, Y_): d = np.abs(X - cl(Y_)) - wd_(Y_) + .55 * Q.fbm(X, Y_, 4.5, 3, 5) - .25; return -.55 + .62 * SS((d + 1.7) / 2.2) + .75 * SS((d - .7) / 4.5) + 5.5 * SS((d - 9) / 40) + .05 * Q.fbm(X, Y_, .9, 3, 9) * SS((d + 1) / 1) + .8 * Q.fbm(X, Y_, 18, 2, 6) * SS((d - 4) / 9)
sand = Q.photo_grey("ACV_river_sand", "gravelly_sand", "#544e42", "#968c78", (.62, .95), .5, nstr=.7); o, FN = C.terrain("ACV_river_bank", -9, 24, -8, 40, (560, 800), H, sand); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); z = v.reshape(-1, 3)[:, 2]; o.data.attributes.new("damp", "FLOAT", "POINT").data.foreach_set("value", (1 - SS((z - WL - .01) / .10)).astype(np.float32)); damp(sand); _, FL = C.terrain("ACV_forest_floor", -140, 160, -40, 330, (640, 760), lambda X, Y_: H(X, Y_) - .03 - .10 * SS((X + 9) / 1) * SS((24 - X) / 1) * SS((Y_ + 8) / 1) * SS((40 - Y_) / 1), leaf_floor(dark="#3a3b31", light="#6f6a55")); gn, gfa = gz_of(FN), gz_of(FL); gz = lambda x, y: gn(x, y) if -8.8 < x < 23.8 and -7.8 < y < 39.8 else gfa(x, y); log("land")
# ---------------------------------------------------------------- the water: calm, small waves that run towards us
wat = bpy.data.materials.new("ACV_stream_water"); wat.use_nodes = True; N, L = wat.node_tree.nodes, wat.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.012, .020, .019, 1); B.inputs["Roughness"].default_value = E("WROUGH", ".055"); B.inputs["IOR"].default_value = 1.33; tc = N.new("ShaderNodeTexCoord"); hs = []
for sc_, sp, amt, st in ((.55, .30, 1.0, (.55, 1.25, 1)), (2.1, .42, .34, (.6, 1.3, 1)), (6.5, .5, .085, (.7, 1.2, 1))):
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = st; L.new(tc.outputs["Object"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 2; L.new(mp.outputs[0], nz.inputs["Vector"])
    for fr, t in ((1, 0), (FRAMES + 2, (FRAMES + 1) / 24)): mp.inputs["Location"].default_value = (0, sp * t * st[1], 0); mp.inputs["Location"].keyframe_insert("default_value", frame=fr); nz.inputs["W"].default_value = .22 * t; nz.inputs["W"].keyframe_insert("default_value", frame=fr)
    ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = amt; L.new(nz.outputs["Fac"], ml.inputs[0]); hs.append(ml)
for c in W3.curves(wat.node_tree.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
s1 = N.new("ShaderNodeMath"); L.new(hs[0].outputs[0], s1.inputs[0]); L.new(hs[1].outputs[0], s1.inputs[1]); s2 = N.new("ShaderNodeMath"); L.new(s1.outputs[0], s2.inputs[0]); L.new(hs[2].outputs[0], s2.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = E("WAVE", ".055"); L.new(s2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); C.plane("ACV_stream_water", -140, 160, -12, 330, WL, wat)
# ---------------------------------------------------------------- the 3 flat stones, the small ones round them, and the pot
stone = Q.photo_grey("ACV_step_stone", "concrete_wall_006", "#46483f", "#96948a", (.50, .85), .8, nstr=.9); cp = Camp(gz, M); wet_ = Y.dusty(solid("ACV_step_wet", "#2a2c29", .3), dust="#2a2c29", low=0, top=0)
ST = [(1.18, 1.9, .52, .40, .105, 3), (.66, 4.1, .50, .42, .115, 8), (.94, 6.15, .60, .48, .135, 14)]
for i, (x, y, rx, ry, top, sd) in enumerate(ST): flat_stone(f"ACV_step_{i}", x, y, rx, ry, top, sd, stone)
for i in range(130):
    y = rs.uniform(-1, 26); sd = rs.choice((-1, -1, 1)); x = float(cl(y)) + sd * (float(wd_(y)) + rs.gauss(-.35, .55)); r = rs.uniform(.04, .15) * (2.0 if i % 9 == 0 else 1)
    if x > -8 and x < 23: cp.round_stone(f"ACV_bank_stone_{i}", x, y, gz(x, y) + r * .25, r, 300 + i, flat=.6, mat=stone)
for x, y, r in ((-.55, 5.6, .16), (2.2, 5.1, .13), (2.55, 7.6, .22), (-.4, 7.9, .20), (1.75, 8.6, .15), (3.6, 9.8, .26)): cp.round_stone("ACV_river_stone", x, y, -.01, r, int(100 * r + 10 * y), flat=.55, mat=stone)
PX, PY, PZ = ST[2][0] - .05, ST[2][1] - .02, ST[2][4] + .012
if not DUSK:
    br = solid("ACV_sub_brass", "#c99f58", .30, 1.0); po = K.lathe("ACV_sub_pot", [(0, .0), (.075, .0), (.10, .012), (.145, .065), (.158, .125), (.142, .180), (.100, .214), (.078, .232), (.074, .250), (.096, .268), (.112, .276), (.110, .280), (.092, .272), (.068, .250), (.070, .230), (.092, .208), (.134, .178)], br, 96); s_ = po.modifiers.new("s", "SUBSURF"); s_.levels = s_.render_levels = 2; po.location = (PX, PY, PZ); po.rotation_euler = (math.radians(1.5), 0, 0); K.lamp("ACV_lantern_fill", "SPOT", (PX - 1.7, PY - 2.6, PZ + 1.1), E("FILL", "26"), (1.0, .74, .46), target=(PX, PY, PZ + .14), spot_size=math.radians(9.5), spot_blend=.9, shadow_soft_size=.5)
# ---------------------------------------------------------------- the banks: grass, bushes, woods in the mist
GP = tuft_protos(("#6b704c", "#9a9062"), 1, (.14, .50)); xy = []
for _ in range(26000):
    y = rs.uniform(-4, 60); sd = rs.choice((-1, 1)); d = abs(rs.gauss(0, 3.2)); x = float(cl(y)) + sd * (float(wd_(y)) + 1.0 + d)
    if rs.random() < .3 + .7 * float(Q.fbm(x, y, 2.2, 2, 8)): xy.append((x, y))
tufts("ACV_grass", GP, xy, gz, 12, (.6, 1.5)); TP, LF = woods(.56); side = lambda y, s, d: (float(cl(y)) + s * (float(wd_(y)) + d), y); T.plant("ACV_wood_ring", LF, [(*side(y, s, d), k, h) for y, s, d, k, h in ((11, -1, 4.2, 0, 11), (15, -1, 5.6, 1, 11.5), (19, -1, 4.0, 2, 11), (24, -1, 5.0, 0, 12), (30, -1, 4.4, 1, 12), (16, 1, 6.0, 0, 11), (22, 1, 4.6, 2, 12), (28, 1, 5.4, 1, 12), (36, 1, 4.2, 0, 12), (38, -1, 4.6, 2, 12))], gz, .15, .09, seed=8); T.plant("ACV_wood_bush", LF, [(*side(y, s, d), 5, h) for y, s, d, h in ((8, -1, 3.0, 1.3), (12.5, -1, 2.6, 1.6), (17, -1, 2.8, 1.5), (21, -1, 2.6, 1.8), (27, -1, 3.0, 1.9), (13, 1, 3.6, 1.4), (19, 1, 3.0, 1.7), (25, 1, 3.0, 1.8), (33, 1, 3.0, 2.0), (34, -1, 3.0, 2.0))], gz, .18, .05, .85, seed=3, feet=False); far_woods(TP, gfa, 900, (-130, 150, 26, 320), lambda x, y: abs(x - float(cl(y))) > float(wd_(y)) + 7 + .03 * y, big=(9, 14), small=(1.8, 3.2))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_", "ACV_foot_ACV_wood")): o.visible_shadow = False
# ---------------------------------------------------------------- light: the low sun straight ahead over the water, or the last sky
AZ, EL = E("AZ", "7"), E("EL", "7.5")
if DUSK: m = mood("dawn", low=(.235, .245, .235), top=(.052, .085, .098), soft=.30, sky=E("SKY", ".62"), sun=E("SUN", ".45"), el=58, az=200, ang=70, a0=16, a1=150, am=.90, mist=.80, exp=E("EXP", ".95"))
else:
    m = mood("dawn", low=(.86, .60, .36), top=(.15, .205, .215), soft=E("SOFT", ".34"), sky=E("SKY", ".60"), sun=E("KEY", ".45"), el=58, az=200, ang=70, a0=16, a1=170, am=.90, mist=.62, exp=E("EXP", ".62")); hs_ = Q.sun(E("SUN", "3.2"), EL, AZ, 1.6, (1.0, .66, .34)); hs_.name = "ACV_sun_low"; a, e_ = math.radians(AZ), math.radians(EL); D = 300; S_ = Vector((math.sin(a) * math.cos(e_), math.cos(a) * math.cos(e_), math.sin(e_))) * D; bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1); o = FB.new_obj("ACV_star_sun", bm, [emit("ACV_star_sun", "#ffcf8e", E("DISC", "5"))]); o.location = S_; o.scale = (3.4,) * 3; o["halo"] = 1; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; hl, _ = halo("sun", tuple(S_ * .98), 62, E("HALO", ".55"), (1, .66, .36), 2.6); hl.visible_glossy = False
CL = os.environ.get("CLOSE") == "1"
if DUSK: cam = fly([(0, (.10, 2.3 if not CL else 3.7, .42 if not CL else .36), (.95, 8.0, .30), (PX, PY, PZ + .05))], 35 if not CL else 50, 5.6)
else: cam = fly([(0, (.02, -1.5, .27), (.55, 5.5, .20), (1.10, 1.9, .10)), (.35, (.08, -.25, .235), (.62, 6.0, .20), (.70, 4.1, .12)), (.7, (.16, 1.1, .235), (.76, 6.8, .25), (PX, PY, PZ + .10)), (1, (.24, 2.35, .26), (.84, 7.2, .33), (PX, PY, PZ + .12))], 32, 4.0, r=.20)
face(cam); m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .55)); done(m, ["ACV_sub"], ["ACV_sun_low", "ACV_lantern"], ["ACV_star", "ACV_lantern", "ACV_stream"], ARGS, log, sat=.18, ssat=.8, green=.35, warm_emit=["ACV_star_sun", "ACV_lantern_halo"], leaves=(.25, .9))
