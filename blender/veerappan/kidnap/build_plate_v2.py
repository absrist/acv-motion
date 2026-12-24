"""Veerappan CH10: builds one camera plate in "Veerappan land v2", the one Blender formula (2026-12-19, PC).

  blender -b --factory-startup --python build_plate_v2.py -- <PLATE> [out.blend] [samples]

The formula (brief: 03 Storyboard/CH10 redo brief v2.md, section 3) = the approved CH01 rich look, built so it stays
dense, thick and clear at the kidnap plates' distances (16-71 km):
  - the CH01 rich crowns (6 lumpy shapes, 6 greens, leaf-clump hollows, colour patches), with size and density
    following the camera: near the camera CH01's real sizes and density; farther away crowns grow and thin together
    (each stays about 1.5-3 pixels and the canopy stays closed). Fixed per plate from the nearest the camera comes,
    so nothing pops during a move. Valleys darker, ridges lighter.
  - CH01 rich ground (dark forest floor, olive / ochre plots with bunds, granite on steep faces, deep blue water);
    irrigated plains on the east stage in paddy, cane and banana greens; coconut palms by villages, canals, rivers.
  - towns and villages from the real OSM streets (prep_land_v2.py): roofs in terracotta, concrete, cream, grey.
  - real sun / moon per plate (plates.LOOKS_V2), the HDRI sky by day, moonless or moonlit nights with lit windows,
    street lamps in the towns only, a soft town glow.
  - the smooth camera (plates.py camera v2); distance haze and valley mist in the compositor (mist pass + AOV).
Env: VEER_GPU=1 (OptiX / Metal), VEER_TRY_MAX (tree tries, default 14 M), VEER_EXPO (view exposure).
Render with render_plate.py (unchanged: same object names).
"""
import bpy, bmesh, json, math, os, sys, random, time
T0 = time.time()
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plates as PL
DATA = PL.DATA_DIR
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PLATE = argv[0]
OUTB = argv[1] if len(argv) > 1 else os.path.join(HERE, "plates_v2", PLATE + ".blend")
LOOK, SUNPOS = PL.LOOKS_V2[PLATE]
if os.environ.get("VEER_LOOK"):                       # tests: another light on the same plate (VEER_SUN="az,el")
    LOOK = os.environ["VEER_LOOK"]
    SUNPOS = tuple(float(v) for v in os.environ.get("VEER_SUN", ",".join(map(str, SUNPOS))).split(","))
# lens blur like the approved CH01 shots (f-number x distance ~2 model units there; the v1 plates had 4x the blur)
FMUL = float(os.environ.get("VEER_FMUL", "4"))
# share of dry plots under a growing crop: monsoon plates (Jul-Sep, west) half; Oct-Nov plates (east) 40 %
SEASON_GREEN = float(os.environ.get("VEER_SEASON", {"K06": 0.65, "K07": 0.65, "K08": 0.65}.get(PLATE[:3], 0.50)))
NIGHT = LOOK in ("moonless", "moonlit")
SAMPLES = int(argv[2]) if len(argv) > 2 else (128 if NIGHT else 96 if LOOK == "overcast" else 64)
P = PL.PLATES[PLATE]
S = PL.S; ZE = PL.ZE
random.seed(11); rng = np.random.default_rng(11)
EAST_ = PLATE[:3] in ("K06", "K07", "K08")
HDRI_CANDIDATES = [
    r"S:\ACViO\Assets\_Channel Assets\Library\06 3D\HDRI skies (Poly Haven, CC0)\kloofendal_48d_partly_cloudy_puresky_4k.hdr",
    os.path.expanduser("~/ACViO/Assets/_Channel Assets/Library/06 3D/HDRI skies (Poly Haven, CC0)/kloofendal_48d_partly_cloudy_puresky_4k.hdr"),
]


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


d = np.load(os.path.join(DATA, "region_grid.npz"))
vec = json.load(open(os.path.join(DATA, "region_vectors.json"), encoding="utf-8"))
lv = np.load(os.path.join(DATA, "land_v2.npz"))
lines = json.load(open(os.path.join(DATA, "land_v2_lines.json"), encoding="utf-8"))
g = vec["grid"]
H0 = d["height"]; HMIN = float(H0.min())
water = d["water"].astype(np.float32); field = d["field"].astype(np.float32); road = d["road"].astype(np.float32)
green = d["green"].astype(np.float32) / 255 if "green" in d.files else np.zeros_like(field)
relief = np.clip(lv["relief"].astype(np.float32) / 60.0, -1, 1)
slope = lv["slope"].astype(np.float32)
built = lv["built"].astype(np.float32) / 255
palm = lv["palm"].astype(np.float32) / 255
houses = lv["houses"]
ny, nx = H0.shape
W, Hh = g["w"], g["h"]
RED = np.zeros_like(field); YARD = np.zeros_like(field); K08B_LANES = []
if PLATE.startswith("K08b"):   # S14 v2 (2026-12-24): villages the open data lacks, and the dry red-brown side west of the canal
    _ex = np.load(os.path.join(DATA, "k08b_villages.npz"))["houses"]; _el = json.load(open(os.path.join(DATA, "k08b_lines.json")))
    houses = np.concatenate([houses, _ex]); K08B_LANES = _el["lanes"] + _el["village_roads"]
    lines["water"] += [{"kind": "canal", "name": "Mettur West Canal", "pts": c_} for c_ in _el["canal"]]
    _cl = lambda x_, y_: (np.clip(((np.asarray(y_) + Hh / 2) / g["step"]).astype(int), 0, ny - 1), np.clip(((np.asarray(x_) + W / 2) / g["step"]).astype(int), 0, nx - 1))

    def _blur(a_, n_):
        k_ = np.ones(2 * n_ + 1) / (2 * n_ + 1); a_ = np.apply_along_axis(lambda r_: np.convolve(r_, k_, "same"), 1, a_)
        return np.apply_along_axis(lambda r_: np.convolve(r_, k_, "same"), 0, a_).astype(np.float32)
    _ct = np.zeros_like(built); np.add.at(_ct, _cl(_ex[:, 0], _ex[:, 1]), 1.0)
    built = np.maximum(built, np.clip(_blur(_ct, 1) * 1.6, 0, 1))
    for _p in _el["lanes"] + _el["village_roads"] + _el["canal"]:             # the lanes' band, so no crown stands on them
        _p = np.asarray(_p, float)
        for _a, _b in zip(_p[:-1], _p[1:]):
            _t = np.linspace(0, 1, max(2, int(np.hypot(*(_b - _a)) / 15)))[:, None]; _q = _a + (_b - _a) * _t
            for _dx in (-35, 0, 35):
                for _dy in (-35, 0, 35): road[_cl(_q[:, 0] + _dx, _q[:, 1] + _dy)] = 1.0
    for _n, _x, _y, _r in _el["cores"]:                         # coconut groves and gardens round each village
        _gy, _gx = np.ogrid[0:ny, 0:nx]; _rr = np.hypot(_gx * g["step"] - W / 2 - _x, _gy * g["step"] - Hh / 2 - _y) / _r
        palm = np.maximum(palm, np.where(built < .3, np.clip(1 - np.abs(_rr - 1.35) / .75, 0, 1) * .6, 0)).astype(np.float32)
    _cp = np.asarray(_el["canal"][0], float); _ym = np.arange(ny) * g["step"] - Hh / 2       # its easternmost point per row
    _cxl = np.full(ny, -1e9)
    for _a, _b in zip(_cp[:-1], _cp[1:]):
        _in = (_ym >= min(_a[1], _b[1]) - 20) & (_ym <= max(_a[1], _b[1]) + 20); _cxl[_in] = np.maximum(_cxl[_in], max(_a[0], _b[0]))
    _ok = _cxl > -1e8; _cxl = np.interp(_ym, _ym[_ok], _cxl[_ok]); _kk = np.ones(15) / 15
    _cxl = np.convolve(np.pad(_cxl, 7, "edge"), _kk, "valid")[:, None]; _xm = (np.arange(nx) * g["step"] - W / 2)[None, :]
    RED = np.clip((_cxl + 250 - _xm) / 900.0, 0, 1).astype(np.float32) * field   # 1 on the dry side, 0 past the canal
    _yx, _yy, _ya, _yb = _el["yard"]
    YARD = np.clip(1.6 - 1.2 * np.hypot((_xm - _yx) / _ya, (_ym[:, None] - _yy) / _yb), 0, 1).astype(np.float32)
    palm = palm * (YARD < .15)
    green = green * (1 - 0.85 * RED)
xs = np.linspace(-W / 2, W / 2, nx) * S
ys = np.linspace(-Hh / 2, Hh / 2, ny) * S
Z = (H0 - HMIN) * ZE * S


def height_at(x, y):
    gx = (np.asarray(x) / S + W / 2) / g["step"]; gy = (np.asarray(y) / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, nx - 1.001); gy = np.clip(gy, 0, ny - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy) + H0[y0 + 1, x0] * (1 - fx) * fy + H0[y0 + 1, x0 + 1] * fx * fy)
    return (h - HMIN) * ZE * S


def mask_at(m, x, y):
    gx = np.clip(((np.asarray(x) / S + W / 2) / g["step"]).astype(int), 0, m.shape[1] - 1)
    gy = np.clip(((np.asarray(y) / S + Hh / 2) / g["step"]).astype(int), 0, m.shape[0] - 1)
    return m[gy, gx]


def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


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


def maprange(N, a, b, c, e, src=None, L=None):
    n_ = N.new("ShaderNodeMapRange")
    n_.inputs["From Min"].default_value = a; n_.inputs["From Max"].default_value = b
    n_.inputs["To Min"].default_value = c; n_.inputs["To Max"].default_value = e
    if src is not None: L.new(src, n_.inputs["Value"])
    return n_


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection


def new_obj(name, me):
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob


# =============== camera (smooth v2) ===============
NF = P["frames"]
cam = bpy.data.cameras.new("cam"); cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 0.05; cam.clip_end = 100
camo = new_obj("ACV_cam", cam); scn.camera = camo
look_e = bpy.data.objects.new("ACV_look", None); col.objects.link(look_e)
focus = bpy.data.objects.new("ACV_focus", None); col.objects.link(focus)
tc_ = camo.constraints.new("TRACK_TO"); tc_.target = look_e; tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
cam.dof.use_dof = True; cam.dof.aperture_fstop = P["fstop"] * FMUL; cam.dof.focus_object = focus
CAMS = {}
FOC_ = None
if P.get("focus_ll"):   # a fixed focus point (S11a: between the forest and the town), else the look point
    fx_, fy_ = PL.model_xy(*P["focus_ll"]); FOC_ = (fx_, fy_, float(height_at(fx_, fy_)))
for f in range(1, NF + 1):
    pos, lk, lens, az_, tilt_ = PL.camera(PLATE, f, height_at); CAMS[f] = (np.array(pos), np.array(lk), lens)
    camo.location = Vector(pos); look_e.location = Vector(lk); focus.location = Vector(FOC_ or lk); cam.lens = lens
    if NF > 1:
        camo.keyframe_insert("location", frame=f); look_e.keyframe_insert("location", frame=f)
        focus.keyframe_insert("location", frame=f); cam.keyframe_insert("lens", frame=f)
for ob in (camo, look_e, focus, cam):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
scn.frame_start = 1; scn.frame_end = NF; scn.render.fps = 24; scn.frame_set(1)
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = 100
scn["acv_plate"] = PLATE; scn["acv_land"] = "v2"
bpy.context.view_layer.update()
log("camera keyed", NF, "frames")

