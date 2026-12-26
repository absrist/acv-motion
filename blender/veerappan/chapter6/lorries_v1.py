"""5 lorries at the edge of the forest (PC, 27 Dec 2026): VI S54 and IX. "Delhi's answer comes the next day. Unless both states ask, we can't step in." First grey light, mist, lamps off, nobody.
The camera goes along the row, close to the bumpers. They stand backed in, ready to leave. No words, no numbers, no badge on them; the type is ours (a bonnet lorry of the 70s to 90s), not a certain make.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python lorries_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "264"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[lorries]", *a, flush=True); random.seed(54); P.R.seed(54); C.reset(); M = P.materials(); rs = random.Random(54); STEP, N_ = 3.4, 5; YS = [STEP * i for i in range(N_)]


def fuse(parts, name):
    """many parts, 1 mesh, with their bevels and materials"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in parts:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); ix = []
        for m_ in me.materials:
            if m_ not in mats: mats.append(m_)
            ix.append(mats.index(m_))
        mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); me.polygons.foreach_set("material_index", np.array(ix, np.int32)[np.clip(mi, 0, len(ix) - 1)]); bm.from_mesh(me); bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free(); [out.materials.append(m_) for m_ in mats]
    for o in parts: bpy.data.objects.remove(o, do_unlink=True)
    return out


def ex(name, prof, y0, y1, mat, bevel=.02):
    """an (x, z) outline pulled along y"""
    n = len(prof); v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]; return K.mesh(name, v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, bevel=bevel, seg=3)


