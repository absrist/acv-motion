"""Bengaluru "Living Terrain" look (2026-12-19): low-poly 3D map in the Google Maps Default + Terrain palette.

  blender -b --factory-startup --python build_lowpoly.py -- <stage> <view> <out.png> [samples] [scale%]

User (2026-12-19): "minimalist 3D motion, low-poly, parallax 2.5D... cinematic, bright... map references google maps
(Default + Terrain)... same theme throughout". ChatGPT's theme "The Living Terrain" (GPT References/Living Terrain):
late-morning sun 35-45 deg, soft shadows, pale blue sky to a warm horizon, gentle distance haze, matte faceted land.

Inputs (stages/<stage>/inputs, from prep_sat_stage.py + gmap_mosaic.py): height.npz (real heights), land_sat.jpg
(Google satellite mosaic: used only to decide each facet's colour class: forest / green / built / land), vectors.json
(rivers, pipeline, places). Plus terrain/data/blr_waterworks_wide.json (lakes, reservoirs: OSM) and
blr_roads_wide.json (main roads: OSM). Everything real; only the look is stylised.
Units: 1 Blender unit = 1 km; heights x ZE. Env: BLR_GPU=1, BLR_ZE (3), BLR_STEP (terrain facet size m, 650).
Writes <out> and <out>_overlay.json (screen points of places, pipeline and rivers, 1920x1080 frame) for labels.
"""
import bpy, bmesh, json, math, os, sys, time
import numpy as np
from mathutils import Vector

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:]
STAGE, VIEW, OUT = argv[0], argv[1], os.path.abspath(argv[2])
SAMPLES = int(argv[3]) if len(argv) > 3 else 64
SCALE = int(argv[4]) if len(argv) > 4 else 100
HERE = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(HERE, STAGE, "inputs")
TER = os.path.join(HERE, "..", "terrain", "data")
ZE = float(os.environ.get("BLR_ZE", "3")); STEP = float(os.environ.get("BLR_STEP", "650"))
rng = np.random.default_rng(11)


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


# ---- palette: Google Maps default/terrain, tuned with ChatGPT's "Living Terrain" ----
PAL = dict(land="#DCD4C0", land2="#D3CBB6", green="#BCD3AA", forest="#93B585", forest2="#7FA673",
           built="#E9E6DE", water="#8FC9E0", river="#7FC0DC", road_major="#A3A6A2", road="#C4C5BF",
           block=("#F3F0E9", "#E9E5DC", "#DDD8CC", "#F7F5F0"), accent="#C58A4B",
           sky_top="#7FB3DC", sky_hor="#E9E2D2", haze="#E3EBEF", haze_glow="#D3DFE6")
if os.environ.get("BLR_PAL") == "white":     # user 2026-12-19: white terrain (shadows read), green vegetation, brownish patches, water blue
    PAL.update(land="#F2F0EA", land2="#ECE9E1", green="#BFD9A4", forest="#6FA552", forest2="#5E9A47", built="#F7F6F2",
               water="#4FA3D9", river="#4FA3D9", road_major="#B9B3A7", road="#CEC9BF", accent="#1F7FCF", brown="#D3BC98")

# ---- data ----
z = np.load(os.path.join(IN, "height.npz")); g = json.loads(str(z["grid"]))
LP = np.load(os.path.join(IN, "lowpoly.npz"))                              # from prep_lowpoly.py (OpenCV work)
dem_s = LP["dem_s"]; dem = dem_s                                           # row 0 = south
H0, W0 = dem.shape
x0, y0 = -g["w"] / 2, -g["h"] / 2; sx, sy = g["w"] / (W0 - 1), g["h"] / (H0 - 1)


def hgt(x, y):
    """real height (m) at stage metres x, y (arrays), bilinear."""
    c = np.clip((np.asarray(x) - x0) / sx, 0, W0 - 1.001); r = np.clip((np.asarray(y) - y0) / sy, 0, H0 - 1.001)
    c0 = c.astype(int); r0 = r.astype(int); fc = c - c0; fr = r - r0
    return (dem_s[r0, c0] * (1 - fc) * (1 - fr) + dem_s[r0, c0 + 1] * fc * (1 - fr)
            + dem_s[r0 + 1, c0] * (1 - fc) * fr + dem_s[r0 + 1, c0 + 1] * fc * fr)


def ll2xy(lat, lon): return (lon - g["clon"]) * g["mx"], (lat - g["clat"]) * g["my"]


