"""Veerappan cold open, scenes 2-4: the farm at Dodda Gajanur on the night of 30 July 2000 (Blender, PC, 2026-12-19).

  blender -b --factory-startup --python build_farm_v1.py -- [out.blend]
  blender -b farm/farm_v1.blend --python render_farm.py -- <out.png> <camA|camB> [W H samples]

Layout = our reading (Project Notes, 2026-12-19 21:36). The ancestral house stands in the village, north of the village
road, with its verandah facing the road. The new house is about 30 m away across the road, on the farm side, with the
fields behind it. Sources: The Hindu, 1 Aug 2000 (both houses on the main road at the village entrance, about 30 m
apart); the court sketch (only the road between them).
The lanes are the real OpenStreetMap lanes round Google's "Dr. Rajakumar Old House" pin (11.76402, 76.99564), checked
against Google Maps' map, satellite and terrain views. The houses and trees round them are made up, and fewer than today
(the village was smaller in 2000). Nothing claims the exact plot: the label says only DODDA GAJANUR.
The old house is modelled on today's Google photos: one storey, half-round clay tiles on a hipped roof, a front verandah
on turned blue pillars, white walls with a blue dado, a blue door.
Look = two-tone night (user, 2026-12-19 22:24: "two tones like Lemmino... whites, shades of white, a pinch of grey, teal
orange for lights, neon red for showing movements of people... use the shadows, keep the physics"; palette from ChatGPT,
22:26): every surface white or grey (walls #F2F0E9, roofs #D8D7D1, trunks #A8AAA5, plants #858984, road #626762), colour
only from lights (warm orange bulbs, teal tube street light and moonlight, an orange sodium lamp at the junction); real
shadows. Trees are leaf cards from ChatGPT's transparent sprig sheets (Library, 03 Textures/Foliage cards). Everything is
wet after rain; the rain itself, halos and haze are drawn in post (grade_two_tone). Red movement marks: post only.
Light groups for post: sky, old (the old house: bulb, rooms), tv (the TV's flicker), new (new house), village, street.
Units: metres; +x east, +y north; the origin is the pin.
"""
import bpy, bmesh, math, os, sys, random, time
import xml.etree.ElementTree as ET
import numpy as np
from mathutils import Vector, Matrix

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "farm", "farm_v1.blend")
OSM = os.path.join(HERE, "data", "region.osm")
LAT0, LON0 = 11.76402, 76.99564
MX = 111320.0 * math.cos(math.radians(LAT0)); MY = 110574.0
random.seed(7); rng = np.random.default_rng(7)
CAMS = dict(   # look (m), az (clockwise from north), tilt (below the horizon), distance (m), lens (mm), DOF blur, clear (m of sight line kept free)
    camA=dict(look=(5.0, 3.0, 2.0), az=34.0, tilt=22.0, dist=76.0, lens=35.0, blur=0.0040, clear=40.0),   # scenes 2-3, S01/S03 heading
    camB=dict(look=(-2.2, 8.6, 1.8), az=20.0, tilt=15.0, dist=42.0, lens=60.0, blur=0.0030, clear=34.0),  # scene 4, the lit door
)


def cam_pos(look, az, tilt, dist, **_):
    a, t = math.radians(az), math.radians(tilt)
    fwd = Vector((math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), -math.sin(t)))
    return Vector(look) - fwd * dist, fwd


def log(*a):
    print("[farm %6.1fs]" % (time.time() - T0), *a, flush=True)


# ---------------------------------------------------------------- helpers (as build_plate_v2.py)
def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def lin4(hexs):
    return (*lin(hexs), 1.0)


def ramp_set(ramp, stops, interp="LINEAR"):
    cr = ramp.color_ramp; cr.interpolation = interp
    while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*stops[0][1], 1)
    for p_, c_ in stops[1:]:
        e = cr.elements.new(p_); e.color = (*c_, 1)


def mixc(N, a=None, b=None, mode="MIX"):
    m_ = N.new("ShaderNodeMix"); m_.data_type = "RGBA"; m_.blend_type = mode
    if a is not None: m_.inputs[6].default_value = (*a, 1)
    if b is not None: m_.inputs[7].default_value = (*b, 1)
    return m_


def maprange(N, a, b, c, e, src=None, L=None, clamp=True):
    n_ = N.new("ShaderNodeMapRange"); n_.clamp = clamp
    n_.inputs["From Min"].default_value = a; n_.inputs["From Max"].default_value = b
    n_.inputs["To Min"].default_value = c; n_.inputs["To Max"].default_value = e
    if src is not None: L.new(src, n_.inputs["Value"])
    return n_


def math_(N, L, op, a, b=None, clamp=False):
    n_ = N.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n_.inputs[i].default_value = v
        else: L.new(v, n_.inputs[i])
    return n_.outputs[0]


def gray(N, L, v):
    cc = N.new("ShaderNodeCombineColor")
    for i in range(3): L.new(v, cc.inputs[i])
    return cc.outputs[0]


def mul_col(N, L, col_, fac):
    m_ = mixc(N, mode="MULTIPLY"); m_.inputs[0].default_value = 1.0
    L.new(col_, m_.inputs[6]); L.new(gray(N, L, fac) if not hasattr(fac, "type") or fac.type != "RGBA" else fac, m_.inputs[7])
    return m_.outputs[2]


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection
vl = scn.view_layers[0]
for g_ in ("sky", "old", "tv", "new", "village", "street"):
    vl.lightgroups.add(name=g_)


def new_obj(name, data, coll=None, group=None):
    ob = bpy.data.objects.new(name, data); (coll or col).objects.link(ob)
    if group: ob.lightgroup = group
    return ob


# ---------------------------------------------------------------- materials
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


def solid(name, hexs, rough=0.8, spec=0.3, metal=0.0):
    m, N, L, B = mat(name)
    B.inputs["Base Color"].default_value = lin4(hexs); B.inputs["Roughness"].default_value = rough
    B.inputs["Specular IOR Level"].default_value = spec; B.inputs["Metallic"].default_value = metal
    return m


def noise(N, L, vec, scale, detail=3.0, rough=0.55):
    n_ = N.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = scale
    n_.inputs["Detail"].default_value = detail; n_.inputs["Roughness"].default_value = rough
    if vec is not None: L.new(vec, n_.inputs["Vector"])
    return n_


