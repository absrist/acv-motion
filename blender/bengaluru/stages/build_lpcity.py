"""Bengaluru "Living Terrain" city plates (2026-12-19): white city, green trees, blue water, real routes.

  blender -b --factory-startup --python build_lpcity.py -- <view> <out.png> [samples] [scale%]

User (2026-12-19): "white approach when showing the city... green trees... water connections in blue, traffic in red...
terrains using white approach as terrains show shadows, green for vegetation, a bit brownish for patches... green scene
for maps/background: trees green, roads brownish, proper lighting/shadows... real routes of the city... more contrast
and saturation." Reads stages/lpcity/<view>.npz from prep_lpcity.py (all real data). 1 Blender unit = 1 m.
Env: BLR_GPU=1, BLR_ZE (terrain height x, 2.5), BLR_EXP, BLR_HZ (horizon height in px from the top, 330),
BLR_TRAFFIC=0/1 (overrides the view), BLR_SAVE=1 (keep a .blend).
"""
import bpy, bmesh, json, math, os, sys, time
import numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:]
VIEW, OUT = argv[0], os.path.abspath(argv[1])
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
SCALE = int(argv[3]) if len(argv) > 3 else 100
HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, "lpcity", VIEW + ".npz")); M = json.loads(str(D["meta"]))
ZE = float(os.environ.get("BLR_ZE", "2.5")); LOOK = M["look"]
TRAFFIC = os.environ.get("BLR_TRAFFIC", "1" if M["traffic"] else "0") == "1"
DAWN = M["dawn"]
# shot mode (2026-12-19): BLR_SHOT=<id> in lpshots.json -> an animated move rendered to lpcity/frames/<id>/f_####.png
SHOT_ID = os.environ.get("BLR_SHOT", "")
SHOT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lpshots.json")))[SHOT_ID] if SHOT_ID else None
if SHOT and "traffic" in SHOT: TRAFFIC = True
SAT = bool(SHOT and SHOT.get("water") == "sat" and "w73_n" in D.files)   # 1973 / 2007 satellite water instead of OSM + GSW
rng = np.random.default_rng(5)
# ChatGPT's city dressing pack (2026-12-19; user: "Get all the vectors like Buildings, window panes, windows, trees, all the
# possible textures needed from GPT and use them"): facade tiles on the walls, black water tanks and stair-heads on the
# roofs, six Bengaluru tree types, ground detail tiles. BLR_KIT=0 gives the earlier look.
KITD = os.path.normpath(os.path.join(HERE, "..", "assets", "citykit", "gpt_v1"))
CITYKIT = os.environ.get("BLR_KIT", "1") != "0" and os.path.exists(os.path.join(KITD, "gpt_trees_v1.blend"))
print("city kit", CITYKIT, flush=True)


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


# palettes: land, trees(facet), green(grass), brown(crop/bare), water(facet), road, building, tree crowns, far land
PALS = {
    "white": dict(land="#F2F0EA", trees="#7DAE5C", green="#C9DDB2", brown="#D6C1A0", water="#4FA3D9", road="#D3CEC4",
                  road_major="#B9B3A7", bld="#F7F6F2", crown=("#5E9E45", "#6FAE4E", "#4F8F3E", "#86B85A"), far="#EEECE6",
                  drain="#4FA3D9", lake="#4FA3D9", rail="#A9A59C"),
    "green": dict(land="#8FC25C", trees="#5E9E3F", green="#9CCB67", brown="#C2A77C", water="#4FA3D9", road="#B39A78",
                  road_major="#A88D69", bld="#F5F4EF", crown=("#3F8A2E", "#4E9A36", "#357A28", "#5FA83F"), far="#93C162",
                  drain="#4FA3D9", lake="#4FA3D9", rail="#8F7E66"),
}
P = PALS[LOOK]
ACCENT, TRAFFIC_COL = "#C8613A", "#D8352A"

scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, SCALE
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = os.environ.get("BLR_LOOK", "AgX - Punchy")
scn.view_settings.exposure = float(os.environ.get("BLR_EXP", "0.15" if M["dawn"] else "-0.45"))
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.cycles.max_bounces = 4; scn.cycles.volume_bounces = 0
ENGINE = os.environ.get("BLR_ENGINE", "CYCLES").upper()
if ENGINE == "EEVEE":   # fast engine for moving shots (2026-12-19): raytraced soft shadows + AO
    scn.render.engine = "BLENDER_EEVEE"; ee = scn.eevee
    ee.taa_render_samples = SAMPLES
    for a, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 3), ("shadow_step_count", 12),
                 ("use_gtao", True), ("gtao_distance", 60.0), ("fast_gi_distance", 60.0), ("volumetric_end", 60000.0),
                 ("volumetric_tile_size", "8"), ("volumetric_samples", 48), ("use_volumetric_shadows", False)):
        try: setattr(ee, a, v)
        except Exception as e: print("eevee setting skipped", a, e)
    try: ee.ray_tracing_method = "SCREEN"
    except Exception: pass
if os.environ.get("BLR_GPU") == "1":
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = t; pr.get_devices(); break
        except Exception: pass
    for d in pr.devices: d.use = d.type != "CPU"
    scn.cycles.device = "GPU"


def clean_tri(p, tri, rings=None):
    """Keep only fill triangles whose centre is inside the ring p, and turn them all face-up (Mac 2026-12-20)."""
    if not len(tri): return tri
    cxy = p[tri].mean(1)
    if rings is None: rings = [p]
    xa_ = np.concatenate([r[:, 0] for r in rings]); ya_ = np.concatenate([r[:, 1] for r in rings])
    xb_ = np.concatenate([np.roll(r[:, 0], -1) for r in rings]); yb_ = np.concatenate([np.roll(r[:, 1], -1) for r in rings])
    ins = np.zeros(len(cxy), bool)
    for i0 in range(0, len(xa_), 512):
        A = slice(i0, i0 + 512)
        cr_ = ((ya_[A][None] > cxy[:, 1:2]) != (yb_[A][None] > cxy[:, 1:2])) & \
              (cxy[:, 0:1] < (xb_[A] - xa_[A])[None] * (cxy[:, 1:2] - ya_[A][None]) / ((yb_[A] - ya_[A])[None] + 1e-12) + xa_[A][None])
        ins ^= (cr_.sum(1) % 2).astype(bool)
    tri = tri[ins]
    a_, b_, c_ = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]
    dn = ((b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (b_[:, 1] - a_[:, 1]) * (c_[:, 0] - a_[:, 0])) < 0
    tri[dn] = tri[dn][:, ::-1]
    return tri


def mesh_obj(name, V, F, mat=None, fcol=None, sizes=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32).reshape(-1, 3); F = np.asarray(F, np.int32).ravel()
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    if sizes is None: sizes = np.full(len(F) // 3, 3, np.int32)
    me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F)
    me.polygons.add(len(sizes)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
    me.update(calc_edges=True)
    if fcol is not None:
        a = me.attributes.new("col", "FLOAT_COLOR", "FACE"); fc = np.asarray(fcol, np.float32)
        if fc.shape[1] == 3: fc = np.concatenate([fc, np.ones((len(fc), 1), np.float32)], 1)
        a.data.foreach_set("color", fc.ravel())
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); return o


def mat_flat(name, hexc=None, rough=0.85, attr=None, spec=0.3, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = spec
    if attr:
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = attr[0]; a.attribute_type = attr[1]
        nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    if emit:
        p.inputs["Emission Color"].default_value = (*srgb(hexc), 1); p.inputs["Emission Strength"].default_value = emit
    return m


# ---- the year control (2026-12-19): one value "T" (a year) drives buildings, old green land, old trees;
#      "TF" (0..1) drives how much traffic shows. Keyed per frame in shot mode, fixed for stills (BLR_YEAR). ----
YEAR0 = float(os.environ.get("BLR_YEAR", "2026")); TNODES, TFNODES = [], []


def t_value(nt, which="T"):
    v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = YEAR0 if which == "T" else 1.0
    (TNODES if which == "T" else TFNODES).append(v); return v.outputs[0]


def gn_math(nt, op, a, b=None, clamp=False):
    m = nt.nodes.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: nt.links.new(x, m.inputs[i])
    return m.outputs[0]


def named(nt, name):
    a = nt.nodes.new("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT"; a.inputs["Name"].default_value = name
    return a.outputs["Attribute"]


OLDGREEN = {"white": "#BFD9A4", "green": "#9CCB67"}

MEANS = json.load(open(os.path.join(KITD, "png", "ground_tiles", "means.json"))) if CITYKIT else {}


def detail_mul(nt, tiles, cls_name=None, scale=5.0, strength=0.7, d0=450.0, d1=2000.0):
    """a brightness multiplier (mean 1) from ChatGPT's 5 m ground tiles, one tile per class, fading out with distance;
    only the tile's light and dark matter, so our palette colours stay exact"""
    nn = nt.nodes; L = nt.links.new
    geo = nn.new("ShaderNodeNewGeometry"); vm = nn.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"
    vm.inputs[1].default_value = (1.0 / scale, 1.0 / scale, 0.0); L(geo.outputs["Position"], vm.inputs[0])
    cls_ = None
    if cls_name:
        a = nn.new("ShaderNodeAttribute"); a.attribute_name = cls_name; a.attribute_type = "GEOMETRY"; cls_ = a.outputs["Fac"]
    out, cache = None, {}
    for i, t in enumerate(tiles):
        if t not in cache:
            tx = nn.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(KITD, "png", "ground_tiles", t + ".png"), check_existing=True)
            L(vm.outputs[0], tx.inputs["Vector"]); bw = nn.new("ShaderNodeRGBToBW"); L(tx.outputs["Color"], bw.inputs[0])
            ml = sum(w * c for w, c in zip((0.2126, 0.7152, 0.0722), MEANS[t]))
            cache[t] = gn_math(nt, "DIVIDE", bw.outputs[0], ml)
        d = cache[t]
        if out is None: out = d
        else:
            mk = gn_math(nt, "MULTIPLY", gn_math(nt, "GREATER_THAN", cls_, i - 0.5), gn_math(nt, "LESS_THAN", cls_, i + 0.5))
            out = gn_math(nt, "ADD", out, gn_math(nt, "MULTIPLY", mk, gn_math(nt, "SUBTRACT", d, out)))
    cam = nn.new("ShaderNodeCameraData")
    near = gn_math(nt, "MULTIPLY", gn_math(nt, "SUBTRACT", 1.0, gn_math(nt, "DIVIDE", gn_math(nt, "SUBTRACT", cam.outputs["View Distance"], d0), d1 - d0, clamp=True)), strength)
    return gn_math(nt, "ADD", 1.0, gn_math(nt, "MULTIPLY", near, gn_math(nt, "SUBTRACT", out, 1.0)))


def mul_into_base(mat, fac):
    nt = mat.node_tree; pb = nt.nodes["Principled BSDF"]; bc_in = pb.inputs["Base Color"]
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    if bc_in.links: nt.links.new(bc_in.links[0].from_socket, mx.inputs["A"])
    else: mx.inputs["A"].default_value = bc_in.default_value
    nt.links.new(fac, mx.inputs["B"]); nt.links.new(mx.outputs["Result"], bc_in)


# ---- fine terrain (regular 100 m grid, random diagonals = low-poly facets) ----
GH = (D["GH"] - M["at_h"]) * ZE; cls = D["cls"]; flip = D["flip"].astype(bool)
if SAT or (SHOT and SHOT.get("cascade")): cls = np.where(cls == 4, 2, cls)   # cascade (1.4): only the 1973 tanks carry water
ny, nx = GH.shape; bx0, by0, bx1, by1 = M["box"]; ST = M["step"]
gx = np.linspace(bx0, bx1, nx); gy = np.linspace(by0, by1, ny)


def surf(x, y):
    """exact height of the faceted terrain at local x, y (arrays); outside the box: edge value."""
    u = np.clip((np.asarray(x) - bx0) / ST, 0, nx - 1.0001); v = np.clip((np.asarray(y) - by0) / ST, 0, ny - 1.0001)
    j = u.astype(int); i = v.astype(int); u -= j; v -= i
    za, zb, zc, zd = GH[i, j], GH[i, j + 1], GH[i + 1, j + 1], GH[i + 1, j]
    f = flip[i, j]
    z1 = np.where(u >= v, za + u * (zb - za) + v * (zc - zb), za + v * (zd - za) + u * (zc - zd))
    z0 = np.where(u + v <= 1, za + u * (zb - za) + v * (zd - za), zc + (1 - u) * (zd - zc) + (1 - v) * (zb - zc))
    return np.where(f, z1, z0)


GX, GY = np.meshgrid(gx, gy)
V = np.stack([GX, GY, GH], -1).reshape(-1, 3)
idx = np.arange(nx * ny).reshape(ny, nx)
a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
t1 = np.where(flip[..., None], np.stack([a, b, c], -1), np.stack([a, b, d], -1))
t2 = np.where(flip[..., None], np.stack([a, c, d], -1), np.stack([b, c, d], -1))
F = np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])
cl2 = np.concatenate([cls.ravel(), cls.ravel()])
pal = np.array([srgb(P[k]) for k in ("land", "trees", "green", "brown", "water")], np.float32)
if SHOT and SHOT.get("calm_land"):                   # land classes closer together (1.4 three valleys: the channels must read first; PC 2026-12-20)
    pal[:4] = pal[0] + (pal[:4] - pal[0]) * (1.0 - float(SHOT["calm_land"]))
