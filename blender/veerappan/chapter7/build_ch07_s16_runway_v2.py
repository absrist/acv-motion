"""CH07 S16, the big airport (HAL, Bengaluru), 16 November 2000: the wide empty runway, he kneels and bows to the ground (Mac, 25 Dec 2026). The kneeling model is the PC's (elder-kneeling). HIM=0 leaves him out. v1 = the empty runway, camera further away.
Real things (Google Maps, seen 25 Dec): the runway is 61 m wide from white line to white line and runs almost east-west; centre dashes 33 m with 33 m gaps; dark tyre streaks near the middle; flat brown-green grass on both sides.
Facts: he came by helicopter, about 11 to noon. So the sun is high and the light white, as in the script. No helicopter in the picture (its type isn't known to us).
  FB1_FRAMES=384 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s16_runway_v2.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T
from ch03_common import *
import people3d as PP
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[runway]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(16); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# x = along the runway, y = across. White line to white line: y 0 to 61
asp = photo_grey("ACV_runway_asphalt", "asphalt_02", "#2b2d2d", "#6b6c69", (.55, .85), .22, nstr=.8); N, L = asp.node_tree.nodes, asp.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket
g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0])
def math_(op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def noise(scale, sq, lo, hi, a, b):
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sq; L.new(g.outputs["Position"], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5; L.new(mp.outputs[0], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = lo, hi, a, b; L.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
rub = math_("MULTIPLY", math_("EXPONENT", math_("MULTIPLY", math_("POWER", math_("DIVIDE", math_("ABSOLUTE", math_("SUBTRACT", sp.outputs[1], 30.5)), 7.0), 2.0), -1.0)), noise(1.0, (.02, .9, 1), .35, .65, .25, 1.0))      # rubber: long dark streaks along the middle
dk = math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", rub, .55)), noise(.10, (1, 1, 1), .35, .65, .80, 1.12)); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; cc = N.new("ShaderNodeCombineColor"); [L.new(dk, cc.inputs[i]) for i in range(3)]; L.new(src, mx.inputs[6]); L.new(cc.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
C.plane("ACV_runway", -600, 1500, -5.6, 66.6, 0, asp, 420, 14)
white = photo_grey("ACV_runway_paint", "asphalt_02", "#a5a49c", "#e8e6dc", (.5, .8), .22, nstr=.6)
box_ = lambda n, x0, x1, y0, y1: C.plane("ACV_paint_" + n, x0, x1, y0, y1, .004, white, max(1, int((x1 - x0) / 5)), 1)
box_("near", -600, 1500, -.45, .45); box_("far", -600, 1500, 60.55, 61.45)
for i in range(-9, 23): box_(f"dash{i}", i * 66 - 12, i * 66 + 21, 30.05, 30.95)
# the grass: dry and low, 1 calm surface with long soft waves, a few clumps only at the runway's edge
soil = photo_grey("ACV_field", "ms_dried_leaves_sticks", "#4a4430", "#978a62", (.9, 1), .34, nstr=.8)
def Hf(X, Y): d = np.maximum(-4.0 - Y, Y - 65.0) + .22 * np.sin(X * 1.3 + 2 * np.sin(X * .37)) + .10 * np.sin(X * 5.1); return -.035 + .10 * SS(d / .8 + .4) + .22 * Q.fbm(X, Y, 38, 3, 4) * SS(d / 14) + .03 * Q.fbm(X, Y, 3, 2, 7) * SS(d / 1.5) - .6 * (1 - SS((d + 1.2) / 1.2))
C.terrain("ACV_field_near", -90, 160, -40, -2.8, (1300, 420), Hf, soil); C.terrain("ACV_field_far", -600, 1500, 64.2, 900, (520, 420), Hf, soil); C.terrain("ACV_field_side", -600, 1500, -300, -39.9, (300, 60), Hf, soil)
gz = lambda x, y: float(Hf(np.array([x]), np.array([y]))[0])
blade = bpy.data.materials.new("ACV_grass_dry"); blade.use_nodes = True; b = blade.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.46, .38, .20, 1); b.inputs["Subsurface Weight"].default_value = 0; b.inputs["Transmission Weight"].default_value = 0; b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .1; TUFT = []
for k in range(5):      # low-poly tufts: 16 broad bent blades each; 2 shapes of the same tuft, the wind goes between them
    r = random.Random(70 + k); V, V2, F = [], [], []
    for i in range(16):
        a, l, w, out = r.uniform(0, 6.283), r.uniform(.20, .46), r.uniform(.009, .017), r.uniform(.08, .30); bx, by = r.gauss(0, .07), r.gauss(0, .07); ca, sa = math.cos(a), math.sin(a); n0 = len(V)
        for t, ww in ((0, 1), (.4, .95), (.75, .6), (1, .06)):
            for s_ in (-1, 1): x, y, z = bx + ca * out * t * t - sa * w * ww * s_, by + sa * out * t * t + ca * w * ww * s_, l * t * (1 - .15 * t); V.append((x, y, z)); V2.append((x + .15 * t * t, y + .02 * t * t, z - .04 * t * t))
        F += [(n0 + j * 2, n0 + j * 2 + 1, n0 + j * 2 + 3, n0 + j * 2 + 2) for j in range(3)]
    TUFT.append((V, V2, F))
def meadow(name, pts):
    """1 mesh for a strip of tufts; the wind runs over it as slow waves (4 shape keys, a quarter wave apart)"""
    V, D, F, ph = [], [], [], []
    for x, y, s, a, k in pts:
        v, v2, f = TUFT[k]; n0 = len(V); ca, sa = math.cos(a) * s, math.sin(a) * s; z = gz(x, y) - .02
        for (px_, py_, pz_), (qx, qy, qz) in zip(v, v2): V.append((x + px_ * ca - py_ * sa, y + px_ * sa + py_ * ca, z + pz_ * s)); D.append(((qx - px_) * s, (qy - py_) * s, (qz - pz_) * s)); ph.append(x * .42 + y * .17 + .5 * math.sin(x * .13 + y * .3))
        F += [tuple(n0 + i for i in q) for q in f]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(blade); o = bpy.data.objects.new(name, me); C.col().objects.link(o); V, D, ph = np.array(V), np.array(D), np.array(ph); o.shape_key_add(name="Basis")
    for nm, fn, sh in (("sin", np.sin, 0.0), ("cos", np.cos, 1.5708)):
        k = o.shape_key_add(name=nm); k.data.foreach_set("co", (V + D * fn(ph)[:, None]).ravel()); k.slider_min = -1.5
        for fr in range(1, FRAMES + 3, 3): t = (fr - 1) / 24; gust = .55 + .30 * math.sin(t * .55 + .6); k.value = gust * (math.cos(1.9 * t) if nm == "sin" else -math.sin(1.9 * t)); k.keyframe_insert("value", frame=fr)
    return o
rg = random.Random(3); pts = []
for i in range(9000):      # thick at the front, thin and low where it creeps over the edge of the asphalt
    x, y = rg.uniform(-22, 46), rg.uniform(-10.5, -3.2); n_ = .5 + .5 * math.sin(x * .7 + y) * math.cos(x * .23 + 1 + y * .5); s_ = rg.uniform(.55, 1.1) * min(1, .42 + .25 * max(0, -3.4 - y))
    if rg.random() < (.25 + .75 * n_) * min(1, .10 + .55 * max(0, -3.2 - y)): pts.append((x, y, s_, rg.uniform(0, 6.28), rg.randrange(5)))
meadow("ACV_meadow_near", pts); log("tufts", len(pts))
# far side: low bushes and trees in the mist, the edge of the field
TP = C.tree_protos(); LF = T.tidy(TP); rn = np.random.default_rng(8); far = []
for i in range(330): x, y = rn.uniform(-420, 900), 330 + abs(rn.normal(0, 70)); far.append((x, y, gz(x, y) - .4, int(rn.choice((0, 1, 2, 3))), rn.uniform(8, 13)))
for i in range(40): x, y = rn.uniform(-200, 420), rn.uniform(95, 300); far.append((x, y, gz(x, y) - .1, 5, rn.uniform(1.0, 2.2)))
Q.put("ACV_wood_far", TP, far, 6)
HX, HY = E("HX", "0"), E("HY", "10"); C0 = Vector((E("CX", "-16"), E("CY", "-9.8"), 2.35))
if E("HIM", "1"):      # he bows along his own +Y: turned square to the camera, so his side is seen, and he bows into the empty part of the picture
    col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); f = PP.person("ACV_him", "elder-kneeling", .60, False, col); f.location = (HX, HY, -.004); PP.look(f, "gold")
    # he breathes: only the raised back moves, up to 11 mm; knees, feet, hands and head stay where they are (PC, 25 Dec)
    bd = next(o for o in f.children if o.type == "MESH"); bd.data = bd.data.copy(); n_ = len(bd.data.vertices); co = np.empty(n_ * 3, np.float32); bd.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); u_ = (co[:, 1] - lo[1]) / (hi[1] - lo[1]); hgt = (co[:, 2] - lo[2]) / (hi[2] - lo[2]); wt = SS((hgt - .42) / .5) * np.exp(-((u_ - .40) / .20) ** 2)
    bd.shape_key_add(name="Basis"); br = bd.shape_key_add(name="breath"); c2 = co.copy(); c2[:, 2] += wt * E("BREATH", ".011") / .60; br.data.foreach_set("co", c2.ravel())
    for fr in range(1, FRAMES + 3, 4): t = (fr - 1) / 24; br.value = (.5 - .5 * math.cos(6.2832 * t / 3.9)) ** 1.25; br.keyframe_insert("value", frame=fr)
    w = Vector((HX, HY, 0)) - Vector((C0.x, C0.y, 0)); w.normalize(); right = Vector((w.y, -w.x, 0)); f.rotation_euler.z = math.atan2(-right.x, right.y) + math.radians(E("TURN", "0"))
    q = P.point("ACV_light_him", Vector((HX, HY, 1.9)) - w * 1.6 - right * .9, E("KEY", "110"), .5); q.data.color = (1.0, .70, .34); q.visible_camera = False; q.visible_glossy = False; rc = bpy.data.collections.new("LL_him"); [rc.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_him_")]; q.light_linking.receiver_collection = rc
    B.inputs["Coat Weight"].default_value = E("COAT", ".45"); B.inputs["Coat Roughness"].default_value = .16      # a faint reflection under him
# the clouds open over him: a wide soft patch of white sun from high behind him, its short shadow falls towards us
sl = bpy.data.lights.new("ACV_light_break", "SPOT"); sl.energy = E("BREAK", "60000"); sl.color = (1.0, .90, .76); sl.spot_size = math.radians(E("CONE", "86")); sl.spot_blend = 1.0; sl.shadow_soft_size = .7; so_ = bpy.data.objects.new("ACV_light_break", sl); C.col().objects.link(so_); w_ = Vector((HX - C0.x, HY - C0.y, 0)).normalized(); so_.location = Vector((HX, HY, 24)) + w_ * 13 + Vector((-w_.y, w_.x, 0)) * 5; so_.rotation_mode = "QUATERNION"; so_.rotation_quaternion = (Vector((HX, HY, 0)) + w_ * 7 - so_.location).to_track_quat("-Z", "Y"); so_.visible_camera = False
if E("HIM", "1"):      # it doesn't bleach his gold: it only lights the ground and throws his shadow
    ex = bpy.data.collections.new("LL_not_him"); [ex.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_him_")]; so_.light_linking.receiver_collection = ex
    for c_ in ex.collection_objects: c_.light_linking.link_state = "EXCLUDE"
# light: "white light" (script), near noon: a white sky, a high sun, short soft shadows, only a little warmth (PC, 25 Dec)
LOW = (.70, .73, .71); Q.sky((.36, .45, .46), LOW, E("SKY", ".66"), .40); Q.sun(E("SUN", "1.1"), E("ELEV", "50"), E("AZ", "6"), 3.0, (1.0, .95, .86))
log("recolour", RC.recolour(subjects=[], warm=[], sat=.34, support_dim=.95, keep=["ACV_sun", "PPL_"])); P.grey_leaves(.2, .95); Q.green(.5); Q.air(list(bpy.data.materials), E("A0", "40"), E("A1", "620"), .93, LOW, E("SKY", ".66") * .98)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), E("LENS", "50")); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; cam.data.dof.use_dof = False; sc.frame_start, sc.frame_end = 1, FRAMES
for fr in range(1, FRAMES + 3):      # a very slow push over the grass towards the place where he will kneel
    u = (fr - 1) / (FRAMES - 1); ca = C0 + Vector((1.2 * u, 1.5 * u, -.05 * u)); la = Vector((HX + E("LX", "3.0"), HY - E("LX", "3.0") * .82, E("LZ", "1.15") - .05 * u)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_quaternion", frame=fr)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", ".1"), log)
