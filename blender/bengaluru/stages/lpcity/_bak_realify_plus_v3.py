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
TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"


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
    L(nt, dk.outputs[2], bs.inputs["Base Color"])
    wn = noise(nt, 0.06, 6.0)
    wr = N(nt, "ShaderNodeMapRange", **{"From Min": 0.5, "From Max": 0.6, "To Min": 0.9, "To Max": 0.25}); L(nt, wn.outputs["Fac"], wr.inputs[0])
    L(nt, wr.outputs[0], bs.inputs["Roughness"])
    nrm = _img(nt, "dry_ground_01_nor_gl_2k.jpg", True, 0.08); nm = N(nt, "ShaderNodeNormalMap", Strength=0.6)
    L(nt, nrm.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])

# ---- the OSM buildings: real-size windows with dark glass, plaster walls in Bengaluru colours, lit shops near main roads ----
# (replaces the Living Terrain facade tiles, whose small drawn windows read as graph paper up close)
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
    bh = (top[lab] - zb_).astype(np.float32)
    at_ = me.attributes.get("bh") or me.attributes.new("bh", "FLOAT", "POINT"); at_.data.foreach_set("value", bh)
    if "shop" in me.attributes:
        sh = np.empty(nv, np.float32); me.attributes["shop"].data.foreach_get("value", sh)
        sh[bh < 5.5] = 0.0; me.attributes["shop"].data.foreach_set("value", sh)
    print("realify_plus: building heights, islands", len(np.unique(lab)), "low (no shop)", int((bh < 5.5).sum()), flush=True)
    return True


if "ACV_bld" in M and os.environ.get("RF_BLD", "1") == "1":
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
    pal = ramp(nt, br, [(0.0, "#EDE3CF"), (0.14, "#F2EEE6"), (0.28, "#E8D9C0"), (0.38, "#EBCFC8"), (0.48, "#CFDDE6"), (0.57, "#F0D5B5"),
                        (0.65, "#D3E2CF"), (0.72, "#EEE2A8"), (0.79, "#D6D4CF"), (0.85, "#E3B4A0"), (0.9, "#D8CFE3"), (0.95, "#E7C55A")], "CONSTANT")
    tpal = ramp(nt, br, [(0.0, "#ECEAE4"), (0.35, "#DCD8CF"), (0.6, "#E6DED0"), (0.8, "#C9CDD0")], "CONSTANT")
    wallc = mixc(nt, tower, pal.outputs[0], tpal.outputs[0]); wallc = mixc(nt, office, wallc, lin("#AEB3B6"))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 0.5, 0.07); L(nt, tc.outputs["Object"], mp.inputs["Vector"])
    st = N(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=5.0); L(nt, mp.outputs[0], st.inputs["Vector"])
    stain = ramp(nt, st.outputs["Fac"], [(0.42, "#FFFFFF"), (0.68, "#9A9386")])
    sm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); sm.inputs[0].default_value = 0.8
    L(nt, wallc, sm.inputs[6]); L(nt, stain.outputs[0], sm.inputs[7])
    pl = _img(nt, "white_plaster_02_diff_2k.jpg", False, 0.25)
    po = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); po.inputs[0].default_value = 0.5
    L(nt, sm.outputs[2], po.inputs[6]); L(nt, pl.outputs["Color"], po.inputs[7])
    glass = mixc(nt, office, lin("#161B20"), lin("#24343E"))
    basec = mixc(nt, win, po.outputs[2], glass)
    shopin = MM("MULTIPLY", shopfl, band(zr, 0.25, 2.55)); signb = MM("MULTIPLY", shopfl, band(zr, 2.65, 3.1))
    spal = ramp(nt, br2, [(0.0, "#D8262E"), (0.12, "#F2C230"), (0.25, "#2E8B57"), (0.37, "#F4F1E8"), (0.5, "#1F6FB8"), (0.62, "#E86A1C"),
                          (0.75, "#E23C8E"), (0.87, "#19A7A0")], "CONSTANT")
    basec = mixc(nt, shopin, basec, lin("#D9BE98")); basec = mixc(nt, signb, basec, spal.outputs[0])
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
    L(nt, basec, bs.inputs["Base Color"])
    pn = _img(nt, "white_plaster_02_nor_gl_2k.jpg", True, 0.25); nm_ = N(nt, "ShaderNodeNormalMap", Strength=0.3)
    L(nt, pn.outputs["Color"], nm_.inputs["Color"]); L(nt, nm_.outputs[0], bs.inputs["Normal"])
    L(nt, mixf(nt, win, 0.85, 0.07), bs.inputs["Roughness"]); bs.inputs["Specular IOR Level"].default_value = 0.5
    cm = N(nt, "ShaderNodeCombineXYZ"); L(nt, MM("FLOOR", u), cm.inputs[0]); L(nt, MM("FLOOR", v), cm.inputs[1]); L(nt, zb, cm.inputs[2])
    w1 = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, cm.outputs[0], w1.inputs["Vector"])
    co = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, cm.outputs[0], co.inputs[0]); co.inputs[1].default_value = (0.37, 0.71, 0.13)
    w2 = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, co.outputs[0], w2.inputs["Vector"])
    lit = MM("MULTIPLY", win, MM("GREATER_THAN", w1.outputs["Value"], mixf(nt, office, 0.78, 0.7)))
    wc_ = ramp(nt, w2.outputs["Value"], [(0.0, "#FFB870"), (0.55, "#FFD9A8"), (0.86, "#E0ECFF")], "CONSTANT")
    ec = mixc(nt, office, wc_.outputs[0], lin("#E6F0FF")); ec = mixc(nt, shopin, ec, lin("#FFD6A0")); ec = mixc(nt, signb, ec, spal.outputs[0])
    L(nt, ec, bs.inputs["Emission Color"])
    if NIGHT:
        es = MM("MULTIPLY", MM("MULTIPLY", lit, MM("ADD", 1.2, MM("MULTIPLY", w2.outputs["Value"], 1.2))), mixf(nt, office, 1.0, 0.6))
        es = MM("ADD", es, MM("ADD", MM("MULTIPLY", shopin, MM("MULTIPLY", MM("GREATER_THAN", br2, 0.15), 2.2)), MM("MULTIPLY", signb, 3.0)))
        L(nt, es, bs.inputs["Emission Strength"])
    print("realify_plus: OSM buildings re-dressed", flush=True)

