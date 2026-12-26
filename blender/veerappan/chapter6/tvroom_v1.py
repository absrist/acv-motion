"""The television room (PC, 27 Dec 2026): the Ending S07 and S08. "Then everybody tells his story." ... "And every one of them looks at him."
A dark room, 1 old set seen from behind, 1 empty chair in front of it. The light of the set jumps with every retelling. We never see the screen.
SHOT TELLERS  S07: we stand right behind the set, its dark back fills the picture; the camera slides round it, and the empty chair comes out from behind it, lit by what we can't see
SHOT ONECHAIR S08: the chair from the side, the camera stands; the light jumps over the chair and the wall. LIGHT=0..4 = 1 still for each kind of light (4 = the set is off)
  SHOT=TELLERS FB1_RES=1920x1080 blender -b --factory-startup -y --python tvroom_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "TELLERS"); os.environ.setdefault("FB1_FRAMES", "552" if SHOT == "TELLERS" else "240"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[tvroom]", *a, flush=True); random.seed(7); P.R.seed(7); C.reset(); M = P.materials(); rs = random.Random(7)
# ---------------------------------------------------------------- the room: plaster walls, a cement floor, a closed window. The set stands at 0,0 and looks to +y
wall = Q.photo_grey("ACV_tr_wall", "painted_plaster_wall", "#6d6a60", "#a7a294", (.75, .95), .55, nstr=.6); Q.rain(wall, amt=.18, wide=.7, speck=.08); flo = Q.photo_grey("ACV_tr_floor", "concrete_floor_worn_001", "#4a4841", "#8b877b", (.35, .62), .45, nstr=.5); wood = Y.grain_wood("ACV_tr_wood", "#3a2f25", "#74604a", "x", rough=(.35, .6)); woodz = Y.grain_wood("ACV_tr_woodz", "#3a2f25", "#74604a", "z", rough=(.35, .6)); cane = solid("ACV_tr_cane", "#9a8559", .6); weave(cane, .012, .003, .6)
C.plane("ACV_tr_ground", -4.2, 4.2, -2.6, 6.2, 0, flo, 2, 2); [C.box(f"ACV_tr_wall_{n}", c, s_, wall, 0) for n, c, s_ in (("far", (0, 5.15, 1.5), (8.4, .2, 3.0)), ("left", (-3.3, 1.8, 1.5), (.2, 8.8, 3.0)), ("right", (3.5, 1.8, 1.5), (.2, 8.8, 3.0)), ("back", (0, -2.7, 1.5), (8.4, .2, 3.0)), ("top", (0, 1.8, 3.1), (8.4, 9, .2)))]
for n, c, s_ in (("far", (0, 5.035, .055), (8.2, .03, .11)), ("left", (-3.185, 1.8, .055), (.03, 8.6, .11)), ("right", (3.385, 1.8, .055), (.03, 8.6, .11))): C.box("ACV_tr_skirt_" + n, c, s_, wood, .004)
Mw = at(1.75, 5.05, 1.02); fr = Y.boxes("ACV_tr_window", [((0, -.02, .60), (1.02, .05, 1.24)), ((-.55, -.05, .60), (.08, .12, 1.36)), ((.55, -.05, .60), (.08, .12, 1.36)), ((0, -.05, 1.26), (1.18, .12, .08)), ((0, -.07, -.05), (1.26, .16, .06)), ((0, -.055, .60), (.03, .05, 1.2))] + [((s_ * .27, -.05, .20 + k * .17), (.44, .03, .02)) for s_ in (-1, 1) for k in range(6)], wood); fr.matrix_world = Mw
# ---------------------------------------------------------------- the set, from behind: a deep plastic hood with vents, the round neck of the tube, 1 cable, on a low wooden table with a cloth
pl = solid("ACV_tv_hood", "#2a2a2b", .42, 0); grain(pl, 900, .25, .0004); pl2 = solid("ACV_tv_hood_b", "#1d1e1f", .5); W_, H_, Zt = .66, .52, .52
C.box("ACV_tr_table_top", (0, 0, Zt - .02), (1.02, .56, .035), wood, .006); [C.box(f"ACV_tr_table_leg{i}", (x, y, (Zt - .04) / 2), (.05, .05, Zt - .04), woodz, .004) for i, (x, y) in enumerate(((-.46, -.23), (.46, -.23), (-.46, .23), (.46, .23)))]; C.box("ACV_tr_table_shelf", (0, 0, .20), (.92, .46, .022), wood, .004)
def hood(rings):      # from the front frame to the neck: every ring is a rounded rectangle (y, half width, half height, middle height, corner)
    V, F_ = [], []; n = 40
    for y, hw, hh, zc, r in rings:
        for k in range(n):
            a = 2 * math.pi * k / n; cx_, sx_ = math.cos(a), math.sin(a); p = 5.0; q = (abs(cx_) ** p + abs(sx_) ** p) ** (-1 / p); V.append((hw * cx_ * q, y, zc + hh * sx_ * q))
    m = len(rings); F_ = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]; return K.mesh("ACV_tv_body", V, F_, pl, bevel=.004)
zc = Zt + H_ / 2 + .012; hood([(.235, W_ / 2, H_ / 2, zc, 0), (.10, W_ / 2, H_ / 2, zc, 0), (.095, W_ / 2 - .012, H_ / 2 - .012, zc, 0), (-.02, W_ / 2 - .03, H_ / 2 - .03, zc, 0), (-.06, .235, .205, zc - .01, 0), (-.16, .215, .185, zc - .015, 0), (-.20, .13, .12, zc - .015, 0), (-.235, .12, .11, zc - .015, 0)])
for k in range(9):      # the vents in the back
    for s_ in (-1, 1): C.box(f"ACV_tv_vent{k}{s_}", (s_ * .10, -.1605, zc + .125 - k * .021), (.13, .010, .0085), pl2, .001) if k not in (3, 4, 5, 6) else C.box(f"ACV_tv_vent{k}{s_}", (s_ * .175, -.1605, zc + .125 - k * .021), (.055, .010, .0085), pl2, .001)
    C.box(f"ACV_tv_ventt{k}", ((k - 4) * .05, -.10, zc + .176), (.030, .085, .012), pl2, .002)
C.box("ACV_tv_label", (0, -.2365, zc - .03), (.10, .003, .055), solid("ACV_tv_label", "#8b8a80", .6), .001); K.tube("ACV_tv_cable", [(-.17, -.165, zc - .12), (-.18, -.23, zc - .16), (-.22, -.32, Zt + .02), (-.30, -.36, Zt - .06), (-.36, -.40, .22), (-.42, -.60, .02), (-.75, -1.0, .012), (-1.5, -1.35, .012), (-2.6, -1.3, .012)], .0052, solid("ACV_tv_cable", "#141516", .5), 4, kind="NURBS"); K.tube("ACV_tv_cable2", [(.14, -.165, zc - .08), (.16, -.22, zc - .06), (.25, -.27, zc + .10), (.36, -.24, zc + .32)], .0035, solid("ACV_tv_cable_b", "#1b1b1c", .5), 4, kind="NURBS")
ant = solid("ACV_tv_aerial", "#a9adae", .3, .9); C.box("ACV_tv_aerial_foot", (.16, .04, zc + H_ / 2 + .012), (.10, .06, .024), pl2, .006); [C.cyl(f"ACV_tv_aerial{s_}", (.16, .04, zc + H_ / 2 + .02), (.16 + s_ * .30, .04 - .03, zc + H_ / 2 + .54), .0026, ant, seg=8) for s_ in (-1, 1)]
# ---------------------------------------------------------------- the chair: a wooden armchair with a cane seat and back, empty, an old cushion; the floor in front of it is bare
def armchair(x, y, yaw):
    it = [((s_ * .29, -.25, .215), (.045, .045, .43)) for s_ in (-1, 1)] + [((s_ * .29, -.25, .53), (.042, .042, .22)) for s_ in (-1, 1)] + [((0, .0, .40), (.62, .54, .045)), ((s := 0, -.262, .385), (.60, .03, .07))]; it += [((s_ * .30, -.03, .645), (.060, .58, .030)) for s_ in (-1, 1)]; o = Y.boxes("ACV_chair_frame", it, wood, .006); b_ = []
    for s_ in (-1, 1): b_.append(K.mesh(f"ACV_chair_back{s_}", *(lambda pts: ([(s_ * .29 + dx, py + dy, pz) for py, pz in pts for dx, dy in ((-.021, -.02), (.021, -.02), (.021, .02), (-.021, .02))], [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(len(pts) - 1) for k in range(4)] + [(3, 2, 1, 0), tuple((len(pts) - 1) * 4 + k for k in range(4))]))([(.30, 0), (.26, .22), (.25, .42), (.28, .62), (.35, .86), (.40, 1.02)]), woodz, smooth=False, bevel=.005))
    top = C.box("ACV_chair_top", (0, .392, .985), (.62, .032, .085), wood, .012, ); top.rotation_euler = (math.radians(-14), 0, 0); low = C.box("ACV_chair_low", (0, .282, .60), (.54, .026, .05), wood, .006); low.rotation_euler = (math.radians(-10), 0, 0)
    bk = K.mesh("ACV_chair_cane", [(-.265, .295, .62), (.265, .295, .62), (.265, .372, .945), (-.265, .372, .945)], [(0, 1, 2, 3)], cane, smooth=False); s2 = bk.modifiers.new("t", "SOLIDIFY"); s2.thickness = .006; cu = Q.blanket if False else None
    cm = solid("ACV_chair_cushion", "#7f8a80", .95); grain(cm, 600, .35, .0006); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=28, y_segments=28, size=1); 
    for v in bm.verts: u, w = v.co.x, v.co.y; e = (1 - abs(u) ** 5) * (1 - abs(w) ** 5); v.co = Vector((u * .245 * (1 - .05 * w * w), w * .225 * (1 - .05 * u * u), .010 + .062 * max(0, e) ** .45 - .030 * math.exp(-((u / .55) ** 2 + (w / .55) ** 2)) + .004 * math.sin(6 * u + 2 * w)))
    q = FB.new_obj("ACV_chair_cushion", bm, [cm], smooth=True); q.location = (0, -.02, .42); s3 = q.modifiers.new("t", "SOLIDIFY"); s3.thickness = .02; Mx = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z"); bpy.context.view_layer.update()
    for p_ in [o, top, low, bk, q] + b_: p_.matrix_world = Mx @ p_.matrix_world
CX_, CY_ = .06, 2.35; armchair(CX_, CY_, math.radians(3)); log("room")
# ---------------------------------------------------------------- light: only the set. Every retelling has its own light: cold, pale, a bit warm, dim. It jumps at the cuts
KIND = [((.40, .78, 1.0), 1.0), ((.80, .95, 1.0), 1.25), ((1.0, .80, .58), .85), ((.55, .85, .80), .62), ((0, 0, 0), 0.0)]; r5 = random.Random(11); CV = tv_curve(FRAMES, 21); SEG, f = [], 1; ORD = [0, 1, 2, 1, 0, 3, 1, 2, 0, 1, 3, 2, 1, 0]; TK = [1, 122, 158, 196, 236, 288, 340, 392, 444, 496, 548, 9999]      # a serial, films, 2 series ...
scr = K.lamp("ACV_tv_light", "AREA", (0, .262, zc), 1, TV, shape="RECTANGLE", size=E("LS", ".26" if SHOT == "TELLERS" else ".15"), size_y=E("LS", ".26" if SHOT == "TELLERS" else ".15") * .75); scr.rotation_euler = (math.radians(90), 0, 0); scr.data.spread = math.radians(165)
bpy.context.view_layer.update(); d_ = (scr.matrix_world.to_quaternion() @ Vector((0, 0, -1))); log("the set shines to", tuple(round(v, 2) for v in d_)); LGT = os.environ.get("LIGHT"); LP = E("LAMP", "26")
if LGT is not None: c_, k_ = KIND[int(LGT)]; scr.data.color = c_ if k_ else (1, 1, 1); scr.data.energy = LP * k_
else:
    for f in range(1, FRAMES + 1):
        i = max(j for j, t in enumerate(TK) if f >= t); c_, k_ = KIND[ORD[i % len(ORD)]]; dip = .15 if f in (TK[i], TK[i] + 1) and i else 1.0; scr.data.energy = LP * k_ * (.55 + .5 * CV[f - 1]) * dip; scr.data.keyframe_insert("energy", frame=f); scr.data.color = c_; scr.data.keyframe_insert("color", frame=f)
K.lamp("ACV_tr_moon", "AREA", (-1.5, -1.6, 2.7), E("MOON", "26"), (.55, .80, .82), target=(0, .3, .7), size=2.6); K.lamp("ACV_tr_moon2", "AREA", (1.7, 2.4, 2.9), E("MOON2", "5"), (.55, .80, .82), target=(1.2, 3.2, 0), size=1.4); Q.sky((.004, .007, .008), (.006, .010, .011), .5, .5)
if SHOT == "TELLERS": cam = fly([(0, (-.05, -.92, .98), (.04, 1.4, .80), (0, -.18, zc)), (.22, (-.02, -.94, .99), (.05, 1.4, .80), (0, -.18, zc)), (.72, (1.02, -.62, 1.10), (.02, 2.1, .60), (CX_, CY_, .7)), (1, (1.24, -.34, 1.13), (.0, 2.2, .58), (CX_, CY_, .7))], E("LENS", "30"), E("FST", "2.8"), r=.22)
else: cam = fly([(0, (E("CX", "-1.75"), E("CY", ".55"), E("CZ", "1.05")), (E("TX", ".62"), E("TY", "4.2"), E("TZ", ".86")), (CX_, CY_, .65))], E("LENS", "23"), 5.6)
wrap(["ACV_chair"], ["ACV_tv_light"], ["ACV_tv_light", "ACV_tr_moon"], E("EXP", "1.15"), ARGS, log, sat=.16, ssat=.65, coat=.04)
