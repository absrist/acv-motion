# Shot 5.6, the rent climbs a real block of flats near Whitefield (run inside render_still.py with UL_BLOCK=rent_block.py, look "night", scene UL_PLACE=flats).
# 1 lit window = Rs 1,000 of a month's rent: 7 windows to a floor, so 21 = 3 full floors (2022) and 41 = almost 6 (2026). The block's place, outline and height
# are the map's; windows, balconies, rooms and which window is lit are ours. Env: RB_LIT (21), RB_LINE=1 the light strip at the 2022 level, RB_LAMP, RB_DIM.
import random as _r
_r.seed(56); rb = np.random.default_rng(56); LIT, LAMPW5 = int(E("RB_LIT", "21")), float(E("RB_LAMP", "230")); ZF, ZH = sc["rb_zf"], sc["rb_zh"]; ST5, FH, NFL, BAY = 3.2, 3.05, 10, 4.03
_D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stages", "lpcity", "orr_east.npz")); _o = np.r_[0, np.cumsum(_D["bn"].astype(int))]; foot = lambda i: (lambda p: p[:-1] if np.allclose(p[0], p[-1]) else p)(_D["bpts"][_o[i]:_o[i + 1]].astype(float))
def mat5(name, hexs="#808080", rough=.6, emit=0., ehex=None, alpha=1.):
    m = bpy.data.materials.new(name); t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = nlin(hexs); p.inputs["Roughness"].default_value = rough; p.inputs["Emission Color"].default_value = nlin(ehex or hexs); p.inputs["Emission Strength"].default_value = emit; p.inputs["Alpha"].default_value = alpha
    return m, t, p, (lambda kind, **k: (lambda n: ([n.inputs[a].__setattr__("default_value", b) if a in n.inputs else setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new("ShaderNode" + kind)))
def nmesh(name, V, F, mats, mi=None, col=None, smooth=False):
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32)); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    if col is not None: a = me.attributes.new("col", "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.c_[np.asarray(col), np.ones(len(F))].astype(np.float32).ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
class Bag:                                  # quads gathered per material, one mesh each
    def __init__(s): s.V, s.F, s.C = [], [], []
    def quad(s, a, b, c, d, col=(1, 1, 1)): k = len(s.V); s.V += [a, b, c, d]; s.F.append((k, k + 1, k + 2, k + 3)); s.C.append(col)
    def make(s, name, m): return nmesh(name, s.V, s.F, [m], col=s.C) if s.F else None
WALLB, TRIM, FRAME, GLASS5, ROOM, CURT, GRILL, DARK, PIPE, MISC = (Bag() for _ in range(10)); LAMPS5 = []; DIM5 = []
def box(B, P, s0, s1, n0, n1, z0, z1, col=(1, 1, 1)):
    c = [P(s, n, z) for z in (z0, z1) for s, n in ((s0, n0), (s1, n0), (s1, n1), (s0, n1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): B.quad(*(c[i] for i in f), col)
CREAM, OCHRE, WHT = tuple(nlin("#E6DAC2")[:3]), tuple(nlin("#B9744A")[:3]), tuple(nlin("#F1ECE0")[:3]); CURC = [tuple(nlin(h)[:3]) for h in ("#E9DCC0", "#D9A441", "#E3C7B0", "#B5573A", "#EAD9A8", "#C98A4A", "#E9DCC0")]; CLOTH = [tuple(nlin(h)[:3]) for h in ("#B83A32", "#2F5D8A", "#E0B23C", "#EDE7DA", "#3F7F5A", "#7A3F6B")]
def window(P, s, z, w, h, balc, lit, near, rs):
    """one window at s (its middle), sill z: reveal, frame, grill, glass, curtains and a real room with a lamp when lit"""
    a, b, c, d = s - w / 2, s + w / 2, z, z + h; q = .22
    for A, B_ in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))): WALLB.quad(P(A[0], 0, A[1]), P(B_[0], 0, B_[1]), P(B_[0], -q, B_[1]), P(A[0], -q, A[1]), WHT)
    for u in ([a + .03, (a + b) / 2, b - .03] if w < 2.3 else [a + .03, a + w / 3, b - w / 3, b - .03]): box(FRAME, P, u - .03, u + .03, -.2, -.14, c, d)
    for u in (c + .03, d - .03): box(FRAME, P, a, b, -.2, -.14, u - .03, u + .03)
    GLASS5.quad(P(a, -.17, c), P(b, -.17, c), P(b, -.17, d), P(a, -.17, d))
    if not near: DARK.quad(P(a, -.3, c), P(b, -.3, c), P(b, -.3, d), P(a, -.3, d)); return
    if near and not balc:
        for u in np.linspace(c + .16, d - .16, 7): box(GRILL, P, a, b, -.085, -.068, u - .009, u + .009)
    R0, R1, zf_, zc_ = s - BAY / 2 + .1, s + BAY / 2 - .1, z - (.02 if balc else .92), z - (.02 if balc else .92) + FH - .18; dp = -4.0; pc = [(.86, .80, .68), (.80, .84, .80), (.88, .84, .78), (.84, .74, .62), (.74, .82, .86)][rs.integers(5)]
    for f, k_ in (((P(R0, dp, zf_), P(R1, dp, zf_), P(R1, dp, zc_), P(R0, dp, zc_)), 1), ((P(R0, -.24, zf_), P(R0, dp, zf_), P(R0, dp, zc_), P(R0, -.24, zc_)), .96), ((P(R1, dp, zf_), P(R1, -.24, zf_), P(R1, -.24, zc_), P(R1, dp, zc_)), .96), ((P(R0, -.24, zc_), P(R0, dp, zc_), P(R1, dp, zc_), P(R1, -.24, zc_)), 1.05), ((P(R0, -.24, zf_), P(R1, -.24, zf_), P(R1, dp, zf_), P(R0, dp, zf_)), .5)): ROOM.quad(*f, tuple(min(1, x * k_) for x in pc))
    for A, B_ in (((R0, zf_), (a, zc_)), ((b, zf_), (R1, zc_)), ((a, zf_), (b, c)), ((a, d), (b, zc_))): DARK.quad(P(A[0], -.23, A[1]), P(B_[0], -.23, A[1]), P(B_[0], -.23, B_[1]), P(A[0], -.23, B_[1]))      # the inner side of the wall, so no light leaks past the window
    cu = rs.random(); cc = CURC[rs.integers(len(CURC))]; part = (rs.uniform(.16, .30), rs.uniform(.16, .30)) if cu < .8 else (rs.uniform(.38, .55), .12)
    for side, fr in zip((0, 1), part):
        u0, u1 = (a - .1, a + w * fr) if side == 0 else (b - w * fr, b + .1); n_ = max(6, int((u1 - u0) / .05)); us = np.linspace(u0, u1, n_); nn = -.40 + .045 * np.sin(np.arange(n_) * 1.9 + rs.random() * 6)
        for i in range(n_ - 1): CURT.quad(P(us[i], nn[i], zf_ + .05), P(us[i + 1], nn[i + 1], zf_ + .05), P(us[i + 1], nn[i + 1], d + .12), P(us[i], nn[i], d + .12), cc)
    if near:
        k = rs.integers(3); wd = (.30, .19, .11)
        if k == 0: box(MISC, P, R0 + .3, R0 + 1.5, dp + .05, dp + .5, zf_, zf_ + 2.1, wd)
        elif k == 1: box(MISC, P, s - .6, s + .6, dp + .02, dp + .06, zf_ + 1.35, zf_ + 2.0, (.12, .2, .24)); box(MISC, P, s - .9, s + .9, dp + .05, dp + .45, zf_, zf_ + .5, wd)
        else: box(MISC, P, R1 - 1.5, R1 - .2, dp + .05, dp + .35, zf_ + 1.2, zf_ + 2.2, wd)
        zz = zc_ - .32; box(MISC, P, s - .03, s + .03, -2.03, -1.97, zz, zc_, (.7, .68, .62)); th = rs.random() * 2      # the ceiling fan
        for k in range(3):
            an = th + k * 2.094; ca, sa = math.cos(an), math.sin(an); f = lambda r_, w_: P(s + ca * r_ - sa * w_, -2.0 + sa * r_ + ca * w_, zz); MISC.quad(f(.08, -.05), f(.62, -.08), f(.62, .08), f(.08, .05), (.55, .47, .36))
    if lit: (LAMPS5 if HERO_ else DIM5).append((P(s + rs.uniform(-.5, .5), -1.5 - rs.uniform(0, .5), zc_ - .22), rs.uniform(.85, 1.15), rs.random()))
