"""A Dauphin-type helicopter (AS365 N3), low-poly with painted panels, built from measurements (PC, 25 Dec 2026). Ours.
Why this type: Rediff, 15-16 Nov 2000, wrote that Karnataka sent its own helicopter; Business Standard, 21 Aug 1998, that Karnataka had signed that year for a Dauphin. No source names the type of that day: our reading. No lettering, no registration, no state emblem.
Size: 11.9 m rotor, about 11.8 m body. Local axes: +X = nose, +Y = its left side, Z up, origin on the ground under the rotor mast.
    import heli_dauphin as HD; root, rotor = HD.build(door="L")     # the rotor turns clockwise seen from above: rotor.rotation_euler.z goes down
    blender -b --factory-startup -y --python heli_dauphin.py -- <out.blend>
First, once, with a Python that has PIL (Blender's has not): python heli_dauphin.py paint     (writes tex_heli/)"""
import math, os, sys
import numpy as np
try: import bpy, bmesh; from mathutils import Vector
except ModuleNotFoundError: bpy = None
K = 52.5; SX = lambda s: (589 - s) / K; SZ = lambda s: (637 - s) / K      # the measuring grid: 52.5 units a metre, mast at 589, ground at 637
U0, U1, V0, V1, PX = 356, 1000, 430, 640, 8
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_heli")
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))

GLASS = {"R": [[(420, 566), (428, 550), (446, 524), (462, 526), (471, 535), (453.5, 569.5), (440, 567.5), (425, 562.5)], [(463, 510), (497, 510), (497, 528.5), (463, 529.5)]],      # windscreen, roof windows
         "G": [[(405.5, 574), (425, 565.8), (438, 571), (451, 573.5), (440.5, 592.5), (405.5, 593)]],                                                                      # lower front windows
         "B": [[(475, 535), (491, 535), (481, 569.5), (458, 569.5)], [(456, 575), (467, 574.5), (478, 578), (473, 592.5), (446, 592)],                                     # quarter windows
               [(499, 537.5), (547, 537.5), (541, 569), (488.5, 569)], [(559, 536.5), (594.5, 536.5), (590, 566.5), (554.5, 566.5)]]}                                       # cabin windows
DOOR1 = [(494, 533), (553, 533), (539, 597), (476, 597)]; DOOR2 = [(557.5, 533), (612, 533), (610.5, 597), (543.5, 597)]
STRIPE_T = [(405, 590), (440, 596), (520, 599.5), (600, 597), (660, 588), (730, 570), (800, 555), (880, 547)]; STRIPE_B = [(405, 594), (440, 601.5), (520, 607), (600, 605.5), (660, 596), (730, 577), (800, 561), (880, 551)]


