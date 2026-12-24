"""CH03_S08_jail-wall v4 (24 Dec): v3 (approved, "Yes, render them") with its seasons: the sky, the light and the ground change, the wall stays. 4K stills from the first frame. the look of the approved court. 1 long plain wall, 3 simple palms, 5 bushes, the roofs behind it, mist. No grass, no stones, 1 calm texture on each thing. The camera is higher and looks a little down.
SEASON=evening|rain|winter|dry. No sign, no camera, no tower, no wire. The jail's real look in 2000 isn't known: only the plain wall is told."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); SHOT = os.environ.get("SHOT", "wall"); SEASON = os.environ.get("SEASON", "evening"); log = lambda *a: print("[jail]", SHOT, *a, flush=True)
rng = random.Random(1996); C.reset(); M = P.materials(); WH, WT = 5.6, .55; BZ = 1.25                                          # wall height, thickness; its foot stands on a 1.25 m bank
wall = photo_grey("ACV_jail_wall", "white_plaster_02", "#8f938c", "#b9bbb2", (.8, .96), .22, nstr=.7)
cop = photo_grey("ACV_jail_coping", "concrete_wall_006", "#4f5450", "#8a8e87", (.75, .96), .5, nstr=1.0); tl = Q.tiles(); lime = photo_grey("ACV_range_wall", "white_plaster_02", "#8b8f89", "#b9bcb4", (.8, .96), .3)
road = photo_grey("ACV_road_tar", "asphalt_02", "#404441", "#6d716c", (.55, .9) if SEASON != "rain" else (.06, .34), .35); EA = dict(evening=("#66645a", "#918d7e", (.86, .97)), rain=("#33342f", "#565449", (.30, .62)), winter=("#55574d", "#7a7b70", (.82, .96)), dry=("#6b665c", "#8f887a", (.90, .99)))[SEASON]; earth = photo_grey("ACV_bank_earth", "gravelly_sand", EA[0], EA[1], EA[2], .30, nstr=.9)
assert SHOT == 'wall'; GX = 1e5; GAP = 2.75                                             # the gate stands at x = 60, far outside the wall shot
def H(X, Y):
    b = np.clip((Y + 9.5) / 7.0, 0, 1); b = b * b * (3 - 2 * b) * BZ; gate = np.clip(1 - np.abs(X - GX) / 7, 0, 1); gate = np.clip(gate * 2.4, 0, 1); b = b * (1 - gate) + gate * np.clip((Y + 9.8) / 4, 0, 1) * .22
    return b + (.05 * Q.fbm(X, Y, 6, 3, 3) + .16 * Q.fbm(X, Y, 14, 2, 4)) * np.clip((Y + 11.2) / 2.5, 0, 1) * np.clip((np.abs(X - GX) - 4.2) / 3, .04, 1) + np.where(Y < -19, .10 * Q.fbm(X, Y, 3, 3, 5) + .06, 0) - .03
g, FLD = C.terrain("ACV_bank", -90, 130, -60, 90, (760, 420), H, earth); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
C.uv_metres(C.box("ACV_road_strip", (20, -14.9, -.065), (220, 7.4, .14), road, .01))
for s, (a, b) in enumerate(((-85, 128),)):
    n = int((b - a) / 14)
    for i in range(n):                                            # panels of the wall, each with a plain buttress line: old masonry, a little uneven
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; dz = rng.uniform(-.03, .03); C.box("ACV_jail_wall", ((x0 + x1) / 2, 0, BZ - .8 + (WH + .8) / 2 + dz), (x1 - x0 + .01, WT, WH + .8), wall, .015); C.box("ACV_jail_foot", ((x0 + x1) / 2, 0, BZ - 1.55), (x1 - x0 + .01, WT + .10, 1.7), cop, .015); C.box("ACV_jail_buttress", (x0, -.16, BZ - .8 + (WH + .3) / 2), (.80, WT + .30, WH + .3), wall, .03); C.box("ACV_jail_coping", ((x0 + x1) / 2, 0, BZ + WH + .07 + dz), (x1 - x0 + .02, WT + .30, .17), cop, .03)
log("wall")
for i, (x, y, L_, h, rs, yw) in enumerate(((-34, 15, 44, 9.2, 3.8, .02), (14, 17, 40, 8.8, 3.6, -.02), (-8, 38, 52, 10.6, 4.4, .0), (52, 40, 46, 10.4, 4.2, .03), (-66, 42, 40, 10.8, 4.4, -.03))): Q.tiled_range(f"ACV_range_{i}", x, y, yw, L_, 10.5, h, rs, lime, tl, BZ, over=1.1)
leaf = Y.leaf_mat("ACV_leaf_palm", "#5f6d50", "#7f8d6a"); bark = photo_grey("ACV_ptrunk", "concrete_wall_008", "#5d5f58", "#8f9088", (.8, .96), .6)
for i, (x, y, h_, sd) in enumerate(((-22.5, 5.2, 11.6, 3), (-2.5, 6.4, 12.6, 8), (13.0, 5.4, 11.2, 5))): o = T.palm(f"ACV_palm_{i}", leaf, bark, h_, 13, sd); o.location = (x, y, BZ); o.rotation_euler.z = sd
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_far_trees", LF, [(-46, 58, 0, 17), (-24, 62, 2, 18), (4, 60, 4, 17), (30, 64, 0, 19), (58, 60, 1, 18), (88, 66, 2, 19)], lambda x, y: BZ, .3, .05, seed=5)
T.plant("ACV_wall_bushes", LF, [(-25.0, -3.6, 5, 2.0), (-14.6, -2.6, 5, 2.5), (-12.0, -3.4, 5, 1.6), (3.0, -2.8, 5, 2.4), (19.0, -3.0, 5, 2.6)], gz, .12, .04, .5, seed=6, feet=False)
if True:
    log("plants")
    SK = dict(evening=((.10, .165, .175), (.44, .50, .48), 1.0, (3.8, 12, 214, 2.0, (1.0, .82, .62))), rain=((.24, .28, .29), (.34, .38, .39), .95, (.25, 60, 200, 40, MOON)), winter=((.15, .21, .22), (.46, .52, .51), .85, (2.3, 21, 158, 2.5, (1.0, .92, .82))), dry=((.20, .25, .25), (.52, .53, .48), .80, (3.4, 56, 232, .8, (1.0, .88, .70))))[SEASON]
    Q.sky(SK[0], SK[1], SK[2], .5); e, el, az, an, cl = SK[3]; sn = Q.sun(e, el, az, an, cl)
    if SEASON == "evening":                                       # tall trees across the road, behind us: the last sun reaches only the wall's top, the roofs and the palms
        dt = 44 / math.cos(math.radians(az - 180)); h_ = BZ + WH * .62 + dt * math.tan(math.radians(el)); V = []; xs = np.linspace(-190, 60, 500); top = h_ + 1.3 * Q.fbm(xs, xs * 0, 16, 5, 12); V = [(x, -44, 0) for x in xs] + [(x, -44, z) for x, z in zip(xs, top)]; n = len(xs)
        o = K.mesh("ACV_tree_shade", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], solid("ACV_shade", "#202020", 1.0)); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    log("recolour", RC.recolour(subjects=[], warm=["ACV_sun"] if SEASON in ("evening", "dry", "winter") else [], sat=.14, support_dim=.95, keep=["ACV_sun"] + (["ACV_bank"] if SEASON == "dry" else []))); P.grey_leaves(.3, .95); Q.green(dict(rain=.6, dry=.28).get(SEASON, .5))
    Q.air([m for m in bpy.data.materials], 32, 118, dict(winter=.95, dry=.80).get(SEASON, .90), SK[1], SK[2])
    C.camera_move("camA", (-37, -25.5, 7.6), (-33.4, -25.0, 7.4), (-10.5, 0, 5.3), (-7.6, 0, 5.3), 30, frames=FRAMES); EXPO = dict(rain=.15, winter=.0, dry=-.05).get(SEASON, .1); DEF = "start,end"
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or DEF, EXPO, log)