def block(idx, hero):
    global HERO_; HERO_ = hero
    fp = foot(idx); ar = .5 * np.sum(fp[:, 0] * np.roll(fp[:, 1], -1) - np.roll(fp[:, 0], -1) * fp[:, 1]); fp = fp if ar > 0 else fp[::-1]; rs = np.random.default_rng(idx); n_ = len(fp); E_ = [(fp[i], fp[(i + 1) % n_]) for i in range(n_)]; Ls = [np.linalg.norm(b - a) for a, b in E_]; top = ZH + ST5 + NFL * FH
    front = max((i for i in range(n_) if max(E_[i][0][0], E_[i][1][0]) < 2582.5 and abs(E_[i][0][0] - E_[i][1][0]) < 2), key=lambda i: Ls[i]); inf = {}
    for i, (A, B_) in enumerate(E_):
        L_ = Ls[i]; t = (B_ - A) / L_; nr_ = np.array([t[1], -t[0]]); P = lambda s, n, z, A=A, t=t, nr_=nr_: (A[0] + t[0] * s + nr_[0] * n, A[1] + t[1] * s + nr_[1] * n, z); f_ = i == front; nb = round(L_ / BAY) if f_ else int(L_ // 4.2); bw = L_ / max(nb, 1)
        if f_: inf = dict(P=P, L=L_, nb=nb, bw=bw)
        WALLB.quad(P(0, 0, ZH - 2), P(L_, 0, ZH - 2), P(L_, 0, ZH + .2), P(0, 0, ZH + .2), CREAM)
        if f_:      # parking under the flats: columns, a dark hall, a few tube lights
            for s in np.linspace(.3, L_ - .3, nb + 1): box(WALLB, P, s - .3, s + .3, -.6, 0, ZH, ZH + ST5, CREAM)
            DARK.quad(P(0, -7, ZH), P(L_, -7, ZH), P(L_, -7, ZH + ST5), P(0, -7, ZH + ST5)); DARK.quad(P(0, 0, ZH + .2), P(L_, 0, ZH + .2), P(L_, -7, ZH + .2), P(0, -7, ZH + .2)); DARK.quad(P(0, 0, ZH + ST5), P(L_, 0, ZH + ST5), P(L_, -7, ZH + ST5), P(0, -7, ZH + ST5))
        else: WALLB.quad(P(0, 0, ZH), P(L_, 0, ZH), P(L_, 0, ZH + ST5), P(0, 0, ZH + ST5), CREAM)
        if nb == 0: WALLB.quad(P(0, 0, ZH + ST5), P(L_, 0, ZH + ST5), P(L_, 0, top), P(0, 0, top), CREAM); continue
        for r_ in range(NFL):
            z0 = ZH + ST5 + r_ * FH
            for k in range(nb):
                col = nb - 1 - k if f_ else k; balc = f_ and nb == 7 and col in (1, 5); w, h, sill = (2.5, 2.3, .03) if balc else (2.1, 1.5, .95) if f_ else (1.4, 1.3, 1.0); s0, s1, sm = k * bw, (k + 1) * bw, (k + .5) * bw; a, b, c, d = sm - w / 2, sm + w / 2, z0 + sill, z0 + sill + h; cw = OCHRE if f_ and nb == 7 and col in (1, 5) else CREAM
                for x0, x1, y0, y1 in ((s0, a, z0, z0 + FH), (b, s1, z0, z0 + FH), (a, b, z0, c), (a, b, d, z0 + FH)): WALLB.quad(P(x0, 0, y0), P(x1, 0, y0), P(x1, 0, y1), P(x0, 0, y1), cw)
                lit = (hero and f_ and r_ * nb + col < LIT) or (not hero and f_ and (r_ * 7 + col * 3) % 11 == 4); window(P, sm, c, w, h, balc, lit, f_, rs)
                if f_: box(TRIM, P, a - .18, b + .18, 0, .55, d + .06, d + .14, WHT)                           # the sunshade
                if balc:
                    box(TRIM, P, s0 + .25, s1 - .25, 0, 1.35, z0 - .12, z0 + .02, WHT)
                    for u in np.linspace(s0 + .3, s1 - .3, 22): box(GRILL, P, u - .011, u + .011, 1.27, 1.292, z0, z0 + 1.0)
                    for zz in (z0 + .08, z0 + 1.0): box(GRILL, P, s0 + .28, s1 - .28, 1.26, 1.30, zz - .02, zz + .02)
                    if rs.random() < .55:
                        x = s0 + .5
                        while x < s1 - .9: w_ = rs.uniform(.35, .7); h_ = rs.uniform(.5, .95); MISC.quad(P(x, .95, z0 + 2.05 - h_), P(x + w_, .95, z0 + 2.05 - h_), P(x + w_, .95, z0 + 2.05), P(x, .95, z0 + 2.05), CLOTH[rs.integers(6)]); x += w_ + rs.uniform(.05, .35)
                elif f_:
                    box(TRIM, P, a - .08, b + .08, 0, .10, c - .09, c, WHT)
                    if rs.random() < .42: u = (b + .12) if rs.random() < .5 else (a - .92); u = min(max(u, .1), L_ - .9); box(PIPE, P, u, u + .8, .08, .4, z0 + .35, z0 + .9, (.75, .75, .72)); box(DARK, P, u + .12, u + .55, .4, .405, z0 + .41, z0 + .84)
            if f_: box(TRIM, P, 0, L_, 0, .06, z0 - .12, z0 + .06, WHT)
        if f_:
            for k in range(nb + 1): s = min(max(k * bw, .14), L_ - .14); box(WALLB, P, s - .14, s + .14, 0, .16, ZH + ST5, top + .9, CREAM)
            for k in (2, 4, 6): box(PIPE, P, k * bw + .2, k * bw + .31, .03, .14, ZH, top, (.72, .70, .66))
        WALLB.quad(P(0, 0, top), P(L_, 0, top), P(L_, 0, top + 1.1), P(0, 0, top + 1.1), CREAM); WALLB.quad(P(0, -.2, top), P(L_, -.2, top), P(L_, -.2, top + 1.1), P(0, -.2, top + 1.1), CREAM); box(TRIM, P, 0, L_, -.24, .06, top + 1.1, top + 1.2, WHT)
    from mathutils.geometry import tessellate_polygon; from mathutils import Vector; tri = np.array(tessellate_polygon([[Vector((*v, 0)) for v in fp]])).reshape(-1, 3); nmesh(f"UL_rb_roof_{idx}", np.c_[fp, np.full(n_, top + .02)], tri, [ROOF5])
    W = lambda s, n, z: (s, n, z); cx, cy = fp[:, 0].min() + 9, (fp[:, 1].min() + fp[:, 1].max()) / 2; box(WALLB, W, cx, cx + 5, cy - 3.2, cy + 1.4, top, top + 3.4, CREAM); box(TRIM, W, cx - .3, cx + 5.3, cy - 3.5, cy + 1.7, top + 3.4, top + 3.55, WHT)
    for k in range(4): bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.85, depth=1.9, location=(cx - 3.5 + (k % 2) * 2.0, cy - 5 + (k // 2) * 9, top + 2.1)); o = bpy.context.object; o.name = f"UL_rb_tank_{idx}_{k}"; o.data.materials.append(TANK5); box(TRIM, W, o.location.x - .95, o.location.x + .95, o.location.y - .95, o.location.y + .95, top, top + 1.1, WHT)
    return inf
# ---- materials: wet plaster, wet concrete, aluminium, thin glass that lets the room through and mirrors the sky ----
def colmat(name, rough, wetk=.0, noise=True):
    m, t, p, N8 = mat5(name, rough=rough); at = N8("Attribute", attribute_name="col"); c_ = at.outputs["Color"]
    if noise:
        g_ = N8("NewGeometry"); mp = N8("Mapping"); mp.inputs["Scale"].default_value = (.7, .7, .10); t.links.new(g_.outputs["Position"], mp.inputs[0]); n1, n2 = N8("TexNoise", Scale=1.6, Detail=7., Roughness=.62), N8("TexNoise", Scale=.5, Detail=6.); t.links.new(mp.outputs[0], n1.inputs["Vector"]); t.links.new(g_.outputs["Position"], n2.inputs["Vector"])
        for nz, lo, hi, k in ((n1, .44, .72, "#8F8676"), (n2, .5, .8, "#A79C88")): r_ = N8("MapRange"); r_.inputs[1].default_value, r_.inputs[2].default_value, r_.inputs[4].default_value = lo, hi, .6; t.links.new(nz.outputs[0], r_.inputs[0]); mx_ = N8("Mix", data_type="RGBA", blend_type="MULTIPLY"); t.links.new(r_.outputs[0], mx_.inputs[0]); t.links.new(c_, mx_.inputs[6]); mx_.inputs[7].default_value = nlin(k); c_ = mx_.outputs[2]
        r_ = N8("MapRange"); r_.inputs[1].default_value, r_.inputs[2].default_value, r_.inputs[3].default_value, r_.inputs[4].default_value = .4, .65, rough - wetk, rough; t.links.new(n1.outputs[0], r_.inputs[0]); t.links.new(r_.outputs[0], p.inputs["Roughness"]); bp = N8("Bump", Strength=.25, Distance=.02); t.links.new(n1.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], p.inputs["Normal"])
    t.links.new(c_, p.inputs["Base Color"]); return m
MWALL, MTRIM, MROOM, MMISC = colmat("UL_rb_wall", .6, .32), colmat("UL_rb_trim", .55, .3), colmat("UL_rb_room", .8, 0, False), colmat("UL_rb_misc", .6, 0, False); MFR = mat5("UL_rb_frame", "#3B3E40", .35)[0]; MGR = mat5("UL_rb_grill", "#1E1F20", .4)[0]; MDK = mat5("UL_rb_dark", "#23211E", .8)[0]; MPI = mat5("UL_rb_pipe", "#B9B7B0", .35)[0]; ROOF5 = mat5("UL_rb_roofm", "#6F6A60", .25)[0]; TANK5 = mat5("UL_rb_tankm", "#15171A", .3)[0]
m, t, p, N8 = mat5("UL_rb_glass"); MGL = m; o_ = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); tr, gl, fr, mx_ = N8("BsdfTransparent"), N8("BsdfGlossy", Roughness=.03), N8("Fresnel", IOR=1.5), N8("MixShader"); gl.inputs[0].default_value = (.85, .9, .95, 1); t.links.new(fr.outputs[0], mx_.inputs[0]); t.links.new(tr.outputs[0], mx_.inputs[1]); t.links.new(gl.outputs[0], mx_.inputs[2]); t.links.new(mx_.outputs[0], o_.inputs[0])
m, t, p, N8 = mat5("UL_rb_curtain"); MCU = m; o_ = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); at = N8("Attribute", attribute_name="col"); df, tl, mx_ = N8("BsdfDiffuse"), N8("BsdfTranslucent"), N8("MixShader"); mx_.inputs[0].default_value = .6; [t.links.new(at.outputs["Color"], x.inputs[0]) for x in (df, tl)]; t.links.new(df.outputs[0], mx_.inputs[1]); t.links.new(tl.outputs[0], mx_.inputs[2]); t.links.new(mx_.outputs[0], o_.inputs[0])
HERO = block(92038, True); SIDE = block(91961, False)
print("rent: front", round(HERO["L"], 1), "m,", HERO["nb"], "windows to a floor, lit", len(LAMPS5), flush=True); assert HERO["nb"] == 7 and len(LAMPS5) == LIT
for B, n_, m in ((WALLB, "walls", MWALL), (TRIM, "trim", MTRIM), (FRAME, "frames", MFR), (GLASS5, "glass", MGL), (ROOM, "rooms", MROOM), (CURT, "curtains", MCU), (GRILL, "grills", MGR), (DARK, "dark", MDK), (PIPE, "pipes", MPI), (MISC, "things", MMISC)): B.make("UL_rb_" + n_, m)
for k, (q, pw_, h_) in enumerate(DIM5): l_ = bpy.data.lights.new(f"UL_rb_dim_{k}", "POINT"); l_.energy = LAMPW5 * pw_ * float(E("RB_SIDE", ".05")); l_.shadow_soft_size = .14; l_.color = (.75, .88, 1); o = bpy.data.objects.new(l_.name, l_); o.location = q; sc.collection.objects.link(o)
for k, (q, pw_, h_) in enumerate(LAMPS5):      # warm bulbs and warm LEDs; the counted windows all stay on the warm side so that they read as one group
    l_ = bpy.data.lights.new(f"UL_rb_lamp_{k}", "POINT"); l_.energy = LAMPW5 * pw_; l_.shadow_soft_size = .14; l_.color = (1, .62, .30) if h_ < .5 else (1, .74, .46) if h_ < .85 else (1, .86, .66); o = bpy.data.objects.new(l_.name, l_); o.location = q; sc.collection.objects.link(o)
