"""CH03_S13_court: "a court in Mysuru", 19 August 2000, morning, from far (Mac, 2026-12-24). Low buildings with long tiled roofs round small yards among big trees, behind a wide road. 1 lit verandah. A tree in front.
That this training centre was the court is OUR READING, so it's far off: no name board, no pillars, nobody."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[court]", *a, flush=True)
rng = random.Random(2000); C.reset(); M = P.materials(); tl = Q.tiles()
lime = photo_grey("ACV_court_wall", "white_plaster_02", "#989c95", "#c4c6bd", (.8, .96), .3); Q.rain(lime, .32); road = photo_grey("ACV_road_tar", "asphalt_02", "#454947", "#747874", (.4, .85), .3); earth = photo_grey("ACV_yard_earth", "dry_ground_01", "#666a63", "#a2a499", (.85, .98), .3, nstr=.8); low = photo_grey("ACV_low_wall", "beige_wall_001", "#7a7e78", "#a8aba2", (.8, .96), .5); Q.rain(low, .4, .9)
def H(X, Y): return .12 * Q.fbm(X, Y, 16, 3, 3) * np.clip((Y - 13.5) / 3, 0, 1) + np.where(Y < -1, .10 * Q.fbm(X, Y, 4, 3, 5), 0) - .02
g, FLD = C.terrain("ACV_yard", -150, 160, -40, 260, (520, 480), H, earth); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
C.uv_metres(C.box("ACV_road_strip", (0, 6.2, 0), (330, 12.4, .10), road, .01)); [C.box("ACV_kerb", (0, y, .08), (330, .22, .22), low, .02) for y in (-.1, 12.6)]
for i in range(48):
    x = -118 + 5 * i
    if 4 < x < 13: continue                                       # the way in, no gate, no board
    C.box("ACV_low_wall", (x, 15.2, .62), (4.98, .28, 1.30), low, .02); C.box("ACV_low_wall_cap", (x, 15.2, 1.31), (4.99, .40, .10), low, .02)
R = [(-24, 40, .0, 40, 3.6, 2.8, 2.2), (22, 41, .02, 34, 3.6, 2.7, 2.2), (-43, 60, math.pi / 2, 30, 3.5, 2.6, 0), (-2, 60, math.pi / 2, 30, 3.5, 2.6, 0), (39, 61, math.pi / 2, 30, 3.5, 2.6, 0), (-24, 80, 0, 42, 3.8, 3.0, 2.2), (22, 81, .01, 36, 3.8, 3.0, 2.2), (-66, 100, .03, 40, 4.0, 3.0, 0), (6, 112, -.02, 58, 4.2, 3.2, 0), (74, 96, .04, 40, 4.0, 3.0, 0)]
for i, (x, y, yw, L_, h, rs, vr) in enumerate(R): Q.tiled_range(f"ACV_court_{i}", x, y, yw, L_, 8.4, h + .3, rs, lime, tl, gz(x, y) - .1, over=.7, verandah=vr, openings=[(-L_ / 2 + 2.6 + 3.6 * q, 1.0 if q % 3 else 1.25, 1.0 if q % 3 else .15, 1.35 if q % 3 else 2.2) for q in range(int(L_ / 3.6))])
for q in range(3): lx = 13.5 + 6.5 * q; K.lamp("ACV_verandah_lamp", "POINT", (lx, 41 - 4.2 - 1.3, 2.75), 150, SODIUM, shadow_soft_size=.12); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, segments=16, ring_count=10, location=(lx, 41 - 4.2 - 1.3, 2.75)); o = bpy.context.object; o.name = "ACV_verandah_bulb"; o.data.materials.append(bpy.data.materials.get("ACV_verandah_bulb") or emit("ACV_verandah_bulb", "#ff9a4a", 30)); o.visible_shadow = False
log("buildings")
HB = [(x, y, (L_ / 2 + 3) if abs(yw) < 1 else 8, 9 if abs(yw) < 1 else L_ / 2 + 3) for x, y, yw, L_, *_ in R]; free = lambda x, y: all(abs(x - a) > w + 1 or abs(y - b) > d + 1 for a, b, w, d in HB)
TP = C.tree_protos(); P.forest(FLD, 34, (-80, 80, 19, 98), lambda x, y: free(x, y) and not (0 < x < 17 and y < 36) and (y > 34 or abs(x) > 34), seed=61, scale=(10, 16), kinds=(0, 1, 2), TP=TP); P.forest(FLD, 520, (-148, 158, 124, 255), lambda x, y: True, seed=62, scale=(12, 20), kinds=(0, 1, 2, 3), TP=TP); P.forest(FLD, 90, (-140, 150, 100, 124), free, seed=63, scale=(11, 17), kinds=(0, 1, 2), TP=TP); P.forest(FLD, 110, (-80, 80, 16.2, 34), lambda x, y: not 2 < x < 15, seed=64, scale=(.8, 1.7), kinds=(5,), TP=TP)
PP = Q.palms(); Q.put("ACV_palms", PP, [(x, y, -.1, rng.randrange(len(PP.objects)), rng.uniform(.9, 1.15)) for x, y in ((-22, 60), (18, 62), (57, 74), (-60, 74), (-12, 95), (33, 100))], 4)
bk = M["pole"]; fr_ = []; FT = []                               # the tree in front, near us: a real trunk and boughs, its crown made of many small sprays
for (tx, ty, th, sd) in ((-12.6, -12, 12.5, 1), (30, -4, 12, 2)):
    rr = random.Random(sd); fr_.append(([(tx + .25 * math.sin(3 * t + sd), ty + .1 * t, th * .62 * t - .1) for t in np.linspace(0, 1, 9)], .40, .24, 14)); top = Vector((tx + .25 * math.sin(3 + sd), ty + .1, th * .62 - .15))
    for i in range(15):
        a = 6.283 * i / 15 + rr.gauss(0, .2); L_ = rr.uniform(3.6, 7.2); up = rr.uniform(.18, .85); s0 = top - Vector((0, 0, rr.uniform(0, 2.2))); pt = [s0 + Vector((math.cos(a) * L_ * t, math.sin(a) * L_ * t, L_ * up * t - 1.1 * t * t * (1 - up))) for t in np.linspace(0, 1, 7)]; fr_.append(([tuple(p) for p in pt], .13, .03, 7))
        for p in pt[2:]:
            for _ in range(7): FT.append((p.x + rr.gauss(0, .75), p.y + rr.gauss(0, .75), p.z + rr.gauss(-.35, .55), rr.choice((4, 5, 5)), rr.uniform(.9, 1.7)))
Q.tubes("ACV_front_tree", fr_, bk); Q.put("ACV_front_leaves", TP, FT, 8)                                         # the tree in front: its crown hangs into the top of the picture
log("trees")
Q.sky((.22, .31, .33), (.62, .68, .66), .72, .5); Q.sun(3.4, 21, 72, 1.2, (1.0, .93, .84))                                       # about 8 in the morning, from the right
log("recolour", RC.recolour(subjects=[], warm=["ACV_verandah_lamp"], warm_emit=["ACV_verandah_bulb"], sat=.14, support_dim=.95, keep=["ACV_sun"])); P.grey_leaves(); RC.green_leaves(.5)
Q.air([m for m in bpy.data.materials if m.name != "ACV_verandah_bulb"], 45, 300, .66, (.50, .57, .56), .62)
C.camera_move("camA", (-8, -30, 7.2), (-1, -27.5, 7.6), (4, 45, 3.6), (8, 45, 3.4), 35, frames=FRAMES); bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "190", .25, log)
