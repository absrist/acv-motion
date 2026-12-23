"""CH02-S04 the hut from outside, and CH02-S05 inside it (Chapter II, "The Hut"), PC, 2026-12-23.

Where Gopal and 3 colleagues waited for days in August 2000. Real huts of this forest: a rectangle, walls of woven sticks, mud
round the bottom, a low grass roof with a plastic sheet thrown over it (01 Research/Images/Chapter II refs (hut, statue)).
Look: the ambulance road recipe. The lantern is the only warm light: it shines through the woven wall onto the wet ground.
  blender -b --factory-startup --python build_ch02_hut_v1.py -- outside|inside <out.blend> [still.png] [samples] [still frame]
Outside: night, rain, 384 frames, a slow push from the clearing. Inside: 576 frames, 3 nights pass (DAY 4 to DAY 7)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch02_common import *
a = sys.argv[sys.argv.index("--") + 1:]; MODE = a[0]; OUTB = os.path.abspath(a[1]); STILL = a[2] if len(a) > 2 and a[2] != "-" else None
SAMPLES = int(a[3]) if len(a) > 3 else 96; SF = int(a[4]) if len(a) > 4 else 1; FR = 504 if MODE == "outside" else 576      # outside fills 0:00-0:19 of the chapter, plus 1 s at both ends
log = lambda *x: print("[hut]", *x, flush=True); random.seed(4); C.reset(); M = materials(); H = hut(M); log("hut")
DX = (H["door"][0] + H["door"][1]) / 2; FY = H["front"]

# ---------------------------------------------------------------- the wet clearing: humps and hollows; the hollows hold water
rs = np.random.RandomState(7); PH = rs.uniform(0, 6.28, (14, 2)); FQ = rs.uniform(.5, 3.4, (14, 2)) * rs.choice([-1, 1], (14, 2)); AM = .030 / (1 + np.abs(FQ).sum(1) * .35)
def hum(X, Y):                                                    # big heaves, then clods and footmarks, so no puddle has a drawn edge
    fine = .006 * np.sin(X * 9.1 + 2 * np.sin(Y * 5.3)) * np.cos(Y * 8.3 + 1.7 * np.sin(X * 4.1)) + .004 * np.sin(X * 17.3 + Y * 13.1) * np.cos(Y * 19.7 - X * 7.9)
    return sum(am * np.sin(X * f[0] + p[0]) * np.cos(Y * f[1] + p[1]) for am, f, p in zip(AM, FQ, PH)) + fine
def Hf(X, Y):
    r = np.sqrt(X ** 2 + (Y + 1.5) ** 2); inhut = np.clip(1 - np.maximum(np.abs(X) / (HW / 2 + .15), np.abs(Y) / (HD / 2 + .15)) ** 10, 0, 1)
    path = np.exp(-((X - DX - .35 * np.sin(Y * .6) - (Y + 1.6) * .16) / .55) ** 2) * (Y < -1.5)      # trodden lower on the way to the door
    out = hum(X, Y) * 1.6 - .028 * path - .012; out = np.where(inhut > 0, out * (1 - inhut) + .035 * inhut, out)
    return out + np.clip((r - 9.0) / 30.0, 0, 1) ** 1.4 * 3.2
near, FIELD = C.terrain("ACV_clearing", -11, 11, -13, 9, (560, 560), Hf, M["mud"])
far, FIELD2 = C.terrain("ACV_forest_floor", -80, 80, -60, 110, (520, 560), lambda X, Y: Hf(X, Y) - .07 + .13 * np.clip((np.sqrt(X ** 2 + (Y + 1.6) ** 2) + .9 * np.sin(X * 1.1 + 1) * np.cos(Y * .9) + .5 * np.sin(X * 2.7 - Y * 2.1) - 5.4) / 4.2, 0, 1), M["leaves"])
C.plane("ACV_puddles", -10.5, 10.5, -12.5, -1.7, -.052, M["water"])
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])

# ---------------------------------------------------------------- the lantern and what 4 waiting men leave around
FB.lantern((DX - .75, -.35, 1.33), hang=.95); point_flame(); Lg = bpy.data.lights["ACV_lantern_light"]
fill = point("ACV_lantern_fill", (DX - .75, -.35, 1.24), 30.0)      # the tank hides the flame from the floor: a little of its light comes back off the walls
floor = .035
flat_mat("ACV_mat_a", -1.35, -.55, .78, 1.75, .06, M, floor); flat_mat("ACV_mat_b", -.42, -.35, .78, 1.75, -.05, M, floor)
rolled("ACV_roll_a", -1.75, .95, .82, .085, 1.45, M["mat"], floor); rolled("ACV_roll_b", -1.40, 1.22, .78, .075, 1.62, M["mat"], floor); rolled("ACV_blanket", -1.32, -1.18, .55, .10, 1.50, M["jute"], floor + .012, turns=4)
for i, (x, y) in enumerate(((.10, -.98), (.22, -.90), (.30, -1.03), (-.78, .62))): tumbler(i, x, y, M, floor)
pot("ACV_pot_water", 1.88, .30, M, 1.05, floor); lathe("ACV_plate", [(.10, 0), (.125, .012), (.13, .018)], M["steel"], (1.88, .30, floor + .335 * 1.05), thick=.002)
bag(.02, .42, .35, M, floor); camcorder((.58, .16, floor), 2.75, M)
for i, (x, y, r) in enumerate(((DX - .30, FY + .30, .25), (DX + .02, FY + .26, -.12), (DX + .30, FY - .30, .3), (DX - .22, FY - .34, -.3))): slippers(i, x, y, r, M, floor if y > FY else gz(x, y) + .004)
def stick(n, p, q, r): p, q = Vector(p), Vector(q); d = q - p; FB.bevel(FB.prism_obj("ACV_wood_" + n, Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), d.length, r, [M["pole"]] * 2, n=8, jit=.1, cap_mi=0, rng=R), .005)
for i in range(26):                                               # firewood under the eave, left of the door
    k = i // 7; x = -1.75 + (i % 7) * .125 + (k % 2) * .06; stick(f"s{i}", (x, FY - .42 + R.uniform(-.05, .05), .07 + k * .095), (x + R.uniform(-.05, .05), FY - .05, .075 + k * .095), R.uniform(.036, .055))
stick("lean1", (2.0, FY - .75, 0), (1.72, FY - .06, 1.75), .028); stick("lean2", (2.12, FY - .62, 0), (1.95, FY - .06, 1.6), .022)
pot("ACV_pot_out", 1.55, FY - .55, M, .95, gz(1.55, FY - .55))
log("props")

# ---------------------------------------------------------------- the forest, close round the clearing
def keep(x, y):
    r = math.hypot(x, y + 1.2)
    if r < 6.2 or (abs(x) < 3.4 and -4 < y < 4.2): return False
    return not (y < -3.0 and abs(x + .5) < 3.2 + (-y - 3) * .62)      # the camera's side stays open
def ahead(x, y):                                                   # what the outside camera looks at, up to 25 m off: kept open, so single trunks stand against the mist
    dx, dy = x + 3.5, y + 8.4; f, s = dx * .452 + dy * .892, dx * .892 - dy * .452
    return MODE == "outside" and 0 < f < 25 and abs(s) < f * .80 + 1
TP = C.tree_protos(); forest(FIELD2, 15000, (-70, 70, -45, 100), lambda x, y: keep(x, y) and not ahead(x, y), seed=5, scale=(6.5, 13.0), TP=TP)
if MODE == "outside": forest(FIELD2, 150, (-14, 26, -4, 22), lambda x, y: keep(x, y) and ahead(x, y) and math.hypot(x, y) > 6.4 and not (x < -1 and y < 11), seed=8, scale=(8.0, 13.0), kinds=(0, 1, 2, 3, 4), TP=TP)
forest(FIELD2, 900, (-22, 22, -14, 26), lambda x, y: math.hypot(x, y + 1.2) > 6.0 and keep(x, y) and (not ahead(x, y) or math.sin(x * 41.7 + y * 93.1) > .62), seed=6, scale=(1.6, 4.2), TP=TP)      # saplings and brush at the edge
for args in (("Dry Grass", 500, (-13, -9, 13, 12), 3),):
    try: ms.scatter(args[0], args[1], area=args[2], seed=args[3], lod=1, avoid=[(0, -1, 5.6), (-2.5, -7, 3.2)])
    except Exception as e: log("grass skipped", e)
for nm, x, y, rz, s in (("Forest Rock", -4.7, -1.6, 110, .8), ("Forest Boulder", 5.2, .8, 200, .9), ("Fallen Tree", -6.4, 2.6, 40, 1.0)):
    try: ms.add_model(nm, location=(x, y, gz(x, y)), rot_z=math.radians(rz), scale=s)
    except Exception as e: log("model skipped", nm, e)
for i in range(3):                                                # an old cooking place: 3 real stones, burnt sticks
    an = i * 2.094 + .4; x, y = -2.9 + math.cos(an) * .23, -3.0 + math.sin(an) * .23
    try: ms.add_model("Forest Rock", location=(x, y, gz(x, y) - .02), rot_z=an * 1.7, scale=.14 + .02 * i)
    except Exception as e: log("stone skipped", e)
for i in range(5): an = i * 1.26 + .9; stick(f"ash{i}", (-2.9 + math.cos(an) * .05, -3.0 + math.sin(an) * .05, gz(-2.9, -3.0) + .02), (-2.9 + math.cos(an) * R.uniform(.25, .4), -3.0 + math.sin(an) * R.uniform(.25, .4), gz(-2.9, -3.0) + .035), .012)
rain(DX - 3.2, DX + 3.2, FY - 4.5, FY - .75, 4.5, 700, FR) if MODE == "inside" else rain(-6.5, 6.5, FY - 2.9, FY - .85, 5.5, 1900, FR, fine=.45, alpha=.20)
log("forest")

# ---------------------------------------------------------------- light and camera
# the moonless sky's soft light comes in over the camera's shoulder, down the open side of the clearing (the trees block every other way)
key_ = C.light("night", key_energy=9.0 if MODE == "outside" else 5.5, key_rot=(56, 0, 24), world_strength=4.5 if MODE == "outside" else 2.4, haze=((0, 12, 6), (110, 110, 14), .012)); W = bpy.context.scene.world.node_tree.nodes["Background"]
Lg.energy = 150; Lg.shadow_soft_size = .03
if MODE == "outside":                                                # the sky's glow in the mist behind the hut: the roof line and the trunks read against it
    area("ACV_roof_sky", (-5.5, -9.0, 9.0), (-.6, 0, 2.6), (7, 5), 1500)
    mist_cards((-3.5, -8.4, 1.75), (.15, -1.2, 1.3), ((13.5, .16, .35, 7), (16.5, .32, .5, 9), (20.0, .55, .7, 12), (26.0, .85, .95, 16)))
else: bounce = area("ACV_day_bounce", (.1, .3, 2.0), (0, .1, 0), (2.6, 1.8), 1.0); day = area("ACV_daylight", (DX + 1.6, FY - 6.5, 5.0), (DX - 1.2, .4, .3), (6, 4), 1.0)
RC.recolour(subjects=["ACV_lantern", "ACV_tumbler", "ACV_cam", "ACV_lens"], warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_puddle", "ACV_rain"]); log("grass greyed", grey_leaves())      # Mac, 23 Dec: dry grass glowed orange in daylight
RC.green_leaves(.5)      # user, 23 Dec: half green in the trees, "lets use the same tone"
if MODE == "outside":
    CAM0, CAM1, LK0, LK1 = (-4.15, -9.7, 1.72), (-3.05, -7.7, 1.45), (.45, -1.2, 1.42), (.50, -1.3, 1.26)
    C.camera_move("camA", CAM0, CAM1, LK0, LK1, 34.0, focus=(DX - .4, FY, 1.0), fstop=2.8, frames=FR)
    C.animate_noise({"ACV_puddle": 26.0}, FR)
else:
    CAM0, CAM1, LK0, LK1 = (-1.72, 1.24, 1.42), (-1.36, .84, 1.28), (.55, -1.15, .42), (.88, -1.55, .60)
    C.camera_move("camB", CAM0, CAM1, LK0, LK1, 20.0, focus=(.45, -.2, .3), fstop=5.6, frames=FR)
    # 3 nights pass: DAY 4 (grey morning) > night > DAY 5 > night > DAY 6 > night > DAY 7. Day = a big soft sky; night = the lantern
    T = [(1, 1), (70, 1), (118, 0), (178, 0), (222, 1), (258, 1), (300, 0), (352, 0), (392, 1), (424, 1), (464, 0), (512, 0), (552, 1), (576, 1)]
    for f, d in T:
        key_.data.energy = .9 + 5.6 * d; key_.data.keyframe_insert("energy", frame=f); W.inputs["Strength"].default_value = .18 + 2.3 * d; W.inputs["Strength"].keyframe_insert("default_value", frame=f)
        Lg.energy = 46 * (1 - d); Lg.keyframe_insert("energy", frame=f); fill.data.energy = 16 * (1 - d); fill.data.keyframe_insert("energy", frame=f); day.data.energy = 25 + 3200 * d; day.data.keyframe_insert("energy", frame=f); bounce.data.energy = .01 + 16 * d; bounce.data.keyframe_insert("energy", frame=f)      # Mac, 23 Dec: a little daylight off the floor and walls, so the video camera and the bag read
    fl = bpy.data.materials["ACV_flame"].node_tree.nodes; em = next(n for n in fl if n.type == "EMISSION")
    for f, d in T: em.inputs["Strength"].default_value = 45 * (1 - d) + .05; em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    for f, rz in ((1, -165), (118, -95), (178, -170), (300, -95), (352, -172), (464, -95), (512, -170), (576, -140)):      # the soft light at the door swings round each day
        key_.rotation_euler = (math.radians(58), 0, math.radians(rz)); key_.keyframe_insert("rotation_euler", frame=f)
bpy.context.scene.frame_end = FR; bpy.context.scene.frame_set(SF); C.finish(OUTB, STILL, SAMPLES, exposure=1.15 if MODE == "outside" else 1.0, log=log)