P = HERO["P"]
_bm = bpy.data.objects["UL_buildings"].data; _n = len(_bm.polygons); _c3 = np.empty(_n * 3, np.float32); _bm.polygons.foreach_get("center", _c3); _c3 = _c3.reshape(-1, 3); _cl = np.empty(_n * 4, np.float32); _bm.attributes["bcol"].data.foreach_get("color", _cl); _cl = _cl.reshape(-1, 4); _k = (np.hypot(_c3[:, 0] - 2580, _c3[:, 1] - 3006) < 330); _g = _cl[_k, :3].mean(1, keepdims=True) * np.array([1.05, 1., .9]); _cl[_k, :3] = (_cl[_k, :3] * .35 + _g * .65) * .8; _bm.attributes["bcol"].data.foreach_set("color", _cl.ravel())
if E("RB_LINE", "1") == "1": zl = ZH + ST5 + 3 * FH - .03; L_ = Bag(); box(L_, P, -.1, HERO["L"] + .1, .17, .25, zl - .05, zl + .05); L_.make("UL_rb_line", emat("UL_rb_linem", "#FF6A08", float(E("RB_LINEK", "4.5")), True)); np.save(os.path.splitext(OUT)[0] + "_line.npy", np.array([P(HERO["L"] + .1, .25, zl), P(-.1, .25, zl)]))
# ---- the compound wall in front, pale and wet ----
WB = Bag(); W = lambda s, n, z: (s, n, z)
for y in np.arange(2984, 3086, 3.4): box(WB, W, 2562.6, 2562.82, y, y + 3.38, ZF - .6, ZF + 1.75, CREAM); box(WB, W, 2562.5, 2562.92, y - .2, y + .2, ZF - .6, ZF + 1.95, CREAM)
box(WB, W, 2562.5, 2562.92, 2984, 3087, ZF + 1.75, ZF + 1.85, WHT); WB.make("UL_rb_compound", MWALL)
# ---- the field: a muddy winding path with puddles, wet grass; the old ground under it is pushed down ----
PATH5 = np.array([(2448, 2996), (2470, 2992), (2486, 2997), (2500, 3004), (2516, 3008.5), (2532, 3011), (2546, 3017), (2555, 3030), (2560, 3050)], float); _u = np.linspace(0, 1, 400); _c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH5, axis=0), axis=1))]; PATH5 = np.c_[np.interp(_u * _c[-1], _c, PATH5[:, 0]), np.interp(_u * _c[-1], _c, PATH5[:, 1])]
for _ in range(30): PATH5[1:-1] = (PATH5[:-2] + PATH5[2:] + 2 * PATH5[1:-1]) / 4
def dpath(x, y): return np.concatenate([np.hypot(x[i:i + 20000, None] - PATH5[None, :, 0], y[i:i + 20000, None] - PATH5[None, :, 1]).min(1) for i in range(0, len(x), 20000)])
def vnoise(x, y, sc_, seed):
    g_ = np.random.default_rng(seed).random((256, 256)); u, v = x / sc_ + 500, y / sc_ + 500; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv_ = u - i, v - j; fu, fv_ = fu * fu * (3 - 2 * fu), fv_ * fv_ * (3 - 2 * fv_); G_ = lambda a, b: g_[a % 256, b % 256]; return (G_(i, j) * (1 - fu) + G_(i + 1, j) * fu) * (1 - fv_) + (G_(i, j + 1) * (1 - fu) + G_(i + 1, j + 1) * fu) * fv_
