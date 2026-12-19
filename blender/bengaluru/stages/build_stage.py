"""Bengaluru Blender stages, step 2: build one stage and render a still (Monsoon Concrete look).

  blender -b --factory-startup --python build_stage.py -- <stage> <view> <out.png> [samples] [scale%] [save]

Reads stages/<stage>/inputs (made by prep_stage.py on the PC; synced to the Mac). Built like the Veerappan clay stages
(motion/blender/veerappan/kidnap/build_region_clay.py): numpy straight into one terrain mesh, scale model 1 m = 0.2 mm,
relief exaggerated around the plateau. The plate carries no text: labels, the 450 m bracket and numbers are a HyperFrames
layer placed from <out>_overlay.json (screen points of the stations and the route, flagged hidden behind hills).
Device: CPU unless BLR_GPU=1 (on the PC the GPU is for ComfyUI; full renders go to the Mac, Metal).
"""
import bpy, bmesh, json, math, os, sys, time
T0 = time.time()
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAGE = argv[0] if argv else "kaveri"
VIEW = argv[1] if len(argv) > 1 else "wide"
OUT = argv[2] if len(argv) > 2 else os.path.join(HERE, STAGE, "renders", f"{VIEW}_test.png")
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
SCALE = int(argv[4]) if len(argv) > 4 else 100
SAVE = len(argv) > 5 and argv[5] == "save"
IN = os.path.join(HERE, STAGE, "inputs")

PIPE_R = float(os.environ.get("BLR_PIPE_R", "22"))   # pipe drawn ~45 m wide so it reads from 20-40 km away
BEACON_R = float(os.environ.get("BLR_BEACON_R", "70"))
SAT = os.environ.get("BLR_TEX") == "sat"        # ground = Google satellite mosaic (gmap_mosaic.py), Ridge & Flow look
PLATE = os.environ.get("BLR_PLATE") == "1"      # no pipe, river tubes or beacons: those are drawn on top as overlays
S = 1 / 5000.0          # model scale: 1 m real = 0.2 mm
ZE = float(os.environ.get("BLR_ZE", "1.8"))                # relief exaggeration (1.8 keeps the southern hills believable, notes 2026-12-19)
BASE_M = 250.0          # heights from 250 m, so the Kaveri gorge below the falls (~260 m) keeps its depth

d = np.load(os.path.join(IN, "height.npz")); g = json.loads(str(d["grid"]))
H0 = d["dm"].astype(np.float32) / 10.0
ny, nx = H0.shape; W, Hh = g["w"], g["h"]
xs = (np.linspace(-W / 2, W / 2, nx) * S).astype(np.float32)
ys = (np.linspace(-Hh / 2, Hh / 2, ny) * S).astype(np.float32)
Z = (np.maximum(H0 - BASE_M, 0) * ZE * S).astype(np.float32)
vec = json.load(open(os.path.join(IN, "vectors.json")))


def model_xy(lat, lon):
    return (lon - g["clon"]) * g["mx"] * S, (lat - g["clat"]) * g["my"] * S


