"""CH07 S02, day 108, 14 November 2000: the night walk's path and camera again (figures/intro_S05b_night-walk_v1.py), in the first grey light: no rain, no rifles, no rope, 2 men (Mac, 25 Dec 2026).
Rajkumar gold, Nagesh pale. No place and no clock on it. RAJ_KIND = his model: "man-dhoti" stands in until the PC's dhoti3d.py is there.
  FB1_FRAMES=240 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s02_day-108_walk_v1.py -- <out.blend> <still.png> <samples> 1"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter2")]
import people3d as PP, walk3d as W3, dhoti3d as DH
import ch02_mac_common as K
from ch02_common import *
import ch02_common as P
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[walk]", *a, flush=True); random.seed(30); C.reset(); M = materials(); LEAD = os.environ.get("FIG_LEAD", "red"); WARM, RED, TEAL = (1.0, .56, .16), (1.0, .055, .035), (.30, 1.0, .84)
# the path: a bend that goes up the frame, from right near to left far
PX = lambda y: 1.05 - .045 * y - .0042 * y * y + .9 * math.sin(y * .11)
rp = random.Random(77); PRINTS = [(PX(y) + s * .13 + rp.uniform(-.05, .05) + o, y + rp.uniform(-.05, .05), rp.uniform(-.25, .25) + .09) for o, y0 in ((-.12, 1.0), (.42, 1.35)) for i, y in enumerate(np.arange(y0, 15, .56)) for s in ((-1,) if i % 2 else (1,))]; r2 = random.Random(78); PRINTS += [(PX(y) + s * .13 + r2.uniform(-.05, .05) + o, y + r2.uniform(-.05, .05), r2.uniform(-.25, .25) + .09) for o, y0 in ((-.12, 15.0), (.42, 15.35)) for i, y in enumerate(np.arange(y0, 30, .56)) for s in ((-1,) if i % 2 else (1,))]      # footprints: 2 rows, left and right in turn
def steps(X, Y):
    d = np.zeros_like(X, dtype=np.float32)
    for x, y, a in PRINTS: u, v = (X - x) * math.cos(a) - (Y - y) * math.sin(a), (X - x) * math.sin(a) + (Y - y) * math.cos(a); q = (u / .056) ** 2 + (v / .135) ** 2; d = np.maximum(d, np.exp(-q ** 2)); 
    return d
_N = np.random.default_rng(41).random((256, 256))
def uneven(X, Y, size, k=0, octaves=3):
    """smooth random ground, -1..1: no sine, so no regular stripes"""
    t, a, amp = 0.0, 0.0, 1.0
    for o in range(octaves):
        u, v = X / size * 2 ** o + 17.3 * o + 31.7 * k, Y / size * 2 ** o + 9.1 * o + 11.9 * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); q = lambda m, n: _N[m & 255, n & 255]; t = t + amp * (2 * ((q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g) - 1); a += amp; amp *= .5
    return t / a
def far_path(X, Y):
    """from 9 m on (PC, 25 Dec: the sines looked like corrugated iron): lumps drawn out along the path, 2 worn ruts that run along it, a few puddles; half as high as near us"""
    d = X - (1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11)); w = .10 * uneven(X * 0, Y, 3.1, 1, 2); ruts = np.exp(-((d + .34 + w) / .13) ** 2) + np.exp(-((d - .40 + w) / .15) ** 2)
    return .007 + .016 * uneven(d, Y * .42, .40, 2) + .008 * uneven(d, Y * .7, .12, 3, 2) - .010 * ruts * (.6 + .4 * uneven(d * 0, Y, 1.7, 4, 2)) - .016 * np.clip(uneven(d * .8, Y * .5, .95, 5, 2) - .22, 0, 1)
def H(X, Y):
    X, Y = np.asarray(X, np.float64), np.asarray(Y, np.float64); rough = .011 * np.sin(X * 3.1 + 1.7 * np.sin(Y * .9)) * np.cos(Y * 1.7 + X) + .007 * np.sin(X * 9.3 + Y * 4.1) * np.cos(Y * 7.7 - X * 3.3) + .004 * np.sin(X * 21 + Y * 13) * np.cos(Y * 17 - X * 9); fw = np.clip((Y - 4.2) / 3.6, 0, 1); fw = fw * fw * (3 - 2 * fw); rough = rough * (1 - fw) + far_path(X, Y) * fw - .024 * (1 - .5 * fw) * steps(X, Y)
    p = 1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11); d = np.clip((np.abs(X - p) - .75) / 1.6, 0, 1); d = d * d * (3 - 2 * d); return .10 * d + d * .16 * np.sin(X * .7 + 1) * np.cos(Y * .5) + rough + np.clip((np.abs(X - p) - 4) / 26, 0, 1) ** 1.3 * 3.4
near, FN = C.terrain("ACV_path_mud", -7, 6, -1.5, 32, (560, 1400), lambda X, Y: H(X, Y) - .10 * np.clip((Y - 30) / 1.8, 0, 1) ** 2 + .05 * np.exp(-((np.abs(X - (1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11))) - 1.35) / .42) ** 2) * ((np.sin(X * 8.7 + 2.1 * np.sin(Y * 3.3)) * np.cos(Y * 6.9 + 1.7 * np.sin(X * 4.1)) + .6 * np.sin(X * 23 + Y * 11) * np.cos(Y * 19 - X * 7)) * np.clip((8 - Y) / 3, 0, 1) + .9 * uneven(X, Y * .6, .5, 6) * np.clip((Y - 5) / 3, 0, 1)), M["mud"]); far, F2 = C.terrain("ACV_forest_floor", -70, 70, -8, 110, (520, 520), lambda X, Y: H(X, Y) - .035 * np.clip((31.5 - Y) / 1.6, 0, 1) + .10 * np.clip((np.abs(X - (1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11))) - 1.0 + .3 * np.sin(Y * 1.9) * np.cos(X * 2.3)) / .8, 0, 1), M["leaves"])
gz = lambda x, y: max(float(C.ground_z(FN, np.array([x]), np.array([y]))[0]) if -6.9 < x < 5.9 and -1.4 < y < 29.9 else -9, float(C.ground_z(F2, np.array([x]), np.array([y]))[0]))
def soft(x, y):
    """the ground for the feet: the mean under a sole, so 1 stone or 1 footprint doesn't shake the whole man"""
    g = np.array([(-.05, -.12), (.05, -.12), (-.05, -.04), (.05, -.04), (-.05, .04), (.05, .04), (-.05, .12), (.05, .12)]); return float(np.mean([gz(x + a, y + b) for a, b in g]))
