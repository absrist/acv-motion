"""Realistic cinematic pass over a Living Terrain .blend (2 Jan 2027, user: "realistic images, best quality, textures,
ambient occlusion, roughness... very cinematic view"; user picked the hybrid look the same day).

  blender -b <scene.blend> --python realify.py -- <out.png> [frame] [samples] [scale%] [mood]

Keeps the real geometry (OSM/GHSL buildings, the real flyovers, the junction and its traffic) and swaps the look:
PBR materials with ChatGPT's starting values (GPT References/Realistic Cinematic v1/GPT_answer_grade_direction_materials_v1.md):
RCC concrete r .85, weathered paint r .72, wet tarmac r .18 masked, glass .10, water .08, red earth .92, leaves .65;
real car colours with head and tail lights; sodium street lamps; lit windows; a blue-hour sky; haze by mood.
mood: blue (blue hour after rain, hard side with one sodium accent) | dawn (good side) | noon (hard side) |
      rain (a rainy day: overcast, no sun, wet everything; with RF_RAIN=1. User, 2 Jan: "I like how Bengaluru looks in rain at day and night").
Env: RF_EXP (exposure), RF_LAMPS (max street lamps, 500), RF_WET (0..1, 0.8 for blue), RF_SAVE=1 keeps <out>.blend.
"""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); FRAME = int(argv[1]) if len(argv) > 1 else 1
SAMPLES = int(argv[2]) if len(argv) > 2 else 128; SCALE = int(argv[3]) if len(argv) > 3 else 100
MOOD = argv[4] if len(argv) > 4 else "blue"
NIGHT = MOOD == "blue"
RAINDAY = MOOD == "rain"
WETDAY = MOOD == "wet"      # a day just after the rain: sun through broken cloud, wet roads, no falling rain (user, 2 Jan 2027)
WET = float(os.environ.get("RF_WET", "0.8" if NIGHT else ("0.9" if RAINDAY else ("0.75" if WETDAY else "0.0"))))
scn = bpy.context.scene; scn.frame_set(FRAME)
rnd = random.Random(7)


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0])


def new_nodes(m):
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs["Surface"]); return nt, bs, out


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n


def L(nt, a, b): nt.links.new(a, b)


def ramp(nt, fac, stops, interp="LINEAR"):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = interp; el = r.color_ramp.elements
    while len(el) > 1: el.remove(el[-1])
    el[0].position, el[0].color = stops[0][0], lin(stops[0][1])
    for p, c in stops[1:]:
        e = el.new(p); e.color = lin(c)
    L(nt, fac, r.inputs[0]); return r


def noise(nt, scale, detail=4.0, coord="Object", rough=0.55):
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = N(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=rough)
    L(nt, tc.outputs[coord], nz.inputs["Vector"]); return nz


def wet_mask(nt):
    """puddles and tyre-darkened patches: 1 = wet (glossy), 0 = dry"""
    nz = noise(nt, 0.045, 6.0, "Object", 0.6)
    r = N(nt, "ShaderNodeMapRange", **{"From Min": 0.46, "From Max": 0.58, "To Min": 0.0, "To Max": 1.0})
    L(nt, nz.outputs["Fac"], r.inputs["Value"]); m = N(nt, "ShaderNodeMath", operation="MULTIPLY"); m.inputs[1].default_value = WET
    L(nt, r.outputs[0], m.inputs[0]); return m.outputs[0]


def asphalt_into(nt, bs, base_fac_socket=None):
    """dark asphalt, wet where the mask says so: roughness .88 dry -> .18 wet (ChatGPT's values)"""
    wm = wet_mask(nt)
    rg = N(nt, "ShaderNodeMapRange", **{"To Min": 0.88, "To Max": 0.16}); L(nt, wm, rg.inputs["Value"]); L(nt, rg.outputs[0], bs.inputs["Roughness"])
    nz = noise(nt, 0.6, 8.0)
    col = ramp(nt, nz.outputs["Fac"], [(0.3, "#1D1D1E"), (0.7, "#2C2B2A")])
    dk = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dk.inputs[0].default_value = 1.0
    L(nt, col.outputs[0], dk.inputs[6]); dk.inputs[7].default_value = (0.55, 0.55, 0.55, 1)
    mw = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, wm, mw.inputs[0]); L(nt, col.outputs[0], mw.inputs[6]); L(nt, dk.outputs[2], mw.inputs[7])
    return mw.outputs[2]


def attr(nt, name="col"):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; return a


def lum(nt, col):
    b = nt.nodes.new("ShaderNodeRGBToBW"); L(nt, col, b.inputs[0]); return b.outputs[0]


def step(nt, v, edge):
    m = N(nt, "ShaderNodeMath", operation="GREATER_THAN"); L(nt, v, m.inputs[0]); m.inputs[1].default_value = edge; return m.outputs[0]


def mixc(nt, fac, a, b):
    m = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, fac, m.inputs[0])
    for i, s in ((6, a), (7, b)):
        if isinstance(s, tuple): m.inputs[i].default_value = s
        else: L(nt, s, m.inputs[i])
    return m.outputs[2]