def height_at(x, y):
    gx = (np.asarray(x) / S + W / 2) / g["step"]; gy = (np.asarray(y) / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, nx - 1.001); gy = np.clip(gy, 0, ny - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    return (Z[y0, x0] * (1 - fx) * (1 - fy) + Z[y0, x0 + 1] * fx * (1 - fy) + Z[y0 + 1, x0] * (1 - fx) * fy
            + Z[y0 + 1, x0 + 1] * fx * fy)


def model_z(h_m):
    return max(h_m - BASE_M, 0) * ZE * S


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; col = scn.collection


def new_obj(name, data):
    ob = bpy.data.objects.new(name, data); col.objects.link(ob); return ob


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# Monsoon Concrete (locked 2026-12-19)
SLATE, BASALT, AMBER, TEAL, OXIDE, LIME = (srgb(h) for h in ("#202D30", "#0B1215", "#D9944A", "#3C9C9A", "#C65343", "#E7E0D2"))

# ---------------- views ----------------
# cam / at: (lat, lon, height in metres above sea, real); the model height is exaggerated the same way as the ground
VIEWS = {
    # 7.2 wide: from above the Kaveri at Shivanasamudra, looking north-east up the whole climb to the city
    "wide": dict(cam=(12.235, 77.135, 4200), at=(12.66, 77.42, 700), lens=28, fstop=0.0, light="overcast"),
    # 7.2 low: lower and closer, TK Halli in front, Harohalli mid, the city on the horizon
    # check view: straight down on the whole stage (orientation, rivers, route against Google Maps)
    "low_dusk": dict(cam=(12.36, 77.17, 2300), at=(12.70, 77.44, 760), lens=32, fstop=0.0, light="dusk"),
    # 7.2 end: over Tataguni, the pipe running north into the city's lights
    "arrive": dict(cam=(12.70, 77.47, 2600), at=(12.93, 77.565, 880), lens=35, fstop=0.0, light="dusk"),
    "arrive_day": dict(cam=(12.70, 77.47, 2600), at=(12.93, 77.565, 880), lens=35, fstop=0.0, light="overcast"),
    # check view for the city: 12 km out over Tataguni's north, the pipe running into the buildings
    "arrive_close": dict(cam=(12.80, 77.50, 1500), at=(12.93, 77.57, 900), lens=35, fstop=0.0, light="overcast"),
    # Ridge & Flow wide still (kaveri_sat stage): from behind the Kaveri, south-west of Shivanasamudra, up the climb
    "sat_wide": dict(cam=(11.72, 77.16, 19000), at=(12.62, 77.46, 700), lens=30, fstop=0.0, light="overcast"),
    "top": dict(cam=(12.70, 77.4751, 300000), at=(12.6999, 77.4751, 0), lens=50, fstop=0.0, light="overcast"),
    "low": dict(cam=(12.36, 77.17, 2300), at=(12.70, 77.44, 760), lens=32, fstop=0.0, light="overcast"),
}
# 7.2 move (24 s at 24 fps): follow the pipe from the Kaveri at Shivanasamudra up the climb, past TK Halli and
# Harohalli, to Tataguni with the city ahead. Keys: (second, camera lat, lon, m above sea, target lat, lon, m).
MOVE = [(0.0, 12.235, 77.135, 4200, 12.50, 77.30, 700),
        (6.0, 12.315, 77.165, 3300, 12.60, 77.40, 760),
        (12.0, 12.47, 77.27, 2700, 12.74, 77.535, 850),
        (18.0, 12.65, 77.42, 2050, 12.90, 77.56, 900),
        (24.0, 12.80, 77.50, 1500, 12.93, 77.57, 900)]
VIEWS["move"] = dict(cam=MOVE[0][1:4], at=MOVE[0][4:7], lens=32, fstop=0.0, light="overcast")
V = VIEWS[VIEW]
FPS = 24


def at_ll(lat, lon, h_m=None, lift=0.0):
    x, y = model_xy(lat, lon)
    z = float(height_at(x, y)) if h_m is None else model_z(h_m)
    return Vector((x, y, z + lift))


campos = at_ll(*V["cam"][:2], V["cam"][2]); look = at_ll(*V["at"][:2], V["at"][2])
dirv = (look - campos).normalized()
cam = bpy.data.cameras.new("cam"); cam.lens = V["lens"]; cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 0.01; cam.clip_end = 400
camo = new_obj("ACV_cam", cam); scn.camera = camo
camo.location = campos; camo.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
if VIEW == "move":     # keyframed camera + a target empty it tracks; Bezier keys, eased at both ends
    tgt = bpy.data.objects.new("ACV_target", None); col.objects.link(tgt)
    tr = camo.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for k in MOVE:
        f = 1 + round(k[0] * FPS)
        camo.location = at_ll(k[1], k[2], k[3]); camo.keyframe_insert("location", frame=f)
        tgt.location = at_ll(k[4], k[5], k[6]); tgt.keyframe_insert("location", frame=f)
    for ob in (camo, tgt):
        for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    scn.frame_start = 1; scn.frame_end = 1 + round(MOVE[-1][0] * FPS); scn.render.fps = FPS
if V["fstop"] > 0:
    cam.dof.use_dof = True; cam.dof.aperture_fstop = V["fstop"]
    fo = bpy.data.objects.new("ACV_focus", None); col.objects.link(fo); fo.location = look; cam.dof.focus_object = fo
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = SCALE

# ---------------- terrain (one mesh, numpy straight in) + skirt ----------------
idx = np.arange(nx * ny).reshape(ny, nx)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
TABLE = -0.03
ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
top = np.stack([np.repeat(xs[None, :], ny, 0), np.repeat(ys[:, None], nx, 1), Z], -1).reshape(-1, 3)
bot = top[ring].copy(); bot[:, 2] = TABLE
verts = np.concatenate([top, bot]).astype(np.float32)
nb = len(ring); b0 = nx * ny
skirt = np.stack([ring, np.roll(ring, -1), b0 + (np.arange(nb) + 1) % nb, b0 + np.arange(nb)], -1)[:, ::-1]
faces = np.concatenate([quads, skirt]).astype(np.int32)
me = bpy.data.meshes.new("terrain")
me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
me.update(calc_edges=True)
try:
    me.shade_smooth()
except Exception:
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
terrain = new_obj("ACV_terrain", me)
u = (verts[:, 0] / S + W / 2) / W; v = (verts[:, 1] / S + Hh / 2) / Hh
uvw = me.attributes.new("uvw", "FLOAT_VECTOR", "POINT")
uvw.data.foreach_set("vector", np.stack([u, v, np.zeros_like(u)], -1).astype(np.float32).ravel())
print("terrain", nx, "x", ny, round(time.time() - T0), "s", flush=True)

# ---------------- apron: the ground carries on past the model (coarse, edge heights and colours stretched out) ----------------
AST = 600.0 * S; AW, AH = W * S * 3.2, Hh * S * 3.2
ax = np.arange(-AW, AW + AST, AST, dtype=np.float32); ay = np.arange(-AH, AH + AST, AST, dtype=np.float32)
AX, AY = np.meshgrid(ax, ay)
AZ = height_at(AX, AY).astype(np.float32) - 25 * ZE * S
fade = np.clip((np.maximum(np.abs(AX) - W * S / 2, 0) + np.maximum(np.abs(AY) - Hh * S / 2, 0)) / (30000 * S), 0, 1)
AZ = AZ * (1 - fade) + float(np.median(Z)) * fade        # far away the ground settles to the plateau's typical height
any_, anx = AX.shape
aidx = np.arange(anx * any_).reshape(any_, anx)
aq = np.stack([aidx[:-1, :-1], aidx[:-1, 1:], aidx[1:, 1:], aidx[1:, :-1]], -1).reshape(-1, 4)
cx_ = AX[:-1, :-1] + AST / 2; cy_ = AY[:-1, :-1] + AST / 2
hole = ((np.abs(cx_) < W * S / 2 - AST) & (np.abs(cy_) < Hh * S / 2 - AST)).ravel()
aq = aq[~hole]
av = np.stack([AX.ravel(), AY.ravel(), AZ.ravel()], -1).astype(np.float32)
ame = bpy.data.meshes.new("apron")
ame.vertices.add(len(av)); ame.vertices.foreach_set("co", av.ravel())
ame.loops.add(aq.size); ame.loops.foreach_set("vertex_index", aq.astype(np.int32).ravel())
ame.polygons.add(len(aq)); ame.polygons.foreach_set("loop_start", np.arange(0, aq.size, 4, dtype=np.int32))
ame.update(calc_edges=True)
try:
    ame.shade_smooth()
except Exception:
    pass
apron_ob = new_obj("ACV_apron", ame)
au = np.clip((av[:, 0] / S + W / 2) / W, 0, 1); avv = np.clip((av[:, 1] / S + Hh / 2) / Hh, 0, 1)
auv = ame.attributes.new("uvw", "FLOAT_VECTOR", "POINT")
auv.data.foreach_set("vector", np.stack([au, avv, np.zeros_like(au)], -1).astype(np.float32).ravel())

# ---------------- land material ----------------
m = bpy.data.materials.new("ACV_land"); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
bsdf = N["Principled BSDF"]
att = N.new("ShaderNodeAttribute"); att.attribute_name = "uvw"
tcol = N.new("ShaderNodeTexImage"); tcol.image = bpy.data.images.load(os.path.join(IN, "land_sat.jpg" if SAT else "land_col.jpg")); tcol.interpolation = "Cubic"
tmask = N.new("ShaderNodeTexImage"); tmask.image = bpy.data.images.load(os.path.join(IN, "land_mask.png"))
tmask.image.colorspace_settings.name = "Non-Color"; tmask.interpolation = "Cubic"
for t in (tcol, tmask):
    t.extension = "EXTEND"; L.new(att.outputs["Vector"], t.inputs["Vector"])
sep = N.new("ShaderNodeSeparateColor"); L.new(tmask.outputs["Color"], sep.inputs["Color"])     # R water, G built, B trees
# steep slopes: bare slate rock
geo = N.new("ShaderNodeNewGeometry"); sxyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sxyz.inputs[0])
slope = N.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value = 0.62; slope.inputs["From Max"].default_value = 0.86
slope.inputs["To Min"].default_value = 0.0 if SAT else 0.55; slope.inputs["To Max"].default_value = 0.0
L.new(sxyz.outputs["Z"], slope.inputs["Value"])
rock = N.new("ShaderNodeMix"); rock.data_type = "RGBA"; rock.inputs[7].default_value = (*srgb("#3A3C38"), 1)
hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.0 if SAT else 1.3; hsv.inputs["Value"].default_value = 1.0 if SAT else 1.08
L.new(tcol.outputs["Color"], hsv.inputs["Color"]); L.new(hsv.outputs["Color"], rock.inputs[6]); L.new(slope.outputs["Result"], rock.inputs[0])
# water: deep reservoir teal, glossy
wmr = N.new("ShaderNodeMapRange"); wmr.inputs["From Min"].default_value = 0.35; wmr.inputs["From Max"].default_value = 0.65
L.new(sep.outputs[0], wmr.inputs["Value"])
wat = N.new("ShaderNodeMix"); wat.data_type = "RGBA"; wat.inputs[7].default_value = (*srgb("#17474A"), 1)
L.new(rock.outputs[2], wat.inputs[6]); L.new(wmr.outputs["Result"], wat.inputs[0])
L.new(wat.outputs[2], bsdf.inputs["Base Color"])
rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.82; rr.inputs["To Max"].default_value = 0.10
L.new(wmr.outputs["Result"], rr.inputs["Value"]); L.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
bsdf.inputs["Specular IOR Level"].default_value = 0.35
# built-up: sodium-amber points of light (a sparse dot pattern inside the built-up mask)
tc = N.new("ShaderNodeTexCoord")
dots = N.new("ShaderNodeTexVoronoi"); dots.inputs["Scale"].default_value = 2600; dots.inputs["Randomness"].default_value = 1.0
L.new(tc.outputs["Object"], dots.inputs["Vector"])
dmr = N.new("ShaderNodeMapRange"); dmr.inputs["From Min"].default_value = 0.10; dmr.inputs["From Max"].default_value = 0.0
L.new(dots.outputs["Distance"], dmr.inputs["Value"])
glow = N.new("ShaderNodeMath"); glow.operation = "MULTIPLY"; L.new(dmr.outputs["Result"], glow.inputs[0]); L.new(sep.outputs[1], glow.inputs[1])
city = N.new("ShaderNodeValue"); city.label = "CityGlow"; city.outputs[0].default_value = 0.0 if SAT else {"overcast": 7.0, "dusk": 70.0}.get(V["light"], 2.5)
glow2 = N.new("ShaderNodeMath"); glow2.operation = "MULTIPLY"; L.new(glow.outputs[0], glow2.inputs[0]); L.new(city.outputs[0], glow2.inputs[1])
bsdf.inputs["Emission Color"].default_value = (*AMBER, 1)
L.new(glow2.outputs[0], bsdf.inputs["Emission Strength"])
# surface grain: fine noise bump everywhere, rougher canopy over trees
n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 900; n1.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], n1.inputs["Vector"])
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5200; n2.inputs["Detail"].default_value = 3
L.new(tc.outputs["Object"], n2.inputs["Vector"])
can = N.new("ShaderNodeMath"); can.operation = "MULTIPLY"; L.new(n2.outputs["Fac"], can.inputs[0]); L.new(sep.outputs[2], can.inputs[1])
b1 = N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.15; b1.inputs["Distance"].default_value = 0.0008
L.new(n1.outputs["Fac"], b1.inputs["Height"])
b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.45; b2.inputs["Distance"].default_value = 0.0003
L.new(can.outputs[0], b2.inputs["Height"]); L.new(b1.outputs["Normal"], b2.inputs["Normal"])
L.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
terrain.data.materials.append(m)
# apron: the image's edge pixels stretched out make streaks, so it gets the land's typical colour, mottled, instead
ma = bpy.data.materials.new("ACV_apron"); ma.use_nodes = True; an = ma.node_tree.nodes; al = ma.node_tree.links
ab = an["Principled BSDF"]; ab.inputs["Roughness"].default_value = 0.85
atc = an.new("ShaderNodeTexCoord"); anz = an.new("ShaderNodeTexNoise"); anz.inputs["Scale"].default_value = 60; anz.inputs["Detail"].default_value = 8
al.new(atc.outputs["Object"], anz.inputs["Vector"])
ar = an.new("ShaderNodeValToRGB"); A0, A1 = ("#4E4A3A", "#7A6A55") if SAT else ("#34453A", "#5A6450")
ar.color_ramp.elements[0].color = (*srgb(A0), 1); ar.color_ramp.elements[1].color = (*srgb(A1), 1)
ar.color_ramp.elements[0].position = 0.35; ar.color_ramp.elements[1].position = 0.65
al.new(anz.outputs["Fac"], ar.inputs["Fac"]); al.new(ar.outputs["Color"], ab.inputs["Base Color"])
apron_ob.data.materials.append(ma)