def to_bu(x, y, h): return np.stack([np.asarray(x) / 1000.0, np.asarray(y) / 1000.0, np.asarray(h) * ZE / 1000.0], -1)


CLS = LP["cls"]; cell = float(LP["cell"]); ch, cw = CLS.shape
print("classes %", [round(float((CLS == i).mean()) * 100, 1) for i in range(4)], flush=True)


def cls_at(x, y):
    c = np.clip(((np.asarray(x) - x0) / cell).astype(int), 0, cw - 1); r = np.clip(((np.asarray(y) - y0) / cell).astype(int), 0, ch - 1)
    return CLS[r, c]


# ---- scene ----
scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, SCALE
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = os.environ.get("BLR_LOOK", "AgX - Medium High Contrast")
scn.view_settings.exposure = float(os.environ.get("BLR_EXP", "-0.55"))
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.cycles.max_bounces = 4; scn.cycles.volume_bounces = 0; scn.cycles.transparent_max_bounces = 2
if os.environ.get("BLR_GPU") == "1":
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = t; pr.get_devices(); break
        except Exception: pass
    for d in pr.devices: d.use = d.type != "CPU"
    scn.cycles.device = "GPU"


def mesh_obj(name, V, F, mat=None, fcol=None, nverts=3):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32).reshape(-1, 3); F = np.asarray(F, np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    if isinstance(nverts, int):
        me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, nverts, dtype=np.int32))
    else:                                                                   # ragged faces: F flat, nverts = sizes
        me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F)
        me.polygons.add(len(nverts)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(nverts)[:-1]]).astype(np.int32))
    me.update(calc_edges=True)
    if fcol is not None:
        a = me.attributes.new("col", "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.asarray(fcol, np.float32).ravel())
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); return o


def mat_flat(name, hexc=None, rough=0.88, attr=False, spec=0.25, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = spec
    if attr:
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; a.attribute_type = "GEOMETRY"
        nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    if emit:
        p.inputs["Emission Color"].default_value = (*srgb(hexc), 1); p.inputs["Emission Strength"].default_value = emit
    return m


# ---- water mask (lakes, reservoirs; OSM polygons, rasterised in prep_lowpoly.py) ----
M = json.load(open(os.path.join(TER, "blr_vectors.json")))["grid"]


def master_to_stage(flat):
    a = np.asarray(flat, np.float64).reshape(-1, 2)
    lon = a[:, 0] / M["mx"] + M["clon"]; lat = a[:, 1] / M["my"] + M["clat"]
    return np.stack(ll2xy(lat, lon), 1)


wmask = LP["wmask"]; wm_res = float(LP["wres"]); wh_, ww_ = wmask.shape

# ---- low-poly terrain: jittered grid, flat facets ----
nx, ny = int(g["w"] / STEP) + 1, int(g["h"] / STEP) + 1
gx, gy = np.meshgrid(np.linspace(x0, -x0, nx), np.linspace(y0, -y0, ny))
jit = (rng.random((ny, nx, 2)) - 0.5) * STEP * 0.62
jit[[0, -1], :, :] = 0; jit[:, [0, -1], :] = 0
gx = gx + jit[..., 0]; gy = gy + jit[..., 1]
gh = hgt(gx, gy)
# lakes sit in hollows: push terrain under water a little down so the flat lake reads
wi = np.clip(((gy - y0) / wm_res).astype(int), 0, wh_ - 1); wj = np.clip(((gx - x0) / wm_res).astype(int), 0, ww_ - 1)
under = wmask[wi, wj] > 0; gh = np.where(under, gh - 6, gh)
V = to_bu(gx, gy, gh).reshape(-1, 3)
idx = np.arange(nx * ny).reshape(ny, nx)
a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
flip = rng.random(a.shape) < 0.5
t1 = np.where(flip[..., None], np.stack([a, b, c], -1), np.stack([a, b, d], -1))
t2 = np.where(flip[..., None], np.stack([a, c, d], -1), np.stack([b, c, d], -1))
F = np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])
cen = V[F].mean(1) * 1000.0                                                  # metres (z scaled, unused)
cl = cls_at(cen[:, 0], cen[:, 1])
# facet colour: class palette, a slight per-facet variation, greener on steep hills (Google terrain keeps hills green)
n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
steep = np.clip((1 - np.abs(n[:, 2])) / 0.35, 0, 1)
pal = np.array([srgb(PAL["land"]), srgb(PAL["green"]), srgb(PAL["forest"]), srgb(PAL["built"])], np.float32)
col = pal[cl]
if "brown" in PAL:                            # brownish patches on open land (low-frequency pattern)
    nz = np.sin(cen[:, 0] / 2300.0) * np.sin(cen[:, 1] / 1900.0 + 1.3) + 0.5 * np.sin((cen[:, 0] + cen[:, 1]) / 900.0)
    col[(cl == 0) & (nz > 0.45)] = np.array(srgb(PAL["brown"]), np.float32)