col = pal[cl2] * (0.97 + 0.05 * rng.random(len(F)))[:, None]
_tm = mat_flat("ACV_terrain", attr=("col", "GEOMETRY"), rough=0.9)
_to = mesh_obj("ACV_terrain", V, F, _tm, col)
if "fyr" in D.files:
    fa = _to.data.attributes.new("fyr", "FLOAT", "FACE"); fa.data.foreach_set("value", np.concatenate([D["fyr"].ravel(), D["fyr"].ravel()]).astype(np.float32))
    nt_ = _tm.node_tree; pb = nt_.nodes["Principled BSDF"]; ca = pb.inputs["Base Color"].links[0].from_node
    fy = nt_.nodes.new("ShaderNodeAttribute"); fy.attribute_name = "fyr"; fy.attribute_type = "GEOMETRY"
    gt = nt_.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt_.links.new(fy.outputs["Fac"], gt.inputs[0]); nt_.links.new(t_value(nt_), gt.inputs[1])
    mx = nt_.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["B"].default_value = (*srgb(OLDGREEN[LOOK]), 1)
    nt_.links.new(gt.outputs[0], mx.inputs["Factor"]); nt_.links.new(ca.outputs["Color"], mx.inputs["A"])
    nt_.links.new(mx.outputs["Result"], pb.inputs["Base Color"])
if CITYKIT:      # ground detail: city ground fine grain, grass tufts on green and forest land, earth patches on brown
    _ca = _to.data.attributes.new("cls", "FLOAT", "FACE"); _ca.data.foreach_set("value", cl2.astype(np.float32))
    mul_into_base(_tm, detail_mul(_tm.node_tree, ["asphalt_tile", "lawn_tile", "lawn_tile", "bare_red_earth_tile", "water_ripples_tile"], "cls"))
print("terrain", len(F), flush=True)

# ---- far land (500 m facets out to 60 km), skipping the fine box ----
CGH = (D["CGH"] - M["at_h"]) * ZE - 6.0
cny, cnx = CGH.shape; cx0, cy0 = float(D["cgx0"]), float(D["cgy0"]); CS = M["cstep"]
CX, CY = np.meshgrid(cx0 + np.arange(cnx) * CS, cy0 + np.arange(cny) * CS)
CV = np.stack([CX, CY, CGH], -1).reshape(-1, 3)
ci = np.arange(cnx * cny).reshape(cny, cnx)
ca, cb, cc, cd = ci[:-1, :-1], ci[:-1, 1:], ci[1:, 1:], ci[1:, :-1]
CF = np.concatenate([np.stack([ca, cb, cc], -1).reshape(-1, 3), np.stack([ca, cc, cd], -1).reshape(-1, 3)])
cen = CV[CF].mean(1)
out = ~((cen[:, 0] > bx0 + 400) & (cen[:, 0] < bx1 - 400) & (cen[:, 1] > by0 + 400) & (cen[:, 1] < by1 - 400))
CF = CF[out]
fcol = np.tile(np.array(srgb(P["far"]), np.float32), (len(CF), 1)) * (0.95 + 0.07 * rng.random(len(CF)))[:, None]
if LOOK == "white":       # scattered green and brown patches in the far land, like the near land cover
    r = rng.random(len(CF)); fcol[r < 0.16] = np.array(srgb(P["trees"])) * 1.05; fcol[(r > 0.16) & (r < 0.24)] = srgb(P["brown"])
mesh_obj("ACV_far", CV, CF, mat_flat("ACV_far", attr=("col", "GEOMETRY"), rough=0.9), fcol)


def unpack(key):
    pts = D[key + "_pts"]; n = D[key + "_n"]; o = np.concatenate([[0], np.cumsum(n)])
    return [pts[o[k]:o[k + 1]].astype(np.float64) for k in range(len(n))]


def ribbon(name, lines, width, hexc, lift, step=22.0, rough=0.8, emit=0.0):
    VV, FF = [], []; vo = 0
    for p in lines:
        if len(p) < 2: continue
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < 5: continue
        t = np.linspace(0, L[-1], max(2, int(L[-1] / step) + 1))
        q = np.stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])], 1)
        tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * width / 2
        hh = np.maximum(surf(q[:, 0] + nr[:, 0], q[:, 1] + nr[:, 1]), surf(q[:, 0] - nr[:, 0], q[:, 1] - nr[:, 1]))
        hh = np.maximum(hh, surf(q[:, 0], q[:, 1])) + lift
        k = len(q)
        VV.append(np.concatenate([np.c_[q + nr, hh], np.c_[q - nr, hh]]))
        i = np.arange(k - 1); FF.append(np.stack([vo + i, vo + i + 1, vo + k + i + 1, vo + k + i], 1)); vo += 2 * k
    if not VV: return None
    FF = np.concatenate(FF)
    return mesh_obj(name, np.concatenate(VV), FF, mat_flat(name, hexc, rough=rough, emit=emit), sizes=np.full(len(FF), 4, np.int32))


# ---- water: lakes (flat), drains (the connections between lakes) ----
lakes = unpack("w07" if SAT else "lake"); LV, LF, LN = [], [], []; vo = 0
ISV, ISF, isv_ = [], [], [0]
HOLES = {}                                   # island holes per lake (prep 2026-12-20: clean outlines + islands)
if not SAT and "lakeh_n" in D.files and len(D["lakeh_n"]):
    for hp_, ho_ in zip(unpack("lakeh"), D["lakeh_of"]): HOLES.setdefault(int(ho_), []).append(hp_)
for li__, p in enumerate(lakes):
    if np.allclose(p[0], p[-1]): p = p[:-1]
    if len(p) < 3: continue
    hl_ = [h_[:-1] if np.allclose(h_[0], h_[-1]) else h_ for h_ in HOLES.get(li__, [])]
    hl_ = [h_ for h_ in hl_ if len(h_) >= 3]
    zz = surf(p[:, 0], p[:, 1]); lvl = float(np.percentile(zz, 75)) + 1.2
    from mathutils.geometry import tessellate_polygon
    rings_ = [p] + hl_
    tri = np.array(tessellate_polygon([[Vector((float(a_), float(b_), 0)) for a_, b_ in r_] for r_ in rings_]), np.int64).reshape(-1, 3)
    if not len(tri): continue
    pall_ = np.concatenate(rings_)
    # drop triangles that fall outside the outline (a bad fill of a self-touching ring), and turn every triangle face-up
    # (Mac 2026-12-20: overlapping fill triangles and down-facing ones made dark stripes on Madiwala lake in the cards)
    n0_ = len(tri); tri = clean_tri(pall_, tri, rings_)
    if os.environ.get('BLR_DEBUG_LAKES') and len(p) > 60: print('LAKEDBG', len(p), len(hl_), n0_, len(tri), round(lvl, 1), flush=True)
    if not len(tri): continue
    # the ground inside a lake can sit above its shoreline (DEM): sample inside every triangle and lift the water over it,
    # or land shows through as pale squares and creases (Ulsoor, PC 2026-12-20)
    bc_ = np.array([[1/3, 1/3, 1/3], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]])
    ins_ = np.einsum("kj,tjd->tkd", bc_, pall_[tri]).reshape(-1, 2)
    zi_ = surf(ins_[:, 0], ins_[:, 1])
    if len(zi_): lvl = max(lvl, float(np.percentile(zi_, 98)) + 1.2)
    LV.append(np.c_[pall_, np.full(len(pall_), lvl)]); LF.append(tri + vo); vo += len(pall_)
    for h_ in hl_:                           # islands: green land just above the water, so a hole never shows a pit
        th_ = np.array(tessellate_polygon([[Vector((float(a_), float(b_), 0)) for a_, b_ in h_]]), np.int64).reshape(-1, 3)
        if len(th_): th_ = clean_tri(h_, th_); ISV.append(np.c_[h_, np.full(len(h_), lvl + 0.7)]); ISF.append(th_ + isv_[0]); isv_[0] += len(h_)
if ISV:
    mesh_obj("ACV_islands", np.concatenate(ISV), np.concatenate(ISF), mat_flat("ACV_islands", P["trees"], rough=0.9))
if LV:
    LFa = np.concatenate(LF)
    mesh_obj("ACV_lakes", np.concatenate(LV), LFa, mat_flat("ACV_lakes", P["lake"], rough=0.25, spec=0.6,
             emit=float(os.environ.get("BLR_WATER_LIFT", (SHOT or {}).get("water_lift", "0")))))   # >0 lifts tower shadows on water (cards, 2026-12-20)
