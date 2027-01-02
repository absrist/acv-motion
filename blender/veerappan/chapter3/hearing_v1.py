"""Chapter III, 14:23 to 15:04 in version 8: the hearings of the Sadashiva panel, 1999 (PC, 2 Jan 2027). User: "I want those numbers, the panel name on the screen", "Instead of the dots, use something else here."
  VIEW=HEAR  villagers wait on benches, seen from behind; 1 of them, pale, sits alone before the panel's table in the light of a window ("His panel hears 243 people.")
  VIEW=ONE   the same chair, empty, the room empty ("11 women told the panel they'd been raped. It found 1 case proven.")
Our own room (the one of chapter6/court_v1.py with other furniture), not a copy of the real ones: no emblem, no flag, no name. No face. The panel's own chairs stay empty: we don't show who sat there.
  VIEW=HEAR FB1_RES=960x540 blender -b --factory-startup -y --python hearing_v1.py -- <out.blend> <still.png> <samples> 1"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); VIEW = os.environ.get("VIEW", "HEAR"); os.environ["SHOT"] = "NINE"; os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [os.path.join(VEER, k) for k in ("figures", "chapter6", "chapter3", "chapter2", "flashback")]
src = open(os.path.join(VEER, "chapter6", "court_v1.py"), encoding="utf8").read().replace("\r\n", "\n"); a_ = src.index("# ---------------------------------------------------------------- the judge's end"); __file__ = os.path.join(VEER, "chapter6", "court_v1.py"); exec(compile(src[:a_], "court_room", "exec"))
def part(a, b): i = src.index(a); return src[i:src.index(b, i)]
exec(part("def chair(", "JC = at(")); exec(part("def table(", "def dust_wood")); exec(part("def glass(", "glass(BX"))
import numpy as np, people3d as PP, seat3d as ST
from mathutils import Vector, Matrix
log = lambda *a: print("[hearing]", *a, flush=True); r7 = random.Random(71); col = bpy.data.collections.new("ACV_people"); bpy.context.scene.collection.children.link(col)
# ---------------------------------------------------------------- the panel's table: files, 2 glasses of water, 2 empty chairs behind it
TBX = 4.55; table("panel", TBX, 0, .90, 2.9, .77); [chair(f"ACV_ct_panelchair{i}", TBX + .86, y, 0, math.radians(-90 + 180 + d), hb=1.06, w=.50, ms=(dx, dy, dz)) for i, (y, d) in enumerate(((-.62, 4), (.58, -6)))]
paper = Q.photo_grey("ACV_hr_paper", "painted_plaster_wall", "#a9a79b", "#cfccbe", (.8, .95), 1.4, nstr=.05); card_ = [solid(f"ACV_hr_file{i}", c, .8) for i, c in enumerate(("#6d6553", "#57605a", "#7d735c"))]
for (x, y, n, a0) in ((TBX - .10, -1.08, 9, 84), (TBX + .12, .05, 5, 97), (TBX - .05, 1.05, 12, 92)):
    for k in range(n): q = C.box("ACV_hr_file", (x + r7.uniform(-.012, .012), y + r7.uniform(-.012, .012), .772 + .017 * (k + .5)), (.245, .335, .016), paper if k % 3 else card_[k % 9 // 3], .002); q.rotation_euler.z = math.radians(a0 + r7.uniform(-5, 5))
glass(TBX + .18, -.52, .772); glass(TBX + .20, .62, .772); q = C.box("ACV_hr_page", (TBX - .16, -.42, .775), (.21, .297, .0012), paper, 0); q.rotation_euler.z = math.radians(86)
# ---------------------------------------------------------------- the chair of the one who tells it
WX_, WY_ = 2.62, -.05; chair("ACV_ct_one", WX_ + .03, WY_, 0, math.radians(90 + 3), ms=(cx_, cy_, cz_))
# ---------------------------------------------------------------- benches for the people who wait
ROWS = (-.35, -1.50)
for i, x in enumerate(ROWS): Y.boxes(f"ACV_ct_wait{i}", [((x + d, -.25, .43), (.095, 4.6, .03)) for d in (-.17, -.06, .05, .16)] + [((x - .24, -.25, z), (.026, 4.6, .10)) for z in (.70, .88)], wy, .005); Y.boxes(f"ACV_ct_waitleg{i}", [((x + d, -.25 + t, h_ / 2), (.055, .055, h_)) for d, h_ in ((.16, .42), (-.22, .93)) for t in (-2.2, 0, 2.2)], wz, .005)
PP.LOOKS["villager_a"] = ((.24, .25, .22), .80, .55, .0, .85); PP.LOOKS["villager_b"] = ((.13, .17, .17), .80, .50, .0, .85); PP.LOOKS["villager_c"] = ((.30, .27, .22), .80, .55, .0, .85)
def cloth(n, c, c2=None):
    m = Q.photo_grey(n, "fabric_pattern_07" if False else "painted_plaster_wall", c, c2 or c, (.85, .98), 2.0, nstr=.12); return m
SARI = [cloth("ACV_hr_sari0", "#3a4240", "#4b5450"), cloth("ACV_hr_sari1", "#4d473d", "#5e574b"), cloth("ACV_hr_sari2", "#2c3536", "#3a4444")]; BORD = solid("ACV_hr_border", "#6f695a", .9)
def woman(n, x, y, h, turn, mat, lean=0.0):
    """a woman from behind, her sari drawn over her head: 1 cloth, no face. She looks along +x"""
    S_ = [(1.30, .0, .0), (1.29, .040, .050), (1.262, .072, .088), (1.222, .089, .108), (1.17, .094, .114), (1.125, .101, .112), (1.085, .120, .112), (1.045, .153, .116), (1.005, .182, .124), (.96, .198, .132), (.88, .206, .140), (.75, .205, .146), (.60, .209, .156), (.50, .234, .178), (.43, .262, .215), (.40, .27, .23)]; zz = np.array([s[0] for s in S_])[::-1]; NA, NZ_ = 72, 90; z = np.linspace(.40, 1.30, NZ_); rx = np.interp(z, zz, [s[1] for s in S_][::-1]); ry = np.interp(z, zz, [s[2] for s in S_][::-1]); k_ = np.ones(5) / 5; rx, ry = [np.convolve(np.pad(v, 2, mode="edge"), k_, "valid") for v in (rx, ry)]; rx[-1] = ry[-1] = .002; th = np.linspace(0, 2 * np.pi, NA, endpoint=False); V_ = []
    sd = r7.uniform(0, 6)
    for i in range(NZ_):
        lw = np.clip((1.06 - z[i]) / .25, 0, 1); hd = np.clip((z[i] - 1.05) / .1, 0, 1); fo = 1 + lw * (.034 * np.sin(7 * th + 7 * z[i] + sd) + .030 * np.sin(12 * th - 10 * z[i] + sd * 2) + .014 * np.sin(23 * th + 6 * z[i] + sd)) + .012 * np.sin(5 * th + 22 * z[i] + sd) * (1 - hd * .5); dx_ = (.020 * hd + lean * (z[i] - .4))
        V_ += [((ry[i] * math.cos(t) * f_ + dx_) * h / 1.30, rx[i] * math.sin(t) * f_ * h / 1.30, (z[i] - .0) * (h / 1.30 if z[i] > .5 else 1)) for t, f_ in zip(th, fo)]
    me = bpy.data.meshes.new(n); me.from_pydata(V_, [], [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(NZ_ - 1) for j in range(NA)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(mat); me.materials.append(BORD); o = bpy.data.objects.new(n, me); col.objects.link(o); o.location = (x, y, 0); o.rotation_euler.z = math.radians(turn); s2 = o.modifiers.new("s", "SUBSURF"); s2.levels = s2.render_levels = 1; return o
import facecheck as FC
CAM0 = [float(v) for v in os.environ["CAMP"].split()][:3] if os.environ.get("CAMP") else (-3.75, -1.00, 1.56)
MEN_ = []
def sit(n, x, y, h, look, turn=0, head=0, lean=3, mirror=False, nod=0):
    """2 Jan, 18:05 ("No faces please"): every head is turned half the way from the room's axis to our line of sight and bowed a little: from the lens only hair and necks"""
    phi = math.degrees(math.atan2(y - CAM0[1], x - CAM0[0])); hd = max(-26, min(26, (phi - turn) * E("AWAY", ".62"))); f = ST.man(n, "man-lungi-sitting", h, look, .445, col, mirror=mirror, turn=hd); f.location = (x, y, 0); f.rotation_euler.z = math.radians(-90 + turn); ST.key(f, 1, lean=lean, nod=nod); f["face"] = turn + hd; f["lean"], f["nod"] = float(lean), float(nod); MEN_.append(f); return f
