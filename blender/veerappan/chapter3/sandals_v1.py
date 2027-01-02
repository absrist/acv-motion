"""Chapter III, 15:05 in version 8: "66 people, killed in shoot-outs with the task force." "It calls 36 of those deaths suspicious." (PC, 2 Jan 2027). User: "Instead of the dots, use something else here."
66 pairs of worn slippers on bare earth, 11 in a row, 6 rows. The evening sun reaches 36 of them (the 6 columns on the left); 30 stay in the shadow of a wall. Counted, not scattered: 6 x 6 and 5 x 6. Nobody, no blood, no name.
  FB1_RES=960x540 blender -b --factory-startup -y --python sandals_v1.py -- <out.blend> <still.png> <samples> 1"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [os.path.join(VEER, k) for k in ("chapter6", "chapter3", "chapter2", "flashback")]
from kit6 import *
import numpy as np
from mathutils import Vector
ARGS = K.args(); log = lambda *a: print("[sandals]", *a, flush=True); random.seed(66); C.reset(); M = P.materials(); rs = random.Random(66); P.R.seed(66); E = lambda k, d: float(os.environ.get(k, d))
DX, DY = .60, .66; NX, NY = 11, 6; X0 = -DX * (NX - 1) / 2; GAP = .34      # a little more air between the 6th and the 7th column: there the shadow begins
# ---------------------------------------------------------------- bare earth, trodden flat, small stones
earth = Q.photo_grey("ACV_sd_earth", os.environ.get("EARTH", "dry_ground_01"), "#2b2a26", "#67635a", (.86, .98), E("ESC", ".34"), nstr=.5)
n = 420; xs, ys = np.linspace(-9, 9, n), np.linspace(-5, 13, n); XX, YY = np.meshgrid(xs, ys, indexing="ij"); ZZ = .034 * Q.fbm(XX, YY, 3.2, 4, 3) + .010 * Q.fbm(XX, YY, .6, 4, 5)
me = bpy.data.meshes.new("ACV_sd_ground"); me.from_pydata(np.stack([XX, YY, ZZ], -1).reshape(-1, 3).tolist(), [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(earth); g = bpy.data.objects.new("ACV_sd_ground", me); C.col().objects.link(g)
def gz(x, y): i, j = (x + 9) / 18 * (n - 1), (y + 5) / 18 * (n - 1); a, b = int(i), int(j); u, v = i - a, j - b; return float(ZZ[a, b] * (1 - u) * (1 - v) + ZZ[a + 1, b] * u * (1 - v) + ZZ[a, b + 1] * (1 - u) * v + ZZ[a + 1, b + 1] * u * v)
# ---------------------------------------------------------------- 66 pairs
RUB = [solid(f"ACV_sd_rubber{i}", c, .62) for i, c in enumerate(("#8a8778", "#5d6a68", "#77695a", "#a29b88", "#4d5654", "#6e5a4c"))]; STR = [solid(f"ACV_sd_strap{i}", c, .5) for i, c in enumerate(("#1b1d1d", "#26302f", "#3b2d25", "#20282b"))]; cnt = [0, 0]
for i in range(NX):
    for j in range(NY):
        k = i * NY + j; x = X0 + DX * i + (GAP / 2 if i > 5 else -GAP / 2) + rs.uniform(-.045, .045); y = DY * j + rs.uniform(-.05, .05); M2 = dict(M); M2["rubber"], M2["black"] = rs.choice(RUB), rs.choice(STR); P.slippers(k, x, y, math.radians(180 + rs.uniform(-11, 11)), M2, gz(x, y) + .003); cnt[i > 5] += 1; sc_ = rs.uniform(.92, 1.10) * (.86 if rs.random() < .16 else 1)
        for o in [o for o in bpy.data.objects if o.name.startswith((f"ACV_slipper_{k}_", f"ACV_slipper_strap_{k}_"))]: o.location.x = x + (o.location.x - x) * sc_; o.location.y = y + (o.location.y - y) * sc_; o.scale = (sc_ * 1.06, sc_ * 1.06, sc_ * 1.2)
log("pairs in the light / in the shadow:", cnt); assert cnt == [36, 30]
st = solid("ACV_sd_stone", "#6b665b", .9)
for i in range(260):
    x, y = rs.uniform(-7, 7), rs.uniform(-3, 8); r_ = rs.uniform(.006, .020); o = Y.ell(f"ACV_sd_st{i}", (x, y, gz(x, y) + r_ * .25), (r_ * rs.uniform(1, 1.6), r_, r_ * .6), st, 9, 6); o.rotation_euler.z = rs.uniform(0, 3)
# ---------------------------------------------------------------- light: a low sun from the left behind; a wall (out of the picture, on the right) keeps 30 pairs in its shadow
az, el = E("AZ", "-66"), E("EL", "19"); Q.sky((.16, .22, .225), (.30, .36, .35), E("SKY", ".55"), 1.0); Q.sun(E("SUN", "5.5"), el, az, 1.1, (1.0, .82, .58)); d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))      # towards the sun
xb = X0 + DX * 5.5      # the border on the ground, between column 6 and 7
H_ = 3.0; k_ = H_ / d.z; yh = d.y * k_; xh = d.x * k_; V_ = [(xb + xh, -12 + yh, H_), (xb + xh, 22 + yh, H_), (xb + xh + 26, 22 + yh, H_), (xb + xh + 26, -12 + yh, H_)]; me = bpy.data.meshes.new("ACV_sd_shade"); me.from_pydata(V_, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("ACV_sd_shade", me); C.col().objects.link(o); me.materials.append(solid("ACV_sd_black", "#050606", 1)); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
# ---------------------------------------------------------------- camera
c0, l0, lens = ((.0, -3.35, 6.0), (.0, 1.88, .0), 31)
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; c0, l0, lens = q[:3], q[3:6], q[6]
if E("MOVE", "0"):
    K_ = [(0, (-1.30, -1.55, .56), (-.80, -.38, .0), (-.95, .05, .02)), (.55, (-.42, -2.35, 2.9), (-.18, 1.15, .0), (-.2, .9, 0)), (1, (.0, -2.05, 6.55), (.0, 1.66, .0), (0, 1.5, 0))]; w_ = rising(K_, 0.0, .22, .03); fly(K_, lens, E("FST", "5.6"), warp=lambda x: w_(min(1, x / .84)))      # the end of the ride is w_(1), not 1: between them lies a jump (2 Jan)
else: fly([(0, c0, l0, (0, 1.2, 0))], lens, E("FST", "5.6"))
wrap(["ACV_sd_rubber"], [], ["ACV_sun"], E("EXP", ".55"), ARGS, log, sat=.18, ssat=E("SSAT", ".5"), sup=.95)