# lost lakes (1984-2021 satellite record): flat blue that sinks under the land in its year (only shown before it)
LK = "w73" if SAT else "lost"; FADE = []     # (year, area) of each piece that goes, for the overlay's counter
if LK + "_n" in D.files and len(D[LK + "_n"]):
    LV, LF, LY = [], [], []; vo = 0
    for p_, yv in zip(unpack(LK), D[LK + "_yr"]):
        if np.allclose(p_[0], p_[-1]): p_ = p_[:-1]
        if len(p_) < 3: continue
        zz = surf(p_[:, 0], p_[:, 1]); lvl = float(np.percentile(zz, 60)) + 1.0
        from mathutils.geometry import tessellate_polygon
        tri = clean_tri(p_, np.array(tessellate_polygon([[Vector((float(a_), float(b_), 0)) for a_, b_ in p_]]), np.int64).reshape(-1, 3))
        if not len(tri): continue
        LV.append(np.c_[p_, np.full(len(p_), lvl)]); LF.append(tri + vo); LY.append(np.full(len(p_), yv)); vo += len(p_)
        FADE.append((float(yv), float(0.5 * abs(np.dot(p_[:, 0], np.roll(p_[:, 1], 1)) - np.dot(p_[:, 1], np.roll(p_[:, 0], 1))))))
    if LV:
        lo_ = mesh_obj("ACV_lost_lakes", np.concatenate(LV), np.concatenate(LF), mat_flat("ACV_lost_lakes", P["lake"], rough=0.25, spec=0.6))
        aa = lo_.data.attributes.new("lyr", "FLOAT", "POINT"); aa.data.foreach_set("value", np.concatenate(LY).astype(np.float32))
        ng = bpy.data.node_groups.new("ACV_lost_year", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput"); sp = ng.nodes.new("GeometryNodeSetPosition")
        cxz = ng.nodes.new("ShaderNodeCombineXYZ")
        sink = gn_math(ng, "MULTIPLY", gn_math(ng, "DIVIDE", gn_math(ng, "SUBTRACT", t_value(ng), named(ng, "lyr")), 1.5, clamp=True), -14.0)
        ng.links.new(sink, cxz.inputs[2]); ng.links.new(gi.outputs[0], sp.inputs["Geometry"]); ng.links.new(cxz.outputs[0], sp.inputs["Offset"])
        ng.links.new(sp.outputs[0], go.inputs[0]); lo_.modifiers.new("year", "NODES").node_group = ng
        print("lost lakes", len(LV), flush=True)
ribbon("ACV_drains", unpack("drain"), 9.0, P["drain"], 1.4, rough=0.3)
RINGS = []
if SHOT and SHOT.get("rings"):
    RG = SHOT["rings"]; ra, rb = RG.get("frames", [600, 720]); rng_r = np.random.default_rng(11)
    cand = []
    for p_ in unpack("w07" if SAT else "lake"):
        if np.allclose(p_[0], p_[-1]): p_ = p_[:-1]
        ar = 0.5 * abs(np.dot(p_[:, 0], np.roll(p_[:, 1], 1)) - np.dot(p_[:, 1], np.roll(p_[:, 0], 1)))
        if len(p_) >= 3 and ar >= RG.get("min_area", 20000): cand.append(p_)
    pick = [p_ for p_ in cand if rng_r.random() < RG.get("share", 0.95)]
    order = rng_r.permutation(len(pick))
    for k, j in enumerate(order):
        p_ = pick[j]; ctr = p_.mean(0); dv = p_ - ctr; nv = np.linalg.norm(dv, axis=1, keepdims=True) + 1e-9
        ring = np.vstack([p_ + dv / nv * RG.get("offset", 12.0), (p_ + dv / nv * RG.get("offset", 12.0))[:1]])
        ob = ribbon("ACV_ring_%03d" % k, [ring], RG.get("width", 30.0), P.get("accent", "#C8613A"), 2.6, rough=0.6)
        if ob is None: continue
        fs = ra + (rb - ra) * k / max(1, len(order) - 1)
        ob.location.z = -40.0; ob.keyframe_insert("location", index=2, frame=max(1, int(fs) - 1))
        ob.location.z = 0.0; ob.keyframe_insert("location", index=2, frame=int(fs) + 8)
        RINGS.append(ob)
    print("rings", len(RINGS), "of", len(cand), flush=True)
# ---- roads (real OSM routes) ----
W = dict(major=36, primary=26, secondary=18, tertiary=12, minor=7)
for k in ("minor", "tertiary", "secondary", "primary", "major"):
    ribbon("ACV_road_" + k, unpack("road_" + k), W[k], P["road_major"] if k in ("major", "primary") else P["road"],
           1.6 + 0.15 * list(W).index(k) * -1 + 0.8)
ribbon("ACV_rail", unpack("road_rail"), 4.0, P["rail"], 2.0)
print("water + roads", round(time.time() - T0), "s", flush=True)
if CITYKIT and bpy.data.materials.get("ACV_lakes"):     # fine ripples on the lakes, close up
    _lm = bpy.data.materials["ACV_lakes"]; mul_into_base(_lm, detail_mul(_lm.node_tree, ["water_ripples_tile"], None, scale=6.0, strength=0.6))

# ---- buildings: real footprints, white blocks ----
bp = D["bpts"].astype(np.float64); bn = D["bn"].astype(np.int64); bh = D["bh"].astype(np.float64); bacc = D["bacc"]
_st = np.concatenate([[0], np.cumsum(bn)]); _x = bp[:, 0]; _y = bp[:, 1]
_ar = 0.5 * np.abs(np.add.reduceat(_x * np.roll(_y, -1) - np.roll(_x, -1) * _y, _st[:-1]))   # approx (ring wrap ignored)
_keep = (_ar > float(os.environ.get("BLR_AMIN", "320" if LOOK == "green" else "140"))) & (rng.random(len(bn)) < float(os.environ.get("BLR_BKEEP", "0.28" if LOOK == "green" else "0.5")))
_keep |= bacc
if "btw" in D.files: _keep |= D["btw"].astype(bool)                     # real high-rises always stay
_pm = np.repeat(_keep, bn); bp = bp[_pm]; bn = bn[_keep]; bh = bh[_keep]; bacc = bacc[_keep]
nb = len(bn); st = np.concatenate([[0], np.cumsum(bn)])
own = np.repeat(np.arange(nb), bn); loc = np.arange(len(bp)) - st[own]
nxt = st[own] + (loc + 1) % bn[own]
cxb = np.add.reduceat(bp[:, 0], st[:-1]) / bn; cyb = np.add.reduceat(bp[:, 1], st[:-1]) / bn
base = surf(cxb, cyb) - 3.0
btw_k = D["btw"][_keep].astype(bool) if "btw" in D.files else np.zeros(nb, bool)
top = base + 3.0 + bh * np.where(btw_k, 1.0, float(os.environ.get("BLR_BH", "0.9")))   # real towers at full height
T = len(bp)
BV = np.concatenate([np.c_[bp, base[own]], np.c_[bp, top[own]]])
walls = np.stack([np.arange(T), nxt, T + nxt, T + np.arange(T)], 1)
BF = np.concatenate([walls.ravel(), T + np.arange(T)])
BS = np.concatenate([np.full(T, 4), bn]).astype(np.int32)
# shades of white and grey (user, 2026-12-19 21:55: "some greys as well, any shades of white (off white, pearl white,
# milk white...) to show the textures"): each building gets one tone; walls carry window rows, roofs are a little greyer
BTONES = [("#F8F6F1", 26), ("#F4F1EA", 22), ("#EDEAE4", 15), ("#F2EBDD", 10), ("#ECE4D6", 5), ("#F0E7E1", 4),
          ("#E0DED9", 10), ("#DADDDF", 8)]   # milk, off-white, pearl, ivory, pale beige, blush white; light warm/cool grey
# greys stay light and few: they are there to lift the whites (user, 2026-12-19 22:05: "Keep the grey shades subtle,
# grey should used to highlight the whites")
_tw = np.array([w for _, w in BTONES], np.float64); _tw /= _tw.sum()
_tc = np.array([srgb(h) for h, _ in BTONES], np.float32)
bc = _tc[rng.choice(len(BTONES), nb, p=_tw)] * (0.97 + 0.04 * rng.random((nb, 1))).astype(np.float32)
bc[bacc] = srgb(ACCENT)
fc = np.concatenate([bc[own], bc])
VB = np.concatenate([own, own]); PROPV = np.zeros(len(BV), np.float32)          # building of each vertex; roof props
if CITYKIT:
    hgt = top - base - 3.0
    _qx = bp[:, 0] - cxb[own]; _qy = bp[:, 1] - cyb[own]                         # true footprint area (ring closed per building)
    arb = 0.5 * np.abs(np.add.reduceat(_qx * _qy[nxt] - _qx[nxt] * _qy, st[:-1]))
    fk = np.zeros(nb, np.float32)                                          # 0 apartment block
    fk[(arb < 220) | (hgt < 7.5)] = 1                                      # 1 independent house
    fk[(arb > 900) & (hgt > 14) & (rng.random(nb) < 0.45)] = 2             # 2 office, glass
    fk[btw_k] = 3                                                          # 3 high-rise tower (real OSM towers)
    shop = np.zeros(nb, np.float32)                                        # shop shutters on the ground floor near main roads
    from mathutils.kdtree import KDTree as _KD
    _rp = []
    for _kr in ("major", "primary", "secondary"):
        for _p in unpack("road_" + _kr):
            _sg = np.linalg.norm(np.diff(_p, axis=0), axis=1); _Lr = np.concatenate([[0], np.cumsum(_sg)])
            if _Lr[-1] < 1: continue
            _tt = np.linspace(0, _Lr[-1], max(2, int(_Lr[-1] / 8) + 1))
            _rp.append(np.c_[np.interp(_tt, _Lr, _p[:, 0]), np.interp(_tt, _Lr, _p[:, 1])])
    if _rp:
        _rp = np.concatenate(_rp); _kdr = _KD(len(_rp))
        for _i, (_x, _y) in enumerate(_rp): _kdr.insert((float(_x), float(_y), 0.0), _i)
        _kdr.balance()
        for _b in np.nonzero(fk <= 1)[0]:
            if _kdr.find((float(cxb[_b]), float(cyb[_b]), 0.0))[2] < 32.0: shop[_b] = 1.0
    # roof frame of each building: its longest wall sets the axis; extents and centre in that frame
    _ev = bp[nxt] - bp; _el = np.hypot(_ev[:, 0], _ev[:, 1]); _lng = np.lexsort((_el, own))[st[1:] - 1]
    _an = np.arctan2(_ev[_lng, 1], _ev[_lng, 0]); ca_, sa_ = np.cos(_an), np.sin(_an)
    _rx = bp[:, 0] - cxb[own]; _ry = bp[:, 1] - cyb[own]
    _pu = _rx * ca_[own] + _ry * sa_[own]; _pv = -_rx * sa_[own] + _ry * ca_[own]
    _u1, _u0 = np.maximum.reduceat(_pu, st[:-1]), np.minimum.reduceat(_pu, st[:-1])
    _v1, _v0 = np.maximum.reduceat(_pv, st[:-1]), np.minimum.reduceat(_pv, st[:-1])
    exu, exv = _u1 - _u0, _v1 - _v0; _um, _vm = (_u1 + _u0) / 2, (_v1 + _v0) / 2
    ccx = cxb + _um * ca_ - _vm * sa_; ccy = cyb + _um * sa_ + _vm * ca_
    # stair-head room (a lift room on towers)
    shd = (exu >= 9) & (exv >= 6) & (arb >= 90); bi = np.nonzero(shd)[0]
    su = np.where(btw_k, 5.5, np.minimum(3.4, 0.3 * exu))[bi]; sv = np.where(btw_k, 5.5, np.minimum(3.8, 0.42 * exv))[bi]
    sz = np.where(btw_k, 3.4, 2.6)[bi]
    bxc = ccx[bi] - 0.2 * exu[bi] * ca_[bi]; byc = ccy[bi] - 0.2 * exu[bi] * sa_[bi]
    _cu = np.array([-1, 1, 1, -1]); _cv = np.array([-1, -1, 1, 1])
    _hu = su[:, None] / 2 * _cu; _hv = sv[:, None] / 2 * _cv
    _X = bxc[:, None] + _hu * ca_[bi, None] - _hv * sa_[bi, None]; _Y = byc[:, None] + _hu * sa_[bi, None] + _hv * ca_[bi, None]
    _z0 = np.repeat(top[bi, None], 4, 1)
    SV = np.stack([np.concatenate([_X, _X], 1), np.concatenate([_Y, _Y], 1), np.concatenate([_z0, _z0 + sz[:, None]], 1)], -1).reshape(-1, 3)
    SF = ((len(BV) + np.arange(len(bi))[:, None] * 8) + np.array([4, 5, 6, 7, 0, 1, 5, 4, 1, 2, 6, 5, 2, 3, 7, 6, 3, 0, 4, 7])).ravel()
    SS = np.full(len(bi) * 5, 4); Sc = np.repeat(bc[bi] * 0.95, 5, axis=0)
    # black water tanks (Bengaluru's rooftop mark): 1 to 4 a roof, by roof size, in rows beside the stair-head
    ntk = np.clip(1 + (arb > 260).astype(int) + (arb > 650) + (arb > 1300), 1, 4); okt = (exu >= 4) & (exv >= 3) & (arb >= 35)
    tb, tu, tv = [], [], []
    for _k in range(4):
        _ix = np.nonzero(okt & (ntk > _k))[0]; _nr = (ntk[_ix] + 1) // 2
        _u = np.minimum(np.where(shd[_ix], 0.12 * exu[_ix], 0.0) + (_k % 2) * 1.9, exu[_ix] / 2 - 1.0)
        tb.append(_ix); tu.append(_u); tv.append((_k // 2 - (_nr - 1) / 2) * 1.9)
    tb = np.concatenate(tb); tu = np.concatenate(tu); tv = np.concatenate(tv)
    _tx = ccx[tb] + tu * ca_[tb] - tv * sa_[tb]; _ty = ccy[tb] + tu * sa_[tb] + tv * ca_[tb]
    _a8 = np.arange(8) * np.pi / 4; _RX = _tx[:, None] + 0.78 * np.cos(_a8); _RY = _ty[:, None] + 0.78 * np.sin(_a8)
    _tz = np.repeat(top[tb, None], 8, 1)
    TV = np.stack([np.concatenate([_RX, _RX], 1), np.concatenate([_RY, _RY], 1), np.concatenate([_tz, _tz + 1.6], 1)], -1).reshape(-1, 3)
    _i8 = np.arange(8); _sides = np.stack([_i8, (_i8 + 1) % 8, 8 + (_i8 + 1) % 8, 8 + _i8], 1).ravel()
    TF = ((len(BV) + len(SV) + np.arange(len(tb))[:, None] * 16) + np.concatenate([_sides, 8 + _i8])).ravel()
    TSz = np.tile(np.r_[np.full(8, 4), [8]], len(tb)); Tc = np.tile(np.array(srgb("#2E3133"), np.float32), (len(tb) * 9, 1))
    BV = np.concatenate([BV, SV, TV]); BF = np.concatenate([BF, SF, TF]); BS = np.concatenate([BS, SS, TSz]).astype(np.int32)
    fc = np.concatenate([fc, Sc, Tc]); VB = np.concatenate([VB, np.repeat(bi, 8), np.repeat(tb, 16)])
    PROPV = np.concatenate([PROPV, np.ones(len(SV) + len(TV), np.float32)])
    print("roof props: stair-heads", len(bi), "tanks", len(tb), flush=True)


def mat_bld():
    """building surface: face tone; window rows on walls (fade out with distance, so wide views stay clean);
    roofs a touch greyer with a fine gravel noise"""
    m = bpy.data.materials.new("ACV_bld"); m.use_nodes = True; nt = m.node_tree; nn = nt.nodes; L = nt.links.new
    p = nn["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.78
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.3
    at = nn.new("ShaderNodeAttribute"); at.attribute_name = "col"; at.attribute_type = "GEOMETRY"
    geo = nn.new("ShaderNodeNewGeometry"); sx = nn.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sx.inputs[0])
    sn = nn.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])
    def M(op, a, b=None, clamp=False):
        q = nn.new("ShaderNodeMath"); q.operation = op; q.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L(x, q.inputs[i])
        return q.outputs[0]
    wall = M("LESS_THAN", M("ABSOLUTE", sn.outputs["Z"]), 0.5)
    # position along the wall: u = -x*ny + y*nx (exact for flat walls), floors every 3.2 m, bays every 2.7 m
    u = M("ADD", M("MULTIPLY", sx.outputs["X"], M("MULTIPLY", sn.outputs["Y"], -1.0)), M("MULTIPLY", sx.outputs["Y"], sn.outputs["X"]))
    fz = M("FRACT", M("DIVIDE", sx.outputs["Z"], 3.2)); fu = M("FRACT", M("DIVIDE", u, 2.7))
    band = M("MULTIPLY", M("GREATER_THAN", fz, 0.36), M("LESS_THAN", fz, 0.78))
    bay = M("MULTIPLY", M("GREATER_THAN", fu, 0.2), M("LESS_THAN", fu, 0.8))
    cam = nn.new("ShaderNodeCameraData")
    near = M("SUBTRACT", 1.0, M("DIVIDE", M("SUBTRACT", cam.outputs["View Distance"], float(os.environ.get("BLR_WIN_NEAR", "700" if CITYKIT else "900"))), float(os.environ.get("BLR_WIN_FADE", "1500" if CITYKIT else "2400")), clamp=True))
    win = M("MULTIPLY", M("MULTIPLY", M("MULTIPLY", band, bay), wall), near)
    roof = M("SUBTRACT", 1.0, wall)
    nz = nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; L(geo.outputs["Position"], nz.inputs["Vector"])
    grit = M("ADD", 0.86, M("MULTIPLY", nz.outputs["Fac"], 0.08))                     # roof tone ~0.88-0.92 of the wall (subtle)
    rf = M("ADD", M("MULTIPLY", roof, M("SUBTRACT", grit, 1.0)), 1.0)                   # 1 on walls, grit on roofs
    toned = nn.new("ShaderNodeMix"); toned.data_type = "RGBA"; toned.blend_type = "MULTIPLY"; toned.inputs["Factor"].default_value = 1.0
    L(at.outputs["Color"], toned.inputs["A"]); cx = nn.new("ShaderNodeCombineXYZ")
    for k in ("X", "Y", "Z"): L(rf, cx.inputs[k])
    L(cx.outputs[0], toned.inputs["B"])
    glass = nn.new("ShaderNodeMix"); glass.data_type = "RGBA"; glass.blend_type = "MIX"
    L(win, glass.inputs["Factor"]); L(toned.outputs["Result"], glass.inputs["A"])
    gl = nn.new("ShaderNodeMix"); gl.data_type = "RGBA"; gl.blend_type = "MULTIPLY"; gl.inputs["Factor"].default_value = 1.0
    L(at.outputs["Color"], gl.inputs["A"]); gl.inputs["B"].default_value = (*srgb("#8C98A4"), 1)      # blue-grey glass
    L(gl.outputs["Result"], glass.inputs["B"])
    if not CITYKIT:
        L(glass.outputs["Result"], p.inputs["Base Color"])
        rr = M("ADD", 0.78, M("MULTIPLY", win, -0.5)); L(rr, p.inputs["Roughness"])         # glass a little shinier
        return m
    # ChatGPT's facade tiles (one floor 3 m x one bay 3.6 m, glass lightened to our blue-grey), one per building kind,
    # shop shutters on the ground floor near main roads; tinted by the building's own tone; fade to plain with distance
    def A_(name):
        a = nn.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = "GEOMETRY"; return a.outputs["Fac"]
    fk_, zb_, sh_, pr_ = A_("fk"), A_("zb"), A_("shop"), A_("prop")
    vv = M("DIVIDE", M("SUBTRACT", M("SUBTRACT", sx.outputs["Z"], zb_), 3.0), 3.0)        # floors from ground level
    uv = nn.new("ShaderNodeCombineXYZ"); L(M("DIVIDE", u, 3.6), uv.inputs["X"]); L(vv, uv.inputs["Y"])

    def tex(kind):
        t = nn.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(KITD, "png", "facade_lt", kind + ".png"), check_existing=True)
        L(uv.outputs[0], t.inputs["Vector"]); return t.outputs["Color"]

    def pick(c, b, f):
        mx = nn.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(f, mx.inputs["Factor"]); L(c, mx.inputs["A"]); L(b, mx.inputs["B"]); return mx.outputs["Result"]
    c = tex("apartment")
    for k, kind in ((1, "independent_house"), (2, "office_glass"), (3, "highrise_tower")):
        c = pick(c, tex(kind), M("MULTIPLY", M("GREATER_THAN", fk_, k - 0.5), M("LESS_THAN", fk_, k + 0.5)))
    c = pick(c, tex("shop_row"), M("MULTIPLY", sh_, M("MULTIPLY", M("LESS_THAN", vv, 1.0), M("GREATER_THAN", vv, -0.5))))
    tn = nn.new("ShaderNodeMix"); tn.data_type = "RGBA"; tn.blend_type = "MULTIPLY"; tn.inputs["Factor"].default_value = 1.0
    L(c, tn.inputs["A"]); L(at.outputs["Color"], tn.inputs["B"])
    dv = nn.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"; L(tn.outputs["Result"], dv.inputs[0]); dv.inputs[1].default_value = srgb("#F2F0EA")
    f = M("MULTIPLY", M("MULTIPLY", wall, near), M("SUBTRACT", 1.0, pr_))
    L(pick(toned.outputs["Result"], dv.outputs[0], f), p.inputs["Base Color"])
    return m