def emit_only(name, hexs, strength, see_through=False, gradient=True):
    """a lit opening (a room behind a door or window): brighter towards the top, where the bulb is.
    see_through: adds light over whatever is behind it (the TV's flicker on top of the room's warm light)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n_ in list(N): N.remove(n_)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin4(hexs)
    if gradient:
        tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sx.inputs[0])
        g_ = maprange(N, 0.0, 1.0, 0.55 * strength, strength, sx.outputs["Y"], L)
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SIN"
        wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 2.5; wv.inputs["Detail"].default_value = 1.0
        L.new(tc.outputs["UV"], wv.inputs["Vector"])
        fold = maprange(N, 0.0, 1.0, 0.62, 1.0, wv.outputs["Fac"], L)
        L.new(math_(N, L, "MULTIPLY", g_.outputs["Result"], fold.outputs["Result"]), em.inputs["Strength"])
    else:
        em.inputs["Strength"].default_value = strength
    if see_through:
        tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader")
        L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs["Surface"])
    else:
        L.new(em.outputs[0], out.inputs["Surface"])
    return m


def tile_mat(name):
    """half-round country tiles (Google photos of the old house): channels 0.26 m apart running down the slope,
    courses every 0.33 m, every tile its own shade, dark grime and moss in patches, wet."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); uv = tc.outputs["UV"]
    ch = N.new("ShaderNodeTexWave"); ch.wave_type = "BANDS"; ch.bands_direction = "X"; ch.wave_profile = "SIN"
    ch.inputs["Scale"].default_value = 0.314 / 0.26 * 1.0; L.new(uv, ch.inputs["Vector"])
    co = N.new("ShaderNodeTexWave"); co.wave_type = "BANDS"; co.bands_direction = "Y"; co.wave_profile = "SAW"
    co.inputs["Scale"].default_value = 0.314 / 0.33; L.new(uv, co.inputs["Vector"])
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = (1 / 0.26, 1 / 0.33, 1.0)
    L.new(uv, sc.inputs[0])
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.0; L.new(sc.outputs[0], vo.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sep.inputs[0])
    rp = N.new("ShaderNodeValToRGB")
    ramp_set(rp, [(0.0, lin("#e9e7e0")), (0.35, lin("#dcdad3")), (0.62, lin("#f2f0e9")), (0.86, lin("#e2e0d9")), (1.0, lin("#d4d2cb"))])
    L.new(sep.outputs[0], rp.inputs["Fac"])
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rtint"
    tint = maprange(N, 0.0, 1.0, 0.72, 1.12, at.outputs["Fac"], L)
    gn = noise(N, L, uv, 1.4, 4.0)
    grime = maprange(N, 0.42, 0.75, 1.0, 0.72, gn.outputs["Fac"], L)
    moss = maprange(N, 0.62, 0.82, 0.0, 0.18, gn.outputs["Fac"], L)
    shade = maprange(N, 0.0, 1.0, 0.62, 1.06, ch.outputs["Fac"], L)
    step = maprange(N, 0.0, 0.18, 0.55, 1.0, co.outputs["Fac"], L)       # the shadow under each course's edge
    f_ = math_(N, L, "MULTIPLY", tint.outputs["Result"], grime.outputs["Result"])
    f_ = math_(N, L, "MULTIPLY", f_, shade.outputs["Result"]); f_ = math_(N, L, "MULTIPLY", f_, step.outputs["Result"])
    c_ = mul_col(N, L, rp.outputs["Color"], f_)
    mm = mixc(N, b=lin("#9a9c96")); L.new(moss.outputs["Result"], mm.inputs[0]); L.new(c_, mm.inputs[6])
    L.new(mm.outputs[2], B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.34; B.inputs["Specular IOR Level"].default_value = 0.5
    h_ = math_(N, L, "ADD", math_(N, L, "MULTIPLY", ch.outputs["Fac"], 0.7), math_(N, L, "MULTIPLY", co.outputs["Fac"], 0.3))
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.7; bp.inputs["Distance"].default_value = 0.03
    L.new(h_, bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def wall_mat(name):
    """lime-washed or painted walls; colour, dado colour and dado height per face (attributes wcol, dcol, dh);
    patchy wash, rain streaks, mud splashed up the foot of the wall. UV v = height above the ground (m)."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); uv = tc.outputs["UV"]
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(uv, sx.inputs[0])
    aw = N.new("ShaderNodeAttribute"); aw.attribute_name = "wcol"
    ad = N.new("ShaderNodeAttribute"); ad.attribute_name = "dcol"
    ah = N.new("ShaderNodeAttribute"); ah.attribute_name = "dh"
    lt = math_(N, L, "LESS_THAN", sx.outputs["Y"], ah.outputs["Fac"])
    c1 = mixc(N); L.new(lt, c1.inputs[0]); L.new(aw.outputs["Color"], c1.inputs[6]); L.new(ad.outputs["Color"], c1.inputs[7])
    bw_ = N.new("ShaderNodeRGBToBW"); L.new(c1.outputs[2], bw_.inputs[0])          # two-tone: paint -> shade of white
    gl_ = maprange(N, 0.0, 0.75, 0.40, 1.0, bw_.outputs[0], L)
    wt_ = mixc(N, b=lin("#F2F0E9"), mode="MULTIPLY"); wt_.inputs[0].default_value = 1.0
    L.new(gray(N, L, gl_.outputs["Result"]), wt_.inputs[6])
    n1 = noise(N, L, uv, 1.6, 4.0)
    wash = maprange(N, 0.3, 0.72, 0.84, 1.05, n1.outputs["Fac"], L)
    st = N.new("ShaderNodeVectorMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = (7.0, 0.5, 1.0); L.new(uv, st.inputs[0])
    n2 = noise(N, L, st.outputs[0], 1.0, 3.0)
    streak = maprange(N, 0.5, 0.75, 1.0, 0.82, n2.outputs["Fac"], L)
    foot = maprange(N, 0.0, 0.55, 0.58, 1.0, sx.outputs["Y"], L)
    f_ = math_(N, L, "MULTIPLY", wash.outputs["Result"], streak.outputs["Result"])
    f_ = math_(N, L, "MULTIPLY", f_, foot.outputs["Result"])
    L.new(mul_col(N, L, wt_.outputs[2], f_), B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.88; B.inputs["Specular IOR Level"].default_value = 0.22
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.01
    n3 = noise(N, L, uv, 14.0, 4.0); L.new(n3.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def wet_ground_mat(name, cols, pud=0.0, pud_scale=0.06, rough=0.62, grass=None, stones=True):
    """earth, tar or mud, wet after rain, with puddles (world coordinates, so overlapping ribbons shade the same)."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); w_ = tc.outputs["Object"]
    n1 = noise(N, L, w_, 0.09, 4.0); n2 = noise(N, L, w_, 1.3, 3.0)
    rp = N.new("ShaderNodeValToRGB"); ramp_set(rp, [(0.30, lin(cols[0])), (0.55, lin(cols[1])), (0.75, lin(cols[2]))])
    L.new(n1.outputs["Fac"], rp.inputs["Fac"])
    v2 = maprange(N, 0.3, 0.7, 0.82, 1.1, n2.outputs["Fac"], L)
    c_ = mul_col(N, L, rp.outputs["Color"], v2.outputs["Result"])
    if grass:
        gn = noise(N, L, w_, 0.22, 4.0)
        gf = maprange(N, grass[1], grass[1] + 0.12, 0.0, 1.0, gn.outputs["Fac"], L)
        gm = mixc(N, b=lin(grass[0])); L.new(gf.outputs["Result"], gm.inputs[0]); L.new(c_, gm.inputs[6]); c_ = gm.outputs[2]
    wt = None
    if pud > 0:
        pn = noise(N, L, w_, pud_scale, 3.0, 0.5)
        wt = maprange(N, 0.5 - pud * 0.5 - 0.02, 0.5 - pud * 0.5 + 0.02, 1.0, 0.0, pn.outputs["Fac"], L).outputs["Result"]
        pm = mixc(N, b=lin("#2a2e2c")); L.new(wt, pm.inputs[0]); L.new(c_, pm.inputs[6]); c_ = pm.outputs[2]
        r_ = maprange(N, 0.0, 1.0, rough, 0.02, wt, L); L.new(r_.outputs["Result"], B.inputs["Roughness"])
        s_ = maprange(N, 0.0, 1.0, 0.35, 0.5, wt, L); L.new(s_.outputs["Result"], B.inputs["Specular IOR Level"])
    else:
        B.inputs["Roughness"].default_value = rough; B.inputs["Specular IOR Level"].default_value = 0.35
    L.new(c_, B.inputs["Base Color"])
    if stones:
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0; L.new(w_, vo.inputs["Vector"])
        bs = maprange(N, 0.0, 1.0, 1.0, 0.0, wt, L) if wt is not None else None
        bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01
        if bs is not None: L.new(bs.outputs["Result"], bp.inputs["Strength"])
        else: bp.inputs["Strength"].default_value = 0.5
        L.new(vo.outputs["Distance"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def field_mat(name):
    """field plots (face attributes kind, rnd, dir): 0 ploughed, furrows holding rainwater; 1 young crop in rows
    (ragi, maize); 2 fallow grass and weeds; 3 waterlogged; 4 stubble. World coordinates, furrows along x or y."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); w_ = tc.outputs["Object"]
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(w_, sx.inputs[0])
    ak = N.new("ShaderNodeAttribute"); ak.attribute_name = "kind"
    ar = N.new("ShaderNodeAttribute"); ar.attribute_name = "rnd"
    adr = N.new("ShaderNodeAttribute"); adr.attribute_name = "dir"
    mx_ = N.new("ShaderNodeMix"); mx_.data_type = "FLOAT"
    L.new(adr.outputs["Fac"], mx_.inputs[0]); L.new(sx.outputs["X"], mx_.inputs[2]); L.new(sx.outputs["Y"], mx_.inputs[3])
    cx = N.new("ShaderNodeCombineXYZ"); L.new(mx_.outputs[0], cx.inputs["X"])
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SIN"
    wv.inputs["Scale"].default_value = 0.314 / 0.72; wv.inputs["Distortion"].default_value = 0.6
    wv.inputs["Detail Scale"].default_value = 0.4
    L.new(cx.outputs[0], wv.inputs["Vector"])
    k = ak.outputs["Fac"]

    def is_k(v):
        a_ = math_(N, L, "GREATER_THAN", k, v - 0.5); b_ = math_(N, L, "LESS_THAN", k, v + 0.5)
        return math_(N, L, "MULTIPLY", a_, b_)
    k0, k1, k2, k3, k4 = (is_k(i) for i in range(5))
    soil = N.new("ShaderNodeValToRGB")
    ramp_set(soil, [(0.0, lin("#4f514d")), (0.2, lin("#555753")), (0.4, lin("#5d5f5a")), (0.6, lin("#494b47")), (0.8, lin("#676964"))], "CONSTANT")
    L.new(math_(N, L, "DIVIDE", k, 5.0), soil.inputs["Fac"])
    rv = maprange(N, 0.0, 1.0, 0.8, 1.12, ar.outputs["Fac"], L)
    c_ = mul_col(N, L, soil.outputs["Color"], rv.outputs["Result"])
    n1 = noise(N, L, w_, 0.15, 4.0); n2 = noise(N, L, w_, 2.0, 3.0)
    # green: crop rows (kind 1) and weedy patches (kind 2, some in 0 and 4)
    rows = maprange(N, 0.5, 0.62, 0.0, 1.0, wv.outputs["Fac"], L).outputs["Result"]
    patch = maprange(N, 0.40, 0.62, 0.0, 1.0, n1.outputs["Fac"], L).outputs["Result"]
    tuft = maprange(N, 0.45, 0.7, 0.3, 1.0, n2.outputs["Fac"], L).outputs["Result"]
    g1 = math_(N, L, "MULTIPLY", k1, math_(N, L, "MULTIPLY", rows, tuft))
    g2 = math_(N, L, "MULTIPLY", k2, math_(N, L, "MULTIPLY", math_(N, L, "ADD", patch, 0.35, True), tuft))
    g4 = math_(N, L, "MULTIPLY", math_(N, L, "ADD", k0, k4), math_(N, L, "MULTIPLY", patch, 0.25))
    gsum = math_(N, L, "ADD", math_(N, L, "ADD", g1, g2), g4, True)
    gc = N.new("ShaderNodeValToRGB"); ramp_set(gc, [(0.0, lin("#8e928c")), (0.5, lin("#9a9e98")), (1.0, lin("#a7aba5"))])
    L.new(n2.outputs["Fac"], gc.inputs["Fac"])
    gm = mixc(N); L.new(gsum, gm.inputs[0]); L.new(c_, gm.inputs[6]); L.new(gc.outputs["Color"], gm.inputs[7]); c_ = gm.outputs[2]
    # water: ploughed furrows hold rainwater in the low parts of a plot; waterlogged plots mostly water
    tr = maprange(N, 0.0, 0.25, 1.0, 0.0, wv.outputs["Fac"], L).outputs["Result"]
    low = maprange(N, 0.38, 0.55, 1.0, 0.0, n1.outputs["Fac"], L).outputs["Result"]
    w0 = math_(N, L, "MULTIPLY", k0, math_(N, L, "MULTIPLY", tr, low))
    w3 = math_(N, L, "MULTIPLY", k3, maprange(N, 0.35, 0.62, 1.0, 0.15, n1.outputs["Fac"], L).outputs["Result"])
    wsum = math_(N, L, "ADD", w0, w3, True)
    wm = mixc(N, b=lin("#2a2e2c")); L.new(wsum, wm.inputs[0]); L.new(c_, wm.inputs[6])
    L.new(wm.outputs[2], B.inputs["Base Color"])
    r_ = maprange(N, 0.0, 1.0, 0.72, 0.03, wsum, L); L.new(r_.outputs["Result"], B.inputs["Roughness"])
    s_ = maprange(N, 0.0, 1.0, 0.3, 0.5, wsum, L); L.new(s_.outputs["Result"], B.inputs["Specular IOR Level"])
    hb = math_(N, L, "MULTIPLY", wv.outputs["Fac"], math_(N, L, "ADD", k0, math_(N, L, "MULTIPLY", k1, 0.6)))
    hb = math_(N, L, "ADD", hb, math_(N, L, "MULTIPLY", n2.outputs["Fac"], 0.3))
    bs = maprange(N, 0.0, 1.0, 0.8, 0.05, wsum, L)
    bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.05
    L.new(bs.outputs["Result"], bp.inputs["Strength"]); L.new(hb, bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def fibre_mat(name, cols, period, rough=0.85, corrugated=False):
    """thatch (fibres down the slope) or corrugated asbestos sheet (ridges every `period` m); roof UVs."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); uv = tc.outputs["UV"]
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SIN"
    wv.inputs["Scale"].default_value = 0.314 / period
    wv.inputs["Distortion"].default_value = 0.0 if corrugated else 3.0
    L.new(uv, wv.inputs["Vector"])
    n1 = noise(N, L, uv, 0.6, 4.0)
    rp = N.new("ShaderNodeValToRGB"); ramp_set(rp, [(0.3, lin(cols[0])), (0.6, lin(cols[1])), (0.8, lin(cols[2]))])
    L.new(n1.outputs["Fac"], rp.inputs["Fac"])
    sh = maprange(N, 0.0, 1.0, 0.8, 1.05, wv.outputs["Fac"], L)
    L.new(mul_col(N, L, rp.outputs["Color"], sh.outputs["Result"]), B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = rough; B.inputs["Specular IOR Level"].default_value = 0.3
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.02
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def foliage_material(name, stops, patch=(0.62, 1.18), sheen="#9fb050"):
    """build_plate_v2.py's CH01 rich foliage (per-tree tone, patches, leaf-clump hollows)."""
    mt = bpy.data.materials.new(name); mt.use_nodes = True
    tn = mt.node_tree; TN = tn.nodes; TL = tn.links; TB = TN["Principled BSDF"]
    oi = TN.new("ShaderNodeObjectInfo")
    tone = TN.new("ShaderNodeValToRGB"); ramp_set(tone, stops); TL.new(oi.outputs["Random"], tone.inputs["Fac"])
    pn = TN.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.08; pn.inputs["Detail"].default_value = 3
    TL.new(oi.outputs["Location"], pn.inputs["Vector"])
    pr = maprange(TN, 0.35, 0.65, patch[0], patch[1], pn.outputs["Fac"], TL)
    hsv = TN.new("ShaderNodeHueSaturation"); TL.new(tone.outputs["Color"], hsv.inputs["Color"])
    TL.new(pr.outputs["Result"], hsv.inputs["Value"]); hsv.inputs["Saturation"].default_value = 1.2
    tco = TN.new("ShaderNodeTexCoord")
    lv_ = TN.new("ShaderNodeTexVoronoi"); lv_.inputs["Scale"].default_value = 3.2; TL.new(tco.outputs["Object"], lv_.inputs["Vector"])
    lvm = maprange(TN, 0.0, 0.6, 1.0, 0.62, lv_.outputs["Distance"], TL)
    cav = TN.new("ShaderNodeMix"); cav.data_type = "RGBA"; cav.blend_type = "MULTIPLY"; cav.inputs[0].default_value = 1.0
    TL.new(hsv.outputs["Color"], cav.inputs[6])
    cc = TN.new("ShaderNodeCombineColor"); [TL.new(lvm.outputs["Result"], cc.inputs[i]) for i in range(3)]
    TL.new(cc.outputs[0], cav.inputs[7]); TL.new(cav.outputs[2], TB.inputs["Base Color"])
    lb = TN.new("ShaderNodeBump"); lb.inputs["Strength"].default_value = 0.6; lb.inputs["Distance"].default_value = 0.02
    fn_ = TN.new("ShaderNodeTexNoise"); fn_.inputs["Scale"].default_value = 28.0; fn_.inputs["Detail"].default_value = 4
    TL.new(tco.outputs["Object"], fn_.inputs["Vector"])
    hm_ = TN.new("ShaderNodeMath"); hm_.operation = "ADD"; TL.new(lv_.outputs["Distance"], hm_.inputs[0])
    hm2 = TN.new("ShaderNodeMath"); hm2.operation = "MULTIPLY"; hm2.inputs[1].default_value = 0.35; TL.new(fn_.outputs["Fac"], hm2.inputs[0])
    TL.new(hm2.outputs[0], hm_.inputs[1])
    TL.new(hm_.outputs[0], lb.inputs["Height"]); TL.new(lb.outputs["Normal"], TB.inputs["Normal"])
    TB.inputs["Roughness"].default_value = 0.55; TB.inputs["Specular IOR Level"].default_value = 0.35   # wet leaves
    TB.inputs["Sheen Weight"].default_value = 0.10; TB.inputs["Sheen Tint"].default_value = (*lin(sheen), 1)
    return mt


def bark_mat(name, hexs):
    """grey bark: tone patches and vertical fissures (object space, so every tree's bark scales with it)."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"
    vm.inputs[1].default_value = (60.0, 60.0, 9.0); L.new(tc.outputs["Object"], vm.inputs[0])
    n1 = noise(N, L, vm.outputs[0], 1.0, 6.0, 0.6); n2 = noise(N, L, tc.outputs["Object"], 8.0, 3.0)
    tone = maprange(N, 0.3, 0.7, 0.72, 1.05, n2.outputs["Fac"], L)
    fis = maprange(N, 0.35, 0.55, 0.55, 1.0, n1.outputs["Fac"], L)
    f_ = math_(N, L, "MULTIPLY", tone.outputs["Result"], fis.outputs["Result"])
    cc = mixc(N, b=lin(hexs), mode="MULTIPLY"); cc.inputs[0].default_value = 1.0; L.new(gray(N, L, f_), cc.inputs[6])
    L.new(cc.outputs[2], B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.7; B.inputs["Specular IOR Level"].default_value = 0.3
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.004
    L.new(n1.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


def palmbark_mat(name, hexs):
    """coconut trunk: grey, ringed with leaf scars every ~7 cm, darker (wetter) near the ground."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 4.5; wv.inputs["Distortion"].default_value = 1.2; wv.inputs["Detail"].default_value = 2.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    n2 = noise(N, L, tc.outputs["Object"], 3.0, 3.0)
    ring = maprange(N, 0.0, 1.0, 0.78, 1.04, wv.outputs["Fac"], L)
    tone = maprange(N, 0.3, 0.7, 0.85, 1.06, n2.outputs["Fac"], L)
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    foot = maprange(N, 0.0, 2.5, 0.72, 1.0, sx.outputs["Z"], L)
    f_ = math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", ring.outputs["Result"], tone.outputs["Result"]), foot.outputs["Result"])
    cc = mixc(N, b=lin(hexs), mode="MULTIPLY"); cc.inputs[0].default_value = 1.0; L.new(gray(N, L, f_), cc.inputs[6])
    L.new(cc.outputs[2], B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.6; B.inputs["Specular IOR Level"].default_value = 0.3
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.006
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


FOL = r"S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Foliage cards (ChatGPT, ours)"


def fol_img(name):
    p_ = os.path.join(FOL, name)
    return p_ if os.path.exists(p_) else os.path.join(FOL, "GPT_ASSET_tamarind_sprigs_3x3_v1.png")


def leaf_mat(name, img, stops):
    """leaf cards: a ChatGPT sprig sheet (transparent PNG, 3x3 cells) cut out by its alpha; tone per tree (Object Info
    Random) and per card (face attribute cv); a little light through the leaves; wet (low roughness)."""
    m, N, L, B = mat(name)
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(img, check_existing=True); tx.interpolation = "Cubic"
    tx.image.alpha_mode = "STRAIGHT"
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["UV"], tx.inputs["Vector"])
    oi = N.new("ShaderNodeObjectInfo"); tone = N.new("ShaderNodeValToRGB"); ramp_set(tone, stops)
    L.new(oi.outputs["Random"], tone.inputs["Fac"])
    av = N.new("ShaderNodeAttribute"); av.attribute_name = "cv"
    bw_ = N.new("ShaderNodeRGBToBW"); L.new(tx.outputs["Color"], bw_.inputs[0])
    lf = maprange(N, 0.45, 0.85, 0.8, 1.1, bw_.outputs[0], L)
    cf = maprange(N, 0.0, 1.0, 0.84, 1.12, av.outputs["Fac"], L)
    col_ = mul_col(N, L, tone.outputs["Color"], math_(N, L, "MULTIPLY", lf.outputs["Result"], cf.outputs["Result"]))
    L.new(col_, B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.45; B.inputs["Specular IOR Level"].default_value = 0.4
    al = maprange(N, 0.3, 0.6, 0.0, 1.0, tx.outputs["Alpha"], L)
    tl = N.new("ShaderNodeBsdfTranslucent"); L.new(col_, tl.inputs["Color"])
    ms = N.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.2
    L.new(B.outputs[0], ms.inputs[1]); L.new(tl.outputs[0], ms.inputs[2])
    tr = N.new("ShaderNodeBsdfTransparent"); ma = N.new("ShaderNodeMixShader")
    L.new(al.outputs["Result"], ma.inputs[0]); L.new(tr.outputs[0], ma.inputs[1]); L.new(ms.outputs[0], ma.inputs[2])
    L.new(ma.outputs[0], N["Material Output"].inputs["Surface"])
    return m



VIL = r"S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Village set (ChatGPT generated, ours)"


def vil_img(set_, kind, noncolor=False):
    im = bpy.data.images.load(os.path.join(VIL, set_, f"{set_}_{kind}.png"), check_existing=True)
    if noncolor: im.colorspace_settings.name = "Non-Color"
    return im


def photo_mat(name, set_, tile, coords="UV", base="#ECEAE3", lum=(0.08, 0.70), gain=(0.45, 1.0), rough=(0.3, 0.8),
              bump=(0.6, 0.03), off=(0.0, 0.0, 0.0)):
    """2026-12-20 (user: "Finish Gajanur"): a photo texture set from ChatGPT's image tool (Library "Village set",
    maps by motion/_kit/acv_photo_pbr.py). tile = real size of one image in the coordinates used (UV metres, or object
    units with coords="BOX"). Two-tone: the photo's light and shade only, laid over one shade of white or grey (base)."""
    m, N, L, B = mat(name)
    tc = N.new("ShaderNodeTexCoord")
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY_ADD"
    vm.inputs[1].default_value = tuple(1.0 / t_ for t_ in tile); vm.inputs[2].default_value = off
    L.new(tc.outputs["UV" if coords == "UV" else "Object"], vm.inputs[0])

    def tex(kind, nc):
        t_ = N.new("ShaderNodeTexImage"); t_.image = vil_img(set_, kind, nc); t_.interpolation = "Cubic"
        if coords == "BOX": t_.projection = "BOX"; t_.projection_blend = 0.3
        L.new(vm.outputs[0], t_.inputs["Vector"]); return t_
    tb, th, tr = tex("BaseColor", False), tex("Height", True), tex("Roughness", True)
    bw_ = N.new("ShaderNodeRGBToBW"); L.new(tb.outputs["Color"], bw_.inputs[0])
    g_ = maprange(N, lum[0], lum[1], gain[0], gain[1], bw_.outputs[0], L)
    cc = mixc(N, b=lin(base), mode="MULTIPLY"); cc.inputs[0].default_value = 1.0; L.new(gray(N, L, g_.outputs["Result"]), cc.inputs[6])
    L.new(cc.outputs[2], B.inputs["Base Color"])
    r_ = maprange(N, 0.0, 1.0, rough[0], rough[1], tr.outputs["Color"], L); L.new(r_.outputs["Result"], B.inputs["Roughness"])
    B.inputs["Specular IOR Level"].default_value = 0.5
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[0]; bp.inputs["Distance"].default_value = bump[1]
    L.new(th.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


M = dict(
    wall=wall_mat("ACV_wall"),
    tile=photo_mat("ACV_tile", "ACV_tile_mangalore_wet", (3.2, 3.2, 1.0), base="#F2F0E9", lum=(0.04, 0.58), gain=(0.60, 1.10),
                   rough=(0.30, 0.78), bump=(0.45, 0.05)),    # wet Mangalore tiles, ~0.29 m channels, ~0.58 m courses (reads at 20-40 m)
    conc=wet_ground_mat("ACV_roof_concrete", ("#cfcdc6", "#d8d7d1", "#c2c0b9"), pud=0.0, rough=0.3, stones=False),
    thatch=fibre_mat("ACV_thatch", ("#8f8e88", "#9f9d97", "#adaba5"), 0.035),
    asb=fibre_mat("ACV_asbestos", ("#c6c6c1", "#d3d3ce", "#b6b7b2"), 0.146, rough=0.35, corrugated=True),
    hole=solid("ACV_dark_opening", "#151817", 0.9, 0.1),
    wood=solid("ACV_wood_paint", "#8d8f8a", 0.55, 0.4),
    plinth=wet_ground_mat("ACV_plinth", ("#b4b3ad", "#c1c0ba", "#a8a7a1"), rough=0.45, stones=False),
    door=solid("ACV_door_paint", "#7a7c77", 0.5, 0.4),
    blue=solid("ACV_old_blue", "#a8aaa5", 0.42, 0.45),              # the old house's blue pillars and door: mid grey (two-tone)
    redox=solid("ACV_red_oxide_floor", "#7b7c78", 0.25, 0.5),      # verandah floor, polished (grey in two-tone)
    iron=solid("ACV_iron", "#3a3c3b", 0.45, 0.5, 0.6),
    stone=wet_ground_mat("ACV_granite_wall", ("#8e8f8a", "#9d9e99", "#80817c"), rough=0.5, stones=True),
    newwall=solid("ACV_new_paint", "#e5e3dc", 0.8, 0.25),          # the new house (ChatGPT's bungalow white)
    trunk=photo_mat("ACV_trunk", "ACV_bark_tamarind", (1 / 12.0, 1 / 12.0, 1 / 6.0), coords="BOX", base="#a3a5a0",
                    lum=(0.08, 0.55), gain=(0.50, 1.08), rough=(0.55, 0.92), bump=(0.9, 0.004)),   # protos ~1 unit tall: 1 m ~ 1/12
    nut=solid("ACV_coconut", "#6f726d", 0.5, 0.4),
    tank=solid("ACV_black_tank", "#2b2d2c", 0.35, 0.5),
    brick=solid("ACV_brick", "#9c9b96", 0.8, 0.25),
    sand=wet_ground_mat("ACV_sand", ("#b3b1aa", "#c0beb7", "#a7a59e"), rough=0.6, stones=False),
    hay=fibre_mat("ACV_hay", ("#a3a19a", "#b2b0a9", "#94928b"), 0.05),
    pole=solid("ACV_concrete_pole", "#c4c3bd", 0.6, 0.3),
    steel=solid("ACV_steel", "#b0b2b2", 0.3, 0.5, 0.8),
    pvc=solid("ACV_pvc", "#8f918c", 0.4, 0.4),
    bund=wet_ground_mat("ACV_bund", ("#6e726d", "#787c77", "#82867f"), rough=0.55, grass=("#7c807a", 0.45), stones=False),
    ground=wet_ground_mat("ACV_village_ground", ("#5f615d", "#6a6c68", "#585a56"), pud=0.07, pud_scale=0.05, rough=0.45,
                          grass=("#686c66", 0.52)),
    tar=wet_ground_mat("ACV_tar", ("#595d59", "#626762", "#6b706b"), pud=0.14, pud_scale=0.09, rough=0.16),
    dirt=photo_mat("ACV_lane_dirt", "ACV_mud_lane_wet", (4.0, 4.0, 1.0), base="#7a7c78", lum=(0.06, 0.45), gain=(0.55, 1.10),
                   rough=(0.03, 0.80), bump=(0.7, 0.05), off=(-0.09, 0.0, 0.0)),   # ruts along the lane (UV v), puddles glossy
    gravel=wet_ground_mat("ACV_gravel_road", ("#6c6d69", "#767773", "#636460"), pud=0.16, pud_scale=0.1, rough=0.33),
    mud=photo_mat("ACV_mud_shoulder", "ACV_mud_lane_wet", (4.0, 4.0, 1.0), base="#62645f", lum=(0.06, 0.45), gain=(0.55, 1.10),
                  rough=(0.03, 0.80), bump=(0.7, 0.05), off=(0.37, 0.0, 0.0)),
    field=field_mat("ACV_fields"),
    tree=foliage_material("ACV_tree_rich", [(0.0, lin("#6f736e")), (0.5, lin("#858984")), (1.0, lin("#9a9e98"))], sheen="#b4b6b0"),
    leaf_tam=leaf_mat("ACV_leaf_tamarind", fol_img("GPT_ASSET_tamarind_sprigs_3x3_v1.png"),
                      [(0.0, lin("#6f736e")), (0.5, lin("#858984")), (1.0, lin("#9a9e98"))]),
    leaf_neem=leaf_mat("ACV_leaf_neem", fol_img("GPT_ASSET_neem_sprigs_3x3_v1.png"),
                       [(0.0, lin("#7a7e78")), (0.5, lin("#8f938d")), (1.0, lin("#a3a7a1"))]),
    palmbark=palmbark_mat("ACV_palm_trunk", "#999b96"),
    frond=leaf_mat("ACV_coconut_frond", fol_img("GPT_ASSET_coconut_frond_v1.png"),
                   [(0.0, lin("#666a65")), (0.5, lin("#747873")), (1.0, lin("#858984"))]),
    banleaf=leaf_mat("ACV_banana_leaf", fol_img("GPT_ASSET_banana_leaf_v1.png"),
                     [(0.0, lin("#8a8e88")), (0.6, lin("#979b95")), (1.0, lin("#a5a9a3"))]),
    palm=foliage_material("ACV_palm", [(0.0, lin("#7c807a")), (0.5, lin("#8c908a")), (1.0, lin("#a0a49e"))],
                          patch=(0.88, 1.1), sheen="#b4b6b0"),
    banana=foliage_material("ACV_banana", [(0.0, lin("#8a8e88")), (0.6, lin("#979b95")), (1.0, lin("#a5a9a3"))], patch=(0.9, 1.1),
                            sheen="#b4b6b0"),
    warm=emit_only("ACV_room_warm", "#F4A340", 2.2),
    cool=emit_only("ACV_room_tube", "#97dccf", 1.6),
    tvglow=emit_only("ACV_tv_flicker", "#a2e6e2", 0.9, see_through=True),
    bulb=emit_only("ACV_bulb", "#ffb257", 30.0, gradient=False),
    sodium=emit_only("ACV_sodium", "#ffa548", 16.0, gradient=False),
    tube=emit_only("ACV_tube", "#9ff2e4", 15.0, gradient=False),
    tvscreen=emit_only("ACV_tv_screen", "#aaeaf0", 2.0, gradient=False),
    wall_in=wall_mat("ACV_wall_inside"),
    ceil=solid("ACV_ceiling_wood", "#8a8b87", 0.75, 0.2),
    tvbody=solid("ACV_tv_body", "#222423", 0.4, 0.4),
    alm=solid("ACV_almirah", "#9a9c97", 0.35, 0.5, 0.5),
    frame=solid("ACV_photo_frame", "#4f514e", 0.5, 0.3),
)


def round_edges(m_, radius, samples=6):
    """2026-12-19 23:15 (user): "use a very tiny about of rounded edges, very tiny and subtle". A Cycles Bevel node in the
    normal chain rounds the shading of every edge within `radius`. It needs no welded geometry (our MB faces are separate),
    only faces of the same object, so whole houses round at their corners, sills, slabs and steps."""
    nt = m_.node_tree; done = 0
    for B in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        sock = B.inputs["Normal"]
        bev = nt.nodes.new("ShaderNodeBevel"); bev.samples = samples; bev.inputs["Radius"].default_value = radius
        if not sock.is_linked:
            nt.links.new(bev.outputs["Normal"], sock); done += 1
        elif sock.links[0].from_node.type == "BUMP" and not sock.links[0].from_node.inputs["Normal"].is_linked:
            nt.links.new(bev.outputs["Normal"], sock.links[0].from_node.inputs["Normal"]); done += 1
        else:
            nt.nodes.remove(bev)
    return done


ROUND = dict(wall=0.02, wall_in=0.015, tile=0.015, conc=0.02, asb=0.01, wood=0.01, plinth=0.02, door=0.008, blue=0.012,
             redox=0.01, iron=0.004, stone=0.02, newwall=0.02, tank=0.012, brick=0.015, pole=0.012, steel=0.005, pvc=0.006,
             ceil=0.01, tvbody=0.005, alm=0.006, frame=0.003)          # metres: ~2 cm on a house, a few mm on small things
log("rounded edges", {k_: round_edges(M[k_], r_) for k_, r_ in ROUND.items()})


def wet_gloss(m_, k, coat=0.0, coat_r=0.08):
    """2026-12-19 23:50 (user): "Try adding that touch of gloss to the rainy night gajanur scene too". Wet surfaces: roughness
    scaled by k (linked or not), an optional thin clear coat, so the lamps leave soft glossy highlights. A touch, not a mirror."""
    nt = m_.node_tree
    for B in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        r_ = B.inputs["Roughness"]
        if r_.is_linked:
            src = r_.links[0].from_socket; mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
            mm.inputs[1].default_value = k; nt.links.new(src, mm.inputs[0]); nt.links.new(mm.outputs[0], r_)
        else:
            r_.default_value *= k
        if coat: B.inputs["Coat Weight"].default_value = coat; B.inputs["Coat Roughness"].default_value = coat_r


GLOSS = dict(tile=(0.5, 0.45), conc=(0.6, 0.3), asb=(0.6, 0.3), wall=(0.75, 0.1), newwall=(0.65, 0.25), plinth=(0.55, 0.38),
             stone=(0.6, 0.2), pole=(0.6, 0.25), wood=(0.7, 0.25), door=(0.7, 0.3), blue=(0.7, 0.3), tank=(0.6, 0.35),
             brick=(0.7, 0.1), trunk=(0.6, 0.1), palmbark=(0.65, 0.1), leaf_tam=(0.5, 0.0), leaf_neem=(0.5, 0.0),
             frond=(0.5, 0.0), banleaf=(0.5, 0.0), ground=(0.8, 0.0), field=(0.85, 0.0), bund=(0.85, 0.0),
             thatch=(0.85, 0.0), hay=(0.85, 0.0))      # v2 23:58: v1 (k 0.6-0.8, coat <= 0.2) did not show
for k_, (kk, cc) in GLOSS.items():
    if k_ in M: wet_gloss(M[k_], kk, cc)
log("wet gloss", len(GLOSS))


def nightify(m_, sat, val):
    """night: surfaces darker and nearly colourless (build_plate_v2.py does the same to roofs at night, so only real
    lights read warm and the night grade's amber never catches a cream wall). ChatGPT's mood frame, 2026-12-19."""
    import colorsys
    nt = m_.node_tree; B = nt.nodes.get("Principled BSDF")
    if B is None: return
    sock = B.inputs["Base Color"]
    if sock.is_linked:
        src = sock.links[0].from_socket; hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
        nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], sock)
    else:
        r, g, b, a = sock.default_value; h, s_, v = colorsys.rgb_to_hsv(r, g, b)
        sock.default_value = (*colorsys.hsv_to_rgb(h, s_ * sat, v * val), a)


for k_, (sat_, val_) in dict(wall=(0.35, 0.30), tile=(0.45, 0.55), conc=(0.45, 0.45), thatch=(0.5, 0.6), asb=(0.5, 0.6),
                             plinth=(0.6, 0.7), door=(0.7, 0.75), wood=(0.7, 0.75), blue=(0.75, 0.8), redox=(0.7, 0.8),
                             stone=(0.6, 0.7), newwall=(0.22, 0.28), brick=(0.6, 0.6), sand=(0.6, 0.6), hay=(0.6, 0.6),
                             tree=(0.62, 0.42), palm=(0.65, 0.48), banana=(0.55, 0.40), field=(0.8, 1.15), bund=(0.75, 0.9),
                             ground=(0.8, 0.8), tar=(0.8, 0.85), dirt=(0.8, 0.85), gravel=(0.8, 0.85), mud=(0.8, 0.85),
                             trunk=(0.7, 0.7), nut=(0.6, 0.6), pole=(0.7, 0.75)).items():
    pass                       # two-tone (2026-12-19 22:40): colours are set directly, nightify retired
log("materials", len(M))


# ---------------------------------------------------------------- mesh builder
class MB:
    """faces into one bmesh; per-face attributes kept in lists and written after to_mesh (same order)."""

    def __init__(s, name, mats, attrs=None):
        s.name, s.mats = name, mats
        s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new("UVMap")
        s.attrs = attrs or {}; s.vals = {k: [] for k in s.attrs}; s.cur = {}

    def face(s, pts, mi=0, uvs=None):
        vs = [s.bm.verts.new(p) for p in pts]
        f = s.bm.faces.new(vs); f.material_index = mi
        if uvs is not None:
            for l_, uv in zip(f.loops, uvs): l_[s.uv].uv = uv
        for k, (t_, d_) in s.attrs.items(): s.vals[k].append(s.cur.get(k, d_))
        return f

    def finish(s, group=None, coll=None):
        me = bpy.data.meshes.new(s.name)
        for m_ in s.mats: me.materials.append(m_)                 # slots before to_mesh (Majestic gotcha 5)
        s.bm.to_mesh(me); s.bm.free()
        for k, (t_, d_) in s.attrs.items():
            a_ = me.attributes.new(k, t_, "FACE"); v = np.asarray(s.vals[k], np.float32)
            a_.data.foreach_set("color" if t_ == "FLOAT_COLOR" else "value", v.ravel())
        return new_obj(s.name, me, coll, group)


def R2(a):
    c_, s_ = math.cos(a), math.sin(a)
    return lambda x, y: (x * c_ - y * s_, x * s_ + y * c_)


def box(mb, cx, cy, rot, w, d, z0, h, mi, top=None, bottom=False):
    r = R2(rot); hw, hd = w / 2, d / 2
    P = [(cx + X, cy + Y) for X, Y in (r(x, y) for x, y in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)))]
    Ls = (w, d, w, d); u = 0.0
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        mb.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z0 + h), (a[0], a[1], z0 + h)], mi,
                [(u, z0), (u + Ls[i], z0), (u + Ls[i], z0 + h), (u, z0 + h)])
        u += Ls[i]
    if top is not None:
        mb.face([(x, y, z0 + h) for x, y in P], top, [(x, y) for x, y in P])
    if bottom:
        mb.face([(x, y, z0) for x, y in P[::-1]], mi)
    return P


