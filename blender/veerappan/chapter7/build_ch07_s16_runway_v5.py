"""CH07 S16 v5 = v3 (glowing white, the still v5) with a closer camera, a longer lens and a soft background (user, 25 Dec 23:26: "zoom in a bit more so we can focus on Rajkumar more and slight blur on the background").
CH07 S16 v3, the big airport (HAL, Bengaluru), 16 November 2000: he kneels on the runway, and now the helicopter he came in stands behind him, its rotor running down (PC, 25 Dec 2026). User: "add some elements - like that helicopter/jet he came from. So that we know where he is instead it just looks like a highway road."
v2 = the Mac's scene without the helicopter. New here: heli_dauphin.py (why this type: see its top), the airport north of the runway as on Google Maps (25 Dec): taxiway about 190 m away, then the apron with parked airliners, hangars, a low terminal and the tower; windsock, runway edge lights.
Real things: runway 61 m wide, almost east-west; centre dashes 33 m with 33 m gaps. He came by helicopter (Rediff, Gulf News, Frontline), about 11 to noon: high white light. No airline, no lettering, no emblem.
  FB1_FRAMES=384 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s16_runway_v5.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [HERE, os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T
from ch03_common import *
import people3d as PP, heli_dauphin as HD
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[runway]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(16); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# x = along the runway, y = across. White line to white line: y 0 to 61
asp = photo_grey("ACV_runway_asphalt", "asphalt_02", "#2b2d2d", "#6b6c69", (.55, .85), .22, nstr=.8); N, L = asp.node_tree.nodes, asp.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket
g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0])
def math_(op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def noise(scale, sq, lo, hi, a, b):
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sq; L.new(g.outputs["Position"], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5; L.new(mp.outputs[0], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = lo, hi, a, b; L.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
rub = math_("MULTIPLY", math_("EXPONENT", math_("MULTIPLY", math_("POWER", math_("DIVIDE", math_("ABSOLUTE", math_("SUBTRACT", sp.outputs[1], 30.5)), 7.0), 2.0), -1.0)), noise(1.0, (.02, .9, 1), .35, .65, .25, 1.0))      # rubber: long dark streaks along the middle
dk = math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", rub, .55)), noise(.10, (1, 1, 1), .35, .65, .80, 1.12)); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; cc = N.new("ShaderNodeCombineColor"); [L.new(dk, cc.inputs[i]) for i in range(3)]; L.new(src, mx.inputs[6]); L.new(cc.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
C.plane("ACV_runway", -600, 1500, -5.6, 66.6, 0, asp, 420, 14)
white = photo_grey("ACV_runway_paint", "asphalt_02", "#a5a49c", "#e8e6dc", (.5, .8), .22, nstr=.6)
box_ = lambda n, x0, x1, y0, y1: C.plane("ACV_paint_" + n, x0, x1, y0, y1, .004, white, max(1, int((x1 - x0) / 5)), 1)
box_("near", -600, 1500, -.45, .45); box_("far", -600, 1500, 60.55, 61.45)
for i in range(-9, 23): box_(f"dash{i}", i * 66 - 12, i * 66 + 21, 30.05, 30.95)
# the grass: dry and low, 1 calm surface with long soft waves, a few clumps only at the runway's edge
soil = photo_grey("ACV_field", "ms_dried_leaves_sticks", "#4a4430", "#978a62", (.9, 1), .34, nstr=.8)
def Hf(X, Y): d = np.maximum(-4.0 - Y, Y - 65.0) + .22 * np.sin(X * 1.3 + 2 * np.sin(X * .37)) + .10 * np.sin(X * 5.1); return -.035 + .10 * SS(d / .8 + .4) + .22 * Q.fbm(X, Y, 38, 3, 4) * SS(d / 14) + .03 * Q.fbm(X, Y, 3, 2, 7) * SS(d / 1.5) - .6 * (1 - SS((d + 1.2) / 1.2))
C.terrain("ACV_field_near", -90, 160, -40, -2.8, (1300, 420), Hf, soil); soilf = K.stain(photo_grey("ACV_field_far", "ms_dried_leaves_sticks", "#58523c", "#877b59", (.9, 1), .045, nstr=.25), speck=(.55, .22), blot=(.035, .34)); C.terrain("ACV_field_far", -600, 1500, 64.2, 900, (520, 420), Hf, soilf); C.terrain("ACV_field_side", -600, 1500, -300, -39.9, (300, 60), Hf, soil)
gz = lambda x, y: float(Hf(np.array([x]), np.array([y]))[0])
blade = bpy.data.materials.new("ACV_grass_dry"); blade.use_nodes = True; b = blade.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.46, .38, .20, 1); b.inputs["Subsurface Weight"].default_value = 0; b.inputs["Transmission Weight"].default_value = 0; b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .1; TUFT = []
for k in range(5):      # low-poly tufts: 16 broad bent blades each; 2 shapes of the same tuft, the wind goes between them
    r = random.Random(70 + k); V, V2, F = [], [], []
    for i in range(16):
        a, l, w, out = r.uniform(0, 6.283), r.uniform(.20, .46), r.uniform(.009, .017), r.uniform(.08, .30); bx, by = r.gauss(0, .07), r.gauss(0, .07); ca, sa = math.cos(a), math.sin(a); n0 = len(V)
        for t, ww in ((0, 1), (.4, .95), (.75, .6), (1, .06)):
            for s_ in (-1, 1): x, y, z = bx + ca * out * t * t - sa * w * ww * s_, by + sa * out * t * t + ca * w * ww * s_, l * t * (1 - .15 * t); V.append((x, y, z)); V2.append((x + .15 * t * t, y + .02 * t * t, z - .04 * t * t))
        F += [(n0 + j * 2, n0 + j * 2 + 1, n0 + j * 2 + 3, n0 + j * 2 + 2) for j in range(3)]
    TUFT.append((V, V2, F))
def meadow(name, pts):
    """1 mesh for a strip of tufts; the wind runs over it as slow waves (4 shape keys, a quarter wave apart)"""
    V, D, F, ph = [], [], [], []
    for x, y, s, a, k in pts:
        v, v2, f = TUFT[k]; n0 = len(V); ca, sa = math.cos(a) * s, math.sin(a) * s; z = gz(x, y) - .02
        for (px_, py_, pz_), (qx, qy, qz) in zip(v, v2): V.append((x + px_ * ca - py_ * sa, y + px_ * sa + py_ * ca, z + pz_ * s)); D.append(((qx - px_) * s, (qy - py_) * s, (qz - pz_) * s)); ph.append(x * .42 + y * .17 + .5 * math.sin(x * .13 + y * .3))
        F += [tuple(n0 + i for i in q) for q in f]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(blade); o = bpy.data.objects.new(name, me); C.col().objects.link(o); V, D, ph = np.array(V), np.array(D), np.array(ph); o.shape_key_add(name="Basis")
    for nm, fn, sh in (("sin", np.sin, 0.0), ("cos", np.cos, 1.5708)):
        k = o.shape_key_add(name=nm); k.data.foreach_set("co", (V + D * fn(ph)[:, None]).ravel()); k.slider_min = -1.5
        for fr in range(1, FRAMES + 3, 3): t = (fr - 1) / 24; gust = .55 + .30 * math.sin(t * .55 + .6); k.value = gust * (math.cos(1.9 * t) if nm == "sin" else -math.sin(1.9 * t)); k.keyframe_insert("value", frame=fr)
    return o
rg = random.Random(3); pts = []
for i in range(9000):      # thick at the front, thin and low where it creeps over the edge of the asphalt
    x, y = rg.uniform(-22, 46), rg.uniform(-10.5, -3.2); n_ = .5 + .5 * math.sin(x * .7 + y) * math.cos(x * .23 + 1 + y * .5); s_ = rg.uniform(.55, 1.1) * min(1, .42 + .25 * max(0, -3.4 - y))
    if rg.random() < (.25 + .75 * n_) * min(1, .10 + .55 * max(0, -3.2 - y)): pts.append((x, y, s_, rg.uniform(0, 6.28), rg.randrange(5)))
meadow("ACV_meadow_near", pts); log("tufts", len(pts))
# far side: low bushes and trees in the mist, the edge of the field
TP = C.tree_protos(); LF = T.tidy(TP); rn = np.random.default_rng(8); far = []
for i in range(330): x, y = rn.uniform(-420, 900), 330 + abs(rn.normal(0, 70)); far.append((x, y, gz(x, y) - .4, int(rn.choice((0, 1, 2, 3))), rn.uniform(8, 13)))
for i in range(40): x, y = rn.uniform(-200, 420), rn.uniform(95, 300); far.append((x, y, gz(x, y) - .1, 5, rn.uniform(1.0, 2.2)))
HX, HY = E("HX", "0"), E("HY", "10"); DIR = Vector((16, 19.8, 0)).normalized(); C0 = Vector((HX, HY, E("CZ", "1.4"))) - DIR * E("DIST", "18"); L0 = Vector((HX + E("LX", "1.0"), HY - E("LX", "1.0") * .82, 0)); FW = Vector((L0.x - C0.x, L0.y - C0.y, 0)).normalized(); RG = Vector((FW.y, -FW.x, 0)); FPX = E("LENS", "85") / 36 * 1920
def at(u, depth): return Vector((C0.x, C0.y, 0)) + FW * depth + RG * (u - 960) / FPX * depth      # the place on the ground at picture column u, depth metres away
def at_y(u, y): d = FW + RG * (u - 960) / FPX; return Vector((C0.x, C0.y, 0)) + d * (y - C0.y) / d.y      # ... and on the line y
AP0, AP1 = at_y(-200, 330).x, at_y(1500, 330).x; far = [t for t in far if not (AP0 < t[0] < AP1 and 200 < t[1] < 440)]
for i in range(150): x = rn.uniform(AP0, AP1); y = 455 + abs(rn.normal(0, 45)); far.append((x, y, gz(x, y) - .4, int(rn.choice((0, 1, 2, 3))), rn.uniform(9, 14)))
Q.put("ACV_wood_far", TP, far, 6)
# ---- the airport
conc = photo_grey("ACV_concrete", "asphalt_02", "#77786f", "#b4b3a8", (.7, .95), .18, nstr=.4); wallm = photo_grey("ACV_wall_pale", "asphalt_02", "#a3a49c", "#cfcec4", (.7, .95), .25, nstr=.3); roofm = solid("ACV_roof_grey", "#6d7371", .6); glassm = solid("ACV_glass_dark", "#1d2526", .12); steel = solid("ACV_steel_grey", "#8b908e", .45); planem = solid("ACV_plane_white", "#d4d6d2", .35); finm = solid("ACV_plane_fin", "#33474a", .4)
C.plane("ACV_taxiway", -600, 1500, 196, 219, .34, conc, 60, 1); C.plane("ACV_apron", AP0 - 60, AP1 + 120, 292, 398, .34, conc, 40, 6)
bx = lambda n, x, y, z, sx, sy, sz, m, rn_=.05: C.box("ACV_ap_" + n, (x, y, z), (sx, sy, sz), m, rn_)
TX = at_y(E("TERMX", "380"), 412).x; bx("term", TX, 412, 5.0, 104, 22, 10, wallm); bx("term_glass", TX, 400.9, 5.6, 96, .4, 4.2, glassm); bx("term_canopy", TX, 397, 8.6, 108, 9, .7, roofm); bx("term_top", TX - 18, 414, 12, 44, 16, 4.4, wallm); bx("term_top_glass", TX - 18, 405.8, 12.2, 40, .4, 2, glassm)
for k in range(13): bx(f"term_post{k}", TX - 48 + 8 * k, 393.4, 4.2, .55, .55, 8.4, steel, 0)
WX = at_y(E("TOWER", "1010"), 404).x; bx("tower", WX, 404, 11, 5.4, 5.4, 22, wallm, .1); bx("tower_band", WX, 404, 21.6, 7.6, 7.6, 1.0, roofm, .1)
V = [(WX + r_ * math.cos(math.pi / 4 * k + .39), 404 + r_ * math.sin(math.pi / 4 * k + .39), z) for r_, z in ((3.7, 22), (4.7, 25.4)) for k in range(8)]; K.mesh("ACV_ap_cab", V, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)], glassm, False); C.cyl("ACV_ap_cabroof", (WX, 404, 25.4), (WX, 404, 26.3), 5.4, roofm, seg=8); C.cyl("ACV_ap_mast", (WX, 404, 26), (WX, 404, 33), .14, steel, seg=8)
def hangar(n, x, y, w, d, h):      # an arched roof on low walls, a dark door
    a = np.linspace(0, math.pi, 15); pr = [(-w / 2, 0), (-w / 2, h * .45)] + [(-w / 2 * math.cos(t), h * .45 + h * .55 * math.sin(t)) for t in a[1:-1]] + [(w / 2, h * .45), (w / 2, 0)]; m = len(pr); v = [(x + p, y - d / 2, z) for p, z in pr] + [(x + p, y + d / 2, z) for p, z in pr]; K.mesh("ACV_ap_hangar" + n, v, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], roofm, False); bx("hdoor" + n, x, y - d / 2 - .1, h * .32, w * .78, .3, h * .64, glassm, 0)
for k in range(3): hangar(str(k), at_y(E("HANG", "1230"), 408).x + 52 * k, 418, 46, 46, 17)
def airliner(n, p, yaw, s=1.0):      # a twin-engined airliner of the usual size, 37.6 m; plain white, no airline
    prof = [(18.8, .05, -.55), (18.4, .55, -.50), (17.4, 1.15, -.30), (15.6, 1.72, -.08), (13, 1.97, 0), (-7, 1.97, 0), (-11, 1.75, .25), (-15, 1.05, .85), (-18.4, .25, 1.35)]; sg = 24; V = [(x, r_ * math.cos(a), 3.7 + dz + r_ * math.sin(a)) for x, r_, dz in prof for a in np.linspace(0, 2 * math.pi, sg, endpoint=False)]; F = [(i * sg + k, i * sg + (k + 1) % sg, (i + 1) * sg + (k + 1) % sg, (i + 1) * sg + k) for i in range(len(prof) - 1) for k in range(sg)]; ob = [K.mesh(f"ACV_ap_{n}_body", V, F, planem)]
    def slab(nm, pts, t, m_): k = len(pts); a_, b_, c_ = (Vector(q) for q in pts[:3]); nn = (b_ - a_).cross(c_ - a_).normalized() * t / 2; ob.append(K.mesh(f"ACV_ap_{n}_{nm}", [tuple(Vector(q) + nn) for q in pts] + [tuple(Vector(q) - nn) for q in pts], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m_, False))
    slab("fin", [(-11.6, 0, 5.4), (-16.6, 0, 11.6), (-18.8, 0, 11.6), (-17.2, 0, 5.2)], .28, finm); ob.append(C.box(f"ACV_ap_{n}_win", (1.5, 0, 4.35), (24, 3.90, .30), glassm, 0)); ob.append(C.box(f"ACV_ap_{n}_cock", (16.55, 0, 4.05), (1.0, 2.5, .5), glassm, 0))
    for q in (-1, 1): slab(f"wing{q}", [(5.6, q * 1.6, 2.7), (-3.2, q * 17, 4.0), (-4.8, q * 17, 4.0), (-1.6, q * 6, 3.1), (-1.8, q * 1.6, 2.7)], .35, planem); slab(f"tail{q}", [(-14.2, q * .6, 5.0), (-17.4, q * 6.2, 5.6), (-18.6, q * 6.2, 5.6), (-17.4, q * .6, 5.0)], .22, planem); ob.append(C.cyl(f"ACV_ap_{n}_eng{q}", (5.6, q * 5.75, 1.75), (1.4, q * 5.75, 1.85), 1.08, planem, seg=20, r2=.75)); ob.append(C.cyl(f"ACV_ap_{n}_gear{q}", (-1.2, q * 3.8, 0), (-1.2, q * 3.8, 2.6), .28, steel, seg=8)); ob.append(C.cyl(f"ACV_ap_{n}_wh{q}", (-1.2, q * 3.5, .55), (-1.2, q * 4.1, .55), .55, glassm, seg=16))
    ob.append(C.cyl(f"ACV_ap_{n}_ng", (12.4, 0, 0), (12.4, 0, 2.2), .2, steel, seg=8)); g = K.group(f"ACV_ap_{n}", ob); g.location = (p.x, p.y, .34); g.rotation_euler.z = yaw; g.scale = (s,) * 3; return g
airliner("jet1", at_y(E("JET1", "1290"), 330), math.radians(E("JYAW1", "176"))); airliner("jet2", at_y(E("JET2", "250"), 338), math.radians(E("JYAW2", "-24")))
# windsock beside the runway, runway edge lights every 60 m
ws = at_y(E("SOCK", "1868"), 78); z0 = gz(ws.x, ws.y); C.cyl("ACV_sock_pole", (ws.x, ws.y, z0 - .3), (ws.x, ws.y, z0 + 6.2), .07, steel, seg=10, r2=.045); sockw, socko = solid("ACV_sock_white", "#d9d8d0", .8), solid("ACV_sock_dark", "#a0603a", .8); sg = 20; rings_ = 21; V, F, mi = [], [], []
for i in range(rings_):
    t = i / (rings_ - 1); r_ = .46 - .24 * t; dx, dz = 3.5 * t, -.30 * t - .95 * t * t
    for k in range(sg): a = 6.28318 * k / sg; V.append((dx, r_ * math.cos(a), dz + r_ * math.sin(a) * (1 - .25 * t)))
for i in range(rings_ - 1): F += [(i * sg + k, i * sg + (k + 1) % sg, (i + 1) * sg + (k + 1) % sg, (i + 1) * sg + k) for k in range(sg)]; mi += [(i // 4) % 2] * sg
sock = K.mesh("ACV_sock", V, F, [socko, sockw]); sock.data.polygons.foreach_set("material_index", mi); sock.location = (ws.x, ws.y, z0 + 5.8); sock.rotation_mode = "XYZ"; wv = math.atan2(-RG.y, -RG.x) + math.radians(24)
for fr in range(1, FRAMES + 3, 6): t = fr / 24; sock.rotation_euler = (0, math.radians(3 + 5 * math.sin(t * 1.1) + 2 * math.sin(t * 2.7 + 1)), wv + math.radians(7 * math.sin(t * .7 + .5) + 2.5 * math.sin(t * 2.1))); sock.keyframe_insert("rotation_euler", frame=fr)
sb = sock.shape_key_add(name="Basis"); sw = sock.shape_key_add(name="wave"); vv = np.array(V); tt = vv[:, 0] / 3.5; v2 = vv.copy(); v2[:, 2] += .16 * tt * np.sin(tt * 7); v2[:, 1] += .12 * tt * np.cos(tt * 6); sw.data.foreach_set("co", v2.ravel()); sw.slider_min = -1
for fr in range(1, FRAMES + 3, 3): sw.value = math.sin(fr / 24 * 5.2) * (.6 + .3 * math.sin(fr / 24 * .9)); sw.keyframe_insert("value", frame=fr)
lampb = solid("ACV_edge_lamp_body", "#8d8a72", .5); lampg = solid("ACV_edge_lamp_glass", "#c9cdc8", .08, coat=1.0); lb_ = lampg.node_tree.nodes["Principled BSDF"]; lb_.inputs["Emission Color"].default_value = (1, .96, .88, 1); lb_.inputs["Emission Strength"].default_value = E("LAMPS", ".18")
for y_ in (-3.1, 63.6):
    for k in range(-3, 16):
        x_ = E("LAMP0", "-4.6") + 60 * k
        if y_ < 0 and k: continue
        for nm_, pr_, m_ in (("body", [(.0, .0), (.15, .0), (.15, .02), (.06, .035), (.05, .12), (.075, .15), (.08, .185), (.066, .19), (.0, .19)], lampb), ("glass", [(.062, .19), (.060, .225), (.048, .255), (.028, .270), (.0, .275)], lampg)): o_ = K.lathe("ACV_edge_" + nm_, pr_, m_, 28); o_.location = (x_, y_, 0)
# ---- the helicopter he came in
hc = bpy.data.collections.new("ACV_heli"); C.col().children.link(hc); heli, rotor = HD.build("HEL", hc, door=os.environ.get("DOOR", "L")); hp = at(E("HU", "1345"), E("HD", "58")); heli.location = (hp.x, hp.y, .0); heli.rotation_euler.z = math.atan2(RG.y, RG.x) + math.radians(E("HYAW", "218"))
ang, fan = math.radians(E("ROT0", "20")), bpy.data.objects["HEL_fan"]; af = 0.0
for fr in range(-2, FRAMES + 4):      # engines off: the rotor runs down slowly, clockwise from above
    w_ = math.radians(E("RPM0", "30") * 6 / 24) * max(0, 1 - (fr + 2) / E("STOP", "620")) ** 1.15; ang -= w_; af += 2.1 * w_; rotor.rotation_euler.z = ang; rotor.keyframe_insert("rotation_euler", index=2, frame=fr); fan.rotation_euler.y = af; fan.keyframe_insert("rotation_euler", index=1, frame=fr)
if E("HIM", "1"):      # he bows along his own +Y: turned square to the camera, so his side is seen, and he bows into the empty part of the picture
    col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); f = PP.person("ACV_him", "elder-kneeling", .60, False, col); f.location = (HX, HY, -.004); HL = os.environ.get("HIMLOOK", "white"); PP.look(f, HL)
    # he breathes: only the raised back moves, up to 11 mm; knees, feet, hands and head stay where they are (PC, 25 Dec)
    bd = next(o for o in f.children if o.type == "MESH"); bd.data = bd.data.copy(); n_ = len(bd.data.vertices); co = np.empty(n_ * 3, np.float32); bd.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); u_ = (co[:, 1] - lo[1]) / (hi[1] - lo[1]); hgt = (co[:, 2] - lo[2]) / (hi[2] - lo[2]); wt = SS((hgt - .42) / .5) * np.exp(-((u_ - .40) / .20) ** 2)
    bd.shape_key_add(name="Basis"); br = bd.shape_key_add(name="breath"); c2 = co.copy(); c2[:, 2] += wt * E("BREATH", ".011") / .60; br.data.foreach_set("co", c2.ravel())
    for fr in range(1, FRAMES + 3, 4): t = (fr - 1) / 24; br.value = (.5 - .5 * math.cos(6.2832 * t / 3.9)) ** 1.25; br.keyframe_insert("value", frame=fr)
    w = Vector((HX, HY, 0)) - Vector((C0.x, C0.y, 0)); w.normalize(); right = Vector((w.y, -w.x, 0)); f.rotation_euler.z = math.atan2(-right.x, right.y) + math.radians(E("TURN", "168"))
    q = P.point("ACV_light_him", Vector((HX, HY, 1.9)) - w * 1.6 - right * .9, E("KEY", "110"), .5); q.data.color = (1.0, .70, .34) if HL == "gold" else (1.0, .965, .90); q.data.energy *= E("KEYX", "4.6"); q.location = q.location if HL == "gold" else Vector((HX, HY, E("KZ", "2.3"))) + w * E("KW", "1.0") - right * E("KR", "1.5"); q.visible_camera = False; q.visible_glossy = False; rc = bpy.data.collections.new("LL_him"); [rc.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_him_")]; q.light_linking.receiver_collection = rc
    B.inputs["Coat Weight"].default_value = E("COAT", ".45"); B.inputs["Coat Roughness"].default_value = .16      # a faint reflection under him
if E("HIM", "1") and HL != "gold":      # he is home and free: white cloth with a soft white glow (user, 25 Dec 23:05). The cloth gives off a little light of its own, the ground round him takes it
    for o in f.children:
        for sl_ in o.material_slots:
            Nw, Lw = sl_.material.node_tree.nodes, sl_.material.node_tree.links; bw_ = next(n for n in Nw if n.type == "BSDF_PRINCIPLED"); src_ = bw_.inputs["Base Color"].links[0].from_socket; hs_ = Nw.new("ShaderNodeSeparateColor"); hs_.mode = "HSV"; Lw.new(src_, hs_.inputs[0])
            a_ = Nw.new("ShaderNodeMapRange"); a_.inputs[1].default_value, a_.inputs[2].default_value, a_.inputs[3].default_value, a_.inputs[4].default_value = .16, .30, 1, 0; Lw.new(hs_.outputs[1], a_.inputs[0]); b_ = Nw.new("ShaderNodeMapRange"); b_.inputs[1].default_value, b_.inputs[2].default_value = .22, .50; Lw.new(hs_.outputs[2], b_.inputs[0]); c_ = Nw.new("ShaderNodeMath"); c_.operation = "MULTIPLY"; Lw.new(a_.outputs[0], c_.inputs[0]); Lw.new(b_.outputs[0], c_.inputs[1]); d_ = Nw.new("ShaderNodeMath"); d_.operation = "MULTIPLY"; d_.inputs[1].default_value = E("CLOTHGLOW", ".09"); tc_ = Nw.new("ShaderNodeTexCoord"); sp_ = Nw.new("ShaderNodeSeparateXYZ"); Lw.new(tc_.outputs["Object"], sp_.inputs[0]); hd_ = Nw.new("ShaderNodeMapRange"); hd_.inputs[1].default_value, hd_.inputs[2].default_value = float(lo[1] + .665 * (hi[1] - lo[1])), float(lo[1] + .695 * (hi[1] - lo[1])); Lw.new(sp_.outputs[1], hd_.inputs[0])      # 0 on the body, 1 from the collar on
            nh_ = Nw.new("ShaderNodeMath"); nh_.operation = "SUBTRACT"; nh_.inputs[0].default_value = 1; Lw.new(hd_.outputs[0], nh_.inputs[1]); cb_ = Nw.new("ShaderNodeMath"); cb_.operation = "MULTIPLY"; Lw.new(c_.outputs[0], cb_.inputs[0]); Lw.new(nh_.outputs[0], cb_.inputs[1]); Lw.new(cb_.outputs[0], d_.inputs[0])
            hw_ = Nw.new("ShaderNodeMath"); hw_.operation = "MULTIPLY"; Lw.new(c_.outputs[0], hw_.inputs[0]); Lw.new(hd_.outputs[0], hw_.inputs[1]); hx_ = Nw.new("ShaderNodeMix"); hx_.data_type = "RGBA"; Lw.new(hw_.outputs[0], hx_.inputs[0]); Lw.new(src_, hx_.inputs[6]); hx_.inputs[7].default_value = (.060, .045, .035, 1); Lw.new(hx_.outputs[2], bw_.inputs["Base Color"])      # no white patch on his head
            for k_ in list(bw_.inputs["Emission Strength"].links): Lw.remove(k_)
            Lw.new(d_.outputs[0], bw_.inputs["Emission Strength"]); bw_.inputs["Emission Color"].default_value = (1, .975, .93, 1)
    gl = P.point("ACV_light_glow", Vector((HX, HY, 1.0)), E("POOL", "105"), .9); gl.data.color = (1.0, .97, .92); gl.visible_camera = False; gl.visible_glossy = False; gc = bpy.data.collections.new("LL_ground"); gc.objects.link(bpy.data.objects["ACV_runway"]); gl.light_linking.receiver_collection = gc; nb = bpy.data.collections.new("LL_glow_block"); [nb.objects.link(o) for o in f.children]; gl.light_linking.blocker_collection = nb
    for c_ in nb.collection_objects: c_.light_linking.link_state = "EXCLUDE"
HD.tone(E("HTONE", ".60"))
# the clouds open over him: a wide soft patch of white sun from high behind him, its short shadow falls towards us
sl = bpy.data.lights.new("ACV_light_break", "SPOT"); sl.energy = E("BREAK", "15000"); sl.color = (1.0, .90, .76); sl.spot_size = math.radians(E("CONE", "86")); sl.spot_blend = 1.0; sl.shadow_soft_size = .7; so_ = bpy.data.objects.new("ACV_light_break", sl); C.col().objects.link(so_); w_ = Vector((HX - C0.x, HY - C0.y, 0)).normalized(); so_.location = Vector((HX, HY, 24)) + w_ * 13 + Vector((-w_.y, w_.x, 0)) * 5; so_.rotation_mode = "QUATERNION"; so_.rotation_quaternion = (Vector((HX, HY, 0)) + w_ * 7 - so_.location).to_track_quat("-Z", "Y"); so_.visible_camera = False
if E("HIM", "1"):      # it doesn't bleach his gold: it only lights the ground and throws his shadow
    ex = bpy.data.collections.new("LL_not_him"); [ex.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_him_")]; so_.light_linking.receiver_collection = ex
    for c_ in ex.collection_objects: c_.light_linking.link_state = "EXCLUDE"
bk = bpy.data.collections.new("LL_no_blades"); [bk.objects.link(o) for o in bpy.data.objects if o.name.startswith("HEL_blades")]; so_.light_linking.blocker_collection = bk      # the blades throw no moving blots in this patch of light
for c_ in bk.collection_objects: c_.light_linking.link_state = "EXCLUDE"
# light: "white light" (script), near noon: a white sky, a high sun, short soft shadows, only a little warmth (PC, 25 Dec)
LOW = tuple(c * E("DIM", ".74") for c in (.70, .73, .71)); Q.sky(tuple(c * E("DIM", ".74") for c in (.36, .45, .46)), LOW, E("SKY", ".66"), .40); Q.sun(E("SUN", "1.1"), E("ELEV", "50"), E("AZ", "6"), 3.0, (1.0, .95, .86))
log("recolour", RC.recolour(subjects=[], warm=[], sat=.34, support_dim=.95, keep=["ACV_sun", "PPL_", "HEL_", "ACV_edge", "ACV_glass"])); P.grey_leaves(.2, .95); Q.green(.5); Q.air(list(bpy.data.materials), E("A0", "40"), E("A1", "1000"), .93, LOW, E("SKY", ".66") * .98)
st = bpy.data.collections.new("LL_no_blade_blot"); [st.objects.link(o) for o in bpy.data.objects if o.name.startswith("HEL_blades")]; next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN").light_linking.blocker_collection = st      # from this angle a blade's shadow is a loose blot that drifts over the ground
for c_ in st.collection_objects: c_.light_linking.link_state = "EXCLUDE"
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), E("LENS", "85")); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; cam.data.dof.use_dof = E("FSTOP", "1.6") > 0; cam.data.dof.aperture_fstop = max(.5, E("FSTOP", "1.6")); cam.data.dof.aperture_blades = 0; sc.frame_start, sc.frame_end = 1, FRAMES
for fr in range(1, FRAMES + 3):      # a very slow push over the grass towards the place where he will kneel
    u = (fr - 1) / (FRAMES - 1); ca = C0 + DIR * E("PUSH", "6.2") * u + Vector((0, 0, E("DZ", "-.10") * u)); lx = E("LX", "1.0") + (E("LX1", ".62") - E("LX", "1.0")) * u; la = Vector((HX + lx, HY - lx * .82, E("LZ", ".95") + E("DLZ", "-.10") * u)); cam.data.dof.focus_distance = (Vector((HX, HY, .3)) - ca).length; cam.data.dof.keyframe_insert("focus_distance", frame=fr); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_quaternion", frame=fr)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.frame_set(1); Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", ".1"), log)