WALK_TO, SPEED = int(os.environ.get("WALK_TO", str(K.FRAMES + 2))), float(os.environ.get("WALK_SPEED", ".55")); FAR = SPEED * (WALK_TO - 1) / 24      # how far everybody goes
TP = C.tree_protos(); off = lambda m: (lambda x, y: abs(x - PX(y)) > m and not (y < 5 and abs(x) < 2.4))
P.forest(F2, 90, (-13, 15, 5.5, 30), lambda x, y: abs(x - PX(y)) > (2.9 if y < 11 else 2.2), seed=27, scale=(4.8, 7.4), kinds=(0, 1, 2, 3, 4), TP=TP); P.forest(F2, 1700, (-48, 48, 28, 85), off(1.6), seed=22, scale=(7, 12), TP=TP); P.forest(F2, 110, (-13, 15, 4, 26), off(1.5), seed=23, scale=(.9, 1.9), kinds=(5, 5, 1), TP=TP)
for (bx, by), dx in {(2.7, 10.4): .85, (4.4, 9.9): .55}.items():      # a bush and a low tree stood in the way of the man at Rajkumar's right: a little further out
    ob, v = min(((o, v) for o in bpy.data.objects if o.name.startswith("ACV_trees_") for v in o.data.vertices), key=lambda t: math.hypot(t[1].co.x - bx, t[1].co.y - by)); v.co.x += dx; ob.data.update(); log("moved", ob.name, tuple(round(c, 2) for c in v.co))
# ---------------------------------------------------------------- the people: (who, y along the path, side step, phase, looks)
ROW = [("rajkumar", 7.0, -.30, os.environ.get("RAJ_KIND", "man-dhoti"), 1.68, 0, "gold", 0), ("nagesh", 7.9, .42, "man-trousers", 1.70, 0, "pale", 0)]
col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); where = {}
for n, y, dx, kind, h, mir, lk, rf in ROW:
    f = PP.person("ACV_fig_" + n, kind, h, bool(mir), col); x = PX(y) + dx; f.location = (x, y, gz(x, y) - .012); f.rotation_euler.z = -math.atan2(PX(y + .25) - PX(y - .25), .5) + random.uniform(-.02, .02); where[n] = (x, y, f.location.z + h + .10); PP.look(f, lk)
    if rf and os.path.exists(os.path.join(PP.LIB, "rifle.glb")): PP.rifle(f, coll=col)