_bo = mesh_obj("ACV_buildings", BV, BF, mat_bld(), fc, sizes=BS)
if CITYKIT:
    try: _bo.data.shade_flat()          # crisp blocks like ChatGPT's frames (smooth shading melted roofs into walls)
    except Exception as ex_: print("flat shading skipped", ex_)
    for nm, val in (("fk", fk[VB]), ("shop", shop[VB]), ("zb", base[VB]), ("prop", PROPV)):
        aa = _bo.data.attributes.new(nm, "FLOAT", "POINT"); aa.data.foreach_set("value", val.astype(np.float32))
if "bbyr" in D.files:
    byr_b = np.minimum(D["bbyr"].astype(np.float32)[_keep], 2025.6)    # every footprint stands today, so all are up by 2026
    if "btyr" in D.files:                                              # real high-rises (OSM): their own year, maybe in two steps
        btw_b = D["btw"][_keep]; tyr_b = np.where(btw_b, np.minimum(D["btyr"].astype(np.float32)[_keep], 2025.6), byr_b)
        flo_b = D["bflo"].astype(np.float32)[_keep]
        if SHOT and "tower_rise" in SHOT:      # this shot: the towers rise inside its own window (3.10: "more towers rise")
            a_, b_ = SHOT["tower_rise"]; tyr_b = np.where(btw_b, a_ + (b_ - a_) * np.clip((tyr_b - 2008.0) / 17.6, 0, 1), tyr_b)
    else:
        btw_b = np.zeros(len(byr_b), bool); tyr_b = byr_b.copy(); flo_b = np.ones(len(byr_b), np.float32)
    byr_b[bacc] = float(SHOT["acc_year"]) if (SHOT and "acc_year" in SHOT) else np.minimum(byr_b[bacc], float(os.environ.get("BLR_ACC_YR", "1900")))
    tyr_b[bacc] = byr_b[bacc]; flo_b[bacc] = 1.0
    print("towers in view", int(btw_b.sum()), "tallest", round(float(bh[btw_b].max()), 1) if btw_b.any() else 0, flush=True)
    for nm, val in (("byr", byr_b[VB]), ("bz0", base[VB]),
                    ("tyr", tyr_b[VB]), ("flo", flo_b[VB])):
        aa = _bo.data.attributes.new(nm, "FLOAT", "POINT"); aa.data.foreach_set("value", val.astype(np.float32))
    ng = bpy.data.node_groups.new("ACV_bld_year", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput"); sp = ng.nodes.new("GeometryNodeSetPosition")
    pos = ng.nodes.new("GeometryNodeInputPosition"); sx = ng.nodes.new("ShaderNodeSeparateXYZ"); cxz = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(pos.outputs[0], sx.inputs[0])
    g = gn_math(ng, "DIVIDE", gn_math(ng, "SUBTRACT", t_value(ng), named(ng, "byr")), 1.6, clamp=True)   # 0..1 over 1.6 years
    g = gn_math(ng, "MULTIPLY", g, gn_math(ng, "SUBTRACT", 3.0, gn_math(ng, "MULTIPLY", g, 2.0)))        # smoothstep-ish
    g2 = gn_math(ng, "DIVIDE", gn_math(ng, "SUBTRACT", t_value(ng), named(ng, "tyr")), 1.8, clamp=True)  # a tower: 1.8 years
    g2 = gn_math(ng, "MULTIPLY", g2, gn_math(ng, "SUBTRACT", 3.0, gn_math(ng, "MULTIPLY", g2, 2.0)))
    fl_ = named(ng, "flo")                       # share of the height reached at the land year (1 for ordinary buildings)
    g = gn_math(ng, "ADD", gn_math(ng, "MULTIPLY", g, fl_), gn_math(ng, "MULTIPLY", g2, gn_math(ng, "SUBTRACT", 1.0, fl_)))
    z0 = named(ng, "bz0"); zz = gn_math(ng, "ADD", z0, gn_math(ng, "MULTIPLY", gn_math(ng, "SUBTRACT", sx.outputs[2], z0), gn_math(ng, "MINIMUM", g, 1.0)))
    ng.links.new(sx.outputs[0], cxz.inputs[0]); ng.links.new(sx.outputs[1], cxz.inputs[1]); ng.links.new(zz, cxz.inputs[2])
    ng.links.new(gi.outputs[0], sp.inputs["Geometry"]); ng.links.new(cxz.outputs[0], sp.inputs["Position"]); ng.links.new(sp.outputs[0], go.inputs[0])
    _bo.modifiers.new("year", "NODES").node_group = ng
print("buildings", nb, round(time.time() - T0), "s", flush=True)


# ---- instanced things (trees, traffic) via Geometry Nodes ----
def instancer(name, pts, scale, template, extra=None, gate=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(pts)); me.vertices.foreach_set("co", pts.astype(np.float32).ravel())
    a = me.attributes.new("s", "FLOAT", "POINT"); a.data.foreach_set("value", scale.astype(np.float32))
    if extra is not None:
        for k, v in extra.items():
            if v.ndim == 1:
                aa = me.attributes.new(k, "FLOAT", "POINT"); aa.data.foreach_set("value", v.astype(np.float32))
            else:
                aa = me.attributes.new(k, "FLOAT_COLOR", "POINT"); aa.data.foreach_set("color", v.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o)
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes; L = ng.links
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    ip = n.new("GeometryNodeInstanceOnPoints"); oi = n.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = template
    na = n.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = "s"
    rv = n.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT"; rv.inputs["Max"].default_value = 6.283
    cx = n.new("ShaderNodeCombineXYZ"); er = n.new("FunctionNodeEulerToRotation")
    L.new(gi.outputs[0], ip.inputs["Points"]); L.new(oi.outputs["Geometry"], ip.inputs["Instance"])
    sc = na.outputs["Attribute"]
    if gate == "gone":     # old trees shrink away in the year the city reaches them
        sc = gn_math(ng, "MULTIPLY", sc, gn_math(ng, "DIVIDE", gn_math(ng, "SUBTRACT", named(ng, "gone"), t_value(ng)), 1.2, clamp=True))
    elif gate == "rk":     # traffic: a car shows when its random rank is under the traffic amount TF
        sc = gn_math(ng, "MULTIPLY", sc, gn_math(ng, "LESS_THAN", named(ng, "rk"), t_value(ng, "TF")))
    L.new(sc, ip.inputs["Scale"]); L.new(rv.outputs["Value"], cx.inputs["Z"])
    L.new(cx.outputs[0], er.inputs[0]); L.new(er.outputs[0], ip.inputs["Rotation"])
    L.new(ip.outputs[0], go.inputs[0])
    mod = o.modifiers.new("inst", "NODES"); mod.node_group = ng
    return o


def template_obj(name, V, F, mat, sizes):
    o = mesh_obj(name, V, F, mat, sizes=sizes); o.location = (0, 0, -5000); o.hide_render = True; o.hide_viewport = True
    return o


# low-poly tree: a faceted crown (icosahedron, stretched) on a short trunk
t = (1 + 5 ** 0.5) / 2
iv = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
iv /= np.linalg.norm(iv[0])
ifc = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
                [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
CR = float(os.environ.get("BLR_TREE", "9.0"))                                   # crown radius (m), stylised big
crown = iv * [CR, CR, CR * 1.2] + [0, 0, CR * 1.55]
trunk = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * [CR * 0.12, CR * 0.12, CR * 0.8]
tv_ = np.concatenate([crown, trunk]); tf_ = np.concatenate([ifc.ravel(), (12 + np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])).ravel()])
ts_ = np.concatenate([np.full(20, 3), np.full(4, 4)])
tm = bpy.data.materials.new("ACV_tree"); tm.use_nodes = True; tnt = tm.node_tree; tp = tnt.nodes["Principled BSDF"]
tp.inputs["Roughness"].default_value = 0.8
ta = tnt.nodes.new("ShaderNodeAttribute"); ta.attribute_name = "tc"; ta.attribute_type = "INSTANCER"
tnt.links.new(ta.outputs["Color"], tp.inputs["Base Color"])
tree_t = template_obj("ACV_tree_template", tv_, tf_, tm, ts_)
TR = D["trees"].astype(np.float64)
if len(TR):
    TR = TR[(TR[:, 0] > bx0) & (TR[:, 0] < bx1) & (TR[:, 1] > by0) & (TR[:, 1] < by1)]
    if LK + "_n" in D.files and len(D[LK + "_n"]):     # no trees standing in the lost / 1973 lakes (Mac 2026-12-20: crowns poked through the water)
        keep_ = np.ones(len(TR), bool)
        for p_ in unpack(LK):
            if len(p_) < 3: continue
            bb_ = (TR[:, 0] > p_[:, 0].min()) & (TR[:, 0] < p_[:, 0].max()) & (TR[:, 1] > p_[:, 1].min()) & (TR[:, 1] < p_[:, 1].max())
            ii_ = np.where(bb_ & keep_)[0]
            if not len(ii_): continue
            q_ = TR[ii_, :2]; xa_, ya_ = p_[:, 0], p_[:, 1]; xb_, yb_ = np.roll(xa_, -1), np.roll(ya_, -1); ins_ = np.zeros(len(q_), bool)
            for i0 in range(0, len(xa_), 512):
                A = slice(i0, i0 + 512)
                cr_ = ((ya_[A][None] > q_[:, 1:2]) != (yb_[A][None] > q_[:, 1:2])) & \
                      (q_[:, 0:1] < (xb_[A] - xa_[A])[None] * (q_[:, 1:2] - ya_[A][None]) / ((yb_[A] - ya_[A])[None] + 1e-12) + xa_[A][None])
                ins_ ^= (cr_.sum(1) % 2).astype(bool)
            keep_[ii_[ins_]] = False
        print("trees in lost lakes removed", int((~keep_).sum()), flush=True); TR = TR[keep_]
    tz = surf(TR[:, 0], TR[:, 1]) - 1.0
    cpal = np.array([srgb(h) for h in P["crown"]], np.float32)
    tcol = cpal[rng.integers(0, len(cpal), len(TR))] * (0.9 + 0.2 * rng.random((len(TR), 1)))
    tcol = np.concatenate([tcol, np.ones((len(TR), 1), np.float32)], 1)
    ex = {"tc": tcol}
    if TR.shape[1] > 3: ex["gone"] = TR[:, 3]
    if CITYKIT:     # ChatGPT's six tree types, stretched to our stylised sizes (crown radius, height in m at BLR_TREE 9)
        TT = [("rain_tree", .22, 10.5, 17.0), ("gulmohar", .18, 8.5, 18.0), ("neem", .24, 7.5, 19.0),
              ("coconut_palm", .14, 5.5, 22.0), ("ashoka", .10, 2.4, 19.0), ("silver_oak", .12, 5.0, 25.0)]
        with bpy.data.libraries.load(os.path.join(KITD, "gpt_trees_v1.blend"), link=False) as (src_, dst_):
            dst_.objects = ["GPT_tree_" + t_[0] for t_ in TT]
        tm2 = tm.copy(); tm2.name = "ACV_tree_shade"; n2 = tm2.node_tree
        a2 = [n_ for n_ in n2.nodes if n_.type == "ATTRIBUTE"][0]; mm = n2.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"
        mm.blend_type = "MULTIPLY"; mm.inputs["Factor"].default_value = 1.0; n2.links.new(a2.outputs["Color"], mm.inputs["A"])
        mm.inputs["B"].default_value = (0.74, 0.78, 0.72, 1); n2.links.new(mm.outputs["Result"], n2.nodes["Principled BSDF"].inputs["Base Color"])
        trunk_m = mat_flat("ACV_trunk", "#7A6A58", rough=0.9)
        hsh = ((np.arange(len(TR), dtype=np.int64) * 2654435761) % 4294967296) / 4294967296.0
        acc = np.cumsum([t_[1] for t_ in TT]); acc = acc / acc[-1]; tsel = np.searchsorted(acc, hsh, side="right").clip(0, len(TT) - 1)
        for ti, (tname, _w, Rt, Ht) in enumerate(TT):
            go_ = dst_.objects[ti]; me_ = go_.data.copy(); me_.name = "ACV_tree_" + tname
            vs = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", vs); vs = vs.reshape(-1, 3)
            sxy = Rt * CR / 9.0 / max(1e-3, float(np.hypot(vs[:, 0], vs[:, 1]).max())); szz = Ht * CR / 9.0 / max(1e-3, float(vs[:, 2].max()))
            vs *= np.array([sxy, sxy, szz], np.float32); me_.vertices.foreach_set("co", vs.ravel()); me_.update()
            for si, m_ in enumerate((tm, tm2, trunk_m)): me_.materials[si] = m_
            tpl = bpy.data.objects.new("ACV_tree_tpl_" + tname, me_); scn.collection.objects.link(tpl)
            tpl.location = (0, 0, -5000); tpl.hide_render = True; tpl.hide_viewport = True
            mk_ = tsel == ti
            if mk_.any():
                instancer("ACV_trees_" + tname, np.c_[TR[mk_, :2], tz[mk_]], TR[mk_, 2], tpl, {q_: v_[mk_] for q_, v_ in ex.items()},
                          gate="gone" if TR.shape[1] > 3 else None)
            bpy.data.objects.remove(go_, do_unlink=True)
    else:
        instancer("ACV_trees", np.c_[TR[:, :2], tz], TR[:, 2], tree_t, ex, gate="gone" if TR.shape[1] > 3 else None)
    print("trees", len(TR), flush=True)