def relief(x, y):
    d_ = dpath(x, y); wd = 1.5 + 1.0 * vnoise(x, y, 7, 1); on = np.clip(1 - (d_ - wd) / .9, 0, 1); on = on * on * (3 - 2 * on); z = .16 * vnoise(x, y, 3.1, 2) + .07 * vnoise(x, y, .9, 3) + .03 * vnoise(x, y, .35, 4) - .13; pu = np.clip(1.35 - np.hypot((x - 2520.5) / 10.5, (y - 3004.6) / 4.2) - .35 * (vnoise(x, y, 1.9, 11) - .5), 0, 1); pu = pu * pu * (3 - 2 * pu); on = np.maximum(on, pu); return np.minimum(z * (1 - on) + on * (-.20 + .17 * vnoise(x, y, 3.6, 5) + .05 * vnoise(x, y, 1.1, 6) + .02 * vnoise(x, y, .3, 7)), .1 - .27 * np.clip(pu * 1.5, 0, 1) + .03 * vnoise(x, y, .7, 12)), on      # pu = the big puddle in front of the block
go_ = bpy.data.objects["UL_land_near"]; cc = coords(go_).copy(); mk = (cc[:, 0] > 2430) & (cc[:, 0] < 2672) & (cc[:, 1] > 2956) & (cc[:, 1] < 3098); cc[mk, 2] = np.minimum(cc[mk, 2], ZF - .9); go_.data.vertices.foreach_set("co", cc.ravel()); go_.data.update()
def patch_(name, x0, x1, y0, y1, st_, dz=0.):
    xs, ys = np.arange(x0, x1 + 1e-6, st_), np.arange(y0, y1 + 1e-6, st_); X, Y = [q.ravel() for q in np.meshgrid(xs, ys)]; z, on = relief(X, Y); n_, m_ = len(ys), len(xs); i = np.arange((n_ - 1) * (m_ - 1)); q = i // (m_ - 1) * m_ + i % (m_ - 1); o = nmesh(name, np.c_[X, Y, ZF + z + dz], np.c_[q, q + 1, q + m_ + 1, q + m_], [FIELD], smooth=True); a = o.data.attributes.new("on", "FLOAT", "POINT"); a.data.foreach_set("value", on.astype(np.float32)); return o
