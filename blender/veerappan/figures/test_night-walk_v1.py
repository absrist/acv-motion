"""TEST, human figures v1 (PC, 25 Dec 2026): the first night, 30 July 2000. They walk into the forest in the rain, seen from behind. Who is who by colour: gold = Rajkumar (his route on the maps), teal = Veerappan (his zone on the maps), pale = the 3 men taken with him, grey = the gang. The far end of the line is lost in the mist: nobody agrees how many they were. No faces.
  blender -b --factory-startup -y --python test_night-walk_v1.py -- <out.blend> <still.png> <samples> 1"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(VEER, "chapter2")]
import figures as FG
import ch02_mac_common as K
from ch02_common import *
import ch02_common as P
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[walk]", *a, flush=True); random.seed(30); C.reset(); M = materials(); VAR = os.environ.get("FIG_VAR", "colour")
# the path: a bend that goes up the frame, from right near to left far
PX = lambda y: 1.05 - .045 * y - .0042 * y * y + .9 * math.sin(y * .11)
def H(X, Y):
    p = 1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11); d = np.clip((np.abs(X - p) - .75) / 1.6, 0, 1); d = d * d * (3 - 2 * d); return .10 * d + d * .16 * np.sin(X * .7 + 1) * np.cos(Y * .5) + .02 * np.sin(X * 5.1 + Y * 2.3) * np.cos(Y * 4.1) + np.clip((np.abs(X - p) - 4) / 26, 0, 1) ** 1.3 * 3.4
near, FN = C.terrain("ACV_path_mud", -5, 6, -1.5, 17, (520, 860), H, M["mud"]); far, F2 = C.terrain("ACV_forest_floor", -70, 70, -8, 110, (520, 520), lambda X, Y: H(X, Y) - .035 + .10 * np.clip((np.abs(X - (1.05 - .045 * Y - .0042 * Y * Y + .9 * np.sin(Y * .11))) - 1.0 + .3 * np.sin(Y * 1.9) * np.cos(X * 2.3)) / .8, 0, 1), M["leaves"])
gz = lambda x, y: max(float(C.ground_z(FN, np.array([x]), np.array([y]))[0]) if -4.9 < x < 5.9 and -1.4 < y < 16.9 else -9, float(C.ground_z(F2, np.array([x]), np.array([y]))[0]))
TP = C.tree_protos(); off = lambda m: (lambda x, y: abs(x - PX(y)) > m and not (y < 5 and abs(x) < 2.4))
P.forest(F2, 90, (-13, 15, 5.5, 30), lambda x, y: abs(x - PX(y)) > (2.9 if y < 11 else 2.2), seed=27, scale=(4.8, 7.4), kinds=(0, 1, 2, 3, 4), TP=TP); P.forest(F2, 1700, (-48, 48, 28, 85), off(1.6), seed=22, scale=(7, 12), TP=TP); P.forest(F2, 110, (-13, 15, 4, 26), off(1.5), seed=23, scale=(.9, 1.9), kinds=(5, 5, 1), TP=TP)
# ---------------------------------------------------------------- the people: (who, y along the path, side step, phase, looks)
G = dict(outfit="shirt_trousers"); L_ = "wrap_lungi"
ROW = [("gang_a", 4.7, .10, .06, dict(rifle=True, shirt="#434843", lower="#343936")), ("rajkumar", 6.6, -.12, .30, dict(outfit="wrap_dhoti", tied=True, shirt="#d9d9d0", lower="#d5d5cc", hair="#1d1f1e", height=1.70)), ("gang_b", 7.7, 0.73, .72, dict(rifle=True, bag=True, shirt="#3d433e", lower="#30352f")),
       ("taken_1", 8.9, -0.03, .56, dict(outfit=L_, shirt="#9b9d96", lower="#8b8e87")), ("taken_2", 10.1, -0.33, .08, dict(shirt="#a3a59d", lower="#6c706a")), ("taken_3", 11.4, -0.58, .80, dict(outfit=L_, shirt="#92958e", lower="#a0a39b", height=1.66)), ("gang_c", 12.3, 0.52, .40, dict(rifle=True)),
       ("veerappan", 14.2, -0.82, .27, dict(rifle=True, shirt="#4b504a", lower="#3b403a", height=1.72, scarf=True)), ("gang_d", 16.2, -1.05, .62, dict(rifle=True)), ("gang_e", 17.6, -.25, .16, dict(rifle=True, bag=True)), ("gang_f", 19.6, .2, .9, dict(rifle=True)), ("gang_g", 21.6, -.2, .4, dict(rifle=True)), ("gang_h", 24.2, .1, .1, dict(rifle=True))]
col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); where = {}
for i, (n, y, dx, ph, k) in enumerate(ROW):
    st = 15 if "wrap" in k.get("outfit", "") else 21; f = FG.person("ACV_fig_" + n, FG.walk(ph, st, 6, .8 if not k.get("rifle") else .55, 14 if n == "rajkumar" else 9), seed=i, coll=col, **k); x = PX(y) + dx; hd = math.atan2(PX(y + .8) - PX(y - .8), 1.6); f.location = (x, y, gz(x, y) - .012); f.rotation_euler.z = -hd; where[n] = (x, y, f.location.z + f["J_head"][2] + .16)
log("people", len(ROW))
# ---------------------------------------------------------------- night and rain: the ambulance road's light
C.light("night", key_energy=1.9, key_rot=(52, 0, -150), world_strength=.95, haze=((0, 30, 5), (80, 64, 11), .010)); CAM0, CAM1, LK0, LK1 = (-.55, -.55, 1.72), (-.35, .25, 1.68), (.18, 9, 1.18), (.10, 9.4, 1.16)
P.mist_cards(CAM0, LK0, ((9.6, .054, .22, 2.4), (13.2, .119, .40, 3.6), (18.5, .225, .60, 5.5), (26, .31, .80, 9), (38, .396, .95, 15)))
if VAR == "colour":
    FG.light_up(bpy.data.objects["ACV_fig_rajkumar"], FG.GOLD, .24, .20); FG.light_up(bpy.data.objects["ACV_fig_veerappan"], FG.TEAL, .16, .62)
    for i in (1, 2, 3): FG.light_up(bpy.data.objects[f"ACV_fig_taken_{i}"], FG.PALE, .04, .55)
    for n, c, e in (("rajkumar", FG.GOLD, 15), ("veerappan", FG.TEAL, 13)):      # a little of their colour on the ground and the men beside them
        x, y, z = where[n]; q = P.point("ACV_light_" + n, (x - .55, y - .75, 1.55), e, .45); q.data.color = c; q.visible_camera = False
P.rain(-3.2, 3.6, 1.2, 6.5, 4.4, 900, K.FRAMES, fine=.62, alpha=.16)
log("recolour", RC.recolour(subjects=["ACV_fig"], warm=["ACV_fig"], warm_emit=["ACV_fig"], subject_sat=1.0, keep=["ACV_beam_haze", "ACV_mist", "ACV_key", "FIG_", "ACV_rain", "ACV_light"])); P.grey_leaves()
C.camera_move("camA", CAM0, CAM1, LK0, LK1, 34.0, focus=where["rajkumar"][:2] + (1.2,), fstop=3.6, frames=K.FRAMES); sc = bpy.context.scene; sc.frame_set(1)
from bpy_extras.object_utils import world_to_camera_view as W2
bpy.context.view_layer.update(); json.dump({n: [round(v, 4) for v in W2(sc, sc.camera, Vector(p))] for n, p in where.items()}, open(STILL.replace(".png", "_where.json"), "w")); K.finish(OUTB, STILL, SMP, FR or "1", .45, log)      # .45 = LOOK_01's light: average 36 of 255
