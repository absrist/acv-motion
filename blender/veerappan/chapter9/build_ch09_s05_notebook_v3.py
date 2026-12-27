"""CH09 S05 and S08: the notebook on a flat rock (Mac, 26 Dec 2026). Our own prop, never shown as the real one; the writing is only marks, never a letter.
  S05 half round it at page height: a leaf close to the lens, then the pages stand up against the morning light, 1 after the other, and lie down | S08 low along a row of small dots, 1 after the other, and on over the empty page; there it stops
  SHOT=S05 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s05_notebook_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S05"); os.environ.setdefault("FB1_FRAMES", {"S05": "984", "S08": "528"}[SHOT]); sys.path[:0] = [os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[notebook]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(4); random.seed(4); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); LAST = SHOT == "S08"
# ---------------------------------------------------------------- the flat rock and the forest behind it
rock = photo_grey("ACV_nb_rock", "concrete_wall_006", "#4a4f4a", "#8b8d83", (.72, .95), 1.1, nstr=.9)
def H(X, Y_):
    d = np.sqrt((X / 1.35) ** 2 + (Y_ / .95) ** 2) + .10 * Q.fbm(X, Y_, .8, 3, 6); flat = 1 - SS((d - .72) / .42); return -.62 + .62 * flat + .008 * Q.fbm(X, Y_, .55, 4, 2) * SS((np.sqrt(X * X + Y_ * Y_) - .17) / .12) + .0014 * Q.fbm(X, Y_, .07, 3, 9)
C.terrain("ACV_nb_rock", -1.9, 1.9, -1.5, 1.5, (520, 420), H, rock); soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#33342c", "#6b6756", (.9, 1), .42, nstr=.5); fl, FL = C.terrain("ACV_nb_ground", -60, 60, -60, 60, (260, 260), lambda X, Y_: -.55 + .10 * Q.fbm(X, Y_, 4, 3, 3) + np.clip((np.hypot(X, Y_) - 12) / 50, 0, 1) ** 1.2 * 8, soil); gf = lambda x, y: float(C.ground_z(FL, np.array([x]), np.array([y]))[0])
# ---------------------------------------------------------------- pages: ruled paper with marks that look like a hand, and aren't any letter
PW, PH = .162, .206; W_, H_ = 648, 824
def page(seed, kind="write"):
    r = np.random.default_rng(seed); im = np.ones((H_, W_, 3)) * np.array([.80, .785, .72]) * (1 + .018 * Q.fbm(*np.meshgrid(np.linspace(0, 4, W_), np.linspace(0, 5, H_)), 1, 4, seed)[..., None]); ls = 32
    for y in range(92, H_ - 24, ls): im[y:y + 2] *= np.array([.86, .90, .92])
    im[:, 84:86] *= np.array([.84, .86, .86])
    def stroke(pts, w, dk):
        p = np.asarray(pts); n = max(2, int(np.hypot(*(np.diff(p, axis=0).T)).sum() * 1.6)); t = np.linspace(0, len(p) - 1, n); xs, ys = np.interp(t, range(len(p)), p[:, 0]), np.interp(t, range(len(p)), p[:, 1]); pr = 1 + .35 * np.sin(t * 1.7 + seed)
        for x, y, q in zip(xs, ys, pr):
            x0, y0 = int(x), int(y); R = 2
            for yy in range(max(0, y0 - R), min(H_, y0 + R + 1)):
                for xx in range(max(0, x0 - R), min(W_, x0 + R + 1)):
                    a = max(0, 1 - max(0, math.hypot(xx - x, yy - y) - w * q * .5) / .8) * dk; im[yy, xx] = np.minimum(im[yy, xx], im[yy, xx] * (1 - a) + np.array([.17, .20, .25]) * a)
    def word(x, y, n, amp):      # loops and bars that run on: rhythm of a hand, no letter
        pts = []; q = x
        for _ in range(n):
            k = r.choice(4, p=(.50, .06, .34, .10)); w = r.uniform(7, 12); h = amp * r.uniform(.6, 1.15)
            if k == 0: pts += [(q + w * .5 + w * .5 * math.cos(a), y - h * .5 - h * .5 * math.sin(a)) for a in np.linspace(3.6, -2.4, 12)]
            elif k == 1: pts += [(q, y - 2), (q + w * .3, y - h), (q + w * .6, y - 1), (q + w, y - h * .5)]
            elif k == 2: pts += [(q + w * a, y - h * .55 * (1 + math.sin(a * 6.28 + 1))) for a in np.linspace(0, 1, 9)]
            else: pts += [(q, y - h * .4), (q + w * .5, y), (q + w * .9, y - h * .9), (q + w * .7, y - h * .3), (q + w * 1.1, y - 2)]
            q += w * r.uniform(.95, 1.2)
        stroke(pts, 1.25, .74); return q
    if kind in ("write", "pray"):
        rows = list(range(92, H_ - 30, ls)); stop = r.integers(len(rows) - 5, len(rows)) if kind == "write" else 19
        for k, y in enumerate(rows[:stop]):
            if kind == "pray" and k % 5 == 4: continue
            x = 100 + r.uniform(-3, 5) + (60 if kind == "pray" else 0); end = W_ - (r.uniform(24, 90) if kind == "write" else r.uniform(40, 120)); end = r.uniform(240, 460) if kind == "write" and r.random() < .16 else end
            while x < end - 30: x = word(x, y - 3 + r.uniform(-1.5, 1.5), int(r.integers(2, 6)), 15) + r.uniform(9, 16)
    if kind == "dots":
        for i in range(15): x = 112 + i * 34 + r.uniform(-1.5, 1.5); stroke([(x, 92 + ls - 9 + r.uniform(-1, 1)), (x + 1.2, 92 + ls - 8)], 3.6, .92)
    return np.clip(im, 0, 1)
def img(name, a):
    i = bpy.data.images.new(name, W_, H_); q = np.ones((H_, W_, 4), np.float32); q[..., :3] = a[::-1]; i.pixels.foreach_set(q.ravel()); i.pack(); return i
def paper(name, front, back):
    """front = seen when it lies on the right, back = when it lies on the left; the light comes through"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; a = N.new("ShaderNodeTexImage"); a.image = front; L.new(uv.outputs[0], a.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (-1, 1, 1); mp.inputs["Location"].default_value = (1, 0, 0); L.new(uv.outputs[0], mp.inputs[0]); b = N.new("ShaderNodeTexImage"); b.image = back; L.new(mp.outputs[0], b.inputs[0])
    g = N.new("ShaderNodeNewGeometry"); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(g.outputs["Backfacing"], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[6]); L.new(b.outputs[0], mx.inputs[7]); d = N.new("ShaderNodeBsdfPrincipled"); d.inputs["Roughness"].default_value = .82; d.inputs["Specular IOR Level"].default_value = .25; L.new(mx.outputs[2], d.inputs["Base Color"]); mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L.new(a.outputs[0], mu.inputs[6]); L.new(b.outputs[0], mu.inputs[7])
    t = N.new("ShaderNodeBsdfTranslucent"); mf = N.new("ShaderNodeMix"); mf.data_type = "RGBA"; mf.inputs[0].default_value = E("THRU", ".16"); L.new(mx.outputs[2], mf.inputs[6]); L.new(mu.outputs[2], mf.inputs[7]); L.new(mf.outputs[2], t.inputs[0]); s = N.new("ShaderNodeMixShader"); s.inputs[0].default_value = E("TRANS", ".42"); L.new(d.outputs[0], s.inputs[1]); L.new(t.outputs[0], s.inputs[2]); L.new(s.outputs[0], ou.inputs[0]); return m