# ---- volumetric light: lamps as down-facing spots; haze thick near the ground ----
if NIGHT:
    sod = bpy.data.lights.new("sodium_spot", "SPOT"); sod.energy = 2200.0; sod.color = (1.0, 0.6, 0.27)
    sod.spot_size = math.radians(115); sod.spot_blend = 0.55; sod.shadow_soft_size = 0.12
    led = bpy.data.lights.new("led_spot", "SPOT"); led.energy = 1300.0; led.color = (0.85, 0.92, 1.0)
    led.spot_size = math.radians(110); led.spot_blend = 0.5; led.shadow_soft_size = 0.1
    nl = 0
    for o in list(bpy.data.objects):
        if o.type != "LIGHT": continue
        if o.name.startswith("lamp_"): o.data = sod; o.rotation_euler = (0, 0, 0); nl += 1
        elif o.name.startswith("led_"): o.data = led; o.rotation_euler = (0, 0, 0); nl += 1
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
    hi = _layer(45.0, float(os.environ.get("RF_FOG", "0.0009")), 0.00012)
    d3 = _layer(12.0, float(os.environ.get("RF_FOG_LOW", "0.0015")), hi)
    d4 = N(nt, "ShaderNodeMath", operation="MINIMUM"); L(nt, d3, d4.inputs[0]); d4.inputs[1].default_value = 0.006
    L(nt, d4.outputs[0], vp.inputs["Density"])
    vp.inputs["Color"].default_value = lin("#A9B4C4" if NIGHT else "#EADCC8")
    try: vp.inputs["Anisotropy"].default_value = 0.2                       # near even: lamp cones show from a drone too
    except Exception: pass
    scn.cycles.volume_bounces = 1
    try:
        scn.cycles.volume_step_rate = 1.0; scn.cycles.volume_max_steps = 256
    except Exception: pass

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
    dens = VM("MULTIPLY", VM("MULTIPLY", VM("POWER", t_, 1.6), fade), float(os.environ.get("RF_CONE_D", "0.03")))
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
print("realify_plus: done", flush=True)