hillg = np.array(srgb(PAL["forest2"]), np.float32)
HG = 0.2 if "brown" in PAL else 0.65
col = col * (1 - HG * steep[:, None]) + hillg * HG * steep[:, None]
col *= (0.965 + 0.07 * rng.random(len(F)))[:, None]
col = np.concatenate([col, np.ones((len(F), 1), np.float32)], 1)
terr = mesh_obj("ACV_terrain", V, F, mat_flat("ACV_terrain", attr=True, rough=0.9), col)
print("terrain", len(F), "facets", round(time.time() - T0), "s", flush=True)

# ---- lakes: simplified outlines (low-poly), flat at the lake's level ----
LV, LF, LN = [], [], []; vo = 0; k0 = 0
for nn in LP["lake_n"]:
    q = LP["lake_xy"][k0:k0 + nn].astype(np.float64); k0 += nn
    lvl = float(np.median(hgt(q[:, 0], q[:, 1]))) - 1.5
    LV.append(to_bu(q[:, 0], q[:, 1], np.full(nn, lvl))); LF.append(np.arange(vo, vo + nn)); LN.append(int(nn)); vo += nn
if LV:
    lake = mesh_obj("ACV_lakes", np.concatenate(LV), np.concatenate(LF), mat_flat("ACV_water", PAL["water"], rough=0.35, spec=0.5), nverts=LN)
print("lakes", len(LN), flush=True)


# ---- ribbons: rivers, roads, pipeline ----
def ribbon(name, lines, width_m, hexc, lift_m, step_m=300.0, rough=0.7, emit=0.0):
    VV, FF = [], []; vo = 0
    for p in lines:
        p = np.asarray(p, np.float64).reshape(-1, 2)
        if len(p) < 2: continue
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < step_m * 0.5: continue
        t = np.linspace(0, L[-1], max(2, int(L[-1] / step_m) + 1))
        q = np.stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])], 1)
        tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * width_m / 2
        hh = hgt(q[:, 0], q[:, 1]) + lift_m / ZE
        lft = to_bu(q[:, 0] + nr[:, 0], q[:, 1] + nr[:, 1], hh); rgt = to_bu(q[:, 0] - nr[:, 0], q[:, 1] - nr[:, 1], hh)
        k = len(q); VV.append(np.concatenate([lft, rgt]))
        i = np.arange(k - 1); FF.append(np.stack([vo + i, vo + i + 1, vo + k + i + 1, vo + k + i], 1)); vo += 2 * k
    if not VV: return None
    return mesh_obj(name, np.concatenate(VV), np.concatenate(FF), mat_flat(name, hexc, rough=rough, emit=emit), nverts=4)


vec = json.load(open(os.path.join(IN, "vectors.json")))
kav = [r["xy"] for r in vec["rivers"] if r["name"] == "Kaveri"]
oth = [r["xy"] for r in vec["rivers"] if r["name"] not in ("Kaveri", "Kabini")]
ribbon("ACV_kaveri", kav, 420, PAL["river"], 12, rough=0.4)
ribbon("ACV_rivers", oth, 170, PAL["river"], 10, rough=0.4)
RW = os.path.join(TER, "blr_roads_wide.json")
if os.path.exists(RW):
    RD = json.load(open(RW))["roads"]
    ribbon("ACV_roads_major", [master_to_stage(l) for l in RD.get("major", [])], 190, PAL["road_major"], 16)
    ribbon("ACV_roads_primary", [master_to_stage(l) for l in RD.get("primary", [])], 110, PAL["road"], 14)
    if os.environ.get("BLR_SECONDARY", "1") == "1":
        ribbon("ACV_roads_secondary", [master_to_stage(l) for l in RD.get("secondary", [])], 70, PAL["road"], 12)
else:
    for k, v in vec["roads"].items():
        if k == "outline": continue
        ribbon(f"ACV_roads_{k}", [r["xy"] if isinstance(r, dict) else r for r in v], 220, PAL["road_major"], 16)