def beam(mb, p0, p1, wdt, hgt, mi, up=(0, 0, 1)):
    p0 = Vector(p0); p1 = Vector(p1); ax = p1 - p0
    if ax.length < 1e-6: return
    ax.normalize(); side = ax.cross(Vector(up))
    if side.length < 1e-6: side = ax.cross(Vector((1, 0, 0)))
    side.normalize(); upv = side.cross(ax); upv.normalize()
    hw = side * (wdt / 2); hh = upv * (hgt / 2)
    c0 = [p0 - hw - hh, p0 + hw - hh, p0 + hw + hh, p0 - hw + hh]; c1 = [p1 - hw - hh, p1 + hw - hh, p1 + hw + hh, p1 - hw + hh]
    for i in range(4):
        mb.face([c0[i], c0[(i + 1) % 4], c1[(i + 1) % 4], c1[i]], mi)
    mb.face(c0[::-1], mi); mb.face(c1, mi)


def cyl(mb, x, y, z0, z1, r0, r1, mi, n=10):
    v0 = [(x + r0 * math.cos(2 * math.pi * i / n), y + r0 * math.sin(2 * math.pi * i / n), z0) for i in range(n)]
    v1 = [(x + r1 * math.cos(2 * math.pi * i / n), y + r1 * math.sin(2 * math.pi * i / n), z1) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        mb.face([v0[i], v0[j], v1[j], v1[i]], mi, [(i / n, z0), ((i + 1) / n, z0), ((i + 1) / n, z1), (i / n, z1)])
    mb.face(v1, mi)


def slope_uvs(pts):
    """roof UVs in metres: u along the eave (first edge), v up the slope from the eave line."""
    p0 = Vector(pts[0]); e = Vector(pts[1]) - p0; e.normalize(); out = []
    for q in pts:
        dq = Vector(q) - p0; u = dq.dot(e); out.append((u, (dq - e * u).length))
    return out


def roof_face(mb, pts, mi):
    mb.face(pts, mi, slope_uvs(pts))


def hip_roof(mb, cx, cy, rot, w, d, z, pitch, over, mi, cap_mi=None, gable=False, wall_mi=None):
    """hipped (or gabled) roof over a w x d plan, eaves at z, `over` m of overhang; ridge and hip tiles."""
    r = R2(rot); t_ = math.tan(math.radians(pitch))
    W2, D2 = w / 2 + over, d / 2 + over
    swap = D2 > W2
    if swap: W2, D2 = D2, W2
    rise = D2 * t_; Rx = 0.0 if False else (W2 if gable else W2 - D2)
    loc = lambda x, y, h: (lambda X, Y: (cx + X, cy + Y, z + h))(*(r(y, -x) if swap else r(x, y)))
    A, B_, C, D_ = loc(-W2, -D2, 0), loc(W2, -D2, 0), loc(W2, D2, 0), loc(-W2, D2, 0)
    r0, r1 = loc(-Rx, 0, rise), loc(Rx, 0, rise)
    roof_face(mb, [A, B_, r1, r0], mi); roof_face(mb, [C, D_, r0, r1], mi)
    if gable:
        # gable triangles are wall (set back by the overhang); the roof itself just ends
        if wall_mi is not None:
            Wg = W2 - over
            g0 = [loc(Wg, -D2 + over, 0), loc(Wg, D2 - over, 0), loc(Wg, 0, rise)]
            g1 = [loc(-Wg, D2 - over, 0), loc(-Wg, -D2 + over, 0), loc(-Wg, 0, rise)]
            mb.face(g0, wall_mi, [(0, z), (d, z), (d / 2, z + rise)]); mb.face(g1, wall_mi, [(0, z), (d, z), (d / 2, z + rise)])
    else:
        roof_face(mb, [B_, C, r1], mi); roof_face(mb, [D_, A, r0], mi)
    if cap_mi is not None:
        lift = Vector((0, 0, 0.05))
        beam(mb, Vector(r0) + lift, Vector(r1) + lift, 0.24, 0.12, cap_mi)
        if not gable:
            for a_, b_ in ((A, r0), (B_, r1), (C, r1), (D_, r0)):
                beam(mb, Vector(a_) + lift, Vector(b_) + lift, 0.2, 0.1, cap_mi)
    return rise


def shed_roof(mb, cx, cy, rot, w, z_hi, z_lo, depth, mi, side_over=0.25):
    """lean-to (verandah, kitchen): from the wall line (local y=0, height z_hi) out to local y=-depth (z_lo)."""
    r = R2(rot)
    loc = lambda x, y, zz: (lambda X, Y: (cx + X, cy + Y, zz))(*r(x, y))
    hw = w / 2 + side_over
    roof_face(mb, [loc(-hw, -depth, z_lo), loc(hw, -depth, z_lo), loc(hw, 0.0, z_hi), loc(-hw, 0.0, z_hi)], mi)


def wall_rect(cx, cy, rot, w, d, side, t, ow, z0, oh, off=0.015):
    """a rectangle on one outer wall of a w x d box: side 0 = front (-y), 1 = +x, 2 = back (+y), 3 = -x;
    t = offset along the wall from its middle. Returns its corners (outward facing) and the outward normal."""
    r = R2(rot)
    c_, tan, nrm = (((0, -d / 2 - off), (1, 0), (0, -1)), ((w / 2 + off, 0), (0, 1), (1, 0)),
                    ((0, d / 2 + off), (-1, 0), (0, 1)), ((-w / 2 - off, 0), (0, -1), (-1, 0)))[side]
    cl = (c_[0] + tan[0] * t, c_[1] + tan[1] * t); pts = []
    for dx, dz in ((-ow / 2, z0), (ow / 2, z0), (ow / 2, z0 + oh), (-ow / 2, z0 + oh)):
        X, Y = r(cl[0] + tan[0] * dx, cl[1] + tan[1] * dx); pts.append((cx + X, cy + Y, dz))
    n = r(*nrm)
    return pts, Vector((n[0], n[1], 0.0))


UV01 = [(0, 0), (1, 0), (1, 1), (0, 1)]


def opening(mbH, mbLit, H, side, t, ow, z0, oh, lit=None, frame_mi=None, bars_mi=None, shutters_mi=None, lit_mi=0):
    """door or window on house H (cx, cy, rot, w, d): a frame, the opening (dark, or a lit room on mbLit), bars and
    open shutters folded back against the wall. Returns (centre, normal) of the opening for lights."""
    cx, cy, rot, w, d = H
    if frame_mi is not None:
        pts, n = wall_rect(cx, cy, rot, w, d, side, t, ow + 0.16, z0 - 0.08, oh + 0.16, 0.01)
        mbH.face(pts, frame_mi)
    pts, n = wall_rect(cx, cy, rot, w, d, side, t, ow, z0, oh, 0.02)
    if lit is None: mbH.face(pts, M_IDX["hole"], UV01)
    else: mbLit.face(pts, lit_mi, UV01)
    if bars_mi is not None:
        nb = max(2, int(ow / 0.12))
        for i in range(1, nb):
            p0, _ = wall_rect(cx, cy, rot, w, d, side, t - ow / 2 + ow * i / nb, 0.0, z0, oh, 0.06)
            beam(mbH, p0[0], p0[3], 0.018, 0.018, bars_mi, up=tuple(n))
    if shutters_mi is not None:
        for sgn in (-1, 1):
            sp, _ = wall_rect(cx, cy, rot, w, d, side, t + sgn * (ow * 0.75 + 0.08), ow / 2, z0, oh, 0.035)
            mbH.face(sp, shutters_mi)
    c_ = sum((Vector(p) for p in pts), Vector()) / 4
    return c_, n


# ---------------------------------------------------------------- OSM lanes
def osm_lanes(path, R=520.0):
    keep = {"trunk": 7.0, "primary": 7.0, "secondary": 6.5, "tertiary": 6.0, "unclassified": 4.4,
            "residential": 3.6, "living_street": 3.4, "service": 3.0, "track": 3.0}
    nodes = {}; out = []
    for ev, el in ET.iterparse(path, events=("end",)):
        if el.tag == "node":
            nodes[el.get("id")] = (float(el.get("lat")), float(el.get("lon"))); el.clear()
        elif el.tag == "way":
            tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
            hw = tags.get("highway")
            if hw in keep:
                pts = [nodes[n_.get("ref")] for n_ in el.findall("nd") if n_.get("ref") in nodes]
                xy = [((lo - LON0) * MX, (la - LAT0) * MY) for la, lo in pts]
                if len(xy) > 1 and min(math.hypot(x, y) for x, y in xy) < R:
                    out.append(dict(cls=hw, w=keep[hw], pts=xy))
            el.clear()
        elif el.tag == "relation":
            el.clear()
    return out


def densify(pts, step):
    out = [tuple(pts[0])]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L_ = math.hypot(x1 - x0, y1 - y0); k = max(1, int(L_ / step))
        for i in range(1, k + 1): out.append((x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k))
    return out


def seg_dist(px, py, pts):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t_ = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L2))
        best = min(best, math.hypot(px - x0 - t_ * dx, py - y0 - t_ * dy))
    return best