m, t, p, N8 = mat5("UL_rb_field", rough=.5); FIELD = m; at = N8("Attribute", attribute_name="on"); g_ = N8("NewGeometry"); n1, n2 = N8("TexNoise", Scale=.9, Detail=8., Roughness=.65), N8("TexNoise", Scale=9., Detail=6., Roughness=.7); [t.links.new(g_.outputs["Position"], n.inputs["Vector"]) for n in (n1, n2)]
def rp5(f, st):
    r_ = N8("ValToRGB"); e = r_.color_ramp.elements; [e.new(.5) for _ in st[2:]]; [(setattr(e[i], "position", a), setattr(e[i], "color", nlin(b))) for i, (a, b) in enumerate(st)]; t.links.new(f, r_.inputs[0]); return r_.outputs[0]
mud, grs = rp5(n1.outputs[0], [(.3, "#2E1C13"), (.55, "#4B3122"), (.75, "#5E4230")]), rp5(n1.outputs[0], [(.3, "#26331A"), (.52, "#3F5224"), (.74, "#6B6A34")]); mx_ = N8("Mix", data_type="RGBA"); t.links.new(at.outputs["Fac"], mx_.inputs[0]); t.links.new(grs, mx_.inputs[6]); t.links.new(mud, mx_.inputs[7]); t.links.new(mx_.outputs[2], p.inputs["Base Color"]); r_ = N8("MapRange"); r_.inputs[1].default_value, r_.inputs[2].default_value, r_.inputs[3].default_value, r_.inputs[4].default_value = .4, .62, .16, .55; t.links.new(n1.outputs[0], r_.inputs[0]); t.links.new(r_.outputs[0], p.inputs["Roughness"]); bp = N8("Bump", Strength=.6, Distance=.03); t.links.new(n2.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], p.inputs["Normal"])
patch_("UL_rb_field_near", 2494, 2562.6, 2986, 3042, .16, 0.); [patch_(f"UL_rb_field_{i}", *q, .8, -.03) for i, q in enumerate(((2436, 2494, 2962, 3096), (2494, 2580, 2962, 2986), (2494, 2580, 3042, 3096)))]; nmesh("UL_rb_yard", [(2562.6, 2984, ZH - .3), (2668, 2984, ZH - .3), (2668, 3096, ZH - .3), (2562.6, 3096, ZH - .3)], [(0, 1, 2, 3)], [mat5("UL_rb_yardm", "#4A4743", .2)[0]])
# puddles: one level sheet of water, the path dips under it; rain rings as fine bumps
m, t, p, N8 = mat5("UL_rb_puddle", "#1A1410", .012); p.inputs["IOR"].default_value = 1.33; p.inputs["Specular IOR Level"].default_value = .8; g_ = N8("NewGeometry"); hs_ = None
for sc_, off in ((2.3, 0.), (3.4, 7.7)):
    mp = N8("Mapping"); mp.inputs["Location"].default_value = (off, off * 1.7, 0); mp.inputs["Scale"].default_value = (1, 1, 0); t.links.new(g_.outputs["Position"], mp.inputs[0]); vo = N8("TexVoronoi", Scale=sc_, voronoi_dimensions="2D"); t.links.new(mp.outputs[0], vo.inputs["Vector"]); sp_ = N8("SeparateColor"); t.links.new(vo.outputs["Color"], sp_.inputs[0])
    mm = lambda op, a, b=None: (lambda x: ([t.links.new(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v) for i, v in enumerate((a, b)) if v is not None], x.outputs[0])[1])(N8("Math", operation=op))
    d_, rad = vo.outputs["Distance"], mm("MULTIPLY", sp_.outputs[0], .30); w_ = mm("SUBTRACT", 1., mm("MINIMUM", 1., mm("MULTIPLY", mm("ABSOLUTE", mm("SUBTRACT", d_, rad)), 14.))); h_ = mm("MULTIPLY", mm("MULTIPLY", mm("SINE", mm("MULTIPLY", mm("SUBTRACT", d_, rad), 95.)), w_), mm("MULTIPLY", mm("SUBTRACT", .32, rad), mm("GREATER_THAN", sp_.outputs[1], .45))); hs_ = h_ if hs_ is None else mm("ADD", hs_, h_)