def mixf(nt, fac, a, b):
    m = N(nt, "ShaderNodeMix", data_type="FLOAT"); L(nt, fac, m.inputs[0])
    for i, s in ((2, a), (3, b)):
        if isinstance(s, float): m.inputs[i].default_value = s
        else: L(nt, s, m.inputs[i])
    return m.outputs[0]


M = bpy.data.materials

# ---- roads: the city's road ribbons and the junction's dressed roads (asphalt vs paint from the face colour) ----
for mn in [m.name for m in M if m.name.startswith("ACV_road_")] + ["ACV_junction_roads"]:
    if mn not in M: continue
    m = M[mn]; nt, bs, _ = new_nodes(m)
    a_ = attr(nt); lu = lum(nt, a_.outputs["Color"]) if mn == "ACV_junction_roads" else None
    asp = asphalt_into(nt, bs)
    if lu is not None:                                  # paint (light) vs asphalt and kerbs
        paint = step(nt, lu, 0.62); dark = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, lu, dark.inputs[0]); dark.inputs[1].default_value = 0.08
        c1 = mixc(nt, paint, asp, lin("#8F8C86")); c2 = mixc(nt, dark.outputs[0], c1, lin("#202224"))
        L(nt, c2, bs.inputs["Base Color"])
    else:
        L(nt, asp, bs.inputs["Base Color"])
    bs.inputs["Specular IOR Level"].default_value = 0.45

