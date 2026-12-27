"""A tiny house and 1 tree on a wide bright field (PC, 27 Dec 2026): X S06. "He'd even talked about giving it all up, she said. For a farm, far away." Nobody.
We begin at the forest's edge with the open field, and back away from it into the trees: trunk after trunk comes in from the sides, until the farm is a small bright window in the dark.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python farm_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "240"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[farm]", *a, flush=True); random.seed(6); P.R.seed(6); C.reset(); M = P.materials(); rs = random.Random(6); HX, HY = 1.6, 58.0
H = lambda X, Y_: .55 * SS((-Y_ + 1.5) / 5) + .9 * Q.fbm(X, Y_, 42, 2, 5) * SS((Y_ - 6) / 20) * SS((np.hypot(X - HX, Y_ - HY) - 9) / 10) + .06 * Q.fbm(X, Y_, 2.6, 3, 9) + .5 * Q.fbm(X, Y_, 15, 2, 6) * SS((-Y_ - 1) / 7) + 3.2 * SS((Y_ - 95) / 70)
fld = Q.photo_grey("ACV_field", "gravelly_sand", "#77704d", "#b3a778", (.9, 1), .8, nstr=.6); _, FF = C.terrain("ACV_field", -170, 170, -1.5, 260, (520, 560), H, fld); _, FW = C.terrain("ACV_forest_floor", -50, 50, -40, 2.6, (560, 360), lambda X, Y_: H(X, Y_) + .015 - .10 * SS((Y_ + .2 + .9 * Q.fbm(X, Y_, 2.2, 3, 3)) / 1.6), leaf_floor(dark="#2d2e27", light="#5f5b4a")); gf, gw = gz_of(FF), gz_of(FW); gz = lambda x, y: gf(x, y) if y > 1.2 else gw(x, y); log("land")
# ---------------------------------------------------------------- the farm: 1 small house, 1 round tree, a low fence, a track that leads there
wall = Q.photo_grey("ACV_farm_wall", "painted_plaster_wall", "#b4ad9c", "#d9d3c2", (.8, .95), .5, nstr=.4); wood = Y.grain_wood("ACV_farm_wood", "#4b463d", "#8b8374", "z", rough=(.6, .9)); tile = Q.tiles(); hz = gz(HX, HY); Q.tiled_range("ACV_farm_house", HX, HY, math.radians(8), 7.6, 4.8, 2.6, 1.5, wall, tile, z=hz - .02, over=.55, openings=[(1.9, .85, 1.0, .9), (-1.2, .95, .0, 2.0)], wood=wood, verandah=1.6)
TP, LF = woods(.56); C.scatter("ACV_farm_tree", TP, [HX - 9.4], [HY + 3.0], [1], [1.0], [1.2], [gz(HX - 9.4, HY + 3) - .2]) if False else T.plant("ACV_wood_farm", LF, [(HX - 9.0, HY + 2.6, 1, 8.2)], gz, .15, .03, seed=4, feet=False)
trk = earth_mat("ACV_farm_track", dark="#7a7156", light="#a79c7d"); tx = lambda y: .35 + (HX - 1.4) * SS((y - 6) / 46) + 2.6 * np.sin(np.asarray(y, float) * .085) * SS((y - 3) / 10) * SS((HY - 3 - y) / 12); patch("ACV_farm_track", (-6, 9, -17, HY - 3.2), (220, 1080), H, trk, lambda X, Y_: 1 - SS((np.abs(X - tx(Y_)) - .55 + .12 * SS((2 - Y_) / 4) + (.3 + .25 * SS((2 - Y_) / 4)) * Q.fbm(X, Y_, 1.6, 3, 5)) / .4), up=.026)      # it runs on under our feet into the forest: no edge where the field begins
for x in np.arange(-15, 17, 2.4): z = gz(x, HY - 9); C.cyl("ACV_farm_post", (x, HY - 9, z - .2), (x + rs.uniform(-.05, .05), HY - 9, z + 1.0), .045, wood, seg=8)
for h in (.45, .85): K.tube("ACV_farm_rail", [(x, HY - 9, gz(x, HY - 9) + h + rs.uniform(-.03, .03)) for x in np.arange(-15, 17, 2.4)], .02, wood, 2)
GP = tuft_protos(("#a39c66", "#c2b67c"), 1, (.12, .40)); xy = []
for _ in range(95000):
    y = 1.0 + 70 * rs.random() ** 1.9; x = rs.uniform(-1, 1) * (6 + y * .75)
    if abs(x - float(tx(y))) > .7 + .3 * rs.random() and rs.random() < .55 + .45 * float(Q.fbm(x, y, 3.0, 2, 8)) and not (abs(x - HX) < 5.5 and abs(y - HY) < 5): xy.append((x, y))
xy += [(x, y) for x, y in ((rs.uniform(-9, 9), rs.uniform(-.5, 1.7)) for _ in range(2600)) if abs(x - .35) > .75 + .35 * rs.random()]; tufts("ACV_grass", GP, xy, gz, 12, (.6, 1.4)); far_woods(TP, gz, 420, (-165, 165, 112, 250), lambda x, y: True, big=(8, 13), small=(2, 3.4))
# ---------------------------------------------------------------- the forest we back into: rows of trunks on both sides of our way, dark
ROW = []; y = -.6; k = 0
while y > -25:
    for s in (-1, 1): d = 1.55 + .045 * (-y) + rs.random() ** 1.5 * 1.3; ROW.append((s * d + .10 * math.sin(y), y + rs.uniform(-.5, .5), rs.choice((0, 1, 2)), rs.uniform(10, 12.5)))
    y -= rs.uniform(1.7, 2.5)
T.plant("ACV_wood_row", LF, ROW, gz, .15, .08, seed=8); T.plant("ACV_wood_edge", LF, [(-4.3, -1.2, 2, 5.4), (4.6, -1.8, 0, 5.8), (-6.4, .2, 1, 6.4), (6.9, .0, 2, 6.2), (-3.9, -6.2, 1, 5.6), (4.2, -7.4, 2, 5.8), (-9.4, .4, 0, 6.8), (10.2, .6, 1, 6.6)], gz, .15, .10, seed=11, feet=False); IN = []
for _ in range(4000):
    x, y = rs.uniform(-24, 24), rs.uniform(-34, -.8)
    if abs(x) > 4.0 and all((x - a) ** 2 + (y - b) ** 2 > 2.3 ** 2 for a, b, *_ in IN): IN.append((x, y, rs.choice((0, 1, 2)), rs.uniform(9.5, 12.5)))
    if len(IN) >= 90: break
T.plant("ACV_wood_in", LF, IN, gz, .15, .10, seed=5); T.plant("ACV_wood_bush", LF, [(x, y, 5, h) for x, y, h in ((-2.9, -.2, .9), (3.0, -.7, 1.0), (-3.4, -3.2, 1.2), (3.6, -4.2, 1.3), (-2.8, -6.6, 1.0), (3.0, -8.0, 1.1), (-3.6, -10.0, 1.4), (3.5, -11.8, 1.3))], gz, .18, .05, .85, seed=3, feet=False); GP2 = tuft_protos(("#4d5240", "#5f5b45"), 2, (.08, .28)); tufts("ACV_grass_in", GP2, [(x, y) for x, y in ((rs.uniform(-7, 7), rs.uniform(-15, .8)) for _ in range(9000)) if abs(x) > .7 and rs.random() < .2 + .7 * float(Q.fbm(x, y, 1.6, 2, 8))], gz, 13, (.5, 1.1))
# ---------------------------------------------------------------- light: a bright hazy afternoon outside, hardly any of it reaches us
m = mood("day", low=(.80, .80, .70), top=(.40, .52, .54), soft=.45, sky=E("SKY", ".62"), sun=E("KEY", ".3"), a0=24, a1=260, am=.86, mist=.88, exp=E("EXP", ".30")); s = Q.sun(E("SUN", "4.4"), 36, -128, 1.5, (1.0, .86, .62)); s.name = "ACV_sun_hard"; Y0, Y1 = E("Y0", "1.9"), E("Y1", "-13.5"); ks = []
C.box("ACV_nair_lid", (0, -22, 13.5), (90, 44.5, .2), solid("ACV_nair_lid", "#05080a", 1), 0); bpy.data.objects["ACV_nair_lid"].visible_camera = False      # the closed roof of leaves over us: it only keeps the sky's light out
for t in np.linspace(0, 1, 11): y = Y0 + (Y1 - Y0) * t; ks.append((t, (.10 + .05 * math.sin(3 * t), y, 1.52 + gz(0, y) * (1 - .3 * t)), (HX - .7, HY, 2.6 + hz), (HX, HY - 3, 2)))
fly(ks, 34, 6.3, r=.22); m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .55), dim(("ACV_trunk",), .5)); done(m, ["ACV_farm"], ["ACV_sun"], ["ACV_sun", "ACV_field"], ARGS, log, sat=.40, ssat=.55, green=.5, coat=.02, leaves=(.35, .95))
