"""realify_plus.py: the extra realism pass, run from inside realify.py (RF_PLUS=1) just before the render.

Adds, on top of realify's PBR swap (low-poly geometry stays flat-shaded on purpose):
- Poly Haven PBR maps (box-projected): asphalt normal on all roads and decks, concrete on the flyovers, packed earth
  and worn concrete on the ground between houses.
- Mirror-like puddles on the roads (roughness 0.04), so lamps and tail lights reflect (Cycles traces them: real planar reflections).
- Volumetric light: street lamps become down-facing spot lights; the haze gets a height falloff, thick near the ground,
  so each lamp draws a soft cone and the distance fades into blue.
- A faint cool moon for soft shadows and a lifted sky.
Uses names defined in realify.py: bpy, M, N, L, lin, noise, mixc, mixf, step, NIGHT, MOOD, scn, Vector, c0.
"""
TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"   # the same files on both machines:
if not os.path.isdir(TEX):    # the Mac (and a PC without S:) uses the tools copy
    TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "blender-assets", "polyhaven", "textures").replace("\\", "/") + "/"


def _img(nt, name, non_color=False, scale=0.2, coord="Object"):
    im = bpy.data.images.load(TEX + name, check_existing=True)
    if non_color: im.colorspace_settings.name = "Non-Color"
    t = N(nt, "ShaderNodeTexImage", projection="BOX", projection_blend=0.3); t.image = im
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    tc = nt.nodes.new("ShaderNodeTexCoord"); L(nt, tc.outputs[coord], mp.inputs["Vector"]); L(nt, mp.outputs[0], t.inputs["Vector"])
    return t


def _bsdf(m):
    return [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"][0]


def _normal(m, name, strength, scale):
    nt = m.node_tree; bs = _bsdf(m)
    t = _img(nt, name, True, scale); nm = N(nt, "ShaderNodeNormalMap", Strength=strength)
    L(nt, t.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])


def _puddles(m):
    """sharpen the wet patches into mirrors: the roughness map-range of asphalt_into ends at 0.04"""
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["To Min"].default_value - 0.88) < 1e-3:
            n.inputs["To Max"].default_value = 0.04


# ---- roads and decks: asphalt grain + mirror puddles ----
for m in list(M):
    if m.name.startswith("ACV_road_") or m.name in ("ACV_junction_roads",):
        _normal(m, "asphalt_02_nor_gl_2k.jpg", 0.5, 0.18); _puddles(m)
if "ACV_flyovers" in M:
    m = M["ACV_flyovers"]; _puddles(m)
    nt = m.node_tree; bs = _bsdf(m)
    t = _img(nt, "concrete_wall_006_nor_gl_2k.jpg", True, 0.15); nm = N(nt, "ShaderNodeNormalMap", Strength=0.45)
    L(nt, t.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])
    # concrete colour variation from the real texture, folded into what realify built
    src = bs.inputs["Base Color"].links[0].from_socket
    d = _img(nt, "concrete_wall_006_diff_2k.jpg", False, 0.15)
    ov = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); ov.inputs[0].default_value = 0.4
    L(nt, src, ov.inputs[6]); L(nt, d.outputs["Color"], ov.inputs[7]); L(nt, ov.outputs[2], bs.inputs["Base Color"])

# ---- the ground between houses: packed earth and worn concrete lanes, damp, grey-brown (not red mud) ----
if "ACV_terrain" in M:
    m = M["ACV_terrain"]; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); L(nt, bs.outputs[0], out.inputs[0])
    g = _img(nt, "dry_ground_01_diff_2k.jpg", False, 0.08); cc = _img(nt, "concrete_floor_worn_001_diff_2k.jpg", False, 0.12)
    nz = noise(nt, 0.03, 5.0)
    mk = N(nt, "ShaderNodeMapRange", **{"From Min": 0.45, "From Max": 0.55}); L(nt, nz.outputs["Fac"], mk.inputs[0])
    mix = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, mk.outputs[0], mix.inputs[0]); L(nt, g.outputs["Color"], mix.inputs[6]); L(nt, cc.outputs["Color"], mix.inputs[7])
    dk = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dk.inputs[0].default_value = 1.0
    L(nt, mix.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = lin("#8A8070")
    _gr = float(os.environ.get("RF_GROUND_GREEN", "0.6"))
    if _gr > 0:   # vacant plots after the rains: weeds and grass in patches, red earth where it is bare (Bengaluru, by day)
        gz_ = noise(nt, 0.018, 6.0); gm_ = N(nt, "ShaderNodeMapRange", **{"From Min": 0.44, "From Max": 0.56}); L(nt, gz_.outputs["Fac"], gm_.inputs[0])
        gv_ = noise(nt, 0.35, 4.0); gc_ = N(nt, "ShaderNodeValToRGB"); L(nt, gv_.outputs["Fac"], gc_.inputs[0])
        gc_.color_ramp.elements[0].color = lin("#4A6330"); gc_.color_ramp.elements[1].color = lin("#6E7F3C")
        rz_ = noise(nt, 0.05, 5.0); rm_ = N(nt, "ShaderNodeMapRange", **{"From Min": 0.55, "From Max": 0.62}); L(nt, rz_.outputs["Fac"], rm_.inputs[0])
        rd_ = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); rd_.inputs[0].default_value = 1.0
        L(nt, mix.outputs[2], rd_.inputs[6]); rd_.inputs[7].default_value = lin("#A8674A")
        e1 = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, rm_.outputs[0], e1.inputs[0]); L(nt, dk.outputs[2], e1.inputs[6]); L(nt, rd_.outputs[2], e1.inputs[7])
        gm2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, gm_.outputs[0], gm2.inputs[0]); gm2.inputs[1].default_value = _gr
        e2 = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, gm2.outputs[0], e2.inputs[0]); L(nt, e1.outputs[2], e2.inputs[6]); L(nt, gc_.outputs[0], e2.inputs[7])
        L(nt, e2.outputs[2], bs.inputs["Base Color"])
    wn = noise(nt, 0.06, 6.0)
    wr = N(nt, "ShaderNodeMapRange", **{"From Min": 0.5, "From Max": 0.6, "To Min": 0.9, "To Max": 0.25}); L(nt, wn.outputs["Fac"], wr.inputs[0])
    L(nt, wr.outputs[0], bs.inputs["Roughness"])
    nrm = _img(nt, "dry_ground_01_nor_gl_2k.jpg", True, 0.08); nm = N(nt, "ShaderNodeNormalMap", Strength=0.6)
    L(nt, nrm.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])

# ---- the OSM buildings: real-size windows with dark glass, plaster walls in Bengaluru colours, lit shops near main roads ----
# (replaces the Living Terrain facade tiles, whose small drawn windows read as graph paper up close)

