"""CH12 S09, S12 (and S10 later): the press room before sunrise (Mac, 27 Dec 2026), from Chapter VII's press table v2. The same table, 1 microphone, 1 tumbler, rows of empty chairs, 1 window with grey light. Env SHOT:
  P09 the camera slides along the last row, the chair backs close to the lens, and rises over the empty chairs until the table with its 1 microphone stands in the middle, 528 frames
  P12 as he would see them: behind the empty chair's cane, past it to the microphone, focus from its small lamp to the empty rows; the lamp goes out (env LAMP, frame 480, on the word "imagination"), 552 frames; the window a bit brighter
  P10 the camera stands, only the focus travels: the glass, the microphone (338 to 368), the empty chair (562 to 592); the window gets a little brighter, the water trembles once at about 200; from 592 the camera sinks very slowly; 816 frames (PC, 27 Dec)
27 Dec: the tumbler is a clear glass of water now in all 3 (it was steel).
Nobody, no logo, nothing readable, nothing red (the small lamp is pale amber)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "P09"); os.environ.setdefault("FB1_FRAMES", {"P09": "528", "P10": "816"}.get(SHOT, "552")); sys.path[:0] = [HERE, os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[press]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(16); random.seed(16); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); T_ = .76; DAY2 = SHOT != "S07"
# ---------------------------------------------------------------- the room
wall = photo_grey("ACV_press_wall", "painted_plaster_wall", "#5c625e", "#828882", (.88, .97), .45, nstr=.45); dado = photo_grey("ACV_press_dado", "painted_plaster_wall", "#343c39", "#59625d", (.7, .9), .8, nstr=.5); flo = photo_grey("ACV_press_floor", "concrete_wall_006", "#2b302e", "#565c58", (.30, .55), .5, nstr=.3); rail = solid("ACV_press_rail", "#454c48", .6)
YW = 2.25; C.box("ACV_press_wall", (0, -7.1, 1.8), (16, .2, 3.6), wall, 0); C.box("ACV_press_dado", (0, -6.988, .5), (16, .024, 1.0), dado, 0); C.box("ACV_press_rail", (0, -6.98, 1.02), (16, .045, .045), rail, .004); C.box("ACV_press_ceiling", (0, -2.4, 3.66), (16, 10, .12), wall, 0); [C.box("ACV_press_beam", (0, y_, 3.5), (16, .16, .22), solid("ACV_press_beamc", "#4b524e", .8), .005) for y_ in (-5.2, -2.6, 0)]; C.box("ACV_press_floor", (0, -1, -.02), (16, 14, .04), flo, 0); C.box("ACV_press_wall", (0, YW + .1, 1.8), (16, .2, 3.6), wall, 0); C.box("ACV_press_dado", (0, YW - .012, .55), (16, .024, 1.1), dado, 0); C.box("ACV_press_rail", (0, YW - .02, 1.12), (16, .045, .045), rail, .006); C.box("ACV_press_skirt", (0, YW - .018, .06), (16, .036, .12), rail, .004)
for x in (4.6,): C.box("ACV_press_pillar", (x, YW - .10, 1.8), (.42, .22, 3.6), wall, .01)
# ---------------------------------------------------------------- the cloth: flat on top, long soft folds where it hangs
def cotton():
    m = photo_grey("ACV_press_cloth", "painted_plaster_wall", "#bfc4be", "#ced2cb", (.86, .98), 1.0, nstr=.10); return m
cl = cotton(); TW, TD, TY = 5.2, .82, .41; n = 1500; per = []; RR = .05
hw, hd = TW / 2, TD / 2; tot = 2 * (TW + TD)
for i in range(n):
    s = i / n * tot
    if s < TW: p = (-hw + s, -hd); nm = (0, -1)
    elif s < TW + TD: p = (hw, -hd + s - TW); nm = (1, 0)
    elif s < 2 * TW + TD: p = (hw - (s - TW - TD), hd); nm = (0, 1)
    else: p = (-hw, hd - (s - 2 * TW - TD)); nm = (-1, 0)
    cx, cy = max(-hw + RR, min(hw - RR, p[0])), max(-hd + RR, min(hd - RR, p[1])); d = Vector((p[0] - cx, p[1] - cy)); d = d.normalized() if d.length > 1e-6 else Vector(nm); per.append((cx + d.x * RR, cy + d.y * RR, d.x, d.y, s))
rf = np.random.default_rng(4); FO = [(rf.uniform(.10, .42), rf.uniform(0, 6.28), rf.uniform(.3, 1)) for _ in range(7)]; cen = np.cumsum(rf.uniform(.16, .52, 60)); wid = rf.uniform(.030, .075, 60); dep_ = rf.uniform(.35, 1.0, 60)
def fold(s, t):      # t 0 at the table's edge .. 1 at the floor: soft pipes that grow downwards and drift a little sideways
    v = 0.0
    for c, w, a in zip(cen, wid, dep_):
        q = (s + .05 * t * math.sin(c * 9) - c) / (w * (.42 + .95 * t ** .8))      # v2: narrow at the edge of the table, wider below
        if abs(q) < 3: v += a * math.exp(-q * q)
    return v * .031 * float(SS(t / .10)) * (.42 + .58 * float(SS(t / .9))) + .010 * math.sin(s * 5.1 + 2 * t) * t + .005 * math.sin(s * 13.7 + 1.3) * t      # v2: begins at the edge itself, half as deep, uneven
bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); rows = []; NZ = 46
for q in np.linspace(0, math.pi / 2, 7)[0:]: rows.append([(px - dx * .012 * (1 - math.sin(q)), py - dy * .012 * (1 - math.sin(q)), T_ + .003 - .012 * (1 - math.cos(q))) for px, py, dx, dy, s in per])
for j in range(1, NZ + 1): t = j / NZ; rows.append([(px + dx * (fold(s, t) + .015 * t), py + dy * (fold(s, t) + .015 * t), (T_ - .009) * (1 - t) + .018 + .006 * math.sin(s * 3) * t) for px, py, dx, dy, s in per])
vs = [[bm.verts.new((x, y + TY, z)) for x, y, z in r] for r in rows]; top_ = bm.faces.new(vs[0]); bm.faces.ensure_lookup_table()
for a, b in zip(vs, vs[1:]):
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
bm.normal_update()
for f in bm.faces:
    for lp in f.loops: v = lp.vert.co; lp[ul].uv = (v.x + v.y, v.y - v.z)
tc_ = FB.new_obj("ACV_press_cloth", bm, [cl], smooth=True); me_ = tc_.data; me_.polygons[0].use_smooth = False; [setattr(e_, "use_edge_sharp", True) for e_ in me_.edges if set(e_.vertices) <= set(range(n))]; log("cloth")
# ---------------------------------------------------------------- the empty chair: plain wood, cane back
chairm = Y.grain_wood("ACV_chair_wood", "#2a241d", "#66594a", "z", rough=(.35, .55), fine=40, long_=3); cane = grain(solid("ACV_chair_cane", "#8f8468", .8), 200, .5, .001)
def chair(x, y, yaw):
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"); W = lambda a, b, c: tuple(R @ Vector((a, b, c))); z_ = math.radians(yaw)
    for s_ in (-1, 1): K.tube(f"ACV_chair_post{s_}", [W(s_ * .215, .22, 0), W(s_ * .215, .23, .45), W(s_ * .222, .27, .84), W(s_ * .228, .33, 1.16)], .018, chairm, 6, kind="NURBS"); C.cyl(f"ACV_chair_leg{s_}", W(s_ * .21, -.20, 0), W(s_ * .21, -.20, .44), .018, chairm, 14)
    C.box("ACV_chair_seat", W(0, 0, .455), (.47, .46, .035), solid("ACV_chair_seatwood", "#4a4238", .5), .012, z_); C.box("ACV_chair_top", W(0, .318, 1.115), (.49, .028, .085), chairm, .013, z_); C.box("ACV_chair_low", W(0, .262, .74), (.44, .024, .045), chairm, .008, z_)
    for i in range(19): a = -.198 + i * .022; C.cyl(f"ACV_cane_v{i}", W(a, .268, .755), W(a, .312, 1.08), .0020, cane, 8)
    for j in range(14): h = .772 + j * .0225; yy = .268 + (h - .755) / .325 * .044; C.cyl(f"ACV_cane_h{j}", W(-.207, yy, h), W(.207, yy, h), .0020, cane, 8)
P10 = SHOT == "P10"; GX, GY, MX_, MY_ = (E("GX", ".15"), E("GY", ".14"), E("MX", "-.16"), E("MY", ".42")) if P10 else (.30, .43, -.36, .27); CX = 0.0; chair(.04, 1.12, -7)
if not DAY2: P.tumbler(0, .30, .43, M, T_ + .0035); w_ = bpy.data.materials.new("ACV_press_water"); w_.use_nodes = True; B = w_.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.02, .03, .03, 1); B.inputs["Roughness"].default_value = .02; bm = bmesh.new(); bm.faces.new([bm.verts.new((.30 + .0355 * math.cos(a), .43 + .0355 * math.sin(a), T_ + (.092 if not DAY2 else .040))) for a in np.linspace(0, 2 * math.pi, 49)[:-1]]); FB.new_obj("ACV_press_water", bm, [w_])
# ---------------------------------------------------------------- the microphones: 4 kinds, no logo on any
blk = solid("ACV_mic_black", "#16191a", .42); grm = grain(solid("ACV_mic_grey", "#5d6463", .38, metal=.5), 500, .08, .0002); chrome = FB.flat("ACV_mic_chrome", FB.srgb("#aab0af"), rough=.24, metal=1.0, coat=(0, .3)); foam = solid("ACV_mic_foam", "#24282a", .98); grain(foam, 420, .9, .0016); foam2 = solid("ACV_mic_foam2", "#4e5655", .98); grain(foam2, 420, .9, .0016); flag = solid("ACV_mic_flag", "#8b928f", .5); cab = solid("ACV_mic_cable", "#1b1e1f", .55)
gril = bpy.data.materials.new("ACV_mic_grille"); gril.use_nodes = True; N, L = gril.node_tree.nodes, gril.node_tree.links; B = N["Principled BSDF"]; B.inputs["Metallic"].default_value = 1; B.inputs["Roughness"].default_value = .34; B.inputs["Base Color"].default_value = (.32, .34, .34, 1); tc = N.new("ShaderNodeUVMap"); ck = N.new("ShaderNodeTexBrick"); ck.inputs["Scale"].default_value = 1; ck.inputs["Mortar Size"].default_value = .10; ck.inputs["Brick Width"].default_value = .5; ck.inputs["Row Height"].default_value = .5; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (46, 24, 1); L.new(tc.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], ck.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .0012; bp.invert = True; L.new(ck.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
def ball(name, r, sz, mat):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=r, calc_uvs=True); [setattr(v, "co", Vector((v.co.x, v.co.y, v.co.z * sz))) for v in bm.verts]; o = FB.new_obj(name, bm, [mat], smooth=True)
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    return o
def cable(x, y, z, out, seed):      # from the stand over the table's edge and down the cloth to the floor
    r = random.Random(seed); ex = x + r.uniform(-.10, .14); yy = [y, y - .05, .10, .012, -.030]; pts = [(x, y, z), (x + r.uniform(-.03, .03), y - .05, T_ + .008), (x + (ex - x) * .5 + r.uniform(-.03, .03), max(.04, y * .5), T_ + .0075), (ex, .012, T_ + .0072), (ex, -.018, T_ - .012), (ex + .01, -.075, T_ - .20), (ex + .02, -.098, T_ - .45), (ex + .03, -.115, .05), (ex + .10, -.22, .008), (ex + .10 + r.uniform(-.3, .5), -.9, .006), (ex + r.uniform(-.8, .8), -2.6, .006)]
    K.tube("ACV_mic_cable", [tuple(p) for p in Q.spline(pts, 90)], .0030, cab, 3)
def mic(kind, x, y, yaw, tilt, h=.13, seed=0):
    """its head points to the chair (+y) and up; yaw 0 = straight to the back"""
    parts = []; base = [P.lathe("ACV_mic_base", [(.0001, .018), (.012, .018), (.015, .014), (.052, .011), (.060, .006), (.061, 0), (.0001, 0)], blk if kind != "gray" else grm, (0, 0, 0), 56), C.cyl("ACV_mic_stem", (0, 0, .012), (0, 0, h), .0055, chrome, 18)] if kind != "tripod" else [C.cyl(f"ACV_mic_leg{i}", (0, 0, .055), (.075 * math.cos(a), .075 * math.sin(a), .004), .0036, chrome, 12) for i, a in enumerate((.6, 2.7, 4.75))] + [C.cyl("ACV_mic_stem", (0, 0, .05), (0, 0, h), .0055, chrome, 18)]
    if kind in ("ball", "gray", "tripod"):
        parts += [P.lathe("ACV_mic_body", [(.0001, -.150), (.0088, -.150), (.0100, -.146), (.0112, -.05), (.0150, .0), (.0190, .030), (.0205, .036), (.0205, .042), (.0001, .042)], blk if kind != "gray" else grm, (0, 0, 0), 44)]; b = ball("ACV_mic_grille", .0255, 1.06, gril); b.location.z = .062; parts += [b, C.cyl("ACV_mic_band", (0, 0, .058), (0, 0, .066), .0262, chrome, 44), C.cyl("ACV_mic_switch", (0, .0112, -.045), (0, .0140, -.045), .004, grm, 14)]
    elif kind == "foam":
        parts += [P.lathe("ACV_mic_body", [(.0001, -.165), (.0098, -.165), (.0105, -.160), (.0125, .0), (.0001, .0)], blk, (0, 0, 0), 40)]; b = ball("ACV_mic_foam", .034, 1.28, foam if seed % 2 else foam2); b.location.z = .045; q = C.box("ACV_mic_flag", (0, 0, -.018), (.058, .058, .050), flag, .004); parts += [b, q]
    elif kind == "neck":      # a thin bent neck that grows out of its foot
        bpy.data.objects.remove(base.pop()); base.append(K.tube("ACV_mic_neck", Q.spline([(0, 0, .012), (0, -.012, h * .45), (0, .004, h * .82), (0, .050, h * 1.05)], 40), .0036, chrome, 3)); b = ball("ACV_mic_foam", .0135, 1.8, foam); b.location = (0, .066, h * 1.10); b.rotation_euler.x = math.radians(-62); base.append(b); A = Matrix.Translation((x, y, T_ + .0035)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"); bpy.context.view_layer.update()
        for o in base: o.matrix_world = A @ o.matrix_world
        cable(x, y - .055, T_ + .008, 1, seed); return
    clip = C.cyl("ACV_mic_clip", (0, 0, -.062), (0, 0, -.030), .0148, blk, 28); parts.append(clip)
    A = Matrix.Translation((x, y, T_ + .0035)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"); H_ = A @ Matrix.Translation((0, 0, h)) @ Matrix.Rotation(math.radians(-(90 - tilt)), 4, "X") @ Matrix.Translation((0, 0, .046)); bpy.context.view_layer.update()
    for o in base: o.matrix_world = A @ o.matrix_world
    for o in parts: o.matrix_world = H_ @ o.matrix_world
    tail = H_ @ Vector((0, 0, -.155)); K.tube("ACV_mic_tail", [tuple(p) for p in Q.spline([tuple(tail), tuple(H_ @ Vector((0, 0, -.19))), (tail.x, tail.y - .055, (tail.z + T_) / 2), (x, y - .10, T_ + .012), (x + .01, y - .10, T_ + .008)], 30)], .0030, cab, 3); cable(x + .01, y - .10, T_ + .008, 1, seed)
ROW = [("foam", -2.18, .30, -6, 30, .11), ("ball", -1.93, .24, 5, 34, .13), ("tripod", -1.66, .31, -4, 38, .16), ("neck", -1.44, .25, 0, 52, .24), ("foam", -1.20, .30, 6, 32, .12), ("gray", -.98, .23, -5, 34, .14), ("ball", -.77, .31, -10, 36, .12), ("foam", -.57, .24, -12, 36, .15), ("neck", -.41, .33, -8, 55, .23), ("tripod", -.27, .23, -10, 38, .13), ("foam", -.12, .29, -3, 36, .10), ("ball", .02, .23, 2, 38, .12), ("gray", .16, .30, 10, 36, .15), ("foam", .52, .27, 14, 34, .12), ("ball", .75, .30, 10, 34, .13), ("neck", .98, .25, 6, 52, .24), ("foam", 1.24, .30, -4, 32, .12), ("tripod", 1.52, .26, 5, 36, .15)]
if DAY2: ROW = [("ball", MX_, MY_, 38, 20, .12)]
for i, (k, x, y, yaw, tl, h) in enumerate(ROW): mic(k, x, y, yaw, tl, h, i)
log("microphones", len(ROW))
# ---------------------------------------------------------------- the rows of empty chairs: 1 chair, joined, then copies
old = set(bpy.data.objects); chair(0, 0, 180); new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = next(o for o in new if o.name.startswith("ACV_chair_seat")); bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); one = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); one.name = "ACV_chair_row"; r9 = random.Random(9); first = True
for j, y in enumerate((-1.75, -2.70, -3.65, -4.60)):
    for i in range(8):
        x = (-2.62 + i * .66) + (.34 if i > 3 else 0); q = one if first else one.copy(); first = False
        if q is not one: C.col().objects.link(q)
        q.location = (x + r9.gauss(0, .022), y + r9.gauss(0, .03), 0); q.rotation_euler.z = math.radians(r9.gauss(0, 3.2) + (-16 if (i, j) == (5, 1) else 0))
# ---------------------------------------------------------------- the left wall with its window, bars outside, a grey sky
XW, WY, WZ, WW, WH = -4.1, -1.7, 1.78, 1.9, 1.45; fr = solid("ACV_press_frame", "#59615c", .7); iron = solid("ACV_press_bar", "#1e2322", .6)
for y0, y1, z0, z1 in ((-8, WY - WW / 2, 0, 3.6), (WY + WW / 2, 2.4, 0, 3.6), (WY - WW / 2, WY + WW / 2, 0, WZ - WH / 2), (WY - WW / 2, WY + WW / 2, WZ + WH / 2, 3.6)): C.box("ACV_press_wall", (XW - .11, (y0 + y1) / 2, (z0 + z1) / 2), (.22, y1 - y0, z1 - z0), wall, 0)
for y0, y1 in ((-8, WY - WW / 2 - .001), (WY - WW / 2, WY + WW / 2), (WY + WW / 2 + .001, 2.4)): C.box("ACV_press_dado", (XW + .012, (y0 + y1) / 2, .5), (.024, y1 - y0, 1.0), dado, 0); C.box("ACV_press_rail", (XW + .02, (y0 + y1) / 2, 1.02), (.045, y1 - y0, .045), rail, .004)
for c, s_ in (((WY - WW / 2 + .03, WZ), (.06, WH)), ((WY + WW / 2 - .03, WZ), (.06, WH)), ((WY, WZ + WH / 2 - .03), (WW, .06)), ((WY, WZ - WH / 2 + .03), (WW, .06)), ((WY, WZ), (.05, WH)), ((WY, WZ + .30), (WW, .045))): C.box("ACV_press_frame", (XW - .05, c[0], c[1]), (.10, s_[0], s_[1]), fr, .004)
C.box("ACV_press_sill", (XW + .05, WY, WZ - WH / 2 - .02), (.22, WW + .16, .045), fr, .006); [C.cyl("ACV_press_bar", (XW - .15, WY - WW / 2 + .16 + k * .176, WZ - WH / 2), (XW - .15, WY - WW / 2 + .16 + k * .176, WZ + WH / 2), .008, iron, 10) for k in range(10)]
skm = emit("ACV_sun_sky", "#8fa6a5", E("WSKY", ".95" if SHOT == "P12" else ".62")); sk_ = C.box("ACV_sun_sky", (XW - 2.2, WY, 2.0), (.02, 9, 7), skm, 0); sk_.visible_diffuse = False; sk_.visible_shadow = False; log("chairs, window")
# ---------------------------------------------------------------- the microphone's small lamp, on its foot, towards the empty chair
LMP = emit("ACV_lantern_micled", "#ffd08a", 30.0); lx, ly = (MX_ + .012, MY_ + .040) if not P10 else (MX_ + .020, MY_ - .036); Y.ell("ACV_lantern_micled", (lx, ly, T_ + .0185), (.0034, .0034, .0024), LMP); lg = P.point("ACV_lantern_micglow", (lx, ly + .004, T_ + .030), E("LED", ".018"), .003); lg.data.color = (1, .74, .40); lg.visible_glossy = False
if False:      # 1 typed sheet: rows of small grey marks, no letters
    pm = bpy.data.materials.new("ACV_press_sheet"); pm.use_nodes = True; N, L = pm.node_tree.nodes, pm.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .85; W_, H_ = 620, 877; im = np.ones((H_, W_)) * .80; r = np.random.default_rng(8); y = 96
    for ln in range(27):
        x = 78 + (40 if ln in (0, 8, 17) else 0); end = W_ - r.integers(70, 120) if ln not in (7, 16, 26) else r.integers(220, 420)
        if ln in (2,): y += 22
        while x < end:
            for _ in range(int(r.integers(2, 9))):
                a_ = r.uniform(.30, .52); hh = int(r.choice((6, 6, 6, 9))); im[y - hh:y, x:x + 4] = a_; im[y - hh + 2:y - 1, x + 1:x + 3] = r.uniform(.45, .8); x += 6
            x += 7
        y += 26 if ln not in (7, 16) else 40
    img = bpy.data.images.new("ACV_press_sheet", W_, H_); a_ = np.ones((H_, W_, 4), np.float32); a_[..., :3] = im[::-1, :, None] * np.array([1, .985, .94]); img.pixels.foreach_set(a_.ravel()); img.pack(); t = N.new("ShaderNodeTexImage"); t.image = img; L.new(t.outputs[0], B.inputs["Base Color"]); nu, nv = 40, 56; V, F_ = [], []
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = i / nu * 2 - 1, j / nv * 2 - 1; V.append((u * .105, v * .1485, .0008 + .010 * max(0, u * .6 + v * .8 - .55) ** 2 * 2.2 + .0014 * (1 - abs(v)) * (1 + math.sin(u * 2.4)) + .006 * abs(u) ** 6 * (v < 0) * abs(v) ** 3))
    o = K.mesh("ACV_press_sheet", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], pm); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[lp], "uv", ((o.data.loops[lp].vertex_index % (nu + 1)) / nu, (o.data.loops[lp].vertex_index // (nu + 1)) / nv)) for p in o.data.polygons for lp in p.loop_indices]; o.location = (.03, .40, T_ + .0045); o.rotation_euler.z = math.radians(-7); s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = .0002; s.offset = 1
RC.recolour(subjects=["ACV_mic", "ACV_tumbler", "ACV_press_cloth", "ACV_press_sheet"], warm=[], warm_emit=[], subject_sat=.35, sat=.14, keep=["ACV_sun", "ACV_lantern", "ACV_press_sheet", "ACV_mic_grille"])
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith(("ACV_press", "ACV_mic_foam", "ACV_chair", "ACV_mic_flag")): q.inputs["Coat Weight"].default_value = 0
if DAY2:      # a clear glass, 2/3 full; built after the recolour. Its shadow is light, as a real one's (no caustics in the render)
    def clear(n, ior, tint):
        m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (*tint, 1); B.inputs["Roughness"].default_value = .015; B.inputs["IOR"].default_value = ior; B.inputs["Transmission Weight"].default_value = 1; B.inputs["Coat Weight"].default_value = E("GCOAT", ".6"); B.inputs["Coat Roughness"].default_value = .02; o_ = next(q for q in N if q.type == "OUTPUT_MATERIAL"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.72, .76, .75, 1); lp = N.new("ShaderNodeLightPath"); L.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L.new(B.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0]); return m
    z0 = T_ + .0035; gl = clear("ACV_clear_glass", E("IORG", "1.14"), (.93, .97, .96)); wa = clear("ACV_clear_water", 1.33, (.95, .98, .97)); P.lathe("ACV_clear_tumbler", [(.0001, 0), (.0285, 0), (.0305, .0025), (.0372, .1155), (.0366, .1170), (.0356, .1160), (.0292, .0110), (.0270, .0085), (.0001, .0085)], gl, (GX, GY, z0), 96)
    WL = .076; RI = lambda z: .0292 + (.0356 - .0292) * (z - .011) / .105 + .0006; NR, NA = 60, 96; V, F_ = [(0, 0, WL)], []; rr = [RI(WL) * (j + 1) / NR for j in range(NR)]; [V.append((q * math.cos(2 * math.pi * i / NA), q * math.sin(2 * math.pi * i / NA), WL)) for q in rr for i in range(NA)]; prof = [(RI(.045), .045), (RI(.012), .012), (.0274, .0080), (.0001, .0080)]; [V.append((q * math.cos(2 * math.pi * i / NA), q * math.sin(2 * math.pi * i / NA), z)) for q, z in prof for i in range(NA)]
    F_ += [(0, 1 + i, 1 + (i + 1) % NA) for i in range(NA)]; F_ += [(1 + j * NA + i, 1 + (j + 1) * NA + i, 1 + (j + 1) * NA + (i + 1) % NA, 1 + j * NA + (i + 1) % NA) for j in range(NR + len(prof) - 1) for i in range(NA)]; wo = K.mesh("ACV_clear_waterbody", V, F_, [wa]); [setattr(p, "use_smooth", True) for p in wo.data.polygons]; wo.location = (GX, GY, z0)
    if P10:      # it trembles once: rings from the edge, less than half a millimetre, gone after 2 seconds
        wo.shape_key_add(name="Basis"); ks = [wo.shape_key_add(name=n) for n in ("a", "b")]; kk = 2 * math.pi / .0125
        for k_, fn in zip(ks, (math.cos, math.sin)):
            k_.slider_min, k_.slider_max = -1, 1
            for i in range(1 + NR * NA): x, y, z = V[i]; q = math.hypot(x, y); k_.data[i].co.z = z + E("RIP", ".00045") * fn(kk * q) * (.35 + .65 * q / rr[-1])
        for f in range(190, 262):
            u = f - 196; e_ = 0 if u < 0 else min(1, u / 4) * math.exp(-u / 15) * (1 - max(0, (u - 45) / 20) if u < 65 else 0)
            for k_, v in zip(ks, (math.cos(u * 1.05), math.sin(u * 1.05))): k_.value = e_ * v; k_.keyframe_insert("value", frame=f)
    log("glass")
# ---------------------------------------------------------------- light
Q.sky((.010, .018, .020), (.030, .050, .050), .4, .5); sc = bpy.context.scene
if not DAY2:
    a = P.area("ACV_press_warm", (.35, .10, 2.9), (.05, .75, .8), (.55, .35), E("WARM", "34"), (1.0, .66, .36)); a.data.color = (1.0, .64, .34); a.visible_glossy = True; b = P.area("ACV_press_cool", (-3.6, -3.2, 2.6), (0, .6, .8), (2.4, 1.6), E("COOL", "42"), (.72, .92, .92)); b.data.color = (.70, .92, .92)
    FL = [(26, -2.6, 1.0), (49, -.9, .7), (88, -1.7, 1.0), (106, .5, .55), (131, -2.2, .9), (168, -.6, 1.0), (184, .9, .7), (212, -1.5, 1.0), (246, .3, .9), (262, -1.0, .6), (296, 1.1, 1.0), (322, -.5, 1.0), (338, .6, .6), (372, -1.2, 1.0), (398, .8, .9), (431, -.2, 1.0)]
    for i, (f, x, e) in enumerate(FL):      # a flash is 1 bright frame, a weak one after it, then dark; its light is small, so the shadows on the wall are sharp
        l = P.point(f"ACV_flash_{i}", (x, -1.35 - .35 * (i % 3), .86 + .07 * (i % 3)), 0, .022); l.data.color = (.90, .97, 1.0); l.visible_glossy = True; en = E("FLASH", "330") * e
        for g, v in ((f - 1, 0), (f, en), (f + 1, en * .30), (f + 2, en * .05), (f + 3, 0)): l.data.energy = v; l.data.keyframe_insert("energy", frame=g)
        for fc in l.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", "CONSTANT") for k in fc.keyframe_points]
        for g, h in ((1, True), (f, False), (f + 3, True)): l.hide_render = h; l.keyframe_insert("hide_render", frame=g)
else:      # before sunrise: the window is the light, a little of it comes back from the room
    a = P.area("ACV_sun_window", (XW + .16, WY, WZ + .1), (.2, -.6, .55), (WW * .95, WH * .95), E("WIN", "340" if SHOT == "P12" else "230"), (.80, .92, .92)); a.data.color = (.80, .92, .92); a.visible_camera = False; a.data.spread = math.radians(125); a.visible_glossy = False; d = P.area("ACV_press_back", (2.6, -5.8, 3.2), (0, -1.0, .7), (3, 2), E("BACK", "26" if P10 else "70"), (.70, .90, .92)); d.data.color = (.70, .90, .92); d.visible_camera = False; d.visible_glossy = False
    if P10:      # the morning comes: the window a little brighter through the whole shot
        em = next(n for n in skm.node_tree.nodes if n.type == "EMISSION")
        for f, u in ((1, E("U0", ".50")), (FRAMES, E("U1", "1.05"))): a.data.energy = E("WIN", "230") * u; a.data.keyframe_insert("energy", frame=f); em.inputs[1].default_value = E("WSKY", ".62") * u; em.inputs[1].keyframe_insert("default_value", frame=f)
    if SHOT == "P12":
        lf = int(E("LAMP", "480")); em = next(n for n in LMP.node_tree.nodes if n.type == "EMISSION"); v0, e0 = em.inputs[1].default_value, lg.data.energy
        for f, u in ((lf - 1, 1), (lf, .25), (lf + 1, 0)): em.inputs[1].default_value = v0 * u; em.inputs[1].keyframe_insert("default_value", frame=f); lg.data.energy = e0 * u; lg.data.keyframe_insert("energy", frame=f)
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
if SHOT == "P09": MV.path(FRAMES, [(0, (2.35, -5.62, 1.16), (-1.9, -1.75, 1.12), (1.3, -4.7, 1.0), 0, 30), (.42, (1.15, -5.80, 1.42), (-.85, -.9, .92), (.2, -3.6, .95), 0, 31), (1, (-.10, -5.45, 2.10), (-.02, .20, .74), (-.36, .27, .90), 0, 36)], fstop=E("FST", "4.5"), a=.14, hold=72)
elif P10:
    CA, LK = Vector((0, E("CY", "-.60"), E("CZ", ".965"))), Vector((.0, 1.0, E("LZ", ".886"))); cam = MV.path(FRAMES, [(0, tuple(CA), tuple(LK), (0, .4, .9), 0, 45), (1, (0, CA.y, CA.z - .055), (0, 1.0, LK.z - .008), (0, .4, .9), 0, 45)], fstop=E("FST", "2.0"), a=.30, clip=.02, f0=592)
    D = [(q - CA).dot((LK - CA).normalized()) for q in (Vector((GX, GY - .034, .85)), Vector((MX_, MY_ + .02, .92)), Vector((.04, 1.42, .95)))]; log("focus", [round(d, 3) for d in D])
    for f in range(1, FRAMES + 1): u, v = float(SS((f - 338) / 30)), float(SS((f - 562) / 30)); cam.data.dof.focus_distance = 1 / ((1 - u) / D[0] + u * (1 - v) / D[1] + u * v / D[2]); cam.data.dof.keyframe_insert("focus_distance", frame=f)
else: MV.path(FRAMES, [(0, (.10, 1.92, 1.05), (-.25, .10, .84), (.05, 1.40, 1.02), 0, 32), (.36, (-.44, 1.72, 1.10), (-.34, -.2, .80), (-.36, .30, .82), 0, 32), (.70, (-.62, 1.32, 1.12), (-.30, -1.2, .78), (-.36, .30, .84), 0, 32), (1, (-.62, 1.20, 1.17), (-.20, -2.4, .60), (0, -2.4, .9), 0, 32)], fstop=E("FST", "4.0"), a=.14, hold=96, even=.6)
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or ("1,400,700" if P10 else "1,262,528"), E("EXP", ".35"), log)