# traffic: red blocks queued along the main roads, both directions
if TRAFFIC:
    cub = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * [5.0, 2.2, 3.4]
    cf = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]).ravel()
    car_t = template_obj("ACV_car_template", cub, cf, mat_flat("ACV_traffic", TRAFFIC_COL, rough=0.5, emit=0.25), np.full(5, 4))
    pts, rot = [], []
    for k, lane in (("major", 9.5), ("primary", 6.5), ("secondary", 4.5)):
        for p in unpack("road_" + k):
            seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
            if L[-1] < 30: continue
            for side in (-1, 1):
                tt = np.cumsum(rng.uniform(8.5, 15.0, int(L[-1] / 8.5) + 2)); tt = tt[tt < L[-1]]
                tt = tt[rng.random(len(tt)) < (0.85 if k != "secondary" else 0.55)]
                q = np.stack([np.interp(tt, L, p[:, 0]), np.interp(tt, L, p[:, 1])], 1)
                q2 = np.stack([np.interp(tt + 1, L, p[:, 0]), np.interp(tt + 1, L, p[:, 1])], 1)
                tg = q2 - q; tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
                q = q + np.stack([-tg[:, 1], tg[:, 0]], 1) * lane * side
                pts.append(q); rot.append(np.arctan2(tg[:, 1], tg[:, 0]))
    if pts:
        q = np.concatenate(pts); ang = np.concatenate(rot)
        zq = surf(q[:, 0], q[:, 1]) + 2.6
        o = instancer("ACV_traffic", np.c_[q, zq], np.ones(len(q)), car_t, {"ang": ang, "rk": rng.random(len(q))}, gate="rk")
        # car heading: replace the random rotation with the road direction
        ng = o.modifiers["inst"].node_group; nn = ng.nodes
        rvn = [x for x in nn if x.bl_idname == "FunctionNodeRandomValue"][0]; cxn = [x for x in nn if x.bl_idname == "ShaderNodeCombineXYZ"][0]
        an = nn.new("GeometryNodeInputNamedAttribute"); an.data_type = "FLOAT"; an.inputs["Name"].default_value = "ang"
        ng.links.new(an.outputs["Attribute"], cxn.inputs["Z"]); nn.remove(rvn)
        print("traffic", len(q), flush=True)

# ---- real flyovers in a still view (BLR_FLYOVERS=<file in lpcity/data>, e.g. the Silk Board chapter cards; 2026-12-20).
#      Shots with a junction build them in the junction block instead (with moving deck traffic). ----
if os.environ.get("BLR_FLYOVERS") and not (SHOT and SHOT.get("junction")):
    import sys as _sys
    if HERE not in _sys.path: _sys.path.insert(0, HERE)
    import flyover_kit as FK
    _fo, FR, FCLR = FK.build(os.path.join(HERE, "lpcity", "data", os.environ["BLR_FLYOVERS"]), M, surf, 1.9, mesh_obj, mat_flat, srgb, 1)
    FK.clear_trees(bpy, bmesh, FCLR)
    if TRAFFIC and len(FR["x"]):          # deck traffic, same blocks as the street traffic
        o = instancer("ACV_flyover_traffic", np.c_[FR["x"], FR["y"], FR["z"] - 0.08], np.ones(len(FR["x"])), car_t,
                      {"ang": FR["ang"], "rk": rng.random(len(FR["x"]))}, gate="rk")
        ng = o.modifiers["inst"].node_group; nn = ng.nodes
        rvn = [x for x in nn if x.bl_idname == "FunctionNodeRandomValue"][0]; cxn = [x for x in nn if x.bl_idname == "ShaderNodeCombineXYZ"][0]
        an = nn.new("GeometryNodeInputNamedAttribute"); an.data_type = "FLOAT"; an.inputs["Name"].default_value = "ang"
        ng.links.new(an.outputs["Attribute"], cxn.inputs["Z"]); nn.remove(rvn)

