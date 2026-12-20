"""REGION shots for Bengaluru (Mac, 2026-12-20): build_lowpoly.py + a SHOT mode, the KRS reservoir with a modelled bed
and a keyed water level, river / pipeline draw-ons and pump stations lighting up.

  BLR_SHOT=<id> BLR_ENGINE=EEVEE blender -b --factory-startup --python build_region.py -- kaveri_wide x.png 24 100
  shots: regionshots.json (cam keys [lat, lon, metres above ground] + at [lat, lon] + lens; Bezier auto-clamped).
  frames: region/frames/<shot><BLR_FSUFFIX>/f_####.png + _track.json (screen points of pins per frame, storage, gauge,
  draw progress, pipe head height) for the PC's HyperFrames overlays. BLR_STILLS=1,200 renders only those frames.
  KRS outline: terrain/data/krs/krs_reservoir_google.json, TRACED FROM GOOGLE MAPS (user's rule: Google is the
  reference). The reservoir BED is MODELLED (no public bathymetry): deepest (38 m = the 124.8 ft gauge) by the dam,
  shallower up the arms and towards the shore. Water level is keyed as live storage (fraction of full), turned into a
  level with the modelled bed's own volume curve.

Original notes (build_lowpoly.py):
Bengaluru "Living Terrain" look (2026-12-19): low-poly 3D map in the Google Maps Default + Terrain palette.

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
SHOT_ID = os.environ.get("BLR_SHOT", "")
SHOT = json.load(open(os.path.join(HERE, "regionshots.json")))[SHOT_ID] if SHOT_ID else None
if SHOT:
    os.environ.setdefault("BLR_PAL", "white"); os.environ.setdefault("BLR_STEP", "450"); STEP = float(os.environ["BLR_STEP"])
    os.environ.setdefault("BLR_PIPE", "0")
    if "step" in SHOT: STEP = float(SHOT["step"])
    if "sun_az" in SHOT: os.environ.setdefault("BLR_SUN_AZ", str(SHOT["sun_az"]))
    if "haze" in SHOT: os.environ.setdefault("BLR_HAZE", str(SHOT["haze"]))          # the pipeline is built below as a draw-on (only when the shot asks)
ENGINE = os.environ.get("BLR_ENGINE", "CYCLES").upper()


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
    if SHOT:   # REGION shots cut against the v4 city plates: use the city's white-look greens and browns (PC review 2026-12-20 01:50)
        PAL.update(green="#D0E1BD", forest="#8BB46D", forest2="#83AD66", brown="#D6C1A0")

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
if ENGINE == "EEVEE":   # same EEVEE set-up as build_lpcity (moving shots)
    scn.render.engine = "BLENDER_EEVEE"; ee = scn.eevee; ee.taa_render_samples = SAMPLES
    for a_, v_ in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 3), ("shadow_step_count", 12),
                   ("use_gtao", True), ("gtao_distance", 2.0), ("fast_gi_distance", 2.0), ("volumetric_end", 400.0),
                   ("volumetric_tile_size", "8"), ("volumetric_samples", 48), ("use_volumetric_shadows", False)):
        try: setattr(ee, a_, v_)
        except Exception as e: print("eevee setting skipped", a_, e)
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

# ---- KRS reservoir (shot mode): Google-traced outline, modelled bed ----
KRS = None
if SHOT and SHOT.get("krs"):
    kj = json.load(open(os.path.join(TER, "krs", "krs_reservoir_google.json")))
    polys = [np.array([ll2xy(la, lo) for lo, la in kj["outer"]])] + [np.array([ll2xy(la, lo) for lo, la in q]) for q in kj.get("parts", [])]
    dam_ll = json.load(open(os.path.join(TER, "krs", "krs_dam_osm.json")))["line"]
    dam = np.array([ll2xy(la, lo) for lo, la in dam_ll])
    KS = float(os.environ.get("BLR_KSTEP", "45"))
    allp = np.concatenate(polys); bx0, by0 = allp.min(0) - 1500; bx1, by1 = allp.max(0) + 1500
    kx, ky = np.meshgrid(np.arange(bx0, bx1, KS), np.arange(by0, by1, KS)); kny, knx = kx.shape
    P = np.stack([kx.ravel(), ky.ravel()], 1)

    def inside(P, poly):
        x, y = P[:, 0], P[:, 1]; res = np.zeros(len(P), bool); xa, ya = poly[:, 0], poly[:, 1]; xb, yb = np.roll(xa, -1), np.roll(ya, -1)
        for i0 in range(0, len(poly), 256):
            A = slice(i0, i0 + 256)
            c = ((ya[A][None] > y[:, None]) != (yb[A][None] > y[:, None])) & \
                (x[:, None] < (xb[A] - xa[A])[None] * (y[:, None] - ya[A][None]) / ((yb[A] - ya[A])[None] + 1e-12) + xa[A][None])
            res ^= (c.sum(1) % 2).astype(bool)
        return res
    IN_ = np.zeros(len(P), bool)
    for q in polys: IN_ |= inside(P, q)
    # boundary points every ~KS m, for distances
    bp = []
    for q in polys:
        qq = np.vstack([q, q[:1]]); sg = np.linalg.norm(np.diff(qq, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(sg)])
        t = np.arange(0, L[-1], KS); bp.append(np.stack([np.interp(t, L, qq[:, 0]), np.interp(t, L, qq[:, 1])], 1))
    bp = np.concatenate(bp)
    DB = np.full(len(P), 1e9)
    for i0 in range(0, len(P), 768):
        Q = P[i0:i0 + 768]; d2 = ((Q[:, None, :] - bp[None, :, :]) ** 2).sum(2); DB[i0:i0 + 768] = np.sqrt(d2.min(1))
    DAMD = np.sqrt(((P[:, None, :] - dam[None, ::2, :]) ** 2).sum(2)).min(1)
    FRL = float(np.median(hgt(P[IN_, 0], P[IN_, 1])))            # the DEM shows the full water surface
    DMAX = 38.0                                                   # 124.8 ft gauge at full = depth by the dam (modelled)
    tdam = np.clip(1 - DAMD / 26000.0, 0, 1)
    depth = np.where(IN_, DMAX * (1 - np.exp(-DB / 1100.0)) * (0.30 + 0.70 * tdam ** 1.3), 0.0)
    ZB = np.where(IN_, FRL - depth, hgt(P[:, 0], P[:, 1]) - 1.5)
    DIL = IN_ | (DB < 650)                                        # area where the terrain facets are replaced by the bed
    BEDA = IN_ | (DB < 1400)                                      # the bed reaches further, under the remaining facets (no gaps)
    # live storage curve of the modelled bed: level for a fraction of full
    # KRS figures are LIVE storage: water above the dead-storage level (gauge 74.38 ft); 0 = live storage empty
    LDEAD = FRL - DMAX + 74.38 * 0.3048
    lv = np.linspace(LDEAD, FRL, 400); vol = np.array([np.clip(L_ - ZB[IN_], 0, None).sum() for L_ in lv]) * KS * KS; vol = vol - vol[0]
    def level_for(frac): return float(np.interp(frac * vol[-1], vol, lv))
    def gauge_ft(L_): return round((L_ - (FRL - DMAX)) / 0.3048, 2)
    KRS = dict(FRL=FRL, nx=knx, ny=kny, x0=bx0, y0=by0)
    print("KRS: FRL %.1f m, cells %d in water, area %.1f km2, full storage (model) %.2f bn m3" % (FRL, IN_.sum(), IN_.sum() * KS * KS / 1e6, vol[-1] / 1e9), flush=True)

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
FOREST = SHOT.get("forest") if SHOT else None
def ring_mean(x, y, r):
    return sum(hgt(x + r * math.cos(a_ * math.pi / 4), y + r * math.sin(a_ * math.pi / 4)) for a_ in range(8)) / 8.0
if FOREST:     # 7.2 Kodagu opener (PC 02:33): folds a darker green, open ridge tops lighter (grassland), like Google terrain
    hc_ = hgt(cen[:, 0], cen[:, 1]); cav_ = hc_ - 0.5 * (ring_mean(cen[:, 0], cen[:, 1], 1200) + ring_mean(cen[:, 0], cen[:, 1], 2600))
    gr_ = (cl == 1) | (cl == 2) | (steep > 0.25)
    vf_ = np.clip(-cav_ / float(FOREST.get("cav_m", 110)), 0, 1); rf_ = np.clip(cav_ / 160.0, 0, 1)
    col[gr_] *= (1 - 0.32 * vf_[gr_])[:, None]
    col[gr_] = col[gr_] * (1 - 0.22 * rf_[gr_, None]) + np.array(srgb("#C9DDA6"), np.float32) * 0.22 * rf_[gr_, None]
col = np.concatenate([col, np.ones((len(F), 1), np.float32)], 1)
if KRS is not None:                       # cut the terrain where the modelled reservoir bed goes
    cj = np.clip(((cen[:, 0] - KRS["x0"]) / KS).astype(int), 0, KRS["nx"] - 1); ci = np.clip(((cen[:, 1] - KRS["y0"]) / KS).astype(int), 0, KRS["ny"] - 1)
    inb = (cen[:, 0] >= KRS["x0"]) & (cen[:, 0] < KRS["x0"] + KRS["nx"] * KS) & (cen[:, 1] >= KRS["y0"]) & (cen[:, 1] < KRS["y0"] + KRS["ny"] * KS)
    cut = inb & DIL.reshape(KRS["ny"], KRS["nx"])[ci, cj]
    F = F[~cut]; col = col[~cut]; print("terrain facets cut for KRS", int(cut.sum()), flush=True)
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

LEVEL_NODES, EDGE_NODES, KOBJ = [], [], {}
if KRS is not None:
    # bed: grid cells in the replaced area; dry bed brown, land around it in the terrain palette
    ny_, nx_ = KRS["ny"], KRS["nx"]; idg = np.arange(ny_ * nx_).reshape(ny_, nx_); D2 = BEDA.reshape(ny_, nx_)
    qa, qb, qc, qd = idg[:-1, :-1], idg[:-1, 1:], idg[1:, 1:], idg[1:, :-1]
    keep = D2[:-1, :-1] & D2[:-1, 1:] & D2[1:, 1:] & D2[1:, :-1]
    QF = np.stack([qa[keep], qb[keep], qc[keep], qd[keep]], 1)
    BV = to_bu(P[:, 0], P[:, 1], ZB)
    fin = IN_[QF].mean(1)                                          # share of the cell under the full reservoir
    fcl = cls_at(P[QF, 0].mean(1), P[QF, 1].mean(1))
    bcol = np.array(srgb(PAL["land"]), np.float32)[None].repeat(len(QF), 0)
    bcol[fcl == 1] = srgb(PAL["green"]); bcol[fcl == 2] = srgb(PAL["forest"])
    dry = np.array(srgb("#C9AE86"), np.float32); dry2 = np.array(srgb("#B99A6E"), np.float32)
    dd = depth[QF].mean(1); mixd = np.clip(dd / DMAX * 1.6, 0, 1)[:, None]
    bcol = np.where((fin > 0.5)[:, None], dry * (1 - mixd) + dry2 * mixd, bcol)
    bcol *= (0.965 + 0.07 * rng.random(len(QF)))[:, None]
    bcol = np.concatenate([bcol, np.ones((len(QF), 1), np.float32)], 1)
    bm_ = mat_flat("ACV_krs_bed", attr=True, rough=0.92)
    # waterline glow (7.9): a thin terracotta band where the bed meets the current water level
    nt_ = bm_.node_tree; pb = nt_.nodes["Principled BSDF"]
    geo = nt_.nodes.new("ShaderNodeNewGeometry"); sep = nt_.nodes.new("ShaderNodeSeparateXYZ"); nt_.links.new(geo.outputs["Position"], sep.inputs[0])
    lvn = nt_.nodes.new("ShaderNodeValue"); lvn.outputs[0].default_value = FRL * ZE / 1000; LEVEL_NODES.append(lvn)
    sub = nt_.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; nt_.links.new(sep.outputs["Z"], sub.inputs[0]); nt_.links.new(lvn.outputs[0], sub.inputs[1])
    ab = nt_.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt_.links.new(sub.outputs[0], ab.inputs[0])
    band = nt_.nodes.new("ShaderNodeMath"); band.operation = "LESS_THAN"; band.inputs[1].default_value = 0.0015   # ~0.5 m (x ZE) above/below the water: a thin line
    nt_.links.new(ab.outputs[0], band.inputs[0])
    edn = nt_.nodes.new("ShaderNodeValue"); edn.outputs[0].default_value = 0.0; EDGE_NODES.append(edn)
    mul = nt_.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt_.links.new(band.outputs[0], mul.inputs[0]); nt_.links.new(edn.outputs[0], mul.inputs[1])
    mc = nt_.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"
    nt_.links.new(mul.outputs[0], mc.inputs["Factor"]); nt_.links.new(pb.inputs["Base Color"].links[0].from_socket, mc.inputs[6])
    mc.inputs[7].default_value = (*srgb("#C8613A"), 1); nt_.links.new(mc.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Emission Color"].default_value = (*srgb("#C8613A"), 1); em = nt_.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    em.inputs[1].default_value = 0.0; nt_.links.new(mul.outputs[0], em.inputs[0]); nt_.links.new(em.outputs[0], pb.inputs["Emission Strength"])
    KOBJ["bed"] = mesh_obj("ACV_krs_bed", BV, QF, bm_, bcol, nverts=4)
    # water: flat sheet over the full reservoir cells, moved up and down (the bed hides it where it is higher)
    wkeep = IN_.reshape(ny_, nx_); wk = wkeep[:-1, :-1] | wkeep[:-1, 1:] | wkeep[1:, 1:] | wkeep[1:, :-1]
    wk &= keep
    WF = np.stack([qa[wk], qb[wk], qc[wk], qd[wk]], 1)
    WV = to_bu(P[:, 0], P[:, 1], np.zeros(len(P)))
    KOBJ["water"] = mesh_obj("ACV_krs_water", WV, WF, mat_flat("ACV_krs_water", "#4FA3D9", rough=0.3, spec=0.5), nverts=4)
    KOBJ["water"].location.z = FRL * ZE / 1000 - 0.0006
    # the dam: OSM line (on the dam in the Google satellite capture), a low-poly wall with a tiny bevel
    dq = dam; tg = np.gradient(dq, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * 22
    crest = FRL + 4.0; base = FRL - DMAX
    ring = [dq + nr, dq - nr]; DV = []
    for zz in (base, crest):
        for r_ in ring: DV.append(to_bu(r_[:, 0], r_[:, 1], np.full(len(dq), zz)))
    DV = np.concatenate(DV); k_ = len(dq); DFc = []
    for i in range(k_ - 1):
        a0, a1, b0, b1 = i, i + 1, k_ + i, k_ + i + 1          # bottom left/right rows
        c0, c1, d0, d1 = 2 * k_ + i, 2 * k_ + i + 1, 3 * k_ + i, 3 * k_ + i + 1
        DFc += [[c0, c1, d1, d0], [a0, a1, c1, c0], [b1, b0, d0, d1]]
    DFc += [[0, k_, 3 * k_, 2 * k_], [k_ - 1, 3 * k_ - 1, 4 * k_ - 1, 2 * k_ - 1]]
    damo = mesh_obj("ACV_krs_dam", DV, np.array(DFc), mat_flat("ACV_krs_dam", "#EDEAE2", rough=0.8), nverts=4)
    bv = damo.modifiers.new("bevel", "BEVEL"); bv.width = 0.0012; bv.segments = 2; bv.limit_method = "ANGLE"
    print("KRS bed", len(QF), "cells, water", len(WF), "cells", flush=True)

# pump stations (7.2 / 7.7): small white pump houses with a terracotta roof that lights up in order (markers, drawn larger than life)
STN_NODES = {}
if SHOT and SHOT.get("stations"):
    for st in json.load(open(os.path.join(IN, "vectors.json")))["places"]:
        if st["name"] not in SHOT["stations"]: continue
        x_, y_ = ll2xy(st["lat"], st["lon"]); h_ = float(hgt(np.array([x_]), np.array([y_]))[0])
        bpy.ops.mesh.primitive_cube_add(size=1); hb = bpy.context.active_object; hb.name = "ACV_pump_" + st["name"]
        hb.scale = (0.55, 0.32, 0.16); hb.location = (x_ / 1000, y_ / 1000, h_ * ZE / 1000 + 0.08)
        bvm = hb.modifiers.new("bevel", "BEVEL"); bvm.width = 0.01; bvm.segments = 2
        hb.data.materials.append(mat_flat("ACV_pump_wall", "#EEEBE3", rough=0.8))
        bpy.ops.mesh.primitive_cube_add(size=1); rf = bpy.context.active_object; rf.name = "ACV_pump_roof_" + st["name"]
        rf.scale = (0.58, 0.35, 0.03); rf.location = (x_ / 1000, y_ / 1000, h_ * ZE / 1000 + 0.17)
        rm = mat_flat("ACV_pump_roof_" + st["name"], "#C8613A", rough=0.6, emit=0.0); rf.data.materials.append(rm)
        STN_NODES[st["name"]] = rm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


# ---- ribbons: rivers, roads, pipeline ----
PROG = {}                                   # draw-on progress value nodes, keyed in shot mode


def ref_param(q, ref):
    """0..1 position of points q along the reference polyline ref (nearest point; used to order draw-ons)."""
    sg = np.linalg.norm(np.diff(ref, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(sg)])
    t = np.linspace(0, L[-1], 4000); R = np.stack([np.interp(t, L, ref[:, 0]), np.interp(t, L, ref[:, 1])], 1)
    out = np.empty(len(q))
    for i0 in range(0, len(q), 2048):
        d2 = ((q[i0:i0 + 2048, None, :] - R[None]) ** 2).sum(2); out[i0:i0 + 2048] = t[d2.argmin(1)] / L[-1]
    return out


def ribbon(name, lines, width_m, hexc, lift_m, step_m=300.0, rough=0.7, emit=0.0, ref=None, draw=None):
    VV, FF, SS = [], [], []; vo = 0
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
        if ref is not None: sq = ref_param(q, ref); SS.append(np.concatenate([sq, sq]))
        i = np.arange(k - 1); FF.append(np.stack([vo + i, vo + i + 1, vo + k + i + 1, vo + k + i], 1)); vo += 2 * k
    if not VV: return None
    m_ = mat_flat(name, hexc, rough=rough, emit=emit)
    o_ = mesh_obj(name, np.concatenate(VV), np.concatenate(FF), m_, nverts=4)
    if ref is not None and draw:
        at_ = o_.data.attributes.new("s", "FLOAT", "POINT"); at_.data.foreach_set("value", np.concatenate(SS).astype(np.float32))
        nt_ = m_.node_tree; pb = nt_.nodes["Principled BSDF"]; out_ = nt_.nodes["Material Output"]
        a_ = nt_.nodes.new("ShaderNodeAttribute"); a_.attribute_name = "s"; a_.attribute_type = "GEOMETRY"
        pv_ = nt_.nodes.new("ShaderNodeValue"); pv_.outputs[0].default_value = 0.0; PROG.setdefault(draw, []).append(pv_)
        lt_ = nt_.nodes.new("ShaderNodeMath"); lt_.operation = "LESS_THAN"
        nt_.links.new(a_.outputs["Fac"], lt_.inputs[0]); nt_.links.new(pv_.outputs[0], lt_.inputs[1])
        tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt_.nodes.new("ShaderNodeMixShader")
        nt_.links.new(lt_.outputs[0], mx_.inputs[0]); nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(pb.outputs[0], mx_.inputs[2])
        nt_.links.new(mx_.outputs[0], out_.inputs["Surface"])
        try: m_.surface_render_method = "DITHERED"
        except Exception: pass
    return o_


vec = json.load(open(os.path.join(IN, "vectors.json")))
kav = [r["xy"] for r in vec["rivers"] if r["name"] == "Kaveri"]
oth = [r["xy"] for r in vec["rivers"] if r["name"] not in ("Kaveri", "Kabini")]
KAV_REF = np.array([ll2xy(la, lo) for la, lo in [(12.47, 76.36), (12.43, 76.56), (12.41, 76.70), (12.30, 76.82), (12.21, 76.90),
                    (12.18, 77.03), (12.30, 77.17), (12.26, 77.45), (12.12, 77.78), (11.80, 77.80)]])
PIPE_REF = np.array([ll2xy(la, lo) for la, lo in [(12.2705, 77.1665), (12.3385, 77.1603), (12.40826, 77.20161), (12.6725, 77.4574),
                     (12.84629, 77.51671), (12.9757, 77.572)]])
if vec.get("kaveri_ref"):      # kaveri_west: the river chained from Talakaveri (OSM, gaps bridged on the valley floor)
    KAV_REF = np.array(vec["kaveri_ref"])
if KRS is not None:            # no river line drawn over the reservoir's water
    def _cut(lines):
        out = []
        for q in lines:
            q = np.asarray(q, float).reshape(-1, 2)
            cj = ((q[:, 0] - KRS["x0"]) / KS).astype(int); ci = ((q[:, 1] - KRS["y0"]) / KS).astype(int)
            ok = (cj >= 0) & (cj < KRS["nx"]) & (ci >= 0) & (ci < KRS["ny"])
            wet = np.zeros(len(q), bool); wet[ok] = IN_.reshape(KRS["ny"], KRS["nx"])[ci[ok], cj[ok]]
            run = []
            for pnt, w_ in zip(q, wet):
                if w_:
                    if len(run) > 1: out.append(np.array(run))
                    run = []
                else: run.append(pnt)
            if len(run) > 1: out.append(np.array(run))
        return out
    kav = _cut(kav)
DRAW = (SHOT or {}).get("draw", {})
ribbon("ACV_kaveri", kav, 420, PAL["river"], 60 if (SHOT and SHOT.get("forest")) else 12, rough=0.4, ref=KAV_REF if "kaveri" in DRAW else None, draw="kaveri" if "kaveri" in DRAW else None)
ribbon("ACV_rivers", oth, 170, PAL["river"], 45 if (SHOT and SHOT.get("forest")) else 10, rough=0.4)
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
if SHOT and ("pipe" in DRAW or SHOT.get("pipe_static")):
    TERRA = "#C8613A"                         # terracotta: the one thing the shot is about
    ribbon("ACV_pipe_draw", pipe, 320, TERRA, 34, step_m=150.0, rough=0.75, emit=0.0, ref=PIPE_REF, draw="pipe" if "pipe" in DRAW else None)
    if "pipe5" in DRAW:                       # Stage V (Oct 2024): drawn as a second line beside the main corridor (not a surveyed route)
        main_ = [np.asarray(p["xy"]).reshape(-1, 2) for p in vec["pipeline"] if p["name"] == "Cauvery Water Pipeline"]
        off = []
        for q in main_:
            tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; off.append(q + np.stack([-tg[:, 1], tg[:, 0]], 1) * 650)
        ribbon("ACV_pipe5_draw", off, 260, TERRA, 34, step_m=150.0, rough=0.75, emit=0.0, ref=PIPE_REF, draw="pipe5")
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
if SHOT:   # shot mode: the apron is a frame around the data only (on kaveri_west a full plane at the 30th percentile
          # covered the coast and the Mysuru plain); its height = the data's edge heights, so the seam stays low
    edge_h = np.concatenate([dem[0], dem[-1], dem[:, 0], dem[:, -1]])
    ap_h = float(np.percentile(edge_h, 20)) * ZE / 1000 - 0.03
    hw, hh, R_ = g["w"] / 2000 - 0.05, g["h"] / 2000 - 0.05, 20000.0
    apv = np.array([[-R_, -R_], [R_, -R_], [R_, R_], [-R_, R_], [-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]], np.float32)
    mesh_obj("ACV_apron", np.c_[apv, np.full(8, ap_h)], np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]),
             mat_flat("ACV_apron", PAL["land"], rough=0.9), nverts=4)
else:
    ap_h = float(np.percentile(dem, 30)) * ZE / 1000 - 0.02
    apv = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], np.float32) * 20000
    mesh_obj("ACV_apron", np.c_[apv, np.full(4, ap_h)], np.array([[0, 1, 2, 3]]), mat_flat("ACV_apron", PAL["land"], rough=0.9), nverts=4)

# ---- forest (7.2 Kodagu opener): the city's low-poly tree kit, dense on the forested slopes, sized to read from the air ----
if FOREST:
    from mathutils.kdtree import KDTree
    la0, la1, lo0, lo1 = FOREST["box"]; bx0_, by0_ = ll2xy(la0, lo0); bx1_, by1_ = ll2xy(la1, lo1)
    sp_ = float(FOREST.get("spacing_m", 120)); rr_ = np.random.default_rng(7)
    TX, TY = np.meshgrid(np.arange(bx0_, bx1_, sp_), np.arange(by0_, by1_, sp_)); TX = TX.ravel(); TY = TY.ravel()
    TX = TX + (rr_.random(TX.size) - 0.5) * sp_ * 0.9; TY = TY + (rr_.random(TY.size) - 0.5) * sp_ * 0.9
    tcl = cls_at(TX, TY); th_ = hgt(TX, TY); e_ = 150.0
    slope_ = np.hypot(hgt(TX + e_, TY) - hgt(TX - e_, TY), hgt(TX, TY + e_) - hgt(TX, TY - e_)) / (2 * e_)
    cavt = th_ - ring_mean(TX, TY, 1500)
    keep = (tcl == 2) | ((tcl == 1) & (slope_ > 0.10)) | (slope_ > 0.20)
    keep &= ~((cavt > 50) & (slope_ < 0.16) & (th_ > 1050))          # open grassy ridge tops (real in Kodagu)
    keep &= tcl != 3
    wi_ = np.clip(((TY - y0) / wm_res).astype(int), 0, wh_ - 1); wj_ = np.clip(((TX - x0) / wm_res).astype(int), 0, ww_ - 1); keep &= wmask[wi_, wj_] == 0
    rp_ = []                                                          # keep the river threads clear of crowns
    for l_ in kav + oth:
        q_ = np.asarray(l_, np.float64).reshape(-1, 2)
        if len(q_) < 2: continue
        sg_ = np.linalg.norm(np.diff(q_, axis=0), axis=1); L_ = np.concatenate([[0], np.cumsum(sg_)]); t_ = np.arange(0, L_[-1], 60.0)
        qq = np.stack([np.interp(t_, L_, q_[:, 0]), np.interp(t_, L_, q_[:, 1])], 1)
        qq = qq[(qq[:, 0] > bx0_ - 500) & (qq[:, 0] < bx1_ + 500) & (qq[:, 1] > by0_ - 500) & (qq[:, 1] < by1_ + 500)]
        rp_.append(qq)
    rp_ = np.concatenate(rp_) if rp_ else np.zeros((0, 2))
    if len(rp_):
        kd_ = KDTree(len(rp_))
        for i_, (a_, b_) in enumerate(rp_): kd_.insert((a_, b_, 0), i_)
        kd_.balance(); ii_ = np.where(keep)[0]
        near_ = np.array([kd_.find((TX[i_], TY[i_], 0))[2] < float(FOREST.get("river_clear_m", 260)) for i_ in ii_], bool)
        keep[ii_[near_]] = False
    TX, TY, th_ = TX[keep], TY[keep], th_[keep]; NT = len(TX)
    KITF = os.path.normpath(os.path.join(HERE, "..", "assets", "citykit", "gpt_v1", "gpt_trees_v1.blend"))
    TT = [("rain_tree", .30, 10.5, 17.0), ("neem", .28, 7.5, 19.0), ("silver_oak", .24, 5.0, 25.0), ("ashoka", .18, 2.4, 19.0)]
    k_ = float(FOREST.get("crown_m", 55)) / 10.5
    tmc = bpy.data.materials.new("ACV_ftree"); tmc.use_nodes = True; tn_ = tmc.node_tree; tp_ = tn_.nodes["Principled BSDF"]; tp_.inputs["Roughness"].default_value = 0.85
    ta_ = tn_.nodes.new("ShaderNodeAttribute"); ta_.attribute_name = "tc"; ta_.attribute_type = "INSTANCER"; tn_.links.new(ta_.outputs["Color"], tp_.inputs["Base Color"])
    tms = tmc.copy(); tms.name = "ACV_ftree_shade"; n2_ = tms.node_tree; a2_ = [n_ for n_ in n2_.nodes if n_.type == "ATTRIBUTE"][0]
    mm_ = n2_.nodes.new("ShaderNodeMix"); mm_.data_type = "RGBA"; mm_.blend_type = "MULTIPLY"; mm_.inputs["Factor"].default_value = 1.0
    n2_.links.new(a2_.outputs["Color"], mm_.inputs["A"]); mm_.inputs["B"].default_value = (0.74, 0.78, 0.72, 1)
    n2_.links.new(mm_.outputs["Result"], n2_.nodes["Principled BSDF"].inputs["Base Color"])
    trk_m = mat_flat("ACV_ftrunk", "#6E5E4D", rough=0.9)
    cpal_ = np.array([srgb(h_) for h_ in FOREST.get("crowns", ["#4E8A3A", "#5C9944", "#467F35", "#6AA34F", "#3F7631"])], np.float32)
    tcol_ = cpal_[rr_.integers(0, len(cpal_), NT)] * (0.88 + 0.24 * rr_.random((NT, 1)))
    tcol_ = np.concatenate([tcol_, np.ones((NT, 1), np.float32)], 1)
    tsc_ = (0.75 + 0.55 * rr_.random(NT)).astype(np.float32)
    acc_ = np.cumsum([t_[1] for t_ in TT]); acc_ = acc_ / acc_[-1]; tsel_ = np.searchsorted(acc_, rr_.random(NT), side="right").clip(0, len(TT) - 1)
    with bpy.data.libraries.load(KITF, link=False) as (src_, dst_): dst_.objects = ["GPT_tree_" + t_[0] for t_ in TT]
    tz_ = th_ * ZE / 1000.0 - 0.004
    for ti_, (tn, _w, Rt, Ht) in enumerate(TT):
        go_ = dst_.objects[ti_]; me_ = go_.data.copy(); me_.name = "ACV_ftree_" + tn
        vs = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", vs); vs = vs.reshape(-1, 3)
        sxy = Rt * k_ / 1000.0 / max(1e-3, float(np.hypot(vs[:, 0], vs[:, 1]).max())); szz = Ht * k_ / 1000.0 / max(1e-3, float(vs[:, 2].max()))
        vs *= np.array([sxy, sxy, szz], np.float32); me_.vertices.foreach_set("co", vs.ravel()); me_.update()
        for si_, m_ in enumerate((tmc, tms, trk_m)):
            if si_ < len(me_.materials): me_.materials[si_] = m_
        tpl = bpy.data.objects.new("ACV_ftpl_" + tn, me_); scn.collection.objects.link(tpl); tpl.location = (0, 0, -500); tpl.hide_render = True; tpl.hide_viewport = True
        mk_ = tsel_ == ti_
        if not mk_.any(): continue
        pm = bpy.data.meshes.new("ACV_forest_" + tn); P_ = np.c_[TX[mk_] / 1000, TY[mk_] / 1000, tz_[mk_]].astype(np.float32)
        pm.vertices.add(len(P_)); pm.vertices.foreach_set("co", P_.ravel())
        a_ = pm.attributes.new("s", "FLOAT", "POINT"); a_.data.foreach_set("value", tsc_[mk_])
        a_ = pm.attributes.new("tc", "FLOAT_COLOR", "POINT"); a_.data.foreach_set("color", tcol_[mk_].ravel())
        po = bpy.data.objects.new("ACV_forest_" + tn, pm); scn.collection.objects.link(po)
        ng = bpy.data.node_groups.new("ACV_forest_gn_" + tn, "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi_ = ng.nodes.new("NodeGroupInput"); go2 = ng.nodes.new("NodeGroupOutput"); ip_ = ng.nodes.new("GeometryNodeInstanceOnPoints")
        oi_ = ng.nodes.new("GeometryNodeObjectInfo"); oi_.inputs["Object"].default_value = tpl
        na_ = ng.nodes.new("GeometryNodeInputNamedAttribute"); na_.data_type = "FLOAT"; na_.inputs["Name"].default_value = "s"
        rv_ = ng.nodes.new("FunctionNodeRandomValue"); rv_.data_type = "FLOAT"; rv_.inputs["Max"].default_value = 6.283
        cx_ = ng.nodes.new("ShaderNodeCombineXYZ"); er_ = ng.nodes.new("FunctionNodeEulerToRotation")
        ng.links.new(gi_.outputs[0], ip_.inputs["Points"]); ng.links.new(oi_.outputs["Geometry"], ip_.inputs["Instance"])
        ng.links.new(na_.outputs["Attribute"], ip_.inputs["Scale"]); ng.links.new(rv_.outputs["Value"], cx_.inputs["Z"])
        ng.links.new(cx_.outputs[0], er_.inputs[0]); ng.links.new(er_.outputs[0], ip_.inputs["Rotation"]); ng.links.new(ip_.outputs[0], go2.inputs[0])
        po.modifiers.new("inst", "NODES").node_group = ng
        bpy.data.objects.remove(go_, do_unlink=True)
    print("forest trees", NT, flush=True)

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
HZ = float(os.environ.get("BLR_HAZE", "0.012" if ENGINE == "EEVEE" else "0.030"))   # EEVEE volumes read thicker
if HZ > 0:
    bpy.ops.mesh.primitive_cube_add(size=1)
    hz = bpy.context.active_object; hz.name = "ACV_haze"
    top = float(np.percentile(dem, 99.5)) * ZE / 1000 + 1.5
    hz.scale = (40000, 40000, top + 1); hz.location = (0, 0, (top - 1) / 2)
    hm_ = bpy.data.materials.new("ACV_haze"); hm_.use_nodes = True; hnt = hm_.node_tree; hnt.nodes.remove(hnt.nodes["Principled BSDF"])
    pv = hnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*srgb(PAL["haze"]), 1); HAZE_NODE = pv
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
Vw = VIEWS[VIEW] if VIEW in VIEWS else VIEWS["thirst_wide"]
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


if SHOT:
    NF = int(SHOT["frames"]); scn.frame_start, scn.frame_end = 1, NF; scn.render.fps = 24
    aim = bpy.data.objects.new("aim", None); scn.collection.objects.link(aim)
    camo.rotation_euler = (0, 0, 0); tcn = camo.constraints.new("TRACK_TO"); tcn.target = aim
    tcn.track_axis = "TRACK_NEGATIVE_Z"; tcn.up_axis = "UP_Y"
    def gz(x, y): return float(hgt(np.array([x]), np.array([y]))[0]) * ZE / 1000
    for k in SHOT["cam"]:
        f = k["f"]; x, y = ll2xy(*k["cam"][:2]); camo.location = (x / 1000, y / 1000, gz(x, y) + k["cam"][2] / 1000); camo.keyframe_insert("location", frame=f)
        ax_, ay_ = ll2xy(*k["at"][:2]); aim.location = (ax_ / 1000, ay_ / 1000, gz(ax_, ay_) + (k["at"][2] / 1000 if len(k["at"]) > 2 else 0)); aim.keyframe_insert("location", frame=f)
        if "lens" in k: cam.lens = k["lens"]; cam.keyframe_insert("lens", frame=f)
    def smooth(idb):
        ad = idb.animation_data
        if not ad or not ad.action: return
        fcs = ad.action.fcurves if hasattr(ad.action, "fcurves") else []
        if not fcs:
            try: fcs = [fc for lay in ad.action.layers for st_ in lay.strips for cb in st_.channelbags for fc in cb.fcurves]
            except Exception: fcs = []
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    for o_ in (camo, aim, cam): smooth(o_)
    def keyv(sock, keys, owner):
        for f, v in keys: sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
        smooth(owner)
    # KRS level (storage fraction of full -> level of the modelled bed), waterline glow
    STO = SHOT.get("krs", {}).get("storage") if KRS is not None else None
    if STO:
        for f, frac in STO:
            L_ = level_for(frac); KOBJ["water"].location.z = L_ * ZE / 1000 - 0.0006; KOBJ["water"].keyframe_insert("location", index=2, frame=f)
            for n_ in LEVEL_NODES: n_.outputs[0].default_value = L_ * ZE / 1000; n_.outputs[0].keyframe_insert("default_value", frame=f)
        smooth(KOBJ["water"]); [smooth(KOBJ["bed"].data.materials[0].node_tree)]
    if KRS is not None and SHOT["krs"].get("edge"):
        for n_ in EDGE_NODES: keyv(n_.outputs[0], SHOT["krs"]["edge"], KOBJ["bed"].data.materials[0].node_tree)
    if SHOT.get("haze_keys") and HZ > 0:      # haze can thicken / thin over the shot (7.2: far ridges fade at the Kodagu opener)
        for f, v in SHOT["haze_keys"]:
            HAZE_NODE.inputs["Density"].default_value = v; HAZE_NODE.inputs["Density"].keyframe_insert("default_value", frame=f)
            if "Emission Strength" in HAZE_NODE.inputs:
                HAZE_NODE.inputs["Emission Strength"].default_value = v * 1.3; HAZE_NODE.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        smooth(HAZE_NODE.id_data)
    for nm, keys in DRAW.items():
        for n_ in PROG.get(nm, []): keyv(n_.outputs[0], keys, n_.id_data)
    for nm, keys in SHOT.get("stations", {}).items():
        if nm in STN_NODES: keyv(STN_NODES[nm], [[f, v * 4.0] for f, v in keys], STN_NODES[nm].id_data)
    # track for the HyperFrames overlays
    trk = {"shot": SHOT_ID, "stage": STAGE, "frames": NF, "fps": 24, "res": [1920, 1080], "labels": {}, "slot": SHOT.get("slot")}
    pts3 = {}
    for p_ in vec["places"]:
        x, y = ll2xy(p_["lat"], p_["lon"]); pts3[p_["name"]] = Vector((x / 1000, y / 1000, gz(x, y) + 0.05))
    for n_, ll in SHOT.get("pins", {}).items():
        x, y = ll2xy(*ll[:2]); pts3[n_] = Vector((x / 1000, y / 1000, gz(x, y) + 0.05))
    for n_ in pts3: trk["labels"][n_] = []
    for k_ in ("storage", "gauge_ft", "level_m", "pipe", "pipe5", "kaveri", "pipe_head_elev_m"): trk[k_] = []
    hd = PIPE_REF; sgp = np.linalg.norm(np.diff(hd, axis=0), axis=1); Lp = np.concatenate([[0], np.cumsum(sgp)])
    for f in range(1, NF + 1):
        scn.frame_set(f)
        for n_, P3 in pts3.items():
            v = world_to_camera_view(scn, camo, P3); trk["labels"][n_].append([round(v.x * 1920, 2), round((1 - v.y) * 1080, 2), int(v.z > 0)])
        if STO:
            L_ = LEVEL_NODES[0].outputs[0].default_value * 1000 / ZE
            trk["level_m"].append(round(L_, 2)); trk["gauge_ft"].append(gauge_ft(L_))
            trk["storage"].append(round(float(np.interp(L_, lv, vol)) / vol[-1], 4))
        for nm in ("pipe", "pipe5", "kaveri"):
            if PROG.get(nm): trk[nm].append(round(PROG[nm][0].outputs[0].default_value, 4))
        if PROG.get("pipe"):
            t_ = PROG["pipe"][0].outputs[0].default_value * Lp[-1]; hx, hy = np.interp(t_, Lp, hd[:, 0]), np.interp(t_, Lp, hd[:, 1])
            trk["pipe_head_elev_m"].append(round(float(hgt(np.array([hx]), np.array([hy]))[0]), 1))
    if KRS is not None:
        trk["krs_note"] = "outline traced from Google Maps; bed modelled (38 m deepest by the dam = 124.8 ft at full); storage = live fraction of the model"
    FD = os.path.join(HERE, "region", "frames", SHOT_ID + os.environ.get("BLR_FSUFFIX", "")); os.makedirs(FD, exist_ok=True)
    json.dump(trk, open(os.path.join(FD, "_track.json"), "w"))
    print("built in", round(time.time() - T0), "s; shot", SHOT_ID, NF, "frames", flush=True)
    if os.environ.get("BLR_SAVE") == "1":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "region", SHOT_ID + "_shot.blend"), compress=True)
    scn.render.image_settings.color_depth = "8"
    scn.render.filepath = os.path.join(FD, "f_"); scn.render.use_overwrite = False; scn.render.use_placeholder = True
    # ---- neon glow on route lines (user, 2026-12-20: "metro lines, or any routes ... need some glow, like a neon glow"; motion/_kit/acv_glow.py) ----
    try:
        import sys as _sg, re as _rg
        _kd = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))
        if _kd not in _sg.path: _sg.path.insert(0, _kd)
        import acv_glow as _AG
        for _m in bpy.data.materials:
            if _m.users and _rg.match(r"ACV_pipe(5_draw|_draw|line)$", _m.name) and _m.use_nodes and "Principled BSDF" in _m.node_tree.nodes:
                _AG.mark(_m, tuple(_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3])
        _AG.setup(scn)
    except Exception as _e:
        print("glow hook failed:", repr(_e), flush=True)
    if os.environ.get("BLR_STILLS"):
        for f in [int(v) for v in os.environ["BLR_STILLS"].split(",")]:
            scn.frame_set(f); scn.render.filepath = os.path.join(FD, "still_%04d.png" % f); bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    print("DONE shot", SHOT_ID, "total", round(time.time() - T0), "s", flush=True)
    raise SystemExit(0)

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