log("people", len(ROW))
# ---------------------------------------------------------------- night and rain: the ambulance road's light
C.light("night", key_energy=float(os.environ.get("KEY", "2.6")), key_rot=(52, 0, -150), world_strength=float(os.environ.get("WORLD", "2.1")), haze=((0, 30, 5), (80, 64, 11), .010)); CAM0, CAM1, LK0, LK1 = (-.55, -.55, 1.72), (-.35, .25, 1.68), (.18, 9, 1.18), (.10, 9.4, 1.16)
P.mist_cards(CAM0, LK0, ((9.6, .054, .22, 2.4), (13.2, .119, .40, 3.6), (18.5, .225, .60, 5.5), (26, .31, .80, 9), (38, .396, .95, 15)))
def deep_mist(parts):
    """each flat layer of mist becomes many thin ones, one behind the other, together just as thick: a man who walks through fades slowly and is not cut in 2 by 1 layer"""
    d = Vector((LK0[0] - CAM0[0], LK0[1] - CAM0[1], 0)).normalized()
    for i, (n, span) in parts.items():
        o = bpy.data.objects[f"ACV_mist_{i}"]; g = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "MATH" and not q.inputs[1].is_linked and q.outputs[0].links and q.outputs[0].links[0].to_node.type == "MIX_SHADER"); al = g.inputs[1].default_value; g.inputs[1].default_value = 1 - (1 - al) ** (1 / n); p = o.location.copy()
        for k in range(n):
            c = o if k == 0 else o.copy(); c.name = f"ACV_mist_{i}" + (f"_{k}" if k else ""); c.location = p + d * span * ((k + .5) / n - .5)
            if k: C.col().objects.link(c)
deep_mist({0: (3, 1.5), 1: (6, 3.0), 2: (9, 4.5), 3: (10, 6.0)})
def only(lamp, *names):
    """the lamp lights these people and the path, nobody else and not the rain"""
    r = bpy.data.collections.new("LL_" + lamp.name); [r.objects.link(o) for o in bpy.data.objects if o.type != "EMPTY" and any(o.name.startswith("ACV_fig_" + n + "_") for n in names) or o.name.startswith("ACV_path_mud") and lamp.name.startswith("ACV_light_") and "front" not in lamp.name]; lamp.light_linking.receiver_collection = r
for n, c, e, sz in (("rajkumar", WARM, 8, .30),):      # their colour spills on the wet path, in front of us
    x, y, z = where[n]; q = P.point("ACV_light_" + n, (x - .20, y - .95, .55), e, sz); q.data.color = tuple(.45 + .55 * v for v in c); q.visible_camera = False; q.visible_glossy = False; PP.mirror_twin(bpy.data.objects["ACV_fig_" + n], tuple(v ** 1.25 for v in c), .30 if n == "rajkumar" else .30, col); q2 = P.point("ACV_light2_" + n, (x + .15, y + 1.1, 1.9), e * .9, sz); q2.data.color = tuple(.30 + .70 * v for v in c); q2.visible_camera = False; q2.visible_glossy = False; only(q, n); only(q2, n)      # and a little from the front: a bright edge round them
# ---------------------------------------------------------------- they walk: last, so the rifle, the rope and the mirror picture go along
ROOT = {n: bpy.data.objects["ACV_fig_" + n] for n, *_ in ROW}; GONE = {}
for i, (n, *_) in enumerate(ROW):
    f = ROOT[n]; DH.walk(f, frames=(1, WALK_TO), phase=(.12 + i * .37) % 1, speed=SPEED, ground=soft, path=PX, sink=.003) if f["kind"] in DH.KINDS else W3.walk(f, frames=(1, WALK_TO), phase=(.12 + i * .37) % 1, speed=SPEED, ground=soft, path=PX, cycle=33 + (i * 5 % 4) * .7); cs = {c.array_index: c for c in W3.curves(f.animation_data.action) if c.data_path == "location"}; GONE[n] = [Vector((cs[0].evaluate(fr) - cs[0].evaluate(1), cs[1].evaluate(fr) - cs[1].evaluate(1), 0)) for fr in range(1, WALK_TO + 1)]
log("walking", len(ROW), "far", round(FAR, 2))
def along(o, *names):
    """a lamp (or the focus) goes with its man, or with the middle of its men"""
    p = o.location.copy()
    for fr in range(1, WALK_TO + 1, 4): o.location = p + sum((GONE[n][fr - 1] for n in names), Vector()) / len(names); o.keyframe_insert("location", frame=fr)
    for c in W3.curves(o.animation_data.action):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
    o.location = p