bp = N8("Bump", Strength=float(E("RB_RING", ".5")), Distance=.02); t.links.new(hs_, bp.inputs["Height"]); t.links.new(bp.outputs[0], p.inputs["Normal"]); zw = ZF + float(E("RB_WATER", "-.085")); nmesh("UL_rb_water", [(2436, 2962, zw), (2562, 2962, zw), (2562, 3096, zw), (2436, 3096, zw)], [(0, 1, 2, 3)], [m])
# ---- wet grass, blade by blade near the camera, thinner far off; none on the path ----
n_ = int(E("RB_GRASS", "26000")); cx_, cy_ = [float(v) for v in E("RB_NEAR", "2512,3006").split(",")]; rr = 52 * np.sqrt(rb.random(n_)) ** 1.5; an = rb.random(n_) * 6.283; X, Y = cx_ + rr * np.cos(an), cy_ + rr * np.sin(an); ok = (X > 2450) & (X < 2561) & (Y > 2972) & (Y < 3088); X, Y, rr = X[ok], Y[ok], rr[ok]; z, on = relief(X, Y); ok = (on < .25) & (z > -.1); X, Y, z, rr = X[ok], Y[ok], z[ok], rr[ok]; nb_ = 9
bx = np.repeat(X, nb_) + rb.normal(0, .10, len(X) * nb_); by = np.repeat(Y, nb_) + rb.normal(0, .10, len(X) * nb_); bz = np.repeat(z, nb_); H_ = rb.uniform(.14, .46, len(bx)) * (.6 + .8 * vnoise(bx, by, 5, 9)); w_ = .0035 + np.repeat(rr, nb_) * .0003; a1 = rb.random(len(bx)) * 6.283; ln_ = rb.uniform(.15, .7, len(bx)) * H_; dx, dy = np.cos(a1), np.sin(a1); sx, sy = -dy * w_, dx * w_
V = np.stack([np.c_[bx - sx, by - sy, bz], np.c_[bx + sx, by + sy, bz], np.c_[bx + dx * ln_ * .35 + sx * .7, by + dy * ln_ * .35 + sy * .7, bz + H_ * .62], np.c_[bx + dx * ln_, by + dy * ln_, bz + H_]], 1).reshape(-1, 3); V[:, 2] += ZF; i = np.arange(len(bx)) * 4; gcol = np.array([nlin(h)[:3] for h in ("#4F6A2A", "#6F8038", "#37502A", "#8A8442")])[rb.choice(4, len(bx), p=[.4, .25, .25, .1])]
nmesh("UL_rb_grass", V, np.c_[i, i + 1, i + 2, i + 3], [colmat("UL_rb_blade", .35, 0, False)], col=gcol); print("rent: blades", len(bx), flush=True)
wet("LEAF", .9, .25, .45, 1.5) if False else None
# the block next door keeps its windows dark; RB_DIM turns down the city's own windows so that the 21 or 41 lead
if E("RB_DIM"): WINK5 = float(E("RB_DIM")); os.environ["UL_WINK"] = str(WINK5)