lanes = osm_lanes(OSM)
for ln in lanes:   # the road past the two houses: "the main road at the village entrance" (The Hindu): old tar, 5 m
    ln["kind"] = "dirt" if ln["cls"] in ("residential", "living_street", "service", "track") else "gravel"
    if ln["cls"] in ("tertiary", "secondary", "primary", "trunk"): ln["kind"] = "tar"
    if (seg_dist(0.0, 3.0, ln["pts"]) < 6.0 or seg_dist(32.0, 3.0, ln["pts"]) < 4.0) and ln["cls"] in ("residential", "unclassified"):
        ln["kind"] = "tar"; ln["w"] = 5.0
log("OSM lanes", len(lanes), {k: sum(1 for l_ in lanes if l_["kind"] == k) for k in ("tar", "gravel", "dirt")})
LP, LW = [], []
for ln in lanes:
    for p_ in densify(ln["pts"], 2.0): LP.append(p_); LW.append(ln["w"] / 2)
LP = np.array(LP); LW = np.array(LW)


def lane_clear(x, y, rr):
    return float((np.hypot(LP[:, 0] - x, LP[:, 1] - y) - LW).min()) > rr


def lane_at(x, y):
    """direction (radians) of the nearest lane point."""
    i = int(np.argmin(np.hypot(LP[:, 0] - x, LP[:, 1] - y)))
    j = min(i + 1, len(LP) - 1); k = max(i - 1, 0)
    return math.atan2(LP[j, 1] - LP[k, 1], LP[j, 0] - LP[k, 0])


# ---------------------------------------------------------------- ground, roads
gm_ = bpy.data.meshes.new("ACV_ground"); bmg = bmesh.new(); bmesh.ops.create_grid(bmg, x_segments=1, y_segments=1, size=900.0)
gm_.materials.append(M["ground"]); bmg.to_mesh(gm_); bmg.free(); new_obj("ACV_ground", gm_)

mbR = MB("ACV_roads", [M["tar"], M["gravel"], M["dirt"], M["mud"]])


def ribbon(mb, pts, width, z, mi):
    P = np.array(densify(pts, 3.0)); n = len(P)
    T = np.zeros_like(P); T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T /= (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    A = P + Nn * width / 2; Bv = P - Nn * width / 2
    S_ = np.concatenate([[0.0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))])     # UV in metres: u across, v along
    for i in range(n - 1):
        mb.face([(Bv[i][0], Bv[i][1], z), (Bv[i + 1][0], Bv[i + 1][1], z), (A[i + 1][0], A[i + 1][1], z), (A[i][0], A[i][1], z)], mi,
                [(0.0, S_[i]), (0.0, S_[i + 1]), (width, S_[i + 1]), (width, S_[i])])


KI = {"tar": 0, "gravel": 1, "dirt": 2}
for i, ln in enumerate(lanes):
    ribbon(mbR, ln["pts"], ln["w"] + (2.2 if ln["kind"] == "tar" else 1.4), 0.022 + i * 0.0002, 3)     # muddy shoulders
for i, ln in enumerate(lanes):
    ribbon(mbR, ln["pts"], ln["w"], 0.05 + i * 0.0002 + (0.01 if ln["kind"] == "tar" else 0.0), KI[ln["kind"]])
mbR.finish()

# ---------------------------------------------------------------- the two houses (our reading of the layout)
OLD = (-3.0, 12.6, math.atan2(5.0, 31.0), 14.0, 9.0)        # front (local -y) faces the road, verandah 2.4 m deep
NEW = (22.5, -7.6, math.radians(-12.0) + math.pi, 12.5, 10.5)   # front faces north to the road, back to the fields
MAT_LIST = [M["wall"], M["tile"], M["conc"], M["thatch"], M["asb"], M["hole"], M["wood"], M["plinth"], M["door"],
            M["blue"], M["redox"], M["iron"], M["stone"], M["newwall"], M["tank"], M["brick"], M["sand"], M["pole"], M["steel"], M["pvc"], M["hay"],
            M["wall_in"], M["ceil"], M["tvbody"], M["alm"], M["frame"]]
M_IDX = {k: i for i, k in enumerate(["wall", "tile", "conc", "thatch", "asb", "hole", "wood", "plinth", "door", "blue", "redox",
                                     "iron", "stone", "newwall", "tank", "brick", "sand", "pole", "steel", "pvc", "hay",
                                     "wall_in", "ceil", "tvbody", "alm", "frame"])}
WATTR = {"wcol": ("FLOAT_COLOR", lin4("#d8d2c4")), "dcol": ("FLOAT_COLOR", lin4("#d8d2c4")), "dh": ("FLOAT", 0.0), "rtint": ("FLOAT", 0.5)}
LIGHTS = []        # (name, type, loc, rot-normal, power, colour, size, group)


def area_light(name, loc, normal, power, colour, sx, sy, group, push=0.25):
    li = bpy.data.lights.new(name, "AREA"); li.shape = "RECTANGLE"; li.size = sx; li.size_y = sy
    li.energy = power; li.color = colour
    ob = new_obj(name, li, group=group)
    ob.location = Vector(loc) + Vector(normal) * push
    # an area light shines along its local -Z: point -Z out of the wall
    ob.rotation_euler = Vector(normal).to_track_quat("-Z", "Y").to_euler()
    return ob


def point_light(name, loc, power, colour, radius, group):
    li = bpy.data.lights.new(name, "POINT"); li.energy = power; li.color = colour; li.shadow_soft_size = radius
    ob = new_obj(name, li, group=group); ob.location = loc
    return ob


WARM = (1.0, 0.52, 0.16); TUBE = (0.42, 1.0, 0.90); TVC = (0.50, 0.92, 1.0); SODIUM = (1.0, 0.56, 0.20)   # two-tone

# ---- the old house: real rooms behind real openings, lit by their own bulbs and the TV (2026-12-19 v2)
def walls_with_holes(mb, bx, by, rot, w, d, z0, h, t, holes, mi_out, mi_in, ext, inn, mi_rev=None):
    """the four walls of a w x d block, t thick, with real openings. holes: (side, tc, ow, hz0, oh) in opening()'s
    convention (side 0 front -y, 1 +x, 2 back +y, 3 -x; tc from the wall's middle along its tangent). Outer faces take
    the `ext` face attributes, inner faces and reveals `inn` / `ext`."""
    r = R2(rot)
    Wp = lambda x, y, z: (bx + r(x, y)[0], by + r(x, y)[1], z)
    sides = [((-w / 2, -d / 2), (1, 0), (0, -1), w), ((w / 2, -d / 2), (0, 1), (1, 0), d),
             ((w / 2, d / 2), (-1, 0), (0, 1), w), ((-w / 2, d / 2), (0, -1), (-1, 0), d)]
    for si, (st, tg, nm, L_) in enumerate(sides):
        hs = [(L_ / 2 + tc - ow / 2, L_ / 2 + tc + ow / 2, hz0, hz0 + oh) for (s_, tc, ow, hz0, oh) in holes if s_ == si]
        ub = sorted(set([0.0, L_] + [v for hh in hs for v in hh[:2]]))
        zb = sorted(set([z0, z0 + h] + [v for hh in hs for v in hh[2:]]))

        def P(u, z, inner):
            k = t if inner else 0.0
            return Wp(st[0] + tg[0] * u - nm[0] * k, st[1] + tg[1] * u - nm[1] * k, z)
        for i in range(len(ub) - 1):
            for j in range(len(zb) - 1):
                u0, u1, za, zc = ub[i], ub[i + 1], zb[j], zb[j + 1]
                um, zm = (u0 + u1) / 2, (za + zc) / 2
                if any(hh[0] <= um <= hh[1] and hh[2] <= zm <= hh[3] for hh in hs): continue
                mb.cur = ext
                mb.face([P(u0, za, 0), P(u1, za, 0), P(u1, zc, 0), P(u0, zc, 0)], mi_out, [(u0, za), (u1, za), (u1, zc), (u0, zc)])
                iu0, iu1 = max(u0, t), min(u1, L_ - t)
                if iu1 > iu0 + 1e-4:
                    mb.cur = inn
                    mb.face([P(iu1, za, 1), P(iu0, za, 1), P(iu0, zc, 1), P(iu1, zc, 1)], mi_in, [(iu1, za), (iu0, za), (iu0, zc), (iu1, zc)])
        mb.cur = ext
        for (u0, u1, ha, hb) in hs:
            for pa, pb in (((u0, ha), (u0, hb)), ((u1, hb), (u1, ha)), ((u0, hb), (u1, hb)), ((u1, ha), (u0, ha))):
                mb.face([P(pa[0], pa[1], 0), P(pb[0], pb[1], 0), P(pb[0], pb[1], 1), P(pa[0], pa[1], 1)], mi_rev if mi_rev is not None else mi_in,
                        [(0, pa[1]), (1, pb[1]), (1, pb[1]), (0, pa[1])])


def ring(mb, H, side, tc, ow, z0, oh, fw, mi, sill=True):
    """a frame round an opening on the outer wall face (four strips, the hole stays open)."""
    cx_, cy_, rot_, w_, d_ = H
    for tt, ww, zz, hh in ((tc - ow / 2 - fw / 2, fw, z0 - (fw if sill else 0.0), oh + fw * (2 if sill else 1)),
                           (tc + ow / 2 + fw / 2, fw, z0 - (fw if sill else 0.0), oh + fw * (2 if sill else 1)),
                           (tc, ow, z0 + oh, fw)) + (((tc, ow, z0 - fw, fw),) if sill else ()):
        pts, _ = wall_rect(cx_, cy_, rot_, w_, d_, side, tt, ww, zz, hh, 0.012)
        mb.face(pts, mi)


mbO = MB("ACV_old_house", MAT_LIST, WATTR)
mbTV = MB("ACV_old_house_tv", [M["tvscreen"]])
cx, cy, rot, w, d = OLD
r_ = R2(rot)
L2W = lambda x, y, z=0.0: (cx + r_(x, y)[0], cy + r_(x, y)[1], z)
VD = 2.4; PL_ = 0.45; WH = 2.85; TW = 0.3                                              # verandah depth, plinth, wall height, wall
EXT = dict(wcol=lin4("#dcd6c8"), dcol=lin4("#2c5a97"), dh=PL_ + 0.95, rtint=0.55)       # white lime, blue dado (Google photos)
INT = dict(wcol=lin4("#cbd6cc"), dcol=lin4("#6e8c86"), dh=PL_ + 1.0, rtint=0.5)          # inside: pale green lime, teal dado
mbO.cur = EXT
box(mbO, cx, cy, rot, w, d, 0.0, PL_, M_IDX["plinth"], top=M_IDX["redox"])            # plinth; red oxide verandah and floors
for k_ in range(2):                                                                    # two steps at the middle of the front
    sx_, sy_ = L2W(0.0, -d / 2 - 0.3 * (k_ + 0.5))[:2]
    box(mbO, sx_, sy_, rot, 1.8, 0.3, 0.0, PL_ - 0.15 * (k_ + 1), M_IDX["plinth"], top=M_IDX["plinth"])