def flat_mat(name, color, rough=0.6, emit=None, strength=0.0):
    mm = bpy.data.materials.new(name); mm.use_nodes = True
    b = mm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    return mm


# ---------------- draped lines: rivers, the pipeline ----------------
def drape(xy_m, step_m=60.0):
    pts = np.array(xy_m, np.float64); out = []
    for p0, p1 in zip(pts[:-1], pts[1:]):
        k = max(1, int(np.linalg.norm(p1 - p0) / step_m))
        for i in range(k):
            out.append(p0 + (p1 - p0) * i / k)
    out.append(pts[-1]); out = np.array(out) * S
    inside = (np.abs(out[:, 0]) < W * S / 2 - 0.01) & (np.abs(out[:, 1]) < Hh * S / 2 - 0.01)
    return out[inside], height_at(out[inside, 0], out[inside, 1])


def curve_obj(name, lines, radius_m, material, lift_m, step_m=60.0):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius_m * S; cu.bevel_resolution = 2
    nseg = 0
    for xy in lines:
        p, z = drape(xy, step_m)
        if len(p) < 2:
            continue
        sp = cu.splines.new("POLY"); sp.points.add(len(p) - 1)
        for i, (q, zz) in enumerate(zip(p, z)):
            sp.points[i].co = (q[0], q[1], zz + lift_m * ZE * S, 1)
        nseg += 1
    ob = new_obj(name, cu); cu.materials.append(material); return ob, nseg


