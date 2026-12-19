"""Bengaluru "Living Terrain" city plates (2026-12-19): white city, green trees, blue water, real routes.

  blender -b --factory-startup --python build_lpcity.py -- <view> <out.png> [samples] [scale%]

User (2026-12-19): "white approach when showing the city... green trees... water connections in blue, traffic in red...
terrains using white approach as terrains show shadows, green for vegetation, a bit brownish for patches... green scene
for maps/background: trees green, roads brownish, proper lighting/shadows... real routes of the city... more contrast
and saturation." Reads stages/lpcity/<view>.npz from prep_lpcity.py (all real data). 1 Blender unit = 1 m.
Env: BLR_GPU=1, BLR_ZE (terrain height x, 2.5), BLR_EXP, BLR_HZ (horizon height in px from the top, 330),
BLR_TRAFFIC=0/1 (overrides the view), BLR_SAVE=1 (keep a .blend).
"""
import bpy, json, math, os, sys, time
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
rng = np.random.default_rng(5)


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


# ---- fine terrain (regular 100 m grid, random diagonals = low-poly facets) ----
GH = (D["GH"] - M["at_h"]) * ZE; cls = D["cls"]; flip = D["flip"].astype(bool)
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
col = pal[cl2] * (0.97 + 0.05 * rng.random(len(F)))[:, None]
mesh_obj("ACV_terrain", V, F, mat_flat("ACV_terrain", attr=("col", "GEOMETRY"), rough=0.9), col)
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
lakes = unpack("lake"); LV, LF, LN = [], [], []; vo = 0
for p in lakes:
    if np.allclose(p[0], p[-1]): p = p[:-1]
    if len(p) < 3: continue
    zz = surf(p[:, 0], p[:, 1]); lvl = float(np.percentile(zz, 75)) + 1.2
    from mathutils.geometry import tessellate_polygon
    tri = np.array(tessellate_polygon([[Vector((float(a_), float(b_), 0)) for a_, b_ in p]]), np.int64).reshape(-1, 3)
    if not len(tri): continue
    # drop triangles that fall outside the outline (a bad fill of a self-touching ring)
    LV.append(np.c_[p, np.full(len(p), lvl)]); LF.append(tri + vo); vo += len(p)
if LV:
    LFa = np.concatenate(LF)
    mesh_obj("ACV_lakes", np.concatenate(LV), LFa, mat_flat("ACV_lakes", P["lake"], rough=0.25, spec=0.6))
ribbon("ACV_drains", unpack("drain"), 9.0, P["drain"], 1.4, rough=0.3)
# ---- roads (real OSM routes) ----
W = dict(major=36, primary=26, secondary=18, tertiary=12, minor=7)
for k in ("minor", "tertiary", "secondary", "primary", "major"):
    ribbon("ACV_road_" + k, unpack("road_" + k), W[k], P["road_major"] if k in ("major", "primary") else P["road"],
           1.6 + 0.15 * list(W).index(k) * -1 + 0.8)
ribbon("ACV_rail", unpack("road_rail"), 4.0, P["rail"], 2.0)
print("water + roads", round(time.time() - T0), "s", flush=True)

# ---- buildings: real footprints, white blocks ----
bp = D["bpts"].astype(np.float64); bn = D["bn"].astype(np.int64); bh = D["bh"].astype(np.float64); bacc = D["bacc"]
_st = np.concatenate([[0], np.cumsum(bn)]); _x = bp[:, 0]; _y = bp[:, 1]
_ar = 0.5 * np.abs(np.add.reduceat(_x * np.roll(_y, -1) - np.roll(_x, -1) * _y, _st[:-1]))   # approx (ring wrap ignored)
_keep = (_ar > float(os.environ.get("BLR_AMIN", "320" if LOOK == "green" else "140"))) & (rng.random(len(bn)) < float(os.environ.get("BLR_BKEEP", "0.28" if LOOK == "green" else "0.5")))
_keep |= bacc
_pm = np.repeat(_keep, bn); bp = bp[_pm]; bn = bn[_keep]; bh = bh[_keep]; bacc = bacc[_keep]
nb = len(bn); st = np.concatenate([[0], np.cumsum(bn)])
own = np.repeat(np.arange(nb), bn); loc = np.arange(len(bp)) - st[own]
nxt = st[own] + (loc + 1) % bn[own]
cxb = np.add.reduceat(bp[:, 0], st[:-1]) / bn; cyb = np.add.reduceat(bp[:, 1], st[:-1]) / bn
base = surf(cxb, cyb) - 3.0
top = base + 3.0 + bh * float(os.environ.get("BLR_BH", "0.9"))
T = len(bp)
BV = np.concatenate([np.c_[bp, base[own]], np.c_[bp, top[own]]])
walls = np.stack([np.arange(T), nxt, T + nxt, T + np.arange(T)], 1)
BF = np.concatenate([walls.ravel(), T + np.arange(T)])
BS = np.concatenate([np.full(T, 4), bn]).astype(np.int32)
bc = np.array(srgb(P["bld"]), np.float32) * (0.95 + 0.06 * rng.random((nb, 1)))
bc[bacc] = srgb(ACCENT)
fc = np.concatenate([bc[own], bc])
mesh_obj("ACV_buildings", BV, BF, mat_flat("ACV_bld", attr=("col", "GEOMETRY"), rough=0.75), fc, sizes=BS)
print("buildings", nb, round(time.time() - T0), "s", flush=True)


# ---- instanced things (trees, traffic) via Geometry Nodes ----
def instancer(name, pts, scale, template, extra=None):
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
    L.new(na.outputs["Attribute"], ip.inputs["Scale"]); L.new(rv.outputs["Value"], cx.inputs["Z"])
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
    tz = surf(TR[:, 0], TR[:, 1]) - 1.0
    cpal = np.array([srgb(h) for h in P["crown"]], np.float32)
    tcol = cpal[rng.integers(0, len(cpal), len(TR))] * (0.9 + 0.2 * rng.random((len(TR), 1)))
    tcol = np.concatenate([tcol, np.ones((len(TR), 1), np.float32)], 1)
    instancer("ACV_trees", np.c_[TR[:, :2], tz], TR[:, 2], tree_t, {"tc": tcol})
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
        o = instancer("ACV_traffic", np.c_[q, zq], np.ones(len(q)), car_t, {"ang": ang})
        # car heading: replace the random rotation with the road direction
        ng = o.modifiers["inst"].node_group; nn = ng.nodes
        rvn = [x for x in nn if x.bl_idname == "FunctionNodeRandomValue"][0]; cxn = [x for x in nn if x.bl_idname == "ShaderNodeCombineXYZ"][0]
        an = nn.new("GeometryNodeInputNamedAttribute"); an.data_type = "FLOAT"; an.inputs["Name"].default_value = "ang"
        ng.links.new(an.outputs["Attribute"], cxn.inputs["Z"]); nn.remove(rvn)
        print("traffic", len(q), flush=True)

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
fill.inputs["Strength"].default_value = float(os.environ.get("BLR_FILL", "0.55" if DAWN else "0.32"))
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
json.dump(ov, open(os.path.splitext(OUT)[0] + "_overlay.json", "w"))
print("built in", round(time.time() - T0), "s", flush=True)
if os.environ.get("BLR_SAVE") == "1":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "lpcity", VIEW + "_v1.blend"), compress=True)
scn.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print("DONE", OUT, "total", round(time.time() - T0), "s", flush=True)