MB_D = d - VD; mcx, mcy = L2W(0.0, VD / 2)[:2]                                         # main block behind the verandah
M2W = lambda x, y, z=0.0: (mcx + r_(x, y)[0], mcy + r_(x, y)[1], z)
HM = (mcx, mcy, rot, w, MB_D)
HOLES = [(0, 0.0, 1.0, PL_, 2.05), (0, -3.6, 0.95, PL_ + 0.8, 1.1), (0, 3.6, 0.95, PL_ + 0.8, 1.1),
         (3, 0.4, 0.95, PL_ + 0.8, 1.1), (1, -0.6, 0.95, PL_ + 0.8, 1.1), (2, -3.0, 0.9, PL_ + 0.8, 1.0)]
walls_with_holes(mbO, mcx, mcy, rot, w, MB_D, PL_, WH, TW, HOLES, M_IDX["wall"], M_IDX["wall_in"], EXT, INT)
mbO.cur = EXT
for hi_, (side_, tc_, ow_, z0_, oh_) in enumerate(HOLES):
    door_ = hi_ == 0
    ring(mbO, HM, side_, tc_, ow_, z0_, oh_, 0.09, M_IDX["blue"] if door_ else M_IDX["wood"], sill=not door_)
    if door_: continue
    nb = 7
    for i in range(1, nb):                                                             # iron bars at mid-wall
        p0, nrm_ = wall_rect(mcx, mcy, rot, w, MB_D, side_, tc_ - ow_ / 2 + ow_ * i / nb, 0.0, z0_, oh_, -TW / 2)
        beam(mbO, p0[0], p0[3], 0.02, 0.02, M_IDX["iron"], up=tuple(nrm_))
    for sgn in (-1, 1):                                                                # blue shutters, open against the wall
        sp, _ = wall_rect(mcx, mcy, rot, w, MB_D, side_, tc_ + sgn * (ow_ * 0.75 + 0.1), ow_ / 2, z0_, oh_, 0.035)
        mbO.face(sp, M_IDX["blue"])
bd_, _ = wall_rect(mcx, mcy, rot, w, MB_D, 2, 2.5, 0.9, PL_, 1.95, 0.012)               # the back door, shut
mbO.face(bd_, M_IDX["door"])
for hx_, ang_ in ((-0.5, 100.0), (0.5, 80.0)):                                         # the blue door's two leaves, open inward
    a_ = math.radians(ang_); hy_ = -MB_D / 2 + TW + 0.03
    X, Y = M2W(hx_ + math.cos(a_) * 0.25, hy_ + math.sin(a_) * 0.25)[:2]
    box(mbO, X, Y, rot + a_, 0.5, 0.045, PL_, 2.03, M_IDX["blue"], top=M_IDX["blue"])
for px_ in (-4.5, 4.5):                                                                # partitions, each with a doorway at the back
    X, Y = M2W(px_, 0.0)[:2]
    walls_with_holes(mbO, X, Y, rot, 0.2, MB_D - 2 * TW, PL_, WH, 0.1, [(1, 1.2, 0.85, PL_, 2.0), (3, -1.2, 0.85, PL_, 2.0)],
                     M_IDX["wall_in"], M_IDX["wall_in"], INT, INT)
mbO.cur = INT
ix0, ix1, iy0, iy1 = -w / 2 + TW, w / 2 - TW, -MB_D / 2 + TW, MB_D / 2 - TW
mbO.face([M2W(ix0, iy1, PL_ + WH - 0.002), M2W(ix1, iy1, PL_ + WH - 0.002), M2W(ix1, iy0, PL_ + WH - 0.002), M2W(ix0, iy0, PL_ + WH - 0.002)],
         M_IDX["ceil"])                                                                # wooden ceiling under the tiles
# the hall: TV on a stand against the west partition (screen to the east), a steel almirah, a bench, framed photos
tvx, tvy = -4.4 + 0.36, 0.5
X, Y = M2W(tvx, tvy)[:2]; box(mbO, X, Y, rot, 0.6, 0.95, PL_, 0.72, M_IDX["wood"], top=M_IDX["wood"])
X, Y = M2W(tvx - 0.02, tvy)[:2]; box(mbO, X, Y, rot, 0.48, 0.6, PL_ + 0.72, 0.47, M_IDX["tvbody"], top=M_IDX["tvbody"])
sxf = tvx - 0.02 + 0.245
mbTV.face([M2W(sxf, tvy + 0.25, PL_ + 0.78), M2W(sxf, tvy - 0.25, PL_ + 0.78), M2W(sxf, tvy - 0.25, PL_ + 1.14), M2W(sxf, tvy + 0.25, PL_ + 1.14)], 0, UV01)
X, Y = M2W(2.4, MB_D / 2 - TW - 0.27)[:2]; box(mbO, X, Y, rot, 0.95, 0.5, PL_, 1.85, M_IDX["alm"], top=M_IDX["alm"])
X, Y = M2W(4.4 - 0.42, -0.7)[:2]; box(mbO, X, Y, rot, 0.8, 1.9, PL_, 0.45, M_IDX["wood"], top=M_IDX["wood"])
for px_ in (-1.5, -0.7, 0.1):
    yb = MB_D / 2 - TW - 0.012
    mbO.face([M2W(px_ - 0.2, yb, PL_ + 1.75), M2W(px_ + 0.2, yb, PL_ + 1.75), M2W(px_ + 0.2, yb, PL_ + 2.25), M2W(px_ - 0.2, yb, PL_ + 2.25)], M_IDX["frame"])
mbO.cur = EXT
fx_, fy_ = L2W(0.0, VD - d / 2)[:2]
rise = hip_roof(mbO, mcx, mcy, rot, w, MB_D, PL_ + WH, 27.0, 0.45, M_IDX["tile"], cap_mi=M_IDX["tile"])
shed_roof(mbO, fx_, fy_, rot, w, PL_ + WH - 0.1, PL_ + 2.0, VD + 0.35, M_IDX["tile"], side_over=0.25)   # verandah lean-to
for px_ in (-5.4, -1.8, 1.8, 5.4):                                                      # turned blue pillars (photos)
    X, Y = L2W(px_, -d / 2 + 0.32)[:2]
    cyl(mbO, X, Y, PL_, PL_ + 0.18, 0.15, 0.15, M_IDX["blue"], 12)
    cyl(mbO, X, Y, PL_ + 0.18, PL_ + 1.95, 0.105, 0.09, M_IDX["blue"], 12)
    cyl(mbO, X, Y, PL_ + 1.95, PL_ + 2.05, 0.15, 0.15, M_IDX["blue"], 12)
beam(mbO, L2W(-w / 2 - 0.1, -d / 2 + 0.32, PL_ + 2.1), L2W(w / 2 + 0.1, -d / 2 + 0.32, PL_ + 2.1), 0.18, 0.16, M_IDX["wood"])
# rear courtyard: granite compound wall, a kitchen lean-to with asbestos sheets, a TV antenna on a pole
for a_, b_ in (((-w / 2 - 0.3, d / 2), (-w / 2 - 0.3, d / 2 + 9)), ((-w / 2 - 0.3, d / 2 + 9), (w / 2 + 0.3, d / 2 + 9)),
               ((w / 2 + 0.3, d / 2 + 9), (w / 2 + 0.3, d / 2))):
    beam(mbO, L2W(*a_, 0.7), L2W(*b_, 0.7), 0.35, 1.4, M_IDX["stone"])
kx_, ky_ = L2W(w / 2 - 2.0, d / 2 + 1.6)[:2]
mbO.cur = dict(wcol=lin4("#cfc6b3"), dcol=lin4("#cfc6b3"), dh=0.0, rtint=0.5)
box(mbO, kx_, ky_, rot, 3.6, 3.2, 0.0, 2.3, M_IDX["wall"])
sk_ = L2W(w / 2 - 2.0, d / 2 + 0.0)[:2]
shed_roof(mbO, sk_[0], sk_[1], rot + math.pi, 3.6, 2.55, 2.1, 3.5, M_IDX["asb"])
ax_ = L2W(3.0, d / 2 - 0.5)
cyl(mbO, ax_[0], ax_[1], PL_ + WH, PL_ + WH + 4.2, 0.03, 0.025, M_IDX["iron"], 6)
for k_ in range(6):                                                                     # Yagi elements
    yy = 0.35 * k_ - 0.9
    beam(mbO, L2W(3.0 - 0.6 + 0.05 * k_, d / 2 - 0.5 + yy, PL_ + WH + 4.0), L2W(3.0 + 0.6 - 0.05 * k_, d / 2 - 0.5 + yy, PL_ + WH + 4.0), 0.015, 0.015, M_IDX["iron"])
beam(mbO, L2W(3.0, d / 2 - 1.4, PL_ + WH + 4.0), L2W(3.0, d / 2 + 0.9, PL_ + WH + 4.0), 0.02, 0.02, M_IDX["iron"])
oldo = mbO.finish(group="old"); mbTV.finish(group="tv")
# lights: the porch bulb on its flex, the hall's bulb, a dim bulb in the west room, the TV (its own light group for post)
bl_ = L2W(0.7, -d / 2 + 1.25, PL_ + 2.2)
hb_ = M2W(0.4, 0.3, PL_ + WH - 0.42)
bm_ = MB("ACV_old_bulbs", [M["bulb"], M["iron"]])
for p_ in (bl_, hb_):
    bmesh.ops.create_uvsphere(bm_.bm, u_segments=10, v_segments=6, radius=0.045, matrix=Matrix.Translation(p_))
    beam(bm_, Vector(p_) + Vector((0, 0, 0.04)), Vector(p_) + Vector((0, 0, 0.4)), 0.006, 0.006, 1)
bm_.finish(group="old")
point_light("ACV_L_old_porch", Vector(bl_) - Vector((0, 0, 0.06)), 160.0, WARM, 0.03, "old")
point_light("ACV_L_old_hall", Vector(hb_) - Vector((0, 0, 0.06)), 700.0, WARM, 0.03, "old")
point_light("ACV_L_old_west", Vector(M2W(-5.75, 0.0, PL_ + WH - 0.45)), 120.0, WARM, 0.03, "old")
tvn = Vector((r_(1.0, 0.0)[0], r_(1.0, 0.0)[1], 0.0))
area_light("ACV_L_tv", Vector(M2W(sxf, tvy, PL_ + 0.96)), tvn, 45.0, TVC, 0.5, 0.36, "tv", push=0.04)
log("old house", len(oldo.data.polygons), "faces")

# ---- the new house (2000: just built, house-warming due; a plain concrete house, its real form unknown)
mbN = MB("ACV_new_house", MAT_LIST, WATTR)
mbNL = MB("ACV_new_house_rooms", [M["cool"], M["warm"]])
cx, cy, rot, w, d = NEW
r_ = R2(rot)
L2W = lambda x, y, z=0.0: (cx + r_(x, y)[0], cy + r_(x, y)[1], z)
mbN.cur = dict(wcol=lin4("#d4c39e"), dcol=lin4("#b9a985"), dh=0.6 + 0.35, rtint=0.5)
box(mbN, cx, cy, rot, w, d, 0.0, 0.6, M_IDX["plinth"], top=M_IDX["plinth"])
box(mbN, cx, cy, rot, w, d, 0.6, 3.0, M_IDX["wall"])
box(mbN, cx, cy, rot, w + 0.3, d + 0.3, 3.6, 0.15, M_IDX["conc"], top=M_IDX["conc"])                 # RCC slab
for a_, b_, ln_ in (((-w / 2, -d / 2), (w / 2, -d / 2), w), ((w / 2, -d / 2), (w / 2, d / 2), d), ((w / 2, d / 2), (-w / 2, d / 2), w),
                    ((-w / 2, d / 2), (-w / 2, -d / 2), d)):
    beam(mbN, L2W(*a_, 3.75 + 0.38), L2W(*b_, 3.75 + 0.38), 0.14, 0.76, M_IDX["wall"])               # parapet
sx_, sy_ = L2W(-w / 2 + 1.6, d / 2 - 1.7)[:2]
box(mbN, sx_, sy_, rot, 3.0, 3.2, 3.75, 2.6, M_IDX["wall"])                                           # stair room
box(mbN, sx_, sy_, rot, 3.3, 3.5, 6.35, 0.14, M_IDX["conc"], top=M_IDX["conc"])
tk_ = L2W(-w / 2 + 1.6, d / 2 - 1.7)
cyl(mbN, tk_[0], tk_[1], 6.49, 7.65, 0.55, 0.55, M_IDX["tank"], 14)                                   # black water tank
px0, py0 = L2W(0.0, -d / 2 - 1.0)[:2]                                                                 # front portico
box(mbN, px0, py0, rot, 4.2, 2.0, 3.2, 0.14, M_IDX["conc"], top=M_IDX["conc"])
for sgn in (-1, 1):
    X, Y = L2W(sgn * 1.85, -d / 2 - 1.85)[:2]; box(mbN, X, Y, rot, 0.28, 0.28, 0.6, 2.6, M_IDX["wall"])
HN = (cx, cy, rot, w, d)
nd_c, nd_n = opening(mbN, mbNL, HN, 0, 0.0, 1.05, 0.6, 2.1, frame_mi=M_IDX["door"])
for t_ in (-3.6, 3.6): opening(mbN, mbNL, HN, 0, t_, 1.2, 1.5, 1.2, frame_mi=M_IDX["wood"], bars_mi=M_IDX["iron"])
for t_ in (-3.0, 2.8): opening(mbN, mbNL, HN, 1, t_, 1.2, 1.5, 1.2, frame_mi=M_IDX["wood"], bars_mi=M_IDX["iron"])
for t_ in (-2.8, 3.0): opening(mbN, mbNL, HN, 3, t_, 1.2, 1.5, 1.2, frame_mi=M_IDX["wood"], bars_mi=M_IDX["iron"])
nb_c, nb_n = opening(mbN, mbNL, HN, 2, 2.6, 1.2, 1.5, 1.2, lit=True, lit_mi=0, frame_mi=M_IDX["wood"], bars_mi=M_IDX["iron"])  # back room: tube light
opening(mbN, mbNL, HN, 2, -2.4, 0.9, 0.6, 2.0, frame_mi=M_IDX["door"])
# compound wall with a gate on the road side; sand and bricks left from the building work
for a_, b_ in (((-w / 2 - 3, -d / 2 - 3.2), (-1.6, -d / 2 - 3.2)), ((1.6, -d / 2 - 3.2), (w / 2 + 3, -d / 2 - 3.2)),
               ((w / 2 + 3, -d / 2 - 3.2), (w / 2 + 3, d / 2 + 4)), ((w / 2 + 3, d / 2 + 4), (-w / 2 - 3, d / 2 + 4)),
               ((-w / 2 - 3, d / 2 + 4), (-w / 2 - 3, -d / 2 - 3.2))):
    mbN.cur = dict(wcol=lin4("#c9b994"), dcol=lin4("#9d8f72"), dh=0.4, rtint=0.5)
    beam(mbN, L2W(*a_, 0.75), L2W(*b_, 0.75), 0.23, 1.5, M_IDX["wall"])
for sgn in (-1, 1):
    X, Y = L2W(sgn * 1.75, -d / 2 - 3.2)[:2]; box(mbN, X, Y, rot, 0.42, 0.42, 0.0, 1.85, M_IDX["wall"], top=M_IDX["conc"])
    for k_ in range(9):
        gx = sgn * (0.2 + 0.15 * k_)
        beam(mbN, L2W(gx, -d / 2 - 3.2, 0.1), L2W(gx, -d / 2 - 3.2, 1.55), 0.02, 0.02, M_IDX["iron"])
    beam(mbN, L2W(sgn * 0.12, -d / 2 - 3.2, 1.5), L2W(sgn * 1.55, -d / 2 - 3.2, 1.5), 0.03, 0.04, M_IDX["iron"])
    beam(mbN, L2W(sgn * 0.12, -d / 2 - 3.2, 0.15), L2W(sgn * 1.55, -d / 2 - 3.2, 0.15), 0.03, 0.04, M_IDX["iron"])
sp_ = L2W(4.5, d / 2 + 2.2)
bms = bmesh.new(); bmesh.ops.create_cone(bms, cap_ends=False, segments=12, radius1=1.6, radius2=0.15, depth=1.0)
for v_ in bms.verts: v_.co.z += 0.5; v_.co.x = v_.co.x * 1.3 + sp_[0]; v_.co.y += sp_[1]
for f_ in bms.faces: mbN.face([v_.co.copy() for v_ in f_.verts], M_IDX["sand"])
bms.free()
for k_ in range(3):
    X, Y = L2W(-3.5 + 1.1 * k_, d / 2 + 2.4)[:2]; box(mbN, X, Y, rot, 1.0, 1.4, 0.0, 0.9, M_IDX["brick"], top=M_IDX["brick"])