# Bengaluru's wall colours, window lights and signs (user, 2 Jan evening: "All the buildings have same colors...
# A mix of light colors please, more natural yet pretty."); never pink in a light (Principles/12)
WALLPAL = [(0.0, "#EFE6D2"), (0.1, "#F3F1EC"), (0.18, "#E6D08A"), (0.26, "#A9D3B0"), (0.34, "#93BEDF"), (0.42, "#E8A47E"),
           (0.5, "#F0DDA6"), (0.57, "#C9B6DE"), (0.64, "#DDA98F"), (0.71, "#BFD98E"), (0.78, "#D7D5CF"), (0.84, "#C8795A"),
           (0.9, "#7FB9B0"), (0.95, "#EDC860")]
WINPAL = [(0.0, "#FFB46A"), (0.3, "#FFD9A3"), (0.55, "#FFF3DE"), (0.7, "#DDEBFF"), (0.9, "#C4F2E4")]
SIGNPAL = [(0.0, "#D8262E"), (0.14, "#F2C230"), (0.28, "#2E8B57"), (0.42, "#F4F1E8"), (0.56, "#1F6FB8"), (0.7, "#E86A1C"), (0.84, "#24C6D8")]
TUBEPAL = [(0.0, "#B8FFEA"), (0.5, "#E8F4FF"), (0.8, "#FFD9A0")]
SHOPPAL = [(0.0, "#FFD6A0"), (0.3, "#FFF1DC"), (0.55, "#EAF3FF"), (0.8, "#DFFFF2"), (0.92, "#FFC27A")]   # shops: warm, tubes, CFL
ACCPAL = [(0.0, "#3DB8FF"), (0.22, "#2FE0C0"), (0.42, "#FFC45C"), (0.6, "#EAF4FF"), (0.75, "#FF9A3C"), (0.88, "#6FE38A")]


def _reramp(r, stops):
    el = r.color_ramp.elements
    while len(el) > 1: el.remove(el[-1])
    el[0].position, el[0].color = stops[0][0], lin(stops[0][1])
    for p_, c_ in stops[1:]:
        e_ = el.new(p_); e_.color = lin(c_)
    r.color_ramp.interpolation = "CONSTANT"


def _bld_heights():
    """per-vertex building height "bh" (each building is one mesh island); low sheds and walls lose their shop flag"""
    o = bpy.data.objects.get("ACV_buildings")
    if not o or "zb" not in o.data.attributes: return False
    me = o.data; nv = len(me.vertices)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); z = co[2::3]
    ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev); a, b = ev[0::2], ev[1::2]
    lab = np.arange(nv, dtype=np.int64)
    for _ in range(80):
        m_ = np.minimum(lab[a], lab[b]); new = lab.copy(); np.minimum.at(new, a, m_); np.minimum.at(new, b, m_); new = new[new]
        if np.array_equal(new, lab): break
        lab = new
    top = np.full(nv, -1e9, np.float32); np.maximum.at(top, lab, z)
    zb_ = np.empty(nv, np.float32); me.attributes["zb"].data.foreach_get("value", zb_)
    # a base sunk below the ground (a building on a slope or in a dip) put its shop and sign band at the ground line:
    # count floors, shops and signs from the real ground under each building
    t_ = bpy.data.objects.get("ACV_terrain")
    if t_:
        from mathutils.bvhtree import BVHTree
        tb_ = BVHTree.FromObject(t_, bpy.context.evaluated_depsgraph_get()); ti_ = t_.matrix_world.inverted(); tw_ = t_.matrix_world
        cnt = np.bincount(lab, minlength=nv).astype(np.float64)
        cx = np.bincount(lab, weights=co[0::3].astype(np.float64), minlength=nv); cy = np.bincount(lab, weights=co[1::3].astype(np.float64), minlength=nv)
        mw_ = o.matrix_world; zbi = np.zeros(nv, np.float32); zbi[lab] = zb_; nfix = 0; down = ti_.to_3x3() @ Vector((0, 0, -1))
        for r_ in np.nonzero(cnt)[0]:
            p_ = mw_ @ Vector((cx[r_] / cnt[r_], cy[r_] / cnt[r_], 0.0))
            h_ = tb_.ray_cast(ti_ @ Vector((p_.x, p_.y, 900.0)), down)
            if h_[0] is None: continue
            gz = (tw_ @ h_[0]).z - mw_.translation.z
            if gz > zbi[r_] + 0.3: zbi[r_] = gz - 0.1; nfix += 1
        zb_ = zbi[lab]; me.attributes["zb"].data.foreach_set("value", zb_)
        print("realify_plus: building bases lifted to the real ground", nfix, flush=True)
    bh = (top[lab] - zb_).astype(np.float32)
    at_ = me.attributes.get("bh") or me.attributes.new("bh", "FLOAT", "POINT"); at_.data.foreach_set("value", bh)
    if "shop" in me.attributes:
        sh = np.empty(nv, np.float32); me.attributes["shop"].data.foreach_get("value", sh)
        sh[bh < 5.5] = 0.0; me.attributes["shop"].data.foreach_set("value", sh)
    print("realify_plus: building heights, islands", len(np.unique(lab)), "low (no shop)", int((bh < 5.5).sum()), flush=True)
    # IT parks (user, 2 Jan 2027: "Show the IT in those blue window pane (Glass) buildings"): every building whose middle is inside a
    # real campus outline (OSM landuse=commercial, lpcity/data/it_parks_<view>.json, RF_ITP=<file>) or near a Google pin becomes fk 4
    itf_ = os.environ.get("RF_ITP", "")
    if itf_ and os.path.exists(itf_) and "fk" in me.attributes:
        import json as _js; J_ = _js.load(open(itf_, encoding="utf-8")); mw_ = o.matrix_world
        cnt_ = np.bincount(lab, minlength=nv).astype(np.float64); roots = np.nonzero(cnt_)[0]
        X_ = co[0::3].astype(np.float64) + mw_.translation.x; Y_ = co[1::3].astype(np.float64) + mw_.translation.y
        cx_ = (np.bincount(lab, weights=X_, minlength=nv)[roots] / cnt_[roots]); cy_ = (np.bincount(lab, weights=Y_, minlength=nv)[roots] / cnt_[roots])
        x0_ = np.full(nv, 1e9); x1_ = np.full(nv, -1e9); y0_ = np.full(nv, 1e9); y1_ = np.full(nv, -1e9)
        np.minimum.at(x0_, lab, X_); np.maximum.at(x1_, lab, X_); np.minimum.at(y0_, lab, Y_); np.maximum.at(y1_, lab, Y_)
        area_ = ((x1_ - x0_) * (y1_ - y0_))[roots]; hr_ = top[roots] - zbi[roots] if t_ else top[roots] - zb_[roots]
        hit = np.zeros(len(roots), bool)
        for pk in J_.get("parks", []):
            P = np.asarray(pk["poly"], np.float64); m_ = (cx_ > P[:, 0].min()) & (cx_ < P[:, 0].max()) & (cy_ > P[:, 1].min()) & (cy_ < P[:, 1].max())
            if not m_.any(): continue
            px, py = cx_[m_], cy_[m_]; ins = np.zeros(len(px), bool)
            for (a1, b1), (a2, b2) in zip(P, np.roll(P, -1, 0)):
                ins ^= ((b1 > py) != (b2 > py)) & (px < (a2 - a1) * (py - b1) / (b2 - b1 + 1e-12) + a1)
            idx = np.nonzero(m_)[0][ins]; hit[idx[hr_[idx] > 7.0]] = True              # a guard hut or a shed stays as it is
        for pn in J_.get("pins", []):
            d_ = np.hypot(cx_ - pn["at"][0], cy_ - pn["at"][1])
            hit |= (d_ < pn["r"]) & (area_ > pn.get("min_area", 1500)) & (hr_ > pn.get("min_h", 18))
        isit = np.zeros(nv, bool); isit[roots[hit]] = True
        fk_ = np.empty(nv, np.float32); me.attributes["fk"].data.foreach_get("value", fk_); fk_[isit[lab]] = 4.0
        me.attributes["fk"].data.foreach_set("value", fk_); globals()["_ITP_N"] = int(hit.sum())
        print("realify_plus: IT-park buildings (blue glass)", int(hit.sum()), "from", len(J_.get("parks", [])), "outlines", flush=True)
    return True