m_river = flat_mat("ACV_river", srgb("#1E5A5C"), 0.08)
if not PLATE:
    curve_obj("ACV_rivers", [r["xy"] for r in vec["rivers"]], 55, m_river, -6)
m_pipe = flat_mat("ACV_pipeline", TEAL, 0.4, emit=TEAL, strength=14.0)
pipe_lines = [p["xy"] for p in vec["pipeline"]] + [c["xy"] for c in vec["canals"] if c["kind"] == "waterway=canal"]
_, npipe = curve_obj("ACV_pipeline", pipe_lines, PIPE_R, m_pipe, 30, step_m=45) if not PLATE else (None, 0)
print("pipeline segments", npipe, flush=True)

# ---------------- the city: Microsoft footprints as prisms (inputs/buildings.npz, prep_stage_buildings.py) ----------------
BEX = float(os.environ.get("BLR_BLD_EX", "1.0"))     # extra height on top of the relief exaggeration
bpath = os.path.join(IN, "buildings.npz")
if os.path.exists(bpath) and os.environ.get("BLR_NO_CITY") != "1":
    Bd = np.load(bpath)
    rsb = Bd["ring_start"].astype(np.int64); cnt = np.diff(rsb); nbld = len(cnt); P = int(rsb[-1])
    own = np.repeat(np.arange(nbld), cnt)
    off = Bd["off"].astype(np.float32) / 10.0
    bx = (Bd["cx"][own] + off[:, 0]) * S; by = (Bd["cy"][own] + off[:, 1]) * S
    g0 = height_at(Bd["cx"] * S, Bd["cy"] * S).astype(np.float32)
    topz = g0 + Bd["h"].astype(np.float32) * ZE * BEX * S; botz = g0 - 4 * ZE * S
    bv = np.concatenate([np.stack([bx, by, topz[own]], -1), np.stack([bx, by, botz[own]], -1)]).astype(np.float32)
    k_in = np.arange(P) - rsb[own]; nxt = rsb[own] + (k_in + 1) % cnt[own]
    wl = np.stack([np.arange(P), nxt, P + nxt, P + np.arange(P)], -1).ravel()
    loops = np.concatenate([wl, np.arange(P)]).astype(np.int32)                  # walls, then one roof n-gon each
    lstart = np.concatenate([np.arange(0, 4 * P, 4), 4 * P + rsb[:-1]]).astype(np.int32)
    bme = bpy.data.meshes.new("city")
    bme.vertices.add(len(bv)); bme.vertices.foreach_set("co", bv.ravel())
    bme.loops.add(len(loops)); bme.loops.foreach_set("vertex_index", loops)
    bme.polygons.add(len(lstart)); bme.polygons.foreach_set("loop_start", lstart)
    bme.update(calc_edges=True)
    lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    wc = lin(Bd["wall"].astype(np.float32) / 255) * 0.82; rc = lin(Bd["roof"].astype(np.float32) / 255)
    fc = np.concatenate([wc[own], rc]); fc = np.concatenate([fc, np.ones((len(fc), 1))], 1).astype(np.float32)
    ca = bme.color_attributes.new("bcol", "FLOAT_COLOR", "FACE"); ca.data.foreach_set("color", fc.ravel())
    city_ob = new_obj("ACV_city", bme)
    mc = bpy.data.materials.new("ACV_city"); mc.use_nodes = True; cn = mc.node_tree.nodes
    ca_n = cn.new("ShaderNodeAttribute"); ca_n.attribute_name = "bcol"
    cb = cn["Principled BSDF"]; mc.node_tree.links.new(ca_n.outputs["Color"], cb.inputs["Base Color"])
    cb.inputs["Roughness"].default_value = 0.85
    if V["light"] == "dusk":
        cb.inputs["Emission Color"].default_value = (*AMBER, 1); cb.inputs["Emission Strength"].default_value = 0.0
    bme.materials.append(mc)
    print("city", nbld, "buildings", len(lstart), "faces", round(time.time() - T0), "s", flush=True)