newo = mbN.finish(group="new"); mbNL.finish(group="new")
area_light("ACV_L_new_back", nb_c, nb_n, 30.0, TUBE, 1.2, 1.2, "new", push=0.12)
pb_ = L2W(0.0, -d / 2 - 1.6, 3.05)
point_light("ACV_L_new_portico", pb_, 55.0, WARM, 0.04, "new")
bmn = MB("ACV_new_bulb", [M["bulb"]]); bmesh.ops.create_uvsphere(bmn.bm, u_segments=10, v_segments=6, radius=0.045,
                                                                 matrix=Matrix.Translation(Vector(pb_) + Vector((0, 0, 0.05))))
bmn.finish(group="new")
log("new house", len(newo.data.polygons), "faces")

# ---- the new borewell (the visit's reason: its puja on 28 Jul), the labourers' shed (12 held there), hay
mbF = MB("ACV_farm_props", MAT_LIST, WATTR)
bw = (9.0, -27.0)
box(mbF, bw[0], bw[1], 0.0, 1.3, 1.3, 0.0, 0.15, M_IDX["conc"], top=M_IDX["conc"])
cyl(mbF, bw[0], bw[1], 0.15, 0.62, 0.09, 0.09, M_IDX["steel"], 12)
cyl(mbF, bw[0], bw[1], 0.62, 0.68, 0.12, 0.12, M_IDX["steel"], 12)
box(mbF, bw[0] + 1.2, bw[1] + 0.2, 0.0, 0.12, 0.12, 0.0, 1.8, M_IDX["wood"])                            # starter on a post
box(mbF, bw[0] + 1.2, bw[1] + 0.12, 0.0, 0.34, 0.16, 1.15, 0.42, M_IDX["steel"], top=M_IDX["steel"])
beam(mbF, (bw[0] + 0.1, bw[1], 0.45), (bw[0] + 0.3, bw[1] - 6.0, 0.08), 0.08, 0.08, M_IDX["pvc"])
box(mbF, bw[0] + 0.6, bw[1] - 7.0, 0.0, 2.3, 1.3, 0.0, 0.85, M_IDX["conc"], top=M_IDX["hole"])         # cement tank, water in it
shed = (-27.0, -37.0, math.radians(4.0), 9.0, 4.2)
mbF.cur = dict(wcol=lin4("#8d6f5a"), dcol=lin4("#8d6f5a"), dh=0.0, rtint=0.5)
sx_, sy_, srot, sw_, sd_ = shed; rs_ = R2(srot)
S2W = lambda x, y, z=0.0: (sx_ + rs_(x, y)[0], sy_ + rs_(x, y)[1], z)
for a_, b_ in (((-sw_ / 2, -sd_ / 2), (-sw_ / 2, sd_ / 2)), ((-sw_ / 2, sd_ / 2), (sw_ / 2, sd_ / 2)), ((sw_ / 2, sd_ / 2), (sw_ / 2, -sd_ / 2))):
    beam(mbF, S2W(*a_, 0.95), S2W(*b_, 0.95), 0.23, 1.9, M_IDX["wall"])
for k_ in range(4):
    X, Y = S2W(-sw_ / 2 + 0.2 + k_ * (sw_ - 0.4) / 3, -sd_ / 2 + 0.15)[:2]; box(mbF, X, Y, srot, 0.15, 0.15, 0.0, 1.95, M_IDX["wood"])
hip_roof(mbF, sx_, sy_, srot, sw_, sd_, 1.95, 18.0, 0.35, M_IDX["asb"], gable=True, wall_mi=M_IDX["wall"])
box(mbF, sx_, sy_, srot, sw_ - 0.5, sd_ - 0.5, 0.0, 0.05, M_IDX["plinth"], top=M_IDX["plinth"])
for hx_, hy_, hr_ in ((-37.5, -29.0, 1.7), (-34.0, -25.5, 1.4)):
    bms = bmesh.new(); bmesh.ops.create_cone(bms, cap_ends=False, segments=14, radius1=hr_, radius2=0.12, depth=hr_ * 2.1)
    for v_ in bms.verts: v_.co.z += hr_ * 1.05; v_.co.x += hx_; v_.co.y += hy_
    for f_ in bms.faces: mbF.face([v_.co.copy() for v_ in f_.verts], M_IDX["hay"], slope_uvs([v_.co for v_ in f_.verts]))
    bms.free()
mbF.finish(group="village")
shb = S2W(0.0, 0.3, 1.75)
point_light("ACV_L_shed", shb, 60.0, WARM, 0.03, "village")
bsh = MB("ACV_shed_bulb", [M["bulb"]]); bmesh.ops.create_uvsphere(bsh.bm, u_segments=8, v_segments=5, radius=0.04,
                                                                  matrix=Matrix.Translation(Vector(shb) + Vector((0, 0, 0.05))))
bsh.finish(group="village")

# ---------------------------------------------------------------- field plots and bunds
ZONES = [(-140, -650, 37, -22), (-650, -650, -140, -62), (50, -650, 650, -195), (-650, 235, 650, 650),
         (270, -195, 650, 235), (-650, -62, -290, 235)]


def in_field(x, y):
    return any(a <= x <= c and b <= y <= d_ for a, b, c, d_ in ZONES)


def bsp(x0, y0, x1, y1, dep=0):
    w_, h_ = x1 - x0, y1 - y0; big = max(w_, h_)
    far = math.hypot((x0 + x1) / 2, (y0 + y1) / 2) > 380
    lim = 90 if far else 48
    if big < 22 or (big < lim and random.random() < 0.4) or dep > 10:
        return [(x0, y0, x1, y1)]
    if w_ > h_ * 1.1 or (abs(w_ - h_) < 0.1 * big and random.random() < 0.5):
        s_ = x0 + w_ * random.uniform(0.33, 0.67); return bsp(x0, y0, s_, y1, dep + 1) + bsp(s_, y0, x1, y1, dep + 1)
    s_ = y0 + h_ * random.uniform(0.33, 0.67); return bsp(x0, y0, x1, s_, dep + 1) + bsp(x0, s_, x1, y1, dep + 1)


plots = []
for z_ in ZONES: plots += bsp(*z_)
mbP = MB("ACV_field_plots", [M["field"]], {"kind": ("FLOAT", 0.0), "rnd": ("FLOAT", 0.5), "dir": ("FLOAT", 0.0)})
mbB = MB("ACV_bunds", [M["bund"]])
BANANA_PLOT = None; GROVES = []
for (x0, y0, x1, y1) in plots:
    cxp, cyp = (x0 + x1) / 2, (y0 + y1) / 2
    u = random.random()
    kind = 0 if u < 0.30 else 1 if u < 0.60 else 2 if u < 0.80 else 3 if u < 0.88 else 4
    if x0 <= 0 <= x1 and y0 <= -50 <= y1:
        BANANA_PLOT = (x0, y0, x1, y1); kind = 2
    if x0 <= -27 <= x1 and y0 <= -37 <= y1: kind = 2                     # the shed's plot: grass round it
    if (cxp > 60 or cxp < -300) and random.random() < 0.35 and math.hypot(cxp, cyp) < 520:
        GROVES.append((x0, y0, x1, y1)); kind = 2
    mbP.cur = dict(kind=float(kind), rnd=random.random(), dir=float(random.random() < 0.5))
    mbP.face([(x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02)], 0)
    if math.hypot(cxp, cyp) < 520:
        for a_, b_ in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            beam(mbB, (a_[0], a_[1], 0.13), (b_[0], b_[1], 0.13), 0.5, 0.22, 0)
mbP.finish(); mbB.finish()
log("plots", len(plots), "groves", len(GROVES), "banana plot", BANANA_PLOT)

# ---------------------------------------------------------------- village houses (made up, fewer than today)
RESERVED = [(OLD[0], OLD[1], 15.0), (NEW[0], NEW[1], 14.5), (bw[0], bw[1], 6.0), (shed[0], shed[1], 7.0), (43.0, 1.0, 4.0)]
houses = []


def village_p(x, y):
    if in_field(x, y): return 0.0
    if y < -22 and -140 <= x <= 37: return 0.0
    if y < 3.0 and -75 <= x <= 45: return 0.12
    d_ = math.hypot((x + 15) / 1.15, (y - 75) / 0.85)
    return float(np.clip(1.1 - d_ / 250.0, 0.0, 0.95))


def spot_ok(x, y, rr):
    for sx2, sy2, sr2 in RESERVED:
        if math.hypot(x - sx2, y - sy2) < sr2 + rr: return False
    for h in houses:
        if math.hypot(x - h["cx"], y - h["cy"]) < (rr + h["rr"]) * 0.74: return False
    return True


KINDS = [("T", 0.40), ("G", 0.16), ("F", 0.19), ("H", 0.09), ("S", 0.16)]


def pick_kind():
    u = random.random(); a = 0.0
    for k_, p_ in KINDS:
        a += p_
        if u < a: return k_
    return "T"


def dims(k_):
    if k_ in "TG": return random.uniform(6, 11), random.uniform(5, 8.5), random.uniform(2.6, 3.1)
    if k_ == "F": return random.uniform(6, 11.5), random.uniform(6, 10), random.uniform(3.0, 3.4)
    if k_ == "H": return random.uniform(4, 6.5), random.uniform(3.5, 5), random.uniform(2.0, 2.3)
    return random.uniform(5, 9), random.uniform(4, 6), random.uniform(2.4, 2.8)


for ln in lanes:
    pts = densify(ln["pts"], 1.0)
    if len(pts) < 3: continue
    P = np.array(pts); i = random.randint(0, 6)
    while i < len(P) - 2:
        px_, py_ = P[i]; tx_, ty_ = P[i + 1] - P[i - 1] if i > 0 else P[i + 1] - P[i]
        a_ = math.atan2(ty_, tx_); nx_, ny_ = -math.sin(a_), math.cos(a_)
        for sgn in (1, -1):
            k_ = pick_kind(); w_, d_, h_ = dims(k_)
            off = ln["w"] / 2 + random.uniform(0.6, 3.2) + d_ / 2
            hx_, hy_ = px_ + nx_ * off * sgn, py_ + ny_ * off * sgn
            rr = math.hypot(w_, d_) / 2
            if random.random() > village_p(hx_, hy_): continue
            if not lane_clear(hx_, hy_, min(w_, d_) / 2 + 0.4) or not spot_ok(hx_, hy_, rr): continue
            houses.append(dict(cx=hx_, cy=hy_, rot=a_ + (0.0 if sgn > 0 else math.pi), w=w_, d=d_, h=h_, k=k_, rr=rr))
        i += random.randint(7, 13)
for _ in range(2600):                                                           # inside the blocks: yards, sheds, houses
    hx_, hy_ = random.uniform(-300, 280), random.uniform(-200, 240)
    if random.random() > village_p(hx_, hy_) * 0.55: continue
    k_ = pick_kind(); w_, d_, h_ = dims(k_); rr = math.hypot(w_, d_) / 2
    if not lane_clear(hx_, hy_, rr + 2.0) or not spot_ok(hx_, hy_, rr): continue
    houses.append(dict(cx=hx_, cy=hy_, rot=lane_at(hx_, hy_) + random.choice((0.0, math.pi / 2, math.pi, -math.pi / 2)) + random.uniform(-0.08, 0.08),
                       w=w_, d=d_, h=h_, k=k_, rr=rr))
log("village houses", len(houses))

WALLC = [("#cfc8b8", 0.28), ("#b8ab92", 0.15), ("#a9b4b6", 0.10), ("#bfa79c", 0.07), ("#a8b096", 0.10), ("#9a8a74", 0.16), ("#c4bcae", 0.14)]
DADOC = ["#3a5f8f", "#4a6b4a", "#6b3a35", "#6b6b66", "#2f5d7a"]


def wpick():
    u = random.random(); a = 0.0
    for c_, p_ in WALLC:
        a += p_
        if u < a: return c_
    return WALLC[0][0]


mbV = MB("ACV_village", MAT_LIST, WATTR)
mbVL = MB("ACV_village_lit", [M["warm"], M["cool"]])
nlit = 0
for h in houses:
    cx, cy, rot, w, d, hh, k_ = h["cx"], h["cy"], h["rot"], h["w"], h["d"], h["h"], h["k"]
    plinth = 0.0 if k_ == "H" else random.uniform(0.2, 0.45)
    wc = "#8a7259" if k_ == "H" else ("#7b6a5c" if (k_ == "S" and random.random() < 0.5) else wpick())
    dc = random.choice(DADOC) if (k_ in "TGF" and random.random() < 0.38) else wc
    mbV.cur = dict(wcol=tuple(v * 0.6 for v in lin(wc)) + (1.0,), dcol=tuple(v * 0.6 for v in lin(dc)) + (1.0,), dh=plinth + random.uniform(0.75, 1.0), rtint=random.random())
    if plinth > 0: box(mbV, cx, cy, rot, w, d, 0.0, plinth, M_IDX["plinth"], top=M_IDX["plinth"])
    box(mbV, cx, cy, rot, w, d, plinth, hh, M_IDX["wall"])
    ztop = plinth + hh
    if k_ == "T": hip_roof(mbV, cx, cy, rot, w, d, ztop, random.uniform(24, 30), 0.45, M_IDX["tile"], cap_mi=M_IDX["tile"])
    elif k_ == "G": hip_roof(mbV, cx, cy, rot, w, d, ztop, random.uniform(24, 30), 0.4, M_IDX["tile"], cap_mi=M_IDX["tile"], gable=True, wall_mi=M_IDX["wall"])
    elif k_ == "H": hip_roof(mbV, cx, cy, rot, w, d, ztop, 36.0, 0.6, M_IDX["thatch"])
    elif k_ == "S": hip_roof(mbV, cx, cy, rot, w, d, ztop, 16.0, 0.35, M_IDX["asb"], gable=True, wall_mi=M_IDX["wall"])
    else:
        box(mbV, cx, cy, rot, w + 0.2, d + 0.2, ztop, 0.13, M_IDX["conc"], top=M_IDX["conc"])
        r2_ = R2(rot)
        for a_, b_ in (((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2))):
            A_ = (cx + r2_(*a_)[0], cy + r2_(*a_)[1], ztop + 0.13 + 0.3); B2 = (cx + r2_(*b_)[0], cy + r2_(*b_)[1], ztop + 0.13 + 0.3)
            beam(mbV, A_, B2, 0.12, 0.6, M_IDX["wall"])
        if random.random() < 0.3:
            tx2, ty2 = cx + r2_(w / 4, d / 4)[0], cy + r2_(w / 4, d / 4)[1]
            cyl(mbV, tx2, ty2, ztop + 0.13, ztop + 1.2, 0.5, 0.5, M_IDX["tank"], 12)
    if k_ in "TG" and random.random() < 0.3:                                    # a verandah on posts
        r2_ = R2(rot); fx2, fy2 = cx + r2_(0, -d / 2)[0], cy + r2_(0, -d / 2)[1]
        shed_roof(mbV, fx2, fy2, rot, w * 0.8, ztop - 0.1, ztop - 0.75, 1.8, M_IDX["tile"], side_over=0.1)
        for sgn in (-0.38, 0.0, 0.38):
            X, Y = cx + r2_(sgn * w, -d / 2 - 1.65)[0], cy + r2_(sgn * w, -d / 2 - 1.65)[1]
            box(mbV, X, Y, rot, 0.12, 0.12, 0.0, ztop - 0.75, M_IDX["wood"])
    HH = (cx, cy, rot, w, d)
    lit_door = random.random() < 0.03; lit_cool = random.random() < 0.3
    opening(mbV, mbVL, HH, 0, random.uniform(-w / 4, w / 4), 0.85, plinth, min(1.9, hh - 0.3),
            lit=True if lit_door else None, lit_mi=1 if lit_cool else 0, frame_mi=M_IDX["door"])
    nlit += lit_door
    for side_ in (0, 1, 2, 3):
        if side_ == 0 and w < 6.5: continue
        if random.random() < (0.85 if side_ == 0 else 0.45):
            Lw = w if side_ in (0, 2) else d
            lw_ = random.random() < 0.035
            opening(mbV, mbVL, HH, side_, random.uniform(-Lw / 3, Lw / 3) + (Lw / 4 if side_ == 0 else 0.0), 0.8, plinth + 0.8, min(1.0, hh - 1.2),
                    lit=True if lw_ else None, lit_mi=1 if (lit_cool and random.random() < 0.7) else 0, frame_mi=M_IDX["wood"],
                    bars_mi=M_IDX["iron"] if k_ in "TGF" else None)
            nlit += lw_
mbV.finish(group="village"); mbVL.finish(group="village")
log("village built, lit openings", nlit)