if VIEW == "HEAR":
    sit("ACV_one", WX_ + .02, WY_, 1.68, "pale", 2, 0, 6, nod=9)
    for i, (r, y, h, lk, t, hd, ln, mi) in enumerate(((0, -1.50, 1.66, "villager_a", -3, -10, 4, False), (0, 1.12, 1.70, "villager_b", 2, 8, 1, True), (1, .20, 1.72, "villager_c", 4, -6, 5, True))): sit(f"ACV_wait_{i}", ROWS[r] - .02, y, h, lk, t, hd, ln, mi, 7 + 4 * (i % 2))
    HB = solid("ACV_hr_hair", "#0b0b0b", .55)
    def bun(f):
        f["bun"] = 1      # a woman of this region: her hair in a knot at the neck, no cloth over the head
        o = f.children[0]; bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([(o.matrix_world @ v.co)[:] for v in ev.vertices]); top = W[:, 2].max(); hd = W[(W[:, 2] > top - .17) & (W[:, 2] < top - .09)]; cx_b, cy = (np.quantile(hd[:, 0], .01) + np.quantile(hd[:, 0], .99)) / 2, (np.quantile(hd[:, 1], .01) + np.quantile(hd[:, 1], .99)) / 2; a_b = math.radians(f["face"]); r_b = .118; q = Y.ell(f.name + "_bun", (cx_b - r_b * math.cos(a_b), cy - r_b * math.sin(a_b), top - .160), (.048, .062, .054), HB, 40, 24); q.rotation_euler.z = a_b; d_ = q.modifiers.new("d", "DISPLACE"); t_ = bpy.data.textures.new("ACV_hr_strands", "WOOD"); t_.wood_type = "RINGS"; t_.noise_scale = .022; d_.texture = t_; d_.strength = .006; d_.texture_coords = "LOCAL"
    for i, (r, y, h, lk, t, hd, ln, mi) in enumerate(((0, .44, 1.55, "villager_b", -3, 4, 4, False), (1, -1.42, 1.56, "villager_c", -5, 7, 6, True), (0, -2.18, 1.53, "villager_a", 5, -5, 4, False))): bun(sit(f"ACV_wait_w{i}", ROWS[r] - .01, y, h, lk, t, hd, ln, mi))