# ---------------- stations: small beacons on the real works ----------------
m_beacon = flat_mat("ACV_beacon", LIME, 0.3, emit=TEAL, strength=25.0)
bcn = bpy.data.meshes.new("beacon"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
bm.to_mesh(bcn); bm.free(); bcn.materials.append(m_beacon)
for s in vec["places"]:
    if PLATE or s["kind"] != "station" or s["name"] in ("Shiva Balancing Reservoir", "Netkal Balancing Reservoir"):
        continue
    o = new_obj("ACV_beacon_" + s["name"], bcn); x, y = model_xy(s["lat"], s["lon"])
    o.location = (x, y, float(height_at(x, y)) + 50 * ZE * S); o.scale = (BEACON_R * S,) * 3

# ---------------- table, light, haze ----------------
HOR, ZEN = ("#A7B1AF", "#56676C") if V["light"] == "overcast" else ("#6E625A", "#24333B")
tb = bpy.data.meshes.new("table"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=140)
bm.to_mesh(tb); bm.free(); table = new_obj("ACV_table", tb); table.location.z = TABLE
table.data.materials.append(flat_mat("ACV_table", srgb("#45513F"), 0.9))   # the ground carries on past the model, lost in haze
sun = bpy.data.lights.new("sun", "SUN"); so = new_obj("ACV_sun", sun)
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
if V["light"] == "overcast":     # Ch 7: soft, diffused, topographic relief (look board frame 3), a hot pale sky
    az_s, el_s = 255.0, 14.0          # low western sun through high cloud: soft, but the relief reads
    sun.energy = 4.2; sun.color = (1.0, 0.92, 0.82); sun.angle = math.radians(12)
    bg.inputs["Strength"].default_value = 1.0
else:                            # dusk: sodium city, slate sky
    az_s, el_s = 265.0, 6.0
    sun.energy = 2.2; sun.color = (1.0, 0.62, 0.38); sun.angle = math.radians(6)
    bg.inputs["Color"].default_value = (*srgb("#2A3940"), 1); bg.inputs["Strength"].default_value = 0.55
# sky: pale at the horizon (matches the haze, so the model's far edge dissolves), slate overhead
wn = world.node_tree.nodes; wl = world.node_tree.links
wtc = wn.new("ShaderNodeTexCoord"); wsep = wn.new("ShaderNodeSeparateXYZ"); wl.new(wtc.outputs["Generated"], wsep.inputs[0])
wmr = wn.new("ShaderNodeMapRange"); wmr.inputs["From Min"].default_value = 0.0; wmr.inputs["From Max"].default_value = 0.45
wl.new(wsep.outputs["Z"], wmr.inputs["Value"])
wmix = wn.new("ShaderNodeMix"); wmix.data_type = "RGBA"
hor, zen = HOR, ZEN
wmix.inputs[6].default_value = (*srgb(hor), 1); wmix.inputs[7].default_value = (*srgb(zen), 1)
wl.new(wmr.outputs["Result"], wmix.inputs[0]); wl.new(wmix.outputs[2], bg.inputs["Color"])
so.rotation_euler = (math.radians(90 - el_s), 0, math.radians(-((az_s + 180) % 360)))
# haze: a slab of thin volume over the model, thicker near the ground (a world volume would swallow the sun)
hz = bpy.data.meshes.new("haze"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(hz); bm.free()
haze = new_obj("ACV_haze", hz); top_z = model_z(2600)
haze.scale = (300, 300, top_z - TABLE); haze.location = (0, 0, (top_z + TABLE) / 2)
mh = bpy.data.materials.new("ACV_haze"); mh.use_nodes = True; hn = mh.node_tree.nodes; hl = mh.node_tree.links
hn.remove(hn["Principled BSDF"])
# aerial perspective: absorption + emission of the horizon colour, so far ground fades exactly into the sky's horizon
HOR, ZEN = ("#A7B1AF", "#56676C") if V["light"] == "overcast" else ("#6E625A", "#24333B")
htc = hn.new("ShaderNodeTexCoord"); hsep = hn.new("ShaderNodeSeparateXYZ"); hl.new(htc.outputs["Generated"], hsep.inputs[0])
hmr = hn.new("ShaderNodeMapRange"); hmr.inputs["To Min"].default_value = 1.0; hmr.inputs["To Max"].default_value = 0.0
hmr.interpolation_type = "SMOOTHERSTEP"; hl.new(hsep.outputs["Z"], hmr.inputs["Value"])
HAZE = {"overcast": 0.12, "dusk": 0.05}.get(V["light"], 0.2)
dens = hn.new("ShaderNodeMath"); dens.operation = "MULTIPLY"; dens.inputs[1].default_value = HAZE
hl.new(hmr.outputs["Result"], dens.inputs[0])
absn = hn.new("ShaderNodeVolumeAbsorption"); absn.inputs["Color"].default_value = (0, 0, 0, 1)
hl.new(dens.outputs[0], absn.inputs["Density"])
emi = hn.new("ShaderNodeEmission"); emi.inputs["Color"].default_value = (*srgb(HOR), 1)
hl.new(dens.outputs[0], emi.inputs["Strength"])
add = hn.new("ShaderNodeAddShader"); hl.new(absn.outputs[0], add.inputs[0]); hl.new(emi.outputs[0], add.inputs[1])
hl.new(add.outputs[0], hn["Material Output"].inputs["Volume"])
haze.data.materials.append(mh)

# ---------------- render ----------------
scn.render.engine = "CYCLES"; c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 4
c.volume_step_rate = 4.0
if os.environ.get("BLR_GPU") == "1":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind_ = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind_; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind_
    c.device = "GPU"
else:
    c.device = "CPU"
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.filepath = OUT; os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.context.view_layer.update()

# ---------------- overlay points (1920x1080): stations, places, the route ----------------
RW, RH = 1920, 1080


def screen(p3):
    vv = world_to_camera_view(scn, camo, p3); dd = p3 - campos
    hit, *_ = terrain.ray_cast(campos, dd.normalized(), distance=dd.length - 0.004)
    return [round(vv.x * RW, 1), round((1 - vv.y) * RH, 1), int(vv.z > 0 and not hit)]


def overlay_now():
    o = {"pins": {}, "route": []}
    for s_ in vec["places"]:
        o["pins"][s_["name"]] = screen(at_ll(s_["lat"], s_["lon"], lift=80 * ZE * S))
    for xy in pipe_lines:
        p, z = drape(xy, 400 if VIEW != "move" else 1200)
        o["route"].append([screen(Vector((q[0], q[1], zz + 40 * ZE * S))) for q, zz in zip(p, z)])
    o["rivers"] = []
    for r in vec["rivers"]:
        p, z = drape(r["xy"], 300 if VIEW != "move" else 1200)
        o["rivers"].append({"name": r.get("name", ""), "pts": [screen(Vector((q[0], q[1], zz + 10 * ZE * S))) for q, zz in zip(p, z)]})
    if SAT:    # main roads for thin grey overlay lines (Ridge & Flow)
        o["roads"] = []
        for k, v in vec["roads"].items():
            for r in v:
                xy = r["xy"] if isinstance(r, dict) else r
                p, z = drape(xy, 400)
                o["roads"].append({"kind": k, "name": r.get("name", "") if isinstance(r, dict) else "",
                                   "pts": [screen(Vector((q[0], q[1], zz + 10 * ZE * S))) for q, zz in zip(p, z)]})
    return o


ov_path = os.path.splitext(OUT)[0].replace("#", "") + "_overlay.json"
if VIEW == "move":    # one entry per frame, for HyperFrames labels that ride the move
    ov = {"stage": STAGE, "view": VIEW, "res": [RW, RH], "fps": FPS, "frames": []}
    if not os.path.exists(ov_path):
        for f in range(scn.frame_start, scn.frame_end + 1):
            scn.frame_set(f); campos = camo.matrix_world.translation.copy(); ov["frames"].append(overlay_now())
        json.dump(ov, open(ov_path, "w"))
    scn.frame_set(scn.frame_start)
else:
    ov = {"stage": STAGE, "view": VIEW, "res": [RW, RH], **overlay_now()}
    json.dump(ov, open(ov_path, "w"))
    print("pins", ov["pins"], flush=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, STAGE, f"blr_{STAGE}_stage_v1.blend"), compress=True)
print("built in", round(time.time() - T0), "s", flush=True)
if VIEW == "move":
    # BLR_FRAMES: "all" (the whole move, skipping frames already on disk) or a list "1,145,289" for checks.
    # OUT is a frame pattern like .../f_####.png
    fr = os.environ.get("BLR_FRAMES", "1,145,289,433,577")
    scn.render.use_overwrite = False; scn.render.use_placeholder = True
    if fr == "all":
        scn.render.filepath = OUT; bpy.ops.render.render(animation=True)
    else:
        for f in [int(x) for x in fr.split(",")]:
            scn.frame_set(f); scn.render.filepath = OUT.replace("####", f"{f:04d}"); bpy.ops.render.render(write_still=True)
            print("frame", f, round(time.time() - T0), "s", flush=True)
else:
    bpy.ops.render.render(write_still=True)
print("DONE", OUT, "total", round(time.time() - T0), "s", flush=True)