if "ACV_bld" in M and os.environ.get("RF_BLD", "1") == "1":
    _ITP_N = 0
    _has_bh = _bld_heights()
    m = M["ACV_bld"]; nt, bs, _ = new_nodes(m)

    def A_(name, out="Fac"):
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = "GEOMETRY"; return a.outputs[out]

    def MM(op, a, b=None):
        n_ = N(nt, "ShaderNodeMath", operation=op)
        for i, s_ in enumerate((a, b)):
            if s_ is None: continue
            if isinstance(s_, (int, float)): n_.inputs[i].default_value = float(s_)
            else: L(nt, s_, n_.inputs[i])
        return n_.outputs[0]

    def band(s_, a, b): return MM("MULTIPLY", MM("GREATER_THAN", s_, a), MM("LESS_THAN", s_, b))
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sp.inputs[0])
    sn = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Normal"], sn.inputs[0])
    cr = N(nt, "ShaderNodeVectorMath", operation="CROSS_PRODUCT"); L(nt, geo.outputs["Normal"], cr.inputs[0]); cr.inputs[1].default_value = (0, 0, 1)
    nr = N(nt, "ShaderNodeVectorMath", operation="NORMALIZE"); L(nt, cr.outputs[0], nr.inputs[0])
    dt = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(nt, geo.outputs["Position"], dt.inputs[0]); L(nt, nr.outputs[0], dt.inputs[1])
    fk, zb, shop, prop = A_("fk"), A_("zb"), A_("shop"), A_("prop"); col = A_("col", "Color")
    zr = MM("SUBTRACT", sp.outputs["Z"], zb)
    vert = MM("LESS_THAN", MM("ABSOLUTE", sn.outputs["Z"]), 0.3)
    roof = MM("GREATER_THAN", sn.outputs["Z"], 0.6)
    office = band(fk, 1.5, 2.5); tower = MM("GREATER_THAN", fk, 2.5)
    bay = MM("SUBTRACT", 3.0, MM("MULTIPLY", office, 1.5))
    u = MM("DIVIDE", dt.outputs["Value"], bay); v = MM("DIVIDE", zr, 3.1)
    fu, fv = MM("FRACT", u), MM("FRACT", v)
    wres = MM("MULTIPLY", band(fu, 0.26, 0.74), band(fv, 0.30, 0.80))
    woff = MM("MULTIPLY", band(fu, 0.05, 0.95), band(fv, 0.16, 0.84))
    wsel = mixf(nt, office, wres, woff)
    shopfl = MM("MULTIPLY", MM("MULTIPLY", MM("GREATER_THAN", shop, 0.5), MM("LESS_THAN", zr, 3.1)), vert)
    noprop = MM("LESS_THAN", prop, 0.5)
    win = MM("MULTIPLY", MM("MULTIPLY", MM("MULTIPLY", vert, wsel), MM("SUBTRACT", 1.0, shopfl)), MM("MULTIPLY", MM("GREATER_THAN", zr, 0.6), noprop))
    if _has_bh:   # no windows on walls and sheds under 2.8 m, none in the top 0.9 m (the parapet)
        bh = A_("bh")
        win = MM("MULTIPLY", win, MM("MULTIPLY", MM("GREATER_THAN", bh, 2.8), MM("LESS_THAN", zr, MM("SUBTRACT", bh, 0.9))))
    # one random number per building (its ground level and tone differ from its neighbours')
    sc = N(nt, "ShaderNodeSeparateColor"); L(nt, col, sc.inputs[0])
    bv = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("MULTIPLY", zb, 1.731), bv.inputs[0]); L(nt, MM("MULTIPLY", sc.outputs[0], 13.7), bv.inputs[1]); L(nt, MM("MULTIPLY", sc.outputs[2], 7.9), bv.inputs[2])
    bw = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, bv.outputs[0], bw.inputs["Vector"]); br = bw.outputs["Value"]
    bo = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, bv.outputs[0], bo.inputs[0]); bo.inputs[1].default_value = (0.51, 0.23, 0.77)
    bw2 = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, bo.outputs[0], bw2.inputs["Vector"]); br2 = bw2.outputs["Value"]
    pal = ramp(nt, br, WALLPAL, "CONSTANT")
    tpal = ramp(nt, br, [(0.0, "#ECEAE4"), (0.35, "#DCD8CF"), (0.6, "#E6DED0"), (0.8, "#C9CDD0")], "CONSTANT")
    wallc = mixc(nt, tower, pal.outputs[0], tpal.outputs[0]); wallc = mixc(nt, office, wallc, lin("#AEB3B6"))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.14, 0.14, 0.035); L(nt, tc.outputs["Object"], mp.inputs["Vector"])
    st = N(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=3.0); L(nt, mp.outputs[0], st.inputs["Vector"])
    stain = ramp(nt, st.outputs["Fac"], [(0.55, "#FFFFFF"), (0.78, "#A39D92")])
    sm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); sm.inputs[0].default_value = 0.55
    L(nt, wallc, sm.inputs[6]); L(nt, stain.outputs[0], sm.inputs[7])
    pl = _img(nt, "white_plaster_02_diff_2k.jpg", False, 0.25)
    po = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); po.inputs[0].default_value = 0.3
    L(nt, sm.outputs[2], po.inputs[6]); L(nt, pl.outputs["Color"], po.inputs[7])
    glass = mixc(nt, office, lin("#161B20"), lin("#24343E"))
    basec = mixc(nt, win, po.outputs[2], glass)
    # shops bay by bay (an opening per bay, a pillar between, 70 % open) and a flex board per 2 bays (70 % of them),
    # not one glowing band along the whole building
    byn = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("FLOOR", u), byn.inputs[0]); L(nt, zb, byn.inputs[1]); byn.inputs[2].default_value = 3.3
    byw = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, byn.outputs[0], byw.inputs["Vector"])
    ub = MM("DIVIDE", u, 2.0)
    bdn = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("FLOOR", ub), bdn.inputs[0]); L(nt, zb, bdn.inputs[1]); L(nt, br, bdn.inputs[2])
    bdw = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, bdn.outputs[0], bdw.inputs["Vector"]); bn = bdw.outputs["Value"]
    shopin = MM("MULTIPLY", MM("MULTIPLY", shopfl, band(zr, 0.25, 2.55)), MM("MULTIPLY", band(fu, 0.08, 0.92), MM("GREATER_THAN", byw.outputs["Value"], 0.3)))
    signb = MM("MULTIPLY", MM("MULTIPLY", shopfl, band(zr, 2.65, 3.15)), MM("MULTIPLY", band(MM("FRACT", ub), 0.06, 0.94), MM("GREATER_THAN", bn, 0.3)))
    spal = ramp(nt, bn, [(0.0, "#D8262E"), (0.12, "#F2C230"), (0.25, "#2E8B57"), (0.37, "#F4F1E8"), (0.5, "#1F6FB8"), (0.62, "#E86A1C"),
                          (0.75, "#24C6D8"), (0.87, "#19A7A0")], "CONSTANT")
    spm = N(nt, "ShaderNodeMix", data_type="RGBA"); spm.inputs[0].default_value = 0.35                 # backlit flex: bright, a little pale
    L(nt, spal.outputs[0], spm.inputs[6]); spm.inputs[7].default_value = lin("#FFF6E8"); spc = spm.outputs[2]
    basec = mixc(nt, shopin, basec, lin("#D9BE98")); basec = mixc(nt, signb, basec, spc)
    rn = noise(nt, 0.25, 5.0)
    rc_ = ramp(nt, rn.outputs["Fac"], [(0.35, "#77746D"), (0.55, "#8F8B83"), (0.75, "#A29D93")])
    rcol = mixc(nt, MM("GREATER_THAN", br2, 0.7), rc_.outputs[0], lin("#D2D0C9"))
    cc = _img(nt, "concrete_floor_worn_001_diff_2k.jpg", False, 0.12)
    ro_ = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); ro_.inputs[0].default_value = 0.7
    L(nt, rcol, ro_.inputs[6]); L(nt, cc.outputs["Color"], ro_.inputs[7])
    basec = mixc(nt, roof, basec, ro_.outputs[2])
    basec = mixc(nt, MM("LESS_THAN", noprop, 0.5), basec, col)          # landmarks keep their own colour
    if NIGHT:
        dm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dm.inputs[0].default_value = 1.0
        L(nt, basec, dm.inputs[6]); dm.inputs[7].default_value = (0.78, 0.78, 0.78, 1); basec = dm.outputs[2]
    itp = MM("GREATER_THAN", fk, 3.5)
    if _ITP_N:
        flr = float(os.environ.get("RF_ITP_FLOOR", "4.0"))
        band_f = MM("LESS_THAN", MM("FRACT", MM("DIVIDE", zr, flr)), 0.09)          # the floor edge: a 0.36 m silver spandrel
        band_m = MM("LESS_THAN", MM("FRACT", MM("DIVIDE", dt.outputs["Value"], 1.5)), 0.045)   # a mullion every 1.5 m
        frame = MM("MINIMUM", MM("ADD", band_f, band_m), 1.0)
        if _has_bh: frame = MM("MINIMUM", MM("ADD", frame, MM("GREATER_THAN", zr, MM("SUBTRACT", bh, 0.7))), 1.0)   # the parapet
        itv = MM("MULTIPLY", itp, vert); itg = MM("MULTIPLY", itv, MM("SUBTRACT", 1.0, frame)); itf = MM("MULTIPLY", itv, frame)
        gpal = ramp(nt, br, [(0.0, "#2F7DC4"), (0.3, "#3B8ED2"), (0.55, "#2A9AA6"), (0.75, "#4C8AC0"), (0.9, "#2B6FB5")], "CONSTANT")   # blue, some teal (Ecospace)
        basec = mixc(nt, itg, basec, gpal.outputs[0]); basec = mixc(nt, itf, basec, lin("#D5DADE"))
    L(nt, basec, bs.inputs["Base Color"])
    pn = _img(nt, "white_plaster_02_nor_gl_2k.jpg", True, 0.25); nm_ = N(nt, "ShaderNodeNormalMap", Strength=0.3)
    L(nt, pn.outputs["Color"], nm_.inputs["Color"]); L(nt, nm_.outputs[0], bs.inputs["Normal"])
    L(nt, mixf(nt, win, 0.85, 0.07), bs.inputs["Roughness"]); bs.inputs["Specular IOR Level"].default_value = 0.5
    if _ITP_N:   # the glass is a tinted mirror (metallic: the sky comes back blue), the frame satin aluminium
        L(nt, mixf(nt, itf, mixf(nt, itg, mixf(nt, win, 0.85, 0.07), float(os.environ.get("RF_ITP_R", "0.05"))), 0.3), bs.inputs["Roughness"])
        L(nt, MM("ADD", MM("MULTIPLY", itg, float(os.environ.get("RF_ITP_MET", "0.7"))), MM("MULTIPLY", itf, 0.5)), bs.inputs["Metallic"])
    cm = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("FLOOR", u), cm.inputs[0]); L(nt, MM("FLOOR", v), cm.inputs[1]); L(nt, zb, cm.inputs[2])
    w1 = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, cm.outputs[0], w1.inputs["Vector"])
    co = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, cm.outputs[0], co.inputs[0]); co.inputs[1].default_value = (0.37, 0.71, 0.13)
    w2 = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, co.outputs[0], w2.inputs["Vector"])
    lit = MM("MULTIPLY", win, MM("GREATER_THAN", w1.outputs["Value"], mixf(nt, office, 0.78, 0.7)))
    wc_ = ramp(nt, w2.outputs["Value"], WINPAL, "CONSTANT")
    ofc = ramp(nt, br2, [(0.0, "#E6F0FF"), (0.45, "#C8F3EA"), (0.75, "#FFE7C4")], "CONSTANT")   # offices: cool, teal or warm
    ec = mixc(nt, office, wc_.outputs[0], ofc.outputs[0]); ec = mixc(nt, shopin, ec, ramp(nt, MM("FRACT", MM("MULTIPLY", byw.outputs["Value"], 5.13)), SHOPPAL, "CONSTANT").outputs[0]); ec = mixc(nt, signb, ec, spc)
    L(nt, ec, bs.inputs["Emission Color"])
    if NIGHT:
        es = MM("MULTIPLY", MM("MULTIPLY", lit, MM("ADD", 1.2, MM("MULTIPLY", w2.outputs["Value"], 1.2))), mixf(nt, office, 1.0, 0.6))
        es = MM("ADD", es, MM("ADD", MM("MULTIPLY", shopin, MM("MULTIPLY", MM("GREATER_THAN", br2, 0.15), 2.2)), MM("MULTIPLY", signb, 1.3)))
        if _has_bh and os.environ.get("RF_CROWNS", "1") == "1":         # LED strips round the crowns of 4 in 10 tall buildings
            crn = MM("MULTIPLY", MM("MULTIPLY", vert, band(zr, MM("SUBTRACT", bh, 0.75), MM("SUBTRACT", bh, 0.3))),
                     MM("MULTIPLY", MM("GREATER_THAN", bh, float(os.environ.get("RF_CROWN_H", "30"))), MM("LESS_THAN", br2, 0.5)))
            acc = ramp(nt, MM("FRACT", MM("ADD", MM("MULTIPLY", br, 7.31), MM("MULTIPLY", br2, 3.17))), ACCPAL, "CONSTANT")
            L(nt, mixc(nt, crn, ec, acc.outputs[0]), bs.inputs["Emission Color"])
            es = MM("ADD", es, MM("MULTIPLY", crn, float(os.environ.get("RF_CROWN_E", "5"))))
        if _ITP_N:
            fcell = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("FLOOR", MM("DIVIDE", zr, flr)), fcell.inputs[0])
            L(nt, MM("FLOOR", MM("DIVIDE", dt.outputs["Value"], float(os.environ.get("RF_ITP_CELL", "48")))), fcell.inputs[1])   # a lit stretch of a whole floor, not 9 m squares (read as pixels, 2 Jan); L(nt, zb, fcell.inputs[2])
            fw = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, fcell.outputs[0], fw.inputs["Vector"])
            litf = MM("MULTIPLY", itg, MM("GREATER_THAN", fw.outputs["Value"], float(os.environ.get("RF_ITP_DARK", "0.3"))))
            ofi = ramp(nt, fw.outputs["Value"], [(0.0, "#5E9BEA"), (0.5, "#7FB2F0"), (0.9, "#FFD9A8")], "CONSTANT")   # office light through blue glass, a few warm floors
            cur_ = bs.inputs["Emission Color"].links[0].from_socket
            L(nt, mixc(nt, litf, mixc(nt, itg, cur_, lin("#3E74C8")), ofi.outputs[0]), bs.inputs["Emission Color"])
            es = MM("ADD", MM("MULTIPLY", es, MM("SUBTRACT", 1.0, itv)), MM("MULTIPLY", litf, float(os.environ.get("RF_ITP_E", "0.9"))))
            es = MM("ADD", es, MM("MULTIPLY", MM("SUBTRACT", itg, litf), float(os.environ.get("RF_ITP_BASE", "0.12"))))   # the dark floors still read as blue glass
        L(nt, es, bs.inputs["Emission Strength"])
    print("realify_plus: OSM buildings re-dressed", flush=True)

