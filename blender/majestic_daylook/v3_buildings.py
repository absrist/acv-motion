"""Majestic v3: every building its own surface, same colours.

The user liked the v2 colours but "all the buildings look the same". So each building
(mesh island) gets a random number, and from it:
- one of nine wall textures (plaster, painted plaster, concrete, painted concrete, concrete
  panels, painted brick...), used only as light/dark detail so the colour stays the same
- its own window rhythm: bay width, floor height, window size, and one of three facade types
  (punched windows, horizontal ribbon windows, balconies with a shadow line at each floor)
- rain streaks under the windows on some buildings, darker walls near the street
- each window a slightly different shade (open, curtains, glass)
Roofs get a worn-concrete texture and black water tanks (as on most Bengaluru roofs).

Run inside Blender (needs v3_common and v2_textures' _img/_mean_lum): build_buildings()
"""
import bpy

BLD = "majestic_big.osm_buildings"
WALL, ROOF = "#EDE6DA", "#E4DCCD"
WINDOW, GLASS = "#B8B0A3", "#9FA6A8"
# texture, tile size (m), contrast
WALL_TEX = [
    ("plastered_wall_02", 7.0, 2.4),
    ("concrete_wall_008", 5.0, 2.0),
    ("painted_plaster_wall", 4.0, 2.0),
    ("beige_wall_001", 4.0, 2.0),
    ("concrete_wall_006", 5.0, 1.4),
    ("white_plaster_02", 4.0, 2.2),
    ("painted_concrete", 4.0, 1.6),
    ("concrete_panels", 6.0, 1.8),
    ("brick_wall_10", 2.6, 1.3),
]
ROOF_TEX = ("concrete_floor_worn_001", 6.0, 1.6)


def id_nodes():
    """GN modifier (first in the stack): random numbers per building, stored on its faces."""
    g = GN("ACV_v3_bld_id")
    isl = g.node("GeometryNodeInputMeshIsland")
    idx = g.out(isl, "Island Index")
    geo = g.out(g.gin, "Geometry")
    geo = g.store(geo, "bld_rand", g.rand_f(0.0, 1.0, 3, idx), "FLOAT", "FACE")
    geo = g.store(geo, "bld_rand2", g.rand_f(0.0, 1.0, 8, idx), "FLOAT", "FACE")
    g.finish(geo)
    ob = bpy.data.objects[BLD]
    mod = ob.modifiers.get("bld_id") or ob.modifiers.new("bld_id", "NODES")
    mod.node_group = g.ng
    i = list(ob.modifiers).index(mod)
    if i != 0:
        ob.modifiers.move(i, 0)


def _detail(g, coord, tex, size, contrast):
    """Normalised luminance of a texture (about 1.0 on average), box-projected in object space."""
    img = _img(f"{tex}_diff_2k.jpg")
    mean = _mean_lum(img)
    mp = g.node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    g.L.new(coord, mp.inputs["Vector"])
    t = g.node("ShaderNodeTexImage", projection="BOX", projection_blend=0.25)
    t.image = img
    g.L.new(mp.outputs["Vector"], t.inputs["Vector"])
    bw = g.node("ShaderNodeRGBToBW")
    g.L.new(t.outputs["Color"], bw.inputs["Color"])
    return g.math("POWER", g.math("DIVIDE", bw.outputs[0], mean), contrast)