# =============== where the frame meets the ground, and how fine the frame is there ===============
MR = 1400
FPM = np.zeros((MR, MR), bool)
_gx = (np.arange(MR) / (MR - 1) - 0.5) * W * S
_gy = (0.5 - np.arange(MR) / (MR - 1)) * Hh * S
CS = 250.0                                                     # coarse cells for the crown size (m)
ncx, ncy = int(W / CS) + 1, int(Hh / CS) + 1
ccx = (np.arange(ncx) + 0.5) * CS - W / 2; ccy = (np.arange(ncy) + 0.5) * CS - Hh / 2
CX, CY = np.meshgrid(ccx * S, ccy * S)
CZ = height_at(CX, CY)
MPX = np.full(CX.shape, np.inf)                                # finest metres per pixel each cell is ever seen at
_fps = []


def inside_quad(q, X, Y):
    ok = np.ones(X.shape, bool)
    for i in range(4):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]
        cr = (x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)
        ref = (x1 - x0) * (q[(i + 2) % 4][1] - y0) - (y1 - y0) * (q[(i + 2) % 4][0] - x0)
        ok &= cr * np.sign(ref) >= 0
    return ok


NEAR, FAR = 1e9, 0.0
# the frame is cut where it meets the ground at several heights, not only the lowest: from above the Dimbam ghat the
# near hills are 1 km up, so the lowest plane put the frame's near edge past them and they got no trees (K06a v2i)
ZPL = sorted(set([0.0] + [float(np.quantile(CZ, qq)) for qq in (0.5, 0.8, 0.95)] + [float(CZ.max())]))
for f in sorted(set(list(range(1, NF + 1, 12)) + [NF])):
    pos, lk, lens = CAMS[f]
    vis = np.zeros(CX.shape, bool)
    for zz in ZPL:
        if zz > pos[2] - 0.04:          # a plane at or above the camera (0.2 km margin)
            continue
        q = PL.footprint(PLATE, f, height_at, grow=1.12, z=zz); _fps.append(q)
        c0_ = np.clip(np.searchsorted(_gx, q[:, 0].min()) - 1, 0, MR - 1); c1_ = np.clip(np.searchsorted(_gx, q[:, 0].max()) + 1, 0, MR)
        r0_ = np.clip(np.searchsorted(-_gy, -q[:, 1].max()) - 1, 0, MR - 1); r1_ = np.clip(np.searchsorted(-_gy, -q[:, 1].min()) + 1, 0, MR)
        X, Y = np.meshgrid(_gx[c0_:c1_], _gy[r0_:r1_])
        FPM[r0_:r1_, c0_:c1_] |= inside_quad(q, X, Y)
        vis |= inside_quad(q, CX, CY)
    dist = np.sqrt((CX - pos[0]) ** 2 + (CY - pos[1]) ** 2 + (CZ - pos[2]) ** 2) / S     # metres
    mpx = dist * 36.0 / (lens * 1920.0)
    MPX = np.where(vis, np.minimum(MPX, mpx), MPX)
    qd = PL.footprint(PLATE, f, height_at, grow=1.0)
    for (x_, y_) in qd:
        dd = math.dist((x_, y_, float(height_at(x_, y_))), pos)
        NEAR = min(NEAR, dd); FAR = max(FAR, dd)
fp = np.concatenate(_fps)
REF_MPX = 9.0                                                  # CH01 rich crowns are right at ~9 m a pixel
KC = np.clip(np.where(np.isfinite(MPX), MPX, 99) / REF_MPX, 1.0, 8.0)
seen = np.isfinite(MPX)
K_MED = float(np.median(KC[seen])) if seen.any() else 1.0
log("footprint", round(FPM.mean() * 100, 1), "% of the model; crown scale k: min", round(float(KC[seen].min()), 2),
    "median", round(K_MED, 2), "max", round(float(KC[seen].max()), 2), "; near/far", round(NEAR / S / 1000, 1), round(FAR / S / 1000, 1), "km")


def in_fp(x, y):
    gx = np.clip(((np.asarray(x) / (W * S) + 0.5) * (MR - 1)).astype(int), 0, MR - 1)
    gy = np.clip(((0.5 - np.asarray(y) / (Hh * S)) * (MR - 1)).astype(int), 0, MR - 1)
    return FPM[gy, gx]


def k_at(x, y):
    gx = np.clip(((np.asarray(x) / S + W / 2) / CS).astype(int), 0, ncx - 1)
    gy = np.clip(((np.asarray(y) / S + Hh / 2) / CS).astype(int), 0, ncy - 1)
    return KC[gy, gx]


# =============== terrain ===============
idx = np.arange(nx * ny).reshape(ny, nx)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
BASE = -0.06
ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
top = np.stack([np.repeat(xs[None, :], ny, 0), np.repeat(ys[:, None], nx, 1), Z], -1).reshape(-1, 3)
bot = top[ring].copy(); bot[:, 2] = BASE
verts = np.concatenate([top, bot]).astype(np.float32)
nb = len(ring); b0 = nx * ny
skirt = np.stack([ring, np.roll(ring, -1), b0 + (np.arange(nb) + 1) % nb, b0 + np.arange(nb)], -1)[:, ::-1]
faces = np.concatenate([quads, skirt]).astype(np.int32)
me = bpy.data.meshes.new("terrain")
me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
me.update(calc_edges=True)
me.shade_smooth()
terrain = new_obj("ACV_terrain", me)


def soft(m):
    a_ = m.astype(np.float32); k = np.ones(3) / 3
    a_ = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, a_)
    return np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, a_)


pad = lambda a: np.concatenate([a.ravel(), np.zeros(nb)]).astype(np.float32)
ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", np.stack([pad(soft(water)), pad(soft(field)), pad(green), np.ones(nx * ny + nb, np.float32)], -1).ravel())
for an, arr in (("relief", relief), ("built", built), ("redsoil", RED), ("yard", YARD)):
    me.attributes.new(an, "FLOAT", "POINT").data.foreach_set("value", pad(arr))
log("terrain", nx, "x", ny)

# ---- ground material: CH01 rich (build_rich_day.py), plus irrigated plots, town ground, valley shading ----
m = bpy.data.materials.new("ACV_ground_v2"); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
for n_ in list(N): N.remove(n_)
out = N.new("ShaderNodeOutputMaterial"); B = N.new("ShaderNodeBsdfPrincipled"); L.new(B.outputs[0], out.inputs["Surface"])
tc = N.new("ShaderNodeTexCoord")
att = N.new("ShaderNodeAttribute"); att.attribute_name = "mask"
sep = N.new("ShaderNodeSeparateColor"); L.new(att.outputs["Color"], sep.inputs["Color"])
wat, fld, grn = sep.outputs[0], sep.outputs[1], sep.outputs[2]
a_rel = N.new("ShaderNodeAttribute"); a_rel.attribute_name = "relief"
a_blt = N.new("ShaderNodeAttribute"); a_blt.attribute_name = "built"
fn1 = N.new("ShaderNodeTexNoise"); fn1.inputs["Scale"].default_value = 260; fn1.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], fn1.inputs["Vector"])
floor = N.new("ShaderNodeValToRGB")
ramp_set(floor, [(0.30, lin("#091a11")), (0.50, lin("#102619")), (0.62, lin("#182d17")), (0.75, lin("#222b16"))])
L.new(fn1.outputs["Fac"], floor.inputs["Fac"])
# valleys darker, ridges a little lighter (reads from far away: ChatGPT msg 1)
vfac = maprange(N, -1.0, 1.0, 0.62, 1.22, a_rel.outputs["Fac"], L)
vcol = N.new("ShaderNodeCombineColor"); [L.new(vfac.outputs["Result"], vcol.inputs[i]) for i in range(3)]
floorv = mixc(N, mode="MULTIPLY"); floorv.inputs[0].default_value = 1.0
L.new(floor.outputs["Color"], floorv.inputs[6]); L.new(vcol.outputs[0], floorv.inputs[7])
# dry plots (CH01 rich)
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 70; vor.inputs["Randomness"].default_value = 0.85
L.new(tc.outputs["Object"], vor.inputs["Vector"])
vs = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], vs.inputs["Color"])
plots = N.new("ShaderNodeValToRGB")
ramp_set(plots, [(0.00, lin("#46592a")), (0.18, lin("#56602e")), (0.36, lin("#6a6438")), (0.52, lin("#584a32")),
                 (0.68, lin("#4d5f2b")), (0.84, lin("#6e6644"))], "CONSTANT")
L.new(vs.outputs[0], plots.inputs["Fac"])
# growing crops (ragi, maize, beans, cotton) in part of the plots: a second random value per plot picks them
crop = N.new("ShaderNodeValToRGB")
ramp_set(crop, [(0.00, lin("#3e5b27")), (0.25, lin("#4a6a2c")), (0.50, lin("#577534")), (0.75, lin("#66803a"))], "CONSTANT")
L.new(vs.outputs[2], crop.inputs["Fac"])
cpick = N.new("ShaderNodeMath"); cpick.operation = "LESS_THAN"; cpick.inputs[1].default_value = SEASON_GREEN
L.new(vs.outputs[1], cpick.inputs[0])
plots2 = mixc(N); L.new(plots.outputs["Color"], plots2.inputs[6]); L.new(crop.outputs["Color"], plots2.inputs[7]); L.new(cpick.outputs[0], plots2.inputs[0])
edge = N.new("ShaderNodeTexVoronoi"); edge.feature = "DISTANCE_TO_EDGE"; edge.inputs["Scale"].default_value = 70
edge.inputs["Randomness"].default_value = 0.85; L.new(tc.outputs["Object"], edge.inputs["Vector"])
bmr = maprange(N, 0.0, 0.03, 1.0, 0.0, edge.outputs["Distance"], L)
bund = mixc(N, b=lin("#26301a")); L.new(plots2.outputs[2], bund.inputs[6]); L.new(bmr.outputs["Result"], bund.inputs[0])
# irrigated plots (east stage: paddy, young paddy, cane, banana, a little fallow and ploughed), smaller cells
vg = N.new("ShaderNodeTexVoronoi"); vg.inputs["Scale"].default_value = 115; vg.inputs["Randomness"].default_value = 0.9
L.new(tc.outputs["Object"], vg.inputs["Vector"])
vgs = N.new("ShaderNodeSeparateColor"); L.new(vg.outputs["Color"], vgs.inputs["Color"])
gplots = N.new("ShaderNodeValToRGB")
ramp_set(gplots, [(0.00, lin("#3f5a26")), (0.20, lin("#4c6a2c")), (0.38, lin("#5f7a34")), (0.52, lin("#2f4a22")),
                  (0.66, lin("#5c7f35")), (0.80, lin("#6e6644")), (0.92, lin("#584a32"))], "CONSTANT")
L.new(vgs.outputs[0], gplots.inputs["Fac"])
gedge = N.new("ShaderNodeTexVoronoi"); gedge.feature = "DISTANCE_TO_EDGE"; gedge.inputs["Scale"].default_value = 115
gedge.inputs["Randomness"].default_value = 0.9; L.new(tc.outputs["Object"], gedge.inputs["Vector"])
gbm = maprange(N, 0.0, 0.035, 1.0, 0.0, gedge.outputs["Distance"], L)
gbund = mixc(N, b=lin("#22301a")); L.new(gplots.outputs["Color"], gbund.inputs[6]); L.new(gbm.outputs["Result"], gbund.inputs[0])
# crop blocks (~500 m): plots in one canal command are sown together, so from 10-30 km the plains read as a patchwork of
# bright young paddy, dark cane and banana, ripening, and ploughed blocks (satellite, Gobichettipalayam - Erode)
vb_ = N.new("ShaderNodeTexVoronoi"); vb_.inputs["Scale"].default_value = 10; vb_.inputs["Randomness"].default_value = 1.0
L.new(tc.outputs["Object"], vb_.inputs["Vector"])
vbs_ = N.new("ShaderNodeSeparateColor"); L.new(vb_.outputs["Color"], vbs_.inputs["Color"])
blk_ = N.new("ShaderNodeValToRGB")
ramp_set(blk_, [(0.00, lin("#3f7a2c")), (0.18, lin("#2e5428")), (0.34, lin("#4f7a36")), (0.50, lin("#3a6a2a")),
                (0.66, lin("#2a4a24")), (0.78, lin("#5e5a43")), (0.90, lin("#4a8233"))], "CONSTANT")   # samba paddy, Nov: green, not lime
