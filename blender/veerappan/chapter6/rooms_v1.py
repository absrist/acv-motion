"""Chapters VI and X: small rooms and things on tables (PC, 26 Dec 2026). SHOT picks the picture:
  BOARD    VI S05       a police noticeboard, empty but for pins, then 1 small photo with the lamp's glare on it, label 1986
  NEG      VI S07       strips of negatives on lines: the camera stands, the focus travels from 1 to dozens
  NEG2     VI S17       backs away between the strips until they hide the light; then the window goes out
  BALLOT   VI S36       a steel ballot box in a classroom: from the padlock up and over, down to the dark slot
  PHONE    VI S53, IX   a telephone on a huge empty desk in Delhi: pulls back, the phone gets smaller and smaller
  COFFEE   X S11        2 steel tumblers of coffee: the sun crosses the table again and again, each day they stand closer
  SLATE    X S05        a slate by an oil lamp: the first Tamil letter, and under it the same letter writes itself, crooked
Nobody, no hands, no party, no names. Pictures: rooms_tex_v1.py. The oil lamp is the one of V S17 (assets/oil_lamp_v1.blend).
  SHOT=BOARD FB1_RES=1920x1080 blender -b --factory-startup -y --python rooms_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys, json
SHOT = os.environ.get("SHOT", "BOARD"); os.environ.setdefault("FB1_FRAMES", {"BOARD": "288", "NEG": "240", "NEG2": "264", "BALLOT": "288", "PHONE": "336", "COFFEE": "648", "SLATE": "288"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[rooms]", *a, flush=True); random.seed(5); C.reset(); M = P.materials(); rs = random.Random(5); P.R.seed(5); TX = os.path.join(HERE, "tex")
B_ = lambda n, it, m, r=.005: Y.boxes("ACV_rm_" + n, it, m, r)
wx, wy, wz = (Y.grain_wood(f"ACV_rm_wood_{a}", "#241d17", "#5d5042", a, rough=(.35, .62)) for a in "xyz"); iron = solid("ACV_rm_iron", "#1b201f", .45, .5); steel = solid("ACV_rm_steel", "#8d9492", .24, 1.0)


def pic(name, file, rough=.6, coat=0.0, crough=.15, bump=0.0, lift=1.0):
    """a picture on a sheet with its own UVs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = crough; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TX, file)); t.extension = "EXTEND"; L.new(t.outputs[0], b.inputs["Base Color"])
    if bump: n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], n.inputs["Vector"]); q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = bump; q.inputs["Distance"].default_value = .0006; L.new(n.outputs[0], q.inputs["Height"]); L.new(q.outputs[0], b.inputs["Normal"])
    return m


def sheet(name, f, mat, nx=2, ny=2, uv=lambda u, v: (u, v), thick=0.0, smooth=True):
    """a bent sheet: f(u, v) -> place; u to the right, v up"""
    V = [tuple(f(i / (nx - 1), j / (ny - 1))) for j in range(ny) for i in range(nx)]; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); l = me.uv_layers.new(name="UVMap").data; UV = [uv(i / (nx - 1), j / (ny - 1)) for j in range(ny) for i in range(nx)]
    for p in me.polygons:
        p.use_smooth = smooth
        for li, vi in zip(p.loop_indices, p.vertices): l[li].uv = UV[vi]
    o = bpy.data.objects.new(name, me); C.col().objects.link(o)
    if thick: so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = thick; so.offset = 0
    return o