TURNS = [(70, 150), (205, 300), (330, 412), (470, 570), (640, 730), (800, 900)] if not LAST else []; NT = len(TURNS); IM = [img(f"ACV_nb_page{i}", page(30 + i)) for i in range(2 * NT + 2)] if not LAST else [img("ACV_nb_pray", page(77, "pray")), img("ACV_nb_dots", page(78, "dots"))]; BL = img("ACV_nb_plain", page(5, "plain")); log("pages")
HS = .0085; hR = lambda k: HS * (.62 - .035 * k); hL = lambda k: HS * (.38 + .035 * k); GUT = .013      # stack heights after k turned pages
def rest(h, n=40):
    """angles along a lying page: up out of the gutter, then flat"""
    u = (np.arange(n) + .5) / n * PW; return np.arctan(h / GUT * 1.0 * np.exp(-u / GUT))
def strip(ang, n=40): d = PW / n; return np.concatenate([[0], np.cumsum(np.cos(ang) * d)]), np.concatenate([[0], np.cumsum(np.sin(ang) * d)])
NV = 30
def sheet(name, ang, mat, dz=0.0, wav=0.0, seed=0):
    x, z = strip(ang); r = np.random.default_rng(seed); ph = r.uniform(0, 6, 3); V = [(x[i], (j / NV - .5) * PH, z[i] + dz + wav * (i / 40) ** 2 * math.sin(j / NV * 4 + ph[0]) * .5) for j in range(NV + 1) for i in range(41)]; F = [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(NV) for i in range(40)]; o = K.mesh(name, V, F, mat); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[lp], "uv", ((o.data.loops[lp].vertex_index % 41) / 40, (o.data.loops[lp].vertex_index // 41) / NV)) for p in o.data.polygons for lp in p.loop_indices]; return o
Z0 = .0046; col_ = solid("ACV_nb_cover", "#46565a", .72); grain(col_, 260, .25, .0005); edge = solid("ACV_nb_edge", "#b9b5a5", .9); objs = []
for s_ in (-1, 1): b = C.box("ACV_nb_cover", (s_ * (PW / 2 + .002), 0, Z0 - .0014), (PW + .006, PH + .006, .0016), col_, .0007); objs.append(b)
C.cyl("ACV_nb_spine", (0, -PH / 2 - .003, Z0 - .0002), (0, PH / 2 + .003, Z0 - .0002), .0022, col_, 16)
def block(side, h, name):      # the lying pages under the top one: thin layers, their edges a little uneven
    n = 11
    for k in range(n): a = rest(h * (k + .3) / n); a = a if side > 0 else math.pi - a; o = sheet(f"{name}{k}", a, PL, Z0 + .0003, .0004, 50 + k + (side > 0) * 20); o.location.y = rn.uniform(-.0005, .0005); o.location.x = rn.uniform(-.0006, .0006)
PL = paper("ACV_nb_paper_plain", BL, BL); block(1, hR(NT), "ACV_nb_right"); block(-1, hL(0), "ACV_nb_left")
if LAST: sheet("ACV_nb_top_right", rest(hR(NT) * 1.03), paper("ACV_nb_paper_dots", IM[1], BL), Z0 + .0004, .0005, 3); sheet("ACV_nb_top_left", math.pi - rest(hL(0) * 1.05), paper("ACV_nb_paper_pray", IM[0], IM[0]), Z0 + .0010, .0005, 4)
else:
    sheet("ACV_nb_top_right", rest(hR(NT) * 1.02), paper("ACV_nb_paper_r", IM[2 * NT + 1], BL), Z0 + .0004, .0005, 3); sheet("ACV_nb_top_left", math.pi - rest(hL(0) * 1.05), paper("ACV_nb_paper_l", BL, IM[0]), Z0 + .0004, .0005, 4)
    NP = 36
    for i, (f0, f1) in enumerate(TURNS):      # sheet i lies on the right above i + 1.., turns, lies on the left above ..i
        a0, a1 = rest(hR(i) * 1.02 + .0004), math.pi - rest(hL(i + 1) * 1.05 + .0006 * (i + 1)); u = (np.arange(40) + .5) / 40; pp = paper(f"ACV_nb_paper{i}", IM[2 * i + 1], IM[2 * i + 2]); o = sheet(f"ACV_nb_leaf{i}", a0, pp, Z0 + .0005 + .00012 * (NT - i), .0005, 60 + i); r = np.random.default_rng(80 + i); lift = r.uniform(.8, 1.25); tw = r.uniform(-.55, .55); base = [v.co.copy() for v in o.data.vertices]
        o.shape_key_add(name="p0")
        for q in range(1, NP + 1):
            t = q / NP; k = o.shape_key_add(name=f"p{q}")
            for j in range(NV + 1):      # 1 corner goes first: the wind takes it there
                v_ = j / NV - .5; tt = min(1, max(0, t + .16 * tw * v_ * math.sin(math.pi * t))); s = float(SS(tt)); bg = lift * 1.55 * math.sin(2 * math.pi * tt) * (1 if tt < .5 else .75); ang = a0 * (1 - s) + a1 * s + bg * (u - .30) ** 1 * math.sin(math.pi * tt) ** .5; ang = np.maximum(ang, a0 * (1 - s)) if tt < .2 else ang; x, z = strip(ang); dz = Z0 + .0005 + .00012 * ((NT - i) * (1 - t) + (i + 1) * t); fl_ = np.where(x > 0, hR(i) * (1 - np.exp(-np.abs(x) / GUT)), hL(i) * (1 - np.exp(-np.abs(x) / GUT)))
                z = np.maximum(z, fl_ * .98)
                for c in range(41): k.data[j * 41 + c].co = (x[c], v_ * PH, z[c] + dz)
        KY = o.data.shape_keys; KY.use_relative = False
        for q, kb in enumerate(KY.key_blocks): kb.interpolation = "KEY_LINEAR"
        fr = [kb.frame for kb in KY.key_blocks]
        for f in range(f0, f1 + 1): t = (f - f0) / (f1 - f0); t = .55 * t + .45 * float(SS(t)); KY.eval_time = fr[0] + (fr[-1] - fr[0]) * t; KY.keyframe_insert("eval_time", frame=f)
        o.data.set_sharp_from_angle(angle=3.1) if hasattr(o.data, "set_sharp_from_angle") else None
nb = bpy.data.objects.new("ACV_nb", None); C.col().objects.link(nb); [setattr(o, "parent", nb) for o in list(bpy.data.objects) if o.name.startswith("ACV_nb_") and o.type == "MESH" and o.name not in ("ACV_nb_rock", "ACV_nb_ground")]; nb.rotation_euler.z = math.radians(-4); nb.location.z = .0035; log("book")
# ---------------------------------------------------------------- a pen, a few dry leaves, 1 plant close to the lens
pen, cap = solid("ACV_nb_pen", "#38474c", .28), FB.flat("ACV_nb_pen_metal", FB.srgb("#9aa09c"), rough=.25, metal=1.0)
def biro(x, y, z, yaw):
    d = Vector((math.cos(yaw), math.sin(yaw), 0)); a = Vector((x, y, z + .0042)); C.cyl("ACV_nb_pen", tuple(a), tuple(a + d * .098), .0040, pen, 24); C.cyl("ACV_nb_pen_cap", tuple(a + d * .092), tuple(a + d * .142), .0047, pen, 24); C.cyl("ACV_nb_pen_tip", tuple(a), tuple(a - d * .012), .0036, cap, 20, r2=.0008); C.cyl("ACV_nb_pen_clip", tuple(a + d * .098 + Vector((0, 0, .0052))), tuple(a + d * .136 + Vector((0, 0, .0052))), .0010, cap, 10)
biro(.200, -.075, .006, math.radians(68)) if not LAST else biro(-.090, -.128, .006, math.radians(9))
lf1, lf2 = grain(solid("ACV_leaf_nb_dry", "#6f6549", .8), 200, .4, .0006), solid("ACV_leaf_nb_green", "#5d7050", .55)
def leaf(name, base, tip, w, mat, bend=.12, up=(0, 0, 1), n=18, fold=.25):
    a, b = Vector(base), Vector(tip); d = b - a; L_ = d.length; d.normalize(); sd = d.cross(Vector(up)).normalized(); nn = sd.cross(d); V, F = [], []
    for i in range(n + 1): t = i / n; ww = w * math.sin(math.pi * min(1, t ** .8 * .97 + .03)) ** .75; c = a + d * L_ * t - nn * bend * L_ * (4 * (t - .5) ** 2 - 1) * .5; V += [tuple(c - sd * ww + nn * ww * fold), tuple(c - sd * ww * .5 + nn * ww * fold * .42), tuple(c), tuple(c + sd * ww * .5 + nn * ww * fold * .42), tuple(c + sd * ww + nn * ww * fold)]
    F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n) for j in range(4)]; o = K.mesh(name, V, F, mat); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .0006; return o