L.new(vbs_.outputs[0], blk_.inputs["Fac"])
gblk_ = mixc(N); gblk_.inputs[0].default_value = 0.55; L.new(gbund.outputs[2], gblk_.inputs[6]); L.new(blk_.outputs["Color"], gblk_.inputs[7])
gsoft = maprange(N, 0.15, 0.6, 0.0, 1.0, grn, L)
fplots = mixc(N); L.new(bund.outputs[2], fplots.inputs[6]); L.new(gblk_.outputs[2], fplots.inputs[7]); L.new(gsoft.outputs["Result"], fplots.inputs[0])
pv = N.new("ShaderNodeTexNoise"); pv.inputs["Scale"].default_value = 40; L.new(tc.outputs["Object"], pv.inputs["Vector"])
pvm = mixc(N, b=(0.78, 0.80, 0.72), mode="MULTIPLY"); L.new(fplots.outputs[2], pvm.inputs[6]); L.new(pv.outputs["Fac"], pvm.inputs[0])
if RED.any():   # bare red-brown plots between the crops (satellite, Muzhiyanur); a dull brick, not orange, under the warm sun
    a_red = N.new("ShaderNodeAttribute"); a_red.attribute_name = "redsoil"
    rdr_ = N.new("ShaderNodeValToRGB"); ramp_set(rdr_, [(0.0, lin("#54442d")), (0.3, lin("#5e4c31")), (0.55, lin("#4b3d29")), (0.8, lin("#65553a"))], "CONSTANT")
    L.new(vs.outputs[0], rdr_.inputs["Fac"])
    rpk_ = N.new("ShaderNodeMath"); rpk_.operation = "GREATER_THAN"; rpk_.inputs[1].default_value = float(os.environ.get("VEER_RED", "0.55")); L.new(vs.outputs[1], rpk_.inputs[0])
    rfc_ = N.new("ShaderNodeMath"); rfc_.operation = "MULTIPLY"; L.new(rpk_.outputs[0], rfc_.inputs[0]); L.new(a_red.outputs["Fac"], rfc_.inputs[1])
    rmx_ = mixc(N); L.new(pvm.outputs[2], rmx_.inputs[6]); L.new(rdr_.outputs["Color"], rmx_.inputs[7]); L.new(rfc_.outputs[0], rmx_.inputs[0])
    cfc_ = N.new("ShaderNodeMath"); cfc_.operation = "MULTIPLY"; cfc_.inputs[1].default_value = 0.42; L.new(a_red.outputs["Fac"], cfc_.inputs[0])
    clm_ = mixc(N, b=lin("#4c482c")); L.new(rmx_.outputs[2], clm_.inputs[6]); L.new(cfc_.outputs[0], clm_.inputs[0]); pvm = clm_   # calmer: at full contrast the graded plots read as camouflage
if YARD.any():   # the open ground at Singampettai: packed earth and dry grass
    a_yd = N.new("ShaderNodeAttribute"); a_yd.attribute_name = "yard"
    ymx_ = mixc(N, b=lin("#7c7050")); L.new(pvm.outputs[2], ymx_.inputs[6]); L.new(a_yd.outputs["Fac"], ymx_.inputs[0]); pvm = ymx_
fsoft = maprange(N, 0.25, 0.75, 0.0, 1.0, fld, L)
land = mixc(N); L.new(floorv.outputs[2], land.inputs[6]); L.new(pvm.outputs[2], land.inputs[7]); L.new(fsoft.outputs["Result"], land.inputs[0])
# town ground (packed earth, yards) where it is built up
tn_ = N.new("ShaderNodeTexNoise"); tn_.inputs["Scale"].default_value = 900; tn_.inputs["Detail"].default_value = 4
L.new(tc.outputs["Object"], tn_.inputs["Vector"])
# darker and mixed (packed earth, shaded lanes, yards, garden green), so the roofs read on it: ChatGPT msg 2,
# "never one brown or beige town texture" (the v2 test's pink town ground swallowed the roofs, 2026-12-19)
tgr = N.new("ShaderNodeValToRGB")
ramp_set(tgr, [(0.30, lin("#3c372d")), (0.45, lin("#4d473a")), (0.60, lin("#5b5243")), (0.72, lin("#3d4a2c")), (0.85, lin("#4f5a35"))])
L.new(tn_.outputs["Fac"], tgr.inputs["Fac"])
bsoft = maprange(N, 0.05, 0.6, 0.0, 0.85, a_blt.outputs["Fac"], L)
# roof mosaic in the dense town cores: 8 m cells of terracotta, concrete, cream, grey and shaded gaps, so a town reads as
# a patch of roofs from 10-70 km (ChatGPT msg 2, tier 3) and as roofs and lanes up close; yards and trees at the edges
rm_ = N.new("ShaderNodeTexVoronoi"); rm_.inputs["Scale"].default_value = 625; rm_.inputs["Randomness"].default_value = 1.0
L.new(tc.outputs["Object"], rm_.inputs["Vector"])
rms_ = N.new("ShaderNodeSeparateColor"); L.new(rm_.outputs["Color"], rms_.inputs["Color"])
rmc_ = N.new("ShaderNodeValToRGB")
# khaki, sand and grey concrete with dark gaps, no red: the town floor is what a town averages to from far away, and
# any red in it (tiles) under a warm sun mixed with blue skylight came out salmon-pink next to the green fields (K06 v2e
# and v2f, K08 v2f, 2026-12-19). The red tiles live on the house roofs only, which read as roofs up close.
ramp_set(rmc_, [(0.00, lin("#62564a")), (0.14, lin("#7a705c")), (0.32, lin("#91856c")), (0.46, lin("#625e52")),
                (0.60, lin("#6b5840")), (0.70, lin("#2e2c25"))], "CONSTANT")   # darker, ochre: a pale floor read as a pink blob (K08 v2h)
L.new(rms_.outputs[0], rmc_.inputs["Fac"])
core_ = maprange(N, 0.35, 0.75, 0.0, 0.9, a_blt.outputs["Fac"], L)
tg2_ = mixc(N); L.new(tgr.outputs["Color"], tg2_.inputs[6]); L.new(rmc_.outputs["Color"], tg2_.inputs[7]); L.new(core_.outputs["Result"], tg2_.inputs[0])
tgo_ = tg2_.outputs[2]
if NIGHT:   # at night a town reads through its lights: a pale town floor under the blue key, with warm spill on it, made
            # lilac patches round every village (K02 v2g, 2026-12-19)
    tgd_ = N.new("ShaderNodeMix"); tgd_.data_type = "RGBA"; tgd_.blend_type = "MULTIPLY"; tgd_.inputs[0].default_value = 1.0
    tgd_.inputs[7].default_value = (0.3, 0.3, 0.3, 1.0) if K_MED / 1.34 < 1.8 else (0.15, 0.15, 0.15, 1.0)
    L.new(tgo_, tgd_.inputs[6]); tgo_ = tgd_.outputs[2]
elif LOOK == "golden":   # under a 3,500 K sun a khaki floor read salmon-pink round the roofs (Sathyamangalam, K06a v2n):
                         # a darker, calmer floor, so the town reads as roofs and trees, not one peach patch
    tgh_ = N.new("ShaderNodeHueSaturation"); tgh_.inputs["Saturation"].default_value = 0.65; tgh_.inputs["Value"].default_value = 0.80
    L.new(tgo_, tgh_.inputs["Color"]); tgo_ = tgh_.outputs["Color"]
town = mixc(N); L.new(land.outputs[2], town.inputs[6]); L.new(tgo_, town.inputs[7]); L.new(bsoft.outputs["Result"], town.inputs[0])
geo = N.new("ShaderNodeNewGeometry"); sxyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sxyz.inputs[0])
slp = maprange(N, 0.72, 0.86, 0.55, 0.0, sxyz.outputs["Z"], L)
rock = mixc(N, b=lin("#3a3630")); L.new(town.outputs[2], rock.inputs[6]); L.new(slp.outputs["Result"], rock.inputs[0])
wsoft = maprange(N, 0.35, 0.65, 0.0, 1.0, wat, L)
wdeep = maprange(N, 0.6, 1.0, 0.0, 1.0, wat, L)
# the banks take the dark of the tree line, the middle the lighter sky (user, 2026-12-19, S14 K08 v2n: "The shore should be
# a bit darker rather than bright... as the shadows of the trees fall on the shore, make the inner river a bit lighter").
# Before: a light teal "shallow" edge (#24504f) round a dark middle (#0f2f3a), half glossy, read as a pale halo round
# every river. VEER_SHORE / VEER_RIVER_MID / VEER_BANK_SHADE override for a test.
SHORE_C = os.environ.get("VEER_SHORE", "#0b2126"); MID_C = os.environ.get("VEER_RIVER_MID", "#14394e")   # between #173e54 (flat, bright) and #123449 (too close to before), K08 v2r-v2t
wcol = mixc(N, a=lin(SHORE_C), b=lin(MID_C)); L.new(wdeep.outputs["Result"], wcol.inputs[0])
# sandbanks and rock shelves in the river margins (the Kaveri in November: bars, sand and granite; GPT_06), never in
# the deep middle; water stays the colour of the palette
sbn_ = N.new("ShaderNodeTexNoise"); sbn_.inputs["Scale"].default_value = 45; sbn_.inputs["Detail"].default_value = 4
L.new(tc.outputs["Object"], sbn_.inputs["Vector"])
# no sand or soil in the rivers at all (user, 2026-12-19: "You don't have to show these dotted mud/soil in river, just
# showing the river is fine"): the bars read as pale dots on the water. VEER_RIVER_SAND=1 brings them back for a test.
RIVER_SAND = float(os.environ.get("VEER_RIVER_SAND", "0"))
sbm_ = maprange(N, 0.60, 0.65, 0.0, (1.0 if EAST_ else 0.4) * RIVER_SAND, sbn_.outputs["Fac"], L)
# a band along the banks only: water mask 0.15-0.35 rising, 0.60-0.85 falling. The first version (0.60-0.85 alone) was 1 on
# all dry land, so sand blobs lay all over the fields and towns (the pale peach patches, K06b and K08 v2m, 2026-12-19)
marg_lo = maprange(N, 0.15, 0.35, 0.0, 1.0, wat, L)
marg_ = maprange(N, 0.60, 0.85, 1.0, 0.0, wat, L)
margb_ = N.new("ShaderNodeMath"); margb_.operation = "MULTIPLY"; margb_.use_clamp = True
L.new(marg_lo.outputs["Result"], margb_.inputs[0]); L.new(marg_.outputs["Result"], margb_.inputs[1])
sand_ = N.new("ShaderNodeMath"); sand_.operation = "MULTIPLY"; sand_.use_clamp = True
L.new(sbm_.outputs["Result"], sand_.inputs[0]); L.new(margb_.outputs[0], sand_.inputs[1])
nsd_ = N.new("ShaderNodeMath"); nsd_.operation = "SUBTRACT"; nsd_.use_clamp = True; nsd_.inputs[0].default_value = 1.0
L.new(sand_.outputs[0], nsd_.inputs[1])
wsf_n = N.new("ShaderNodeMath"); wsf_n.operation = "MULTIPLY"; L.new(wsoft.outputs["Result"], wsf_n.inputs[0]); L.new(nsd_.outputs[0], wsf_n.inputs[1])
wsf_ = wsf_n.outputs[0]
rkn_ = N.new("ShaderNodeTexNoise"); rkn_.inputs["Scale"].default_value = 160; rkn_.inputs["Detail"].default_value = 3
L.new(tc.outputs["Object"], rkn_.inputs["Vector"])
sdc_ = N.new("ShaderNodeValToRGB"); ramp_set(sdc_, [(0.40, lin("#a39066")), (0.60, lin("#8b7b58")), (0.68, lin("#5a554b"))])
L.new(rkn_.outputs["Fac"], sdc_.inputs["Fac"])
sdm_ = mixc(N); L.new(rock.outputs[2], sdm_.inputs[6]); L.new(sdc_.outputs["Color"], sdm_.inputs[7]); L.new(sand_.outputs[0], sdm_.inputs[0])
# shaded, damp banks: the land darkens toward the waterline (tree shade on the shore), so a river's edge is a dark line
BANK = float(os.environ.get("VEER_BANK_SHADE", "0.6"))
bk_ = maprange(N, 0.10, 0.45, 1.0, BANK, wat, L)
bkm_ = N.new("ShaderNodeMix"); bkm_.data_type = "RGBA"; bkm_.blend_type = "MULTIPLY"; bkm_.inputs[0].default_value = 1.0
L.new(sdm_.outputs[2], bkm_.inputs[6]); L.new(bk_.outputs["Result"], bkm_.inputs[7])
colr = mixc(N); L.new(bkm_.outputs[2], colr.inputs[6]); L.new(wcol.outputs[2], colr.inputs[7]); L.new(wsf_, colr.inputs[0])
L.new(colr.outputs[2], B.inputs["Base Color"])
rough = maprange(N, 0.55, 1.0, 0.9, 0.06, wsf_, L); L.new(rough.outputs["Result"], B.inputs["Roughness"])   # the half-wet edge stays matte (0.0-1.0 made a glossy sheen band)
spec = maprange(N, 0.0, 1.0, 0.35, 0.22, wsf_, L); L.new(spec.outputs["Result"], B.inputs["Specular IOR Level"])
gn = N.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 700; gn.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], gn.inputs["Vector"])
rip = N.new("ShaderNodeTexWave"); rip.inputs["Scale"].default_value = 900; rip.inputs["Distortion"].default_value = 6
rip.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], rip.inputs["Vector"])
hmix = N.new("ShaderNodeMix"); hmix.data_type = "FLOAT"
L.new(wsf_, hmix.inputs[0]); L.new(gn.outputs["Fac"], hmix.inputs[2]); L.new(rip.outputs["Fac"], hmix.inputs[3])
bstr = maprange(N, 0.0, 1.0, 0.25, 0.04, wsf_, L)
bump = N.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.0006
L.new(hmix.outputs[0], bump.inputs["Height"]); L.new(bstr.outputs["Result"], bump.inputs["Strength"])
L.new(bump.outputs["Normal"], B.inputs["Normal"])
# AOV "valley" for the valley mist (compositor)
val_ = maprange(N, -0.9, -0.15, 1.0, 0.0, a_rel.outputs["Fac"], L)
val2 = N.new("ShaderNodeMath"); val2.operation = "MULTIPLY"; L.new(val_.outputs["Result"], val2.inputs[0])
wmin = maprange(N, 0.0, 1.0, 1.0, 0.0, wsoft.outputs["Result"], L); L.new(wmin.outputs["Result"], val2.inputs[1])
aov = N.new("ShaderNodeOutputAOV"); aov.aov_name = "valley"; L.new(val2.outputs[0], aov.inputs["Value"])
terrain.data.materials.append(m)


