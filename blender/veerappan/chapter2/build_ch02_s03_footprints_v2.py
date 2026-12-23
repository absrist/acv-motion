"""CH02_S03_footprints: first light after a night of rain; 4 lines of shoe prints in deep mud go from the field into the trees (Mac, 2026-12-23).
Puddles, a broken twig, mist between the trunks. No people. Light: a cold dawn ahead, through the mist; one tube lamp of the village behind us.
Camera: glides forward 2.5 m, low over the prints, then lifts to the trees. 16 s."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch02_mac_common as K
from ch02_mac_common import *
import ch02_common as P
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[prints]", *a, flush=True)
rng = random.Random(812); nr = np.random.default_rng(812); C.reset(); M = P.materials()
M["mud"] = FB.photo_mat("ACV_path_mud", FB.pbr_paths("ACV_mud_lane_wet", FB.VIL), (1.7, 1.7, 1.7), coords="BOX", rough=(0.24, 0.62), bump=(0.16, 0.006), coat=(0, .3))      # v2 (PC, 23 Dec): finer and much flatter grain; at .45 it read as wrinkled leather
#   # box, so the print walls do not smear

# ---------------------------------------------------------------- the path: trodden mud, 4 lines of shoe prints, water standing in the low places
cx = lambda y: 0.10 + 0.22 * np.sin(np.asarray(y, float) * 0.33 + 0.4) + 0.012 * np.clip(y, 0, 40) ** 1.5
rs = np.random.RandomState(3); PH = rs.uniform(0, 6.28, (12, 2)); FQ = rs.uniform(.5, 3.6, (12, 2)) * rs.choice([-1, 1], (12, 2))
def hum(X, Y): return sum(.020 / (1 + abs(a) * .3 + abs(b) * .3) * np.sin(X * a + p) * np.cos(Y * b + q) for (a, b), (p, q) in zip(FQ, PH))
LAT = np.random.RandomState(17).uniform(-1, 1, (256, 256))
def noise(X, Y, f):                                               # smooth value noise, no pattern
    x, y = X * f + 91.7, Y * f + 37.3; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u ** 3 * (u * (u * 6 - 15) + 10), v ** 3 * (v * (v * 6 - 15) + 10); L_ = lambda a, b: LAT[a % 256, b % 256]
    return (L_(i, j) * (1 - u) + L_(i + 1, j) * u) * (1 - v) + (L_(i, j + 1) * (1 - u) + L_(i + 1, j + 1) * u) * v
def clods(X, Y):
    a, b = X * .87 - Y * .49, X * .49 + Y * .87; c, d = X * .36 + Y * .93, -X * .93 + Y * .36
    return .011 * noise(X, Y, 3.1) + .007 * noise(a, b, 7.3) + .0045 * noise(c, d, 16) + .0014 * noise(a, b, 35) + .0005 * noise(X, Y, 74)
STEPS = []
for li, off in enumerate((-.56, -.19, .20, .58)):                  # 4 people, each with their own stride, size and weight
    st, size, wt, y = rng.uniform(.66, .78), rng.uniform(.93, 1.08), rng.uniform(.85, 1.15), -1.6 + rng.uniform(0, .5); k = 0
    while y < 11.4:
        s_ = 1 if k % 2 else -1; o = off + .07 * math.sin(y * .7 + li * 2); slope = float(cx(y + .1) - cx(y - .1)) / .2
        STEPS.append((float(cx(y)) + o + s_ * .085 + rng.gauss(0, .015), y + rng.gauss(0, .02), -math.atan(slope) - s_ * rng.uniform(.06, .18), size, wt * rng.uniform(.8, 1.15), s_)); y += st * rng.uniform(.93, 1.06); k += 1
def prints(X, Y, Z):
    for x, y, a, sz, wt, s_ in STEPS:
        m = (np.abs(X - x) < .22) & (np.abs(Y - y) < .24)
        if not m.any(): continue
        dx, dy = (X[m] - x) / sz, (Y[m] - y) / sz; u = -dx * math.sin(a) + dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a); v = v - s_ * .012 * np.clip((u + .02) / .1, 0, 1)
        half = np.interp(u, [-.142, -.130, -.10, -.03, .06, .115, .138, .150], [0, .024, .034, .029, .047, .038, .022, 0]); d = np.maximum(np.abs(v) - half, np.abs(u - .004) - .146)    # below 0 = inside the sole
        press = np.clip(-d / .021 + .5, 0, 1); press = press * press * (3 - 2 * press); deep = wt * np.interp(u, [-.13, -.06, -.02, .06, .14], [.036, .034, .017, .028, .025])
        tread = .0050 * np.sin(u * 2 * math.pi / .023 + 5 * v) * np.clip((-d - .012) / .008, 0, 1) * (np.abs(u + .015) > .03)
        rim = .011 * wt * np.exp(-((d - .016) / .013) ** 2) * (1 + .5 * np.sin(u * 60 + x * 9))
        rim = rim * np.clip((Z[m] + .030) / .012, 0, 1)          # soft mud under water keeps no rim
        flat = Z[m] * (1 - .55 * press) - deep * press + rim; Z[m] = flat + tread * np.clip((flat + .030) / .008, 0, 1)      # v2: no tread under water; its ridges stood out of the water as white bars
    return Z
def Hp(X, Y):
    d = np.abs(X - cx(Y)); base = hum(X, Y) * 1.1 + clods(X, Y) + .006 - .018 * np.exp(-(d / .8) ** 2) + .15 * np.clip((d - .95 - .12 * np.sin(Y * 2.1) - .06 * np.sin(Y * 5.7 + X * 4)) / .7, 0, 1) ** 1.2
    return prints(X, Y, base)
def Hl(X, Y): d = np.abs(X - cx(Y)); return hum(X, Y) - .07 + .24 * np.clip((d - .80 - .14 * np.sin(Y * 2.7 + X) - .08 * np.sin(Y * 6.1)) / .8, 0, 1) + .25 * np.clip((Y - 14) / 30, 0, 1)
near, Fn = C.terrain("ACV_path_near", -1.7, 2.0, -1.2, 4.4, (800, 1200), Hp, M["mud"])            # 5 mm where the prints are close to the lens
mid_, Fp = C.terrain("ACV_path", -1.9, 2.4, -1.8, 11.8, (480, 1500), lambda X, Y: Hp(X, Y) - .10 * ((X > -1.65) & (X < 1.95) & (Y > -1.15) & (Y < 4.35)), M["mud"]); far, Fl = C.terrain("ACV_floor", -60, 60, -6, 90, (620, 560), Hl, M["leaves"])
C.plane("ACV_puddles", -2.4, 3.0, -1.8, 13, -.040, M["water"])
gz = lambda x, y: float(max(C.ground_z(Fl, np.array([x]), np.array([y]))[0], C.ground_z(Fn, np.array([x]), np.array([y]))[0] if -1.65 < x < 1.95 and -1.15 < y < 4.35 else C.ground_z(Fp, np.array([x]), np.array([y]))[0] if -1.8 < x < 2.3 and -1.7 < y < 11.7 else -9))
log("mud", len(STEPS), "prints")

# ---------------------------------------------------------------- a broken twig someone stepped on, a few wet leaves
tw = M["pole"]
def twig(n, pts, r):
    o = K.tube("ACV_twig_" + n, pts, r, tw, 2); q = o.data.splines[0].points
    for i, p in enumerate(q): p.radius = 1 - .45 * i / (len(q) - 1)
tx, ty = .52, 1.55; g0 = gz(tx, ty)
twig("a", [(tx - .30, ty - .10, g0 + .030), (tx - .20, ty - .06, g0 + .022), (tx - .09, ty - .035, g0 + .020), (tx, ty, g0 + .028)], .0085); twig("b", [(tx + .005, ty + .008, g0 + .045), (tx + .08, ty + .085, g0 + .030), (tx + .17, ty + .17, g0 + .036), (tx + .27, ty + .20, g0 + .05)], .0078)
twig("c", [(tx - .16, ty - .05, g0 + .03), (tx - .20, ty + .03, g0 + .05), (tx - .27, ty + .08, g0 + .045)], .0036); twig("d", [(tx + .13, ty + .13, g0 + .04), (tx + .15, ty + .05, g0 + .055), (tx + .21, ty + .01, g0 + .05)], .0034)
for i in range(5): a = rng.uniform(-.6, .6); twig(f"split{i}", [(tx, ty, g0 + .030), (tx + .022 * math.cos(a) + .004, ty + .022 * math.sin(a), g0 + .034 + .010 * rng.random())], .0016)
leafm = [grain(solid(f"ACV_wet_leaf_{i}", c, 0.32), 80, 0.3, 0.001) for i, c in enumerate(("#4d524e", "#6c716c", "#353a37"))]
for i in range(70):
    y = rng.uniform(-.8, 8.5); x = float(cx(y)) + rng.gauss(0, .75); L_, W_ = rng.uniform(.05, .09), rng.uniform(.020, .032); v = [(-L_ / 2, 0, .004), (-L_ / 5, W_ / 2, .003), (L_ / 5, W_ / 2.2, .003), (L_ / 2, 0, .008), (L_ / 5, -W_ / 2.2, .003), (-L_ / 5, -W_ / 2, .003), (0, 0, 0)]
    o = K.mesh("ACV_wet_leaf", v, [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], rng.choice(leafm)); o.location = (x, y, max(gz(x, y), -.040) + .003); o.rotation_euler = (rng.gauss(0, .1), rng.gauss(0, .1), rng.uniform(0, 6.28))

# ---------------------------------------------------------------- the trees: single trunks against the mist, the forest closing behind them
TP = C.tree_protos()
on = lambda x, y, w: abs(x - float(cx(y))) < w
P.forest(Fl, 58, (-14, 15, 9.0, 24), lambda x, y: not on(x, y, 1.5), seed=11, scale=(4.6, 7.6), kinds=(0, 1, 2, 3, 4), TP=TP)
P.forest(Fl, 700, (-45, 45, 31, 75), lambda x, y: not on(x, y, 1.0), seed=12, scale=(6.0, 10.0), TP=TP)
P.forest(Fl, 70, (-14, 15, 7.5, 18), lambda x, y: not on(x, y, 2.5), seed=13, scale=(1.2, 2.2), kinds=(5, 5, 5, 1), TP=TP)
P.forest(Fl, 26, (-9, 9, 3.5, 8), lambda x, y: not on(x, y, 2.2), seed=14, scale=(.8, 1.2), kinds=(5,), TP=TP)
for i in range(55):                                               # thin bare stems
    y = rng.uniform(7, 19); x = rng.uniform(-9, 10)
    if on(x, y, 1.1): continue
    h = rng.uniform(2.5, 5.5); lx = rng.gauss(0, .4); z0 = gz(x, y) - .05; twig(f"stem{i}", [(x + lx * t ** 1.4 + .04 * math.sin(5 * t + i), y + .2 * t, z0 + h * t) for t in np.linspace(0, 1, 8)], rng.uniform(.014, .035))
try:
    ms.scatter("Dry Grass", 260, area=(-7, -1, -1.35, 8), seed=4, lod=1, scale=(0.5, 1.1)); ms.scatter("Dry Grass", 260, area=(1.75, -1, 8, 8), seed=6, lod=1, scale=(0.5, 1.1))
    ms.add_model("Forest Rock", (-1.75, 4.9, gz(-1.75, 4.9)), rot_z=70, scale=0.5); ms.add_model("Fallen Tree", (4.3, 9.5, gz(4.3, 9.5)), rot_z=35, scale=0.9)
except Exception as e: log("grass", e)
log("forest")

# ---------------------------------------------------------------- light: a cold dawn ahead of us; the wet mud mirrors it
C.light("dusk", key_energy=1.0, key_rot=(-64, 0, 14), world_strength=2.5, haze=((0, 26, 4), (90, 60, 10), .005))
sky = P.area("ACV_dawn", (.8, 9.0, 4.4), (.2, 1.2, 0), (10, 6), 400, (.78, .92, .93)); sky.visible_volume_scatter = False; sky.visible_glossy = True
rc = bpy.data.collections.new("ACV_dawn_on"); [rc.objects.link(o) for o in bpy.data.objects if o.name.startswith(("ACV_path", "ACV_floor", "ACV_puddles", "ACV_twig", "ACV_wet_leaf")) and "stem" not in o.name]; sky.light_linking.receiver_collection = rc      # only the wet ground mirrors the dawn, not the leaves next to it
K.lamp("ACV_village_tube", "POINT", (-3.2, -7.5, 3.6), 130, CYAN, shadow_soft_size=.25)
P.mist_cards((.12, -.9, .42), (-.15, 8, .42), ((11.5, .26, .48, 3.0), (15.5, .38, .60, 4.6), (21.0, .50, .70, 7.0), (30.0, .66, .92, 15.0)))
log("recolour", RC.recolour(subjects=[], warm=[], keep=["ACV_beam_haze", "ACV_puddle", "ACV_mist", "ACV_key", "ACV_dawn", "ACV_village"]))
log("grass greyed", P.grey_leaves())
RC.green_leaves(.5)      # user, 23 Dec: half green in the trees, "lets use the same tone"
C.camera_move("camA", (.05, -.95, .82), (.30, 1.55, .72), (.12, .95, -.02), (.42, 8.0, 1.35), 28.0, focus=(.35, 2.6, .0), fstop=4.0, frames=FRAMES, mid=(.16, .45, .66))
fo = bpy.data.objects["camA_focus"]; fo.keyframe_insert("location", frame=190); fo.location = (.4, 7.5, 1.0); fo.keyframe_insert("location", frame=360); bpy.data.cameras["camA"].clip_start = .03
bpy.context.scene.frame_set(1); K.finish(OUTB, STILL, SMP, FR, 1.0, log)