# ---- the filled houses (made by city_fill before 2 Jan v3b): the same broad, faint stains and lighter plaster ----
if "ACV_fill_houses" in M:
    for n in M["ACV_fill_houses"].node_tree.nodes:
        if n.bl_idname == "ShaderNodeMapping" and abs(n.inputs["Scale"].default_value[2] - 0.07) < 1e-4:
            n.inputs["Scale"].default_value = (0.14, 0.14, 0.035)
        elif n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["From Min"].default_value - 0.42) < 1e-4 and abs(n.inputs["To Max"].default_value - 0.6) < 1e-4:
            n.inputs["From Min"].default_value = 0.55; n.inputs["From Max"].default_value = 0.78; n.inputs["To Max"].default_value = 0.8
        elif n.bl_idname == "ShaderNodeMix" and n.blend_type == "OVERLAY" and abs(n.inputs[0].default_value - 0.5) < 1e-4:
            n.inputs[0].default_value = 0.3
        elif n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and n.inputs[0].is_linked and not n.inputs[1].is_linked \
                and abs(n.inputs[1].default_value - 3.0) < 1e-6:
            n.inputs[1].default_value = 1.3                                   # the shop signs: lit boards, not neon

# ---- the filled houses in Bengaluru's wall colours, signs without pink, balcony tubes teal, white or warm ----
if "ACV_fill_houses" in M and os.environ.get("RF_COLOURS", "1") == "1":
    _nt = M["ACV_fill_houses"].node_tree
    _att = next((n for n in _nt.nodes if n.bl_idname == "ShaderNodeAttribute" and n.attribute_name == "hc"), None)
    _hzn = next((n for n in _nt.nodes if n.bl_idname == "ShaderNodeAttribute" and n.attribute_name == "hz"), None)
    if _att and _hzn:
        _outs = [l for l in _nt.links if l.from_node == _att and l.from_socket.name == "Color"]; _to = [l.to_socket for l in _outs]
        _sp = _nt.nodes.new("ShaderNodeSeparateColor"); L(_nt, _att.outputs["Color"], _sp.inputs[0])
        _cv = _nt.nodes.new("ShaderNodeCombineXYZ")
        _wn = _nt.nodes.new("ShaderNodeTexWhiteNoise"); _wn.noise_dimensions = "3D"; L(_nt, _cv.outputs[0], _wn.inputs["Vector"])

        def _M(op, a, b=0.0):
            n_ = _nt.nodes.new("ShaderNodeMath"); n_.operation = op
            for i_, s_ in enumerate((a, b)):
                if isinstance(s_, (int, float)): n_.inputs[i_].default_value = float(s_)
                else: L(_nt, s_, n_.inputs[i_])
            return n_.outputs[0]

        def _is(c_): return _M("LESS_THAN", _M("ABSOLUTE", _M("SUBTRACT", _att.outputs["Alpha"], c_)), 0.024)
        L(_nt, _M("MULTIPLY", _sp.outputs[0], 13.7), _cv.inputs[0]); L(_nt, _M("MULTIPLY", _sp.outputs[1], 7.9), _cv.inputs[1])
        L(_nt, _M("MULTIPLY", _hzn.outputs["Fac"], 1.731), _cv.inputs[2])
        _h = _wn.outputs["Value"]
        _c = mixc(_nt, _M("MAXIMUM", _is(1.0), _is(0.5)), _att.outputs["Color"], ramp(_nt, _h, WALLPAL, "CONSTANT").outputs[0])
        _c = mixc(_nt, _is(0.8), _c, ramp(_nt, _M("FRACT", _M("MULTIPLY", _h, 7.31)), SIGNPAL, "CONSTANT").outputs[0])
        for l in _outs: _nt.links.remove(l)
        for s_ in _to: L(_nt, _c, s_)
        _sw = lin("#FFD6A0"); _ns = 0
        for n in list(_nt.nodes):                                        # the shops: warm, white tubes or CFL, one kind per house
            if n.bl_idname == "ShaderNodeMix" and n.data_type == "RGBA" and not n.inputs[7].is_linked and \
                    all(abs(n.inputs[7].default_value[k] - _sw[k]) < 2e-3 for k in range(3)):
                L(_nt, ramp(_nt, _M("FRACT", _M("MULTIPLY", _h, 3.17)), SHOPPAL, "CONSTANT").outputs[0], n.inputs[7]); _ns += 1
        _bk = float(os.environ.get("RF_BLIGHT_K", "1.0"))
        for n in _nt.nodes:                                              # tube lights and lane-lamp heads brighter
            if _bk != 1.0 and n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and not n.inputs[1].is_linked \
                    and abs(n.inputs[1].default_value - 16.0) < 1e-6:
                n.inputs[1].default_value = 16.0 * _bk
        print("realify_plus: shop colour mixes", _ns, flush=True)
        _o = lin("#FFB870"); _nr = 0
        for n in _nt.nodes:                                              # the window lights: the same mix as the OSM buildings
            if n.bl_idname == "ShaderNodeValToRGB" and len(n.color_ramp.elements) == 3 and \
                    all(abs(n.color_ramp.elements[0].color[k] - _o[k]) < 2e-3 for k in range(3)):
                _reramp(n, WINPAL); _nr += 1
        print("realify_plus: fill houses recoloured, window ramps", _nr, flush=True)