# =============== trees: CH01 rich crowns, sized to the camera ===============
def crown(parts, name, squash=0.9, sub=2, jitter=0.12):
    bm = bmesh.new()
    for cx, cy, cz, r in parts:
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        for v in tmp.verts:
            k = random.uniform(1 - jitter, 1 + jitter)
            v.co = Vector((cx + v.co.x * k, cy + v.co.y * k, cz + v.co.z * squash * k))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= zmin + 0.10
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    for p_ in me_.polygons: p_.use_smooth = True
    return me_


def lumps(n, spread, r0, r1, z0, z1):
    return [(random.uniform(-spread, spread), random.uniform(-spread, spread), random.uniform(z0, z1), random.uniform(r0, r1))
            for _ in range(n)]


def foliage_material(name, stops, patch=(0.62, 1.18), sheen="#9fb050"):
    mt = bpy.data.materials.new(name); mt.use_nodes = True
    tn = mt.node_tree; TN = tn.nodes; TL = tn.links; TB = TN["Principled BSDF"]
    oi = TN.new("ShaderNodeObjectInfo")
    tone = TN.new("ShaderNodeValToRGB"); ramp_set(tone, stops); TL.new(oi.outputs["Random"], tone.inputs["Fac"])
    pn = TN.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 3.0; pn.inputs["Detail"].default_value = 3
    TL.new(oi.outputs["Location"], pn.inputs["Vector"])
    pr = maprange(TN, 0.35, 0.65, patch[0], patch[1], pn.outputs["Fac"], TL)
    # valleys darker and deeper green, ridges lighter and drier (the tree's own ground, from the instancer)
    ar = TN.new("ShaderNodeAttribute"); ar.attribute_type = "INSTANCER"; ar.attribute_name = "relief"
    rv = maprange(TN, -1.0, 1.0, 0.70, 1.16, ar.outputs["Fac"], TL)
    vv = TN.new("ShaderNodeMath"); vv.operation = "MULTIPLY"; TL.new(pr.outputs["Result"], vv.inputs[0]); TL.new(rv.outputs["Result"], vv.inputs[1])
    hsv = TN.new("ShaderNodeHueSaturation"); TL.new(tone.outputs["Color"], hsv.inputs["Color"])
    TL.new(vv.outputs[0], hsv.inputs["Value"]); hsv.inputs["Saturation"].default_value = 1.3
    hue = maprange(TN, 0.0, 1.0, 0.485, 0.515, pn.outputs["Fac"], TL); TL.new(hue.outputs["Result"], hsv.inputs["Hue"])
    tco = TN.new("ShaderNodeTexCoord")
    lv_ = TN.new("ShaderNodeTexVoronoi"); lv_.inputs["Scale"].default_value = 3.2; TL.new(tco.outputs["Object"], lv_.inputs["Vector"])
    lvm = maprange(TN, 0.0, 0.6, 1.0, 0.68, lv_.outputs["Distance"], TL)
    cav = TN.new("ShaderNodeMix"); cav.data_type = "RGBA"; cav.blend_type = "MULTIPLY"; cav.inputs[0].default_value = 1.0
    TL.new(hsv.outputs["Color"], cav.inputs[6])
    cc = TN.new("ShaderNodeCombineColor"); [TL.new(lvm.outputs["Result"], cc.inputs[i]) for i in range(3)]
    TL.new(cc.outputs[0], cav.inputs[7]); TL.new(cav.outputs[2], TB.inputs["Base Color"])
    lb = TN.new("ShaderNodeBump"); lb.inputs["Strength"].default_value = 0.6; lb.inputs["Distance"].default_value = 0.002
    TL.new(lv_.outputs["Distance"], lb.inputs["Height"]); TL.new(lb.outputs["Normal"], TB.inputs["Normal"])
    TB.inputs["Roughness"].default_value = 0.8; TB.inputs["Specular IOR Level"].default_value = 0.25
    TB.inputs["Sheen Weight"].default_value = 0.25; TB.inputs["Sheen Tint"].default_value = (*lin(sheen), 1)
    aov_t = TN.new("ShaderNodeOutputAOV"); aov_t.aov_name = "valley"
    tv = maprange(TN, -0.9, -0.15, 1.0, 0.0, ar.outputs["Fac"], TL); TL.new(tv.outputs["Result"], aov_t.inputs["Value"])
    return mt


m_tree = foliage_material("ACV_tree_rich", [(0.00, lin("#10361c")), (0.22, lin("#18491f")), (0.44, lin("#235c22")),
                                            (0.64, lin("#336f28")), (0.82, lin("#4a7e2b")), (0.94, lin("#5a7a2e")), (1.00, lin("#64712f"))])
m_palm = foliage_material("ACV_palm", [(0.0, lin("#3f5a26")), (0.4, lin("#55752e")), (0.75, lin("#6b8a3a")), (1.0, lin("#7a8a3e"))],
                          patch=(0.85, 1.12), sheen="#b8c060")