# ---------------------------------------------------------------- light: the court room's own day, 1 window falls on the chair
Q.sky((.52, .66, .68), (.74, .80, .78), E("SKY", ".9"), .5); day = area_data("ACV_window_light", WW, WT - WS, E("WIN", "38"), (.72, .88, .92), 170)
for i, x in enumerate(WX): o = bpy.data.objects.new(f"ACV_window_light{i}", day); C.col().objects.link(o); o.location = (x, W2 + .10, (WS + WT) / 2); o.rotation_euler = Vector((0, -1, -.28)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
K.lamp("ACV_fill", "AREA", (0, 0, HH - .3), E("FILL", "22"), (.70, .86, .88), (0, 0, 0), size=8).visible_camera = False; keep = ["ACV_sun", "ACV_beam_haze", "ACV_lit"]; Q.sun(E("SUN", "15"), E("EL", "24"), E("AZ", "3.5"), .7, (1.0, .86, .66)); q = C.box("ACV_hr_blind", (-3.0, W2 + .75, 2.8), (9.0, .05, 3.4), dark_ if "dark_" in globals() else dx, 0); q.visible_camera = False      # only the last window lets the sun in K.haze((0, 0, HH / 2), (X1 - X0 - .1, 2 * W2 - .1, HH - .1), E("HAZE", ".016"), .55)
if VIEW == "FILES":      # the panel's table: 1 cool window light low over the files, a little warm sun on the nearest corner
    l = K.lamp("ACV_lit_table", "AREA", (3.2, 1.9, 2.15), E("TBL", "26"), (.86, .95, .93), (4.5, -.1, .78), size=.9); l.visible_camera = False
# ---------------------------------------------------------------- a little life (MOVE=1): everybody breathes, a head sinks or turns by 1 or 2 degrees
if E("MOVE", "0") and VIEW == "HEAR":
    for i, f in enumerate(MEN_):
        if f.get("bun"): continue
        w_ = f.name == "ACV_one"; a_ = r7.uniform(0, 6.28)
        for k in range(1, int(os.environ["FB1_FRAMES"]) + 40, 24): t_ = k / 24; ST.key(f, k, lean=f["lean"] + .35 * math.sin(2 * math.pi * t_ / 4.1 + a_), nod=f["nod"] + (3.2 * (.5 - .5 * math.cos(2 * math.pi * min(1, t_ / 15))) if w_ else 1.3 * math.sin(2 * math.pi * t_ / 9.3 + 2 * a_)), turn=(.8 if w_ else 1.6) * math.sin(2 * math.pi * t_ / 11.7 + 3 * a_))
# ---------------------------------------------------------------- camera
CAMS = {"FILES": ((3.28, -.95, 1.13), (4.72, .28, .86), (4.45, .05, .87), 42, 2.0), "HEAR": ((-3.75, -1.00, 1.56), (2.62, .10, 1.06), (WX_, WY_, 1.0), 38, 2.8), "ONE": ((.35, -1.95, 1.22), (3.05, .22, .74), (WX_, WY_, .6), 36, 3.2)}[VIEW]; c0, l0, f0, lens, fst = CAMS
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; c0, l0, lens = q[:3], q[3:6], q[6]
KEYS = [(0, tuple(c0), tuple(l0), tuple(f0))]
if E("MOVE", "0"): KEYS = {"HEAR": [(0, (-3.75, -1.62, 1.40), (2.62, -.16, 1.04), f0), (1, (-3.75, -.42, 1.60), (2.62, .02, 1.06), f0)], "ONE": [(0, (.98, -1.42, 1.03), (3.02, .16, .70), f0), (1, (.16, -2.12, 1.28), (3.10, .10, .70), f0)], "FILES": [(0, (3.34, -1.22, 1.06), (4.74, .10, .87), (4.39, -.42, .78)), (1, (3.24, -.58, 1.18), (4.74, .56, .85), (4.55, .05, .84))]}[VIEW]
fly(KEYS, lens, fst, r=.18)
bpy.context.view_layer.update(); FC.check(log=log) if VIEW == "HEAR" else None
wrap(["ACV_ct_chair", "ACV_ct_wood"], [], keep, E("EXP", ".62"), ARGS, log, sat=.16, ssat=E("SSAT", ".6"), sup=.95)