# ---- junction traffic (shot option "junction", traffic_sim.py): vehicles queue on every real approach road ----
JUNC = None
if SHOT and SHOT.get("junction"):
    import sys as _sys
    if HERE not in _sys.path: _sys.path.insert(0, HERE)
    import traffic_sim as TS
    JD = SHOT["junction"]
    jx, jy = (((JD["at"][1] - M["grid"]["clon"]) * M["grid"]["mx"] - M["at_m"][0], (JD["at"][0] - M["grid"]["clat"]) * M["grid"]["my"] - M["at_m"][1])
              if "at" in JD else (0.0, 0.0))
    roads_ = {c: [p - [jx, jy] for p in unpack("road_" + c)] for c in ("major", "primary", "secondary", "tertiary")}
    arms_ = TS.trace_arms(roads_, r0=JD.get("r0", 70.0), arm_len=JD.get("arm_len", 1100.0))
    free_ = TS.free_roads(roads_, arms_) if JD.get("free", True) else []
    NFj = int(SHOT["frames"])
    JUNC = TS.simulate(arms_, NFj, fill=JD.get("fill", [[1, 0.2], [100, 0.2], [330, 1.0]]), out_rate=JD.get("out_rate", [[1, 0.5], [330, 1.1]]),
                       seed=JD.get("seed", 3), free=free_, free_rate=JD.get("free_rate", [[1, 0.22]]), scale=JD.get("scale", 1.9))
    JUNC["fill"] = [TS.keyed(JD.get("fill", [[1, 0.2], [100, 0.2], [330, 1.0]]), f) for f in range(1, NFj + 1)]
    xs = JUNC["x"] + jx; ys = JUNC["y"] + jy
    nx_, ny_ = -np.sin(JUNC["ang"]), np.cos(JUNC["ang"])
    def zdeck(X, Y):
        """height of the junction's road deck: above the terrain and the city's road ribbons within 20 m"""
        X = np.asarray(X, np.float64); Y = np.asarray(Y, np.float64); z = surf(X, Y)
        for rr_ in (12.0, 24.0, 36.0):
            for a8 in range(8):
                z = np.maximum(z, surf(X + rr_ * math.cos(a8 * math.pi / 4), Y + rr_ * math.sin(a8 * math.pi / 4)))
        return z + 2.9
    if JD.get("dress", True):
        zs = zdeck(xs, ys) + 0.08
    else:
        zs = np.maximum.reduce([surf(xs, ys), surf(xs + nx_ * 7, ys + ny_ * 7), surf(xs - nx_ * 7, ys - ny_ * 7)]) + 2.45
    tmat = mat_flat("ACV_vehicles", TRAFFIC_COL, rough=0.5, emit=0.2)
    # ---- the real flyovers and metro viaduct over the junction (flyover_kit.py, OSM paths; 2026-12-20) ----
    if JD.get("flyovers"):
        import flyover_kit as FK
        _fo, FR, FCLR = FK.build(os.path.join(HERE, "lpcity", "data", JD["flyovers"]), M, surf, JD.get("scale", 1.9), mesh_obj, mat_flat,
                                 srgb, NFj, lane_w=TS.LANE_W, vt_p=TS.VT_P)
        xs = np.concatenate([xs, FR["x"]]); ys = np.concatenate([ys, FR["y"]]); zs = np.concatenate([zs, FR["z"]])
        for kk_ in ("frame", "ang", "kind", "vid"): JUNC[kk_] = np.concatenate([JUNC[kk_], FR[kk_]])
        FK.clear_trees(bpy, bmesh, FCLR)

    # ---- the junction's roads dressed like ChatGPT's 4.3 look frame (2026-12-19): darker asphalt decks on the real roads
    #      (above the city's road ribbons), black-and-white kerbs, raised medians, footpaths, lane lines, turn arrows,
    #      stop lines, zebras, signal poles and street lights, at the vehicles' scale; trees standing on these roads go ----
    if JD.get("dress", True):
        LWd = TS.LANE_W * JD.get("scale", 1.9); k_ = JD.get("scale", 1.9) / 1.9; a_s = 1.9 * k_
        DV, DF, DC, EV, EF, EA = [], [], [], [], [], []      # EA: (signal phase, lamp colour) per lamp vertex
        HEAD = srgb("#1E1F20")
        ASP = srgb(JD.get("asphalt", "#8E8983")); PNT = srgb("#F6F3EC"); BLK = np.array(srgb("#2C2F31")); LGT = np.array(srgb("#F2F0EA"))
        MED = srgb("#DAD6CD"); POLE = srgb("#CFCBC3"); DARK = srgb("#3A3D3F")
        from mathutils.geometry import tessellate_polygon as _tess
        # turn arrows in metres (across: + is the driver's left; along: + is forward); "straight" is ChatGPT's
        # turn_arrow mark (road_markings.svg, its left/right marks are the same straight arrow), the turns drawn here
        ARW = {"straight": [(-1.05, 1.5), (0.0, 2.4), (1.05, 1.5), (0.4, 1.5), (0.4, 0.0), (-0.4, 0.0), (-0.4, 1.5)],
               "left": [(-0.4, 0.0), (0.4, 0.0), (0.4, 1.6), (1.1, 1.6), (1.1, 1.3), (1.9, 2.0), (1.1, 2.7), (1.1, 2.4), (-0.4, 2.4)]}
        ARW["right"] = [(-x, y) for x, y in reversed(ARW["left"])]
        ARWT = {kk_: [tuple(t3) for t3 in _tess([[Vector((x, y, 0)) for x, y in v]])] for kk_, v in ARW.items()}

        def normals(P):
            tg = np.gradient(P, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
            return np.c_[-tg[:, 1], tg[:, 0]], tg

        def strip(P, nn, o0, o1, col, dz=0.0, keep=None):
            A = P + [jx, jy] + nn * o0; B = P + [jx, jy] + nn * o1
            za = zdeck(A[:, 0], A[:, 1]) + dz; zb_ = zdeck(B[:, 0], B[:, 1]) + dz
            b0 = len(DV); per = np.ndim(col) == 2
            for i in range(len(P)):
                DV.append((A[i, 0], A[i, 1], za[i])); DV.append((B[i, 0], B[i, 1], zb_[i]))
            for i in range(len(P) - 1):
                if keep is not None and not keep[i]: continue
                q = b0 + 2 * i; DF.append((q, q + 2, q + 3, q + 1)); DC.append(col[i] if per else col)

        def bars(P, nn, s, s0, s1, o0, o1, col, dz, wbar=None, gapw=None, across=False):
            """paint between path distances s0..s1 and offsets o0..o1; across=True: zebra bars (stripes along the road)"""
            i0, i1 = int(np.searchsorted(s, s0)), int(np.searchsorted(s, s1))
            if i1 <= i0: return
            if not across:
                strip(P[i0:i1 + 1], nn[i0:i1 + 1], o0, o1, col, dz); return
            o = o0
            while o + wbar <= o1 + 1e-6:
                strip(P[i0:i1 + 1], nn[i0:i1 + 1], o, o + wbar, col, dz); o += wbar + gapw

        def box(x, y, z0, du, dv, h, ux, uy, col, emis=None):
            V_, F_ = (EV, EF) if emis else (DV, DF)
            if emis: EA.extend([emis] * 8)
            b0 = len(V_); vx, vy = -uy, ux
            for zz in (z0, z0 + h):
                for su_, sv_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    V_.append((x + ux * su_ * du / 2 + vx * sv_ * dv / 2, y + uy * su_ * du / 2 + vy * sv_ * dv / 2, zz))
            for f_ in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                F_.append(tuple(b0 + i for i in f_))
                if not emis: DC.append(col)

        def at(P, nn, tg, s, sd):
            i = int(np.clip(np.searchsorted(s, sd), 0, len(P) - 1)); return P[i] + [jx, jy], nn[i], tg[i]

        def arrow(P, nn, tg, s, sd, oc, kind):
            c, n_, t_ = at(P, nn, tg, s, sd); o = c + n_ * oc; b0 = len(DV)
            XY = np.array([o + t_ * (y * a_s) + n_ * (x * a_s) for x, y in ARW[kind]]); Z = zdeck(XY[:, 0], XY[:, 1]) + 0.07
            for (x_, y_), z_ in zip(XY, Z): DV.append((x_, y_, z_))
            for t3 in ARWT[kind]: DF.append((b0 + t3[0], b0 + t3[1], b0 + t3[2])); DC.append(PNT)

        def signal(P, nn, tg, s, sd, oo, span, ph):
            """a Bengaluru signal at the stop line (Google Maps: 'Silk Board Signal'): black-and-white based pole, a
            cantilever over the inbound lanes, three heads (red / amber / green, facing the queue, the same three as dots
            on top so they read from above); lamps follow the traffic model's phase for this road"""
            kk = k_ * 1.6                      # stylised size: reads from the drone height
            c, n_, t_ = at(P, nn, tg, s, sd); b_ = c + n_ * oo; z0 = float(zdeck(b_[0], b_[1])) + 0.18; ux, uy = t_
            box(b_[0], b_[1], z0, 0.45 * kk, 0.45 * kk, 7.4 * kk, ux, uy, DARK)
            for zb2, cb in ((0.0, BLK.tolist()), (0.6, LGT.tolist()), (1.2, BLK.tolist()), (1.8, LGT.tolist())):
                box(b_[0], b_[1], z0 + zb2 * kk, 0.56 * kk, 0.56 * kk, 0.6 * kk, ux, uy, cb)
            ac = b_ - n_ * (span / 2 + 0.6 * kk)
            box(ac[0], ac[1], z0 + 7.0 * kk, 0.3 * kk, span + 1.2 * kk, 0.3 * kk, ux, uy, DARK)
            for hd, hz in ((b_ - n_ * (0.42 * span + 0.9 * kk), z0 + 4.8 * kk), (b_ - n_ * (span + 0.4 * kk), z0 + 4.8 * kk),
                           (b_ - t_ * 0.55 * kk, z0 + 2.5 * kk)):
                box(hd[0], hd[1], hz, 0.8 * kk, 0.8 * kk, 2.1 * kk, ux, uy, HEAD)
                lp = hd - t_ * 0.45 * kk
                for li, lz in ((0, 1.45), (1, 0.8), (2, 0.15)):
                    box(lp[0], lp[1], hz + lz * kk, 0.12 * kk, 0.56 * kk, 0.56 * kk, ux, uy, None, emis=(ph, li))
                for li, so in ((0, -0.26), (1, 0.0), (2, 0.26)):
                    tp = hd + n_ * so * kk
                    box(tp[0], tp[1], hz + 2.1 * kk, 0.3 * kk, 0.3 * kk, 0.06 * kk, ux, uy, None, emis=(ph, li))

        def lamp(P, nn, tg, s, sd, oo, side):
            c, n_, t_ = at(P, nn, tg, s, sd); b_ = c + n_ * oo; z0 = float(zdeck(b_[0], b_[1])) + 0.18; ux, uy = t_
            box(b_[0], b_[1], z0, 0.22 * k_, 0.22 * k_, 9.0 * k_, ux, uy, POLE)
            ac = b_ - n_ * side * 1.3 * k_; box(ac[0], ac[1], z0 + 8.8 * k_, 0.16 * k_, 2.6 * k_, 0.16 * k_, ux, uy, POLE)
            hc = b_ - n_ * side * 2.5 * k_; box(hc[0], hc[1], z0 + 8.6 * k_, 0.5 * k_, 1.0 * k_, 0.25 * k_, ux, uy, LGT.tolist())

        for ai_, a_ in enumerate(arms_):
            P = a_["path"]; n = TS.LANES[a_["cls"]]; nn, tg = normals(P); s = TS._cum(P); se = s[-1]
            two = a_["kind"] == "two-way"; inb = a_["kind"] in ("in", "two-way")
            w0, w1 = (-n * LWd, n * LWd) if two else (-n * LWd / 2, n * LWd / 2)
            mh = 0.7 * k_ if two else 0.0
            strip(P, nn, w0, w1, ASP)
            kk = s < se - 16 * k_; live = s < se - 22 * k_
            kc = np.where((((s // (1.0 * k_)) % 2) == 0)[:, None], BLK, LGT)          # black-and-white kerb paint, 1 m
            strip(P, nn, w0 - 0.9 * k_, w0, kc, 0.20, kk); strip(P, nn, w1, w1 + 0.9 * k_, kc, 0.20, kk)
            if two:
                strip(P, nn, w0 - 4.0 * k_, w0 - 0.9 * k_, MED, 0.18, kk); strip(P, nn, w1 + 0.9 * k_, w1 + 4.0 * k_, MED, 0.18, kk)
                strip(P, nn, -mh, mh, MED, 0.25, live)                                     # raised median
                strip(P, nn, -mh - 0.05, -mh + 0.3 * k_, kc, 0.26, live); strip(P, nn, mh - 0.3 * k_, mh + 0.05, kc, 0.26, live)
                bnds = [j * LWd for j in range(1, n)] + [-j * LWd for j in range(1, n)]
            else:
                bnds = [(j - n / 2) * LWd for j in range(1, n)]
            dash = ((s % (14.0 * k_)) < 5.5 * k_) & live
            for ob in bnds: strip(P, nn, ob - 0.25 * k_, ob + 0.25 * k_, PNT, 0.06, dash)
            for oe in (w0 + 0.7 * k_, w1 - 0.7 * k_): strip(P, nn, oe - 0.22 * k_, oe + 0.22 * k_, PNT, 0.06, live)
            if inb:            # stop line, turn arrows, a signal pole over the inbound lanes
                ia0, ia1 = (mh, w1) if two else (w0, w1)
                bars(P, nn, s, se - 21 * k_, se - 19.6 * k_, ia0 + 0.6 * k_, ia1 - 0.6 * k_, PNT, 0.07)
                for j in range(n):
                    oc = ia0 + (j + 0.5) * (ia1 - ia0) / n
                    kind_ = "straight" if n == 1 else ("left" if j == n - 1 else ("right" if (j == 0 and n >= 3) else "straight"))
                    arrow(P, nn, tg, s, se - 36 * k_, oc, kind_)
                signal(P, nn, tg, s, se - 19 * k_, ia1 + 2.0 * k_, ia1 - ia0, ai_ % 2)
            bars(P, nn, s, se - 17 * k_, se - 10 * k_, w0 + 0.8 * k_, w1 - 0.8 * k_, PNT, 0.07, wbar=1.0 * k_, gapw=1.0 * k_, across=True)
            for sl in np.arange(se - 40 * k_, max(0.0, se - 700.0), -42.0 * k_):           # street lights near the junction
                for side, oo in ((1, w1 + 2.2 * k_), (-1, w0 - 2.2 * k_)):
                    lamp(P, nn, tg, s, sl, oo, side)
        # the junction floor: the hull of all the road mouths (not a round plaza), in rings that follow the deck height
        R_ = JD.get("r0", 70.0) + 6; mo = []
        for a_ in arms_:
            P = a_["path"]; n = TS.LANES[a_["cls"]]; nn, tg = normals(P)
            w0, w1 = (-n * LWd, n * LWd) if a_["kind"] == "two-way" else (-n * LWd / 2, n * LWd / 2)
            for i_ in (-1, max(-len(P), -4)):
                e_ = P[i_] + [jx, jy]; mo += [e_ + nn[i_] * (w0 - 1.0 * k_), e_ + nn[i_] * (w1 + 1.0 * k_)]
        mo = np.array(sorted(map(tuple, mo)))
        def _cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lo_, hi_ = [], []
        for q_ in mo:
            while len(lo_) >= 2 and _cr(lo_[-2], lo_[-1], q_) <= 0: lo_.pop()
            lo_.append(q_)
        for q_ in mo[::-1]:
            while len(hi_) >= 2 and _cr(hi_[-2], hi_[-1], q_) <= 0: hi_.pop()
            hi_.append(q_)
        H_ = np.array(lo_[:-1] + hi_[:-1]); hb = []
        for i_ in range(len(H_)):                       # edges cut into pieces of at most 8 m
            p0, p1 = H_[i_], H_[(i_ + 1) % len(H_)]; m_ = max(1, int(np.ceil(np.linalg.norm(p1 - p0) / 8.0)))
            hb += [p0 + (p1 - p0) * t_ for t_ in np.arange(m_) / m_]
        hb = np.array(hb); cen = hb.mean(0); seg = len(hb); c0 = len(DV); rings = np.linspace(0, 1, 7)
        DV.append((cen[0], cen[1], float(zdeck(cen[0], cen[1]))))
        for f_ in rings[1:]:
            Q_ = cen + (hb - cen) * f_; Z_ = zdeck(Q_[:, 0], Q_[:, 1])
            for q in range(seg): DV.append((Q_[q, 0], Q_[q, 1], Z_[q]))
        for q in range(seg): DF.append((c0, c0 + 1 + q, c0 + 1 + (q + 1) % seg)); DC.append(ASP)
        for ri in range(len(rings) - 2):
            b_ = c0 + 1 + ri * seg; b2 = b_ + seg
            for q in range(seg):
                q2 = (q + 1) % seg; DF.append((b_ + q, b2 + q, b2 + q2, b_ + q2)); DC.append(ASP)
        sizes_ = np.array([len(f_) for f_ in DF], np.int32)
        _jr = mesh_obj("ACV_junction_roads", np.array(DV, np.float32), np.fromiter((i for f_ in DF for i in f_), np.int32),
                 mat_flat("ACV_junction_roads", attr=("col", "GEOMETRY"), rough=0.85), np.array([np.asarray(c_, np.float32) for c_ in DC]), sizes_)
        try: _jr.data.shade_flat()
        except Exception: pass
        if EF:      # signal lamps: the phase cycle of traffic_sim (7 s a phase, arms alternate; amber for the last 1.5 s)
            sm = bpy.data.materials.new("ACV_signal_lamp"); sm.use_nodes = True; snt = sm.node_tree; sp_ = snt.nodes["Principled BSDF"]
            sp_.inputs["Base Color"].default_value = (0.015, 0.015, 0.015, 1); sp_.inputs["Roughness"].default_value = 0.35
            def SA(nm):
                a = snt.nodes.new("ShaderNodeAttribute"); a.attribute_name = nm; a.attribute_type = "GEOMETRY"; return a.outputs["Fac"]
            def SM(op, a, b=None): return gn_math(snt, op, a, b)
            sph, slc = SA("ph"), SA("lc")
            stv = snt.nodes.new("ShaderNodeValue"); stv.name = "sigT"
            for f_ in range(1, NFj + 1):
                stv.outputs[0].default_value = f_ / 24.0; stv.outputs[0].keyframe_insert("default_value", frame=f_)
            CY = 7.0; tt = stv.outputs[0]
            mine = SM("SUBTRACT", 1.0, SM("MINIMUM", SM("ABSOLUTE", SM("SUBTRACT", SM("FLOOR", SM("MODULO", SM("DIVIDE", tt, CY), 2.0)), sph)), 1.0))
            tm_ = SM("MODULO", tt, CY)
            g_on = SM("MULTIPLY", mine, SM("LESS_THAN", tm_, CY - 1.5)); a_on = SM("MULTIPLY", mine, SM("GREATER_THAN", tm_, CY - 1.5))
            r_on = SM("SUBTRACT", 1.0, mine)
            def sel(k): return SM("SUBTRACT", 1.0, SM("MINIMUM", SM("ABSOLUTE", SM("SUBTRACT", slc, float(k))), 1.0))
            on = SM("ADD", SM("ADD", SM("MULTIPLY", sel(0), r_on), SM("MULTIPLY", sel(1), a_on)), SM("MULTIPLY", sel(2), g_on))
            snt.links.new(SM("ADD", SM("MULTIPLY", on, 40.0), 0.05), sp_.inputs["Emission Strength"])
            cc = None
            for k, hx in enumerate(("#FF3B2F", "#FFB020", "#2FE36A")):
                if cc is None:
                    cn = snt.nodes.new("ShaderNodeRGB"); cn.outputs[0].default_value = (*srgb(hx), 1); cc = cn.outputs[0]; continue
                mx = snt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; snt.links.new(sel(k), mx.inputs["Factor"])
                snt.links.new(cc, mx.inputs["A"]); mx.inputs["B"].default_value = (*srgb(hx), 1); cc = mx.outputs["Result"]
            snt.links.new(cc, sp_.inputs["Emission Color"])
            lo_ = mesh_obj("ACV_junction_lamps", np.array(EV, np.float32), np.array(EF, np.int32).ravel(), sm, None, np.full(len(EF), 4, np.int32))
            ea_ = np.array(EA, np.float32)
            for nm_, col_i in (("ph", 0), ("lc", 1)):
                aa = lo_.data.attributes.new(nm_, "FLOAT", "POINT"); aa.data.foreach_set("value", ea_[:, col_i].copy())
        # trees standing on these roads (or inside the junction) go
        from mathutils.kdtree import KDTree
        kds = []
        for a_ in arms_:
            P = a_["path"]; n = TS.LANES[a_["cls"]]; hw = (n * LWd if a_["kind"] == "two-way" else n * LWd / 2) + 4.0 * k_ + 2.0
            kd = KDTree(len(P))
            for i_, (px_, py_) in enumerate(P): kd.insert((px_ + jx, py_ + jy, 0.0), i_)
            kd.balance(); kds.append((kd, hw))
        nkill = 0
        for to in [o_ for o_ in bpy.data.objects if o_.name.startswith("ACV_trees") and o_.type == "MESH"]:
            co = np.empty(len(to.data.vertices) * 3, np.float32); to.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            kill = np.hypot(co[:, 0] - jx, co[:, 1] - jy) < R_ + 10
            for kd, hw in kds:
                for vi in np.nonzero(~kill)[0]:
                    if kd.find((float(co[vi, 0]), float(co[vi, 1]), 0.0))[2] < hw: kill[vi] = True
            if kill.any():
                bm_ = bmesh.new(); bm_.from_mesh(to.data); bm_.verts.ensure_lookup_table()
                bmesh.ops.delete(bm_, geom=[bm_.verts[i] for i in np.nonzero(kill)[0]], context="VERTS"); bm_.to_mesh(to.data); bm_.free()
            nkill += int(kill.sum())
        print("junction roads: faces", len(DF), "lamps", len(EF), "trees removed", nkill, flush=True)

    def boxes_geo(bx):
        V, F = [], []
        for (cx_, cy_, cz_, sx_, sy_, sz_) in bx:
            o_ = len(V)
            for (u, v, w) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
                V.append((cx_ + u * sx_ / 2, cy_ + v * sy_ / 2, cz_ + w * sz_ / 2))
            F += [[o_ + 0, o_ + 3, o_ + 2, o_ + 1], [o_ + 4, o_ + 5, o_ + 6, o_ + 7], [o_ + 0, o_ + 1, o_ + 5, o_ + 4],
                  [o_ + 1, o_ + 2, o_ + 6, o_ + 5], [o_ + 2, o_ + 3, o_ + 7, o_ + 6], [o_ + 3, o_ + 0, o_ + 4, o_ + 7]]
        return np.array(V, float), np.array(F).ravel(), np.full(len(F), 4)
    KINDS = [[(0, 0, 0.45, 2.2, 0.7, 0.9), (-0.2, 0, 1.25, 0.6, 0.6, 0.7)],                       # two-wheeler with rider
             [(0, 0, 0.5, 3.0, 1.5, 1.0), (-0.2, 0, 1.4, 2.2, 1.45, 0.8)],                          # auto-rickshaw
             [(0, 0, 0.5, 4.8, 2.0, 0.75), (-0.25, 0, 1.12, 2.6, 1.8, 0.62)],                       # car
             [(0, 0, 1.6, 11.5, 2.6, 3.0)], [(0, 0, 1.2, 5.4, 2.0, 2.4)]]                         # bus, truck
    # vehicles drawn by ChatGPT (vehicle_kit.py, 2026-12-19): one template per drawing; plain boxes if the kit is missing
    try:
        import vehicle_kit as VK
        VK_OK = os.path.exists(os.path.join(VK.ASSETS, "vehicles.json")) and JD.get("kit", True)
    except Exception as ex_:
        VK_OK = False; print("vehicle kit missing:", ex_, flush=True)
    sc_ = JD.get("scale", 1.9)
    if VK_OK:
        vmat = VK.material(TRAFFIC_COL)
        rr = ((JUNC["vid"] * 2654435761) % 4294967296) / 4294967296.0
        groups = []
        for kd, opts in VK.VARIANTS.items():
            acc = np.cumsum([w for _, w in opts]); mk = JUNC["kind"] == kd
            pick = np.searchsorted(acc, rr, side="right").clip(0, len(opts) - 1)
            for oi_, (nm, _) in enumerate(opts):
                groups.append((nm, mk & (pick == oi_)))
    else:
        groups = [("kind_%d" % kd, JUNC["kind"] == kd) for kd in range(5)]
    for gname, m_ in groups:
        if not m_.any(): continue
        if VK_OK and JD.get("kit") == "gpt3d":      # ChatGPT's 3D blocks (its Blender script), body in our traffic red
            tpl, _dims = VK.build_gpt(gname, scale=sc_, body_mat=tmat)
        elif VK_OK:
            tpl, _dims = VK.build(gname, scale=sc_, mat=vmat)
        else:
            kd = int(gname[-1]); V_, F_, S_ = boxes_geo([tuple(np.array(q) * sc_) for q in KINDS[kd]]); tpl = template_obj("ACV_vehicle_" + gname, V_, F_, tmat, S_)
        me = bpy.data.meshes.new("ACV_junction_" + gname); me.vertices.add(int(m_.sum()))
        me.vertices.foreach_set("co", np.c_[xs[m_], ys[m_], zs[m_]].astype(np.float32).ravel())
        for an, av in (("fr", JUNC["frame"][m_].astype(np.float32)), ("ang", JUNC["ang"][m_])):
            aa = me.attributes.new(an, "FLOAT", "POINT"); aa.data.foreach_set("value", av.astype(np.float32))
        o = bpy.data.objects.new("ACV_junction_" + gname, me); scn.collection.objects.link(o)
        ng = bpy.data.node_groups.new("ACV_junction_%s_gn" % gname, "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        n_ = ng.nodes; L_ = ng.links
        gi = n_.new("NodeGroupInput"); go = n_.new("NodeGroupOutput")
        stn = n_.new("GeometryNodeInputSceneTime")
        cmp = n_.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "NOT_EQUAL"; cmp.inputs["Epsilon"].default_value = 0.5
        L_.new(named(ng, "fr"), cmp.inputs[0]); L_.new(stn.outputs["Frame"], cmp.inputs[1])
        dg = n_.new("GeometryNodeDeleteGeometry"); dg.domain = "POINT"
        L_.new(gi.outputs[0], dg.inputs["Geometry"]); L_.new(cmp.outputs["Result"], dg.inputs["Selection"])
        ip = n_.new("GeometryNodeInstanceOnPoints"); oi = n_.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = tpl
        cx = n_.new("ShaderNodeCombineXYZ"); er = n_.new("FunctionNodeEulerToRotation")
        L_.new(named(ng, "ang"), cx.inputs["Z"]); L_.new(cx.outputs[0], er.inputs[0])
        L_.new(dg.outputs["Geometry"], ip.inputs["Points"]); L_.new(oi.outputs["Geometry"], ip.inputs["Instance"]); L_.new(er.outputs[0], ip.inputs["Rotation"])
        L_.new(ip.outputs[0], go.inputs[0])
        o.modifiers.new("inst", "NODES").node_group = ng
    print("junction: arms", len(arms_), "free roads", len(free_), "records", len(JUNC["frame"]), "vehicles f1/mid/end",
          int(JUNC["counts"][0]), int(JUNC["counts"][NFj // 2]), int(JUNC["counts"][-1]), flush=True)

# ---- light, sky, haze ----
el = math.radians(float(os.environ.get("BLR_SUN_EL", "19" if DAWN else "28")))
az = math.radians(float(os.environ.get("BLR_SUN_AZ", "88" if DAWN else "118")))
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = float(os.environ.get("BLR_SUN", "3.4" if DAWN else "5.4"))
sun_d.angle = math.radians(2.5); sun_d.color = (1.0, 0.86, 0.72) if DAWN else (1.0, 0.96, 0.9)
sun = bpy.data.objects.new("sun", sun_d); scn.collection.objects.link(sun)
sun.rotation_euler = (math.pi / 2 - el, 0, -az + math.pi)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = False
sk.sun_elevation = el; sk.sun_rotation = az; sk.altitude = 900.0; sk.aerosol_density = float(os.environ.get("BLR_AEROSOL", "1.2"))
bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(sk.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = float(os.environ.get("BLR_SKY", "0.16" if DAWN else "0.11"))
lp = nt.nodes.new("ShaderNodeLightPath"); fill = nt.nodes.new("ShaderNodeBackground")
fill.inputs["Color"].default_value = (*srgb("#E6E2E6" if DAWN else "#CFE0EC"), 1)
fill.inputs["Strength"].default_value = float(os.environ.get("BLR_FILL", "0.55" if DAWN else "0.26"))
mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
nt.links.new(fill.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
outn = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(mix.outputs[0], outn.inputs["Surface"])
HZ = float(os.environ.get("BLR_HAZE", "0.000024"))
if HZ > 0:
    bpy.ops.mesh.primitive_cube_add(size=1); hz = bpy.context.active_object; hz.name = "ACV_haze"
    hz.scale = (130000, 130000, 1400); hz.location = (0, 0, 600)
    hm = bpy.data.materials.new("ACV_haze"); hm.use_nodes = True; hnt = hm.node_tree; hnt.nodes.remove(hnt.nodes["Principled BSDF"])
    pv = hnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*srgb("#EEE9E6" if DAWN else "#E6EEF3"), 1)
    pv.inputs["Density"].default_value = HZ
    pv.inputs["Emission Color"].default_value = (*srgb("#E8DCD6" if DAWN else "#D9E5EE"), 1); pv.inputs["Emission Strength"].default_value = HZ * 1.2
    hnt.links.new(pv.outputs[0], hnt.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm)

# ---- camera: yaw toward 'at', pitch set so the horizon sits BLR_HZ px from the top (sky band for the title) ----
cxl, cyl, calt = M["cam"]; cz = float(surf(np.array([cxl]), np.array([cyl]))[0]) + calt
cam = bpy.data.cameras.new("cam"); cam.lens = M["lens"]; cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 5; cam.clip_end = 300000
camo = bpy.data.objects.new("cam", cam); scn.collection.objects.link(camo); camo.location = (cxl, cyl, cz)
half_v = math.atan(36 * 1080 / 1920 / 2 / M["lens"])
hz_px = float(os.environ.get("BLR_HZ", "330"))
pitch = math.atan(math.tan(half_v) * (540 - hz_px) / 540)
yaw = math.atan2(-cyl, -cxl)
camo.rotation_euler = (math.pi / 2 - pitch, 0, yaw - math.pi / 2); scn.camera = camo
bpy.context.view_layer.update()

from bpy_extras.object_utils import world_to_camera_view
ov = {"view": VIEW, "res": [1920, 1080], "pins": {}}
for nme, (x, y) in M["labels"].items():
    v = world_to_camera_view(scn, camo, Vector((x, y, float(surf(np.array([x]), np.array([y]))[0]) + 4)))
    ov["pins"][nme] = [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), int(v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1)]


def ll_local(lat, lon):
    """lat/lon -> this view's local metres (needs meta at_m + grid from prep_lpcity, 2026-12-19)."""
    G_ = M["grid"]; return (lon - G_["clon"]) * G_["mx"] - M["at_m"][0], (lat - G_["clat"]) * G_["my"] - M["at_m"][1]


def key_curve(fc_owner, path, keys, idx=-1):
    """keys = [[frame, value], ...]; smooth Bezier (auto-clamped = ease in/out, no overshoot)."""
    for f, v in keys:
        if idx >= 0:
            arr = getattr(fc_owner, path); arr[idx] = v; fc_owner.keyframe_insert(path, index=idx, frame=f)
        else:
            setattr(fc_owner, path, v); fc_owner.keyframe_insert(path, frame=f)


if SHOT:
    NF = int(SHOT["frames"]); scn.frame_start, scn.frame_end = 1, NF; scn.render.fps = 24
    # camera: keys of [frame, cam lat, lon, height above ground (m)] and [frame, look-at lat, lon]; Track To an aim empty
    aim = bpy.data.objects.new("aim", None); scn.collection.objects.link(aim)
    camo.rotation_euler = (0, 0, 0); tc = camo.constraints.new("TRACK_TO"); tc.target = aim
    tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    for k in SHOT["cam"]:
        f = k["f"]; x, y = ll_local(*k["cam"][:2]); z = float(surf(np.array([x]), np.array([y]))[0]) + k["cam"][2]
        camo.location = (x, y, z); camo.keyframe_insert("location", frame=f)
        ax_, ay_ = ll_local(*k["at"][:2]); az_ = float(surf(np.array([ax_]), np.array([ay_]))[0]) + (k["at"][2] if len(k["at"]) > 2 else 0)
        aim.location = (ax_, ay_, az_); aim.keyframe_insert("location", frame=f)
        if "lens" in k: cam.lens = k["lens"]; cam.keyframe_insert("lens", frame=f)
    for o in (camo, aim):
        for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    # the year and the traffic amount
    for nodes, keys in ((TNODES, SHOT.get("year")), (TFNODES, SHOT.get("traffic"))):
        if not keys: continue
        for nd in nodes:
            for f, v in keys:
                nd.outputs[0].default_value = v; nd.outputs[0].keyframe_insert("default_value", frame=f)
    # ---- line layers that draw on (shot option "lines", 2026-12-20): metro lines, boundaries, channels, the census line.
    #      Each layer: {"src": file in lpcity/data with {"lines": [[[lat, lon], ...], ...]}, "colour", "width" m, "lift" m,
    #      "emit", "draw": [f0, f1] (every line grows from its start to its end over these frames), "hide": [f0, f1] (sinks away),
    #      "dash": metres (gaps, for unfinished lines)} ----
    for li_, LY in enumerate(SHOT.get("lines", [])):
        if LY["src"].startswith("npz:"):          # a line set already in this view's data (local metres), e.g. "npz:drain"
            src = {"lines": [[(0, 0)]], "_local": [p_ for p_ in unpack(LY["src"][4:])]}
        else:
            src = json.load(open(os.path.join(HERE, "lpcity", "data", LY["src"]), encoding="utf-8"))
        VV, FF, SS = [], [], []; vo = 0; wdt = float(LY.get("width", 30.0)); lift = float(LY.get("lift", 3.4))
        PL_ = [np.asarray(ln, float) if "_local" in src else np.array([ll_local(a_, b_) for a_, b_ in ln], float) for ln in (src["_local"] if "_local" in src else src["lines"])]
        PL_ = [q_ for q_ in PL_ if len(q_) >= 2]
        if LY.get("dash") or LY.get("join", True):      # join pieces that share an end point (OSM splits lines into short ways); linear time
            from collections import defaultdict
            key_ = lambda q: (round(float(q[0]) / 3.0), round(float(q[1]) / 3.0))
            ends_ = defaultdict(list)
            for i_, q_ in enumerate(PL_):
                ends_[key_(q_[0])].append(i_); ends_[key_(q_[-1])].append(i_)
            used_ = [False] * len(PL_); out_ = []
            def nxt_(k_, me_):
                c_ = [o_ for o_ in ends_[k_] if o_ != me_ and not used_[o_]]
                return c_[0] if len(ends_[k_]) == 2 and len(c_) == 1 else None
            for i_ in range(len(PL_)):
                if used_[i_]: continue
                used_[i_] = True; cur_ = PL_[i_]
                for _side in (0, 1):
                    while True:
                        k_ = key_(cur_[-1]); o_ = nxt_(k_, -1)
                        if o_ is None: break
                        used_[o_] = True; q_ = PL_[o_]
                        q_ = q_ if key_(q_[0]) == k_ else q_[::-1]
                        cur_ = np.vstack([cur_, q_[1:]])
                    cur_ = cur_[::-1]
                out_.append(cur_)
            PL_ = out_
        for p in PL_:
            if len(p) < 2: continue
            seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
            if L[-1] < 5: continue
            t = np.linspace(0, L[-1], max(2, int(L[-1] / 12.0) + 1))
            q = np.stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])], 1)
            tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
            nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * wdt / 2
            hh = np.maximum.reduce([surf(q[:, 0] + nr[:, 0], q[:, 1] + nr[:, 1]), surf(q[:, 0] - nr[:, 0], q[:, 1] - nr[:, 1]), surf(q[:, 0], q[:, 1])]) + lift
            kq = len(q); i = np.arange(kq - 1)
            if LY.get("dash"):
                i = i[(t[:-1] % (2 * LY["dash"])) < LY["dash"]]
            VV.append(np.concatenate([np.c_[q + nr, hh], np.c_[q - nr, hh]]))
            FF.append(np.stack([vo + i, vo + i + 1, vo + kq + i + 1, vo + kq + i], 1)); SS.append(t[i] / L[-1]); vo += 2 * kq
        if not VV: continue
        FFa = np.concatenate(FF)
        lo_ = mesh_obj("ACV_lines_%02d" % li_, np.concatenate(VV), FFa, mat_flat("ACV_lines_%02d" % li_, LY.get("colour", "#C8613A"), rough=0.6,
                       emit=float(LY.get("emit", 0.3))), sizes=np.full(len(FFa), 4, np.int32))
        aa = lo_.data.attributes.new("s", "FLOAT", "FACE"); aa.data.foreach_set("value", np.concatenate(SS).astype(np.float32))
        if LY.get("glow") is False: lo_.active_material["no_glow"] = 1      # a line layer that is not a route (opt out of the neon glow)
        if "draw" in LY:
            ng = bpy.data.node_groups.new("ACV_lines_%02d_draw" % li_, "GeometryNodeTree")
            ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
            ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
            gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
            vn = ng.nodes.new("ShaderNodeValue"); f0_, f1_ = LY["draw"]
            vn.outputs[0].default_value = -0.01; vn.outputs[0].keyframe_insert("default_value", frame=f0_)
            vn.outputs[0].default_value = 1.01; vn.outputs[0].keyframe_insert("default_value", frame=f1_)
            cmp = ng.nodes.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "GREATER_THAN"
            ng.links.new(named(ng, "s"), cmp.inputs[0]); ng.links.new(vn.outputs[0], cmp.inputs[1])
            dg = ng.nodes.new("GeometryNodeDeleteGeometry"); dg.domain = "FACE"
            ng.links.new(gi.outputs[0], dg.inputs["Geometry"]); ng.links.new(cmp.outputs["Result"], dg.inputs["Selection"])
            ng.links.new(dg.outputs[0], go.inputs[0])
            lo_.modifiers.new("draw", "NODES").node_group = ng
            act = ng.animation_data.action if ng.animation_data else None
            for fc in (getattr(act, "fcurves", None) or []):
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        if "hide" in LY:
            h0, h1 = LY["hide"]
            lo_.location.z = 0.0; lo_.keyframe_insert("location", index=2, frame=h0)
            lo_.location.z = -60.0; lo_.keyframe_insert("location", index=2, frame=h1)
        print("lines layer", li_, LY["src"], len(FFa), "faces", flush=True)
    # ---- tank cascade (shot option "cascade", 1.4 three valleys; Mac 2026-12-20): see cascade_kit.py ----
    if SHOT.get("cascade"):
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location("cascade_kit", os.path.join(HERE, "cascade_kit.py")); _ck = _iu.module_from_spec(_sp); _sp.loader.exec_module(_ck)
        _ck.build(globals())
    # ---- water pools that spread over the streets (shot option "pools", 7.4 floods): [[lat, lon, radius m, f0, f1], ...] ----
    PLV, PLF = [], []
    for pi_, (pla, plo, prad, pf0, pf1) in enumerate(SHOT.get("pools", [])):
        px_, py_ = ll_local(pla, plo); n_ = 28
        ang_ = np.linspace(0, 2 * np.pi, n_, endpoint=False); rj = prad * (0.8 + 0.35 * np.random.default_rng(pi_).random(n_))
        zz_ = float(surf(np.array([px_]), np.array([py_]))[0]) + 4.0
        V_ = np.c_[np.r_[0, np.cos(ang_) * rj], np.r_[0, np.sin(ang_) * rj], np.full(n_ + 1, 0.0)]
        F_ = np.array([[0, 1 + i, 1 + (i + 1) % n_] for i in range(n_)])
        po_ = mesh_obj("ACV_pool_%02d" % pi_, V_, F_.ravel(), bpy.data.materials.get("ACV_floodwater") or mat_flat("ACV_floodwater", "#7EC0EA", rough=0.15, spec=0.8, emit=0.55))
        po_.location = (px_, py_, zz_)
        for fr_, sc_ in ((pf0, 0.01), (pf1, 1.0)):
            po_.scale = (sc_, sc_, 1.0); po_.keyframe_insert("scale", frame=fr_)
    # label tracks for the HyperFrames overlay: screen position of each label on every frame
    trk = {"shot": SHOT_ID, "view": VIEW, "frames": NF, "fps": 24, "res": [1920, 1080], "labels": {}}
    pts3 = {n: Vector((x, y, float(surf(np.array([x]), np.array([y]))[0]) + 4)) for n, (x, y) in M["labels"].items()}
    for n, (la, lo) in SHOT.get("pins", {}).items():
        x, y = ll_local(la, lo); pts3[n] = Vector((x, y, float(surf(np.array([x]), np.array([y]))[0]) + 4))
    for n, (x, y) in (globals().get("CASCADE_PINS") or {}).items():
        pts3[n] = Vector((x, y, float(surf(np.array([x]), np.array([y]))[0]) + 4))
    if globals().get("CASCADE_TRACK"): trk["cascade"] = CASCADE_TRACK
    for n in pts3: trk["labels"][n] = []
    trk["year"] = []
    for f in range(1, NF + 1):
        scn.frame_set(f)
        for n, P3 in pts3.items():
            v = world_to_camera_view(scn, camo, P3)
            trk["labels"][n].append([round(v.x * 1920, 2), round((1 - v.y) * 1080, 2), int(v.z > 0)])
        trk["year"].append(round(TNODES[0].outputs[0].default_value, 3) if TNODES else YEAR0)
    if JUNC is not None:
        trk["fill"] = [round(float(v), 4) for v in JUNC["fill"]]; trk["veh_counts"] = [int(v) for v in JUNC["counts"]]
    if FADE:
        fy_ = np.array([q[0] for q in FADE]); fa_ = np.array([q[1] for q in FADE])
        trk["lost_frac"] = [round(float((fa_ * np.clip((y_ - fy_) / 1.5, 0, 1)).sum() / fa_.sum()), 4) for y_ in trk["year"]]
        trk["lost_pieces"] = len(FADE)
    FD = os.path.join(HERE, "lpcity", "frames", SHOT_ID + os.environ.get("BLR_FSUFFIX", "")); os.makedirs(FD, exist_ok=True)
    json.dump(trk, open(os.path.join(FD, "_track.json"), "w"))
    print("built in", round(time.time() - T0), "s; shot", SHOT_ID, NF, "frames", flush=True)
    if os.environ.get("BLR_SAVE") == "1":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "lpcity", SHOT_ID + "_shot.blend"), compress=True)
    scn.render.image_settings.color_depth = "8"
    scn.render.filepath = os.path.join(FD, "f_"); scn.render.use_overwrite = False; scn.render.use_placeholder = True
    fr = os.environ.get("BLR_FRAMES", "")                     # "a-b" to render part (two machines can share a shot)
    if fr:
        a_, b_ = [int(v) for v in fr.split("-")]; scn.frame_start, scn.frame_end = a_, b_
    # ---- neon glow on route lines (user, 2026-12-20: "metro lines, or any routes ... need some glow, like a neon glow"; motion/_kit/acv_glow.py) ----
    try:
        import sys as _sg, re as _rg
        _kd = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))
        if _kd not in _sg.path: _sg.path.insert(0, _kd)
        import acv_glow as _AG
        for _m in bpy.data.materials:
            if _m.users and not _m.get("no_glow") and _rg.match(r"ACV_(lines_\d\d|ring_\d\d\d)$", _m.name) and _m.use_nodes and "Principled BSDF" in _m.node_tree.nodes:
                _AG.mark(_m, tuple(_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3])
        _AG.setup(scn)
    except Exception as _e:
        print("glow hook failed:", repr(_e), flush=True)
    if os.environ.get("BLR_STILLS"):                          # only these frames, e.g. "1,120,240" (look checks)
        for f in [int(v) for v in os.environ["BLR_STILLS"].split(",")]:
            scn.frame_set(f); scn.render.filepath = os.path.join(FD, "still_%04d.png" % f); bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    print("DONE shot", SHOT_ID, "total", round(time.time() - T0), "s", flush=True)
else:
    json.dump(ov, open(os.path.splitext(OUT)[0] + "_overlay.json", "w"))
    print("built in", round(time.time() - T0), "s", flush=True)
    if os.environ.get("BLR_SAVE") == "1":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "lpcity", VIEW + "_v1.blend"), compress=True)
    scn.render.filepath = OUT; bpy.ops.render.render(write_still=True)
    print("DONE", OUT, "total", round(time.time() - T0), "s", flush=True)
