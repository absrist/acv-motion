"""Chapter III, 15:53 to 16:19 in version 8 (the years in the jail) and Chapter VI, 31:17 (his brother, cyanide): 1 cell, seen through its bars (PC, 2 Jan 2027). User: "Put the years on screen." "When we mention cyanide, lets show those important words."
  VIEW=DAY    the light of a small barred window lies on the wall and wanders as the years go by: 1 shot for 1995 to 1999. U = 0..1 where it lies
  VIEW=NIGHT  the same cell by night, a thin cold light, nobody
A mat, a folded blanket, a steel plate and a tumbler, a clay pot. Our own cell, not a copy of the one in Mysuru. Nobody, no marks on the wall, nothing that tells a fact we don't have.
  VIEW=DAY FB1_RES=960x540 blender -b --factory-startup -y --python cell_v1.py -- <out.blend> <still.png> <samples> 1"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); VIEW = os.environ.get("VIEW", "DAY"); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [os.path.join(VEER, k) for k in ("chapter6", "chapter3", "chapter2", "flashback")]
from kit6 import *
from roomkit6 import mats, sheet
import numpy as np
from mathutils import Vector
ARGS = K.args(); log = lambda *a: print("[cell]", *a, flush=True); random.seed(5); C.reset(); M = P.materials(); rs = random.Random(5); P.R.seed(5); E = lambda k, d: float(os.environ.get(k, d)); B_ = lambda n, it, m, r=.006: Y.boxes("ACV_cl_" + n, it, m, r)
XW, YB, YF, HH = 2.45, 2.3, -1.15, 3.5      # the back wall is at y = YB, the bars at y = YF, the window high in the right wall
# ---------------------------------------------------------------- walls: old lime wash, grey-green below, worn where people leaned
lime = Q.photo_grey("ACV_cl_lime", "plastered_wall_02", "#8d9188", "#c6c8be", (.86, .98), .62, nstr=.8); Q.rain(lime, amt=.38, wide=.55, speck=.14); dado = Q.photo_grey("ACV_cl_dado", "painted_plaster_wall", "#3b4642", "#66726c", (.55, .85), .6, nstr=.6); floor = Q.photo_grey("ACV_cl_floor", "concrete_floor_worn_001", "#383b38", "#74766e", (.40, .75), .55, nstr=.5); iron = solid("ACV_cl_iron", "#0b0e0f", .5, .4)
B_("floor", [((0, .6, -.05), (2 * XW + .8, 6, .1))], floor, 0); DZ = 1.16
for n, z0, z1, m, o in (("a", 0, DZ, dado, .010), ("b", DZ, HH, lime, 0)): B_("back_" + n, [((0, YB + .15 - o, (z0 + z1) / 2), (2 * XW + .6, .30, z1 - z0))], m, 0); B_("left_" + n, [((-XW - .15 + o, .6, (z0 + z1) / 2), (.30, 6, z1 - z0))], m, 0)
B_("line", [((0, YB - .004, DZ), (2 * XW, .012, .022)), ((-XW + .004, .6, DZ), (.012, 6, .022))], solid("ACV_cl_line", "#23302d", .7), 0)
# the right wall with its window: 4 pieces round the hole
WY0, WY1, WZ0, WZ1 = E("WY0", "-.55"), E("WY1", ".75"), 2.10, 3.02
for n, z0, z1, m, o in (("a", 0, DZ, dado, .010), ("b", DZ, WZ0, lime, 0), ("c", WZ1, HH, lime, 0)): B_("right_" + n, [((XW + .15 - o, .6, (z0 + z1) / 2), (.30, 6, z1 - z0))], m, 0)
B_("right_d", [((XW + .15, (WY1 + 3.6) / 2, (WZ0 + WZ1) / 2), (.30, 3.6 - WY1, WZ1 - WZ0)), ((XW + .15, (WY0 - 9) / 2, (WZ0 + WZ1) / 2), (.30, WY0 + 9, WZ1 - WZ0)), ((XW + .15, -5.7, HH / 2), (.30, 6.6, HH))], lime, 0); B_("ceiling", [((0, .6, HH + .06), (2 * XW + .8, 6.2, .12))], lime, 0)
Q.tubes("ACV_cl_winbars", [([(XW + .14, y, WZ0 - .02), (XW + .14, y, WZ1 + .02)], .010, .010, 8) for y in np.linspace(WY0 + .11, WY1 - .11, 6)] + [([(XW + .14, WY0 - .02, (WZ0 + WZ1) / 2), (XW + .14, WY1 + .02, (WZ0 + WZ1) / 2)], .008, .008, 8)], iron)
# ---------------------------------------------------------------- what he has: a mat, a folded blanket, plate and tumbler, a clay pot
mat_ = Q.photo_grey("ACV_cl_mat", "painted_plaster_wall", "#6d6650", "#9c9274", (.85, .97), 3.0, nstr=.1); weave(mat_, pitch=.011, depth=.0018, mix=.45)
MX, MY = E("MX", "-.55"), 1.62; sheet("ACV_cl_matte", lambda u, v: (MX - .98 + 1.96 * u, MY - .42 + .84 * v + .012 * math.sin(9 * u), .010 + .012 * max(0, abs(u - .5) - .42) * 12 * (.5 + .5 * math.sin(3 * v)) + .004 * math.sin(14 * u + 5 * v)), mat_, 90, 40, thick=.006)
wool = Q.photo_grey("ACV_cl_wool", "painted_plaster_wall", "#5b5f5a", "#7c8079", (.9, .99), 2.0, nstr=.1); weave(wool, pitch=.006, depth=.001, mix=.35)
for k in range(4): q = C.box("ACV_cl_blanket", (MX - .72 + rs.uniform(-.008, .008), MY + .05 + rs.uniform(-.01, .01), .045 + .038 * k), (.40, .56, .036), wool, .017); q.rotation_euler.z = math.radians(rs.uniform(-3, 3))
steel = solid("ACV_cl_steel", "#9aa09c", .26, 1.0); px, py = E("PX", "1.25"), 1.02
p_ = K.lathe("ACV_cl_plate", [(0, .004), (.100, .004), (.112, .010), (.120, .024), (.126, .026), (.126, .023), (.121, .021), (.113, .006), (.100, 0), (0, 0)], steel, 64); p_.location = (px, py, .001); t_ = K.lathe("ACV_cl_tumbler", [(0, .002), (.031, .002), (.034, .010), (.040, .102), (.0415, .105), (.0400, .105), (.0385, .100), (.0325, .012), (0, .010)], steel, 48); t_.location = (px + .24, py + .10, .001)
clay = Q.photo_grey("ACV_cl_clay", "dry_ground_01", "#4a3a30", "#7d6552", (.7, .9), 1.5, nstr=.3); c_ = K.lathe("ACV_cl_pot", [(0, 0), (.08, .004), (.15, .06), (.178, .13), (.165, .20), (.115, .25), (.082, .268), (.085, .285), (.108, .298), (.104, .304), (.080, .292), (.074, .270), (0, .26)], clay, 64); c_.location = (1.92, 1.92, 0)
B_("stop", [((XW + .15, -3.2, HH + 1.6), (.30, 12.0, 3.2))], lime, 0); [setattr(o, "visible_camera", False) for o in bpy.data.objects if o.name.startswith("ACV_cl_stop")]      # no sun over the wall, in front of the bars (a stray patch on the left wall, 2 Jan)
# ---------------------------------------------------------------- the bars between us and him, close to the lens
Q.tubes("ACV_cl_bars", [([(x, YF, -.05), (x, YF, HH + .1)], .0135, .0135, 14) for x in np.arange(-2.34, 2.5, .234)], iron); B_("barflat", [((0, YF, z), (2 * XW + .2, .012, .055)) for z in (.10, 2.75)], iron, .002)
# ---------------------------------------------------------------- light
U = E("U", ".5"); keep = ["ACV_sun", "ACV_beam_haze"]
if VIEW == "DAY":
    sc_ = bpy.context.scene; n = int(os.environ["FB1_FRAMES"]); Q.sky((.52, .66, .68), (.74, .80, .78), E("SKY", ".8"), .5); su = Q.sun(E("SUN", "13"), 20, 60, .5, (1.0, .86, .66))
    def aim(u):      # the middle of the patch on the back wall goes from left-high to right-low
        x = -1.15 + 2.35 * u; z = 2.02 - .62 * (2 * u - .9) ** 2 * .5; return (Vector((XW + .15, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)) - Vector((x, YB, z))).normalized().to_track_quat("Z", "Y").to_euler()
    for f in range(1, n + 1): su.rotation_euler = aim((f - 1) / (n - 1)); su.keyframe_insert("rotation_euler", frame=f)
    K.lamp("ACV_cl_fill", "AREA", (0, -.75, 3.3), E("FILL", "15"), (.70, .86, .88), (0, 2.0, .6), size=1.6).visible_camera = False
else:
    Q.sky((.05, .08, .085), (.07, .10, .10), E("SKY", ".4"), .5); su = Q.sun(E("SUN", "4.5"), 24, 60, .6, (.72, .90, 1.0)); su.rotation_euler = (Vector((XW + .15, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)) - Vector((-.55, 1.45, .05))).normalized().to_track_quat("Z", "Y").to_euler()
    K.lamp("ACV_cl_fill", "AREA", (0, -.75, 3.3), E("FILL", "4.5"), (.62, .84, .88), (0, 2.0, .6), size=1.6).visible_camera = False
K.haze((0, .5, HH / 2), (2 * XW - .05, 3.5, HH - .05), E("HAZE", ".012"), .5)
# ---------------------------------------------------------------- camera
c0, l0, lens = ((.18, -2.75, 1.42), (-.06, 2.3, 1.28), 27) if VIEW == "DAY" else ((-.60, -2.60, 1.25), (-.10, 2.1, .80), 30)
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; c0, l0, lens = q[:3], q[3:6], q[6]
fo_ = (0, 2.1, 1.2); KEYS = [(0, c0, l0, fo_)]
if E("MOVE", "0"): KEYS = [(0, (-.22, -2.75, 1.42), (-.24, 2.3, 1.28), fo_), (1, (.50, -2.75, 1.42), (.12, 2.3, 1.28), fo_)] if VIEW == "DAY" else [(0, (-.52, -2.52, 1.22), (-.12, 2.1, .80), (-.3, 1.5, .1)), (1, (-.66, -2.98, 1.30), (-.20, 2.1, .84), (-.3, 1.5, .1))]
if E("MOVE", "0") and VIEW == "NIGHT":
    for f in range(1, int(os.environ["FB1_FRAMES"]) + 1): q_ = .5 - .5 * math.cos(2 * math.pi * min(1, max(0, (f - 60) / 290))); su.data.energy = E("SUN", "4.5") * (1 - .62 * q_ ** 1.5); su.data.keyframe_insert("energy", frame=f)
fly(KEYS, lens, E("FST", "1.9"), r=.16); sc_ = bpy.context.scene; fr = int(1 + U * (int(os.environ["FB1_FRAMES"]) - 1)); ARGS = (*ARGS[:3], str(fr)) if VIEW == "DAY" else ARGS
wrap(["ACV_cl_steel", "ACV_cl_clay"], [], keep, E("EXP", ".62"), ARGS, log, sat=.16, ssat=E("SSAT", ".5"), sup=.95)