for x, y, a, l in ((-.30, .16, .6, .085), (.34, .20, 2.4, .075), (-.42, -.14, 1.9, .095), (.10, .34, 5.2, .080), (.47, -.02, 4.0, .070), (-.12, -.27, 3.3, .078)): leaf("ACV_leaf_nb_dry", (x, y, .010 + float(H(np.array([x]), np.array([y]))[0])), (x + l * math.cos(a), y + l * math.sin(a), .012 + float(H(np.array([x]), np.array([y]))[0])), l * .26, lf1, .25)
if not LAST:      # a small plant grows from a crack at the right: its leaves pass the lens first
    sx, sy = .300, -.150; K.tube("ACV_leaf_nb_stem", [(sx, sy, -.02), (sx + .004, sy - .006, .06), (sx - .006, sy - .012, .125), (sx - .012, sy - .010, .165)], .0021, lf2, 3)
    for z, a, l, up_ in ((.045, 3.5, .10, .030), (.075, .9, .11, .045), (.105, 5.2, .10, .040), (.130, 2.6, .095, .045), (.160, 4.4, .075, .050), (.163, 1.2, .065, .045)): leaf("ACV_leaf_nb_green", (sx - .004, sy - .010, z), (sx - .004 + l * math.cos(a), sy - .010 + l * math.sin(a), z + up_), l * .23, lf2, .22)