def day_window(strength, size, loc, colour=(.80, .93, .92), name="ACV_day_window"):
    """a pale window as a light you can see: brighter in its middle. Returns its strength node"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*colour, 1); L.new(em.outputs[0], o.inputs[0]); tc = N.new("ShaderNodeTexCoord"); d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (.12, 0, .10); L.new(tc.outputs["Object"], d.inputs[0]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = 0; r.inputs[2].default_value = max(size) * .75; r.inputs[3].default_value = 1; r.inputs[4].default_value = .35; L.new(d.outputs["Value"], r.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = strength; L.new(r.outputs[0], q.inputs[0]); L.new(q.outputs[0], em.inputs[1]); w, h = size; p = sheet(name, lambda u, v: ((u - .5) * w, 0, (v - .5) * h), m); p.location = loc; return q


def shade(loc, r=.10, tilt=0.0, col="#2f4a45", name="ACV_rm_shade"):      # an enamel lamp shade
    s = K.lathe(name, [(.18 * r, 1.15 * r), (.20 * r, .85 * r), (.42 * r, .70 * r), (.88 * r, .20 * r), (r, -.05 * r), (.985 * r, -.07 * r), (.84 * r, .16 * r), (.40 * r, .62 * r), (.18 * r, .76 * r)], solid(name, col, .25), 48); s.location = loc; s.rotation_mode = "XYZ"; s.rotation_euler = (tilt, 0, 0); return s


if SHOT == "BOARD":
    wall = Q.photo_grey("ACV_rm_wall", "painted_plaster_wall", "#565c57", "#8d938b", (.8, .96), .55, nstr=.7); C.plane("ACV_rm_wallp", -4, 4, 0, 3.2, 0, wall, 1, 1); w_ = bpy.data.objects["ACV_rm_wallp"]; w_.rotation_mode = "XYZ"; w_.rotation_euler = (math.radians(90), 0, 0); w_.location = (0, .022, 0); BW, BH, BZ = 2.70, 1.15, 1.50
    felt = pic("ACV_rm_felt", "board.png", .95, bump=.8); sheet("ACV_rm_board", lambda u, v: ((u - .5) * BW, 0, BZ + (v - .5) * BH), felt); t = .055; B_("frx", [((0, -.008, BZ + s * (BH / 2 + t / 2)), (BW + 2 * t, .05, t)) for s in (-1, 1)], wx, .006); B_("frz", [((s * (BW / 2 + t / 2), -.008, BZ), (t, .05, BH)) for s in (-1, 1)], wz, .006)
    pm = [solid("ACV_rm_pin_steel", "#a3aaa7", .25, 1.0), solid("ACV_rm_pin_brass", "#8f7a4c", .28, 1.0), solid("ACV_rm_pin_bone", "#b9b5a6", .35)]; pp = solid("ACV_rm_scrap", "#c4beab", .9); ps = []
    def pin(x, z, m, y0=0.0):
        a, b = rs.gauss(0, .13), rs.gauss(-.05, .13); L_ = rs.uniform(.008, .0115); dx, dz = math.sin(a), math.sin(b); q = Vector((x + dx * L_, y0 - L_, z + dz * L_)); C.cyl("ACV_rm_pin_n", (x, y0 + .001, z), tuple(q), .00055, pm[0], seg=6); o = K.lathe("ACV_rm_pin_h", [(0, -.0022), (.0036, -.0016), (.0048, 0), (.0042, .0018), (.0022, .0028), (0, .0030)], m, 14); o.location = q; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((dx, -1, dz)).to_track_quat("Z", "Y")
    for x, y, torn, cor in json.load(open(os.path.join(TX, "board_pins.json"))):
        X, Z = x / 1000 - BW / 2, BZ + BH / 2 - y / 1000
        if .50 < X < .92 and abs(Z - 1.47) < .16: continue
        if torn:      # the corner of a paper somebody tore off
            sx, sz = (1, 1, -1, -1)[cor], (-1, -1, 1, 1)[cor] if cor in (0, 1) else 1; sx = (1, -1, -1, 1)[cor]; sz = (-1, -1, 1, 1)[cor]; a, b = rs.uniform(.022, .045), rs.uniform(.020, .040); n = 9; ed = [(a * (1 - i / n) + rs.gauss(0, .0018), b * i / n + rs.gauss(0, .0018)) for i in range(n + 1)]; V = [(-.010 * sx, -.0012, -.010 * sz)] + [(sx * (q[0] - .010), -.0012 - .16 * ((q[0] ** 2 + q[1] ** 2) ** .5) ** 1.4, sz * (q[1] - .010)) for q in ed]; o = K.mesh("ACV_rm_scrap", V, [tuple(range(len(V)))], pp, smooth=False); o.location = (X, 0, Z)
        pin(X, Z, rs.choice(pm))
    # the only photo: pinned at its top, its lower half has curled off the board. The curl throws the lamp into our eyes, exactly over the face
    PX, PZ, pw, ph = .70, 1.500, .092, .133; a0, a1 = math.radians(E("CU0", "1")), math.radians(E("CU1", "27")); n = 28; ys, zs = [0.0], [0.0]
    for i in range(n - 1): a = a0 + (a1 - a0) * (i + .5) / (n - 1); ys.append(ys[-1] - math.sin(a) * ph / (n - 1)); zs.append(zs[-1] - math.cos(a) * ph / (n - 1))
    phm = pic("ACV_sub_photo", "photo_1986.png", .42, 1.0, E("GLR", ".20")); f = lambda u, v: ((u - .5) * pw + .0012, -.0022 + ys[round((1 - v) * (n - 1))] - .0025 * (2 * u - 1) ** 2 * (1 - v), ph / 2 + zs[round((1 - v) * (n - 1))]); o = sheet("ACV_sub_photo", f, phm, 7, n, thick=.0003); o.location = (PX, 0, PZ); o.rotation_mode = "XYZ"; o.rotation_euler = (0, math.radians(1.6), 0); pin(PX + .002, PZ + ph / 2 - .006, pm[1], -.002)
    lb = sheet("ACV_sub_label", lambda u, v: ((u - .5) * .060, -.0014 - .004 * (1 - v) ** 2, (v - .5) * .0244), pic("ACV_sub_label", "label_1986.png", .85), 2, 8, thick=.0003); lb.location = (PX - .002, 0, PZ - .098); lb.rotation_mode = "XYZ"; lb.rotation_euler = (0, math.radians(-1.2), 0); pin(PX - .024, PZ - .092, pm[0], -.002)
    LP = Vector((PX + .05, -.46, 1.835)); shade(tuple(LP + Vector((0, 0, .004))), .095, math.radians(-14)); K.tube("ACV_rm_arm", [tuple(LP + Vector((0, .012, .10))), tuple(LP + Vector((0, .03, .22))), tuple(LP + Vector((0, .14, .33))), tuple(LP + Vector((0, .30, .33))), (LP.x, .02, LP.z + .27)], .0085, iron, 4, False, "NURBS"); C.cyl("ACV_rm_rose", (LP.x, .022, LP.z + .27), (LP.x, -.004, LP.z + .27), .045, iron, seg=28); L_ = bulb("ACV_bulb", tuple(LP), E("BULB", "3.6"), r=.024, strength=26, soft=.03)
    C.light("night", key_energy=E("KEY", ".25"), key_rot=(52, 0, -40), world_strength=E("WORLD", ".10"), haze=((0, -1.1, 1.6), (5.6, 2.1, 3.0), E("HAZE", ".03")))
    fly([(0, (-.42, -.40, 1.565), (.44, .02, 1.500), (-.02, 0, 1.52)), (.55, (.20, -.42, 1.520), (.62, 0, 1.490), (.52, 0, 1.49)), (1, (.672, -.445, 1.470), (PX - .002, 0, 1.478), (PX, -.02, 1.49))], 40, 5.6, r=.24)
    wrap(["ACV_sub"], ["ACV_bulb"], ["ACV_bulb", "ACV_beam_haze", "ACV_key", "ACV_sub_photo"], E("EXP", ".9"), ARGS, log, sat=.35, ssat=.75, sup=.95, warm_emit=["ACV_bulb"])

elif SHOT in ("NEG", "NEG2"):
    fm = bpy.data.materials.new("ACV_sub_film"); fm.use_nodes = True; N, L = fm.node_tree.nodes, fm.node_tree.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TX, "neg_strip.png")); t.image.colorspace_settings.name = "Non-Color"; t.extension = "EXTEND"; g = N.new("ShaderNodeGamma"); g.inputs[1].default_value = E("GAM", "2.0"); L.new(t.outputs[0], g.inputs[0]); lf = N.new("ShaderNodeMix"); lf.data_type = "RGBA"; lf.inputs[0].default_value = E("LIFT", ".13"); lf.inputs[7].default_value = (1, 1, 1, 1); L.new(g.outputs[0], lf.inputs[6]); mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (1.0, .91, .76, 1); L.new(lf.outputs[2], mu.inputs[6])
    # the holes at the edges are holes: no tint, no gloss there
    hs = N.new("ShaderNodeMath"); hs.operation = "GREATER_THAN"; hs.inputs[1].default_value = .985; L.new(t.outputs[0], hs.inputs[0]); m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(hs.outputs[0], m2.inputs[0]); L.new(mu.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (1, 1, 1, 1); tr = N.new("ShaderNodeBsdfTransparent"); L.new(m2.outputs[2], tr.inputs[0]); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .16; gl.inputs[0].default_value = (.9, .95, .95, 1); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.16, .13, .10, 1); fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.5; a1 = N.new("ShaderNodeMixShader"); a1.inputs[0].default_value = .07; L.new(tr.outputs[0], a1.inputs[1]); L.new(df.outputs[0], a1.inputs[2]); a2 = N.new("ShaderNodeMixShader"); fk = N.new("ShaderNodeMath"); fk.operation = "MULTIPLY"; fk.inputs[1].default_value = .8; L.new(fr.outputs[0], fk.inputs[0]); L.new(fk.outputs[0], a2.inputs[0]); L.new(a1.outputs[0], a2.inputs[1]); L.new(gl.outputs[0], a2.inputs[2]); a3 = N.new("ShaderNodeMixShader"); L.new(hs.outputs[0], a3.inputs[0]); L.new(a2.outputs[0], a3.inputs[1]); L.new(tr.outputs[0], a3.inputs[2]); L.new(a3.outputs[0], out.inputs[0])
    SW, SL = .035, .228; peg = solid("ACV_rm_peg", "#6d6250", .6); wire = solid("ACV_rm_wire", "#2a2f2e", .5); protos = []
    for k in range(5):      # 5 bends of a strip; all the others share them
        r = random.Random(30 + k); cu, b1, b2, tw = r.uniform(.0016, .0032) * r.choice((1, 1, -1)), r.uniform(-.012, .012), r.uniform(-.008, .008), r.uniform(-.14, .14)
        def f(u, v, cu=cu, b1=b1, b2=b2, tw=tw): s = 1 - v; x = (u - .5) * SW; y = cu * (1 - (2 * u - 1) ** 2) + b1 * s ** 2 + b2 * math.sin(3.1 * s); a = tw * s; return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), -SL * s)
        o = sheet(f"ACV_sub_strip{k}", f, fm, 9, 30, uv=lambda u, v: (1 - v, u)); protos.append(o.data); bpy.data.objects.remove(o)
    pgm = Y.boxes("ACV_rm_pegs", [((-.0062, -.0036, .006), (.0072, .0050, .034)), ((-.0062, .0036, .006), (.0072, .0050, .034))], peg, .0012); pgd = pgm.data; bpy.data.objects.remove(pgm); st = []
    def strip(x, y, z, yaw, k):
        e = bpy.data.objects.new("ACV_sub_strip", protos[k % 5]); C.col().objects.link(e); e.location = (x, y, z); e.rotation_mode = "XYZ"; e.rotation_euler = (0, 0, yaw); g_ = bpy.data.objects.new("ACV_rm_peg", pgd); C.col().objects.link(g_); g_.parent = e; g_.location = (.0062 + rs.uniform(-.006, .006), 0, 0); st.append((e, yaw)); return e
    rows = []
    if SHOT == "NEG":
        # each strip looks for a place where few others hang in front of it, so the window reaches all of them
        CY = -.165; strip(-.0165, 0, .074, .10, 0); rows = [(.115, 0, 1), (.20, 0, 2), (.29, 0, 4), (.385, 0, 6), (.485, 0, 8)]; ang = np.linspace(-.52, .52, 1041); cov = np.zeros(1041); hw = lambda y: .0175 / (y - CY); a0_ = -.0165 / .165; cov[np.abs(ang - a0_) < hw(0)] += 1.0
        for j, (y, _, n) in enumerate(rows):
            mine = np.zeros(1041)
            for i in range(n):
                best = min((float(cov[np.abs(ang - q) < hw(y)].mean() + 9 * mine[np.abs(ang - q) < hw(y) * 1.25].mean() + rs.uniform(0, .25)), q) for q in [rs.uniform(-.38, .38) for _ in range(90)]); q = best[1]; cov[np.abs(ang - q) < hw(y)] += 1; mine[np.abs(ang - q) < hw(y)] += 1; strip(q * (y - CY), y + rs.gauss(0, .006), .074 + .008 * j + rs.uniform(-.014, .014), rs.gauss(0, .14), rs.randrange(5))
        log("layers", round(float(cov[60:-60].mean()), 2), "most", int(cov.max()))
    else:
        rows = [(-.56 + .118 * j, .098, 4) for j in range(10)]; lane = lambda y: E("LA", ".062") * math.sin((y + .40) * 5.8)
        for j, (y, dx, n) in enumerate(rows):
            for i in range(-n, n + 1):
                x = (i + (.5 if j % 2 else .02)) * dx + rs.gauss(0, .005)
                if abs(x - lane(y)) < E("LANE", ".040"): continue
                strip(x, y + rs.gauss(0, .005), .074 + rs.uniform(-.012, .012), rs.gauss(0, .20), rs.randrange(5))
    for y, _, _ in rows + ([(0, 0, 0)] if SHOT == "NEG" else []): C.cyl("ACV_rm_line", (-1.2, y, .078), (1.2, y, .078), .0011, wire, seg=6)
    for e, yaw in st:      # they hardly move: a breath of air
        ph, sp = rs.uniform(0, 6.28), rs.uniform(.030, .045)
        for q in range(1, FRAMES + 25, 24): e.rotation_euler = (.010 * math.sin(q * sp + ph), 0, yaw + .055 * math.sin(q * sp * .8 + ph * 1.7)); e.keyframe_insert("rotation_euler", frame=q)
    WY = .98 if SHOT == "NEG" else .74; ws = day_window(E("WIN", ".8" if SHOT == "NEG2" else "1.5"), (1.9, 1.35), (0, WY + .03, -.05), (.66, .87, .85)); SHOT == "NEG2" and B_("winframe", [((x, WY, -.05), (.040, .05, 1.5)) for x in (-.72, -.24, .24, .72)], wz, .003); SHOT == "NEG2" and B_("winframe2", [((0, WY - .004, z), (1.9, .05, .040)) for z in (-.40, .02, .44)], wx, .003); B_("dark", [((0, 1.5, 0), (6, .05, 5)), ((-1.5, .2, 0), (.05, 3, 5)), ((1.5, .2, 0), (.05, 3, 5)), ((0, -1.8, 0), (6, .05, 5))], solid("ACV_rm_dark", "#2a302e", .9), 0)
    ar = K.lamp("ACV_front", "AREA", (-.35, -.65, .45), E("FRONT", ".55"), (.72, .90, .92), (0, .1, -.05), size=.7); wl = K.lamp("ACV_winlight", "AREA", (0, WY - .04, .0), E("WL", "2.2"), (.80, .93, .92), (0, 0, -.05), size=1.2); wl.visible_camera = False; wl.visible_glossy = False
    C.light("night", key_energy=0.0, key_rot=(50, 0, 0), world_strength=E("WORLD", ".05"), haze=((0, .3, 0), (2.8, 2.2, 1.8), E("HAZE", ".05")))
    if SHOT == "NEG": F0, F1 = 40, 118; fly([(0, (0, -.165, -.012), (.002, .3, -.018), (-.0165, -.001, 0)), (1, (0, -.165, -.012), (.002, .3, -.018), (0, .345, 0))], 46, E("FST", "2.6"), warp=lambda x: float(SS((x * (FRAMES - 1) + 1 - F0) / (F1 - F0)))); cd_ = bpy.context.scene.camera.data; bake(cd_.dof, "aperture_fstop", [E("FST", "2.6") + 4.4 * float(SS((f - F0) / (F1 - F0))) for f in range(1, FRAMES + 1)])
    else:
        ys_ = np.linspace(.24, -.62, 9); kn_ = [(i / 8, (lane(y), float(y), -.022 + .010 * i / 8), (lane(y) * .25, .9, -.020), (0, min(.55, float(y) + .30 + .10 * i / 8), 0)) for i, y in enumerate(ys_)]; ev_ = evened(kn_, .26); fly(kn_, 40, 4.0, warp=lambda x: ev_(min(1, x / .84))); O0 = int(E("OUT", "222")); on = [1.0 if f < O0 else max(0.0, 1 - (f - O0) / 5) for f in range(1, FRAMES + 1)]; bake(ws.inputs[1], "default_value", [E("WIN", "1.5") * v for v in on]); bake(wl.data, "energy", [E("WL", "2.2") * v for v in on]); bake(ar.data, "energy", [E("FRONT", ".55") * (.35 + .65 * v) for v in on])
    wrap(["ACV_sub"], [], ["ACV_front", "ACV_winlight", "ACV_day_window", "ACV_beam_haze", "ACV_sub_film"], E("EXP", ".8"), ARGS, log, sat=.15, ssat=.9, sup=.9)

elif SHOT == "BALLOT":
    fl = Q.photo_grey("ACV_rm_floor", "concrete_floor_worn_001", "#41423d", "#77766c", (.4, .75), .6, nstr=.4); wall = Q.photo_grey("ACV_rm_wall", "beige_wall_001", "#6e6f66", "#a5a497", (.85, .97), .6, nstr=.5); B_("floor", [((0, 1, -.05), (8, 8, .1))], fl, 0); B_("wallb", [((0, 2.9, 1.7), (8, .1, 3.4))], wall, 0); sheet("ACV_rm_blackboard", lambda u, v: ((u - .5) * 2.4, 2.835, 1.02 + v * 1.1), pic("ACV_rm_blackboard", "blackboard.png", .75)); B_("bbx", [((0, 2.83, z), (2.52, .05, .06)) for z in (.99, 2.15)] + [((0, 2.78, .955), (2.3, .10, .02))], wx, .004); B_("bbz", [((s * 1.23, 2.83, 1.57), (.06, .05, 1.1)) for s in (-1, 1)], wz, .004)
    for x in (-1.75, 1.85):      # the class's low desks, pushed to the sides
        for y in (.5, 1.35, 2.2): B_("desk", [((x, y, .58), (1.0, .34, .03)), ((x, y - .36, .34), (1.0, .22, .03))], wx, .005); B_("dleg", [((x + s * .42, y + d, h / 2), (.05, .05, h)) for s in (-1, 1) for d, h in ((.12, .57), (-.12, .57), (-.42, .33), (-.30, .33))], wz, .004)
    TZ = .76; B_("table", [((0, .05, TZ - .02), (1.25, .66, .04)), ((0, -.24, TZ - .09), (1.10, .025, .10))], wx, .006); B_("tlegs", [((sx * .55, .05 + sy * .27, (TZ - .04) / 2), (.055, .055, TZ - .04)) for sx in (-1, 1) for sy in (-1, 1)], wz, .005)
    # the box: folded steel sheet, a lid with a lip, a slot in a raised frame, a hasp and a padlock, 2 handles; no words on it anywhere
    pt = grain(solid("ACV_sub_paint", "#5b6a4e", .38, .25), 240, .20, .0004, .10); bare = solid("ACV_sub_bare", "#9aa09c", .30, 1.0); ins = solid("ACV_rm_inside", "#030404", 1.0); W_, D_, H_ = .250, .215, .245; th = .0035; Z0 = TZ + .004
    Y.boxes("ACV_sub_body", [((0, s * (D_ / 2 - th / 2), Z0 + H_ / 2), (W_, th, H_)) for s in (-1, 1)] + [((s * (W_ / 2 - th / 2), 0, Z0 + H_ / 2), (th, D_, H_)) for s in (-1, 1)] + [((0, 0, Z0 + .002), (W_, D_, .004))], pt, .0012)
    Y.boxes("ACV_sub_ribs", [((0, s * (D_ / 2 + .0012), Z0 + z), (W_ - .012, .0036, .009)) for s in (-1, 1) for z in (.052, .178)] + [((s * (W_ / 2 + .0012), 0, Z0 + z), (.0036, D_ - .012, .009)) for s in (-1, 1) for z in (.052, .178)], pt, .0016)
    LZ = Z0 + H_; SX, SY = .118, .0135; lw, ld = W_ + .010, D_ + .010; hy = (ld - SY) / 2; hx = (lw - SX) / 2
    xs, ys_ = (-lw / 2, -SX / 2, SX / 2, lw / 2), (-ld / 2, -SY / 2, SY / 2, ld / 2); V = [(x, y, LZ + .004) for y in ys_ for x in xs] + [(x, y, LZ) for y in ys_ for x in xs] + [(x, y, LZ - .023) for x, y in ((xs[0], ys_[0]), (xs[3], ys_[0]), (xs[3], ys_[3]), (xs[0], ys_[3]))]; F = [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(3) for i in range(3) if (i, j) != (1, 1)] + [(5, 6, 22, 21), (6, 10, 26, 22), (10, 9, 25, 26), (9, 5, 21, 25)] + [(0, 32, 33, 3), (3, 33, 34, 15), (15, 34, 35, 12), (12, 35, 32, 0)]; o = K.mesh("ACV_sub_lid", V, F, pt, smooth=False); bv = o.modifiers.new("b", "BEVEL"); bv.width = .0016; bv.segments = 2; bv.limit_method = "ANGLE"
    Y.boxes("ACV_sub_slotframe", [((0, s * (SY / 2 + .0045), LZ + .0062), (SX + .018, .009, .0050)) for s in (-1, 1)] + [((s * (SX / 2 + .0045), 0, LZ + .0062), (.009, SY, .0050)) for s in (-1, 1)], bare, .0014); B_("inside", [((0, 0, Z0 + H_ * .45), (W_ - .012, D_ - .012, .002))], ins, 0)
    for s in (-1, 1): K.tube("ACV_sub_handle", [(s * (W_ / 2 + .004), -.045, Z0 + .150), (s * (W_ / 2 + .014), -.045, Z0 + .140), (s * (W_ / 2 + .019), -.040, Z0 + .112), (s * (W_ / 2 + .019), .040, Z0 + .112), (s * (W_ / 2 + .014), .045, Z0 + .140), (s * (W_ / 2 + .004), .045, Z0 + .150)], .0034, bare, 4); Y.boxes("ACV_sub_lug", [((s * (W_ / 2 + .003), q * .045, Z0 + .152), (.007, .016, .014)) for q in (-1, 1)], pt, .0012)
    FY = -ld / 2; Y.boxes("ACV_sub_hasp", [((0, FY - .0015, LZ - .022), (.030, .003, .056)), ((0, FY - .006, LZ - .040), (.004, .012, .014))], bare, .0010); [C.cyl("ACV_sub_rivet", (x, FY - .003, LZ - .002), (x, FY - .0055, LZ - .002), .0028, bare, seg=12) for x in (-.009, .009)]
    lk = solid("ACV_sub_brass", "#a98a4e", .30, 1.0); PZ_ = LZ - .076; Y.boxes("ACV_sub_lock", [((0, FY - .0085, PZ_), (.036, .013, .034))], lk, .0045); K.tube("ACV_sub_shackle", [(-.0115, FY - .0085, PZ_ + .014), (-.0115, FY - .0085, PZ_ + .030), (-.0082, FY - .0085, PZ_ + .0385), (0, FY - .0085, PZ_ + .0420), (.0082, FY - .0085, PZ_ + .0385), (.0115, FY - .0085, PZ_ + .030), (.0115, FY - .0085, PZ_ + .014)], .0030, steel, 5); C.cyl("ACV_rm_keyhole", (0, FY - .0145, PZ_ - .004), (0, FY - .0156, PZ_ - .004), .0030, ins, seg=14); Y.boxes("ACV_rm_keyslit", [((0, FY - .0152, PZ_ - .009), (.0020, .0012, .009))], ins, .0003)
    day_window(E("WIN", "3.0"), (1.5, 1.3), (0, 0, 0)); w = bpy.data.objects["ACV_day_window"]; w.rotation_mode = "XYZ"; w.rotation_euler = (0, 0, math.radians(90)); w.location = (-2.9, .55, 1.75); K.lamp("ACV_winlight", "AREA", (-2.6, .35, 1.75), E("WL", "95"), (1.0, .84, .62), (0, 0, .95), size=1.1); K.lamp("ACV_winfill", "AREA", (-1.0, -2.6, 1.9), E("WF", "26"), (.74, .90, .92), (0, 0, .9), size=1.6); B_("winbars", [((-2.86, .55 + .25 * i, 1.75), (.03, .03, 1.4)) for i in range(-3, 4)], iron, .003); B_("walll", [((-2.95, 1, .55), (.08, 8, 1.1)), ((-2.95, 1, 2.9), (.08, 8, 1.0)), ((-2.95, -1.7, 1.7), (.08, 3.0, 3.4)), ((-2.95, 3.0, 1.7), (.08, 3.4, 3.4))], wall, 0)
    C.light("night", key_energy=E("KEY", ".5"), key_rot=(35, 0, 30), world_strength=E("WORLD", ".16"), haze=((0, .8, 1.5), (5.6, 4.0, 2.9), E("HAZE", ".02")))
    fly([(0, (.115, -.56, PZ_ + .030), (.004, FY, PZ_ + .012), (0, FY - .012, PZ_)), (.30, (.105, -.545, LZ + .070), (.002, FY + .01, LZ - .020), (0, FY, LZ - .03)), (.68, (.055, -.345, LZ + .355), (0, -.018, LZ + .0), (0, -.03, LZ)), (1, (.012, -.085, LZ + .415), (0, .0, LZ), (0, 0, LZ + .008))], 46, 4.5, r=.24)
    wrap(["ACV_sub"], ["ACV_winlight"], ["ACV_winlight", "ACV_winfill", "ACV_day_window", "ACV_beam_haze", "ACV_key"], E("EXP", ".9"), ARGS, log, sat=.12, ssat=.6, sup=.85)

elif SHOT == "PHONE":
    src = os.path.join(VEER, "chapter2", "ch02_s01_telephone_v1.blend")
    with bpy.data.libraries.load(src) as (a, b): b.objects = [n for n in a.objects if n.startswith(("ACV_phone", "ACV_digit", "ACV_lamp")) and n != "ACV_phone_line"]
    for o in b.objects: C.col().objects.link(o)
    for o in b.objects:      # seen close: the 2 cradle plates are bigger than the handset and stick out over the edge of the body
        if o.name.startswith("ACV_phone_well"): o.scale = (o.scale.x * .66, o.scale.y * .66, o.scale.z * .5)
        if o.name.startswith("ACV_phone_hook"): o.scale = (o.scale.x * .8, o.scale.y * .8, o.scale.z * .45)
    TZ = .76; top = Y.grain_wood("ACV_rm_desktop", "#150f0b", "#3d2c20", "x", rough=(.10, .24)); B_("desk", [((-2.05, .10, TZ - .03), (6.1, 1.65, .06))], top, .012); B_("deskside", [((-2.05, -.66, .40), (5.7, .05, .66)), ((-2.05, .86, .40), (5.7, .05, .66)), ((.86, .1, .40), (.05, 1.5, .66))], wx, .006); fl = solid("ACV_rm_carpet", "#1d2524", .95); B_("floor", [((-1, 0, -.05), (14, 12, .1))], fl, 0); wall = solid("ACV_rm_wall", "#4c5551", .9)
    # the room ends in 3 tall windows; far below them the city: a long building with a dome, street lamps, small windows
    WX = 3.4; B_("wallw", [((WX, y, 1.8), (.16, w, 3.6)) for y, w in ((-3.55, 3.3), (-.90, .5), (.90, .5), (3.55, 3.3))] + [((WX, 0, 3.35), (.16, 10, .7)), ((WX, 0, .22), (.16, 10, .44))], wall, 0); B_("wfr", [((WX - .02, y, 1.72), (.06, .05, 2.6)) for y in (-1.92, -1.52, -1.14, -.66, 0, .66, 1.14, 1.52, 1.92)] + [((WX - .02, 0, z), (.06, 4.0, .05)) for z in (.46, 2.30, 2.98)], wz, .004)
    ct = solid("ACV_rm_curtain", "#26302e", .9)
    for s in (-1, 1): V = [(WX - .18 + .045 * math.sin(i * .9), s * (1.72 + .030 * i), z) for i in range(34) for z in (.05, 3.1)]; K.mesh("ACV_rm_curtain", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(33)], ct)
    bk = solid("ACV_rm_far", "#141b1a", .95); X0 = 170; B_("far", [((X0, 0, -1.1), (16, 96, 17.2)), ((X0, -46, 1.2), (18, 15, 21.6)), ((X0, 46, 1.2), (18, 15, 21.6)), ((X0, -20, 7), (14, 9, 6))], bk, 0); d = K.lathe("ACV_rm_dome", [(7.0, 0), (7.0, 5.0), (7.7, 5.4), (7.4, 6.4), (6.9, 9.2), (5.6, 12.0), (3.4, 14.2), (1.4, 15.2), (1.2, 17.0), (.5, 18.0), (0, 20.5)], bk, 40); d.location = (X0, E("DOME", "33"), 13); B_("fardrum", [((X0, E("DOME", "33"), 9), (14, 19, 9))], bk, 0); sk = bpy.data.materials.new("ACV_city_sky"); sk.use_nodes = True; N, L = sk.node_tree.nodes, sk.node_tree.links; N.clear(); o_ = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], o_.inputs[0]); g = N.new("ShaderNodeNewGeometry"); s_ = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], s_.inputs[0]); r_ = N.new("ShaderNodeMapRange"); r_.inputs[1].default_value = -5; r_.inputs[2].default_value = 75; r_.inputs[3].default_value = 1.0; r_.inputs[4].default_value = .18; L.new(s_.outputs[2], r_.inputs[0]); em.inputs[0].default_value = (.055, .135, .135, 1); q_ = N.new("ShaderNodeMath"); q_.operation = "MULTIPLY"; q_.inputs[1].default_value = E("SKYG", ".55"); L.new(r_.outputs[0], q_.inputs[0]); L.new(q_.outputs[0], em.inputs[1]); w_ = K.mesh("ACV_city_sky", [(420, -420, -60), (420, 420, -60), (420, 420, 260), (420, -420, 260)], [(0, 1, 2, 3)], sk, smooth=False); w_.visible_diffuse = w_.visible_glossy = False; rr = random.Random(8)
    gd = bpy.data.materials.new("ACV_city_ground"); gd.use_nodes = True; N, L = gd.node_tree.nodes, gd.node_tree.links; N.clear(); o_ = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], o_.inputs[0]); em.inputs[0].default_value = (.055, .135, .135, 1); g = N.new("ShaderNodeNewGeometry"); s_ = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], s_.inputs[0]); r_ = N.new("ShaderNodeMapRange"); r_.interpolation_type = "SMOOTHSTEP"; r_.inputs[1].default_value = 175; r_.inputs[2].default_value = 420; r_.inputs[3].default_value = .030; r_.inputs[4].default_value = E("SKYG", ".55"); L.new(s_.outputs[0], r_.inputs[0]); L.new(r_.outputs[0], em.inputs[1])      # the ground of the city: dark, it takes the sky's colour far away; without it the houses float
    w2 = K.mesh("ACV_city_ground", [(10, -420, -9.7), (420, -420, -9.7), (420, 420, -9.7), (10, 420, -9.7)], [(0, 1, 2, 3)], gd, smooth=False); w2.visible_diffuse = w2.visible_glossy = False
    for nm, col, st, n, zr, xr in (("a", "#ffb060", 60, 52, (-9.2, -8.0), (60, 150)), ("b", "#9fe6dc", 42, 30, (-8.8, -7.6), (55, 145)), ("c", "#ffc98a", 14, 46, (-3, 6.5), (160, 161))):
        e = emit("ACV_city_" + nm, col, st); V, F = [], []
        for i in range(n):
            x = rr.uniform(*xr); y = rr.uniform(-.62, .62) * x if nm != "c" else rr.uniform(-50, 50); z = rr.uniform(*zr); q = (.20 if nm != "c" else .34) * (x / 100); k = len(V); V += [(x, y + q * math.cos(g_ * .7854), z + q * math.sin(g_ * .7854)) for g_ in range(8)]; F.append(tuple(range(k, k + 8)))
        o = K.mesh("ACV_city_" + nm, V, F, e, smooth=False); o.visible_diffuse = False
    K.lamp("ACV_nightsky", "AREA", (WX + 1.4, 0, 2.6), E("SKY", "60"), (.62, .86, .92), (-1.5, 0, .8), size=3.0).visible_camera = False
    rf_ = K.lamp("ACV_nightfill", "AREA", (-3.0, .4, 3.2), E("RF", "50"), (.50, .78, .80), (3.2, 0, 1.3), size=4.0); rf_.visible_camera = rf_.visible_glossy = False      # a trace of light on the walls and the back of the chair
    # an empty chair at the far end, its back a dark shape against the window
    lt = solid("ACV_rm_leather", "#1a201f", .32); ch = at(1.72, -.62, 0, math.radians(E("CHY", "38"))); a = B_("chair", [((0, 0, .49), (.50, .52, .11)), ((-.02, -.31, .69), (.36, .06, .045)), ((-.02, .31, .69), (.36, .06, .045)), ((.10, -.31, .60), (.05, .05, .18)), ((.10, .31, .60), (.05, .05, .18))], lt, .022); a.matrix_world = ch; nu, nv = 16, 24; V = []      # its back: narrow at the top, round corners, a little hollow
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = 2 * i / nu - 1, j / nv; w = .27 * (1 - .22 * v) * (1 - max(0, (v - .72) / .28) ** 2.6 * .55); V.append((.24 + .10 * v + .05 * (1 - u * u), u * w, .50 + .62 * v))
    b = K.mesh("ACV_rm_chairback", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], lt); so = b.modifiers.new("t", "SOLIDIFY"); so.thickness = .075; bv = b.modifiers.new("b", "BEVEL"); bv.width = .022; bv.segments = 3; bv.limit_method = "ANGLE"; b.matrix_world = ch; C.cyl("ACV_rm_chairfoot", (1.72, -.62, .02), (1.72, -.62, .46), .035, iron, seg=16)
    for l in [o for o in C.col().objects if o.type == "LIGHT" and o.name.startswith("ACV_lamp")]: l.data.energy *= E("LAMPK", "1.0"); l.visible_glossy = False; log("lamp", l.name, l.data.type, round(l.data.energy, 2))
    C.light("night", key_energy=E("KEY", ".10"), key_rot=(40, 0, 20), world_strength=E("WORLD", ".15"), haze=((-1.2, 0, 1.6), (8.8, 5.0, 3.2), E("HAZE", "0")) if E("HAZE", "0") else None);      # no haze: seen against the evening sky it leaves crinkles w = bpy.context.scene.world
    fly([(0, (-.50, -.30, 1.05), (.16, .055, .86), (.10, .02, .83)), (.40, (-1.55, -.27, 1.12), (.42, .04, .90), (.10, .02, .84)), (1, (-4.75, -.05, 1.22), (.60, .03, .93), (.10, .02, .84))], 36, 3.2, warp=lambda x: ease(x, .30) ** 1.25)
    wrap(["ACV_phone", "ACV_digit"], ["ACV_lamp"], ["ACV_lamp_spot", "ACV_lamp_bulb", "ACV_city", "ACV_nightsky", "ACV_beam_haze", "ACV_key", "ACV_rm_desk"], E("EXP", ".9"), ARGS, log, sat=.15, ssat=.6, sup=.9, warm_emit=["ACV_lamp_bulb", "ACV_city_a", "ACV_city_c"])

elif SHOT == "COFFEE":
    wall = Q.photo_grey("ACV_rm_wall", "beige_wall_001", "#6e6f66", "#a5a497", (.85, .97), .6, nstr=.5); fl = Q.photo_grey("ACV_rm_floor", "concrete_floor_worn_001", "#33342f", "#5f5e55", (.35, .7), .6, nstr=.4); TZ = .74; WY = .86; Z0, Z1 = 1.02, 2.02; HW = .52
    Y.wall("ACV_rm_wallw", -3.5, 3.5, WY + .16, -.1, 3.2, .16, [(-HW, HW, Z0, Z1)], wall); B_("floor", [((0, -1.2, -.05), (7, 5.2, .1))], fl, 0); B_("shell", [((s * 3.4, -1.2, 1.5), (.1, 5.4, 3.4)) for s in (-1, 1)] + [((0, -1.2, 3.2), (7, 5.4, .1)), ((0, -3.8, 1.5), (7, .1, 3.4))], wall, 0); B_("wbars", [((x, WY + .06, (Z0 + Z1) / 2), (.016, .016, Z1 - Z0)) for x in np.linspace(-HW, HW, 9)[1:-1]] + [((0, WY + .06, z), (2 * HW, .016, .03)) for z in (1.35, 1.69)], iron, .002); B_("wfr", [((s * (HW - .02), WY + .05, (Z0 + Z1) / 2), (.05, .10, Z1 - Z0)) for s in (-1, 0, 1)], wz, .004); B_("wsill", [((0, WY - .01, Z0 - .02), (2 * HW + .1, .24, .04))], wx, .005)
    tw_ = Y.grain_wood("ACV_rm_tabletop", "#3a2c20", "#7d6850", "x", rough=(.30, .52)); B_("table", [((0, .06 + .152 * i, TZ - .015), (1.02, .149, .03)) for i in range(-2, 3)], tw_, .005); B_("apron", [((0, .06 + s * .32, TZ - .08), (.86, .022, .09)) for s in (-1, 1)] + [((s * .43, .06, TZ - .08), (.022, .62, .09)) for s in (-1, 1)], wx, .004); B_("tlegs", [((sx * .43, .06 + sy * .31, (TZ - .03) / 2), (.05, .05, TZ - .03)) for sx in (-1, 1) for sy in (-1, 1)], wz, .004)
    st_ = solid("ACV_sub_steel", "#b9beb9", .16, 1.0); cof = solid("ACV_sub_coffee", "#6b4427", .25); fro = grain(solid("ACV_sub_froth", "#b98d5e", .55), 420, .5, .0008); cups = []
    for i in (0, 1):
        e = bpy.data.objects.new(f"ACV_cup{i}", None); C.col().objects.link(e); rp = Q.spline([(.0, 0, .0045), (.026, 0, .0040), (.0275, 0, .008), (.0285, 0, .030), (.0305, 0, .060), (.0335, 0, .080), (.0375, 0, .0860), (.0385, 0, .0866)], 40); pr = [(.0, .003)] + [(p[0], p[2]) for p in rp[1:]] + [(p[0] - .0013, p[2]) for p in rp[::-1][:-10]]
        bowl = [(0, .0), (.030, .0), (.034, .003), (.0445, .020), (.0500, .0300), (.0555, .0325), (.0555, .0337), (.0492, .0315), (.0432, .0205), (.0325, .0046), (0, .0030)]; a = K.lathe(f"ACV_sub_tumbler{i}", pr, st_, 72); b = K.lathe(f"ACV_sub_bowl{i}", bowl, st_, 72); s = K.lathe(f"ACV_sub_coffee{i}", [(0, .0722), (.0225, .0722), (.0262, .0726)], cof, 48); q = K.lathe(f"ACV_sub_froth{i}", [(.0205, .0724), (.0225, .0736), (.0262, .0740), (.0302, .0730)], fro, 48)
        for o in (a, b, s, q): o.parent = e
        a.location.z = .0030; s.location.z = q.location.z = .0030; cups.append(e)
    # 8 days. In every night between them the 2 stand a little closer; on the last day they stay
    N_, DL = 8, int(E("DL", "70")); half = [.315, .282, .245, .208, .170, .130, .092, .0575]; off = [(0, .02), (.008, .0), (-.006, .025), (.004, .01), (-.004, .015), (.006, .02), (0, .012), (0, .015)]; dayof = lambda f: min(N_ - 1, (f - 1) // DL); az0, az1 = -52.0, 52.0
    su = Q.sun(E("SUN", "3.4"), 36, 0, .55, (1.0, .76, .48)); en, rot = [], []
    for f in range(1, FRAMES + 1):
        d = dayof(f); t = ((f - 1) - d * DL) / DL; last = d == N_ - 1
        if last: t_ = min(1, t * DL / 110); u = .53 * (1 - (1 - t_) ** 2.2); az = az0 + (az1 - az0) * u; k = float(SS(t * DL / 9))
        else: az = az0 + (az1 - az0) * t; k = float(SS(t * DL / 9) * SS((1 - t) * DL / 9))
        el = 24 + 17 * math.sin(math.pi * (az - az0) / (az1 - az0)); en.append(E("SUN", "3.4") * k); rot.append((el, az))
        for i, e in enumerate(cups):
            e.location = ((-1, 1)[i] * half[d] + off[d][0], off[d][1] + (.012, -.010)[i], TZ)
            if t < 1 / DL or f == 1: [e.keyframe_insert("location", frame=f)]
    for e in cups:      # they jump, they don't slide: it happens in the dark
        for fc in [c for l in e.animation_data.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves]: [setattr(k_, "interpolation", "CONSTANT") for k_ in fc.keyframe_points]
    su.rotation_mode = "QUATERNION"; qp = None
    for f, (el, az) in enumerate(rot, 1):
        e_, a_ = math.radians(el), math.radians(az); q = Vector((math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_))).to_track_quat("Z", "Y"); q = -q if qp is not None and qt_dot(q, qp) < 0 else q; qp = q.copy(); su.rotation_quaternion = q; su.keyframe_insert("rotation_quaternion", frame=f)
    bake(su.data, "energy", en); K.lamp("ACV_skyfill", "AREA", (0, WY + .05, 1.55), E("FILL", "4.5"), (.70, .88, .92), (0, -.2, .74), size=1.0).visible_camera = False; q = K.lamp("ACV_roomfill", "AREA", (-1.6, -2.4, 2.5), E("ROOM", "16"), (.70, .90, .90), (0, .7, .7), size=2.2); q.visible_camera = q.visible_glossy = False
    C.light("night", key_energy=0.0, key_rot=(50, 0, 0), world_strength=E("WORLD", ".42"), haze=((0, -.6, 1.4), (6.0, 2.6, 2.7), E("HAZE", ".012")))
    fly([(0, (.10, -1.02, 1.335), (0, .045, .770), (0, .01, .80))], E("LENS", "50"), 5.6)
    wrap(["ACV_sub"], ["ACV_sun"], ["ACV_sun", "ACV_skyfill", "ACV_roomfill", "ACV_beam_haze", "ACV_key"], E("EXP", ".85"), ARGS, log, sat=.12, ssat=.75, sup=.9)

elif SHOT == "SLATE":
    fl = Q.photo_grey("ACV_rm_floor", "beige_wall_001", "#3d3428", "#75664f", (.85, .97), 1.3, nstr=1.0); C.plane("ACV_rm_floorp", -3, 3, -3, 3, 0, fl, 1, 1); SWI, SHE = .230, .312; SZ = .012; SC = Vector((.02, 0, 0))
    sl = pic("ACV_sub_slate", "slate.png", .62, bump=.35); e = bpy.data.objects.new("ACV_slate", None); C.col().objects.link(e); face = sheet("ACV_sub_face", lambda u, v: ((u - .5) * SWI, (v - .5) * SHE, SZ - .002), sl); t = .021; fr_ = Y.boxes("ACV_sub_framex", [((0, s * (SHE / 2 + t / 2 - .001), SZ / 2), (SWI + 2 * t, t, SZ + .003)) for s in (-1, 1)], Y.grain_wood("ACV_sub_wood_x", "#4a3723", "#97795a", "x", rough=(.5, .7)), .004); f2 = Y.boxes("ACV_sub_framey", [((s * (SWI / 2 + t / 2 - .001), 0, SZ / 2 - .0006), (t, SHE, SZ + .002)) for s in (-1, 1)], Y.grain_wood("ACV_sub_wood_y", "#4a3723", "#97795a", "y", rough=(.5, .7)), .004)
    # the first letter of the Tamil alphabet, stroke by stroke: the small loop, the big bow, the line to the right; then the upright
    S1 = [(424, 384), (447, 414), (462, 452), (458, 490), (433, 519), (396, 529), (358, 521), (333, 495), (325, 460), (333, 424), (356, 397), (392, 384), (440, 379), (494, 388), (540, 420), (567, 466), (577, 530), (573, 598), (549, 652), (505, 696), (440, 730), (360, 744), (280, 740), (212, 722), (166, 694), (148, 660), (158, 632), (196, 620), (300, 619), (450, 619), (600, 619), (716, 619)]; S2 = [(718, 368), (718, 500), (718, 640), (718, 778)]
    def chalk(name, a, wob=0.0, seed=0):
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin("#e6e2d6"), 1); b.inputs["Roughness"].default_value = 1; tc = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1500; n.inputs["Detail"].default_value = 4; L.new(tc.outputs["Position"], n.inputs["Vector"]); n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 130; L.new(tc.outputs["Position"], n2.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .55; L.new(n2.outputs[0], ad.inputs[0]); L.new(n.outputs[0], ad.inputs[2]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = a; r.inputs[2].default_value = a + .13; L.new(ad.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Alpha"]); return m
    cm = chalk("ACV_sub_chalk", .66); cm2 = chalk("ACV_sub_chalk2", .63); g_ = 1 / 4600
    def letter(nm, strokes, cx, cy, s, mat, warp=None, r=.0027):
        out = []
        for i, pts in enumerate(strokes):
            q = Q.spline([(x, y, 0) for x, y in pts], 130 if len(pts) > 6 else 40); P_ = []
            for j, p in enumerate(q):
                x, y = (p[0] - 440) * g_ * s, -(p[1] - 565) * g_ * s
                if warp: x, y = warp(x, y, i, j / (len(q) - 1))
                P_.append((cx + x, cy + y, SZ - .0014))
            o = K.tube(f"{nm}{i}", P_, r, mat, 3); o.data.use_fill_caps = True; o.scale.z = .10; o.location.z = SZ - .00205 - (SZ - .0014) * .10
            for sp in o.data.splines:      # the hand presses harder and softer
                for q_ in sp.points: q_.radius = rs.uniform(.78, 1.12)
            o.data.bevel_factor_mapping_end = "SPLINE"; out.append(o)
        return out
    rn_ = np.random.default_rng(14); ph = rn_.uniform(0, 6.28, 12)
    def crooked(x, y, i, t):      # the same letter by a hand that never wrote before
        a = math.radians(-6.5); fq = .30 if i else 1.0; w = lambda f, k: math.sin(f * fq * t * 6.28 + ph[k]); X, Y_ = x * 1.08 + .0030 * w(2.3, 0) + .0012 * w(7.1, 1) + .0005 * w(17, 2), y * .94 + .0030 * w(1.9, 3) + .0014 * w(6.3, 4) + .0005 * w(19, 5)
        if i == 0: X += .010 * max(0, .16 - t) / .16; Y_ += -.009 * max(0, t - .80) / .20 + .006 * max(0, .16 - t) / .16
        else: X += -.006 + .014 * t; Y_ = Y_ * .80 - .008
        return X * math.cos(a) - Y_ * math.sin(a), X * math.sin(a) + Y_ * math.cos(a)
    good = letter("ACV_sub_lettera", (S1, S2), 0, .080, .95, cm); bad = letter("ACV_sub_letterb", (S1, S2), .004, -.074, .93, cm2, crooked, .0026)
    F0, F1, F2, F3 = (int(E(k, d)) for k, d in (("W0", "34"), ("W1", "166"), ("W2", "184"), ("W3", "212")))
    def speed(u): return u + .030 * math.sin(6.28 * 3 * u) + .012 * math.sin(6.28 * 7 * u + 1)      # it hesitates
    bake(bad[0].data, "bevel_factor_end", [min(1, max(0, speed(min(1, max(0, (f - F0) / (F1 - F0)))))) for f in range(1, FRAMES + 1)]); bake(bad[1].data, "bevel_factor_end", [min(1, max(0, ((f - F2) / (F3 - F2)))) ** .8 for f in range(1, FRAMES + 1)])
    for o in bad: o.hide_render = False
    for o, f in ((bad[0], F0), (bad[1], F2)): o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_render", frame=f - 1); o.hide_render = False; o.keyframe_insert("hide_render", frame=f)
    st = C.cyl("ACV_sub_stub", (.068, -.170, SZ + .0045), (.103, -.163, SZ + .0045), .0046, solid("ACV_sub_stub", "#d9d5c9", .95), seg=16, r2=.0040)
    for o in [face, fr_, f2, st] + good + bad: o.parent = e
    e.location = SC; e.rotation_mode = "XYZ"; e.rotation_euler = (0, 0, math.radians(3.5))
    with bpy.data.libraries.load(os.path.join(HERE, "assets", "oil_lamp_v1.blend")) as (a, b): b.objects = list(a.objects)
    lp = bpy.data.objects.new("ACV_lamp_root", None); C.col().objects.link(lp)
    for o in b.objects: C.col().objects.link(o); o.parent = lp
    LX, LY = E("LX", "-.258"), E("LY", ".112"); TR = Matrix.Translation((LX, LY, .0005)) @ Matrix.Rotation(math.radians(E("LROT", "72")), 4, "Z") @ Matrix.Translation((-.02, .06, -1.0)); lp.matrix_world = TR; FLP = TR @ Vector((-.022, -.139, 1.092))      # in its own file the lamp stands at (.02, -.06, 1.0), its flame at (-.022, -.139, 1.07)
    if E("MAT", "0"): P.flat_mat("ACV_rm_mat", .05, -.02, 1.9, 1.15, .06, M, .0015)
    C.light("night", key_energy=E("KEY", ".28"), key_rot=(40, 0, -30), world_strength=E("WORLD", ".10"), haze=((0, 0, .6), (3, 3, 1.15), E("HAZE", ".02")))
    fm = bpy.data.objects["ACV_flame_light"]; log("flame", round(fm.data.energy, 3)); q = K.lamp("ACV_flamewide", "POINT", tuple(FLP), E("FL", ".9"), (1.0, .56, .22), shadow_soft_size=.010); q.visible_camera = q.visible_glossy = False; q = K.lamp("ACV_slatefill", "AREA", (.75, .55, 1.15), E("SFILL", "3.2"), (.66, .88, .92), (.02, 0, 0), size=.8); q.visible_camera = False
    fly([(0, (.012, -.300, .730), (.0, .006, 0), (.02, -.02, .01))], 40, 5.6)
    wrap(["ACV_sub", "ACV_lamp"], ["ACV_flame"], ["ACV_flame", "ACV_slatefill", "ACV_beam_haze", "ACV_key", "ACV_sub_slate", "ACV_sub_chalk"], E("EXP", ".9"), ARGS, log, sat=.15, ssat=.7, sup=.9, warm_emit=["ACV_flame"])