def lorry():
    paint = Y.dusty(solid("ACV_lorry_paint", "#565c54", .34), dust="#7a766a", low=.95, top=.10, z=1.45); trim = Y.dusty(solid("ACV_lorry_trim", "#3b403b", .5), dust="#7a766a", low=.9, top=.05, z=1.3); black = solid("ACV_lorry_black", "#101413", .75); steel = Y.dusty(solid("ACV_lorry_steel", "#5d625e", .5, .3), dust="#77736a", low=1.0, top=.3, z=1.1); rub = Y.dusty(solid("ACV_lorry_rubber", "#1d201f", .85), dust="#58554e", low=.60, top=.20, z=1.05)
    glass = solid("ACV_lorry_glass", "#0c1213", .07); lens = solid("ACV_lorry_lamp", "#7f8a88", .10); ring = solid("ACV_lorry_ring", "#8c918d", .28, .8); cv = grain(solid("ACV_lorry_canvas", "#65665a", .92), 240, .45, .0012); wood = Y.grain_wood("ACV_lorry_planks", "#3f3d36", "#6b685d", "x", rough=(.7, .95)); P_ = []; add = lambda o: (P_.append(o), o)[1]; b = lambda n, c, s, m_, r=.015: add(C.box("ACV_lo_" + n, c, s, m_, rnd=r))
    yy = lambda o, x, y, z, out: (bpy.context.view_layer.update(), setattr(o, "matrix_world", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90 * out), 4, "X") @ o.matrix_world)); xx = lambda o, x, y, z: (bpy.context.view_layer.update(), setattr(o, "matrix_world", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ o.matrix_world))
    def wheel(x, y, out, front=True):
        t = add(K.lathe("ACV_lo_tyre", [(.20, -.10), (.27, -.125), (.42, -.135), (.468, -.115), (.488, -.07), (.488, .07), (.468, .115), (.42, .135), (.27, .125), (.20, .10)], rub, 64)); V, F_ = [], []
        for i in range(34):
            a = 2 * math.pi * i / 34; s = 1 if i % 2 else -1
            for r_ in (.478, .505):
                for da in (-.055, .055):
                    for z in (s * .012, s * .128): V.append((math.cos(a + da) * (r_ - (.022 if abs(z) > .1 else 0)), math.sin(a + da) * (r_ - (.022 if abs(z) > .1 else 0)), z))
            k = 8 * i; F_ += [(k, k + 1, k + 3, k + 2), (k + 4, k + 6, k + 7, k + 5), (k, k + 4, k + 5, k + 1), (k + 2, k + 3, k + 7, k + 6), (k, k + 2, k + 6, k + 4), (k + 1, k + 5, k + 7, k + 3)]
        lug = add(K.mesh("ACV_lo_lug", V, F_, rub, smooth=False)); rim = add(K.lathe("ACV_lo_rim", [(0, .075), (.06, .075), (.075, .05), (.12, .035), (.18, .050), (.215, .065), (.235, .115), (.268, .124)] if front else [(0, .02), (.10, .02), (.14, -.05), (.20, -.06), (.235, .10), (.268, .124)], steel, 48))
        for o in (t, lug, rim): yy(o, x, y, .49, out)
        for i in range(8): a = 2 * math.pi * i / 8; add(C.cyl("ACV_lo_bolt", (x + .115 * math.cos(a), y + out * .03, .49 + .115 * math.sin(a)), (x + .115 * math.cos(a), y + out * .062, .49 + .115 * math.sin(a)), .012, steel, seg=8))
    for s in (-1, 1): wheel(0, s * .93, s); wheel(-3.95, s * 1.0, s, False); wheel(-3.95, s * .70, s, False)
    # bumper, tow hooks, plate without a number
    b("bumper", (1.04, 0, .74), (.10, 2.26, .25), trim, .025); b("plate", (1.096, 0, .74), (.010, .46, .125), black, .004)
    for s in (-1, 1): b("hook", (1.12, s * .62, .74), (.09, .05, .10), black, .012); add(K.tube("ACV_lo_eye", [(1.16 + .045 * math.cos(a), s * .62, .74 + .045 * math.sin(a)) for a in np.linspace(0, 6.283, 17)[:-1]], .012, black, 3, True)); b("horn", (.86, s * .42, .76), (.36, .07, .12), trim)
    # bonnet, radiator, wings, lamps
    add(ex("ACV_lo_bonnet", [(.88, .88), (.90, 1.47), (.83, 1.555), (.60, 1.60), (-.60, 1.74), (-.60, .88)], -.57, .57, paint, .045)); b("grid", (.905, 0, 1.20), (.02, .96, .52), black, .004); b("shell_t", (.935, 0, 1.485), (.07, 1.06, .075), paint, .02); b("shell_b", (.935, 0, .915), (.07, 1.06, .075), paint, .02)
    for s in (-1, 1): b("shell_s", (.935, s * .495, 1.20), (.07, .075, .60), paint, .02); b("latch", (.12, s * .578, 1.40), (.10, .016, .035), steel, .004); b("vent", (.05, s * .574, 1.20), (.62, .010, .22), black, .003); [b("louvre", (-.20 + .085 * i, s * .582, 1.20), (.022, .012, .21), paint, .004) for i in range(7)]
    for i in range(13): b("bar", (.945, -.42 + .07 * i, 1.20), (.028, .020, .52), trim, .006)
    add(K.lathe("ACV_lo_cap", [(0, .05), (.03, .045), (.038, .02), (.038, 0)], steel, 20)); P_[-1].location = (.70, 0, 1.585)
    for s in (-1, 1):
        pr = [(.90, .72), (.955, .92), (.955, 1.04), (.90, 1.125), (.78, 1.165), (-.30, 1.165), (-.50, 1.09), (-.64, .90), (-.70, .66)]; V = [(x, s * y, z) for y in (.56, 1.15) for x, z in pr]; n = len(pr); w = add(K.mesh("ACV_lo_wing", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], paint)); so = w.modifiers.new("t", "SOLIDIFY"); so.thickness = .028; so.offset = 0; FB.bevel(w, .012, 2)
        lp = add(K.tube("ACV_lo_lip", [(x, s * 1.15, z) for x, z in pr], .016, paint, 3)); bowl = add(K.lathe("ACV_lo_bowl", [(0, -.17), (.055, -.16), (.095, -.10), (.112, -.02), (.112, .02)], paint, 40)); rg = add(K.lathe("ACV_lo_ring", [(.112, .015), (.120, .022), (.120, .034), (.108, .040), (.100, .034)], ring, 48)); gl = add(K.lathe("ACV_lo_lens", [(0, .058), (.035, .055), (.070, .046), (.100, .030)], lens, 48))
        for o in (bowl, rg, gl): xx(o, .93, s * .80, 1.335)
        add(C.cyl("ACV_lo_stem", (.86, s * .80, 1.16), (.86, s * .80, 1.25), .022, trim, seg=12)); add(K.tube("ACV_lo_guard", [(1.0, s * .80 + .118 * math.cos(a), 1.335 + .118 * math.sin(a)) for a in np.linspace(0, 6.283, 33)[:-1]], .0045, black, 2, True)); [add(K.tube("ACV_lo_guard", [(.985, s * .80 + q, 1.335 - h), (1.012, s * .80 + q, 1.335), (.985, s * .80 + q, 1.335 + h)], .0040, black, 2)) for q, h in ((-.05, .105), (0, .118), (.05, .105))]
        sl = add(K.lathe("ACV_lo_side", [(0, .035), (.018, .032), (.030, .018), (.034, 0), (.034, -.05), (.02, -.07), (0, -.07)], lens, 24)); xx(sl, .84, s * 1.05, 1.215); add(C.cyl("ACV_lo_sidestem", (.81, s * 1.05, 1.16), (.81, s * 1.05, 1.19), .012, trim, seg=10))
        # mirror, door, step
        add(K.tube("ACV_lo_arm", [(-.62, s * 1.05, 1.80), (-.52, s * 1.24, 1.82), (-.50, s * 1.33, 1.90), (-.50, s * 1.33, 2.10)], .010, black, 3)); b("mirror", (-.50, s * 1.335, 1.99), (.022, .17, .27), black, .02); b("door", (-1.20, s * 1.076, 1.30), (.92, .010, .80), paint, .006); b("handle", (-1.55, s * 1.092, 1.56), (.12, .022, .022), steel, .006); b("sidewin", (-1.22, s * 1.050, 2.09), (.80, .012, .56), glass, .003); b("step", (-1.15, s * 1.04, .56), (.56, .24, .035), trim, .008); [b("strap", (x, s * .97, .73), (.035, .02, .36), trim, .004) for x in (-.93, -1.37)]
        b("rail", (-2.55, s * .42, .73), (6.3, .08, .20), trim, .01); b("rearflap", (-4.62, s * .85, .62), (.015, .56, .55), rub, .004)
    # cab
    add(ex("ACV_lo_cab", [(-.58, .84), (-.58, 1.74), (-1.80, 1.74), (-1.80, .84)], -1.07, 1.07, paint, .035)); pil = [(-.585, 1.72), (-.665, 1.72), (-.805, 2.46), (-.725, 2.46)]
    for y0, y1 in ((-1.07, -.985), (.985, 1.07), (-.028, .028)): add(ex("ACV_lo_pillar", pil, y0, y1, paint, .008))
    add(ex("ACV_lo_sill", [(-.572, 1.715), (-.67, 1.715), (-.685, 1.80), (-.588, 1.80)], -1.07, 1.07, paint, .01)); add(ex("ACV_lo_head", [(-.695, 2.36), (-.80, 2.36), (-.81, 2.46), (-.715, 2.46)], -1.07, 1.07, paint, .01)); gx = lambda z: -.622 - (z - 1.74) * .189
    for y0, y1 in ((-.99, -.024), (.024, .99)): add(K.mesh("ACV_lo_screen", [(gx(1.79), y0, 1.79), (gx(1.79), y1, 1.79), (gx(2.38), y1, 2.38), (gx(2.38), y0, 2.38)], [(0, 1, 2, 3)], glass, smooth=False)); ym = (y0 + y1) / 2; add(K.tube("ACV_lo_wiper", [(gx(2.36) + .03, ym - .10, 2.36), (gx(2.02) + .022, ym + .16, 2.02)], .006, black, 2)); add(K.tube("ACV_lo_blade", [(gx(2.18) + .012, ym + .02, 2.18), (gx(1.88) + .012, ym + .26, 1.88)], .008, black, 2))
    add(ex("ACV_lo_roof", [(-.50, 2.445), (-.485, 2.47), (-.78, 2.535), (-1.82, 2.535), (-1.82, 2.445)], -1.10, 1.10, paint, .02)); b("cabback", (-1.78, 0, 2.09), (.05, 2.10, .74), paint, .01); [b("rearpillar", (-1.72, s * 1.03, 2.09), (.12, .08, .74), paint, .01) for s in (-1, 1)]
    # the back: planks, uprights, the canvas over its hoops
    b("bed", (-3.60, 0, 1.00), (3.42, 2.26, .10), wood, .008); b("headboard", (-1.91, 0, 1.36), (.05, 2.26, .72), wood, .008)
    for s in (-1, 1):
        for i, z in enumerate((1.14, 1.31, 1.48)): b("plank", (-3.60, s * 1.13, z), (3.42, .035, .155), wood, .008)
        for i in range(6): b("upright", (-1.98 - .65 * i, s * 1.158, 1.28), (.07, .03, .66), trim, .006)
    prof = [(-1.155, 1.46), (-1.158, 1.75), (-1.155, 2.05)] + [(-1.15 * abs(math.cos(t)) ** .52 * (1 if math.cos(t) > 0 else -1), 2.22 + .74 * abs(math.sin(t)) ** .80) for t in np.linspace(.06, math.pi - .06, 33)] + [(1.155, 2.05), (1.158, 1.75), (1.155, 1.46)]; nu, nv = 71, len(prof); V = []; rn = np.random.default_rng(4); wob = Q.fbm(np.repeat(np.linspace(0, 3.4, nu), nv).reshape(nu, nv), np.tile(np.linspace(0, 4.6, nv), (nu, 1)), .55, 3, 12)
    for i in range(nu):
        u = i / (nu - 1); x = -1.86 - 3.44 * u; fr = (u * 5) % 1; sg = math.sin(math.pi * fr) ** 2
        for j, (y, z) in enumerate(prof): hem = max(0.0, 1 - (z - 1.46) / .5); k = 1 - .040 * sg * (1 - .5 * hem); V.append((x, y * k + .018 * wob[i, j] * (1 if y > 0 else -1), 1.46 + (z - 1.46) * (1 - .030 * sg) + .020 * wob[i, j] - .035 * hem * (1 - sg)))
    F_ = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)] + [tuple(range(nv - 1, -1, -1))]; cn = add(K.mesh("ACV_lo_canvas", V, F_, cv)); C.uv_metres(cn)
    for s in (-1, 1): pts = []; [pts.extend([(-1.95 - .11 * i, s * 1.180, 1.545), (-2.005 - .11 * i, s * 1.180, 1.40)]) for i in range(30)]; add(K.tube("ACV_lo_lace", pts, .0055, solid("ACV_lorry_rope", "#8b8672", .9), 2))
    log("parts", len(P_)); return fuse(P_, "ACV_lorry")


