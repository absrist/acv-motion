"""An open jeep with a canvas top, our own low-poly model (ACVIO, 27 Dec 2026), and the lorry of lorries_v1.py, both as 1 mesh each. No words, no numbers, no badge; the type is ours, not a certain make.
  from jeep6 import *      ME = jeep(); LM = lorry(); put(ME, "ACV_jeep_1", x, y, z, rot_z)      origin: on the ground under the front axle, x = forward"""
import os
from wood6 import *
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lorries_v1.py"), encoding="utf8").read(); log = lambda *a: print("[vehicles]", *a, flush=True); rs = random.Random(54)
exec(compile(_src[_src.index("def fuse("):_src.index("# ---------------------------------------------------------------- the ground: they were backed in")], "lorries_v1.py", "exec"))      # fuse, ex, lorry


def put(me, name, x, y, z, rot):
    o = bpy.data.objects.new(name, me); C.col().objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(rot)); return o


def jeep():
    paint = Y.dusty(solid("ACV_jeep_paint", "#6a706a", .36), dust="#7a766a", low=.85, top=.08, z=1.0); trim = Y.dusty(solid("ACV_jeep_trim", "#343a36", .5), dust="#7a766a", low=.85, top=.05, z=1.0); black = solid("ACV_jeep_black", "#0e1211", .8); steel = Y.dusty(solid("ACV_jeep_steel", "#666b66", .45, .4), dust="#77736a", low=.9, top=.25, z=.8); rub = Y.dusty(solid("ACV_jeep_rubber", "#1b1f1d", .86), dust="#58554e", low=.60, top=.15, z=.75)
    glass = solid("ACV_jeep_glass", "#0b1112", .07); lens = solid("ACV_jeep_lamp", "#869290", .10); ring = solid("ACV_jeep_ring", "#8c918d", .28, .8); cv = grain(solid("ACV_jeep_canvas", "#4d5048", .92), 260, .4, .001); seat = solid("ACV_jeep_seat", "#23282a", .6); P_ = []; add = lambda o: (P_.append(o), o)[1]; b = lambda n, c, s, m_, r=.012: add(C.box("ACV_je_" + n, c, s, m_, rnd=r))
    yy = lambda o, x, y, z, out: (bpy.context.view_layer.update(), setattr(o, "matrix_world", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90 * out), 4, "X") @ o.matrix_world)); xx = lambda o, x, y, z, s=1: (bpy.context.view_layer.update(), setattr(o, "matrix_world", Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90 * s), 4, "Y") @ o.matrix_world)); R = .375

    def wheel(place):
        t = add(K.lathe("ACV_je_tyre", [(.185, -.08), (.24, -.098), (.33, -.100), (.362, -.082), (.374, -.05), (.374, .05), (.362, .082), (.33, .100), (.24, .098), (.185, .08)], rub, 48)); V, F_ = [], []
        for i in range(30):
            a = 2 * math.pi * i / 30; s = 1 if i % 2 else -1
            for r_ in (.366, .388):
                for da in (-.055, .055):
                    for z in (s * .010, s * .092): V.append((math.cos(a + da) * (r_ - (.016 if abs(z) > .07 else 0)), math.sin(a + da) * (r_ - (.016 if abs(z) > .07 else 0)), z))
            k = 8 * i; F_ += [(k, k + 1, k + 3, k + 2), (k + 4, k + 6, k + 7, k + 5), (k, k + 4, k + 5, k + 1), (k + 2, k + 3, k + 7, k + 6), (k, k + 2, k + 6, k + 4), (k + 1, k + 5, k + 7, k + 3)]
        lug = add(K.mesh("ACV_je_lug", V, F_, rub, smooth=False)); rim = add(K.lathe("ACV_je_rim", [(0, .085), (.035, .085), (.045, .045), (.09, .030), (.135, .045), (.165, .055), (.178, .090), (.205, .098)], steel, 40)); [place(o) for o in (t, lug, rim)]
    for s in (-1, 1): wheel(lambda o, s=s: yy(o, 0, s * .67, R, s)); wheel(lambda o, s=s: yy(o, -2.30, s * .67, R, s))
    wheel(lambda o: xx(o, -3.26, .20, .98, -1))      # the spare wheel on its back
    for s in (-1, 1): b("rail", (-1.25, s * .34, .46), (3.75, .07, .12), trim); b("spring", (0, s * .46, .36), (.95, .06, .05), black, .004); b("spring", (-2.30, s * .46, .36), (1.05, .06, .05), black, .004)
    C_ = lambda n, p0, p1, r: add(C.cyl("ACV_je_" + n, p0, p1, r, black, seg=12)); C_("axle", (0, -.62, R), (0, .62, R), .045); C_("axle", (-2.30, -.62, R), (-2.30, .62, R), .045); C_("shaft", (-.3, .08, .44), (-2.2, .0, .40), .03)
    # the front: 1 flat steel panel with 7 slots, 2 round lamps in it, a straight bumper
    b("face", (.435, 0, .775), (.045, 1.13, .52), paint, .016); [b("slot", (.459, -.21 + .07 * i, .80), (.012, .030, .34), black, .008) for i in range(7)]; b("bumper", (.70, 0, .505), (.075, 1.48, .135), trim, .014); b("plate", (.742, .0, .505), (.008, .40, .095), black, .003); [b("horn", (.58, s * .34, .49), (.22, .06, .09), trim) for s in (-1, 1)]
    for s in (-1, 1):
        rg = add(K.lathe("ACV_je_lring", [(.088, 0), (.104, .004), (.106, .018), (.094, .026), (.086, .020)], ring, 40)); gl = add(K.lathe("ACV_je_lens", [(0, .046), (.03, .043), (.06, .034), (.088, .018)], lens, 40)); [xx(o, .452, s * .405, .83) for o in (rg, gl)]; sl = add(K.lathe("ACV_je_side", [(0, .030), (.02, .026), (.032, .012), (.034, 0), (.034, -.03)], lens, 20)); xx(sl, .458, s * .405, .625)
        K_ = [(.655, .56), (.672, .70), (.655, .815), (.585, .852), (-.42, .868), (-.62, .80), (-.80, .56), (-.88, .47)]; V = [(x, s * y, z) for y in (.50, .80) for x, z in K_]; n = len(K_); w = add(K.mesh("ACV_je_wing", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], paint)); so = w.modifiers.new("t", "SOLIDIFY"); so.thickness = .018; so.offset = 0; FB.bevel(w, .008, 2); add(K.tube("ACV_je_lip", [(x, s * .80, z) for x, z in K_], .012, paint, 3))
        b("apron", (-.22, s * .545, .72), (1.28, .02, .42), trim, .004); [b("vent", (-.35 + .075 * i, s * .566, .945), (.018, .012, .13), black, .003) for i in range(6)]; b("latch", (.27, s * .572, .985), (.07, .018, .045), steel, .004)
    add(ex("ACV_je_bonnet", [(.455, .84), (.458, 1.012), (.420, 1.040), (.10, 1.062), (-.93, 1.105), (-.93, .84)], -.565, .565, paint, .032)); b("cowl", (-.985, 0, .87), (.13, 1.40, .50), paint, .02); [b("rib", (-.20, y, 1.078), (.86, .030, .014), paint, .005) for y in (-.20, .20)]
    # the tub: low doors cut out, 2 flat rear wings, a back flap
    b("floor", (-2.0, 0, .505), (2.10, 1.42, .04), trim, .006); b("back", (-3.045, 0, .775), (.03, 1.42, .52), paint, .010)
    for s in (-1, 1):
        b("sill", (-1.42, s * .725, .57), (.80, .035, .17), paint, .010); b("side", (-2.44, s * .725, .80), (1.24, .035, .44), paint, .012); b("curve", (-1.86, s * .725, .70), (.10, .035, .30), paint, .012); K2 = [(-1.80, .60), (-1.90, .80), (-2.02, .885), (-2.60, .885), (-2.74, .80), (-2.84, .58)]; V = [(x, s * y, z) for y in (.72, .82) for x, z in K2]; n = len(K2); w = add(K.mesh("ACV_je_rwing", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], paint)); so = w.modifiers.new("t", "SOLIDIFY"); so.thickness = .016; so.offset = 0
        ar = add(K.lathe("ACV_je_arch", [(0, .004), (.43, .004), (.43, 0)], black, 40)); yy(ar, -2.30, s * .742, .43, s); b("step", (-1.42, s * .80, .40), (.42, .16, .022), trim, .005); [b("stay", (x, s * .77, .49), (.025, .02, .18), trim, .004) for x in (-1.28, -1.56)]; b("rlamp", (-3.066, s * .60, .72), (.020, .07, .12), solid("ACV_jeep_rear", "#4c3a36", .2), .008)
        b("seat", (-1.55, s * .36, .72), (.46, .48, .12), seat, .035); b("seatb", (-1.82, s * .36, 1.00), (.11, .48, .50), seat, .04); b("bench", (-2.55, s * .52, .80), (.95, .30, .10), seat, .03)
        add(K.tube("ACV_je_arm", [(-.93, s * .70, 1.12), (-.86, s * .84, 1.20), (-.86, s * .88, 1.32)], .008, black, 3)); mr = add(K.lathe("ACV_je_mirror", [(0, .02), (.062, .016), (.066, 0), (.05, -.012), (0, -.018)], black, 28)); xx(mr, -.865, s * .885, 1.36, -1)
    dash = b("dash", (-1.08, 0, 1.02), (.10, 1.32, .15), trim, .02); sw = add(K.tube("ACV_je_wheel", [(.185 * math.cos(a), .185 * math.sin(a), 0) for a in np.linspace(0, 6.283, 33)[:-1]], .013, black, 3, True)); [setattr(o, "matrix_world", Matrix.Translation((-1.28, -.36, 1.10)) @ Matrix.Rotation(math.radians(-62), 4, "Y")) for o in (sw,)]; C_("column", (-1.27, -.36, 1.10), (-1.05, -.36, .88), .016); [C_("spoke", (-1.28 + .185 * math.cos(a) * math.cos(math.radians(62)) * -1, -.36 + .185 * math.sin(a), 1.10 + .185 * math.cos(a) * math.sin(math.radians(62))), (-1.28, -.36, 1.10), .008) for a in (.5, 2.6, 4.7)]
    # windscreen: a steel frame with 2 panes, and the canvas top over 3 hoops
    lean = lambda z: -1.03 - (z - 1.10) * .13
    for z in (1.125, 1.615): b("wsr", (lean(z), 0, z), (.036, 1.38, .036), paint, .008)
    for y in (-.672, 0, .672): add(ex("ACV_je_wsp", [(lean(1.11) + .018, 1.11), (lean(1.63) + .018, 1.63), (lean(1.63) - .018, 1.63), (lean(1.11) - .018, 1.11)], y - .018, y + .018, paint, .006))
    for y0, y1 in ((-.654, -.018), (.018, .654)): add(K.mesh("ACV_je_pane", [(lean(1.14), y0, 1.14), (lean(1.14), y1, 1.14), (lean(1.60), y1, 1.60), (lean(1.60), y0, 1.60)], [(0, 1, 2, 3)], glass, smooth=False)); ym = (y0 + y1) / 2; add(K.tube("ACV_je_wiper", [(lean(1.60) + .02, ym, 1.60), (lean(1.32) + .012, ym + .17, 1.32)], .005, black, 2))
    XS = np.linspace(-1.06, -3.06, 41); YS_ = np.linspace(-1, 1, 25); V = []
    for i, x in enumerate(XS):
        u = i / 40; hoop = math.sin(math.pi * ((u * 3) % 1)) ** 2
        for v in YS_: yv = .715 * (abs(v) ** .85) * (1 if v > 0 else -1); V.append((x, yv, 1.655 + .055 * (1 - abs(v) ** 2.6) - .022 * hoop * (1 - v * v) - .055 * max(0, abs(v) - .86) / .14))
    nv = 25; top = add(K.mesh("ACV_je_top", V, [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(40) for j in range(nv - 1)], cv)); top.modifiers.new("t", "SOLIDIFY").thickness = .012
    def sheet_(n, f, nu, nw, m_): V = [f(i / nu, j / nw) for j in range(nw + 1) for i in range(nu + 1)]; o = add(K.mesh("ACV_je_" + n, V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nw) for i in range(nu)], m_)); o.modifiers.new("t", "SOLIDIFY").thickness = .010; return o
    for s in (-1, 1): sheet_("curtain", lambda u, v, s=s: (-1.88 - 1.18 * u, s * (.722 + .010 * math.sin(u * 17 + s) * (1 - abs(2 * v - 1)) + .006 * math.sin(v * 9)), 1.02 + .60 * v), 30, 14, cv); b("sidewin", (-2.42, s * .733, 1.36), (.52, .010, .26), glass, .004); add(K.tube("ACV_je_hoop", [(-1.88, s * .70, 1.0), (-1.88, s * .70, 1.63)], .012, black, 2))
    sheet_("backcloth", lambda u, v: (-3.062 - .010 * math.sin(u * 14) * (1 - abs(2 * v - 1)), -.715 + 1.43 * u, 1.02 + .62 * v), 30, 14, cv); b("backwin", (-3.076, -.28, 1.38), (.010, .46, .24), glass, .004); b("jerry", (-3.13, -.42, .80), (.14, .34, .42), trim, .03)
    log("jeep parts", len(P_)); return fuse(P_, "ACV_jeep")