pipe = [p["xy"] for p in vec["pipeline"]]
if os.environ.get("BLR_PIPE", "1") == "1":
    ribbon("ACV_pipeline", pipe, 280, PAL["accent"], 30, rough=0.6, emit=0.15)

# ---- city: low-poly blocks where the satellite reads built-up ----
bi = np.argwhere(CLS == 3)
if len(bi):
    keep = rng.random(len(bi)) < float(os.environ.get("BLR_BLOCKS", "0.55"))
    bi = bi[keep]
    bx = x0 + (bi[:, 1] + 0.2 + 0.6 * rng.random(len(bi))) * cell; by = y0 + (bi[:, 0] + 0.2 + 0.6 * rng.random(len(bi))) * cell
    cx_, cy_ = ll2xy(12.9716, 77.5946); dist = np.hypot(bx - cx_, by - cy_) / 1000
    hm = (14 + 70 * np.exp(-dist / 7.0)) * (0.5 + rng.random(len(bi)) ** 2 * 1.6)        # taller in the core
    fw = 60 + 70 * rng.random(len(bi)); fd = 60 + 70 * rng.random(len(bi)); ang = rng.random(len(bi)) * math.pi / 2
    base = hgt(bx, by) - 4
    ca, sa = np.cos(ang), np.sin(ang)
    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], np.float64)
    VV = []
    for zz in (0, 1):
        for cx2, cy2 in corners:
            px = bx + (cx2 * fw / 2) * ca - (cy2 * fd / 2) * sa; py = by + (cx2 * fw / 2) * sa + (cy2 * fd / 2) * ca
            VV.append(to_bu(px, py, base + zz * hm / 1.0 * (1.0 / ZE) * 2.0))      # buildings x2, not x ZE
    VV = np.stack(VV, 1).reshape(-1, 3)                                     # per block 8 verts
    nb = len(bi); o = (np.arange(nb) * 8)[:, None]
    quads = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    FF = (o[:, None, :] + quads[None]).reshape(-1, 4)
    bc = np.array([srgb(h) for h in PAL["block"]], np.float32)[rng.integers(0, 4, nb)]
    fc = np.repeat(bc, 5, 0); fc = np.concatenate([fc, np.ones((len(fc), 1), np.float32)], 1)
    mesh_obj("ACV_blocks", VV, FF, mat_flat("ACV_blocks", attr=True, rough=0.8), fc, nverts=4)
    print("blocks", nb, flush=True)

# ---- apron: land far past the data, so the horizon never shows an edge (it fades into the haze) ----
ap_h = float(np.percentile(dem, 30)) * ZE / 1000 - 0.02
apv = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], np.float32) * 20000
mesh_obj("ACV_apron", np.c_[apv, np.full(4, ap_h)], np.array([[0, 1, 2, 3]]), mat_flat("ACV_apron", PAL["land"], rough=0.9), nverts=4)

# ---- light, sky, haze ----
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = float(os.environ.get("BLR_SUN", "3.4")); sun_d.angle = math.radians(5)
sun_d.color = (1.0, 0.95, 0.88)
sun = bpy.data.objects.new("sun", sun_d); scn.collection.objects.link(sun)
el, az = math.radians(float(os.environ.get("BLR_SUN_EL", "38"))), math.radians(float(os.environ.get("BLR_SUN_AZ", "118")))
sun.rotation_euler = (math.pi / 2 - el, 0, -az + math.pi)        # az: degrees clockwise from north, sun comes FROM there
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.45
nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
ramp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (*srgb(PAL["sky_hor"]), 1); ramp.color_ramp.elements[1].color = (*srgb(PAL["sky_top"]), 1)
bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
if os.environ.get("BLR_SKYTEX", "1") == "1":     # physical sky for what the camera sees: real blue, bright horizon
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = False
    sk.sun_elevation = el; sk.sun_rotation = az; sk.altitude = 2000.0
    sk.air_density = 1.0; sk.aerosol_density = float(os.environ.get("BLR_AEROSOL", "1.6"))
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"])
lp = nt.nodes.new("ShaderNodeLightPath"); fill = nt.nodes.new("ShaderNodeBackground")
fill.inputs["Color"].default_value = (*srgb("#C9DCE8"), 1); fill.inputs["Strength"].default_value = float(os.environ.get("BLR_FILL", "0.55"))
bg.inputs["Strength"].default_value = float(os.environ.get("BLR_SKY", "0.10")) if os.environ.get("BLR_SKYTEX", "1") == "1" else 1.0
mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
nt.links.new(fill.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
outn = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(mix.outputs[0], outn.inputs["Surface"])
# haze slab: thin scattering volume over the land (aerial perspective, far edge dissolves into the horizon)
HZ = float(os.environ.get("BLR_HAZE", "0.030"))
if HZ > 0:
    bpy.ops.mesh.primitive_cube_add(size=1)
    hz = bpy.context.active_object; hz.name = "ACV_haze"
    top = float(np.percentile(dem, 99.5)) * ZE / 1000 + 1.5
    hz.scale = (40000, 40000, top + 1); hz.location = (0, 0, (top - 1) / 2)
    hm_ = bpy.data.materials.new("ACV_haze"); hm_.use_nodes = True; hnt = hm_.node_tree; hnt.nodes.remove(hnt.nodes["Principled BSDF"])
    pv = hnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*srgb(PAL["haze"]), 1)
    pv.inputs["Density"].default_value = HZ
    if "Emission Strength" in pv.inputs:
        pv.inputs["Emission Color"].default_value = (*srgb(PAL["haze_glow"]), 1); pv.inputs["Emission Strength"].default_value = HZ * float(os.environ.get("BLR_HAZE_GLOW", "1.3"))
    hnt.links.new(pv.outputs[0], hnt.nodes["Material Output"].inputs["Volume"])
    hz.data.materials.append(hm_)