# ---- flyovers: concrete, decks as wet asphalt, the metro band kept ----
if "ACV_flyovers" in M:
    m = M["ACV_flyovers"]; nt, bs, _ = new_nodes(m)
    a_ = attr(nt); c = a_.outputs["Color"]; lu = lum(nt, c)
    sep = N(nt, "ShaderNodeSeparateColor", mode="HSV"); L(nt, c, sep.inputs[0])
    band = step(nt, sep.outputs[1], 0.35)                # saturated = the Yellow Line / Blue Line band (markers override it below)
    asph = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, lu, asph.inputs[0]); asph.inputs[1].default_value = 0.45
    # weathered RCC: grey with grime and vertical rain streaks (world Z stretched noise)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.04)
    L(nt, tc.outputs["Object"], mp.inputs["Vector"]); st = N(nt, "ShaderNodeTexNoise", Scale=6.0, Detail=6.0); L(nt, mp.outputs[0], st.inputs["Vector"])
    gr = noise(nt, 0.35, 5.0)
    conc = ramp(nt, gr.outputs["Fac"], [(0.35, "#6E6C67"), (0.6, "#8D8A83"), (0.8, "#A09C94")])
    streak = ramp(nt, st.outputs["Fac"], [(0.45, "#FFFFFF"), (0.62, "#A8A39A")])
    cm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); cm.inputs[0].default_value = 0.8
    L(nt, conc.outputs[0], cm.inputs[6]); L(nt, streak.outputs[0], cm.inputs[7])
    asp = asphalt_into(nt, bs)
    c1 = mixc(nt, asph.outputs[0], cm.outputs[2], asp)
    bandc = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); bandc.inputs[0].default_value = 1.0
    L(nt, c, bandc.inputs[6]); bandc.inputs[7].default_value = (0.75, 0.75, 0.75, 1)
    c2 = mixc(nt, band, c1, bandc.outputs[2])
    # marker colours from flyover_kit (FK_MARK=1): magenta = outer face of the parapet, green = hatched merge zone
    def hue_in(lo, hi):
        a1 = step(nt, sep.outputs[0], lo); a2 = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, sep.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = hi
        m1 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, a1, m1.inputs[0]); L(nt, a2.outputs[0], m1.inputs[1])
        m2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, m1.outputs[0], m2.inputs[0]); L(nt, step(nt, sep.outputs[1], 0.9), m2.inputs[1]); return m2.outputs[0]
    is_str = hue_in(0.78, 0.88); is_hat = hue_in(0.28, 0.38)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    cr = N(nt, "ShaderNodeVectorMath", operation="CROSS_PRODUCT"); L(nt, geo.outputs["Normal"], cr.inputs[0]); cr.inputs[1].default_value = (0, 0, 1)
    nr = N(nt, "ShaderNodeVectorMath", operation="NORMALIZE"); L(nt, cr.outputs[0], nr.inputs[0])
    dt = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(nt, geo.outputs["Position"], dt.inputs[0]); L(nt, nr.outputs[0], dt.inputs[1])
    sz = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sz.inputs[0])
    ad = N(nt, "ShaderNodeMath", operation="ADD"); L(nt, dt.outputs["Value"], ad.inputs[0]); L(nt, sz.outputs["Z"], ad.inputs[1])
    dv = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, ad.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = 0.9
    fr = N(nt, "ShaderNodeMath", operation="FRACT"); L(nt, dv.outputs[0], fr.inputs[0])
    yel = step(nt, fr.outputs[0], 0.5)
    stripes = mixc(nt, yel, lin("#151413"), lin("#E3A90F"))
    hx = N(nt, "ShaderNodeMath", operation="ADD"); L(nt, sz.outputs["X"], hx.inputs[0]); L(nt, sz.outputs["Y"], hx.inputs[1])
    hd = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, hx.outputs[0], hd.inputs[0]); hd.inputs[1].default_value = 2.4
    hf = N(nt, "ShaderNodeMath", operation="FRACT"); L(nt, hd.outputs[0], hf.inputs[0])
    hl = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, hf.outputs[0], hl.inputs[0]); hl.inputs[1].default_value = 0.2
    hatch = mixc(nt, hl.outputs[0], asp, lin("#D9A514"))
    c3 = mixc(nt, is_hat, c2, hatch); c4 = mixc(nt, is_str, c3, stripes); L(nt, c4, bs.inputs["Base Color"])
    rc0 = mixf(nt, asph.outputs[0], 0.85, 0.35); rc1 = mixf(nt, is_str, rc0, 0.55)
    L(nt, rc1, bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.35

# ---- terrain: red earth, dusty grass, worn ground (the original land classes are lost here; noise decides) ----
for mn in ("ACV_terrain", "ACV_far", "ACV_islands"):
    if mn not in M: continue
    m = M[mn]; nt, bs, _ = new_nodes(m)
    nz = noise(nt, 0.012, 6.0, "Object", 0.6); nz2 = noise(nt, 0.25, 8.0)
    c = ramp(nt, nz.outputs["Fac"], [(0.38, "#5B3B26"), (0.5, "#6B5A3A"), (0.6, "#48552E"), (0.72, "#3B4A28")])
    d = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); d.inputs[0].default_value = 0.35
    L(nt, c.outputs[0], d.inputs[6]); L(nt, nz2.outputs["Color"], d.inputs[7]); L(nt, d.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.93; bs.inputs["Specular IOR Level"].default_value = 0.3
    if mn == "ACV_far":
        bs.inputs["Roughness"].default_value = 0.95

# ---- water: lakes and drains, dark and still ----
for mn in ("ACV_lakes", "ACV_drains"):
    if mn not in M: continue
    m = M[mn]; nt, bs, _ = new_nodes(m)
    bs.inputs["Base Color"].default_value = lin("#0E1A1A"); bs.inputs["Roughness"].default_value = 0.08
    bs.inputs["Specular IOR Level"].default_value = 0.5
    nz = noise(nt, 0.08, 4.0); bm = N(nt, "ShaderNodeBump", Strength=0.08); L(nt, nz.outputs["Fac"], bm.inputs["Height"]); L(nt, bm.outputs[0], bs.inputs["Normal"])

# ---- buildings: keep the facade kit's structure, tint it (pastel and off-white walls, rain stains), lit windows ----
if "ACV_bld" in M:
    m = M["ACV_bld"]; nt = m.node_tree
    bs = [n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"][0]
    src = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].links else None
    tc = nt.nodes.new("ShaderNodeTexCoord"); cell = N(nt, "ShaderNodeTexVoronoi", Scale=0.035)   # ~ one colour per block
    L(nt, tc.outputs["Object"], cell.inputs["Vector"])
    pal = ramp(nt, cell.outputs["Color"].node.outputs["Distance"] if False else cell.outputs["Color"], [(0.0, "#E9E4D8"), (0.2, "#E2D6C0"), (0.35, "#D9DEDC"),
                                                  (0.5, "#E6D2CB"), (0.65, "#D8D2C2"), (0.8, "#C9D3D6"), (1.0, "#EFEBE3")], "CONSTANT")
    tint = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); tint.inputs[0].default_value = 1.0
    if src: L(nt, src, tint.inputs[6])
    else: tint.inputs[6].default_value = bs.inputs["Base Color"].default_value
    L(nt, pal.outputs[0], tint.inputs[7])
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 0.5, 0.06); L(nt, tc.outputs["Object"], mp.inputs["Vector"])
    st = N(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=5.0); L(nt, mp.outputs[0], st.inputs["Vector"])
    stain = ramp(nt, st.outputs["Fac"], [(0.42, "#FFFFFF"), (0.66, "#8E877A")])
    sm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); sm.inputs[0].default_value = 0.75
    L(nt, tint.outputs[2], sm.inputs[6]); L(nt, stain.outputs[0], sm.inputs[7])
    dim = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dim.inputs[0].default_value = 1.0
    L(nt, sm.outputs[2], dim.inputs[6]); dim.inputs[7].default_value = (0.72, 0.72, 0.72, 1)
    # roofs: plain weathered concrete instead of the facade kit's speckle (real roofs: grey slab, black tanks)
    g0 = nt.nodes.new("ShaderNodeNewGeometry"); s0 = N(nt, "ShaderNodeSeparateXYZ"); L(nt, g0.outputs["Normal"], s0.inputs[0])
    roof = step(nt, s0.outputs["Z"], 0.6)
    rn = noise(nt, 0.25, 5.0); rc_ = ramp(nt, rn.outputs["Fac"], [(0.35, "#6F6D68"), (0.55, "#8A8780"), (0.75, "#9C978D")])
    rf = mixc(nt, roof, dim.outputs[2], rc_.outputs[0])
    L(nt, rf, bs.inputs["Base Color"])
    if not bs.inputs["Roughness"].links: bs.inputs["Roughness"].default_value = 0.72
    if NIGHT:   # lit windows: a floor-and-bay grid on the walls, some bays lit warm, a few cool
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sepn = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Normal"], sepn.inputs[0])
        wall = N(nt, "ShaderNodeMath", operation="LESS_THAN"); ab = N(nt, "ShaderNodeMath", operation="ABSOLUTE")
        L(nt, sepn.outputs["Z"], ab.inputs[0]); L(nt, ab.outputs[0], wall.inputs[0]); wall.inputs[1].default_value = 0.3
        sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, tc.outputs["Object"], sp.inputs[0])
        h = N(nt, "ShaderNodeMath", operation="ADD"); L(nt, sp.outputs["X"], h.inputs[0]); L(nt, sp.outputs["Y"], h.inputs[1])
        cv = N(nt, "ShaderNodeCombineXYZ"); hx = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, h.outputs[0], hx.inputs[0]); hx.inputs[1].default_value = 2.6
        hz = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, sp.outputs["Z"], hz.inputs[0]); hz.inputs[1].default_value = 3.1
        L(nt, hx.outputs[0], cv.inputs["X"]); L(nt, hz.outputs[0], cv.inputs["Y"])
        fl = N(nt, "ShaderNodeVectorMath", operation="FLOOR"); L(nt, cv.outputs[0], fl.inputs[0])
        fr = N(nt, "ShaderNodeVectorMath", operation="FRACTION"); L(nt, cv.outputs[0], fr.inputs[0])
        wn = N(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D"); L(nt, fl.outputs[0], wn.inputs["Vector"])
        on = step(nt, wn.outputs["Value"], 0.80)
        sf = N(nt, "ShaderNodeSeparateXYZ"); L(nt, fr.outputs[0], sf.inputs[0])
        def band_(s, a, b):
            g1 = step(nt, s, a); g2 = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, s, g2.inputs[0]); g2.inputs[1].default_value = b
            mm = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, g1, mm.inputs[0]); L(nt, g2.outputs[0], mm.inputs[1]); return mm.outputs[0]
        inx = band_(sf.outputs["X"], 0.18, 0.82); iny = band_(sf.outputs["Y"], 0.3, 0.78)
        w = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, inx, w.inputs[0]); L(nt, iny, w.inputs[1])
        w2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, w.outputs[0], w2.inputs[0]); L(nt, on, w2.inputs[1])
        w3 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, w2.outputs[0], w3.inputs[0]); L(nt, wall.outputs[0], w3.inputs[1])
        grnd = step(nt, sp.outputs["Z"], 2.0)   # nothing lit under 2 m above the object origin's plane (rough)
        w4 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, w3.outputs[0], w4.inputs[0]); L(nt, grnd, w4.inputs[1])
        cool = step(nt, wn.outputs["Value"], 0.9)
        wc = mixc(nt, cool, lin("#FFB56B"), lin("#CFE3FF"))
        L(nt, wc, bs.inputs["Emission Color"]); L(nt, w4.outputs[0], bs.inputs["Emission Strength"])
        em = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, w4.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.6
        L(nt, em.outputs[0], bs.inputs["Emission Strength"])