def building_material():
    m = bpy.data.materials["ACV_building"]
    nt = m.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    out = g.node("ShaderNodeOutputMaterial")
    bsdf = g.node("ShaderNodeBsdfPrincipled")
    g.L.new(bsdf.outputs[0], out.inputs[0])

    def attr(name):
        a = g.node("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name=name)
        return a.outputs["Fac"]

    r, r2 = attr("bld_rand"), attr("bld_rand2")
    r3 = g.math("FRACT", g.math("MULTIPLY", r, 13.7))
    r4 = g.math("FRACT", g.math("MULTIPLY", r2, 5.3))
    r5 = g.math("FRACT", g.math("MULTIPLY_ADD", r, 29.1, g.math("MULTIPLY", r2, 3.7)))

    geo = g.node("ShaderNodeNewGeometry")
    px, py, pz = g.sep(geo.outputs["Position"])
    nx, ny, nz = g.sep(geo.outputs["Normal"])
    roof = g.math("GREATER_THAN", g.math("ABSOLUTE", nz), 0.5)
    wall = g.math("SUBTRACT", 1.0, roof)
    h = g.math("ADD", g.math("MULTIPLY", px, g.math("ABSOLUTE", ny)),
               g.math("MULTIPLY", py, g.math("ABSOLUTE", nx)))

    # window rhythm for this building
    bay = g.math("MULTIPLY_ADD", g.math("FLOOR", g.math("MULTIPLY", r, 4.0)), 0.7, 2.4)   # 2.4..4.5 m
    floor_h = g.math("MULTIPLY_ADD", r2, 0.6, 3.0)                                         # 3.0..3.6 m
    hb = g.math("DIVIDE", h, bay)
    zf_s = g.math("DIVIDE", pz, floor_h)
    hf, zf = g.math("FRACT", hb), g.math("FRACT", zf_s)
    ribbon = g.math("LESS_THAN", r4, 0.25)
    balcony = g.math("MULTIPLY", g.math("GREATER_THAN", r4, 0.25), g.math("LESS_THAN", r4, 0.45))
    a = g.math("MULTIPLY_ADD", r3, 0.12, 0.18)            # wall share at each side of a window
    a = g.mix_f(ribbon, a, 0.04)
    col = g.math("MULTIPLY", g.math("GREATER_THAN", hf, a), g.math("LESS_THAN", hf, g.math("SUBTRACT", 1.0, a)))
    z0 = g.mix_f(balcony, 0.32, 0.24)
    z1 = g.mix_f(balcony, 0.80, 0.86)
    row = g.math("MULTIPLY", g.math("GREATER_THAN", zf, z0), g.math("LESS_THAN", zf, z1))
    win = g.math("MULTIPLY", g.math("MULTIPLY", col, row), g.math("GREATER_THAN", pz, 1.4))
    win = g.math("MULTIPLY", win, wall)
    # glass inside a frame, with vertical mullions every 1.2 m
    a2 = g.math("ADD", a, 0.025)
    col2 = g.math("MULTIPLY", g.math("GREATER_THAN", hf, a2), g.math("LESS_THAN", hf, g.math("SUBTRACT", 1.0, a2)))
    row2 = g.math("MULTIPLY", g.math("GREATER_THAN", zf, g.math("ADD", z0, 0.025)),
                  g.math("LESS_THAN", zf, g.math("SUBTRACT", z1, 0.025)))
    mull = g.math("LESS_THAN", g.math("FRACT", g.math("DIVIDE", h, 1.2)), 0.045)
    pane = g.math("MULTIPLY", g.math("MULTIPLY", win, g.math("MULTIPLY", col2, row2)),
                  g.math("SUBTRACT", 1.0, mull))
    # concrete sunshade (chajja) over each window on most buildings: a shadow line above it
    has_chajja = g.math("GREATER_THAN", r3, 0.3)
    over = g.math("MULTIPLY", g.math("GREATER_THAN", zf, z1), g.math("LESS_THAN", zf, g.math("ADD", z1, 0.07)))
    colw = g.math("MULTIPLY", g.math("GREATER_THAN", hf, g.math("SUBTRACT", a, 0.05)),
                  g.math("LESS_THAN", hf, g.math("SUBTRACT", 1.05, a)))
    chajja = g.math("MULTIPLY", g.math("MULTIPLY", over, colw),
                    g.math("MULTIPLY", g.math("MULTIPLY", has_chajja, wall), g.math("GREATER_THAN", pz, 1.4)))
    slab = g.math("MULTIPLY", g.math("MULTIPLY", balcony, g.math("LESS_THAN", zf, 0.09)), wall)

    # wall texture for this building (9 to pick from)
    tc = g.node("ShaderNodeTexCoord")
    coord = tc.outputs["Object"]
    k = g.math("FLOOR", g.math("MULTIPLY", r5, len(WALL_TEX) - 0.001))
    detail = None
    for i, (tex, size, con) in enumerate(WALL_TEX):
        d = _detail(g, coord, tex, size, con)
        detail = d if detail is None else g.mix_f(g.math("COMPARE", k, float(i), 0.5), detail, d)
    roofd = _detail(g, coord, *ROOF_TEX)
    detail = g.mix_f(roof, detail, roofd)
    detail = g.math("MINIMUM", g.math("MAXIMUM", detail, 0.62), 1.3)   # no camouflage-dark patches

    # rain streaks (some buildings much more than others) and grime near the street
    streak_uv = g.xyz(g.math("MULTIPLY", h, 2.2), g.math("MULTIPLY", pz, 0.09), g.math("MULTIPLY", r, 50.0))
    sn = g.node("ShaderNodeTexNoise")
    sn.inputs["Scale"].default_value = 1.0
    sn.inputs["Detail"].default_value = 4
    g.L.new(streak_uv, sn.inputs["Vector"])
    streak_amt = g.math("MULTIPLY", g.math("POWER", r3, 2.0), 0.22)
    streak = g.math("SUBTRACT", 1.0, g.math("MULTIPLY", g.maprange(sn.outputs["Fac"], 0.45, 0.75, 0.0, 1.0), streak_amt))
    foot = g.maprange(pz, 0.0, 3.5, 0.72, 1.0)
    shade = g.math("MULTIPLY", g.math("MULTIPLY", detail, g.mix_f(roof, g.math("MULTIPLY", streak, foot), 1.0)),
                   g.math("SUBTRACT", 1.0, g.math("MULTIPLY", g.math("MAXIMUM", slab, chajja), 0.32)))

    # base colours stay as in v2: warm off-white walls with a gentle large-scale tone change
    big = g.node("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.02
    big.inputs["Detail"].default_value = 1
    g.L.new(coord, big.inputs["Vector"])
    wallc = g.mix_c(big.outputs["Fac"], tuple(v * 0.94 for v in lin(WALL)[:3]) + (1,), lin(WALL))
    basec = g.mix_c(roof, wallc, lin(ROOF))
    surf = g.mix_c(0.78, basec, shade, "MULTIPLY", clamp=True)

    # windows: each pane its own shade
    cell = g.xyz(g.math("FLOOR", hb), g.math("FLOOR", zf_s), g.math("MULTIPLY", r, 100.0))
    wn = g.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    g.L.new(cell, wn.inputs["Vector"])
    tint = g.maprange(wn.outputs["Value"], 0.0, 1.0, 0.5, 0.95)
    glass = g.mix_c(big.outputs["Fac"], lin(WINDOW), lin(GLASS))
    glass = g.mix_c(1.0, glass, tint, "MULTIPLY")
    frame = g.mix_c(1.0, lin(WALL), (0.9, 0.9, 0.9, 1.0), "MULTIPLY")
    withframe = g.mix_c(win, surf, frame)
    g.L.new(g.mix_c(pane, withframe, glass), bsdf.inputs["Base Color"])

    rough = g.mix_f(pane, g.maprange(detail, 0.6, 1.4, 0.92, 0.78), 0.16)
    g.L.new(rough, bsdf.inputs["Roughness"])
    bump = g.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.02
    g.L.new(detail, bump.inputs["Height"])
    g.L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def roof_tanks():
    """Black plastic water tanks on flat roofs (one on most roofs, a few on big ones)."""
    g = GN("ACV_v3_roof_tanks")
    bld = g.obj(BLD)
    n = g.node("GeometryNodeInputNormal")
    _, _, nz = g.sep(n.outputs[0])
    _, _, pz = g.sep(g.position())
    sel = g.bool_("AND", g.cmp("GREATER_THAN", nz, 0.97), g.cmp("GREATER_THAN", pz, 5.0))
    d = g.node("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM")
    g.put(d.inputs["Mesh"], bld)
    g.put(d.inputs["Selection"], sel)
    d.inputs["Density"].default_value = 0.004
    d.inputs["Seed"].default_value = 12
    tank = g.join([g.cylinder(0.55, 1.15, (0, 0, 0.58), bpy.data.materials["ACV_v3_tank"]),
                   g.cylinder(0.2, 0.12, (0, 0, 1.2), bpy.data.materials["ACV_v3_tank"])])
    sc = g.rand_f(0.8, 1.25, 4)
    inst = g.instance(d.outputs["Points"], tank, scale=sc)
    g.finish(inst)
    ob = bpy.data.objects.get("ACV_v3_roof_tanks")
    if ob is None:
        ob = bpy.data.objects.new("ACV_v3_roof_tanks", bpy.data.meshes.new("ACV_v3_roof_tanks"))
        bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.get("tanks") or ob.modifiers.new("tanks", "NODES")
    mod.node_group = g.ng


def build_buildings():
    id_nodes()
    building_material()
    roof_tanks()
    return "ok"