# ---- trees: a lighter, warmer green, so lamps and wet leaves pick them out ----
if "ACV_fill_trees" in M:
    m = M["ACV_fill_trees"]; nt = m.node_tree; bs = _bsdf(m)
    if bs.inputs["Base Color"].links:
        hs = N(nt, "ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.485; hs.inputs["Saturation"].default_value = 1.05
        hs.inputs["Value"].default_value = float(os.environ.get("RF_TREE_V", "1.4"))
        L(nt, bs.inputs["Base Color"].links[0].from_socket, hs.inputs["Color"]); L(nt, hs.outputs[0], bs.inputs["Base Color"])


# ---- ambient occlusion: contact shadows at wall feet, corners and under parapets (grime-AO on the base colour) ----
def _ao(m, dist, amt, samples=6):
    nt = m.node_tree
    for bs in [n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"]:
        inp = bs.inputs["Base Color"]
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = samples; ao.inputs["Distance"].default_value = dist
        mr = N(nt, "ShaderNodeMapRange", **{"To Min": 1.0 - amt, "To Max": 1.0}); L(nt, ao.outputs["AO"], mr.inputs[0])
        cg = N(nt, "ShaderNodeCombineColor")
        for k in range(3): L(nt, mr.outputs[0], cg.inputs[k])
        mx = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); mx.inputs[0].default_value = 1.0
        if inp.links: L(nt, inp.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = inp.default_value
        L(nt, cg.outputs[0], mx.inputs[7]); L(nt, mx.outputs[2], inp)


if os.environ.get("RF_AO", "1") == "1":
    _aod = []
    for nm_, d_, a_ in (("ACV_bld", 1.5, 0.45), ("ACV_fill_houses", 1.2, 0.45), ("ACV_terrain", 2.0, 0.55)):
        if nm_ in M: _ao(M[nm_], d_, a_); _aod.append(nm_)
    print("realify_plus: AO contact shadows on", _aod, flush=True)

# ---- path tracing: enough bounces for wet reflections, the light tree for thousands of lamps, clamped fireflies ----
try:
    _c = scn.cycles
    _c.diffuse_bounces = 3; _c.glossy_bounces = 4; _c.transmission_bounces = 4; _c.transparent_max_bounces = 8
    _c.sample_clamp_indirect = 10.0; _c.blur_glossy = 0.5; _c.use_light_tree = True
    _c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; _c.denoising_prefilter = "ACCURATE"
except Exception as e:
    print("realify_plus: render settings", e, flush=True)

# ---- volumetric light: lamps as down-facing spots; haze thick near the ground ----
if NIGHT:
    sod = bpy.data.lights.new("sodium_spot", "SPOT"); sod.energy = 2200.0; sod.color = (1.0, 0.6, 0.27)
    sod.spot_size = math.radians(115); sod.spot_blend = 0.55; sod.shadow_soft_size = 0.12
    led = bpy.data.lights.new("led_spot", "SPOT"); led.energy = float(os.environ.get("RF_LED_SPOT_W", "1300")); led.color = (0.85, 0.92, 1.0)
    led.spot_size = math.radians(110); led.spot_blend = 0.5; led.shadow_soft_size = 0.1
    wled = bpy.data.lights.new("warm_spot", "SPOT"); wled.energy = 1500.0; wled.color = (1.0, 0.84, 0.62)   # warm-white LED
    wdeck = bpy.data.lights.new("warm_deck_spot", "SPOT"); wdeck.energy = led.energy; wdeck.color = (1.0, 0.84, 0.62)
    wdeck.spot_size = math.radians(110); wdeck.spot_blend = 0.5; wdeck.shadow_soft_size = 0.1
    wled.spot_size = math.radians(112); wled.spot_blend = 0.5; wled.shadow_soft_size = 0.1
    nl = 0
    for o in list(bpy.data.objects):
        if o.type != "LIGHT": continue
        dn_ = o.data.name
        if o.name.startswith("lamp_"):
            o.data = wled if dn_.startswith("warmled") else (led if dn_.startswith("coolled") else sod); o.rotation_euler = (0, 0, 0); nl += 1
        elif o.name.startswith("led_"): o.data = wdeck if dn_.startswith("ledwarm") else led; o.rotation_euler = (0, 0, 0); nl += 1
    print("realify_plus: spot lamps", nl, flush=True)
hz = bpy.data.materials.get("ACV_haze")
if hz:
    nt = hz.node_tree
    vp = [n for n in nt.nodes if n.bl_idname == "ShaderNodeVolumePrincipled"][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sp.inputs[0])
    zg = float(c0.z)
    d0 = N(nt, "ShaderNodeMath", operation="SUBTRACT"); L(nt, sp.outputs["Z"], d0.inputs[0]); d0.inputs[1].default_value = zg

    def _layer(scale_h, dens, add):
        a = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, d0.outputs[0], a.inputs[0]); a.inputs[1].default_value = -scale_h
        b = N(nt, "ShaderNodeMath", operation="EXPONENT"); L(nt, a.outputs[0], b.inputs[0])
        c = N(nt, "ShaderNodeMath", operation="MULTIPLY_ADD"); L(nt, b.outputs[0], c.inputs[0]); c.inputs[1].default_value = dens
        if isinstance(add, float): c.inputs[2].default_value = add
        else: L(nt, add, c.inputs[2])
        return c.outputs[0]
    _rain = os.environ.get("RF_RAIN") == "1"                                  # rain: wetter, thicker air near the ground
    hi = _layer(45.0, float(os.environ.get("RF_FOG", "0.0013" if _rain else "0.0009")), 0.00012)
    d3 = _layer(12.0, float(os.environ.get("RF_FOG_LOW", "0.0032" if _rain else "0.0015")), hi)
    d4 = N(nt, "ShaderNodeMath", operation="MINIMUM"); L(nt, d3, d4.inputs[0]); d4.inputs[1].default_value = 0.006
    L(nt, d4.outputs[0], vp.inputs["Density"])
    vp.inputs["Color"].default_value = lin("#A9B4C4" if NIGHT else ("#B4BCC6" if globals().get("RAINDAY") else ("#C9D2DB" if globals().get("WETDAY") else "#EADCC8")))
    try: vp.inputs["Anisotropy"].default_value = 0.2                       # near even: lamp cones show from a drone too
    except Exception: pass
    scn.cycles.volume_bounces = 1
    try:
        scn.cycles.volume_step_rate = 1.0; scn.cycles.volume_max_steps = 256
    except Exception: pass

# ---- lane lights over the lanes between houses near the aim (the OSM minor roads do not reach most of them) ----
if NIGHT and os.environ.get("RF_LANES", "1") == "1":
    dg_ = bpy.context.evaluated_depsgraph_get(); rl = random.Random(7)
    R_ = float(os.environ.get("RF_LANE_R", "520")); g_ = 24.0; K_ = int(R_ // g_)
    l_led = bpy.data.lights.new("lane2_led", "SPOT"); l_led.energy = 420.0; l_led.color = (0.88, 0.93, 1.0)
    l_sod = bpy.data.lights.new("lane2_sodium", "SPOT"); l_sod.energy = 600.0; l_sod.color = (1.0, 0.62, 0.3)
    l_wrm = bpy.data.lights.new("lane2_warmled", "SPOT"); l_wrm.energy = 450.0; l_wrm.color = (1.0, 0.84, 0.62)
    for ld in (l_led, l_sod, l_wrm): ld.spot_size = math.radians(125); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.15
    _mixL = os.environ.get("RF_LAMP_MIX", "0") == "1"; _hb = {0: [], 1: [], 2: []}

    def _ward(x, y):
        r_ = (((int(x // 220) * 73856093) ^ (int(y // 220) * 19349663)) % 1000) / 1000.0
        return 0 if r_ < 0.45 else (1 if r_ < 0.75 else 2)
    lc2 = bpy.data.collections.new("RF_lane_lights"); scn.collection.children.link(lc2)
    near_ = ("ACV_buildings", "ACV_fill_houses"); vs_, fs_ = [], []

    def _box(cx, cy, z0, sx, sy, z1):
        b = len(vs_)
        for zz in (z0, z1):
            for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs_.append((cx + dx * sx / 2, cy + dy * sy / 2, zz))
        fs_.extend([(b + 3, b + 2, b + 1, b), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5),
                    (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)])
    n2 = 0
    for i in range(-K_, K_ + 1):
        for j in range(-K_, K_ + 1):
            x, y = c0.x + i * g_ + rl.uniform(-5, 5), c0.y + j * g_ + rl.uniform(-5, 5)
            if math.hypot(x - c0.x, y - c0.y) > R_: continue
            h = scn.ray_cast(dg_, Vector((x, y, 400.0)), Vector((0, 0, -1)))
            if not h[0] or h[4].name != "ACV_terrain": continue
            z = h[1].z
            if not any((lambda r: r[0] and r[4].name in near_)(scn.ray_cast(dg_, Vector((x, y, z + 3.0)), Vector(d), distance=10.0))
                       for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): continue
            if _mixL:
                t_ = _ward(x, y); t_ = t_ if rl.random() < 0.8 else 2      # a ward's own kind, some newer white LEDs among them
            else:
                t_ = 0 if rl.random() < 0.25 else 2
            lo = bpy.data.objects.new("lane_%05d" % (20000 + n2), (l_sod, l_wrm, l_led)[t_]); lc2.objects.link(lo)
            lo.location = (x + 1.05, y, z + 6.7); n2 += 1
            _box(x, y, z, 0.14, 0.14, z + 7.0); _box(x + 0.55, y, z + 6.9, 1.1, 0.1, z + 7.0)
            if float(os.environ.get("RF_HEAD_E", "0")) > 0: _hb[t_].append((x, y, z))   # a glowing head, made below
            else: _box(x + 1.05, y, z + 6.78, 0.55, 0.25, z + 6.9)
    if n2:
        pme = bpy.data.meshes.new("RF_lane_poles"); pme.from_pydata(vs_, [], fs_); pme.update()
        pm_ = bpy.data.materials.new("RF_lane_poles"); pm_.use_nodes = True; pb = pm_.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = lin("#5E6164"); pb.inputs["Metallic"].default_value = 0.6; pb.inputs["Roughness"].default_value = 0.45
        pme.materials.append(pm_); po_ = bpy.data.objects.new("RF_lane_poles", pme); lc2.objects.link(po_)
        HE_ = float(os.environ.get("RF_HEAD_E", "0")) * float(os.environ.get("RF_LANE_HEAD_K", "0.8"))
        HS_ = float(os.environ.get("RF_HEAD_S", "1.0"))
        for t_, (nm_, hc_) in enumerate((("sodium", (1.0, 0.45, 0.12)), ("warmled", (1.0, 0.76, 0.46)), ("coolled", (0.78, 0.88, 1.0)))):
            if HE_ <= 0 or not _hb[t_]: continue
            vs_, fs_ = [], []
            for (x, y, z) in _hb[t_]: _box(x + 1.05, y, z + 6.78, 0.55 * HS_, 0.25 * HS_, z + 6.9)
            hm_ = bpy.data.meshes.new("RF_lane_heads_" + nm_); hm_.from_pydata(vs_, [], fs_); hm_.update()
            em_ = bpy.data.materials.new("RF_lane_head_" + nm_); em_.use_nodes = True; en_ = em_.node_tree
            for n_ in list(en_.nodes):
                if n_.bl_idname != "ShaderNodeOutputMaterial": en_.nodes.remove(n_)
            es_ = en_.nodes.new("ShaderNodeEmission"); es_.inputs["Color"].default_value = hc_ + (1.0,); es_.inputs["Strength"].default_value = HE_
            L(en_, es_.outputs[0], next(n_ for n_ in en_.nodes if n_.bl_idname == "ShaderNodeOutputMaterial").inputs["Surface"])
            hm_.materials.append(em_); ho_ = bpy.data.objects.new("RF_lane_heads_" + nm_, hm_); lc2.objects.link(ho_)
            ho_.visible_shadow = False
            print("realify_plus: lane lamp heads", nm_, len(_hb[t_]), flush=True)
    print("realify_plus: lane lights over the lanes", n2, flush=True)

# ---- shop light: every open shop front of the filled houses spills warm light onto the street in front ----
if NIGHT and os.environ.get("RF_SHOPLIGHT", "1") == "1" and "ACV_fill_houses" in bpy.data.objects:
    ho = bpy.data.objects["ACV_fill_houses"]; hm = ho.data; ns = 0
    if "hc" in hm.attributes and hm.attributes["hc"].domain == "FACE":
        dg_ = bpy.context.evaluated_depsgraph_get(); nf = len(hm.polygons)
        hc_ = np.empty(nf * 4, np.float32); hm.attributes["hc"].data.foreach_get("color", hc_); al = hc_[3::4]
        ce = np.empty(nf * 3, np.float32); hm.polygons.foreach_get("center", ce); ce = ce.reshape(-1, 3)
        nr = np.empty(nf * 3, np.float32); hm.polygons.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
        ar = np.empty(nf, np.float32); hm.polygons.foreach_get("area", ar)
        sel = (np.abs(al - 0.7) < 0.02) & (np.abs(nr[:, 2]) < 0.3) & (ar > 1.0)
        shl = bpy.data.lights.new("shop_spill", "POINT"); shl.energy = float(os.environ.get("RF_SHOP_W", "70")); shl.color = (1.0, 0.8, 0.56)
        shl.shadow_soft_size = 0.6
        scl = bpy.data.collections.new("RF_shop_lights"); scn.collection.children.link(scl)
        seen = set(); mw_ = ho.matrix_world; r3 = mw_.to_3x3()
        for p_, n_ in zip(ce[sel], nr[sel]):
            wp = mw_ @ Vector((float(p_[0]), float(p_[1]), float(p_[2])))
            if (wp - c0).length > 750: continue
            k_ = (round(wp.x / 2.0), round(wp.y / 2.0))
            if k_ in seen: continue
            wn = (r3 @ Vector((float(n_[0]), float(n_[1]), 0.0))).normalized()
            if scn.ray_cast(dg_, wp + wn * 0.05, wn, distance=1.3)[0]: continue      # the face looks into the house: not the front
            seen.add(k_)
            lo = bpy.data.objects.new("shop_%05d" % ns, shl); scl.objects.link(lo); lo.location = wp + wn * 1.1; ns += 1
    print("realify_plus: shop light spill", ns, flush=True)

# ---- light cones: a small soft volume under every street lamp near the aim (the haze alone is too thin to show them) ----
if NIGHT and os.environ.get("RF_CONES", "1") == "1":
    import bmesh as _bm
    H_, R0, R1 = 8.5, 0.25, 5.5
    cme = bpy.data.meshes.new("RF_cone"); b_ = _bm.new()
    _bm.ops.create_cone(b_, cap_ends=True, cap_tris=False, segments=12, radius1=R1, radius2=R0, depth=H_)
    for v_ in b_.verts: v_.co.z -= H_ / 2                     # the tip at the lamp (z = 0), the base 8.5 m below
    b_.to_mesh(cme); b_.free()
    vm = bpy.data.materials.new("RF_cone_vol"); vnt = vm.node_tree if vm.node_tree else None
    vm.use_nodes = True; vnt = vm.node_tree; vnt.nodes.clear()
    vo = vnt.nodes.new("ShaderNodeOutputMaterial"); vv = vnt.nodes.new("ShaderNodeVolumePrincipled")
    tco = vnt.nodes.new("ShaderNodeTexCoord"); sx_ = N(vnt, "ShaderNodeSeparateXYZ"); L(vnt, tco.outputs["Object"], sx_.inputs[0])
    def VM(op, a, b=None):
        n_ = N(vnt, "ShaderNodeMath", operation=op)
        for i, s_ in enumerate((a, b)):
            if s_ is None: continue
            if isinstance(s_, (int, float)): n_.inputs[i].default_value = float(s_)
            else: L(vnt, s_, n_.inputs[i])
        return n_.outputs[0]
    rr = VM("SQRT", VM("ADD", VM("MULTIPLY", sx_.outputs["X"], sx_.outputs["X"]), VM("MULTIPLY", sx_.outputs["Y"], sx_.outputs["Y"])))
    Rz = VM("SUBTRACT", R0, VM("MULTIPLY", sx_.outputs["Z"], (R1 - R0) / H_))          # cone radius at this height
    t_ = VM("MAXIMUM", VM("SUBTRACT", 1.0, VM("DIVIDE", rr, Rz)), 0.0)
    fade = VM("MINIMUM", VM("DIVIDE", VM("ADD", sx_.outputs["Z"], H_), 2.5), 1.0)       # thins out near the ground
    dens = VM("MULTIPLY", VM("MULTIPLY", VM("POWER", t_, 1.6), fade), float(os.environ.get("RF_CONE_D", "0.05" if os.environ.get("RF_RAIN") == "1" else "0.03")))
    L(vnt, dens, vv.inputs["Density"]); vv.inputs["Color"].default_value = (0.92, 0.94, 0.97, 1)
    try: vv.inputs["Anisotropy"].default_value = 0.3
    except Exception: pass
    L(vnt, vv.outputs[0], vo.inputs["Volume"]); cme.materials.append(vm)
    ccoll = bpy.data.collections.new("RF_cones"); scn.collection.children.link(ccoll)
    nc = 0
    for o in list(bpy.data.objects):
        if o.type != "LIGHT" or not o.name.startswith(("lamp_", "led_", "lane_")): continue
        p_ = o.matrix_world.translation
        if (p_ - c0).length > float(os.environ.get("RF_CONES_R", "800")): continue
        co_ = bpy.data.objects.new("cone_%04d" % nc, cme); ccoll.objects.link(co_); co_.location = p_; nc += 1
    print("realify_plus: light cones", nc, flush=True)
if NIGHT and os.environ.get("RF_CARS", "1") == "1":
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_cars.py"), encoding="utf-8").read())

# ---- a faint cool moon: soft shadows under trees and flyovers ----
if NIGHT:
    md = bpy.data.lights.new("moon", "SUN"); md.energy = 0.06; md.color = (0.7, 0.8, 1.0); md.angle = math.radians(3)
    mo = bpy.data.objects.new("moon", md); scn.collection.objects.link(mo); mo.rotation_euler = (math.radians(50), 0, math.radians(140))
# ---- windows, shops and signs a step darker than the roads (the subject gets the brightest light) ----
_wk = float(os.environ.get("RF_WIN_K", "1.0"))
if NIGHT and abs(_wk - 1.0) > 1e-6:
    _nw = 0
    for _mn in ("ACV_bld", "ACV_fill_houses"):
        _m = bpy.data.materials.get(_mn)
        if not (_m and _m.use_nodes): continue
        for _b in [n for n in _m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"]:
            _es = _b.inputs["Emission Strength"]
            if _es.is_linked:
                _src = _es.links[0].from_socket; _mm = _m.node_tree.nodes.new("ShaderNodeMath"); _mm.operation = "MULTIPLY"
                _m.node_tree.links.new(_src, _mm.inputs[0]); _mm.inputs[1].default_value = _wk; _m.node_tree.links.new(_mm.outputs[0], _es)
            else: _es.default_value *= _wk
            _nw += 1
    print("realify_plus: building lights x%.2f on %d shaders" % (_wk, _nw), flush=True)

if (NIGHT or globals().get("RAINDAY") or globals().get("WETDAY")) and os.environ.get("RF_RAIN") == "1":
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_rain.py"), encoding="utf-8").read())
print("realify_plus: done", flush=True)