# ---- trees: natural greens, a little translucency ----
for m in M:
    if m.name.startswith("ACV_tree") or m.name.startswith("ACV_trunk"):
        if not m.use_nodes: continue
        bsn = [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"]
        if not bsn: continue
        b = bsn[0]
        if m.name.startswith("ACV_trunk"):
            for l_ in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l_)
            b.inputs["Base Color"].default_value = lin("#3A3026"); b.inputs["Roughness"].default_value = 0.82
        else:
            nt = m.node_tree
            for l_ in list(b.inputs["Base Color"].links): nt.links.remove(l_)
            oi = nt.nodes.new("ShaderNodeObjectInfo")
            c = ramp(nt, oi.outputs["Random"], [(0.0, "#2E4A22"), (0.35, "#3B5A28"), (0.7, "#4A6330"), (1.0, "#355227")])
            L(nt, c.outputs[0], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = 0.65
            try:
                b.inputs["Subsurface Weight"].default_value = 0.0
                b.inputs["Transmission Weight"].default_value = 0.0
            except Exception: pass

# ---- vehicles: real colours per vehicle, satin paint; head and tail lights ----
vtpl = [o for o in bpy.data.objects if o.name.startswith("GPT_veh_")]
fwd_axis = "X"
if vtpl:
    d = vtpl[0].dimensions; fwd_axis = "X" if d.x >= d.y else "Y"
if "ACV_vehicles" in M:
    m = M["ACV_vehicles"]; nt, bs, _ = new_nodes(m)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    c = ramp(nt, oi.outputs["Random"], [(0.0, "#E8E8E6"), (0.22, "#B9BBBD"), (0.38, "#5E6266"), (0.52, "#1C1D1F"), (0.64, "#8E1C1C"),
                                        (0.72, "#1F3A66"), (0.82, "#C9C2B0"), (0.9, "#E9E7E2"), (0.96, "#2F5F8A")], "CONSTANT")
    L(nt, c.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.32
    try: bs.inputs["Coat Weight"].default_value = 0.5
    except Exception: pass
for m in M:
    if m.name.startswith("lights |"):
        nt, bs, _ = new_nodes(m)
        geo = nt.nodes.new("ShaderNodeNewGeometry"); vt = N(nt, "ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
        L(nt, geo.outputs["Normal"], vt.inputs[0]); sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, vt.outputs[0], sp.inputs[0])
        front = step(nt, sp.outputs[fwd_axis], 0.0)
        col = mixc(nt, front, lin("#FF1A0A"), lin("#FFF1DA"))
        bs.inputs["Base Color"].default_value = lin("#300808")
        L(nt, col, bs.inputs["Emission Color"])
        kg_ = float(os.environ.get("RF_CAR_GLOW", "1.0")) if NIGHT else 1.0      # the traffic streams: red tails, white heads
        st_ = mixf(nt, front, (6.0 if NIGHT else 0.5) * kg_, (14.0 if NIGHT else 0.8) * kg_); L(nt, st_, bs.inputs["Emission Strength"])
    elif m.name.startswith("glass |"):
        nt, bs, _ = new_nodes(m); bs.inputs["Base Color"].default_value = lin("#0C1012"); bs.inputs["Roughness"].default_value = 0.08
        bs.inputs["Specular IOR Level"].default_value = 0.6
    elif m.name.startswith("tyres |"):
        nt, bs, _ = new_nodes(m); bs.inputs["Base Color"].default_value = lin("#111111"); bs.inputs["Roughness"].default_value = 0.8
    elif m.name.startswith("trim |"):
        nt, bs, _ = new_nodes(m); bs.inputs["Base Color"].default_value = lin("#2A2B2C"); bs.inputs["Roughness"].default_value = 0.5

# ---- signal lamps: keep their colours, brighter at night ----
if "ACV_signal_lamp" in M and NIGHT:
    for n in M["ACV_signal_lamp"].node_tree.nodes:
        if n.bl_idname == "ShaderNodeBsdfPrincipled":
            try: n.inputs["Emission Strength"].default_value = max(8.0, n.inputs["Emission Strength"].default_value * 4)
            except Exception: pass

# ---- street lamps (sodium) along the bigger roads near the aim point ----
aim = bpy.data.objects.get("aim"); cam = scn.camera
c0 = (aim.matrix_world.translation if aim else Vector((0, 0, 0)))
if os.environ.get("RF_GROUND") == "1":   # one ground for roads, lane paint, poles, trees and walls near the cameras (realify_ground.py, 3 Jan)
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_ground.py"), encoding="utf-8").read(), "realify_ground.py", "exec"))
if NIGHT:
    pts = []
    for on in ("ACV_road_major", "ACV_road_primary", "ACV_road_secondary"):
        o = bpy.data.objects.get(on)
        if not o: continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if (p.xy - c0.xy).length < 1100: pts.append(p)
    fo = bpy.data.objects.get("ACV_flyovers")
    keep, seen = [], set()
    rnd.shuffle(pts)
    for p in pts:
        G_ = float(os.environ.get("RF_LAMP_GRID", "38"))                   # one lamp per G_ m cell
        k = (int(p.x // G_), int(p.y // G_))
        if k in seen: continue
        seen.add(k); keep.append(p)
    if os.environ.get("RF_LAMP_NEAR") == "1": keep.sort(key=lambda q: (q.xy - c0.xy).length)   # full rows near the junction
    keep = keep[:int(os.environ.get("RF_LAMPS", "500"))]
    # RF_LAMP_MIX=1: amber sodium, warm-white and cool-white LED lamps, one kind per 220 m patch (a ward's roads share one)
    _mix = os.environ.get("RF_LAMP_MIX", "0") == "1"

    def _ltype(p):
        if not _mix: return 0
        r_ = (((int(p.x // 220) * 73856093) ^ (int(p.y // 220) * 19349663)) % 1000) / 1000.0
        return 0 if r_ < 0.45 else (1 if r_ < 0.75 else 2)
    LCOL = [(1.0, 0.62, 0.28), (1.0, 0.84, 0.62), (0.86, 0.92, 1.0)]; LHEAD = [(1.0, 0.45, 0.12), (1.0, 0.76, 0.46), (0.78, 0.88, 1.0)]
    LNAME = ["sodium", "warmled", "coolled"]; lds = []
    for nm_, c_ in zip(LNAME, LCOL):
        l_ = bpy.data.lights.new(nm_, "POINT"); l_.energy = 900.0; l_.color = c_; l_.shadow_soft_size = 0.12
        try: l_.use_soft_falloff = False
        except Exception: pass
        lds.append(l_)
    ld = lds[0]
    coll = bpy.data.collections.new("RF_lamps"); scn.collection.children.link(coll)
    for i, p in enumerate(keep):
        lo = bpy.data.objects.new("lamp_%03d" % i, lds[_ltype(p)]); lo.location = (p.x, p.y, p.z + 9.0); coll.objects.link(lo)
    # poles and arms under the sodium lamps (grey steel), so the lights hang from something
    import bmesh
    pb = bmesh.new()
    for p in keep:
        g = bmesh.ops.create_cone(pb, cap_ends=True, segments=6, radius1=0.16, radius2=0.09, depth=9.4)
        for vv in g["verts"]: vv.co += Vector((p.x, p.y, p.z + 4.7))
        g2 = bmesh.ops.create_cube(pb, size=1.0)
        for vv in g2["verts"]: vv.co = Vector((vv.co.x * 1.6 + p.x - 0.7, vv.co.y * 0.12 + p.y, vv.co.z * 0.12 + p.z + 9.35))
    pme = bpy.data.meshes.new("RF_poles"); pb.to_mesh(pme); pb.free()
    po = bpy.data.objects.new("RF_poles", pme); coll.objects.link(po)
    pm = bpy.data.materials.new("RF_poles"); pm.use_nodes = True; pbs = pm.node_tree.nodes["Principled BSDF"]
    pbs.inputs["Base Color"].default_value = lin("#4A4C4E"); pbs.inputs["Metallic"].default_value = 0.6; pbs.inputs["Roughness"].default_value = 0.45
    po.data.materials.append(pm)
    for lo in [o for o in coll.objects if o.name.startswith("lamp_")]: lo.location.x -= 1.3; lo.location.z += 0.1

    # glowing lamp heads (RF_HEAD_E > 0): at night a road is read by its row of lamps, not by the light on the wet tarmac
    HE = float(os.environ.get("RF_HEAD_E", "0"))

    def _heads(name, boxes, col, strength):
        hb = bmesh.new()
        for (cx, cy, cz, sx, sy, sz) in boxes:
            g_ = bmesh.ops.create_cube(hb, size=1.0)
            for vv in g_["verts"]: vv.co = Vector((vv.co.x * sx + cx, vv.co.y * sy + cy, vv.co.z * sz + cz))
        hm = bpy.data.meshes.new(name); hb.to_mesh(hm); hb.free()
        ho = bpy.data.objects.new(name, hm); coll.objects.link(ho)
        mt = bpy.data.materials.new(name); mt.use_nodes = True; nt_ = mt.node_tree; nt_.nodes.clear()
        em = nt_.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (col[0], col[1], col[2], 1.0)
        em.inputs["Strength"].default_value = strength
        oo = nt_.nodes.new("ShaderNodeOutputMaterial"); nt_.links.new(em.outputs[0], oo.inputs["Surface"])
        ho.data.materials.append(mt)
        try: ho.visible_shadow = False
        except Exception: pass
        return len(boxes)
    HS = float(os.environ.get("RF_HEAD_S", "1.0"))                     # head size (1.0 = 0.62 x 0.26 m)
    if HE > 0:                                                           # under the arm's end, over the light
        for t_ in range(3):
            grp = [p for p in keep if _ltype(p) == t_]
            if grp:
                print("lamp heads (roads)", LNAME[t_], _heads("RF_heads_" + LNAME[t_], [(p.x - 1.5 + 0.31 * HS, p.y, p.z + 9.26, 0.62 * HS, 0.26 * HS, 0.12 + 0.03 * (HS - 1))
                                                                              for p in grp], LHEAD[t_] if _mix else LCOL[t_], HE), flush=True)
    # a cool LED set on the flyover decks: sample the deck's top faces
    if fo:
        me = fo.data; mw = fo.matrix_world; dpts = []
        for poly in me.polygons:
            if poly.normal.z > 0.95 and poly.area > 20:
                p = mw @ poly.center
                if (p.xy - c0.xy).length < 900 and p.z > c0.z + 5: dpts.append(p)
        ld2 = bpy.data.lights.new("led", "POINT"); ld2.energy = 500.0; ld2.color = (0.86, 0.92, 1.0); ld2.shadow_soft_size = 0.2
        ld2w = bpy.data.lights.new("ledwarm", "POINT"); ld2w.energy = 500.0; ld2w.color = (1.0, 0.84, 0.62); ld2w.shadow_soft_size = 0.2
        seen2 = set(); n2 = 0; dk = []
        rnd.shuffle(dpts)
        for p in dpts:
            G2 = float(os.environ.get("RF_LED_GRID", "45")); k = (int(p.x // G2), int(p.y // G2))
            if k in seen2 or n2 > int(os.environ.get("RF_LED_MAX", "260")): continue
            seen2.add(k); n2 += 1
            wrm = _mix and _ltype(p) == 0                                  # half the decks warm white, half cool
            lo = bpy.data.objects.new("led_%03d" % n2, ld2w if wrm else ld2); lo.location = (p.x, p.y, p.z + 8.0); coll.objects.link(lo)
            if HE > 0: lo.location = (p.x, p.y + 1.3, p.z + 8.1); dk.append((p, wrm))   # hangs from a median pole's arm
        if HE > 0 and dk:                                                # median poles with one arm on the decks
            db = bmesh.new()
            for p, _w in dk:
                g = bmesh.ops.create_cone(db, cap_ends=True, segments=6, radius1=0.14, radius2=0.08, depth=8.4)
                for vv in g["verts"]: vv.co += Vector((p.x, p.y, p.z + 4.2))
                g2 = bmesh.ops.create_cube(db, size=1.0)
                for vv in g2["verts"]: vv.co = Vector((vv.co.x * 0.12 + p.x, vv.co.y * 1.5 + p.y + 0.75, vv.co.z * 0.12 + p.z + 8.4))
            dme = bpy.data.meshes.new("RF_deck_poles"); db.to_mesh(dme); db.free()
            dob = bpy.data.objects.new("RF_deck_poles", dme); coll.objects.link(dob); dob.data.materials.append(pm)
            for wv, nm_, hc_ in ((False, "RF_heads_led", (0.78, 0.88, 1.0)), (True, "RF_heads_ledwarm", (1.0, 0.76, 0.46))):
                grp = [p for p, w_ in dk if w_ == wv]
                if grp: print("lamp heads (decks)", nm_, _heads(nm_, [(p.x, p.y + 1.3, p.z + 8.27, 0.7 * HS, 0.45 * HS, 0.12 + 0.03 * (HS - 1)) for p in grp], hc_, HE), flush=True)
    print("lamps", len(keep), flush=True)

# ---- sun, sky, haze by mood ----
sun = bpy.data.objects.get("sun")
W = scn.world; wt = W.node_tree
sk = [n for n in wt.nodes if n.bl_idname == "ShaderNodeTexSky"]
if MOOD == "blue":
    if sun: sun.data.energy = 0.0
    if sk:
        sk[0].sun_elevation = math.radians(-2.0); sk[0].sun_disc = False
    for n in wt.nodes:
        if n.bl_idname == "ShaderNodeBackground": n.inputs["Strength"].default_value = 3.0
    bgc = wt.nodes.get("Background.001")
    if bgc and not bgc.inputs["Color"].links: bgc.inputs["Color"].default_value = lin("#2B3A52")
elif RAINDAY:                              # overcast: no sun, the light comes from the whole grey sky (realify_rain sets it)
    if sun: sun.data.energy = 0.0
    if sk: sk[0].sun_elevation = math.radians(30); sk[0].sun_disc = False
elif WETDAY:                               # the sun out between clouds; lamp and sky from RF_SUN_EL / RF_SUN_AZ (compass degrees)
    _el, _az = math.radians(float(os.environ.get("RF_SUN_EL", "40"))), math.radians(float(os.environ.get("RF_SUN_AZ", "150")))
    if sun:
        sun.data.energy = float(os.environ.get("RF_SUN_E", "4.2")); sun.data.color = (1.0, 0.965, 0.92)
        sun.rotation_euler = (math.pi / 2 - _el, 0, -_az + math.pi)
    if sk: sk[0].sun_elevation = _el; sk[0].sun_rotation = _az; sk[0].sun_disc = False
    try: sk[0].aerosol_density = float(os.environ.get("RF_AEROSOL", "0.5"))   # rain washed the dust out: a clearer horizon
    except Exception: pass
elif MOOD == "dawn":
    if sun: sun.data.energy = 3.0; sun.data.color = (1.0, 0.82, 0.62)
    if sk: sk[0].sun_elevation = math.radians(9)
else:
    if sun: sun.data.energy = 6.0; sun.data.color = (1.0, 0.98, 0.95)
    if sk: sk[0].sun_elevation = math.radians(72)
hz = bpy.data.materials.get("ACV_haze")
if hz:
    for n in hz.node_tree.nodes:
        if n.bl_idname == "ShaderNodeVolumePrincipled":
            dens = float(os.environ.get("RF_HAZE_D", "0") or 0) or {"blue": 0.00025, "dawn": 0.0005, "noon": 0.00015, "rain": 0.0006, "wet": 0.0001}[MOOD]   # RF_HAZE_D: an aerial over 3 km wants less
            n.inputs["Density"].default_value = dens
            n.inputs["Color"].default_value = lin("#9DA9B8" if NIGHT else ("#B8BFC7" if RAINDAY else ("#C8D2DC" if WETDAY else "#EADCC8")))
            n.inputs["Emission Strength"].default_value = 0.0
    scn.cycles.volume_bounces = 1

if WETDAY:                                # broken cloud, and glass and puddles see the sky
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_wetday.py"), encoding="utf-8").read())
if os.environ.get("RF_PLUS") == "1":      # the extra realism pass (PBR maps, mirror puddles, volumetric lamps)
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_plus.py"), encoding="utf-8").read())
if os.environ.get("RF_FAC") == "1":   # real facades on the buildings near the camera (realify_facade.py)
    exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_facade.py"), encoding="utf-8").read(), "realify_facade.py", "exec"))
if os.environ.get("RF_WORDS"):            # words standing in the city (user, 2 Jan: "we can blend some texts or words with the city")
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_words.py"), encoding="utf-8").read())
if os.environ.get("RF_VEH") == "1":       # close-up vehicles (kit v2) within RF_VEH_R m of the camera (user, 2 Jan)
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realify_vehicles.py"), encoding="utf-8").read())

# ---- RF_BLOCK=<file.py>: one more pass of the caller's own (the Mac's number shots: lit windows, coloured places), run last ----
if os.environ.get("RF_BLOCK"):
    for _bf in os.environ["RF_BLOCK"].split(";"):
        exec(compile(open(_bf, encoding="utf-8").read(), _bf, "exec"))

# ---- render ----
pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = t; pr.get_devices(); break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
scn.cycles.device = "GPU"; scn.render.engine = "CYCLES"
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 6
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, SCALE
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in [x for x in ("AgX - Base Contrast",)] else "None"
try: scn.view_settings.look = "AgX - Base Contrast"
except Exception: scn.view_settings.look = "None"
scn.view_settings.exposure = float(os.environ.get("RF_EXP", "0.6" if NIGHT else "0.0"))
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
# the glow compositor of the Living Terrain look is for route lines only: switch it off here
try: scn.use_nodes = False
except Exception: pass
scn.render.filepath = OUT
if os.environ.get("RF_SAVE") == "1":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + ".blend", compress=True, copy=True)
if os.environ.get("RF_MOVE"):                                          # camera moves (silk_moves.py): one still per time t
    _sm = {"__name__": "silk_moves"}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "silk_moves.py"), encoding="utf-8").read(), _sm)
    scn.render.use_persistent_data = True                               # keep the city loaded between stills (only the camera changes)
    _clr = float(os.environ.get("RF_CLEAR", "0"))                      # road-level starts: no vehicle right at the lens
    def _clear_near(pt, r, back=None):
        """parks the vehicles (this frame's points) and their head/tail lights within r metres of pt far under the
        ground; back = what an earlier call returned, to put them back"""
        if back is not None:
            for o, idx, pos in back[0]:
                a_ = np.empty(len(o.data.vertices) * 3, np.float32); o.data.attributes["position"].data.foreach_get("vector", a_)
                a_ = a_.reshape(-1, 3); a_[idx] = pos; o.data.attributes["position"].data.foreach_set("vector", a_.ravel()); o.data.update()
            for lo in back[1]: lo.hide_render = False
            return None
        moved, hid = [], []
        for o in scn.objects:
            if o.type != "MESH" or not o.name.startswith("ACV_junction_") or "fr" not in o.data.attributes: continue
            a_ = np.empty(len(o.data.vertices) * 3, np.float32); o.data.attributes["position"].data.foreach_get("vector", a_); a_ = a_.reshape(-1, 3)
            w_ = (np.c_[a_, np.ones(len(a_))] @ np.array(o.matrix_world).T)[:, :3]
            idx = np.nonzero(np.linalg.norm(w_ - np.array(pt), axis=1) < r)[0]
            if len(idx): moved.append((o, idx, a_[idx].copy())); a_[idx, 2] -= 5000.0; o.data.attributes["position"].data.foreach_set("vector", a_.ravel()); o.data.update()
        hc = bpy.data.collections.get("RF_headlights")
        for lo in (hc.objects if hc else []):
            if (lo.matrix_world.translation - pt).length < r + 3 and not lo.hide_render: lo.hide_render = True; hid.append(lo)
        print("RF_CLEAR", sum(len(m[1]) for m in moved), "vehicle points,", len(hid), "lights near", tuple(round(c, 1) for c in pt - c0), flush=True)
        return (moved, hid)
    for _mv in os.environ["RF_MOVE"].split(","):
        for _t in [float(x) for x in os.environ.get("RF_TS", "0,0.5,1").split(",")]:
            _sm["place"](scn.camera, _mv, _t, c0)
            _bk = _clear_near(c0 + _sm["pose"](_mv, _t)[0], _clr) if (_clr > 0 and _t == 0) else None     # (matrix_world is not updated yet here)
            scn.render.filepath = "%s_%s_t%03d.png" % (os.path.splitext(OUT)[0], _mv, round(_t * 100))
            (None if os.environ.get('RF_NORENDER') == '1' else bpy.ops.render.render(write_still=True))
            if _bk is not None: _clear_near(None, 0, back=_bk)
            _fw = scn.camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
            print("DONE move", _mv, _t, scn.render.filepath, "pitch %.1f lens %.1f" % (math.degrees(math.asin(max(-1, min(1, -_fw.z)))), scn.camera.data.lens), flush=True)
else:
    (None if os.environ.get('RF_NORENDER') == '1' else bpy.ops.render.render(write_still=True))
print("DONE realify", OUT, flush=True)
