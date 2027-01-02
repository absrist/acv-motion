# Shot 8.1, monsoon rain over Ulsoor, and how much of it fell: a level board at the lake's stone wall (run inside render_still.py with
# UL_BLOCK=gauge_block.py, look "hard"). Rain on a lake lifts it by its own depth: zero = before the rain, the water stands at 31 cm,
# the line at 55 cm is a normal monsoon. Env: UL_CM = where the water stands now (31), UL_NORMAL = 55, UL_LINE=0 leaves the line out.
import random as _r
_r.seed(8); rg8 = np.random.default_rng(8); CM, NORM = float(E("UL_CM", "31")) / 100, float(E("UL_NORMAL", "55")) / 100; ZERO = LVL - CM      # height of the board's zero
GM = np.array([-164.5, 194.7]); U_ = np.array([-.665, -.7465]); NL = np.array([.7465, -.665]); W3 = lambda s, n, z: (float(GM[0] + U_[0] * s + NL[0] * n), float(GM[1] + U_[1] * s + NL[1] * n), float(z))      # s along the wall, n out over the water
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "night_block.py")).read(); exec(_t[_t.index("# ---- everything is wet"):_t.index("WATP = ")])
def mat8(name): m = bpy.data.materials.new(name); t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); return m, t, p, (lambda kind, **k: (lambda n: ([n.inputs[a].__setattr__("default_value", b) if a in n.inputs else setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new("ShaderNode" + kind)))
def lin8(h): return [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)] + [1]
def mesh8(name, V, F, mats, mi=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    if uv is not None: u = me.uv_layers.new(name="UV"); u.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def box8(V, F, s0, s1, n0, n1, z0, z1):
    k = len(V); V += [W3(s, n, z) for z in (z0, z1) for s, n in ((s0, n0), (s1, n0), (s1, n1), (s0, n1))]; F += [tuple(k + i for i in f) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
# ---- granite: grey speckle, each block its own tone; darker and greener up to where the lake stands in a normal year ----
m, t, p, N8 = mat8("UL_granite"); geo = N8("NewGeometry"); n1, n2, n3 = N8("TexNoise", Scale=90.0, Detail=6.0, Roughness=.7), N8("TexNoise", Scale=5.0, Detail=7.0), N8("TexNoise", Scale=1.3, Detail=5.0); [t.links.new(geo.outputs["Position"], n.inputs["Vector"]) for n in (n1, n2, n3)]
r1 = N8("ValToRGB"); e = r1.color_ramp.elements; e[0].position, e[0].color = .36, lin8("#3F4143"); e[1].position, e[1].color = .66, lin8("#A7A49C"); k_ = e.new(.5); k_.color = lin8("#76756F"); t.links.new(n1.outputs[0], r1.inputs[0]); tone = N8("MapRange"); tone.inputs[3].default_value, tone.inputs[4].default_value = .55, 1.1; t.links.new(geo.outputs["Random Per Island"], tone.inputs[0])
mu = N8("Mix", data_type="RGBA", blend_type="MULTIPLY"); mu.inputs[0].default_value = 1; t.links.new(r1.outputs[0], mu.inputs[6]); t.links.new(tone.outputs[0], mu.inputs[7]); sz = N8("SeparateXYZ"); t.links.new(geo.outputs["Position"], sz.inputs[0]); wob = N8("Math", operation="MULTIPLY_ADD"); wob.inputs[1].default_value, wob.inputs[2].default_value = .10, -.05; t.links.new(n2.outputs[0], wob.inputs[0]); zz = N8("Math", operation="ADD"); t.links.new(sz.outputs[2], zz.inputs[0]); t.links.new(wob.outputs[0], zz.inputs[1])
al = N8("MapRange"); al.inputs[1].default_value, al.inputs[2].default_value, al.inputs[3].default_value, al.inputs[4].default_value = ZERO + NORM - .03, ZERO + NORM + .05, .78, 0; t.links.new(zz.outputs[0], al.inputs[0]); mo = N8("Mix", data_type="RGBA"); mo.inputs[7].default_value = lin8("#23291C"); t.links.new(al.outputs[0], mo.inputs[0]); t.links.new(mu.outputs[2], mo.inputs[6]); t.links.new(mo.outputs[2], p.inputs["Base Color"])
ro = N8("MapRange"); ro.inputs[1].default_value, ro.inputs[2].default_value, ro.inputs[3].default_value, ro.inputs[4].default_value = .4, .62, .16, .5; t.links.new(n3.outputs[0], ro.inputs[0]); t.links.new(ro.outputs[0], p.inputs["Roughness"]); bp1, bp2 = N8("Bump", Strength=.55, Distance=.012), N8("Bump", Strength=.5, Distance=.03); t.links.new(n1.outputs[0], bp1.inputs["Height"]); t.links.new(n2.outputs[0], bp2.inputs["Height"]); t.links.new(bp1.outputs[0], bp2.inputs["Normal"]); t.links.new(bp2.outputs[0], p.inputs["Normal"]); GRAN = m
V, F = [], []; z = LVL - .9; row = 0
while z < LVL + 1.78:
    h = _r.uniform(.24, .33); h = min(h, LVL + 1.80 - z); s = -62 + _r.uniform(0, .4)
    while s < 62: w_ = _r.uniform(.38, .78); box8(V, F, s + .006, s + w_ - .006, -.35, .07 + _r.uniform(-.012, .022), z + .006, z + h - .006); s += w_
    z += h; row += 1
s = -62
while s < 62: w_ = _r.uniform(.9, 1.3); box8(V, F, s + .004, s + w_ - .004, -.75, .15 + _r.uniform(-.006, .006), LVL + 1.81, LVL + 2.03); s += w_
o = mesh8("UL_gauge_wall", V, F, [GRAN]); b_ = o.modifiers.new("b", "BEVEL"); b_.width = .014; b_.segments = 2; m2, t2, p2, N2 = mat8("UL_mortar"); p2.inputs["Base Color"].default_value = lin8("#3A3833"); p2.inputs["Roughness"].default_value = .9; V, F = [], []; box8(V, F, -62, 62, -.5, .035, LVL - 1, LVL + 1.82); mesh8("UL_gauge_mortar", V, F, [m2])
# ---- the land mesh is coarse (7 m) and would show in front of the wall: sink it there, and lay the lake path and its grass on top ----
ld = bpy.data.objects["UL_land_near"].data; c8_ = np.empty(len(ld.vertices) * 3, np.float32); ld.vertices.foreach_get("co", c8_); c8_ = c8_.reshape(-1, 3); q_ = c8_[:, :2] - GM; sv, nv = q_ @ U_, q_ @ NL; k_ = (np.abs(sv) < 69) & (nv > -7.6) & (nv < 40); c8_[k_, 2] = np.minimum(c8_[k_, 2], LVL - 2.5); ld.vertices.foreach_set("co", c8_.ravel()); ld.update()
m6, t6, p6, N6 = mat8("UL_path"); g6 = N6("NewGeometry"); n6_ = N6("TexNoise", Scale=1.1, Detail=8.0); t6.links.new(g6.outputs["Position"], n6_.inputs["Vector"]); r6 = N6("ValToRGB"); e = r6.color_ramp.elements; e[0].position, e[0].color = .35, lin8("#5E3B2C"); e[1].position, e[1].color = .65, lin8("#8A5B45"); t6.links.new(n6_.outputs[0], r6.inputs[0]); t6.links.new(r6.outputs[0], p6.inputs["Base Color"]); p6.inputs["Roughness"].default_value = .25
V, F = [], []
for na, nb in ((-.7, -4.0), (-4.0, -17.0)): k = len(V); V += [W3(s, n, LVL + (1.99 if na > -1 else 1.96)) for s, n in ((-69, na), (69, na), (69, nb), (-69, nb))]; F.append((k, k + 1, k + 2, k + 3))
mesh8("UL_lake_path", V, F, [m6, bpy.data.materials["UL_grass"]], [0, 1])
# ---- the lake side of the path as in the photos (Commons, "Path around Ulsoor Lake"): green iron railing with pointed bars, pale lamp posts ----
m7, t7, p7, N7 = mat8("UL_railing"); p7.inputs["Base Color"].default_value = lin8("#1F6B5C"); p7.inputs["Roughness"].default_value = .28; m8_, t8_, p8_, N8_ = mat8("UL_lamp_post"); p8_.inputs["Base Color"].default_value = lin8("#B9BDBB"); p8_.inputs["Roughness"].default_value = .35; V, F, T0, RN = [], [], LVL + 1.99, -.95
for i in range(int(132 / .13)):
    s = -66 + i * .13; w_ = .034 if i % 15 == 0 else .011; top = 1.28 if i % 15 == 0 else 1.20; box8(V, F, s - w_, s + w_, RN - w_, RN + w_, T0, T0 + top); k = len(V); V += [W3(s + a * w_, RN + b * w_, T0 + top) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [W3(s, RN, T0 + top + .09)]; F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
for z_ in (.14, .98): box8(V, F, -66, 66, RN - .012, RN + .012, T0 + z_, T0 + z_ + .045)
mesh8("UL_railing", V, F, [m7]); V, F = [], []
for s in np.arange(-60, 61, 15.): box8(V, F, s - .045, s + .045, -3.95, -3.86, T0, T0 + 4.2); box8(V, F, s - .16, s + .16, -4.06, -3.74, T0 + 4.2, T0 + 4.5)
mesh8("UL_path_lamps", V, F, [m8_])
# ---- the board on its post, turned to the camera ----
a_ = math.radians(float(E("UL_BOARDTURN", "42"))); ct = np.array([math.cos(a_), math.sin(a_)]); bw, B0 = .10, (0.0, .30)      # the board's own line in (s, n)
def bd(x, y, z): return W3(B0[0] + ct[0] * x - ct[1] * y, B0[1] + ct[1] * x * -1 + ct[0] * y * 1, z) if False else W3(B0[0] - math.cos(a_) * x + math.sin(a_) * y, B0[1] + math.sin(a_) * x + math.cos(a_) * y, z)      # x to the right, y towards the camera
def paint(name, hexs, rough=.25):      # enamel, a little dirty
    m, t, p, N8 = mat8(name); g8 = N8("NewGeometry"); ns = N8("TexNoise", Scale=16.0, Detail=8.0, Roughness=.7); t.links.new(g8.outputs["Position"], ns.inputs["Vector"]); rr = N8("ValToRGB"); e = rr.color_ramp.elements; e[0].position, e[0].color = .32, lin8("#7A6C55"); e[1].position, e[1].color = .47, (1, 1, 1, 1); t.links.new(ns.outputs[0], rr.inputs[0]); mm = N8("Mix", data_type="RGBA", blend_type="MULTIPLY"); mm.inputs[0].default_value = .6; mm.inputs[6].default_value = lin8(hexs); t.links.new(rr.outputs[0], mm.inputs[7]); t.links.new(mm.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough; return m
WHT, BLK, RED8 = paint("UL_board", "#EFEBDD"), paint("UL_board_black", "#15181B"), paint("UL_board_red", "#B3261E"); z0, z1 = ZERO - .10, ZERO + .90; V, F, mi = [], [], []
def patch(xa, xb, za, zb, y, k_): k = len(V); V.extend([bd(xa, y, za), bd(xb, y, za), bd(xb, y, zb), bd(xa, y, zb)]); F.append((k, k + 1, k + 2, k + 3)); mi.append(k_)
patch(-bw, bw, z0, z1, .012, 0)
for c_ in range(-10, 90):      # one block a centimetre, black and red by tens; a long line every 10 cm
    if c_ % 2 == 0: patch(-bw, -.052, ZERO + c_ / 100, ZERO + (c_ + 1) / 100, .0125, 2 if (c_ // 10) % 2 else 1)
    if c_ % 5 == 0: patch(-bw, bw - .012 if c_ % 10 == 0 else -.03, ZERO + c_ / 100 - .0014, ZERO + c_ / 100 + .0014, .0128, 1)
mesh8("UL_board", V, F, [WHT, BLK, RED8], mi)
from mathutils import Matrix
FONT = next((bpy.data.fonts.load(f) for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf") if os.path.exists(f)), None); X3, Y3 = (np.array(bd(1, 0, 0)) - np.array(bd(0, 0, 0))), (np.array(bd(0, 1, 0)) - np.array(bd(0, 0, 0)))
for c_ in range(0, 90, 10):
    tc = bpy.data.curves.new(f"UL_num_{c_}", "FONT"); tc.body = str(c_); tc.size = .078; tc.align_x = "CENTER"; tc.font = FONT or tc.font; tc.materials.append(BLK); to = bpy.data.objects.new(f"UL_num_{c_}", tc); sc.collection.objects.link(to); q = bd(.032, .0132, ZERO + c_ / 100 + .012); to.matrix_world = Matrix(((X3[0], 0, Y3[0], q[0]), (X3[1], 0, Y3[1], q[1]), (0, 1, 0, q[2]), (0, 0, 0, 1)))
m3, t3, p3, N3 = mat8("UL_steel"); p3.inputs["Base Color"].default_value = lin8("#5E6467"); p3.inputs["Metallic"].default_value = .8; p3.inputs["Roughness"].default_value = .38; V, F = [], []
for x0, x1, y0, y1, a, b in ((-bw - .008, bw + .008, -.006, .010, z0 - .01, z1 + .01), (-.035, .035, -.085, -.006, LVL - 1.2, z1 + .10)): k = len(V); V += [bd(x, y, q) for q in (a, b) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(k + i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (1, 5, 4, 0), (2, 6, 5, 1), (3, 7, 6, 2), (0, 4, 7, 3))]
mesh8("UL_board_frame", V, F, [m3])
# ---- the line of a normal monsoon, on the wall ----
m4, t4, p4, N4 = mat8("UL_normal_line"); p4.inputs["Base Color"].default_value = lin8("#E2602E"); p4.inputs["Emission Color"].default_value = lin8("#FF6A2A"); p4.inputs["Emission Strength"].default_value = float(E("UL_LINEK", "1.6")); V, F = [], []; box8(V, F, -24, 6, .05, .112, ZERO + NORM - .009, ZERO + NORM + .009); mesh8("UL_normal_line", V, F, [m4])
mesh8("UL_normal_mark", [bd(-bw, .0136, ZERO + NORM - .005), bd(bw, .0136, ZERO + NORM - .005), bd(bw, .0136, ZERO + NORM + .005), bd(-bw, .0136, ZERO + NORM + .005)], [(0, 1, 2, 3)], [m4])      # the same mark on the board
if E("UL_LINE", "1") == "0": [bpy.data.objects.remove(bpy.data.objects[n_]) for n_ in ("UL_normal_line", "UL_normal_mark")]      # before the voice names the normal
# ---- rain on the water: rings of many sizes, spreading and fading; and small splashes near the camera ----
wm = bpy.data.materials["UL_water"]; t = wm.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); N = lambda kind, **k: (lambda n: ([n.inputs[a].__setattr__("default_value", b) if a in n.inputs else setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new("ShaderNode" + kind))
def M8(op, a, b=0., c=None):
    x = N("Math", operation=op)
    for i, v in enumerate((a, b) if c is None else (a, b, c)): t.links.new(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v)
    return x.outputs[0]
gp = N("NewGeometry").outputs["Position"]; tot = None
for k, (sc_, rmax) in enumerate(((3.3, .34), (5.4, .36), (8.6, .38), (13.0, .40))):      # cells per metre; the ring's largest radius in cells
    mp = N("Mapping"); mp.inputs["Location"].default_value = (k * 3.7, k * 1.9, 0); mp.inputs["Rotation"].default_value = (0, 0, k * .7); t.links.new(gp, mp.inputs[0]); vo = N("TexVoronoi", Scale=sc_, voronoi_dimensions="2D", Randomness=.75); t.links.new(mp.outputs[0], vo.inputs["Vector"]); sp8 = N("SeparateColor"); t.links.new(vo.outputs["Color"], sp8.inputs[0]); age = sp8.outputs[0]; r0 = M8("MULTIPLY", age, rmax); dd = M8("SUBTRACT", vo.outputs["Distance"], r0)
    env8 = M8("EXPONENT", M8("MULTIPLY", M8("MULTIPLY", dd, dd), -420.)); wave = M8("MULTIPLY", M8("COSINE", M8("MULTIPLY", dd, 95.)), env8); amp = M8("MULTIPLY", M8("SUBTRACT", 1., age), M8("LESS_THAN", sp8.outputs[1], .72)); h_ = M8("MULTIPLY", M8("MULTIPLY", wave, amp), 1. / sc_); tot = h_ if tot is None else M8("ADD", tot, h_)
old = p.inputs["Normal"].links[0].from_socket; b8 = N("Bump", Strength=1.0, Distance=.055); vd = N("CameraData").outputs["View Distance"]; nr8 = N("MapRange"); nr8.inputs[1].default_value, nr8.inputs[2].default_value, nr8.inputs[3].default_value, nr8.inputs[4].default_value = 3, 30, .8, .06; t.links.new(vd, nr8.inputs[0]); t.links.new(nr8.outputs[0], b8.inputs["Strength"]); t.links.new(tot, b8.inputs["Height"]); t.links.new(old, b8.inputs["Normal"]); t.links.new(b8.outputs[0], p.inputs["Normal"])
V, F = [], []
for _ in range(520):
    s, n = rg8.uniform(-9, 2.2), rg8.uniform(.3, 7); hh, rr_ = rg8.uniform(.012, .045), rg8.uniform(.0022, .0045); k = len(V); V += [W3(s + rr_ * math.cos(q), n + rr_ * math.sin(q), LVL - .002) for q in (0, 2.1, 4.2)] + [W3(s, n, LVL + hh)]; F += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3), (k + 2, k, k + 3)]
    for j in range(3): q = rg8.uniform(0, 6.28); d_ = rg8.uniform(.006, .03); k = len(V); c8 = (s + d_ * math.cos(q), n + d_ * math.sin(q), LVL + hh * rg8.uniform(.6, 1.5)); r_ = rg8.uniform(.0012, .0028); V += [W3(c8[0] + r_ * a, c8[1] + r_ * b, c8[2] + r_ * c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; F += [(k + a, k + b, k + c) for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
m5, t5, p5, N5 = mat8("UL_splash"); p5.inputs["Base Color"].default_value = (.85, .9, .92, 1); p5.inputs["Roughness"].default_value = .05; p5.inputs["Transmission Weight"].default_value = .6; p5.inputs["IOR"].default_value = 1.33; mesh8("UL_splash", V, F, [m5])
np.save(E("UL_MARKS", "/tmp/ul_marks.npy"), np.array([bd(bw, .012, ZERO + .0), bd(bw, .012, LVL), bd(bw, .012, ZERO + NORM), W3(-1.3, .11, ZERO + NORM), W3(-3.2, .11, ZERO + NORM)])); print("gauge: blocks, board and rings; water at", CM, "normal", NORM, flush=True)