# ---------------------------------------------------------------- poles, wires, the street lamp at the junction
mbW = MB("ACV_poles", [M["pole"], M["iron"], M["tube"], M["sodium"]])
wires = []
for ln in lanes:
    if seg_dist(0, 0, ln["pts"]) > 260: continue
    pts = densify(ln["pts"], 1.0); P = np.array(pts)
    if len(P) < 40: continue
    prev = None
    for i in range(random.randint(0, 10), len(P) - 1, 36):
        tx_, ty_ = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; a_ = math.atan2(ty_, tx_)
        nx_, ny_ = -math.sin(a_), math.cos(a_); o_ = ln["w"] / 2 + 0.9
        X, Y = P[i][0] + nx_ * o_, P[i][1] + ny_ * o_
        if not lane_clear(X, Y, 0.3): continue
        box(mbW, X, Y, a_, 0.17, 0.17, 0.0, 8.0, 0)
        beam(mbW, (X - math.cos(a_) * 0.6, Y - math.sin(a_) * 0.6, 7.6), (X + math.cos(a_) * 0.6, Y + math.sin(a_) * 0.6, 7.6), 0.07, 0.07, 1)
        top = Vector((X, Y, 7.7))
        if prev is not None and (top - prev).length < 60: wires.append((prev, top))
        prev = top
jx, jy = 45.0, 4.0                                                                 # the junction lamp (the only one)
box(mbW, jx, jy, 0.3, 0.17, 0.17, 0.0, 7.5, 0)
beam(mbW, (jx, jy, 6.6), (jx - 1.1, jy - 0.4, 6.75), 0.05, 0.05, 1)
beam(mbW, (jx - 0.75, jy - 0.27, 6.68), (jx - 1.35, jy - 0.49, 6.68), 0.07, 0.05, 3)
sx_, sy_ = 7.5, 7.4                                                                # our reading: a tube lamp by the old house
box(mbW, sx_, sy_, 0.17, 0.17, 0.17, 0.0, 7.2, 0)
beam(mbW, (sx_, sy_, 6.3), (sx_, sy_ - 1.15, 6.45), 0.05, 0.05, 1)
beam(mbW, (sx_ - 0.3, sy_ - 1.05, 6.38), (sx_ + 0.3, sy_ - 1.05, 6.38), 0.035, 0.035, 2)
mbW.finish(group="street")
area_light("ACV_L_street", Vector((jx - 1.05, jy - 0.38, 6.6)), Vector((0, 0, -1)), 260.0, SODIUM, 0.3, 0.2, "street", push=0.02)
area_light("ACV_L_street_tube", Vector((sx_, sy_ - 1.05, 6.32)), Vector((0, 0, -1)), 220.0, TUBE, 0.6, 0.12, "street", push=0.02)
cu = bpy.data.curves.new("ACV_wires", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.008; cu.bevel_resolution = 0
for a_, b_ in wires:
    for dz in (0.0, -0.35):
        sp = cu.splines.new("POLY"); sp.points.add(8)
        for k_ in range(9):
            t_ = k_ / 8; p_ = a_.lerp(b_, t_); p_.z += dz - 0.5 * 4 * t_ * (1 - t_)
            sp.points[k_].co = (p_.x, p_.y, p_.z, 1)
cu.materials.append(M["iron"]); new_obj("ACV_wires", cu, group="street")
log("poles, wires", len(wires))

# ---------------------------------------------------------------- vegetation: CH01 crowns, coconut palms, bananas
def crown(parts, name, squash=0.9, sub=2, jitter=0.12):
    bm = bmesh.new()
    for cx_, cy_, cz_, r in parts:
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        for v in tmp.verts:
            k = random.uniform(1 - jitter, 1 + jitter)
            v.co = Vector((cx_ + v.co.x * k, cy_ + v.co.y * k, cz_ + v.co.z * squash * k))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= zmin + 0.10
    return bm


def lumps(n, spread, r0, r1, z0, z1):
    return [(random.uniform(-spread, spread), random.uniform(-spread, spread), random.uniform(z0, z1), random.uniform(r0, r1))
            for _ in range(n)]


def tree_proto(name, parts, trunk_h, squash=0.9, sub=2):
    bm = crown(parts, name, squash, sub)
    for v in bm.verts: v.co.z += trunk_h
    for f in bm.faces: f.material_index = 1; f.smooth = True
    me_ = bpy.data.meshes.new(name); me_.materials.append(M["trunk"]); me_.materials.append(M["tree"])
    bm.to_mesh(me_); bm.free()
    mb_ = MB(name + "_t", [M["trunk"]]); cyl(mb_, 0, 0, 0.0, trunk_h + 0.25, 0.07, 0.045, 0, 8)
    tm = bpy.data.meshes.new("tmp"); mb_.bm.to_mesh(tm); mb_.bm.free()
    bm2 = bmesh.new(); bm2.from_mesh(me_); bm2.from_mesh(tm); bpy.data.meshes.remove(tm)
    bm2.to_mesh(me_); bm2.free()
    return me_


def ribbon(bm, uvl, cvl, pts, side, Lf, w_over_len, cu, v0, v1, droop0, droop1, mi, cvv, cols=(-1.0, -0.55, 0.0, 0.55, 1.0)):
    """one leaf as a ribbon: the texture's full width across (cu = where its midrib sits, 0-1), its length along the bent
    midrib (v0 at the stalk, v1 at the tip); both halves droop from the midrib by droop0 at the stalk to droop1 at the tip."""
    W = Lf * w_over_len; n = len(pts) - 1; rows = []
    for k, (pc, dv) in enumerate(pts):
        up = dv.cross(side).normalized(); phi = math.radians(droop0 + (droop1 - droop0) * k / n); row = []
        for t in cols:
            d = W * (cu if t < 0 else 1.0 - cu) * abs(t); ph = phi * (0.6 + 0.4 * abs(t))
            co = pc + side * (math.copysign(d, t) * math.cos(ph)) - up * (d * math.sin(ph))
            row.append((bm.verts.new(co), (cu + t * (cu if t < 0 else 1.0 - cu), v0 + (v1 - v0) * k / n)))
        rows.append(row)
    for k in range(n):
        for c in range(len(cols) - 1):
            q = (rows[k][c], rows[k][c + 1], rows[k + 1][c + 1], rows[k + 1][c])
            f = bm.faces.new([v for v, _ in q]); f.material_index = mi; f[cvl] = cvv
            for lp, (_, uv) in zip(f.loops, q): lp[uvl].uv = uv


def palm_proto(name, H, lean, nfr, seed):
    rr_ = random.Random(seed); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); cvl = bm.faces.layers.float.new("cv")
    ring = []; n = 8
    for k in range(15):                                       # trunk: tapered, leaning, a slight curve
        t = k / 14; z = t * H; ox = lean * H * t ** 1.6; r = 0.21 - 0.07 * t
        ring.append([bm.verts.new((ox + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for k in range(14):
        for i in range(n):
            f = bm.faces.new((ring[k][i], ring[k][(i + 1) % n], ring[k + 1][(i + 1) % n], ring[k + 1][i])); f.material_index = 0
    top = Vector((lean * H, 0, H))
    for i in range(nfr + 3):                                  # fronds (the last 3 old ones hang down) as textured ribbons
        hang = i >= nfr
        az = 2 * math.pi * i / nfr + rr_.uniform(-0.2, 0.2) if not hang else rr_.uniform(0, 2 * math.pi)
        el = math.radians(rr_.uniform(-35, 40) if not hang else rr_.uniform(-80, -62)); Lf = rr_.uniform(4.0, 5.2) * (0.85 if hang else 1.0)
        d0 = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        side = Vector((-math.sin(az), math.cos(az), 0))
        p = top.copy(); dvec = d0.copy(); steps = 14; pts = []
        for s_ in range(steps + 1):
            pts.append((p.copy(), dvec.copy()))
            dvec = (dvec + Vector((0, 0, -0.07 - 0.02 * s_ / steps))).normalized(); p = p + dvec * (Lf / steps)
        ribbon(bm, uvl, cvl, pts, side, Lf, 0.511, 0.487, 0.010, 0.989, 38 if not hang else 62, 58 if not hang else 75, 1,
               rr_.uniform(0.35, 1.0) if not hang else rr_.uniform(0.0, 0.15))
    for k in range(rr_.randint(5, 9)):                         # coconuts
        a = rr_.uniform(0, 2 * math.pi); c_ = top + Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, -0.45 + rr_.uniform(-0.1, 0.1)))
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=0.13)
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free()
        oldv = set(bm.verts); oldf = set(bm.faces); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
        for v in bm.verts:
            if v not in oldv: v.co += c_
        for f in bm.faces:
            if f not in oldf: f.material_index = 2
    me_ = bpy.data.meshes.new(name)
    for m_ in (M["palmbark"], M["frond"], M["nut"]): me_.materials.append(m_)
    bm.to_mesh(me_); bm.free()
    return me_


def banana_proto(name, seed):
    """banana plant: a smooth pseudostem and 9 torn leaves as textured ribbons (ChatGPT leaf: midrib u 0.490, stalk v 0.009,
    tip v 0.9915, width 0.509 x length), plus 2 dead leaves hanging down the stem."""
    rr_ = random.Random(seed); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); cvl = bm.faces.layers.float.new("cv")
    st = 2.2
    ring0 = [bm.verts.new((0.12 * math.cos(2 * math.pi * i / 7), 0.12 * math.sin(2 * math.pi * i / 7), 0)) for i in range(7)]
    ring1 = [bm.verts.new((0.08 * math.cos(2 * math.pi * i / 7), 0.08 * math.sin(2 * math.pi * i / 7), st)) for i in range(7)]
    for i in range(7):
        f = bm.faces.new((ring0[i], ring0[(i + 1) % 7], ring1[(i + 1) % 7], ring1[i])); f.material_index = 0
    for i in range(11):
        dead = i >= 9
        az = 2 * math.pi * i / 9 + rr_.uniform(-0.3, 0.3) if not dead else rr_.uniform(0, 2 * math.pi)
        el = math.radians(rr_.uniform(10, 60) if not dead else rr_.uniform(-82, -70)); Lf = rr_.uniform(1.6, 2.3) * (0.8 if dead else 1.0)
        d0 = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); side = Vector((-math.sin(az), math.cos(az), 0))
        p = Vector((0, 0, st - (0.25 if dead else 0.0))); dv = d0.copy(); pts = []
        for s_ in range(9):
            pts.append((p.copy(), dv.copy())); dv = (dv + Vector((0, 0, -0.12 if not dead else -0.02))).normalized(); p = p + dv * (Lf / 8)
        ribbon(bm, uvl, cvl, pts, side, Lf, 0.509, 0.490, 0.009, 0.9915, 12 if not dead else 40, 30 if not dead else 55, 1,
               rr_.uniform(0.3, 1.0) if not dead else rr_.uniform(0.0, 0.12))
    me_ = bpy.data.meshes.new(name)
    for m_ in (M["banana"], M["banleaf"]): me_.materials.append(m_)
    bm.to_mesh(me_); bm.free()
    return me_


def proto_coll(name, protos):
    c_ = bpy.data.collections.new(name); scn.collection.children.link(c_)
    for nm, me_ in protos: c_.objects.link(bpy.data.objects.new(nm, me_))
    bpy.context.view_layer.layer_collection.children[name].exclude = True
    return c_