for n in ("rajkumar",): along(bpy.data.objects["ACV_light_" + n], n); along(bpy.data.objects["ACV_light2_" + n], n)
log("recolour", RC.recolour(subjects=[], warm=[], keep=["ACV_beam_haze", "ACV_mist", "ACV_key", "PPL_", "ACV_rain", "ACV_light", "ACV_puddle"])); P.grey_leaves()
B = next(n for n in M["mud"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); B.inputs["Coat Weight"].default_value = .30; B.inputs["Coat Roughness"].default_value = .15      # rain on mud: the path mirrors the coloured men softly
nx, ny, nz_ = where["nagesh"]; tk = P.point("ACV_light_front_nagesh", (nx - 1.2, ny - 2.2, 2.2), 85, .5); tk.data.color = (.95, .95, .88); tk.visible_camera = False; tk.visible_glossy = False; only(tk, "nagesh"); along(tk, "nagesh")
C.camera_move("camA", CAM0, CAM1, LK0, LK1, 34.0, focus=where["rajkumar"][:2] + (1.2,), fstop=3.6, frames=K.FRAMES); sc = bpy.context.scene; along(bpy.data.objects["camA_focus"], "rajkumar")
# ---------------------------------------------------------------- the camera goes along behind them, a little slower; the mist and the rain are always at the same distance from it
cam, tg = sc.camera, bpy.data.objects["camA_target"]; cam.animation_data_clear(); tg.animation_data_clear(); CSP = float(os.environ.get("CAM_SPEED", ".33")); YAW0, YAW1 = -math.atan2(LK0[0] - CAM0[0], LK0[1] - CAM0[1]), math.radians(float(os.environ.get("CAM_YAW1", "2.5"))); REACH = math.hypot(LK0[0] - CAM0[0], LK0[1] - CAM0[1])
rig = bpy.data.objects.new("ACV_mist_rig", None); C.col().objects.link(rig); rig.location = (CAM0[0], CAM0[1], 0); rig.rotation_euler.z = YAW0; bpy.context.view_layer.update(); 
for o in [o for o in bpy.data.objects if o.name.startswith("ACV_mist_") and o.type == "MESH"]: mw = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = mw
for fr in range(1, K.FRAMES + 3):
    t = (fr - 1) / (K.FRAMES - 1); q = t * t * (3 - 2 * t); yw = YAW0 + (YAW1 - YAW0) * q; go = CSP * (fr - 1) / 24; x, y = CAM0[0] + .30 * q, CAM0[1] + go
    cam.location = (x, y, CAM0[2] - .03 * t); tg.location = (x - math.sin(yw) * REACH, y + math.cos(yw) * REACH, LK0[2]); rig.location = (x, y, 0); rig.rotation_euler.z = yw
    for o, c in ((cam, "location"), (tg, "location"), (rig, "location"), (rig, "rotation_euler")): o.keyframe_insert(c, frame=fr)
for o in (cam, tg, rig):
    for c in W3.curves(o.animation_data.action):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
# the mist gets thicker from the middle on: at the end Veerappan (16 m away) is just going into it, Rajkumar (11 m) is still in front of it; and the forest is darker further in, so the exposure opens a little
def ease(t, a, b): q = min(1, max(0, (t - a) / (b - a))); return q * q * (3 - 2 * q)
g1 = next(q for q in bpy.data.objects["ACV_mist_1"].data.materials[0].node_tree.nodes if q.type == "MATH" and not q.inputs[1].is_linked and q.outputs[0].links and q.outputs[0].links[0].to_node.type == "MIX_SHADER"); m0, m1, up = 1 - (1 - g1.inputs[1].default_value) ** 6, float(os.environ.get("MIST_END", ".30")), float(os.environ.get("EXP_END", ".15"))
e1 = next(q for q in bpy.data.objects["ACV_mist_1"].data.materials[0].node_tree.nodes if q.type == "EMISSION")
for fr in range(1, K.FRAMES + 3, 6): t = (fr - 1) / (K.FRAMES - 1); g1.inputs[1].default_value = 1 - (1 - (m0 + (m1 - m0) * ease(t, .30, .97))) ** (1 / 6); g1.inputs[1].keyframe_insert("default_value", frame=fr); e1.inputs[1].default_value = .22 + (.34 - .22) * ease(t, .30, .97); e1.inputs[1].keyframe_insert("default_value", frame=fr)
sc.frame_set(1)
from bpy_extras.object_utils import world_to_camera_view as W2
bpy.context.view_layer.update(); json.dump({n: [round(v, 4) for v in W2(sc, sc.camera, Vector(p))] for n, p in where.items()}, open(STILL.replace(".png", "_where.json"), "w")); sc.cycles.transparent_max_bounces = 64; K.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", float(os.environ.get("EXP", "1.15")), log)      # .45 = LOOK_01's light: average 36 of 255
EV0 = sc.view_settings.exposure
for fr in range(1, K.FRAMES + 3, 6): sc.view_settings.exposure = EV0 + up * ease((fr - 1) / (K.FRAMES - 1), .10, .95); sc.view_settings.keyframe_insert("exposure", frame=fr)
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, copy=False); log("exposure", round(EV0, 2), "to", round(EV0 + up, 2))
