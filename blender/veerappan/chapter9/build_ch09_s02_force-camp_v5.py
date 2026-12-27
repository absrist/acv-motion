"""CH09 S02, S04 and CH10 S01: a police task force's camp by a small dam (Mac, 26 Dec 2026). Tents, a parked jeep, a wireless set on a table, its small light on. Nobody, no flag, no badge, no number plate, nothing readable.
  S02 night: the set close and sharp, the camera slides a little; a bus drives over the dam far away: the sharpness goes to it and comes back to the set; then all stands still | S04 the same last frame: they wait, only the mist moves
  X01 the camp by day (Chapter X S01): a slide along the tents, their ropes pass the lens
  SHOT=S02 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s02_force-camp_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S02"); DAY = SHOT == "X01"; os.environ.setdefault("FB1_FRAMES", {"S02": "1152", "S04": "480", "X01": "480"}[SHOT]); sys.path[:0] = [os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[force-camp]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(8); random.seed(8); C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- land: a trodden shore, still water, a low earth dam with a road on it
WLV, YD, CR = -.95, 122.0, 6.2
def H(X, Y_):
    if DAY: return .06 * Q.fbm(X, Y_, 6, 3, 4) + .012 * Q.fbm(X, Y_, .8, 3, 7) + (64 * SS((Y_ - 24) / 170) + 70 * SS((Y_ - 150) / 230)) * (.80 + .42 * Q.fbm(X, Y_, 95, 3, 6)) + 10 * SS((np.abs(X) - 26) / 90)      # by day: no water, the wooded hill starts right behind the tents
    shore = -.95 - 1.6 * SS((Y_ - 31 - 3 * Q.fbm(X, Y_ * 0, 30, 2, 5)) / 9) + .95 * (1 - SS((Y_ - 15) / 17)); dam = (CR + 3.0) * np.clip(1 - np.abs(np.abs(Y_ - YD) - 3.4) * (np.abs(Y_ - YD) > 3.4) / 19, 0, 1); hills = 34 * SS((np.abs(X) - 95) / 130) * SS((Y_ - 60) / 80) * (.75 + .25 * Q.fbm(X, Y_, 60, 3, 9)) + 26 * SS((Y_ - 175) / 160) * (.7 + .5 * Q.fbm(X, Y_, 90, 3, 2))
    return np.maximum(shore + .06 * Q.fbm(X, Y_, 6, 3, 4) + .012 * Q.fbm(X, Y_, .8, 3, 7), dam - 3.0) + hills
earth = photo_grey("ACV_fc_earth", "gravelly_sand", "#514b3f" if not DAY else "#463f33", "#857c6b" if not DAY else "#77694f", (.85, .98), .30, nstr=.7); land, FL = C.terrain("ACV_fc_land", -260, 260, -30, 420, (650, 560), H, earth); near, FN = C.terrain("ACV_fc_near", -22, 22, -8, 34, (480, 460), lambda X, Y_: H(X, Y_) + .015, earth); gz = lambda x, y: float(C.ground_z(FN if abs(x) < 21.9 and -7.9 < y < 33.9 else FL, np.array([x]), np.array([y]))[0])
if DAY:      # v2 (PC, 27 Dec): forest earth, not desert cracks: sand with a thin cover of dry leaves and twigs in soft patches; the hill behind is leaf floor
    soil = photo_grey("ACV_fc_leaves", "ms_dried_leaves_sticks", "#38332a", "#786a50", (.9, 1), .42, nstr=.55); land.data.materials[0] = photo_grey("ACV_fc_leaves_far", "ms_dried_leaves_sticks", "#38332a", "#6d614a", (.9, 1), .30, nstr=.5); lt, _ = C.terrain("ACV_fc_litter", -22, 22, -8, 34, (480, 460), lambda X, Y_: H(X, Y_) + .019, soil); lt.visible_shadow = False
    N, L = soil.node_tree.nodes, soil.node_tree.links; o_ = next(n for n in N if n.type == "OUTPUT_MATERIAL"); src = o_.inputs[0].links[0].from_socket; mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); ge = N.new("ShaderNodeNewGeometry"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .75; nz.inputs["Detail"].default_value = 7; nz.inputs["Roughness"].default_value = .62; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .40; mr.inputs[2].default_value = .62; mr.inputs[4].default_value = .92; L.new(ge.outputs["Position"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0])
wa = bpy.data.materials.new("ACV_fc_water"); wa.use_nodes = True; N, L = wa.node_tree.nodes, wa.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.010, .016, .017, 1); B.inputs["Roughness"].default_value = .06; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 3; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.7, .22, 1); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], no.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .05; L.new(no.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); C.plane("ACV_fc_water", -260, 260, 20, YD, WLV, wa) if not DAY else None; log("land")
# ---------------------------------------------------------------- canvas tents with upright sides, 1 is lit from inside
def canvas(name, c1, trans):
    m = photo_grey(name, "painted_plaster_wall", c1[0], c1[1], (.85, .97), .5, nstr=.25); N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); ou = next(n for n in N if n.type == "OUTPUT_MATERIAL"); t = N.new("ShaderNodeBsdfTranslucent"); src = B.inputs["Base Color"].links[0].from_socket; L.new(src, t.inputs[0]); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans; L.new(B.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0]); return m
CAN = canvas("ACV_fc_canvas", ("#6d7365", "#979c89"), .30); CAN2 = canvas("ACV_fc_canvas_b", ("#7d8070", "#a7a996"), .30); pole = Y.grain_wood("ACV_fc_pole", "#332b22", "#6d6050", "z", rough=(.6, .8), fine=40, long_=2); rope = solid("ACV_fc_rope", "#a39c88", .9); peg = solid("ACV_fc_peg", "#3c352b", .8)
def tent(cx, cy, yaw, mat, w=2.9, l=3.6, hr=2.15, hs=.92, door=.5, lit=0, seed=0):
    """front = local -y; the ridge runs along local y"""
    r = random.Random(40 + seed); R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw, 4, "Z"); g0 = gz(cx, cy); W = lambda a, b, c: tuple(R @ Vector((a, b, c + g0))); ph = [r.uniform(0, 6) for _ in range(6)]; objs = []
    prof = [(-w / 2 - .02, .03), (-w / 2, hs * .5), (-w / 2, hs), (-w * .25, hs + (hr - hs) * .47), (0, hr), (w * .25, hs + (hr - hs) * .47), (w / 2, hs), (w / 2, hs * .5), (w / 2 + .02, .03)]; pr = np.array(Q.spline([(a, 0, b) for a, b in prof], 97))[:, [0, 2]]
    for k, (i, (a, b)) in enumerate(((24, prof[2]), (48, prof[4]), (72, prof[6]))): pr[i] = (a, b)      # the eaves and the ridge stay sharp
    nv = 60; V, F = [], []
    for j in range(nv + 1):
        v = j / nv; y = (v - .5) * l; sag = math.sin(math.pi * v)
        for i, (a, b) in enumerate(pr): u = i / 96; roof = 24 < i < 72; d = sag * (.07 if roof else .03) * (math.sin(math.pi * (i - 24) / 24) ** 2 if roof else 1) + .012 * math.sin(9 * v * math.pi + ph[0] + i * .1) * (.4 + (not roof)) + .008 * math.sin(17 * v + ph[1] + i * .23); s = 1 if a > 0 else -1; V.append(W(a - s * d * (.45 if roof else 1), y, b - (d + (.05 * sag if i == 48 else 0)) * (1 if roof else .1)))
    F = [(j * 97 + i, j * 97 + i + 1, (j + 1) * 97 + i + 1, (j + 1) * 97 + i) for j in range(nv) for i in range(96)]; o = K.mesh("ACV_fc_tent", V, F, mat); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[lp], "uv", ((o.data.loops[lp].vertex_index % 97) / 96 * 5.4, (o.data.loops[lp].vertex_index // 97) / nv * l)) for p in o.data.polygons for lp in p.loop_indices]; o.modifiers.new("t", "SOLIDIFY").thickness = .004; objs.append(o)
    hAt = lambda a: hr - (hr - hs) * min(1, abs(a) / (w / 2)) if abs(a) < w / 2 else hs
    for e in (-1, 1):      # the end walls; the front one is 2 flaps, tied back a little
        for s in (-1, 1):
            op = door if e < 0 else 0; V, F = [], []; nu = 26
            for j in range(31):
                t = j / 30
                for i in range(nu + 1): q = i / nu; a_in = op * w / 2 * (1 - t) ** .7 * .8; a = s * (a_in + (w / 2 - .01 - a_in) * q); z = .03 + (hAt(a) - .05) * t; V.append(W(a, e * (l / 2 - .02) + .030 * math.sin(q * 15 + ph[2] + s) * (1 - t) * (1 + 1.6 * (op > 0)) - (.10 * (1 - q) * (1 - t) if op else 0), z))
            F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(30) for i in range(nu)]; o = K.mesh("ACV_fc_flap", V, F, mat); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[lp], "uv", ((o.data.loops[lp].vertex_index % 27) / 26, (o.data.loops[lp].vertex_index // 27) / 30)) for p in o.data.polygons for lp in p.loop_indices]; o.modifiers.new("t", "SOLIDIFY").thickness = .004; objs.append(o)
        C.cyl("ACV_fc_tentpole", W(0, e * (l / 2 + .015), 0), W(0, e * (l / 2 + .015), hr + .14), .028, pole, 12); q = Vector(W(.05 * e, e * (l / 2 + 1.7), 0)); q.z = gz(q.x, q.y); K.tube("ACV_fc_rope", [W(0, e * (l / 2 + .015), hr + .05), tuple((Vector(W(0, e * (l / 2), hr)) + q) / 2 - Vector((0, 0, .04))), tuple(q)], .0055, rope, 2); C.cyl("ACV_fc_peg", (q.x, q.y, q.z - .05), (q.x, q.y, q.z + .13), .014, peg, 8)
    for s in (-1, 1):
        for t in (-.5, -.17, .17, .5): a_ = Vector(W(s * w / 2, t * l * .98, hs)); b_ = Vector(W(s * (w / 2 + .85), t * l * 1.04, 0)); b_.z = gz(b_.x, b_.y); K.tube("ACV_fc_rope", [tuple(a_), tuple((a_ + b_) / 2 - Vector((0, 0, .025))), tuple(b_)], .0045, rope, 2); C.cyl("ACV_fc_peg", (b_.x, b_.y, b_.z - .05), (b_.x, b_.y, b_.z + .11), .013, peg, 8)
    if lit: p = P.point("ACV_lantern_tent", W(.35, .3, 1.15), lit, .10); p.data.color = (1.0, .60, .27); p.visible_glossy = False
    return objs
if not DAY: TN = [(-4.9, 11.6, 14, CAN, E("TLIT", "26"), .55), (-8.8, 15.8, 22, CAN2, 0, .1), (3.7, 9.8, -16, CAN2, 0, .12), (7.8, 13.4, -20, CAN, 0, .2)]
else: TN = [(-6.6, 6.4, 6, CAN, 0, .35), (-1.9, 6.8, 0, CAN2, 0, .75), (2.8, 6.5, -4, CAN, 0, .15), (7.6, 6.9, 3, CAN2, 0, .5), (12.4, 6.4, -3, CAN, 0, .1)]
for i, (x, y, a, m_, l_, d_) in enumerate(TN): tent(x, y, math.radians(a), m_, lit=l_, door=d_, seed=i)
log("tents")
# ---------------------------------------------------------------- the jeep: open sides, a canvas top, no number and no badge
pt = FB.flat("ACV_fc_paint", FB.srgb("#566159"), rough=.42, coat=(.3, .15)); dk = solid("ACV_fc_dark", "#15191a", .7); st = FB.flat("ACV_fc_steel", FB.srgb("#8f9896"), rough=.3, metal=1.0); gl = FB.flat("ACV_fc_glass", FB.srgb("#1b2526"), rough=.08); top = CAN
def jeep(cx, cy, yaw):
    o = []; b = lambda n, c, s, m, rnd=.03: o.append(C.box("ACV_fc_jeep_" + n, c, s, m, rnd))
    b("tub", (-.62, 0, .78), (2.05, 1.42, .52), pt, .06); b("hood", (1.08, 0, .90), (1.25, 1.02, .30), pt, .07); b("nose", (1.66, 0, .80), (.10, 1.08, .50), pt, .04); b("frame", (.15, 0, .48), (3.3, .72, .12), dk, .02); b("floor", (.35, 0, .62), (.5, 1.34, .10), pt)
    for s in (-1, 1):
        b("fender", (1.18, s * .66, .86), (1.05, .34, .055), pt, .02); b("fenderdown", (.70, s * .66, .70), (.06, .34, .34), pt, .02); b("rearbox", (-1.15, s * .74, .72), (.95, .16, .40), pt, .04); o.append(Y.ell("ACV_fc_jeep_lamp", (1.715, s * .39, .88), (.07, .19, .19), st)); b("seat", (-.10, s * .34, 1.12), (.12, .44, .52), dk, .05); b("bench", (.12, s * .34, .92), (.44, .44, .12), dk, .04)
        for x in (1.18, -1.15): o += Y.wheel("ACV_fc_jeep_wheel", x, s * .69, .37, .20, dk, st, .42)
        for x, z in ((.52, 1.86), (-.55, 1.86), (-1.60, 1.80)): o.append(C.cyl("ACV_fc_jeep_bow", (x + (.10 if x > 0 else 0), s * .66, 1.02), (x, s * .64, z), .016, dk, 10))
    for i in range(7): b("slot", (1.712, (i - 3) * .075, .80), (.012, .030, .30), dk, .004)
    b("bumper", (1.86, 0, .52), (.09, 1.46, .13), pt, .02); b("screen", (.60, 0, 1.36), (.025, 1.16, .50), gl, .01); [b("screenbar", (.60, y, 1.36), (.05, .05, .58), pt, .01) for y in (-.61, 0, .61)]; [b("screenrail", (.60, 0, z), (.05, 1.27, .05), pt, .01) for z in (1.09, 1.64)]
    V, F = [], []; n, m = 44, 26
    for i in range(n + 1):
        for j in range(m + 1): u, v = i / n, j / m * 2 - 1; x = .66 - 2.34 * u; z = 1.90 - .08 * u - .10 * abs(v) ** 6 - .022 * math.sin(math.pi * 2 * u) ** 2 * (1 - v * v) - (.05 if False else 0); V.append((x, v * .70, z - (.34 * max(0, (abs(v) - .94) / .06) if abs(v) > .94 else 0)))
    F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]; q = K.mesh("ACV_fc_jeep_top", V, F, top); q.modifiers.new("t", "SOLIDIFY").thickness = .012; q.data.uv_layers.new(name="UVMap"); [setattr(q.data.uv_layers[0].data[lp], "uv", q.data.vertices[q.data.loops[lp].vertex_index].co.xy) for lp in range(len(q.data.loops))]; o.append(q)
    b("back", (-1.67, 0, 1.40), (.02, 1.30, .72), top, .005); o += [C.cyl("ACV_fc_jeep_spare", (-1.70, .18, 1.0), (-1.90, .18, 1.0), .36, dk, 36), C.cyl("ACV_fc_jeep_sparehub", (-1.89, .18, 1.0), (-1.915, .18, 1.0), .15, st, 24)]
    e = bpy.data.objects.new("ACV_fc_jeep", None); C.col().objects.link(e); [setattr(a, "parent", e) for a in o if a]; e.location = (cx, cy, gz(cx, cy) + .0); e.rotation_euler.z = yaw; return e
jeep(*((-3.15, 17.5, math.radians(-152)) if not DAY else (5.3, 12.6, math.radians(200)))); log("jeep")
# ---------------------------------------------------------------- the wireless set on a folding table
wood = Y.grain_wood("ACV_fc_table", "#40372c", "#8a7b66", "x", rough=(.42, .68), fine=30, long_=2.4); caseM = grain(FB.flat("ACV_fc_case", FB.srgb("#4d5853"), rough=.5), 380, .18, .0004); knob = solid("ACV_fc_knob", "#141718", .38); rubber = solid("ACV_fc_rubber", "#1a1d1e", .62); chrome = FB.flat("ACV_fc_chrome", FB.srgb("#a2aaa8"), rough=.22, metal=1.0); mark = solid("ACV_fc_mark", "#b9bdb2", .6)
TX, TY, TH = (.10, .10, .74) if not DAY else (-1.55, 2.6, .74); g_ = gz(TX, TY); TZ = g_ + TH; dm = emit("ACV_lantern_dial", "#ffb866", E("DIAL", "1.25") if not DAY else .35)
def table():
    for j in range(4): C.box("ACV_fc_plank", (TX, TY - .225 + j * .15, TZ - .012), (1.35, .146, .024), wood, .004)
    for sx in (-1, 1):
        C.box("ACV_fc_batten", (TX + sx * .5, TY, TZ - .036), (.05, .56, .026), wood, .004)
        for sy in (-1, 1): C.cyl("ACV_fc_leg", (TX + sx * .5, TY + sy * .25, TZ - .03), (TX + sx * .5, TY - sy * .25, g_), .016, pole, 10)
table(); SX, SY, SA = TX + (.17 if not DAY else 0), TY + .05, math.radians(9 if not DAY else -6); RS = Matrix.Translation((SX, SY, TZ)) @ Matrix.Rotation(SA, 4, "Z"); W = lambda a, b, c: tuple(RS @ Vector((a, b, c))); SW, SD, SH = .38, .25, .175; fy = -SD / 2
C.box("ACV_fc_set", W(0, 0, SH / 2 + .012), (SW, SD, SH), caseM, .012, SA); C.box("ACV_fc_panel", W(0, fy - .001, SH / 2 + .012), (SW - .030, .006, SH - .030), rubber, .003, SA); [C.box("ACV_fc_foot", W(sx * .15, sy * .09, .006), (.03, .03, .012), rubber, .002, SA) for sx in (-1, 1) for sy in (-1, 1)]
def dial(a, c, r, mat, d=.022, ring=True):
    C.cyl("ACV_fc_knob", W(a, fy - .003, c), W(a, fy - .003 - d, c), r, mat, 40, r2=r * .92); C.cyl("ACV_fc_knobtop", W(a, fy - .003 - d, c), W(a, fy - .0045 - d, c), r * .74, chrome if ring else mat, 40); t = rn.uniform(0, 6.28); C.cyl("ACV_fc_knobmark", W(a + r * .2 * math.cos(t), fy - .0052 - d, c + r * .2 * math.sin(t)), W(a + r * .8 * math.cos(t), fy - .0052 - d, c + r * .8 * math.sin(t)), .0010, mark, 8)
dial(.062, .118, .026, knob); dial(.132, .118, .020, knob); dial(.062, .052, .013, knob, .016, False); dial(.099, .052, .013, knob, .016, False); dial(.136, .052, .013, knob, .016, False)
for i in range(9): t = math.pi * (1.22 - 1.44 * i / 8); C.cyl("ACV_fc_tick", W(.062 + .031 * math.cos(t), fy - .0045, .118 + .031 * math.sin(t)), W(.062 + .036 * math.cos(t), fy - .0045, .118 + .036 * math.sin(t)), .0008, mark, 6)
MXC, MZC = -.055, .118; C.cyl("ACV_fc_meterring", W(MXC, fy - .002, MZC), W(MXC, fy - .012, MZC), .036, chrome, 56); f_ = C.cyl("ACV_lantern_dialface", W(MXC, fy - .0115, MZC), W(MXC, fy - .0125, MZC), .0315, dm, 56); t = math.radians(118); C.cyl("ACV_fc_needle", W(MXC, fy - .0135, MZC - .016), W(MXC + .036 * math.cos(t), fy - .0135, MZC - .016 + .036 * math.sin(t)), .0007, knob, 8)
for i in range(11): t = math.radians(150 - 12 * i); C.cyl("ACV_fc_metertick", W(MXC + .0335 * math.cos(t), fy - .0132, MZC - .016 + .0335 * math.sin(t)), W(MXC + (.0385 if i % 5 else .0410) * math.cos(t), fy - .0132, MZC - .016 + (.0385 if i % 5 else .0410) * math.sin(t)), .00055, knob, 6)
for i in range(6): C.box("ACV_fc_slot", W(-.140, fy - .0045, .078 + i * .015), (.070, .0024, .0065), knob, .002, SA)
C.cyl("ACV_fc_jewelring", W(-.055, fy - .002, .052), W(-.055, fy - .009, .052), .0078, chrome, 24); o = Y.ell("ACV_lantern_jewel", W(-.055, fy - .009, .052), (.011, .009, .011), emit("ACV_lantern_jewel", "#ffae52", 9 if not DAY else 1.5)); [C.cyl("ACV_fc_switch", W(a, fy - .003, .052), W(a, fy - .018, .058), .0030, chrome, 12) for a in (-.018, .010)]
for s in (-1, 1): K.tube("ACV_fc_handle", [W(s * (SW / 2 + .002), -.055, .07), W(s * (SW / 2 + .026), -.050, .07), W(s * (SW / 2 + .026), .050, .07), W(s * (SW / 2 + .002), .055, .07)], .0042, chrome, 3)
K.tube("ACV_fc_antenna", [W(.165, .09, SH), W(.166, .09, SH + .4), W(.172, .088, SH + 1.5)], .0024, chrome, 2); C.cyl("ACV_fc_antbase", W(.165, .09, SH + .01), W(.165, .09, SH + .045), .010, rubber, 20)
# the handset lies beside it, its curled cord runs to the front
HX, HY = -.30, -.10; hp = [W(HX - .075, HY + .045, .028), W(HX - .04, HY + .028, .044), W(HX, HY, .048), W(HX + .04, HY - .028, .044), W(HX + .075, HY - .045, .028)]; K.tube("ACV_fc_handset", hp, .0125, rubber, 5, kind="NURBS"); [C.cyl("ACV_fc_ear", W(HX + s * .070, HY - s * .042, .036), W(HX + s * .072, HY - s * .043, .008), .0245, rubber, 36, r2=.027) for s in (-1, 1)]
ax = np.array(Q.spline([(HX + .085, HY - .050, .018), (HX + .11, HY - .090, .010), (HX + .19, HY - .115, .011), (.0, fy - .055, .011), (.020, fy - .030, .018), (.024, fy - .008, .030)], 900)); d_ = np.gradient(ax, axis=0); d_ /= np.linalg.norm(d_, axis=1)[:, None]; a1 = np.cross(d_, (0, 0, 1.0)); a1 /= np.linalg.norm(a1, axis=1)[:, None]; a2 = np.cross(a1, d_); w_ = np.linspace(0, 2 * math.pi * 40, 900); hel = ax + (a1 * np.cos(w_)[:, None] + a2 * np.sin(w_)[:, None]) * .0062; hel[:, 2] = np.maximum(hel[:, 2], .0022); K.tube("ACV_fc_cord", [W(*p) for p in hel], .0016, rubber, 2)
P.tumbler(0, TX - .47, TY + .12, M, TZ); pd = Matrix.Translation((TX - .36, TY - .17, TZ)) @ Matrix.Rotation(math.radians(12), 4, "Z"); C.box("ACV_fc_pad", tuple(pd @ Vector((0, 0, .006))), (.125, .19, .011), solid("ACV_fc_paper", "#b5b4a6", .9), .001, math.radians(12)) if DAY else None
log("wireless")
# ---------------------------------------------------------------- trees round the water, dark shapes in mist
TP = C.tree_protos(); q_ = random.Random(3); far = []
if DAY:
    while len(far) < 3200:
        y = 29 + 322 * q_.random() ** 1.2; x = q_.uniform(-1, 1) * (34 + y * .95)
        if abs(x) > 250: continue
        k = q_.choice((0, 1, 2, 3)); far.append((x, y, gz(x, y) - .3, k, q_.uniform(8, 13)))
while len(far) < 420:
    x, y = q_.uniform(-190, 190), q_.uniform(2, 330)
    if y < 34 and abs(x) < 16 + y * .5 or 28 < y < YD + 24 and abs(x) < 92: continue
    if YD + 24 <= y < YD + 60 and abs(x) < 80 and q_.random() < .5: continue
    k = q_.choice((0, 1, 2, 3, 5)); far.append((x, y, gz(x, y) - .3, k, q_.uniform(1.6, 2.6) if k == 5 else q_.uniform(8, 13)))
if DAY:      # v4 (full-size check, 27 Dec): low bushes at the feet of the first rows, the trunks no longer stand there like pipes
    bq = random.Random(8)
    for x, y, _, k, h in list(far):
        if y < 78 and k != 5:
            for j in range(3): bx, by, bs = x + bq.uniform(-.9, .9), y - bq.uniform(.45, 1.1), bq.uniform(.9, 1.7); far.append((bx, by, gz(bx, by) - .22 * bs, 5, bs))
Q.put("ACV_wood_far", TP, far, 6).visible_shadow = False
if DAY: LF = T.tidy(TP); T.plant("ACV_wood_near", LF, [(-11.5, 14, 0, 11.5), (-2.6, 19.5, 1, 12), (14.6, 19, 2, 12.5), (19.5, 12, 0, 12), (-16, 9, 2, 11)], gz, .15, .10, seed=5, feet=False)
# ---------------------------------------------------------------- the bus on the dam: windows in a row, 2 headlights
B0, B1, BS = 500, 900, .40
if SHOT == "S02":
    bus = bpy.data.objects.new("ACV_bus", None); C.col().objects.link(bus); zb = CR + .05; body = solid("ACV_fc_busbody", "#2f3836", .5); win = emit("ACV_lantern_buswin", "#ffbe78", E("BUSW", "1.5")); parts = [C.box("ACV_fc_bus", (0, 0, 1.75), (9.2, 2.4, 2.5), body, .18), C.box("ACV_fc_busrack", (-.5, 0, 3.12), (6.4, 1.9, .16), body, .05)] + [C.box("ACV_lantern_buswindow", (-3.6 + i * 1.18, -1.206, 2.15), (.78, .02, .62), win, .02) for i in range(7)] + [C.cyl("ACV_fc_buswheel", (x, -1.24, .5), (x, 1.2, .5), .5, dk, 24) for x in (-2.9, 3.0)]
    hm = bpy.data.materials.new("ACV_lantern_bushalo"); hm.use_nodes = True; N, L = hm.node_tree.nodes, hm.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); t = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (1, .74, .42, 1); tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeVectorMath"); gr.operation = "LENGTH"; L.new(tc.outputs["Object"], gr.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(gr.outputs["Value"], mr.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 5; L.new(mr.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = E("BHALO", ".8"); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], em_.inputs[1]); L.new(t.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], ou.inputs[0])
    for s in (-1, 1): parts.append(Y.ell("ACV_lantern_buslamp", (4.72, s * .82, 1.05), (.22, .34, .34), emit("ACV_lantern_buslamp", "#ffe0a8", 70)))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1); h = FB.new_obj("ACV_lantern_bushalo", bm, [hm]); h.scale = (6.5,) * 3; h.location = (4.95, -1.5, 1.05); h.rotation_euler.x = math.radians(90); sys.path.insert(0, os.path.join(VEER, "chapter7")); import glow_soft_v1 as GL; GL.soft(hm, E("BHALO_K", ".5"), E("BHALO_A", ".045"), .75);      # v5 (27 Dec): no ball with a rim, and the road does not cut it
    h.visible_shadow = h.visible_diffuse = False; parts.append(h)
    ld = bpy.data.lights.new("ACV_lantern_busbeam", "SPOT"); ld.energy = E("BEAM", "26000"); ld.color = (1, .80, .52); ld.spot_size = math.radians(44); ld.spot_blend = .8; ld.shadow_soft_size = .2; lo = bpy.data.objects.new("ACV_lantern_busbeam", ld); C.col().objects.link(lo); lo.location = (4.95, 0, 1.1); lo.rotation_euler = (0, math.radians(-90 + 5) + math.radians(0), 0); lo.rotation_euler = Vector((1, 0, -.07)).to_track_quat("-Z", "Y").to_euler(); parts.append(lo)
    [setattr(p, "parent", bus) for p in parts]; bus.location = (0, YD, zb)
    for f, x in ((B0, -84.0), (B1, 76.0)): bus.location.x = x; bus.keyframe_insert("location", index=0, frame=f)
    for fc in bus.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k_, "interpolation", "LINEAR") for k_ in fc.keyframe_points]
    for q in parts:
        for f, v in ((1, True), (B0, False), (B1 + 1, True)): q.hide_render = v; q.keyframe_insert("hide_render", frame=f)
# ---------------------------------------------------------------- colour and light
RC.recolour(subjects=["ACV_fc_case", "ACV_fc_jeep"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.35, sat=.14, keep=["ACV_sun", "ACV_lantern"]); P.grey_leaves(.2, .95)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and not m.name.startswith(("ACV_fc_paint", "ACV_fc_knob", "ACV_fc_glass")): q.inputs["Coat Weight"].default_value = 0
if DAY: Q.green(.5)
if DAY:      # v2: the trunks 45 % darker, so the tents stay the brightest thing
    for m in bpy.data.materials:
        if m.node_tree and m.name.startswith("ACV_trunk"):
            for q in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
                i = q.inputs["Base Color"]; g_x = m.node_tree.nodes.new("ShaderNodeMix"); g_x.data_type = "RGBA"; g_x.blend_type = "MULTIPLY"; g_x.inputs[0].default_value = 1; g_x.inputs[7].default_value = (.42, .42, .42, 1); q.inputs["Coat Weight"].default_value = 0
                if i.links: m.node_tree.links.new(i.links[0].from_socket, g_x.inputs[6])
                else: g_x.inputs[6].default_value = i.default_value
                m.node_tree.links.new(g_x.outputs[2], i)
            log("bark darker", m.name)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
if DAY: LOW, TOP, SK, SN, EL, AZ, SC_ = (.46, .55, .54), (.20, .27, .28), E("SKY", ".80"), E("SUN", "4.6"), 22, E("AZ", "-138"), (1.0, .82, .60)
else: LOW, TOP, SK, SN, EL, AZ, SC_ = (.040, .060, .061), (.011, .020, .022), E("SKY", "1.0"), E("SUN", "1.1"), 34, E("AZ", "-118"), (.74, .90, .92)
Q.sky(TOP, LOW, SK, .5); s_ = Q.sun(SN, EL, AZ, 1.2 if DAY else 6, SC_); s_.data.color = SC_; s_.visible_glossy = DAY
if not DAY: Q.air([bpy.data.materials["ACV_fc_water"]], 26, 98, .86, tuple(v * 1.02 for v in LOW), SK)      # v4: the far water goes up into the mist, the shore stays dark
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_star"))], 16 if not DAY else 11, 260 if not DAY else 112, .95, tuple(v * .96 for v in LOW), SK)
if not DAY: k_ = P.area("ACV_fc_soft", (TX - 1.6, TY - 1.5, TZ + 1.5), W(0, 0, .08), (1.0, .7), E("SOFT", "7"), (.74, .92, .93)); k_.visible_glossy = True; g1 = P.point("ACV_lantern_dialglow", W(MXC, fy - .10, MZC), E("DGLOW", ".35"), .035); g1.data.color = (1, .66, .30); g1.visible_glossy = False
def mist(name, y, z0, z1, w, al, col, sp, seed):
    """a bank of mist over the water that drifts slowly"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (*col, 1); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp_ = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp_.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (w / 22, (z1 - z0) / 7, 1); L.new(uv.outputs[0], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 4; L.new(mp.outputs[0], no.inputs["Vector"])
    for f, a in ((1, 0), (FRAMES, 1)): mp.inputs["Location"].default_value = (seed + sp * a * FRAMES / 24, seed, 0); mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f); no.inputs["W"].default_value = seed + .035 * a * FRAMES / 24; no.inputs["W"].keyframe_insert("default_value", frame=f)
    for fc in m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
    r1 = N.new("ShaderNodeMapRange"); r1.interpolation_type = "SMOOTHSTEP"; r1.inputs[1].default_value = .32; r1.inputs[2].default_value = .68; L.new(no.outputs[0], r1.inputs[0]); rz = N.new("ShaderNodeValToRGB"); e = rz.color_ramp; e.interpolation = "EASE"; e.elements[0].color = (0, 0, 0, 1); e.elements[1].color = (0, 0, 0, 1); k = e.elements.new(.36); k.color = (1, 1, 1, 1); L.new(sp_.outputs[1], rz.inputs[0]); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(r1.outputs[0], a.inputs[0]); L.new(rz.outputs[0], a.inputs[1]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = al; L.new(a.outputs[0], b.inputs[0]); L.new(b.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
    o = K.mesh(name, [(-w / 2, y, z0), (w / 2, y, z0), (w / 2, y, z1), (-w / 2, y, z1)], [(0, 1, 2, 3)], m); q = o.data.uv_layers.new(name="UVMap"); [setattr(q.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = o.visible_diffuse = False; o.visible_glossy = True      # v4: the still water mirrors the mist too, or a hard dark band lies under the dam
mc = tuple(v * (1.5 if not DAY else 1.05) for v in LOW)
for i, (y, z0, z1, w, al, sp) in enumerate(((44, WLV + .02, 2.6, 110, .50, .030), (72, WLV + .02, 4.8, 170, .55, .022), (101, WLV + .02, 7.5, 230, .50, -.016))): mist(f"ACV_mistbank_{i}", y, z0, z1, w, al * (.6 if DAY else 1), mc, sp, i * 3.1) if not DAY else None
END = ((.14, TY - .98, TZ + .265), (.085, TY + .6, TZ + .150)); FO = W(-.02, fy - .012, .10)
if SHOT == "S02":
    cam = MV.path(FRAMES, [(0, (-.30, TY - .86, TZ + .235), (.02, TY + .6, TZ + .140), FO, 0, 40), (1, *END, FO, 0, 40)], fstop=E("FST", "2.4"), a=.20, hold=72); cd = cam.data
    for f in range(1, FRAMES + 1): sc.frame_set(f); mw = cam.matrix_world; d0 = (Vector(FO) - mw.translation).dot(-mw.col[2].xyz); u = float(SS((f - 555) / 60) - SS((f - 850) / 66)); cd.dof.focus_distance = 1 / ((1 - u) / d0 + u / 122.0); cd.dof.keyframe_insert("focus_distance", frame=f)
    # the glow's card stands 10 m nearer to us, in every frame exactly on the line from the lens to the near headlight
    cm_ = sc.camera; hb = bpy.data.objects["ACV_lantern_bushalo"]; hb.parent = None
    for f in range(1, FRAMES + 1):
        sc.frame_set(f); lp_ = bus.matrix_world @ Vector((4.94, -.82, 1.05)); v_ = cm_.matrix_world.translation - lp_; hb.location = lp_ + v_.normalized() * 10; hb.keyframe_insert("location", frame=f)
    sc.frame_set(1)
elif SHOT == "S04": MV.path(FRAMES, [(0, *END, FO, 0, 40), (1, *END, FO, 0, 40)], fstop=E("FST", "2.4"))
else: MV.path(FRAMES, [(0, (-6.4, 1.35, 1.35), (-5.2, 6.8, 1.10), (-5.6, 5.0, 1.0), 0, 30), (.35, (-3.1, .95, 1.30), (-1.9, 6.8, 1.08), (-1.7, 3.6, 1.0), 0, 30), (.66, (1.2, 1.1, 1.42), (2.6, 7.0, 1.25), (2.4, 4.8, 1.0), 0, 30), (1, (4.7, -.4, 3.70), (5.0, 14.0, 4.50), (5.4, 11.0, 1.0), 0, 30)], fstop=E("FST", "6.3"), a=.14, hold=24, even=E("EVEN", "1"))
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".80" if not DAY else "-.05"), log)