def _paint(side_open):
    """the side view painted by us: colour (white skin, seams, stripe, belly, windows, open door) and a glass mask"""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = (U1 - U0) * PX, (V1 - V0) * PX; q = lambda pts: [((x - U0) * PX, (y - V0) * PX) for x, y in pts]
    rnd = lambda im, r: im.filter(ImageFilter.GaussianBlur(r)).point(lambda v: max(0, min(255, int((v - 128) * 6 + 128))))
    masks = []
    for ch in "RGB":
        m = Image.new("L", (W, H)); d = ImageDraw.Draw(m)
        for i, p in enumerate(GLASS[ch]):
            if not (ch == "B" and i == 3 and side_open): d.polygon(q(p), 255)
        masks.append(rnd(m, 9))      # soft corners
    col = Image.new("RGB", (W, H), (205, 208, 204)); d = ImageDraw.Draw(col)
    belly = [(U0, 700), (U0, 606)] + STRIPE_B[:]; d.polygon(q([(U0, 606), (405, 603)] + [(x, y + 5) for x, y in STRIPE_B[1:5]] + [(700, 596), (760, 640), (U0, 640)]), (120, 126, 123))
    def curve(p): xs = np.linspace(p[0][0], p[-1][0], 200); return list(zip(xs, _pchip([a for a, _ in p], [b for _, b in p], xs)))
    d.polygon(q(curve(STRIPE_T) + curve(STRIPE_B)[::-1]), (47, 60, 62)); d.line(q(curve([(x, y + 2.4) for x, y in STRIPE_B])), fill=(47, 60, 62), width=7)
    ln = lambda p, w=5, c=(96, 100, 98), close=False: d.line(q(p + p[:1] if close else p), fill=c, width=w, joint="curve")
    ln([(400, 566), (400, 608)], 6); ln([(405, 566), (406, 610)], 5); ln(DOOR1, 7, close=True); ln(DOOR2, 7, close=True)
    for p in ([(600, 494), (598.5, 512), (600, 531)], [(613.5, 474), (613, 494)], [(561, 484), (600, 478), (640, 479), (694, 502)], [(557, 497), (600, 494), (660, 500), (727, 516)], [(488, 599), (488, 616)], [(522, 599), (522, 616)], [(554, 599), (554, 616)], [(726, 540), (725, 604)], [(660, 540), (660, 610)], [(761, 530), (761, 598)], [(840, 543), (840, 587)], [(612, 531), (640, 533), (700, 540), (761, 542), (860, 549)]): ln(p, 5)
    for p in GLASS["R"] + GLASS["G"] + GLASS["B"]: ln(p, 13, (58, 62, 62), True)      # rubber round the glass
    for x, y in ((622, 524), (660, 528), (680, 530)): d.rectangle(q([(x, y), (x + 3, y + 7)])[0] + q([(x, y), (x + 3, y + 7)])[1], fill=(70, 74, 74))
    d.rounded_rectangle((*q([(551, 497)])[0], *q([(573, 517)])[0]), 40, fill=(178, 182, 179), outline=(84, 88, 88), width=8)
    for a, b, y in ((533, 541, 572.8), (582, 591, 570.3)): d.rounded_rectangle((*q([(a, y - 1.2)])[0], *q([(b, y + 1.2)])[0]), 8, fill=(52, 56, 56))
    for x in range(790, 812, 3): d.ellipse((*q([(x, 567)])[0], *q([(x + 1, 568)])[0]), fill=(110, 114, 112))
    if side_open:      # the open cabin: dark, with the edge of a seat and the grey far wall
        d.polygon(q([(557.5, 534), (611, 534), (609.5, 596), (544.5, 596)]), (13, 15, 15)); d.rounded_rectangle((*q([(574, 556)])[0], *q([(585, 590)])[0]), 30, fill=(52, 54, 51)); d.rounded_rectangle((*q([(565, 578)])[0], *q([(585, 590)])[0]), 20, fill=(60, 62, 58)); d.rounded_rectangle((*q([(563, 541)])[0], *q([(572, 555)])[0]), 24, fill=(72, 80, 79)); d.polygon(q([(545.5, 592), (610, 592), (609.5, 596.5), (544, 596.5)]), (92, 95, 92))
    r = np.random.RandomState(4); a = np.asarray(col.filter(ImageFilter.GaussianBlur(.8)), np.float32)      # wear: soft blotches, streaks running back, soot behind the exhaust
    def noise(nx, ny): return np.asarray(Image.fromarray((r.rand(ny, nx) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    wear = .93 + .05 * noise(60, 22) + .05 * noise(24, 130); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = xx / PX + U0, yy / PX + V0
    soot = np.exp(-(((Y - (520 + .16 * (X - 715))) / 13) ** 2)) * np.clip((X - 712) / 10, 0, 1) * np.exp(-np.clip(X - 712, 0, None) / 70); low = np.clip((Y - 596) / 18, 0, 1) * .16
    a *= (wear * (1 - .55 * soot * (.6 + .5 * noise(90, 60))) * (1 - low))[..., None]; os.makedirs(TMP, exist_ok=True); n = "open" if side_open else "shut"
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{TMP}/heli_paint_{n}.png"); Image.merge("RGB", masks).save(f"{TMP}/heli_glass_{n}.png")


def _pchip(x, y, q):
    x, y, q = np.array(x, float), np.array(y, float), np.array(q, float); h = np.diff(x); s = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(x) - 1):
        if s[i - 1] * s[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / s[i - 1] + w2 / s[i])
    i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2); t = (q - x[i]) / h[i]; return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def plain(name, col, rough, coat=0.0, metal=0.0, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(col), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .15; b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, max(.03, rough - .12), min(1, rough + .12); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Roughness"])
    if bump: bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .004; n.inputs["Scale"].default_value = 60; L.new(n.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def skin(name, tag):
    """the painted side view laid on from the side; the glass of the nose keeps its centre post and the nose cone"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    def math_(op, a, c=None, **k):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = k.get("clamp", False)
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    tc = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], s.inputs[0])
    u = math_("DIVIDE", math_("SUBTRACT", math_("SUBTRACT", 589.0, math_("MULTIPLY", s.outputs[0], K)), U0), U1 - U0); v = math_("SUBTRACT", 1.0, math_("DIVIDE", math_("SUBTRACT", math_("SUBTRACT", 637.0, math_("MULTIPLY", s.outputs[2], K)), V0), V1 - V0)); c = N.new("ShaderNodeCombineXYZ"); L.new(u, c.inputs[0]); L.new(v, c.inputs[1])
    def img(f, nc):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{TMP}/{f}_{tag}.png", check_existing=True); t.extension = "EXTEND"; t.interpolation = "Cubic"; L.new(c.outputs[0], t.inputs[0])
        if nc: t.image.colorspace_settings.name = "Non-Color"
        return t.outputs[0]
    g = N.new("ShaderNodeSeparateColor"); L.new(img("heli_glass", True), g.inputs[0]); ay = math_("ABSOLUTE", s.outputs[1]); step = lambda e: math_("MULTIPLY", math_("SUBTRACT", ay, e), 60.0, clamp=True)
    M_ = math_("ADD", math_("ADD", math_("MULTIPLY", g.outputs[0], step(.075)), math_("MULTIPLY", g.outputs[1], step(.47))), g.outputs[2], clamp=True)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(M_, mx.inputs[0]); L.new(img("heli_paint", False), mx.inputs[6]); mx.inputs[7].default_value = (*lin("#141a1b"), 1); L.new(mx.outputs[2], b.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, .24, .46; L.new(n.outputs[0], r.inputs[0])
    rr = N.new("ShaderNodeMix"); rr.data_type = "FLOAT"; L.new(M_, rr.inputs[0]); L.new(r.outputs[0], rr.inputs[2]); rr.inputs[3].default_value = .05; L.new(rr.outputs[0], b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = .45; b.inputs["Coat Roughness"].default_value = .10
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .02; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.7; L.new(tc.outputs["Object"], n2.inputs["Vector"]); L.new(n2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m


def build(name="HEL", coll=None, door="L"):
    """door = the side whose cabin door stands open: "L", "R" or None. Returns (root, rotor)"""
    coll = coll or bpy.context.scene.collection; root = bpy.data.objects.new(name, None); coll.objects.link(root)
    m_shut, m_open = skin("HEL_skin", "shut"), skin("HEL_skin_door", "open"); white = plain("HEL_white", "#cdd0cc", .34, .4); dark = plain("HEL_dark", "#1a1d1d", .5, .1); rub = plain("HEL_rubber", "#161717", .8, bump=.4); metal = plain("HEL_metal", "#7b7f7d", .35, 0, .8); blade_m = plain("HEL_blade", "#2b2f2f", .5, .1); hole = plain("HEL_hole", "#070808", .95)
    def obj(n, V, F, mats, smooth=True, bev=0.0, mi=None):
        me = bpy.data.meshes.new(f"{name}_{n}"); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(x) for x in mats]
        if mi is not None: me.polygons.foreach_set("material_index", mi)
        me.validate(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); o = bpy.data.objects.new(f"{name}_{n}", me); coll.objects.link(o); o.parent = root
        if bev: b_ = o.modifiers.new("b", "BEVEL"); b_.width = bev; b_.segments = 2; b_.limit_method = "ANGLE"; b_.angle_limit = math.radians(40)
        return o
    def rings(st, step=2.0, seg=72):
        s = np.array(st, float); xs = np.unique(np.concatenate([np.arange(s[0, 0], s[-1, 0], step), s[:, 0], [s[0, 0] + .3, s[0, 0] + 1, s[0, 0] + 2]])); c = [_pchip(s[:, 0], s[:, i], xs) for i in range(1, s.shape[1])]; th = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = []
        for i, x in enumerate(xs):
            top, bot, w, n = (k[i] for k in c[:4]); nar = c[4][i] if len(c) > 4 else 0; cs, sn = np.cos(th), np.sin(th); y = np.sign(cs) * np.abs(cs) ** (2 / n) * w; z = np.sign(sn) * np.abs(sn) ** (2 / n); y = y * (1 - nar * np.clip(z, 0, 1) ** 1.6 - .4 * nar * np.clip(-z, 0, 1) ** 2); V += [(SX(x), b_, SZ((top + bot) / 2 - a_ * (bot - top) / 2)) for a_, b_ in zip(z, y)]
        m = len(xs); F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(m - 1) for k in range(seg)] + [tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))]; return V, F, xs, seg
    # body: (station, top, bottom, half width in m, squareness, how much narrower the roof is)
    body = [(367, 592.5, 594.5, .02, 2.1, 0), (369, 587.5, 599, .13, 2.1, 0), (375, 582.5, 602, .27, 2.2, 0), (385, 577.5, 604.5, .41, 2.4, .02), (405, 569.5, 608.5, .60, 2.7, .06), (421, 563.5, 610.5, .73, 2.9, .12), (430, 553, 611.8, .79, 3.0, .17), (445, 541, 613.5, .86, 3.2, .20), (460, 531, 614.8, .92, 3.4, .20), (476, 523, 615.6, .97, 3.6, .18), (495, 519.4, 616.4, 1.0, 3.8, .16), (540, 518.6, 616.6, 1.02, 4.0, .15), (580, 521, 616, 1.02, 4.0, .14), (612, 526, 614.6, .99, 3.9, .13), (650, 530, 611.8, .90, 3.6, .12), (690, 532, 607.4, .78, 3.3, .11), (726, 533, 603, .67, 3.0, .10), (761, 532.8, 597.4, .56, 2.8, .10), (800, 538.6, 591.4, .44, 2.6, .08), (840, 543.6, 586, .33, 2.4, .05), (880, 548.6, 582, .235, 2.3, 0), (905, 552, 580, .19, 2.2, 0)]
    V, F, xs, seg = rings(body); side = np.array([np.mean([V[i][1] for i in f]) for f in F]); mi = [1 if (door == "L" and s > 0) or (door == "R" and s < 0) else 0 for s in side]; obj("body", V, F, [m_shut, m_open], mi=mi)
    if door:      # the cabin door slid back along its rail
        sg = 1 if door == "L" else -1; B_ = np.array(body, float); pv, pf, nu, nv = [], [], 26, 34
        for a in range(nv + 1):
            sy = 534.2 + (596.6 - 534.2) * a / nv; x0, x1 = 557.8 - 14 * (sy - 533) / 64, 611.8 - 1.5 * (sy - 533) / 64; r_ = 3.2 * max(0, 1 - min(a, nv - a) / 2) ** 2      # soft corners
            for b in range(nu + 1):
                x = x0 + r_ + (x1 - x0 - 2 * r_) * b / nu; tp, bt, wd, n_, nar = (float(_pchip(B_[:, 0], B_[:, c_], [x])[0]) for c_ in range(1, 6)); z = max(-1, min(1, ((tp + bt) / 2 - sy) / ((bt - tp) / 2))); sn = abs(z) ** (n_ / 2); y = (max(0, 1 - sn * sn) ** .5) ** (2 / n_) * wd * (1 - nar * max(0, z) ** 1.6 - .4 * nar * max(0, -z) ** 2); pv.append((SX(x), sg * y, SZ(sy)))
        pf = [(a * (nu + 1) + b, a * (nu + 1) + b + 1, (a + 1) * (nu + 1) + b + 1, (a + 1) * (nu + 1) + b) for a in range(nv) for b in range(nu)]
        d_ = obj("door", pv, pf, [m_shut]); d_.location = (-1.17, sg * .05, 0); d_.rotation_euler.z = math.radians(sg * 3.0); so = d_.modifiers.new("t", "SOLIDIFY"); so.thickness = .035; so.offset = 0
    cowl = [(520, 519, 531, .30, 2.6, 0), (526, 507, 533, .52, 2.8, .1), (540, 501, 535, .64, 2.9, .18), (556, 497, 536, .72, 3.0, .24), (580, 495, 537, .76, 3.0, .28), (610, 494, 538, .74, 3.0, .28), (650, 498.5, 540, .66, 2.9, .24), (690, 504.5, 542, .54, 2.7, .18), (712, 508, 543, .44, 2.6, .12), (735, 517, 543, .30, 2.5, .05), (762, 533, 544, .16, 2.3, 0)]; V, F, *_ = rings(cowl); obj("cowl", V, F, [m_shut])
    top = [(555, 497, 506, .25, 2.4, 0), (560, 486, 507, .34, 2.6, 0), (572, 479, 508, .39, 2.7, .05), (590, 473.5, 509, .42, 2.8, .10), (612, 471.8, 510, .42, 2.8, .14), (640, 476.5, 510, .39, 2.7, .14), (668, 487.5, 511, .33, 2.6, .1), (693, 498.5, 512, .25, 2.4, 0)]; V, F, *_ = rings(top); obj("cowl_top", V, F, [m_shut])
    def lathe_x(n, prof, y, z, mats, seg=40, close=True, pitch=(0, 0)):      # (x, r) turned round an axis along x
        V = [(x, math.cos(a) * r, math.sin(a) * r) for x, r in prof for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; m = len(prof); F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(m - 1) for k in range(seg)] + ([tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))] if close else []); o = obj(n, V, F, mats); o.location = (0, y, z); return o
    for s in (-1, 1):
        lathe_x(f"intake{s}", [(SX(531) - .10, .20), (SX(531) + .02, .215), (SX(531) + .035, .25), (SX(534), .285), (SX(545), .315), (SX(562), .32), (SX(585), .27), (SX(612), .14)], s * .56, SZ(513), [white]); lathe_x(f"intake_in{s}", [(SX(531) - .03, .22), (SX(531) - .035, .01)], s * .56, SZ(513), [hole])
        e = lathe_x(f"exhaust{s}", [(.0, .15), (-.30, .165), (-.62, .17), (-.60, .145), (-.3, .13)], s * .30, SZ(517), [dark], close=False); e.location.x = SX(692); e.rotation_euler = (0, math.radians(4), math.radians(-s * 16)); e2 = lathe_x(f"exhaust_in{s}", [(-.42, .15), (-.425, .01)], s * .30, SZ(517), [hole]); e2.location.x = SX(692); e2.rotation_euler = e.rotation_euler
    # fin with the fan in it
    out = [(892, 543), (899, 520), (912, 500), (930, 472), (944, 449.5), (950, 444.5), (984, 444), (988, 448.5), (976, 486), (964.5, 521), (973, 541), (982.5, 562), (968, 579), (952, 595), (935, 598), (905, 597), (886, 590), (872, 584), (880, 563)]
    q_ = []; n = len(out)
    for i in range(n):      # soft corners
        a, b, c = np.array(out[i - 1], float), np.array(out[i], float), np.array(out[(i + 1) % n], float); da, dc = min(5, np.linalg.norm(a - b) * .4), min(5, np.linalg.norm(c - b) * .4); p0, p2 = b + (a - b) / np.linalg.norm(a - b) * da, b + (c - b) / np.linalg.norm(c - b) * dc; q_ += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p2 for t in (0, .33, .67, 1)]
    cx, cy, R = 924.0, 558.0, 27.5; ci = [(cx + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 56, endpoint=False)]; ca = [(cx + (R + 4) * math.cos(a), cy + (R + 4) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 56, endpoint=False)]
    bm = bmesh.new(); vo = [bm.verts.new((SX(x), 0, SZ(y))) for x, y in q_]; va = [bm.verts.new((SX(x), 0, SZ(y))) for x, y in ca]; ed = [bm.edges.new((v[i], v[(i + 1) % len(v)])) for v in (vo, va) for i in range(len(v))]; bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed)
    tri = [[v.co.copy() for v in f.verts] for f in bm.faces]; bm.free(); thick = lambda z: float(np.interp(z, [SZ(598), SZ(585), SZ(530), SZ(518), SZ(444)], [.10, .17, .17, .10, .045]))
    V, F = [], []; ix = {}
    def vid(co, s):
        k_ = (round(co.x, 4), round(co.z, 4), s)
        if k_ not in ix: ix[k_] = len(V); V.append((co.x, s * thick(co.z), co.z))
        return ix[k_]
    for t in tri:
        for s in (-1, 1): F.append(tuple(vid(c_, s) for c_ in (t if s > 0 else t[::-1])))
    po = [Vector((SX(x), 0, SZ(y))) for x, y in q_]; F += [(vid(po[i], 1), vid(po[(i + 1) % len(po)], 1), vid(po[(i + 1) % len(po)], -1), vid(po[i], -1)) for i in range(len(po))]
    pa, pi_ = [Vector((SX(x), 0, SZ(y))) for x, y in ca], [Vector((SX(x), 0, SZ(y))) for x, y in ci]; b0 = len(V); nn = len(ci)      # the round duct with a soft lip
    for yy_ in (.135, .0, -.135): V += [(p.x, yy_, p.z) for p in pi_]
    F += [(b0 + r_ * nn + i, b0 + r_ * nn + (i + 1) % nn, b0 + (r_ + 1) * nn + (i + 1) % nn, b0 + (r_ + 1) * nn + i) for r_ in range(2) for i in range(nn)]
    F += [(vid(pa[i], 1), vid(pa[(i + 1) % nn], 1), b0 + (i + 1) % nn, b0 + i) for i in range(nn)] + [(vid(pa[i], -1), vid(pa[(i + 1) % nn], -1), b0 + 2 * nn + (i + 1) % nn, b0 + 2 * nn + i) for i in range(nn)]
    fin = obj("fin", V, F, [m_shut], smooth=True, bev=.025); fin.modifiers["b"].segments = 3
    try: fin.data.set_sharp_from_angle(angle=math.radians(38))
    except Exception: pass
    fan = bpy.data.objects.new(name + "_fan", None); coll.objects.link(fan); fan.parent = root; fan.location = (SX(cx), 0, SZ(cy)); V, F = [], []; rr = (R - .6) / K
    for i in range(11):
        a = 2 * math.pi * i / 11; ca_, sa_ = math.cos(a), math.sin(a); b0 = len(V)
        for r_, w in ((.17, .045), (.35, .058), (rr, .05)):
            for s in (-1, 1): V.append((ca_ * r_ - sa_ * w * s, .035 * s, sa_ * r_ + ca_ * w * s))
        F += [(b0, b0 + 1, b0 + 3, b0 + 2), (b0 + 2, b0 + 3, b0 + 5, b0 + 4)]
    f_ = obj("fan_blades", V, F, [dark], False); f_.parent = fan; f_.modifiers.new("t", "SOLIDIFY").thickness = .012
    hub = lathe_x("fan_hub", [(-.14, .02), (-.13, .13), (-.06, .19), (.06, .19), (.13, .13), (.14, .02)], 0, 0, [metal], 28); hub.rotation_euler.z = math.pi / 2; hub.location = (SX(cx), 0, SZ(cy)); st = [(SX(cx), 0, SZ(cy)), (SX(cx) + .32, -.02, SZ(cy) - .44)]
    def bar(n, a, b, r0, r1, mat, seg=14):
        a, b = Vector(a), Vector(b); q0 = (b - a).to_track_quat("Z", "Y"); V = [tuple(c_ + q0 @ Vector((math.cos(t) * r_, math.sin(t) * r_, 0))) for c_, r_ in ((a, r0), (b, r1)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; return obj(n, V, [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)] + [tuple(range(seg)), tuple(range(seg, 2 * seg))], [mat], bev=min(r0, r1) * .3)
    for i in range(3): a = math.radians(90 + 120 * i); bar(f"stator{i}", (SX(cx), -.06, SZ(cy)), (SX(cx) + math.cos(a) * rr, -.06, SZ(cy) + math.sin(a) * rr), .025, .02, metal, 8)
    bar("skid", (SX(900), 0, SZ(597)), (SX(918), 0, SZ(608)), .022, .016, dark, 10); bar("light", (SX(957), 0, SZ(444)), (SX(957), 0, SZ(437)), .035, .02, dark, 10)
    def slab(n, pts, y0, y1, mat, bev=.012): m = len(pts); V = [(SX(x), y0, SZ(y)) for x, y in pts] + [(SX(x), y1, SZ(y)) for x, y in pts]; return obj(n, V, [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], [mat], False, bev)
    slab("stab", [(841, 565.5), (846, 562.2), (858, 562), (876, 565), (858, 567.4), (846, 567.6)], -1.55, 1.55, white)
    for s in (-1, 1): e = slab(f"plate{s}", [(868.5, 535), (893, 539), (861, 602), (832, 603), (822.5, 588)], -.035, .035, white, .02); e.location.y = s * 1.58
    # wheels
    def wheel(n, x, y, r, w): t = [(-w / 2, r * .5), (-w / 2, r * .86), (-w * .36, r * .97), (0, r), (w * .36, r * .97), (w / 2, r * .86), (w / 2, r * .5)]; o = lathe_x(n, t, 0, 0, [rub], 32); o.rotation_euler.z = math.pi / 2; o.location = (SX(x), y, r); h = lathe_x(n + "_hub", [(-w * .46, r * .1), (-w * .42, r * .5), (w * .42, r * .5), (w * .46, r * .1)], 0, 0, [metal], 24); h.rotation_euler.z = math.pi / 2; h.location = o.location
    for s in (-1, 1):
        wheel(f"nose_wheel{s}", 429, s * .115, .18, .11); wheel(f"main_wheel{s}", 622.5, s * .95, .205, .17); bar(f"main_leg{s}", (SX(626), s * .80, SZ(603)), (SX(622.5), s * .82, .22), .05, .045, metal); bar(f"main_axle{s}", (SX(622.5), s * .72, .205), (SX(622.5), s * .95, .205), .035, .035, metal); bar(f"main_strut{s}", (SX(640), s * .78, SZ(607)), (SX(624), s * .82, .24), .028, .028, metal)
        sp = slab(f"sponson{s}", [(609, 605), (647, 603), (645, 612), (640, 615.5), (616, 616.5)], s * .72, s * .96, white, .03); bar(f"rail{s}", (SX(555), s * 1.045, SZ(598)), (SX(661), s * .905, SZ(598)), .02, .02, metal, 8); bar(f"step{s}", (SX(478), s * 1.0, SZ(606)), (SX(552), s * 1.06, SZ(607)), .02, .02, dark, 8); bar(f"pitot{s}", (SX(392), s * .30, SZ(604)), (SX(379), s * .32, SZ(610)), .012, .008, metal, 8)
    bar("nose_leg", (SX(416), 0, SZ(606)), (SX(424), 0, .19), .05, .04, metal); bar("nose_axle", (SX(429), -.13, .18), (SX(429), .13, .18), .028, .028, metal); bar("nose_link", (SX(424), 0, .24), (SX(429), 0, .18), .035, .03, metal); bar("antenna", (SX(770), 0, SZ(534)), (SX(776), 0, SZ(521)), .03, .012, white, 8); slab("antenna2", [(676, 609), (690, 607), (694, 619), (685, 620)], -.012, .012, dark, .004)
    # rotor
    zr = SZ(462); rotor = bpy.data.objects.new(name + "_rotor", None); coll.objects.link(rotor); rotor.parent = root; rotor.location = (0, 0, zr); bar("mast", (0, 0, SZ(480)), (0, 0, SZ(458)), .13, .11, metal, 20); bar("swash", (0, 0, SZ(472)), (0, 0, SZ(468)), .24, .22, dark, 28)
    prof = [(.0, .20), (.12, .19), (.22, .15), (.30, .08), (.32, .03), (.30, .0), (.0, .0)]; V = [(math.cos(a) * r_, math.sin(a) * r_, z) for r_, z in prof for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]; dome = obj("dome", V, [(i * 36 + k, i * 36 + (k + 1) % 36, (i + 1) * 36 + (k + 1) % 36, (i + 1) * 36 + k) for i in range(len(prof) - 1) for k in range(36)], [white]); dome.parent = rotor; dome.location = (0, 0, .03)
    RAD, droop = 5.97, .34; rs = [.12, .34, .62, .95, 1.25, 1.55, 1.9] + list(np.linspace(2.4, 5.6, 9)) + [5.8, 5.97]; V, F = [], []
    for b_ in range(4):
        a = math.pi / 2 * b_ + math.pi / 4; c_, s_ = math.cos(a), math.sin(a)
        for r_ in rs:
            lead, trail = (.10, -.10) if r_ < .7 else (.085, -.085) if r_ < 1 else (.10, -.12) if r_ < 1.4 else (.13, -.255); lead, trail = (lead - (.09 if r_ > 5.9 else 0), trail + (.05 if r_ > 5.9 else 0)); th = .045 if r_ < 1.4 else .022; z = -droop * (r_ / RAD) ** 2.1; tw = math.radians(9 - 7 * r_ / RAD)
            for y_, zz in ((lead, 0), (lead * .4, th), (trail, 0), (lead * .4, -th)): V.append((c_ * r_ + s_ * y_, s_ * r_ - c_ * y_, z + zz + y_ * math.tan(tw)))
        o_ = b_ * len(rs) * 4; F += [(o_ + i * 4 + k, o_ + i * 4 + (k + 1) % 4, o_ + (i + 1) * 4 + (k + 1) % 4, o_ + (i + 1) * 4 + k) for i in range(len(rs) - 1) for k in range(4)] + [tuple(o_ + k for k in range(4)), tuple(o_ + (len(rs) - 1) * 4 + k for k in range(4))]
    bl = obj("blades", V, F, [blade_m], False); bl.parent = rotor; return root, rotor


def tone(t):
    """the white paint a little darker (t < 1), so that a small white figure in front stays the whitest thing in the picture"""
    for m in bpy.data.materials:
        if m.name.startswith("HEL_skin"):
            N, L = m.node_tree.nodes, m.node_tree.links; im = next(n for n in N if n.type == "TEX_IMAGE" and "paint" in n.image.name); dst = im.outputs[0].links[0].to_socket; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (t, t, t, 1); L.new(im.outputs[0], x.inputs[6]); L.new(x.outputs[2], dst)
        elif m.name.startswith("HEL_white"): b = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]; b.default_value = (*(c * t for c in b.default_value[:3]), 1)


if __name__ == "__main__" and sys.argv[1:2] == ["paint"]: _paint(True); _paint(False); print("painted", TMP)
elif __name__ == "__main__" and "--" in sys.argv:      # alone, in a plain light, to look at
    bpy.ops.wm.read_factory_settings(use_empty=True); A = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; root, rotor = build(); rotor.rotation_euler.z = math.radians(-18)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .47, .47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    s = bpy.data.lights.new("s", "SUN"); s.energy = 2.6; s.angle = .05; so = bpy.data.objects.new("s", s); sc.collection.objects.link(so); so.rotation_euler = (math.radians(40), math.radians(12), math.radians(150)); bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; g.data.materials.append(plain("HEL_test_ground", "#6c6f6d", .7))
    for i, (p, t, l) in enumerate((((14, 24, 2.2), (-.8, 0, 1.55), 62), ((-.8, 40, 1.9), (-1.2, 0, 1.75), 100), ((-26, -14, 3.6), (-1.4, 0, 1.6), 68), ((22, 5, 1.8), (-.5, 0, 1.6), 62))): c = bpy.data.cameras.new(f"c{i}"); c.lens = l; o = bpy.data.objects.new(f"cam{i}", c); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.camera = sc.camera or o
    sc.render.engine = "CYCLES"; sc.view_settings.view_transform = "AgX"; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A[0]); print("[heli] faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