TP = C.tree_protos(); q_ = random.Random(6); far = []
while len(far) < 210:
    x, y = q_.uniform(-46, 46), q_.uniform(-46, 46); d = math.hypot(x, y)
    if d < 6.5 or abs(math.degrees(math.atan2(x, y)) - E("AZ", "-52")) < 13 and d < 30: continue
    k = q_.choice((0, 1, 2, 3, 5)); far.append((x, y, gf(x, y) - (.42 if k == 5 else .2), k, q_.uniform(1.3, 2.2) if k == 5 else q_.uniform(8, 12)))
for x, y, _, k, h in list(far):      # low bushes at the foot of every trunk: no hard cut against the ground
    d = math.hypot(x, y)
    if k != 5 and d < 40:
        for j in range(3): a_ = math.atan2(-y, -x) + q_.uniform(-1.1, 1.1); r_ = q_.uniform(.35, .75); bx, by = x + r_ * math.cos(a_), y + r_ * math.sin(a_); far.append((bx, by, gf(bx, by) - .28, 5, q_.uniform(.7, 1.25)))
Q.put("ACV_wood_far", TP, far, 6).visible_shadow = False
RC.recolour(subjects=["ACV_nb_pen", "ACV_leaf_nb_green"], warm=[], warm_emit=[], subject_sat=.45, sat=.14, keep=["ACV_sun", "ACV_nb_paper"])
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and not m.name.startswith("ACV_nb_pen"): q.inputs["Coat Weight"].default_value = 0
P.grey_leaves(.2, .95); Q.green(.5)
# ---------------------------------------------------------------- light: the morning sun from behind on the left, in spots through leaves
LOW = (.40, .47, .45); Q.sky((.22, .28, .28), LOW, E("SKY", ".72" if not LAST else ".95"), .6); EL, AZ = E("EL", "30") if not LAST else E("EL", "17"), E("AZ", "-52"); sn = Q.sun(E("SUN", "5.2") if not LAST else E("SUN", "3.6"), EL, AZ, .55, (1.0, .82, .60)); sn.data.color = (1.0, .81, .58) if not LAST else (1.0, .92, .81); sn.visible_glossy = False
tm_ = {sl.material.name for o in TP.all_objects for sl in o.material_slots if sl.material}      # v3: the trunks take the haze like the ground, or they float
Q.air([m for m in bpy.data.materials if (m.name in tm_ or m.name.startswith(("ACV_wood", "ACV_leaf", "ACV_slope", "ACV_bark", "ACV_pole"))) and "nb" not in m.name], 4, 46, .92, tuple(v * .92 for v in LOW), E("SKY", ".72"))
gob = solid("ACV_gobo", "#101010", 1); e_, a_ = math.radians(EL), math.radians(AZ); sv = Vector((math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_))); u1 = sv.cross(Vector((0, 0, 1))).normalized(); u2 = u1.cross(sv); g_ = random.Random(int(E("GOBO", "9"))); V, F = [], []
for i in range(int(E("NGOB", "300"))):
    p, q = g_.uniform(-1.9, 1.9), g_.uniform(-1.3, 1.3)
    if (p / .19) ** 2 + (q / .13) ** 2 < 1: continue      # the book itself stands in the sun
    c = sv * (3.0 + g_.uniform(0, .5)) + u1 * p + u2 * q; an = g_.uniform(0, 6.28); l, w = g_.uniform(.07, .15), g_.uniform(.022, .045); d1, d2 = u1 * math.cos(an) + u2 * math.sin(an), u2 * math.cos(an) - u1 * math.sin(an); o = len(V); V += [tuple(c - d1 * l), tuple(c - d1 * l * .3 + d2 * w), tuple(c + d1 * l * .4 + d2 * w * .9), tuple(c + d1 * l), tuple(c + d1 * l * .4 - d2 * w * .9), tuple(c - d1 * l * .3 - d2 * w)]; F.append(tuple(range(o, o + 6)))
