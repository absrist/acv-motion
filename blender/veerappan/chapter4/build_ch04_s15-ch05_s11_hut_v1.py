"""CH04 S15 + CH05 S11, the hut of Chapter II (P.hut, 4.4 x 3.2 m), closer: 1 wooden box in front of the back wall (Mac, 26 Dec 2026). 1 scene, 2 shots:
  SHOT=S15  midday: a small radio on the box, its aerial up, bands of light through the woven wall, very slow push to the dial. 384 frames. DIAL=0 = the same with the dial dark (for "Indefinitely.")
  SHOT=S11  night: a lantern burning low, 2 tumblers, a small window: black, then grey, then day. 648 frames (27 s, 1 take). The lantern burns down and goes out
No brand on the radio, no writing, nobody.
  SHOT=S15 blender -b --factory-startup -y --python build_ch04_s15-ch05_s11_hut_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S15"); os.environ.setdefault("FB1_FRAMES", "384" if SHOT == "S15" else "648"); sys.path.insert(0, os.path.join(VEER, "chapter3"))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[hut]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(4); C.reset(); M = P.materials(); DAY = SHOT == "S15"
SS = lambda t: float(np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)))
# ---------------------------------------------------------------- the hut; its back wall gets a small window, right of the box
WX0, WX1, WZ0, WZ1 = .27, .69, .80, 1.17; wat0 = P.wattle; X1, YB = P.HW / 2, P.HD / 2
def wattle(name, p0, p1, top, mat, holes=(), **k):
    if name != "ACV_wall_back": return wat0(name, p0, p1, top, mat, holes=holes, **k)
    wat0(name, p0, p1, top, mat, holes=[(X1 - WX1, X1 - WX0, WZ1)], step=.0265, **k); wat0(name + "_sill", (WX1, YB), (WX0, YB), lambda s: WZ0 - .06, mat, step=.0265, **k)
P.wattle = wattle; H = P.hut(M)
wood = Y.grain_wood("ACV_box_wood_x", "#3f3d37", "#8b867a", "x"); woodz = Y.grain_wood("ACV_box_wood_z", "#3a3832", "#7d786d", "z"); fl = .035
for z in (WZ0, WZ1): C.box("ACV_window_bar", ((WX0 + WX1) / 2, YB - .02, z), (WX1 - WX0 + .14, .06, .045), wood, .008)
for x in (WX0, WX1): C.box("ACV_window_bar", (x, YB - .02, (WZ0 + WZ1) / 2), (.045, .055, WZ1 - WZ0), woodz, .008)
def Hf(X, Y_): r = np.maximum(np.abs(X) / 2.3, np.abs(Y_) / 1.7); return fl + .006 * Q.fbm(X, Y_, .7, 4, 3) + .004 * Q.fbm(X, Y_, .12, 2, 4) + np.where(r > 1, .10 * Q.fbm(X, Y_, 4, 3, 5) * np.clip(r - 1, 0, 1), 0) + np.clip((np.hypot(X, Y_) - 7) / 40, 0, 1) * 5
near, FN = C.terrain("ACV_hut_floor", -3, 3, -3, 3, (420, 420), Hf, M["daub"]); C.terrain("ACV_forest_floor", -60, 60, -40, 90, (300, 300), lambda X, Y_: Hf(X, Y_) - .03 - .05 * (np.maximum(np.abs(X), np.abs(Y_)) < 3.2), M["leaves"])
P.flat_mat("ACV_mat_a", -.35, -.10, 1.5, .95, .04, M, fl); P.pot("ACV_pot_water", .47, 1.20, M, 1.0, fl)
# the wooden box: planks, 2 battens, a few nails
BX, BY, BW, BD, BH = -.36, 1.10, .74, .44, .42; top = fl + BH
for i in range(3): w = BD / 3; C.box("ACV_box_top", (BX, BY - BD / 2 + w * (i + .5), top - .011), (BW + .02, w - .005, .022), wood, .004); h = (BH - .03) / 3; C.box("ACV_box_front", (BX, BY - BD / 2 + .010, fl + .005 + h * (i + .5)), (BW, .018, h - .005), wood, .004); [C.box("ACV_box_side", (BX + s * (BW / 2 - .010), BY, fl + .005 + h * (i + .5)), (.018, BD - .03, h - .005), woodz, .004) for s in (-1, 1)]
nail = solid("ACV_box_nail", "#4d504d", .45)
for s in (-1, 1): C.box("ACV_box_batten", (BX + s * (BW / 2 - .045), BY - BD / 2 - .004, fl + BH / 2 - .012), (.055, .016, BH - .03), woodz, .004); [C.cyl("ACV_box_nail", (BX + s * (BW / 2 - .045), BY - BD / 2 - .011, fl + z), (BX + s * (BW / 2 - .045), BY - BD / 2 - .0145, fl + z), .0042, nail, seg=12) for z in (.07, .195, .33)]
warm, wem, subj = [], [], ["ACV_tumbler"]
if DAY:
    # the radio: a dull case, a grille of round holes, a lit dial with a scale without words, 2 knobs, a handle, a telescopic aerial
    case = solid("ACV_radio_case", "#4b524f", .42); grain(case, 420, .16, .0003); face = solid("ACV_radio_face", "#7d827c", .38); hole = solid("ACV_radio_hole", "#0c0f0f", .8); trim = FB.flat("ACV_radio_steel", FB.srgb("#a7acaa"), rough=.24, metal=1.0, coat=(0, .3)); knob = solid("ACV_radio_knob", "#2a2e2d", .35)
    on = E("DIAL", "1"); dial = emit("ACV_radio_dial", "#ff8628", E("DIALE", "2.0") * on) if on else solid("ACV_radio_dial", "#3a3730", .25); mark = solid("ACV_radio_mark", "#1a1510", .7); p = []; b = lambda n, c, s, m_, r=.002: p.append(C.box("ACV_radio_" + n, c, s, m_, rnd=r)) or p[-1]
    b("body", (0, 0, .097), (.310, .088, .186), case, .013); b("plate", (0, -.0435, .097), (.286, .006, .162), face, .004); b("strip", (0, -.0475, .0265), (.286, .003, .005), trim, .001); b("strip", (0, -.0475, .1675), (.286, .003, .005), trim, .001)
    b("grille", (-.068, -.0462, .097), (.128, .003, .122), case, .003); bm = bmesh.new()
    for i in range(12):
        for j in range(11):
            m_ = Matrix.Translation((-.068 - .0545 + i * .0099, -.0480, .097 - .0500 + j * .0100)) @ Matrix.Rotation(math.pi / 2, 4, "X"); bmesh.ops.create_circle(bm, cap_ends=True, segments=14, radius=.0034, matrix=m_)
    p.append(FB.new_obj("ACV_radio_holes", bm, [hole]))
    b("dialframe", (.072, -.0470, .126), (.124, .006, .058), knob, .003); b("dial", (.072, -.0497, .126), (.110, .002, .044), dial, .0008)
    b("scale", (.072, -.0510, .126), (.100, .0006, .0012), mark, 0)
    for i in range(25): b("tick", (.072 - .048 + i * .004, -.0510, .126 + (.0045 if i % 4 else .007)), (.0007 if i % 4 else .0011, .0006, .007 if i % 4 else .012), mark, 0)
    for i in range(13): b("tick", (.072 - .046 + i * .0077, -.0510, .1165), (.0008, .0006, .007), mark, 0)
    b("needle", (.072 + .017, -.0514, .126), (.0016, .0006, .040), hole, 0)
    for x in (.038, .106): p.append(C.cyl("ACV_radio_knob", (x, -.046, .068), (x, -.064, .068), .0175, knob, seg=40)); p.append(C.cyl("ACV_radio_knobcap", (x, -.0635, .068), (x, -.0652, .068), .0135, trim, seg=40)); b("knobmark", (x, -.0656, .076), (.0016, .001, .007), hole, 0)
    for s in (-1, 1): p.append(C.cyl("ACV_radio_lug", (s * .118, 0, .186), (s * .118, 0, .204), .0055, trim, seg=16))
    b("handle", (0, 0, .206), (.252, .017, .010), knob, .004)
    d = Vector((.40, .06, 1)).normalized(); q0 = Vector((.128, .030, .188)); p.append(C.cyl("ACV_radio_joint", tuple(q0 - Vector((0, 0, .006))), tuple(q0 + d * .016), .0062, trim, seg=20)); t0 = .012
    for r, l_ in ((.0036, .075), (.0029, .062), (.0022, .056), (.0015, .050)): p.append(C.cyl("ACV_radio_aerial", tuple(q0 + d * t0), tuple(q0 + d * (t0 + l_)), r, trim, seg=16)); t0 += l_
    p.append(C.cyl("ACV_radio_tip", tuple(q0 + d * t0), tuple(q0 + d * (t0 + .007)), .0032, trim, seg=16))
    K.group("ACV_radio", p, (BX + .02, BY - .02, top), (0, 0, 9)); P.tumbler(0, BX - .27, BY - .05, M, top)
    if on: l_ = P.point("ACV_radio_glow", (BX + .095, BY - .125, top + .118), E("GLOW", ".42"), .035); l_.data.color = SODIUM; l_.visible_camera = l_.visible_glossy = False; warm.append("ACV_radio_glow"); l2 = P.area("ACV_radio_glow2", (BX + .085, BY - .085, top + .128), (BX + .075, BY - .55, top - .12), (.10, .04), E("GLOW2", ".55")); l2.data.color = SODIUM; l2.visible_camera = l2.visible_glossy = False
    wem.append("ACV_radio_dial"); subj += ["ACV_radio"]
else:
    LX, LY = BX - .03, BY - .02; FB.lantern((LX, LY, top)); P.point_flame(); Lg = bpy.data.lights["ACV_lantern_light"]; Lg.shadow_soft_size = .02; bpy.data.objects["ACV_lantern_light"].visible_glossy = False; fill = P.point("ACV_lantern_fill", (LX, LY - .03, top + .18), 1.0, .05); fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False; warm.append("ACV_lantern"); wem += ["ACV_lantern", "ACV_flame"]; subj.append("ACV_lantern")
    P.tumbler(0, BX + .20, BY - .10, M, top); P.tumbler(1, BX + .285, BY + .02, M, top)
log("things")
# ---------------------------------------------------------------- outside: few trees in mist
TP = C.tree_protos(); rn = np.random.default_rng(9); up = [(rn.uniform(-22, 24), rn.uniform(6, 40), 0, int(rn.integers(0, 3)), rn.uniform(6, 9)) for _ in range(120)]; Q.put("ACV_wood", TP, [u for u in up if not (.2 < u[0] / u[1] < .34 and u[1] < 14)], 6)
LOW = (.44, .52, .50)
log("recolour", RC.recolour(subjects=subj, warm=warm, warm_emit=wem, subject_sat=.3, sat=.14, keep=["ACV_sun"])); P.grey_leaves(); Q.green(.5)
bg = Q.sky((.16, .23, .24), LOW, 1.0, .5); air = Q.air([m for m in bpy.data.materials if m.name.startswith(("ACV_tree", "ACV_wood", "ACV_leaf")) or m.name == M["leaves"].name or any(m.name == s.material.name for o in TP.objects for s in o.material_slots if s.material)], 3, 26, .95, LOW, 1.0)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
if DAY:
    bg.inputs[1].default_value = E("SKY", ".62"); [setattr(e.inputs[1], "default_value", E("SKY", ".62")) for e in air]; Q.sun(E("SUN", "9"), E("ELEV", "33"), E("AZ", "33"), .35, (1.0, .90, .76))
    for o in bpy.data.objects:      # midday: the sun reaches the wall, it isn't lost in the trees or under the eave
        if o.name.startswith(("ACV_wood", "ACV_thatch", "ACV_tarp", "ACV_post_bt", "ACV_post_rf")): o.visible_shadow = False
    a = P.area("ACV_door_day", (1.0, -1.5, 1.35), (BX, BY, top + .05), (.9, 1.4), E("DOORL", "15")); a.data.color = (.80, .92, .92); a.visible_camera = a.visible_glossy = False
    K.haze((0, 0, 1.2), (4.3, 3.1, 2.3), E("HAZE", ".02"), .5)
    cam = C.camera_move("camA", (.10, -.62, .86), (-.16, .12, .72), (BX + .10, BY, top + .135), (BX + .075, BY, top + .11), 50, focus=(BX + .06, BY - .06, top + .1), fstop=4.0, frames=FRAMES)
else:
    # the lantern burns low, sinks and goes out; outside it gets light: black > grey > day
    fm = bpy.data.materials["ACV_flame"] if "ACV_flame" in bpy.data.materials else bpy.data.objects["ACV_lantern_flame"].data.materials[0]; em = next(n for n in fm.node_tree.nodes if n.type == "EMISSION"); fo = bpy.data.objects["ACV_lantern_flame"]; s0 = fo.scale.copy(); z0 = fo.location.z; e0 = em.inputs[1].default_value
    flick = lambda f: 1 + .045 * math.sin(f * .31) + .035 * math.sin(f * .173 + 1) + .025 * math.sin(f * .57 + 2)
    for f in range(1, FRAMES + 3, 3):
        k = (1 - .62 * SS((f - 300) / 190)) * (1 - SS((f - 500) / 62)); v = k * flick(f); d = SS((f - 350) / 285); d = d ** 2.2
        Lg.energy = E("LAMP", "11") * v; fill.data.energy = E("FILL", "3.2") * v; em.inputs[1].default_value = e0 * .75 * max(v, 0) ** .6; fo.scale = (s0[0] * (.45 + .55 * k), s0[1] * (.45 + .55 * k), s0[2] * max(.02, k) * (.94 + .06 * flick(f))); fo.location.z = z0 - .012 * (1 - k)
        for o_, pth in ((Lg, "energy"), (fill.data, "energy"), (em.inputs[1], "default_value"), (fo, "scale"), (fo, "location")): o_.keyframe_insert(pth, frame=f)
        bg.inputs[1].default_value = .012 + 1.35 * d; bg.inputs[1].keyframe_insert("default_value", frame=f)
        for e in air: e.inputs[1].default_value = .012 + 1.35 * d; e.inputs[1].keyframe_insert("default_value", frame=f)
        if f == 1: a = P.area("ACV_window_day", ((WX0 + WX1) / 2 + .1, YB + .25, 1.25), (-.25, .7, .35), (.46, .40), 1); a.data.color = (.80, .92, .92); a.visible_camera = a.visible_glossy = False; r = P.area("ACV_room_day", (.9, -1.4, 1.5), (BX, BY, .4), (1.2, 1.4), 1); r.data.color = (.76, .90, .90); r.visible_camera = r.visible_glossy = False
        a.data.energy = .05 + E("WIN", "34") * d; r.data.energy = E("NIGHTFILL", "1.7") + E("ROOM", "42") * d; [o_.data.keyframe_insert("energy", frame=f) for o_ in (a, r)]
    cam = C.camera_move("camA", (.22, -.80, 1.04), (.06, -.30, .95), (-.03, BY, .775), (-.04, BY, .735), 38, focus=(LX, LY, top + .12), fstop=4.0, frames=FRAMES)
cam = sc.camera; cam.data.clip_start = .02; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", ".3" if DAY else ".2"), log)