def scatter_mod(ob, coll, pick=True):
    ng = bpy.data.node_groups.new("ACV_scatter_" + ob.name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    GN = ng.nodes; GL = ng.links
    gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
    m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
    ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = pick; ci.inputs["Reset Children"].default_value = True
    na_s = GN.new("GeometryNodeInputNamedAttribute"); na_s.data_type = "FLOAT_VECTOR" if not pick else "FLOAT"; na_s.inputs["Name"].default_value = "scale"
    na_r = GN.new("GeometryNodeInputNamedAttribute"); na_r.data_type = "FLOAT"; na_r.inputs["Name"].default_value = "rot"
    cxyz = GN.new("ShaderNodeCombineXYZ")
    GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"])
    GL.new(ci.outputs[0], iop.inputs["Instance"])
    if pick:
        iop.inputs["Pick Instance"].default_value = True
        na_k = GN.new("GeometryNodeInputNamedAttribute"); na_k.data_type = "INT"; na_k.inputs["Name"].default_value = "kind"
        GL.new(na_k.outputs["Attribute"], iop.inputs["Instance Index"])
    GL.new(na_r.outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
    GL.new(na_s.outputs["Attribute"], iop.inputs["Scale"])
    GL.new(iop.outputs["Instances"], go.inputs[0])
    mod = ob.modifiers.new("scatter", "NODES"); mod.node_group = ng


def point_obj(name, x, y, z, attrs):
    pm = bpy.data.meshes.new(name + "_pts"); pm.vertices.add(len(x))
    pm.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
    for an, at, val in attrs:
        dom = pm.attributes.new(an, at, "POINT").data
        if at == "FLOAT_VECTOR":
            dom.foreach_set("vector", np.asarray(val, np.float32).ravel())
        else:
            dom.foreach_set("value", val)
    return new_obj(name, pm)


tcol = bpy.data.collections.new("ACV_tree_protos_rich"); scn.collection.children.link(tcol)
protos = {  # names sort alphabetically = instance index
    "r0_broad": crown([(0, 0, 0.55, 0.6)] + lumps(6, 0.5, 0.3, 0.45, 0.35, 0.75), "r0"),
    "r1_round": crown([(0, 0, 0.6, 0.7)] + lumps(5, 0.35, 0.28, 0.4, 0.5, 0.9), "r1"),
    "r2_flat": crown([(0, 0, 0.45, 0.62)] + lumps(7, 0.6, 0.28, 0.42, 0.3, 0.55), "r2", squash=0.6),
    "r3_tall": crown([(0, 0, 0.9, 0.5), (0, 0, 1.35, 0.35)] + lumps(4, 0.3, 0.22, 0.32, 0.7, 1.4), "r3", squash=1.2),
    "r4_clump": crown(lumps(9, 0.75, 0.3, 0.48, 0.3, 0.7), "r4"),
    "r5_shrub": crown([(0, 0, 0.3, 0.65)] + lumps(4, 0.5, 0.25, 0.4, 0.2, 0.4), "r5", squash=0.55, sub=1),
}
for nm, me_p in protos.items():
    me_p.materials.append(m_tree); o = bpy.data.objects.new(nm, me_p); tcol.objects.link(o)
bpy.context.view_layer.layer_collection.children["ACV_tree_protos_rich"].exclude = True

cg = rng.random((80, 100))


def clump_at(x, y):
    gx = (np.asarray(x) / (W * S) + 0.5) * (cg.shape[1] - 1); gy = (np.asarray(y) / (Hh * S) + 0.5) * (cg.shape[0] - 1)
    x0 = np.clip(np.floor(gx).astype(int), 0, cg.shape[1] - 2); y0 = np.clip(np.floor(gy).astype(int), 0, cg.shape[0] - 2)
    fx = gx - x0; fy = gy - y0
    return cg[y0, x0] * (1 - fx) * (1 - fy) + cg[y0, x0 + 1] * fx * (1 - fy) + cg[y0 + 1, x0] * (1 - fx) * fy + cg[y0 + 1, x0 + 1] * fx * fy


_GR = np.random.default_rng(23).random((int(W * S / (380 * S)) + 3, int(Hh * S / (380 * S)) + 3)).T


def grove_at(x, y):
    """smooth value noise with ~380 m cells (coconut groves come in plantation blocks)."""
    gx = (np.asarray(x) / S + W / 2) / 380.0; gy = (np.asarray(y) / S + Hh / 2) / 380.0
    x0 = np.clip(np.floor(gx).astype(int), 0, _GR.shape[1] - 2); y0 = np.clip(np.floor(gy).astype(int), 0, _GR.shape[0] - 2)
    fx = gx - x0; fy = gy - y0; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    return _GR[y0, x0] * (1 - fx) * (1 - fy) + _GR[y0, x0 + 1] * fx * (1 - fy) + _GR[y0 + 1, x0] * (1 - fx) * fy + _GR[y0 + 1, x0 + 1] * fx * fy


def candidates(per_km2, cellmask=None, try_max=None):
    """random points over the seen cells, per_km2 at k = 1 and 1/k^2 as the crowns grow (closed cover kept)."""
    sel = seen if cellmask is None else (seen & cellmask)
    lam = per_km2 * (CS / 1000.0) ** 2 / KC[sel] ** 2
    tot = lam.sum()
    if try_max and tot > try_max:
        lam *= try_max / tot; log("  thinned to the try budget x", round(try_max / tot, 3))
    n_c = rng.poisson(lam)
    cx_ = np.repeat(CX[sel], n_c); cy_ = np.repeat(CY[sel], n_c)
    x = cx_ + rng.uniform(-0.5, 0.5, len(cx_)) * CS * S; y = cy_ + rng.uniform(-0.5, 0.5, len(cy_)) * CS * S
    keep = in_fp(x, y)
    return x[keep], y[keep]


# ---- road verges: the clay stage's road mask is a 175-210 m band (binary, 35 m cells), which cut a dark trench
# through the canopy along every road. Trees now stop at the real verge: centre >= half width x RK + 7.5 m x k.
from mathutils.kdtree import KDTree
RK0 = max(1.0, K_MED * 0.8)


def _road_samples():
    P_, HW_ = [], []
    def add(plist, hw):
        for pts in plist:
            pts = np.asarray(pts, float)
            if len(pts) < 2:
                continue
            seg = np.diff(pts, axis=0); Lg = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0.0], np.cumsum(Lg)])
            s_ = np.arange(0.0, cum[-1] + 1e-6, 4.0)
            i_ = np.clip(np.searchsorted(cum, s_, side="right") - 1, 0, len(Lg) - 1)
            P_.append(pts[i_] + seg[i_] * ((s_ - cum[i_]) / np.maximum(Lg[i_], 1e-9))[:, None]); HW_.append(np.full(len(s_), hw))
    main = ("trunk", "primary", "secondary", "tertiary")
    add([r["pts"] for r in vec["roads"] if r["cls"] in ("trunk", "primary")], 4.0)
    add([r["pts"] for r in vec["roads"] if r["cls"] == "secondary"], 3.4)
    add([r["pts"] for r in vec["roads"] if r["cls"] == "tertiary"], 2.8)
    add([r["pts"] for r in vec["roads"] if r["cls"] not in main], 2.2)
    add(lines["lanes"], 1.8); add(lines["village_roads"], 1.9)
    if K08B_LANES: add(K08B_LANES, 2.6); add(_el["canal"], 9.0)
    return np.concatenate(P_), np.concatenate(HW_)


RP, RHW = _road_samples()
_seen_m = np.stack([CX[seen], CY[seen]], -1) / S
_lo = _seen_m.min(0) - 600; _hi = _seen_m.max(0) + 600
_k = (RP[:, 0] > _lo[0]) & (RP[:, 0] < _hi[0]) & (RP[:, 1] > _lo[1]) & (RP[:, 1] < _hi[1])
RP, RHW = RP[_k], RHW[_k]
KD = KDTree(len(RP))
for i_, (x_, y_) in enumerate(RP):
    KD.insert((float(x_), float(y_), 0.0), i_)
KD.balance()
log("road verges: kd-tree of", len(RP), "road points")


def on_road(x, y, k, extra=7.5):
    """1 where a tree centre would stand on a road or its verge (checked only inside the old road band)."""
    out = np.zeros(len(x), np.float32)
    idx = np.nonzero(mask_at(road, x, y) > 0)[0]
    xm = np.asarray(x)[idx] / S; ym = np.asarray(y)[idx] / S; kk = np.asarray(k)[idx]
    for j_, a_, b_, kv_ in zip(idx, xm, ym, kk):
        co_, ri_, d_ = KD.find((float(a_), float(b_), 0.0))
        if ri_ is not None and d_ < RHW[ri_] * RK0 + extra * kv_:
            out[j_] = 1.0
    return out


TRY_MAX = float(os.environ.get("VEER_TRY_MAX", "14e6"))
tx, ty = candidates(11538.0, try_max=TRY_MAX)                  # CH01 rich: 6 M tries on 520 km2
wv = mask_at(water, tx, ty); fv = mask_at(field, tx, ty); sv = mask_at(slope, tx, ty)
rv_ = on_road(tx, ty, k_at(tx, ty)); bv = mask_at(built, tx, ty); pv_ = mask_at(palm, tx, ty)
log("  tree candidates on roads / verges", int(rv_.sum()), "of", len(tx))
forest = (1 - wv) * (1 - fv) * (1 - rv_) * (1 - bv)
prob = forest * (0.80 + 0.20 * clump_at(tx, ty)) * np.where(sv > 34, 0.45, 1.0)
FT_ = (0.030, 0.035) if EAST_ else (0.045, 0.10)                                          # east: open irrigated fields
prob += (1 - wv) * fv * (1 - bv) * (1 - rv_) * (FT_[0] + FT_[1] * np.clip(pv_ * 2, 0, 1))  # field trees, groves by villages
town_tree = (1 - wv) * (1 - rv_) * np.clip(bv * 1.6, 0, 1) * 0.28                              # yard and temple trees in towns (0.10 -> 0.16 -> 0.22 -> 0.28)
if EAST_:   # grove cores near villages, canals and rivers: closed blocks of broadleaf trees among the palms
    prob += (1 - wv) * fv * (1 - bv) * (1 - rv_) * np.clip((grove_at(tx, ty) - 0.48) * 4, 0, 1) * np.clip(pv_ * 2, 0, 1) * 0.80
prob += town_tree
if YARD.any(): prob = prob * (mask_at(YARD, tx, ty) < .15)
keep = rng.random(len(tx)) < prob
tx, ty = tx[keep], ty[keep]; n = len(tx)
kt = k_at(tx, ty)
kind = rng.choice(6, n, p=[0.22, 0.22, 0.14, 0.10, 0.20, 0.12])
rad_m = np.select([kind == 0, kind == 1, kind == 2, kind == 3, kind == 4, kind == 5],
                  [rng.uniform(7, 13, n), rng.uniform(6, 11, n), rng.uniform(8, 14, n), rng.uniform(5, 9, n),
                   rng.uniform(9, 16, n), rng.uniform(4, 7, n)]) * kt
emergent = rng.random(n) < 0.03; rad_m[emergent] *= 1.45
rad_m *= np.where(mask_at(built, tx, ty) > 0.25, 0.55, 1.0)       # town trees are smaller
trees_ob = point_obj("ACV_trees", tx, ty, height_at(tx, ty), [
    ("kind", "INT", kind.astype(np.int32)), ("scale", "FLOAT", (rad_m * S).astype(np.float32)),
    ("rot", "FLOAT", rng.uniform(0, 6.283, n).astype(np.float32)), ("relief", "FLOAT", mask_at(relief, tx, ty).astype(np.float32))])
scatter_mod(trees_ob, tcol)
log("trees", n)


# ---- coconut palms ----
def palm_mesh():
    bm = bmesh.new()
    for i in range(9):
        a = i / 9 * 2 * math.pi + random.uniform(-0.15, 0.15)
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=1.0)
        droop = math.radians(random.uniform(18, 32))
        for v in tmp.verts:
            x, y, z = v.co.x * 0.50, v.co.y * 0.12, v.co.z * 0.06
            x += 0.48; z -= math.sin(droop) * (x - 0.1) * 0.6
            v.co = Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z + 0.95))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=0.16)
    for v in tmp.verts: v.co.z += 0.95
    me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    me_ = bpy.data.meshes.new("palm"); bm.to_mesh(me_); bm.free()
    for p_ in me_.polygons: p_.use_smooth = True
    return me_


pcol = bpy.data.collections.new("ACV_palm_protos"); scn.collection.children.link(pcol)
pm_ = palm_mesh(); pm_.materials.append(m_palm); po = bpy.data.objects.new("p0_palm", pm_); pcol.objects.link(po)
bpy.context.view_layer.layer_collection.children["ACV_palm_protos"].exclude = True
pcell = np.zeros(CX.shape, bool)
gxs = np.clip(((CX / S + W / 2) / g["step"]).astype(int), 0, nx - 1); gys = np.clip(((CY / S + Hh / 2) / g["step"]).astype(int), 0, ny - 1)
pcell = palm[gys, gxs] > 0.02
px_, py_ = candidates(20000.0 if EAST_ else 12000.0, cellmask=pcell, try_max=4e6)
pa = mask_at(palm, px_, py_) * (1 - mask_at(water, px_, py_)) * (1 - on_road(px_, py_, k_at(px_, py_), extra=4.0))
pa *= np.clip((grove_at(px_, py_) - 0.40) * 3.2, 0.10, 1.0)       # coconut groves: dense blocks, few palms in between
keep = rng.random(len(px_)) < pa
px_, py_ = px_[keep], py_[keep]; npl = len(px_)
prad = rng.uniform(4.0, 5.2, npl) * k_at(px_, py_)
palms_ob = point_obj("ACV_palms", px_, py_, height_at(px_, py_) + 6 * S, [
    ("scale", "FLOAT_VECTOR", np.stack([prad * S, prad * S, prad * S * rng.uniform(1.0, 1.4, npl)], -1)),
    ("rot", "FLOAT", rng.uniform(0, 6.283, npl).astype(np.float32)), ("relief", "FLOAT", mask_at(relief, px_, py_).astype(np.float32))])
scatter_mod(palms_ob, pcol, pick=False)
log("palms", npl)