# ---------------------------------------------------------------- the ground: they were backed in, their tracks lie in front of them, water in the ruts
def rut(X, Y_):
    z = np.zeros_like(X)
    for i, y0 in enumerate(YS):
        for s in (-1, 1): d = np.abs(Y_ - y0 - s * .93 - .05 * np.sin(X * .7 + i) - (.012 + .004 * i) * np.clip(X - 1, 0, 40) ** 1.5); z = z - .030 * (1 - SS((d - .07) / .13)) * (.55 + .9 * Q.fbm(X, Y_, 1.7, 2, 40 + i)) + .010 * np.exp(-((d - .25) / .07) ** 2)
    return z * SS((X + 7) / 4) * (.55 + .45 * SS((X - .5) / 1.5))
H = lambda X, Y_: rut(X, Y_) + .035 * Q.fbm(X, Y_, 2.6, 3, 5) + .014 * Q.fbm(X, Y_, .45, 3, 9) + .7 * Q.fbm(X, Y_, 17, 2, 6) * SS((-X - 9) / 9) + .30 * SS((-X - 7) / 6); WL = -.036
mud = Q.photo_grey("ACV_lorry_ground", "gravelly_sand", "#45413a", "#827b6c", (.50, .90), .5, nstr=.9); pud = [(3.4, 1.0, .9, .22, .045), (2.6, 4.4, 1.2, .20, .05), (4.6, 5.8, 1.0, .35, .05), (3.0, 9.2, 1.3, .25, .05), (5.4, 2.6, .8, .5, .045), (3.8, 11.2, .9, .3, .05), (2.2, 14.6, 1.2, .3, .05), (6.4, 8.0, 1.4, .5, .05)]; g_, FN, Hp = puddle_land("ACV_lorry_ground", -7, 15, -9, 27, (560, 900), H, pud, mud, WL)
_, FL = C.terrain("ACV_forest_floor", -90, 60, -60, 100, (500, 520), lambda X, Y_: H(X, Y_) - .05 - .10 * SS((X + 5) / 3) * SS((13 - X) / 3) * SS((Y_ + 7) / 3) * SS((25 - Y_) / 3), leaf_floor(dark="#33342c", light="#625e4e")); wat = bpy.data.materials.new("ACV_puddle_water"); wat.use_nodes = True; B = wat.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.010, .014, .013, 1); B.inputs["Roughness"].default_value = .03; B.inputs["IOR"].default_value = 1.33; C.plane("ACV_puddle_water", -6.5, 14.5, -8.5, 26.5, WL, wat); gf = gz_of(FL); log("land")
ME = lorry(); LO = []
for i, y in enumerate(YS): o = bpy.data.objects.new(f"ACV_lorry_{i}", ME); C.col().objects.link(o); o.location = (rs.uniform(-.10, .10), y + rs.uniform(-.05, .05), -.045); o.rotation_euler = (math.radians(rs.uniform(-.35, .35)), 0, math.radians(rs.uniform(-1.1, 1.1))); LO.append(o)
# ---------------------------------------------------------------- the forest behind them and at the end of the row
TP, LF = woods(.56); RG = [(-8.4, -3.0, 0, 11), (-9.6, 1.6, 1, 11.5), (-8.2, 5.4, 2, 11), (-9.4, 8.8, 0, 12), (-8.4, 12.6, 1, 11), (-9.0, 16.8, 2, 12), (-5.0, 19.6, 0, 11.5), (.6, 22.4, 1, 12), (-3.6, 25.4, 2, 12), (5.6, 27.4, 0, 12), (-12.6, 3.4, 2, 12), (-13.4, 10.4, 0, 12), (-12.8, 14.8, 1, 12), (-10.0, 21.6, 0, 12), (10.6, 30.8, 1, 12.5)]; T.plant("ACV_wood_ring", LF, RG, gf, .15, .09, seed=8); T.plant("ACV_wood_bush", LF, [(x, y, 5, h) for x, y, h in ((-7.4, -.8, 1.5), (-7.6, 3.4, 1.3), (-7.2, 7.2, 1.6), (-7.5, 10.9, 1.4), (-6.8, 14.9, 1.7), (-3.0, 18.4, 1.5), (-1.4, 21.4, 1.8), (3.2, 24.2, 1.6), (7.6, 26.6, 1.7))], gf, .18, .05, .85, seed=3, feet=False)
far_woods(TP, gf, 620, (-75, 45, -20, 95), lambda x, y: (x < -14 and y > -14) or y > 32); GP = tuft_protos(("#5f6349", "#7c7858"), 1, (.10, .34)); xy = [(-5.6 - abs(rs.gauss(0, 3.4)), rs.uniform(-9, 26)) for _ in range(9000)] + [(rs.uniform(-6, 14), 20.5 + abs(rs.gauss(0, 3.2))) for _ in range(5200)]; tufts("ACV_grass", GP, xy, gf, 12, (.5, 1.2))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_", "ACV_foot_ACV_wood")): o.visible_shadow = False
# ---------------------------------------------------------------- light and camera
m = mood("dawn", low=(.235, .300, .302), top=(.115, .158, .166), sky=E("SKY", ".95"), sun=E("SUN", "3.0"), el=34, az=58, ang=26, a0=E("A0", "4.5"), a1=E("A1", "36"), am=.95, mist=.97, exp=E("EXP", ".90")); A = math.radians(E("ANG", "33")); X0 = E("X0", "3.95"); Y0, Y1 = E("Y0", "-2.6"), E("Y1", "3.2"); ks = []
for t in np.linspace(0, 1, 9): y = Y0 + (Y1 - Y0) * t; ks.append((t, (X0, y, 1.06 + .05 * t), (X0 - 8 * math.sin(A), y + 8 * math.cos(A), 1.18), (1.0, y + 3.9, 1.2)))
fly(ks, 30, 5.6, r=.16); m["late"] = lambda m: log("dim", dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .5)); done(m, [], [], ["ACV_puddle"], ARGS, log, sat=.10, leaves=(.2, .9))