# ---- camera ----
VIEWS = {
    # Ch7 "Thirst" title card: from behind the Kaveri (south-west) up the climb to Bengaluru; sky band for the title
    "thirst_tc": dict(cam=(12.18, 77.12, 19.0), at=(12.84, 77.52, 0.0), lens=30, shift_y=0.06),
    "thirst_wide": dict(cam=(11.80, 77.10, 30.0), at=(12.52, 77.40, 0.0), lens=26, shift_y=0.0),
    "city_tc": dict(cam=(12.70, 77.40, 9.0), at=(13.02, 77.62, 0.0), lens=32, shift_y=0.0),
}
Vw = VIEWS[VIEW]
cxy = ll2xy(*Vw["cam"][:2]); txy = ll2xy(*Vw["at"][:2])
th = float(hgt(np.array([txy[0]]), np.array([txy[1]]))[0])
campos = Vector((cxy[0] / 1000, cxy[1] / 1000, Vw["cam"][2])); look = Vector((txy[0] / 1000, txy[1] / 1000, th * ZE / 1000 + Vw["at"][2]))
cam = bpy.data.cameras.new("cam"); cam.lens = Vw["lens"]; cam.sensor_width = 36; cam.clip_start = 0.05; cam.clip_end = 2000
cam.shift_y = Vw.get("shift_y", 0.0)
camo = bpy.data.objects.new("cam", cam); scn.collection.objects.link(camo); camo.location = campos
camo.rotation_euler = (look - campos).to_track_quat("-Z", "Y").to_euler(); scn.camera = camo
bpy.context.view_layer.update()

# ---- overlay points ----
from bpy_extras.object_utils import world_to_camera_view


def scr(x, y, h_m, lift=0.0):
    p = Vector((x / 1000, y / 1000, h_m * ZE / 1000 + lift)); v = world_to_camera_view(scn, camo, p)
    return [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), int(v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1)]


ov = {"stage": STAGE, "view": VIEW, "res": [1920, 1080], "pins": {}, "route": [], "rivers": []}
for p in vec["places"]:
    x, y = ll2xy(p["lat"], p["lon"]); ov["pins"][p["name"]] = scr(x, y, float(hgt(np.array([x]), np.array([y]))[0]), 0.05)
for l in pipe:
    q = np.asarray(l).reshape(-1, 2); ov["route"].append([scr(a_, b_, float(hgt(np.array([a_]), np.array([b_]))[0]), 0.06) for a_, b_ in q[::3]])
for r in vec["rivers"]:
    q = np.asarray(r["xy"]).reshape(-1, 2)
    ov["rivers"].append({"name": r["name"], "pts": [scr(a_, b_, float(hgt(np.array([a_]), np.array([b_]))[0]), 0.03) for a_, b_ in q[::3]]})
json.dump(ov, open(os.path.splitext(OUT)[0] + "_overlay.json", "w"))
print("built in", round(time.time() - T0), "s", flush=True)
if os.environ.get("BLR_SAVE") == "1":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, STAGE, f"blr_{STAGE}_lowpoly_v1.blend"), compress=True)
scn.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print("DONE", OUT, "total", round(time.time() - T0), "s", flush=True)