go = K.mesh("ACV_gobo", V, F, gob); go.visible_camera = go.visible_diffuse = go.visible_glossy = go.visible_transmission = False
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
if not LAST:
    R_ = lambda a, rad, h: (rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a)), h)
    MV.path(FRAMES, [(0, R_(-24, .475, .150), (.05, .02, .055), (.10, .0, .03), 0, 40), (.25, R_(-52, .43, .112), (.02, .01, .052), (.05, 0, .03), 0, 38), (.50, R_(-90, .41, .100), (0, .01, .050), (0, -.05, .03), 0, 37), (.76, R_(-130, .43, .122), (-.01, .0, .038), (-.03, -.02, .03), 0, 38), (1, R_(-158, .46, .165), (-.005, .0, .020), (-.06, 0, .01), 0, 40)], fstop=E("FST", "9"), a=.10, hold=40)
else:
    ry = PH * (.5 - (92 + 32 - 9) / H_); rx = lambda i: (112 + i * 34) / W_ * PW; mw = nb.matrix_basis if False else (Matrix.Translation(nb.location) @ Matrix.Rotation(nb.rotation_euler.z, 4, "Z")); D = lambda i, dy=0, z=.0100: tuple(mw @ Vector((rx(i), ry + dy, z)))
    MV.path(FRAMES, [(0, tuple(mw @ Vector((-.092, ry - .118, .088))), D(-2.6, -.012), D(-1), 0, 46), (.22, tuple(mw @ Vector((rx(1) - .034, ry - .076, .046))), D(1.6), D(1.6), 0, 50), (.62, tuple(mw @ Vector((rx(10) - .030, ry - .078, .048))), D(11.4), D(11), 0, 50), (1, tuple(mw @ Vector((rx(9) - .010, ry - .205, .128))), tuple(mw @ Vector((.084, ry - .092, .008))), tuple(mw @ Vector((.084, ry - .08, .010))), 0, 45)], fstop=E("FST", "9"), a=.12, hold=72)
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".3" if not LAST else "1.0"), log)