# =============== houses (from the OSM streets, prep_land_v2.py) ===============
hx = houses[:, 0] * S; hy = houses[:, 1] * S
hk = in_fp(hx, hy); H_ = houses[hk]; hx, hy = hx[hk], hy[hk]; nh = len(H_)
ROOF = [lin("#A66F4D"), lin("#80523D"), lin("#B5A58A"), lin("#C8BDA3"), lin("#77776A"), lin("#49483E")]
m_house = bpy.data.materials.new("ACV_house_v2"); m_house.use_nodes = True
hn = m_house.node_tree; HN = hn.nodes; HL = hn.links; HB = HN["Principled BSDF"]
ar_ = HN.new("ShaderNodeAttribute"); ar_.attribute_type = "INSTANCER"; ar_.attribute_name = "roof"
rdiv = HN.new("ShaderNodeMath"); rdiv.operation = "DIVIDE"; rdiv.inputs[1].default_value = 6.0
radd = HN.new("ShaderNodeMath"); radd.operation = "ADD"; radd.inputs[1].default_value = 0.5
HL.new(ar_.outputs["Fac"], radd.inputs[0]); HL.new(radd.outputs[0], rdiv.inputs[0])
rr_ = HN.new("ShaderNodeValToRGB"); ramp_set(rr_, [(i / 6, ROOF[i]) for i in range(6)], "CONSTANT")
HL.new(rdiv.outputs[0], rr_.inputs["Fac"])
oih = HN.new("ShaderNodeObjectInfo")
hv = maprange(HN, 0.0, 1.0, 0.85, 1.12, oih.outputs["Random"], HL)
hvc = HN.new("ShaderNodeCombineColor"); [HL.new(hv.outputs["Result"], hvc.inputs[i]) for i in range(3)]
hmul = HN.new("ShaderNodeMix"); hmul.data_type = "RGBA"; hmul.blend_type = "MULTIPLY"; hmul.inputs[0].default_value = 1.0
HL.new(rr_.outputs["Color"], hmul.inputs[6]); HL.new(hvc.outputs[0], hmul.inputs[7]); hcol_ = hmul.outputs[2]
if NIGHT:   # at night roofs are dark and nearly colourless, only the lights are warm: terracotta roofs graded into an orange carpet (Erode, K06b v2j)
    hs_ = HN.new("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = 0.05
    # 0.45 read as a frosty lilac city (K06b v2k); far plates darker still: from 75 km grey roofs under the blue moon
    # averaged into a lilac disc brighter than the fields, and the lamps drowned in it (Gobichettipalayam, K07 v2n)
    hs_.inputs["Value"].default_value = 0.22 if K_MED / 1.34 < 1.8 else 0.10
    HL.new(hcol_, hs_.inputs["Color"]); hcol_ = hs_.outputs["Color"]
HL.new(hcol_, HB.inputs["Base Color"])
HB.inputs["Roughness"].default_value = 0.8; HB.inputs["Specular IOR Level"].default_value = 0.3
if NIGHT:   # lit windows: about 45 % of town houses, 30 % in villages
    al = HN.new("ShaderNodeAttribute"); al.attribute_type = "INSTANCER"; al.attribute_name = "lit"
    # light comes from doors and windows (the walls), never from the roofs: lit walls read as warm points from up high
    gw_ = HN.new("ShaderNodeNewGeometry"); sz_ = HN.new("ShaderNodeSeparateXYZ"); HL.new(gw_.outputs["Normal"], sz_.inputs[0])
    ab_ = HN.new("ShaderNodeMath"); ab_.operation = "ABSOLUTE"; HL.new(sz_.outputs["Z"], ab_.inputs[0])
    wl_ = HN.new("ShaderNodeMath"); wl_.operation = "SUBTRACT"; wl_.use_clamp = True; wl_.inputs[0].default_value = 1.0
    HL.new(ab_.outputs[0], wl_.inputs[1])
    le_ = HN.new("ShaderNodeMath"); le_.operation = "MULTIPLY"; HL.new(al.outputs["Fac"], le_.inputs[0]); HL.new(wl_.outputs[0], le_.inputs[1])
    HL.new(le_.outputs[0], HB.inputs["Emission Strength"])
    HB.inputs["Emission Color"].default_value = (*lin("#E7AC65"), 1)
hbox = bpy.data.meshes.new("house_box"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co.z += 0.5
bm.to_mesh(hbox); bm.free(); hbox.materials.append(m_house)
hcol = bpy.data.collections.new("ACV_house_protos"); scn.collection.children.link(hcol)
ho = bpy.data.objects.new("h0_house", hbox); hcol.objects.link(ho)
bpy.context.view_layer.layer_collection.children["ACV_house_protos"].exclude = True
town_h = H_[:, 7] <= 1
# far plates (K07 at 75-94 km): sub-pixel windows and lamps fell under the night grade's light threshold and the towns
# vanished; light gain grows with the plate's distance (k median, K02 = 1.34 is the reference)
LG = float(np.clip(K_MED / 1.34, 1.0, 6.0))
# from the air you see street lights and a few doors, windows and shopfronts, not every house: 40 % lit turned Erode
# into an orange carpet at 7 km and every town into a disc at 75 km (K06b, K07 v2h, 2026-12-19)
# and they gather where life is at night: the bazaar, bus stand and temple streets; the outskirts are dark (a town
# lit evenly reads as a flat disc; bright middle, dim edge reads as a town)
_PX = np.array([p_["x"] for p_ in lines["places"]]); _PY = np.array([p_["y"] for p_ in lines["places"]])
_PR = np.array([p_["R"] for p_ in lines["places"]], float)
cw_ = np.zeros(nh, np.float32)
for j_ in range(len(_PX)):
    cw_ = np.maximum(cw_, np.clip(1.0 - np.hypot(hx / S - _PX[j_], hy / S - _PY[j_]) / max(_PR[j_], 1.0), 0.0, 1.0))
p_lit = np.where(town_h, 0.03 + 0.22 * cw_ ** 1.5, 0.04 + 0.10 * cw_)
lit = np.where(rng.random(nh) < p_lit, rng.uniform(0.6, 1.4, nh), 0.0).astype(np.float32)   # warm doors and windows (x0.35 after the K02 tune, 2026-12-19)
hgrow = np.sqrt(np.clip(k_at(hx, hy), 1.0, 3.0)).astype(np.float32)   # k 1.5 -> 1.22 x the footprint, heights kept
houses_ob = point_obj("ACV_houses", hx, hy, height_at(hx, hy) - 0.3 * S, [
    ("scale", "FLOAT_VECTOR", np.stack([H_[:, 3] * S * hgrow, H_[:, 4] * S * hgrow, H_[:, 5] * S], -1)),
    ("rot", "FLOAT", H_[:, 2].astype(np.float32)), ("roof", "FLOAT", H_[:, 6].astype(np.float32)), ("lit", "FLOAT", lit)])
scatter_mod(houses_ob, hcol, pick=False)
log("houses", nh)


# =============== roads, lanes, canals (draped curves) ===============
def drape(pts, step=40):
    out_ = []
    for p0, p1 in zip(pts[:-1], pts[1:]):
        p0 = np.array(p0); p1 = np.array(p1); k = max(1, int(np.linalg.norm(p1 - p0) / step))
        for i in range(k):
            out_.append(p0 + (p1 - p0) * i / k)
    out_.append(np.array(pts[-1])); out_ = np.array(out_) * S
    return out_, height_at(out_[:, 0], out_[:, 1])


def curve_obj(name, plist, radius, material, lift, step=40):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 1
    nsp = 0
    for pts in plist:
        pts = np.asarray(pts, float)
        if len(pts) < 2:
            continue
        ok = in_fp(pts[:, 0] * S, pts[:, 1] * S) & (np.abs(pts[:, 0]) < W / 2 - 80) & (np.abs(pts[:, 1]) < Hh / 2 - 80)
        run = []
        for q_, o_ in zip(pts, ok):
            if o_:
                run.append(q_)
            else:
                if len(run) > 1:
                    xy, z = drape(run, step); sp = cu.splines.new("POLY"); sp.points.add(len(xy) - 1); nsp += 1
                    for i, (p_, zz) in enumerate(zip(xy, z)): sp.points[i].co = (p_[0], p_[1], zz + lift, 1)
                run = []
        if len(run) > 1:
            xy, z = drape(run, step); sp = cu.splines.new("POLY"); sp.points.add(len(xy) - 1); nsp += 1
            for i, (p_, zz) in enumerate(zip(xy, z)): sp.points[i].co = (p_[0], p_[1], zz + lift, 1)
    ob = new_obj(name, cu); cu.materials.append(material); return ob, nsp


def flat_mat(name, hexs, rough=0.92, spec=0.25):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; b_ = mt.node_tree.nodes["Principled BSDF"]
    # at night roads are dark between the lamps: pale road surfaces under the starlight drew the street grid in lilac (K06b v2k)
    mul_ = 0.45 if (NIGHT and name.startswith(("ACV_road", "ACV_lane", "ACV_village_road"))) else 1.0
    b_.inputs["Base Color"].default_value = (*[c_ * mul_ for c_ in lin(hexs)], 1); b_.inputs["Roughness"].default_value = rough
    b_.inputs["Specular IOR Level"].default_value = spec
    return mt


RK = max(1.0, K_MED * 0.8)          # roads grow a little with distance so they stay open lines (ChatGPT msg 2)
rk_ = lambda r: r * RK * S
# west (forest, plateau): pale dirt and tar as CH01. East plains: dark asphalt highways and dusty lanes, thinner,
# so the towns read through their roofs, not as a tangle of pale lines (K06 v2d test, 2026-12-19)
RC_ = (dict(hw="#6f6a5f", main="#7a7262", minor="#7a7262", lane="#6e6656", vroad="#6a6352", lw=1.3) if EAST_ else
       dict(hw="#C9B896", main="#B49C76", minor="#B49C76", lane="#A99C83", vroad="#9C8F74", lw=1.8))
_, n1 = curve_obj("ACV_roads_highway", [r["pts"] for r in vec["roads"] if r["cls"] in ("trunk", "primary")], rk_(4.0), flat_mat("ACV_road_hw", RC_["hw"]), rk_(2.4))
_, n2 = curve_obj("ACV_roads_main", [r["pts"] for r in vec["roads"] if r["cls"] == "secondary"], rk_(3.4), flat_mat("ACV_road_main", RC_["main"]), rk_(2.0))
_, n3 = curve_obj("ACV_roads_minor", [r["pts"] for r in vec["roads"] if r["cls"] == "tertiary"], rk_(2.8), flat_mat("ACV_road_minor", RC_["minor"]), rk_(1.7))
_, n4 = curve_obj("ACV_lanes", lines["lanes"], rk_(RC_["lw"]), flat_mat("ACV_lane", RC_["lane"]), rk_(1.1), step=60)
_, n5 = curve_obj("ACV_village_roads", lines["village_roads"], rk_(RC_["lw"]), flat_mat("ACV_village_road", RC_["vroad"]), rk_(1.1), step=60)
if K08B_LANES:   # a little wider and higher than the far lanes, so the village lanes read between the roofs
    curve_obj("ACV_k08b_lanes", K08B_LANES, 2.3 * S, flat_mat("ACV_village_road_b", "#7a6e58"), 5.0 * S, step=20)
    _yx, _yy, _ya, _yb = _el["yard"]                             # the open ground: a worn, soft-cornered field, edges crisp
    _an = np.linspace(0, 2 * math.pi, 96, endpoint=False); _se = lambda v_: np.sign(v_) * np.abs(v_) ** 0.5
    _bm = bmesh.new(); _vs = []
    for _rr in np.linspace(1.0, 0.1, 8):
        _w = 1 + .05 * np.sin(5 * _an + 1) + .03 * np.sin(11 * _an); _px = (_yx + _se(np.cos(_an)) * _ya * _rr * _w) * S; _py = (_yy + _se(np.sin(_an)) * _yb * _rr * _w) * S
        _vs.append([_bm.verts.new((x_, y_, z_ + 3.0 * S)) for x_, y_, z_ in zip(_px, _py, height_at(_px, _py))])
    for _r0, _r1 in zip(_vs[:-1], _vs[1:]):
        for i_ in range(96): _bm.faces.new((_r0[i_], _r0[(i_ + 1) % 96], _r1[(i_ + 1) % 96], _r1[i_]))
    _bm.faces.new(_vs[-1]); _ym2 = bpy.data.meshes.new("school_ground"); _bm.to_mesh(_ym2); _bm.free()
    _mg = flat_mat("ACV_school_ground", "#857656"); _gn = _mg.node_tree.nodes; _gl = _mg.node_tree.links
    _nz = _gn.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 160; _nz.inputs["Detail"].default_value = 5
    _tc = _gn.new("ShaderNodeTexCoord"); _gl.new(_tc.outputs["Object"], _nz.inputs["Vector"])
    _rp = _gn.new("ShaderNodeValToRGB"); ramp_set(_rp, [(0.35, lin("#5f6438")), (0.5, lin("#7d6f4e")), (0.68, lin("#8e7f5e"))]); _gl.new(_nz.outputs["Fac"], _rp.inputs["Fac"])
    _gl.new(_rp.outputs["Color"], _gn["Principled BSDF"].inputs["Base Color"]); _ym2.materials.append(_mg); new_obj("ACV_school_ground", _ym2)
m_wl = flat_mat("ACV_waterline", "#183f47", rough=0.45, spec=0.25)
_, n6 = curve_obj("ACV_canals", [w["pts"] for w in lines["water"] if w["kind"] == "canal"], rk_(6.0), m_wl, rk_(1.0), step=40)
def _off_water(plist):   # a river drawn as water already needs no line down its middle (K08 v2h: a pale stripe)
    out_ = []
    for pts in plist:
        pts = np.asarray(pts, float)
        if len(pts) < 2:
            continue
        inw = mask_at(water, pts[:, 0] * S, pts[:, 1] * S) > 0.35
        run = []
        for q_, w_ in zip(pts, inw):
            if not w_:
                run.append(q_)
            else:
                if len(run) >= 2: out_.append(np.array(run))
                run = []
        if len(run) >= 2: out_.append(np.array(run))
    return out_
_, n7 = curve_obj("ACV_rivers_line", _off_water([w["pts"] for w in lines["water"] if w["kind"] == "river"]), rk_(9.0), m_wl, rk_(1.0), step=40)
_, n8 = curve_obj("ACV_drains", [w["pts"] for w in lines["water"] if w["kind"] == "drain"], rk_(3.0), m_wl, rk_(0.8), step=40)
log("roads", n1, n2, n3, "lanes", n4, "village roads", n5, "canals", n6, "rivers", n7, "drains", n8, "(splines); road scale", round(RK, 2))

# =============== table, light, world ===============
tb = bpy.data.meshes.new("table"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
bm.to_mesh(tb); bm.free(); table = new_obj("ACV_table", tb); table.location.z = BASE
table.data.materials.append(flat_mat("ACV_table", "#060606", 0.55))
sun = bpy.data.lights.new("sun", "SUN"); so = new_obj("ACV_sun", sun)
az_s, el_s = SUNPOS                                            # where the sun / moon is; the light travels the other way
so.rotation_euler = (math.radians(90 - el_s), 0, math.radians(-((az_s + 180) % 360)))
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
bg = wn["Background"]; outw = wn["World Output"]
RIG = {   # sun: energy, colour, angle (deg); sky: HDRI strength, tint, saturation, or night colour + strength
    "day":      dict(e=3.6, c=(1.0, 0.95, 0.88), a=6, hdri=0.30, tint=(1.0, 0.97, 0.92), sat=1.0),
    "golden":   dict(e=6.0, c=(1.0, 0.72, 0.48), a=3, hdri=0.20, tint=(1.0, 0.88, 0.74), sat=1.0),   # 4.8 -> 6: flat land at a 14 deg sun was murky (K06a v2h)
    "morning":  dict(e=3.9, c=(1.0, 0.90, 0.76), a=4, hdri=0.30, tint=(1.0, 0.96, 0.90), sat=1.0),
    "overcast": dict(e=1.1, c=(0.93, 0.96, 1.0), a=30, hdri=0.55, tint=(0.92, 0.96, 0.98), sat=0.35),
    "broken":   dict(e=3.6, c=(1.0, 0.96, 0.90), a=6, hdri=0.30, tint=(0.96, 0.98, 1.0), sat=0.85),
    "moonless": dict(e=1.5, c=(0.80, 0.88, 1.0), a=14, night=((0.05, 0.08, 0.14), 0.06)),   # tuned on K02 f228 (tune C)
    "moonlit":  dict(e=2.1, c=(0.72, 0.80, 0.92), a=1.0, night=((0.05, 0.07, 0.11), 0.08)),   # K07 v2e (e 0.75) was black; fill 0.08: v2f hill shadows were crushed; e 1.8 -> 2.1: "a bit moonlight" (S13, user)
}[LOOK]
sun.energy = RIG["e"]; sun.color = RIG["c"]; sun.angle = math.radians(RIG["a"])
if LOOK == "moonless":
    so.visible_glossy = False                                  # no moon to mirror
if "night" in RIG:
    bg.inputs["Color"].default_value = (*RIG["night"][0], 1); bg.inputs["Strength"].default_value = RIG["night"][1]
else:
    for l_ in list(outw.inputs["Surface"].links): wl.remove(l_)
    hdri = next((p_ for p_ in HDRI_CANDIDATES if os.path.exists(p_)), None)
    sky = wn.new("ShaderNodeBackground"); sky.name = "ACV_sky_bg"; sky.inputs["Strength"].default_value = RIG["hdri"]
    if hdri:
        env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri)
        try:
            env.image.pack()                                   # the Mac renders this file too
        except Exception as e_:
            log("could not pack the sky", e_)
        mp = wn.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(-96 + 180)
        tcw = wn.new("ShaderNodeTexCoord"); wl.new(tcw.outputs["Generated"], mp.inputs["Vector"]); wl.new(mp.outputs[0], env.inputs["Vector"])
        hs_ = wn.new("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = RIG["sat"]
        wl.new(env.outputs["Color"], hs_.inputs["Color"])
        tint = wn.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0
        tint.inputs[7].default_value = (*RIG["tint"], 1)
        wl.new(hs_.outputs["Color"], tint.inputs[6]); wl.new(tint.outputs[2], sky.inputs["Color"])
    else:
        sky.inputs["Color"].default_value = (0.42, 0.52, 0.66, 1)
    wl.new(sky.outputs[0], outw.inputs["Surface"])
log("look", LOOK, "sun/moon az", az_s, "el", el_s)

# =============== broken-cloud day: cloud shadows drifting over the land (the clouds themselves stay out of frame) ===============
if LOOK == "broken":
    zc = float(Z.max()) + 600 * S                                  # cloud base ~600 m above the highest ground
    cm_ = bpy.data.meshes.new("cloud_shadow"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    bm.to_mesh(cm_); bm.free()
    cs = new_obj("ACV_cloud_shadows", cm_); cs.scale = (W * S * 0.6, Hh * S * 0.6, 1); cs.location.z = zc
    for a_ in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(cs, a_, False)
    mc = bpy.data.materials.new("ACV_cloud_shadow"); mc.use_nodes = True; cn = mc.node_tree.nodes; ck = mc.node_tree.links
    for n_ in list(cn): cn.remove(n_)
    tco_ = cn.new("ShaderNodeTexCoord"); mpc = cn.new("ShaderNodeMapping")
    ck.new(tco_.outputs["Object"], mpc.inputs["Vector"])
    nz = cn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.58; ck.new(mpc.outputs[0], nz.inputs["Vector"])
    cov = float(os.environ.get("VEER_CLOUDS", "0.38"))          # share of the land under cloud
    lo_ = 0.5 + (0.5 - cov) * 0.30
    mr_ = maprange(cn, lo_, lo_ + 0.07, 0.0, 0.72, nz.outputs["Fac"], ck)   # soft edges; light still comes through
    tr_ = cn.new("ShaderNodeBsdfTransparent"); df_ = cn.new("ShaderNodeBsdfDiffuse"); df_.inputs["Color"].default_value = (0, 0, 0, 1)
    mx_ = cn.new("ShaderNodeMixShader"); ck.new(mr_.outputs["Result"], mx_.inputs[0]); ck.new(tr_.outputs[0], mx_.inputs[1]); ck.new(df_.outputs[0], mx_.inputs[2])
    oc_ = cn.new("ShaderNodeOutputMaterial"); ck.new(mx_.outputs[0], oc_.inputs["Surface"])
    cm_.materials.append(mc)
    # drift with the monsoon wind (from the west-south-west), ~2 km over the shot
    drift = 2000.0 * S / (W * S * 0.6 * 2)                         # in the plane's own coordinates
    mpc.inputs["Location"].default_value = (0, 0, 0); mpc.inputs["Location"].keyframe_insert("default_value", frame=1)
    mpc.inputs["Location"].default_value = (-drift * 0.93, -drift * 0.37, 0); mpc.inputs["Location"].keyframe_insert("default_value", frame=max(2, NF))
    def _fcurves(act):                                            # Blender 5: layered actions (layers > strips > channelbags)
        if hasattr(act, "fcurves"):
            return list(act.fcurves)
        return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    try:
        for fc in _fcurves(mc.node_tree.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    except Exception as e_:
        log("cloud drift stays eased:", repr(e_))
    log("cloud shadows: cover", cov, "base", round(zc / S), "m model height")

# =============== night: street lamps in the towns, town glow, a few warm lights ===============
if NIGHT:
    LAMP = float(os.environ.get("VEER_LAMP", "1.3"))
    def pool_material(name, colour, power, head):
        ml = bpy.data.materials.new(name); ml.use_nodes = True
        nt_ = ml.node_tree; N_ = nt_.nodes; K_ = nt_.links
        for n_ in list(N_): N_.remove(n_)

        def mth(op, a=None, b=None, clamp=False):
            n_ = N_.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
            for k_, v_ in ((0, a), (1, b)):
                if isinstance(v_, (int, float)):
                    n_.inputs[k_].default_value = v_
                elif v_ is not None:
                    K_.new(v_, n_.inputs[k_])
            return n_.outputs[0]
        tcl = N_.new("ShaderNodeTexCoord"); ln_ = N_.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"
        K_.new(tcl.outputs["Object"], ln_.inputs[0]); r_ = ln_.outputs["Value"]
        val = mth("POWER", mth("SUBTRACT", 1.0, r_, True), power)
        if head:
            val = mth("ADD", val, mth("MULTIPLY", mth("POWER", mth("SUBTRACT", 1.0, mth("MULTIPLY", r_, 4.0), True), 2.0), 1.6))
        oi_l = N_.new("ShaderNodeObjectInfo"); vr_ = maprange(N_, 0.0, 1.0, 0.55 if head else 0.9, 1.0, oi_l.outputs["Random"], K_)
        gain = N_.new("ShaderNodeAttribute"); gain.attribute_type = "OBJECT"; gain.attribute_name = "acv_gain"
        st_ = mth("MULTIPLY", mth("MULTIPLY", mth("MULTIPLY", val, vr_.outputs["Result"]), LAMP), gain.outputs["Fac"])
        em_ = N_.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (*lin(colour), 1); K_.new(st_, em_.inputs["Strength"])
        ad_ = N_.new("ShaderNodeAddShader"); t1_ = N_.new("ShaderNodeBsdfTransparent"); t2_ = N_.new("ShaderNodeBsdfTransparent")
        K_.new(t1_.outputs[0], ad_.inputs[0]); K_.new(em_.outputs[0], ad_.inputs[1])
        lp_ = N_.new("ShaderNodeLightPath"); mx_ = N_.new("ShaderNodeMixShader"); out_ = N_.new("ShaderNodeOutputMaterial")
        K_.new(lp_.outputs["Is Camera Ray"], mx_.inputs[0]); K_.new(t2_.outputs[0], mx_.inputs[1]); K_.new(ad_.outputs[0], mx_.inputs[2])
        K_.new(mx_.outputs[0], out_.inputs["Surface"])
        dm_ = bpy.data.meshes.new(name + "_disc"); bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=32, radius=1.0); bm.to_mesh(dm_); bm.free()
        dm_.materials.append(ml)
        return dm_
    DISC_LAMP = pool_material("ACV_streetlamp", "#F3C77D", 2.5, True)
    DISC_GLOW = pool_material("ACV_townglow", "#D99B53", 1.6, False)

    def pool_set(name, q, rad_m, gain_v, lift_m, dm_=None):
        dm_ = dm_ or DISC_LAMP
        q = q[in_fp(q[:, 0], q[:, 1])]
        if not len(q):
            return 0
        z_ = height_at(q[:, 0], q[:, 1]) + lift_m * S
        lm_ = bpy.data.meshes.new(name); lm_.vertices.add(len(q))
        lm_.vertices.foreach_set("co", np.stack([q[:, 0], q[:, 1], z_], -1).astype(np.float32).ravel())
        hl_ = new_obj(name, lm_); hl_.instance_type = "VERTS"
        pr_ = new_obj(name + "_disc", dm_); pr_.parent = hl_; pr_.scale = (rad_m * S,) * 3; pr_["acv_gain"] = gain_v
        for a_ in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            setattr(pr_, a_, False)
        return len(q)

    # lamps every ~40 m on streets and roads inside the towns and villages (about one in four out); forest roads dark
    PLX = np.array([p_["x"] for p_ in lines["places"]]); PLY = np.array([p_["y"] for p_ in lines["places"]])
    PLR = np.array([p_["R"] for p_ in lines["places"]]); PLC = np.array([p_["cls"] for p_ in lines["places"]])
    lamp_pts = []
    for main_, pts in [(False, p_) for p_ in lines["lanes"]] + [(True, r["pts"]) for r in vec["roads"]]:
        pts = np.asarray(pts, float)
        if len(pts) < 2:
            continue
        seg = np.diff(pts, axis=0); Lg = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0.0], np.cumsum(Lg)])
        if cum[-1] < 40:
            continue
        s_ = np.arange(rng.uniform(0, 40), cum[-1], 40.0)
        i_ = np.clip(np.searchsorted(cum, s_, side="right") - 1, 0, len(Lg) - 1)
        q = pts[i_] + seg[i_] * ((s_ - cum[i_]) / np.maximum(Lg[i_], 1e-9))[:, None]
        cwl = np.zeros(len(q))
        for j in np.nonzero((np.abs(PLX - q[:, 0].mean()) < 8000) & (np.abs(PLY - q[:, 1].mean()) < 8000))[0]:
            cwl = np.maximum(cwl, np.clip(1.0 - np.hypot(q[:, 0] - PLX[j], q[:, 1] - PLY[j]) / (PLR[j] * (0.9 if PLC[j] <= 1 else 0.7)), 0, 1))
        # main roads stay lit through the town (sodium lamps), lanes mostly round the middle
        keep = (cwl > 0) & (rng.random(len(q)) < np.where(main_, 0.40 + 0.50 * cwl, 0.10 + 0.60 * cwl))
        if keep.any():
            lamp_pts.append(q[keep])
    # far plates: a lamp is under a pixel there, so it needs more than LG to read as a point (K07 v2k: brightest 0.5 % of
    # pixels at 82 vs 159 in the approved CH01 S05 night, the towns were faint lilac discs); near plates (LG < 1.8) unchanged
    # (x LG^1.5 still left them at 0.2-0.3 on screen, under the grade's light threshold, K07 v2n: now about 10x at LG 3.7)
    # plus a per-plate lamp_gain: S13 (K07, 75 km up) x3, its towns were still a faint speckle of 30-60 px each at x LG^3.2
    # (K07 v2o: raw lamp pixels 0.3-0.6, under the grade's bloom); every other plate 1
    nl1 = pool_set("ACV_streetlamps", np.concatenate(lamp_pts) * S, 5.0 * RK, 0.25 * LG * max(1.0, LG / 1.8) ** 3.2 * float(P.get("lamp_gain", 1.0)), 3.0) if lamp_pts else 0   # pinpoints, not pools (gain 0.45 -> 0.18)
    # a soft warm glow over each town centre (ChatGPT: town-centre glow 0.15-0.3), Erode clearly the brightest
    tg = [(x_, y_, r_ * 1.25, 0.28 if c_ == 0 else 0.20) for x_, y_, r_, c_ in zip(PLX, PLY, PLR, PLC) if c_ <= 1]
    nl2 = 0
    for i, (x_, y_, r_, gv) in enumerate(tg):
        nl2 += pool_set(f"ACV_townglow_{i}", np.array([[x_ * S, y_ * S]]), r_, gv * 0.05 / LG, 25.0, DISC_GLOW)   # weaker far away: from 75 km the pool read as an orange disc (K07 v2f)   # faint: towns read through their streets
    # a few real warm lights so the town light falls on the land round it
    nl3 = 0
    for x_, y_, r_, c_ in zip(PLX, PLY, PLR, PLC):
        if c_ > 2 or not in_fp(np.array([x_ * S]), np.array([y_ * S]))[0]:
            continue
        li = bpy.data.lights.new(f"warm_{nl3}", "POINT"); nl3 += 1
        li.energy = {0: 0.14, 1: 0.033, 2: 0.0066}[int(c_)] * (r_ / 700.0) * 0.3   # x0.3: warm spill on the blue-lit floor read mauve (K06b v2i)       # ~2 / 1.5 / 1 W m-2 under the centre
        li.color = lin("#D99B53"); li.shadow_soft_size = r_ * 0.4 * S
        ob = new_obj(li.name, li); ob.location = (x_ * S, y_ * S, float(height_at(x_ * S, y_ * S)) + max(60.0, r_ * 0.25) * S)
    log("street lamps", nl1, "town glows", nl2, "warm lights", nl3)

# =============== compositor: distance haze (mist pass) and valley mist (AOV) ===============
vl = bpy.context.view_layer
vl.use_pass_mist = True
av = vl.aovs.add(); av.name = "valley"; av.type = "VALUE"
world.mist_settings.start = NEAR * 0.95; world.mist_settings.depth = max(0.5, FAR * 1.05 - NEAR * 0.95)
world.mist_settings.falloff = "LINEAR"
# colours are scene-linear: the forest sits at ~0.03-0.05, so a "light grey" haze must be ~0.2, not 0.6 (0.6 at 12 %
# tripled the valleys into white streaks on the K03 test, 2026-12-19). Valley mist only where it is real (morning, night).
# golden haze a calmer warm grey: (0.30, 0.24, 0.18) tinted everything past 10 km salmon (Sathyamangalam, K06a v2o)
HAZE = {"day": ((0.20, 0.24, 0.29), 0.05, 0.0, (0, 0, 0)), "golden": ((0.28, 0.25, 0.21), 0.10, 0.0, (0, 0, 0)),
        "morning": ((0.30, 0.29, 0.26), 0.06, 0.06, (0.26, 0.27, 0.26)),
        "broken": ((0.22, 0.25, 0.28), 0.05, 0.0, (0, 0, 0)),
        "overcast": ((0.20, 0.23, 0.22), 0.20, 0.30, (0.20, 0.24, 0.21)),
        "moonless": ((0.001, 0.0015, 0.003), 0.45, 0.10, (0.012, 0.018, 0.028)),
        "moonlit": ((0.004, 0.006, 0.010), 0.15, 0.10, (0.010, 0.013, 0.018))}[LOOK]
HCOL, HAMT, VAMT, VCOL = HAZE
HAMT *= float(os.environ.get("VEER_HAZE", "1")); VAMT *= float(os.environ.get("VEER_VMIST", "1"))
try:
    tree = bpy.data.node_groups.new("ACV_comp", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    T = tree.nodes; TLk = tree.links
    rl = T.new("CompositorNodeRLayers"); go_ = T.new("NodeGroupOutput")
    hz = T.new("ShaderNodeMath"); hz.operation = "MULTIPLY"; hz.inputs[1].default_value = HAMT; hz.use_clamp = True
    TLk.new(rl.outputs["Mist"], hz.inputs[0])
    mix1 = T.new("ShaderNodeMix"); mix1.data_type = "RGBA"; mix1.inputs[7].default_value = (*HCOL, 1)
    TLk.new(hz.outputs[0], mix1.inputs[0]); TLk.new(rl.outputs["Image"], mix1.inputs[6])
    last = mix1.outputs[2]
    try:
        _vs = rl.outputs["valley"]
    except Exception as e2_:
        log("no valley AOV socket, valley mist off:", repr(e2_)); VAMT = 0
    if VAMT > 0:
        bl = T.new("CompositorNodeBlur")
        try:
            bl.inputs["Size"].default_value = (14, 14)
        except Exception:
            pass
        TLk.new(rl.outputs["valley"], bl.inputs["Image"])
        sq = T.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 0.6; TLk.new(rl.outputs["Mist"], sq.inputs[0])
        vm = T.new("ShaderNodeMath"); vm.operation = "MULTIPLY"; TLk.new(bl.outputs[0], vm.inputs[0]); TLk.new(sq.outputs[0], vm.inputs[1])
        vm2 = T.new("ShaderNodeMath"); vm2.operation = "MULTIPLY"; vm2.inputs[1].default_value = VAMT; vm2.use_clamp = True
        TLk.new(vm.outputs[0], vm2.inputs[0])
        mix2 = T.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.inputs[7].default_value = (*VCOL, 1)
        TLk.new(vm2.outputs[0], mix2.inputs[0]); TLk.new(last, mix2.inputs[6]); last = mix2.outputs[2]
    TLk.new(last, go_.inputs[0])
    scn.compositing_node_group = tree
    scn.render.use_compositing = True
    log("compositor: haze", HAMT, "valley mist", VAMT)
except Exception as e_:
    log("COMPOSITOR FAILED (frames will have no haze):", repr(e_))

# =============== render settings, view ===============
scn.render.engine = "CYCLES"
c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.015
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 4; c.volume_bounces = 0
if os.environ.get("VEER_GPU") == "1":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind_ = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind_; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind_
    c.device = "GPU"
else:
    c.device = "CPU"
spd = max(np.linalg.norm(CAMS[f + 1][0] - CAMS[f][0]) / S for f in range(1, NF)) if NF > 1 else 0
if spd > 150:                                                  # fast moves (K06): a little camera motion blur
    scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.5
vs_ = scn.view_settings; vs_.view_transform = "AgX"; vs_.look = "AgX - Medium High Contrast"
vs_.exposure = float(os.environ.get("VEER_EXPO", "1.0" if (NIGHT or LOOK == "golden") else "0.95" if LOOK == "morning" else "1.15"))   # day 1.15: CH01 rich raw median 81-89
vs_.use_curve_mapping = True; cm = vs_.curve_mapping


def curve(c_, pts):
    while len(c_.points) > 2: c_.points.remove(c_.points[1])
    c_.points[0].location = pts[0]; c_.points[-1].location = pts[-1]
    for p_ in pts[1:-1]: c_.points.new(*p_)


curve(cm.curves[1], [(0, 0.0), (0.25, 0.215), (0.75, 0.76), (1, 1)])      # CH01 rich: teal-green darks, warm highlights
curve(cm.curves[2], [(0, 0.012), (0.25, 0.26), (0.75, 0.755), (1, 1)])
curve(cm.curves[3], [(0, 0.01), (0.25, 0.235), (0.75, 0.70), (1, 0.95)])
cm.update()
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.use_persistent_data = True
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
log("SAVED", OUTB, "| motion blur", scn.render.use_motion_blur, "| peak camera speed", round(spd), "m a frame")