def scatter(name, coll, x, y, kind, scale, rotz, relief, group=None):
    pm = bpy.data.meshes.new(name + "_pts"); pm.vertices.add(len(x))
    pm.vertices.foreach_set("co", np.stack([x, y, np.zeros_like(x)], -1).astype(np.float32).ravel())
    for an, at, val in (("kind", "INT", kind), ("scale", "FLOAT", scale), ("rot", "FLOAT", rotz), ("relief", "FLOAT", relief)):
        pm.attributes.new(an, at, "POINT").data.foreach_set("value", np.asarray(val, np.int32 if at == "INT" else np.float32))
    ob = new_obj(name, pm, group=group)
    ng = bpy.data.node_groups.new("ACV_scatter_" + name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    GN = ng.nodes; GL = ng.links
    gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
    m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
    ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    na_s = GN.new("GeometryNodeInputNamedAttribute"); na_s.data_type = "FLOAT"; na_s.inputs["Name"].default_value = "scale"
    na_r = GN.new("GeometryNodeInputNamedAttribute"); na_r.data_type = "FLOAT"; na_r.inputs["Name"].default_value = "rot"
    na_k = GN.new("GeometryNodeInputNamedAttribute"); na_k.data_type = "INT"; na_k.inputs["Name"].default_value = "kind"
    cxyz = GN.new("ShaderNodeCombineXYZ")
    GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"]); GL.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True; GL.new(na_k.outputs["Attribute"], iop.inputs["Instance Index"])
    GL.new(na_r.outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
    GL.new(na_s.outputs["Attribute"], iop.inputs["Scale"]); GL.new(iop.outputs["Instances"], go.inputs[0])
    ob.modifiers.new("scatter", "NODES").node_group = ng
    return ob


def leafy_proto(name, seed, lobes, trunk_h, rr=(0.10, 0.18), branches=3):
    """a crown of many small leaf clumps on the shell of one or more lobes (cx, cy, cz, rx, ry, rz, n), a core inside
    each lobe so no gaps show, a trunk and branches below. Smooth shaded; the CH01 foliage material."""
    rr_ = random.Random(seed); bm = bmesh.new()

    def sph(c, sx, sy, sz, sub, jit):
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=1.0)
        for v in tmp.verts:
            k = rr_.uniform(1 - jit, 1 + jit)
            v.co = Vector((c[0] + v.co.x * sx * k, c[1] + v.co.y * sy * k, c[2] + v.co.z * sz * k))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    for (cx_, cy_, cz_, rx, ry, rz, n) in lobes:
        sph((cx_, cy_, cz_), rx * 0.8, ry * 0.8, rz * 0.8, 3, 0.04)
        for _ in range(n):
            dz = rr_.uniform(-0.55, 1.0); a = rr_.uniform(0, 2 * math.pi); sn = math.sqrt(max(0.0, 1 - dz * dz))
            u = rr_.uniform(0.74, 1.0); r = rr_.uniform(*rr)
            sph((cx_ + math.cos(a) * sn * rx * u, cy_ + math.sin(a) * sn * ry * u, cz_ + dz * rz * u), r, r, r * 0.85, 2, 0.12)
    for f in bm.faces: f.material_index = 1; f.smooth = True
    mbt = MB(name + "_t", [M["trunk"]])
    cyl(mbt, 0, 0, 0.0, trunk_h + 0.12, 0.055, 0.04, 0, 8)
    for i in range(branches):
        a = 2 * math.pi * i / branches + rr_.uniform(-0.4, 0.4)
        lx, ly, lz, rx, ry, rz, n = lobes[i % len(lobes)]
        beam(mbt, (0, 0, trunk_h * 0.8), (lx + math.cos(a) * rx * 0.55, ly + math.sin(a) * ry * 0.55, lz - rz * 0.15), 0.035, 0.035, 0)
    tm = bpy.data.meshes.new("tmp"); mbt.bm.to_mesh(tm); mbt.bm.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
    me_ = bpy.data.meshes.new(name); me_.materials.append(M["trunk"]); me_.materials.append(M["tree"])
    bm.to_mesh(me_); bm.free()
    return me_


def limb(bm, p0, p1, r0, r1, n=6):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    if d.length < 1e-6: return
    z = d.normalized(); x = z.orthogonal().normalized(); y = z.cross(x)
    ra = [bm.verts.new(p0 + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r0) for i in range(n)]
    rb = [bm.verts.new(p1 + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r1) for i in range(n)]
    for i in range(n):
        f = bm.faces.new((ra[i], ra[(i + 1) % n], rb[(i + 1) % n], rb[i])); f.material_index = 0; f.smooth = True


def card_proto(name, seed, lobes, trunk_h, leaf_m, branches=4, cards=34, csize=(0.034, 0.056), clump_r=(0.08, 0.15), core=0.25):
    """a tree of leaf cards (ChatGPT sprig sheets): trunk, main limbs and twigs you can see in the gaps; leaf clumps on the
    shell of each lobe (cx, cy, cz, rx, ry, rz, n clumps), cards facing up and out, a sparse core inside. Proto units:
    the scatter scales by the tree's height in metres, so a card is about 0.3-0.9 m across."""
    rr_ = random.Random(seed); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    top = Vector((0, 0, trunk_h))
    limb(bm, (0, 0, 0), (0, 0, trunk_h + 0.05), 0.044, 0.03, 8)
    clumps = []
    for (cx_, cy_, cz_, rx, ry, rz, n) in lobes:
        lc = Vector((cx_, cy_, cz_))
        for _ in range(n):
            dz = rr_.uniform(-0.5, 1.0); a = rr_.uniform(0, 2 * math.pi); sn = math.sqrt(max(0.0, 1 - dz * dz)); u = rr_.uniform(0.72, 1.0)
            clumps.append((Vector((cx_ + math.cos(a) * sn * rx * u, cy_ + math.sin(a) * sn * ry * u, cz_ + dz * rz * u)), rr_.uniform(*clump_r), lc))
    mains = []
    for i in range(branches):
        a = 2 * math.pi * i / branches + rr_.uniform(-0.4, 0.4)
        lx, ly, lz, rx, ry, rz, n = lobes[i % len(lobes)]
        end = Vector((lx + math.cos(a) * rx * 0.6, ly + math.sin(a) * ry * 0.6, lz + rz * rr_.uniform(-0.2, 0.25)))
        mid = top.lerp(end, 0.5) + Vector((rr_.uniform(-0.05, 0.05), rr_.uniform(-0.05, 0.05), 0.04))
        limb(bm, top, mid, 0.027, 0.019); limb(bm, mid, end, 0.019, 0.009); mains.append((top, mid, end))
    if mains:
        for (c, r, lc) in clumps[::2]:
            t0_, m_, e_ = min(mains, key=lambda mm: (mm[2] - c).length)
            s_ = m_.lerp(e_, rr_.uniform(0.0, 0.9))
            limb(bm, s_, c.lerp(lc, 0.2), 0.011, 0.004, 4)
    n0 = len(bm.faces); cv = []

    def card(p, nrm, s):
        t1 = nrm.orthogonal().normalized(); ang = rr_.uniform(0, 2 * math.pi)
        t1 = (t1 * math.cos(ang) + nrm.cross(t1) * math.sin(ang)).normalized(); t2 = nrm.cross(t1)
        f = bm.faces.new([bm.verts.new(p + (t1 * a_ + t2 * b_) * s) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        f.material_index = 1
        cell = rr_.randrange(9); u0 = (cell % 3) / 3.0; v0 = (cell // 3) / 3.0; e = 1 / 3.0
        uvs = [(u0, v0), (u0 + e, v0), (u0 + e, v0 + e), (u0, v0 + e)]
        if rr_.random() < 0.5: uvs = [uvs[1], uvs[0], uvs[3], uvs[2]]
        for l_, uv in zip(f.loops, uvs): l_[uvl].uv = uv
        cv.append(rr_.random())
    for (c, r, lc) in clumps:
        out_ = c - lc; out_ = out_.normalized() if out_.length > 1e-6 else Vector((0, 0, 1))
        for k in range(cards):
            p = c + Vector((rr_.gauss(0, r * 0.5), rr_.gauss(0, r * 0.5), rr_.gauss(0, r * 0.35)))
            nrm = (out_ * 0.55 + Vector((0, 0, 0.65)) + Vector((rr_.uniform(-0.5, 0.5), rr_.uniform(-0.5, 0.5), rr_.uniform(-0.3, 0.3)))).normalized()
            card(p, nrm, rr_.uniform(*csize))
    for (cx_, cy_, cz_, rx, ry, rz, n) in lobes:                     # sparse core
        for k in range(int(n * cards * core)):
            dz = rr_.uniform(-0.6, 0.9); a = rr_.uniform(0, 2 * math.pi); sn = math.sqrt(max(0.0, 1 - dz * dz)); u = rr_.uniform(0.3, 0.75)
            p = Vector((cx_ + math.cos(a) * sn * rx * u, cy_ + math.sin(a) * sn * ry * u, cz_ + dz * rz * u))
            card(p, Vector((rr_.uniform(-0.4, 0.4), rr_.uniform(-0.4, 0.4), 1.0)).normalized(), rr_.uniform(*csize))
    me_ = bpy.data.meshes.new(name); me_.materials.append(M["trunk"]); me_.materials.append(leaf_m)
    bm.to_mesh(me_); bm.free()
    a_ = me_.attributes.new("cv", "FLOAT", "FACE"); a_.data.foreach_set("value", np.asarray([0.5] * n0 + cv, np.float32))
    return me_


TP = proto_coll("ACV_tree_protos", [   # names sort alphabetically = instance index (leaf cards, two-tone 2026-12-19)
    ("r0_broad", card_proto("r0", 11, [(0, 0, 0.70, 0.62, 0.62, 0.36, 70), (0.25, 0.1, 0.86, 0.36, 0.36, 0.24, 26)], 0.30, M["leaf_tam"])),
    ("r1_round", card_proto("r1", 12, [(0, 0, 0.70, 0.52, 0.52, 0.48, 78)], 0.22, M["leaf_neem"])),
    ("r2_flat", card_proto("r2", 13, [(0, 0, 0.68, 0.70, 0.66, 0.26, 88)], 0.38, M["leaf_tam"], branches=5)),
    ("r3_tall", card_proto("r3", 14, [(0, 0, 0.85, 0.34, 0.34, 0.5, 46), (0, 0.05, 1.25, 0.25, 0.25, 0.3, 26)], 0.30, M["leaf_neem"])),
    ("r4_clump", card_proto("r4", 15, [(-0.25, 0, 0.65, 0.45, 0.42, 0.38, 52), (0.3, 0.12, 0.74, 0.42, 0.40, 0.36, 46)], 0.28, M["leaf_tam"], branches=5)),
    ("r5_shrub", card_proto("r5", 16, [(0, 0, 0.30, 0.5, 0.5, 0.3, 42)], 0.04, M["leaf_neem"], branches=3, clump_r=(0.07, 0.13))),
])
TP_OLD = proto_coll("ACV_tree_protos_old_blobs", [   # the leafy blob crowns, kept for reference (not instanced)
    ("r0_broad", leafy_proto("r0", 11, [(0, 0, 0.70, 0.62, 0.62, 0.36, 70), (0.25, 0.1, 0.86, 0.36, 0.36, 0.24, 26)], 0.30)),
    ("r1_round", leafy_proto("r1", 12, [(0, 0, 0.70, 0.52, 0.52, 0.48, 78)], 0.22)),
    ("r2_flat", leafy_proto("r2", 13, [(0, 0, 0.68, 0.70, 0.66, 0.26, 88)], 0.38, branches=4)),
    ("r3_tall", leafy_proto("r3", 14, [(0, 0, 0.85, 0.34, 0.34, 0.5, 46), (0, 0.05, 1.25, 0.25, 0.25, 0.3, 26)], 0.30)),
    ("r4_clump", leafy_proto("r4", 15, [(-0.25, 0, 0.65, 0.45, 0.42, 0.38, 52), (0.3, 0.12, 0.74, 0.42, 0.40, 0.36, 46)], 0.28, branches=4)),
    ("r5_shrub", leafy_proto("r5", 16, [(0, 0, 0.30, 0.5, 0.5, 0.3, 42)], 0.02, rr=(0.09, 0.16), branches=0)),
]) if os.environ.get("VEER_KEEP_BLOBS") == "1" else None
PP = proto_coll("ACV_palm_protos", [("p0", palm_proto("p0", 11.0, 0.06, 20, 1)), ("p1", palm_proto("p1", 14.5, 0.10, 22, 2)),
                                     ("p2", palm_proto("p2", 8.5, 0.03, 18, 3))])
BP = proto_coll("ACV_banana_protos", [("b0", banana_proto("b0", 4)), ("b1", banana_proto("b1", 5))])
log("protos built")


def free_of_houses(x, y, pad):
    for h in houses:
        if math.hypot(x - h["cx"], y - h["cy"]) < h["rr"] + pad: return False
    for sx2, sy2, sr2 in RESERVED[:2]:
        if math.hypot(x - sx2, y - sy2) < sr2 - 2.0 + pad: return False
    return True


TX, TY, TK, TS = [], [], [], []
for _ in range(26000):                                                 # village trees: tamarind, neem, mango, banyan
    x, y = random.uniform(-320, 300), random.uniform(-210, 250)
    if random.random() > village_p(x, y) * 0.9 or not lane_clear(x, y, 2.5) or not free_of_houses(x, y, 2.0): continue
    if any(math.hypot(x - a, y - b) < 5.2 for a, b in zip(TX, TY)): continue
    k_ = random.choice((0, 0, 1, 1, 2, 3, 4, 4, 5)); TX.append(x); TY.append(y); TK.append(k_)
    TS.append(random.uniform(2.5, 4.5) if k_ == 5 else random.uniform(4.5, 9.5))
    if len(TX) > 1700: break
for (x0, y0, x1, y1) in plots:                                         # a few lone trees on the bunds
    if math.hypot((x0 + x1) / 2, (y0 + y1) / 2) < 420 and random.random() < 0.12:
        x, y = random.choice(((x0, random.uniform(y0, y1)), (random.uniform(x0, x1), y0)))
        if lane_clear(x, y, 3.0): TX.append(x); TY.append(y); TK.append(random.choice((0, 1, 2, 4))); TS.append(random.uniform(5, 10))
for x, y, s_ in ((-26.0, 21.0, 11.5), (54.0, 13.0, 8.5), (-58.0, -12.0, 9.0)):   # a big tamarind by the old house, a neem at the junction
    TX.append(x); TY.append(y); TK.append(0); TS.append(s_)
def sight_clear(x, y, r):
    """False when a plant of radius r would stand in a camera's sight line within `clear` m of its subject."""
    for c_ in CAMS.values():
        cp, _ = cam_pos(**c_); lx, ly = c_["look"][:2]
        L_ = math.hypot(cp.x - lx, cp.y - ly); k = min(1.0, c_["clear"] / max(L_, 1e-6))
        if seg_dist(x, y, [(lx, ly), (lx + (cp.x - lx) * k, ly + (cp.y - ly) * k)]) < r + 2.5: return False
    return True


keep = [i for i in range(len(TX)) if sight_clear(TX[i], TY[i], TS[i] * 0.65)]
TX = [TX[i] for i in keep]; TY = [TY[i] for i in keep]; TK = [TK[i] for i in keep]; TS = [TS[i] for i in keep]
TX, TY = np.array(TX, np.float32), np.array(TY, np.float32)
scatter("ACV_trees", TP, TX, TY, np.array(TK, np.int32), np.array(TS, np.float32), rng.uniform(0, 6.283, len(TX)).astype(np.float32),
        rng.uniform(-0.3, 0.3, len(TX)).astype(np.float32))
log("trees", len(TX))

PX, PY = [], []
for h in houses:                                                        # coconut palms by the houses
    if random.random() < 0.42:
        for _ in range(random.randint(1, 3)):
            a = random.uniform(0, 6.283); r = h["rr"] + random.uniform(1.0, 4.0)
            x, y = h["cx"] + r * math.cos(a), h["cy"] + r * math.sin(a)
            if lane_clear(x, y, 1.2) and free_of_houses(x, y, 0.6): PX.append(x); PY.append(y)
for (x0, y0, x1, y1) in plots:                                          # along some bunds near the village
    if math.hypot((x0 + x1) / 2, (y0 + y1) / 2) > 330: continue
    for a_, b_ in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        if random.random() < 0.22:
            L_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); nP = int(L_ / random.uniform(7.5, 10))
            for k in range(nP):
                t_ = (k + 0.5) / max(nP, 1); x = a_[0] + (b_[0] - a_[0]) * t_; y = a_[1] + (b_[1] - a_[1]) * t_
                if lane_clear(x, y, 1.5): PX.append(x + random.uniform(-0.6, 0.6)); PY.append(y + random.uniform(-0.6, 0.6))
for (x0, y0, x1, y1) in GROVES:                                         # plantation blocks: rows every 7.5 m
    for gx in np.arange(x0 + 4, x1 - 3, 7.5):
        for gy in np.arange(y0 + 4, y1 - 3, 7.5):
            PX.append(gx + random.uniform(-0.7, 0.7)); PY.append(gy + random.uniform(-0.7, 0.7))
for y in np.arange(-14, -150, -8.5):                                    # along the road south past the fields
    PX.append(39.8 + random.uniform(-0.5, 0.5) - 3.5); PY.append(y + random.uniform(-1, 1))
for x, y in ((-12.0, 25.0), (2.5, 26.5), (8.0, 21.0), (12.5, -22.0), (31.5, -20.0), (33.0, -2.0), (-14.0, 4.0)):   # by the two houses
    PX.append(x); PY.append(y)
keep = [i for i in range(len(PX)) if sight_clear(PX[i], PY[i], 3.2)]
PX = [PX[i] for i in keep]; PY = [PY[i] for i in keep]
PX, PY = np.array(PX, np.float32), np.array(PY, np.float32)
scatter("ACV_palms", PP, PX, PY, rng.integers(0, 3, len(PX)).astype(np.int32), rng.uniform(0.82, 1.15, len(PX)).astype(np.float32),
        rng.uniform(0, 6.283, len(PX)).astype(np.float32), rng.uniform(-0.3, 0.3, len(PX)).astype(np.float32))
log("palms", len(PX))

BX, BY = [], []
for h in houses:
    if random.random() < 0.25:
        r2_ = R2(h["rot"]); bx0, by0 = h["cx"] + r2_(0, h["d"] / 2 + 2.5)[0], h["cy"] + r2_(0, h["d"] / 2 + 2.5)[1]
        for _ in range(random.randint(2, 5)):
            x, y = bx0 + random.uniform(-3, 3), by0 + random.uniform(-1.5, 1.5)
            if lane_clear(x, y, 1.0) and free_of_houses(x, y, 0.3): BX.append(x); BY.append(y)
if BANANA_PLOT:
    x0, y0, x1, y1 = BANANA_PLOT
    for gx in np.arange(x0 + 1.5, x1 - 1, 2.3):
        for gy in np.arange(y0 + 1.5, y1 - 1, 2.3):
            if math.hypot(gx - bw[0], gy - bw[1]) > 4 and lane_clear(gx, gy, 1.0):
                BX.append(gx + random.uniform(-0.3, 0.3)); BY.append(gy + random.uniform(-0.3, 0.3))
keep = [i for i in range(len(BX)) if sight_clear(BX[i], BY[i], 1.2)]
BX = [BX[i] for i in keep]; BY = [BY[i] for i in keep]
BX, BY = np.array(BX, np.float32), np.array(BY, np.float32)
scatter("ACV_bananas", BP, BX, BY, rng.integers(0, 2, len(BX)).astype(np.int32), rng.uniform(0.8, 1.2, len(BX)).astype(np.float32),
        rng.uniform(0, 6.283, len(BX)).astype(np.float32), rng.uniform(-0.3, 0.3, len(BX)).astype(np.float32))
log("bananas", len(BX))

# ---------------------------------------------------------------- night light (plates.LOOKS_V2 "moonless"), cameras
sun_d = bpy.data.lights.new("ACV_key", "SUN"); sun_d.energy = 1.0; sun_d.color = (0.84, 0.93, 0.92); sun_d.angle = math.radians(14)   # a bit of moon, teal
so = new_obj("ACV_key", sun_d, group="sky")
az_s, el_s = 225.0, 38.0
so.rotation_euler = (math.radians(90 - el_s), 0, math.radians(-((az_s + 180) % 360)))
so.visible_glossy = False
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.040, 0.070, 0.064, 1)
lp_ = world.node_tree.nodes.new("ShaderNodeLightPath")
gs_ = math_(world.node_tree.nodes, world.node_tree.links, "MULTIPLY", lp_.outputs["Is Glossy Ray"], 0.30)
world.node_tree.links.new(math_(world.node_tree.nodes, world.node_tree.links, "ADD", gs_, 0.06), bg.inputs["Strength"])
world.lightgroup = "sky"


def make_cam(name, look, az, tilt, dist, lens, blur=0.0048, **_):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.1; cd.clip_end = 3000
    loc, fwd = cam_pos(look, az, tilt, dist)
    ob = new_obj(name, cd); ob.location = loc
    ob.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True; cd.dof.focus_distance = dist
    cd.dof.aperture_fstop = (lens / 1000.0) / (blur * dist)          # same blur for the framing as the CH01 / CH10 plates
    ob["look"] = list(look); ob["az"] = az; ob["tilt"] = tilt; ob["dist"] = dist
    return ob


camA = make_cam("camA", **CAMS["camA"])
camB = make_cam("camB", **CAMS["camB"])
scn.camera = camA

# ---------------------------------------------------------------- render settings, view (as the plates)
scn.render.engine = "CYCLES"
c = scn.cycles
c.samples = 64; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 32; c.transmission_bounces = 2; c.volume_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False
c.device = "CPU"
scn.render.resolution_x, scn.render.resolution_y = 1920, 1080
vs_ = scn.view_settings; vs_.view_transform = "AgX"; vs_.look = "AgX - Medium High Contrast"; vs_.exposure = 1.0
vs_.use_curve_mapping = True; cm = vs_.curve_mapping


def curve(c_, pts):
    while len(c_.points) > 2: c_.points.remove(c_.points[1])
    c_.points[0].location = pts[0]; c_.points[-1].location = pts[-1]
    for p_ in pts[1:-1]: c_.points.new(*p_)


vs_.use_curve_mapping = False                                            # two-tone: neutral view, toning in grade_two_tone
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.use_persistent_data = True
vl.use_pass_mist = True
world.mist_settings.start = 15.0; world.mist_settings.depth = 450.0; world.mist_settings.falloff = "LINEAR"
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
log("SAVED", OUTB)
