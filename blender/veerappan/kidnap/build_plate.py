"""Veerappan CH10 (kidnap route): builds one camera plate on the regional clay stage and saves it as a .blend.

  blender -b --factory-startup --python build_plate.py -- <PLATE> [out.blend] [samples]

PLATE is a key of plates.PLATES (camera move, light, length). Same clay, trees, fields, houses and roads as
build_region_clay.py (the S10 demo) and the CH01 model; trees are planted only where this plate's camera looks
at some point of its move. Renders and tracks: render_plate.py on the saved file. Nothing is rendered here.
"""
import bpy, bmesh, json, math, os, sys, random, time
T0 = time.time()
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plates as PL
DATA = PL.DATA_DIR          # data/ or data_east/ (plates K06+, 2026-12-19)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PLATE = argv[0]
OUTB = argv[1] if len(argv) > 1 else os.path.join(HERE, "plates", PLATE + ".blend")
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
P = PL.PLATES[PLATE]
S = 1 / 5000.0      # model scale, as CH01: 1 m real = 0.2 mm
ZE = 1.6            # vertical exaggeration, as CH01
random.seed(7); rng = np.random.default_rng(7)

d = np.load(os.path.join(DATA, "region_grid.npz"))
vec = json.load(open(os.path.join(DATA, "region_vectors.json")))
g = vec["grid"]
H0 = d["height"]; HMIN = float(H0.min())
water = d["water"]; field = d["field"]
ny, nx = H0.shape
W, Hh = g["w"], g["h"]
xs = np.linspace(-W / 2, W / 2, nx) * S
ys = np.linspace(-Hh / 2, Hh / 2, ny) * S
Z = (H0 - HMIN) * ZE * S


def model_xy(lat, lon):
    return (lon - g["clon"]) * g["mx"] * S, (lat - g["clat"]) * g["my"] * S


def height_at(x, y):
    gx = (np.asarray(x) / S + W / 2) / g["step"]; gy = (np.asarray(y) / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, nx - 1.001); gy = np.clip(gy, 0, ny - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy) + H0[y0 + 1, x0] * (1 - fx) * fy + H0[y0 + 1, x0 + 1] * fx * fy)
    return (h - HMIN) * ZE * S


def mask_at(m, x, y):
    gx = np.clip(((x / S + W / 2) / g["step"]).astype(int), 0, m.shape[1] - 1)
    gy = np.clip(((y / S + Hh / 2) / g["step"]).astype(int), 0, m.shape[0] - 1)
    return m[gy, gx]


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection


def new_obj(name, me):
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob


def mat(name, color, rough=0.75, spec=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    return m


# ---------------- camera first (trees are planted only where it looks during the move) ----------------
NF = P["frames"]
cam = bpy.data.cameras.new("cam"); cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 0.05; cam.clip_end = 100
camo = new_obj("ACV_cam", cam); scn.camera = camo
look_e = bpy.data.objects.new("ACV_look", None); col.objects.link(look_e)
focus = bpy.data.objects.new("ACV_focus", None); col.objects.link(focus)
tc_ = camo.constraints.new("TRACK_TO"); tc_.target = look_e; tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
cam.dof.use_dof = True; cam.dof.aperture_fstop = P["fstop"]; cam.dof.focus_object = focus
for f in range(1, NF + 1):
    pos, lk, lens, az_, tilt_ = PL.camera(PLATE, f, height_at)
    camo.location = Vector(pos); look_e.location = Vector(lk); focus.location = Vector(lk); cam.lens = lens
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
scn["acv_plate"] = PLATE
bpy.context.view_layer.update()

# where the frame meets the ground over the whole move (every 12th frame, grown 12 %), as a raster mask on the model
MR = 1400
FPM = np.zeros((MR, MR), bool)
_gx = (np.arange(MR) / (MR - 1) - 0.5) * W * S          # model x of each mask column
_gy = (0.5 - np.arange(MR) / (MR - 1)) * Hh * S         # model y of each mask row (north at the top)
_fps = []
for f in sorted(set(list(range(1, NF + 1, 12)) + [NF])):
    q = PL.footprint(PLATE, f, height_at, grow=1.12, z=0.0); _fps.append(q)
    c0_ = np.clip(np.searchsorted(_gx, q[:, 0].min()) - 1, 0, MR - 1); c1_ = np.clip(np.searchsorted(_gx, q[:, 0].max()) + 1, 0, MR)
    r0_ = np.clip(np.searchsorted(-_gy, -q[:, 1].max()) - 1, 0, MR - 1); r1_ = np.clip(np.searchsorted(-_gy, -q[:, 1].min()) + 1, 0, MR)
    X, Y = np.meshgrid(_gx[c0_:c1_], _gy[r0_:r1_])
    inside = np.ones(X.shape, bool); sgn = None
    for i in range(4):                                   # convex quad: same side of all four edges
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]
        cr_ = (x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)
        sgn = np.sign(cr_.sum()) if sgn is None else sgn
        inside &= (cr_ * np.sign((x1 - x0) * (q[(i + 2) % 4][1] - y0) - (y1 - y0) * (q[(i + 2) % 4][0] - x0))) >= 0
    FPM[r0_:r1_, c0_:c1_] |= inside
print("footprint mask", round(FPM.mean() * 100, 1), "% of the model", flush=True)
fp = np.concatenate(_fps)


def in_fp(x, y):
    gx = np.clip(((np.asarray(x) / (W * S) + 0.5) * (MR - 1)).astype(int), 0, MR - 1)
    gy = np.clip(((0.5 - np.asarray(y) / (Hh * S)) * (MR - 1)).astype(int), 0, MR - 1)
    return FPM[gy, gx]


# ---------------- terrain block (numpy straight into the mesh) ----------------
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
try:
    me.shade_smooth()
except Exception:
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
terrain = new_obj("ACV_terrain", me)


def soft(m):
    a_ = m.astype(np.float32); k = np.ones(3) / 3
    a_ = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, a_)
    return np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, a_)


cw = np.concatenate([soft(water).ravel(), np.zeros(nb)]); cf = np.concatenate([soft(field).ravel(), np.zeros(nb)])
# blue = green irrigated farmland (east stage only, from the satellite; the west stage has none, so it renders as before)
cg = np.concatenate([(d["green"].astype(np.float32) / 255).ravel(), np.zeros(nb)]) if "green" in d.files else np.zeros_like(cw)
ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", np.stack([cw, cf, cg, np.ones_like(cw)], -1).astype(np.float32).ravel())

# ---------------- clay material: identical to CH01 (build_clay_forest.py) ----------------
m_clay = bpy.data.materials.new("ACV_clay"); m_clay.use_nodes = True
nt = m_clay.node_tree; N = nt.nodes; L = nt.links
bsdf = N["Principled BSDF"]
att = N.new("ShaderNodeAttribute"); att.attribute_name = "mask"
sep = N.new("ShaderNodeSeparateColor"); L.new(att.outputs["Color"], sep.inputs["Color"])
mix1 = N.new("ShaderNodeMix"); mix1.data_type = "RGBA"
mix1.inputs[6].default_value = (0.47, 0.48, 0.40, 1)
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420
vsep = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], vsep.inputs["Color"])
mixf = N.new("ShaderNodeMix"); mixf.data_type = "RGBA"
mixf.inputs[6].default_value = (0.62, 0.53, 0.40, 1); mixf.inputs[7].default_value = (0.74, 0.68, 0.56, 1)
L.new(vsep.outputs[0], mixf.inputs[0]); L.new(mixf.outputs[2], mix1.inputs[7])
L.new(sep.outputs[1], mix1.inputs[0])
mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"
mix2.inputs[7].default_value = (0.10, 0.26, 0.40, 1)
geo = N.new("ShaderNodeNewGeometry"); sxyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sxyz.inputs[0])
slope = N.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value = 0.80; slope.inputs["From Max"].default_value = 0.93
slope.inputs["To Min"].default_value = 1.0; slope.inputs["To Max"].default_value = 0.0
L.new(sxyz.outputs["Z"], slope.inputs["Value"])
mixr = N.new("ShaderNodeMix"); mixr.data_type = "RGBA"; mixr.inputs[7].default_value = (0.50, 0.46, 0.41, 1)
L.new(mix1.outputs[2], mixr.inputs[6]); L.new(slope.outputs["Result"], mixr.inputs[0])
pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 14; pn.inputs["Detail"].default_value = 5
mixv = N.new("ShaderNodeMix"); mixv.data_type = "RGBA"; mixv.blend_type = "MULTIPLY"
mixv.inputs[7].default_value = (0.80, 0.80, 0.78, 1)
L.new(mixr.outputs[2], mixv.inputs[6]); L.new(pn.outputs["Fac"], mixv.inputs[0])
L.new(mixv.outputs[2], mix2.inputs[6]); L.new(sep.outputs[0], mix2.inputs[0])
L.new(mix2.outputs[2], bsdf.inputs["Base Color"])
rmix = N.new("ShaderNodeMapRange"); rmix.inputs["To Min"].default_value = 0.78; rmix.inputs["To Max"].default_value = 0.18
L.new(sep.outputs[0], rmix.inputs["Value"]); L.new(rmix.outputs["Result"], bsdf.inputs["Roughness"])
bsdf.inputs["Specular IOR Level"].default_value = 0.35
noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 900; noi.inputs["Detail"].default_value = 6
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0005
L.new(noi.outputs["Fac"], bump.inputs["Height"])
en = N.new("ShaderNodeTexNoise"); en.inputs["Scale"].default_value = 160; en.inputs["Detail"].default_value = 8; en.inputs["Roughness"].default_value = 0.65
bump2 = N.new("ShaderNodeBump"); bump2.inputs["Strength"].default_value = 0.25; bump2.inputs["Distance"].default_value = 0.002
L.new(en.outputs["Fac"], bump2.inputs["Height"]); L.new(bump.outputs["Normal"], bump2.inputs["Normal"])
L.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
terrain.data.materials.append(m_clay)

# field detail pass: identical to CH01 (shots.py detail_fields): plots, furrows, bunds
tc = N.new("ShaderNodeTexCoord")
pv = N.new("ShaderNodeTexVoronoi"); pv.inputs["Scale"].default_value = 95; pv.feature = "F1"; pv.inputs["Randomness"].default_value = 0.85
L.new(tc.outputs["Object"], pv.inputs["Vector"])
pe = N.new("ShaderNodeTexVoronoi"); pe.feature = "DISTANCE_TO_EDGE"; pe.inputs["Scale"].default_value = 95; pe.inputs["Randomness"].default_value = 0.85
L.new(tc.outputs["Object"], pe.inputs["Vector"])
pr = N.new("ShaderNodeValToRGB"); cr = pr.color_ramp; cr.interpolation = "CONSTANT"
cols = [(0.0, (0.47, 0.31, 0.20)), (0.22, (0.66, 0.58, 0.38)), (0.42, (0.36, 0.42, 0.20)),
        (0.58, (0.72, 0.66, 0.53)), (0.78, (0.56, 0.45, 0.31)), (0.90, (0.44, 0.47, 0.27))]
cr.elements[0].position, cr.elements[0].color = cols[0][0], (*cols[0][1], 1)
cr.elements[1].position, cr.elements[1].color = cols[-1][0], (*cols[-1][1], 1)
for pos_, c in cols[1:-1]:
    e = cr.elements.new(pos_); e.color = (*c, 1)
ps = N.new("ShaderNodeSeparateColor"); L.new(pv.outputs["Color"], ps.inputs["Color"]); L.new(ps.outputs[0], pr.inputs["Fac"])
wave = N.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 1400; wave.inputs["Distortion"].default_value = 1.5
wave.wave_profile = "SIN"; L.new(tc.outputs["Object"], wave.inputs["Vector"])
fur = N.new("ShaderNodeMix"); fur.data_type = "RGBA"; fur.blend_type = "MULTIPLY"; fur.inputs[7].default_value = (0.86, 0.84, 0.80, 1)
fmr = N.new("ShaderNodeMapRange"); fmr.inputs["To Min"].default_value = 0.0; fmr.inputs["To Max"].default_value = 0.55
L.new(wave.outputs["Fac"], fmr.inputs["Value"]); L.new(fmr.outputs["Result"], fur.inputs[0]); L.new(pr.outputs["Color"], fur.inputs[6])
bmr = N.new("ShaderNodeMapRange"); bmr.inputs["From Min"].default_value = 0.0; bmr.inputs["From Max"].default_value = 0.035
bmr.inputs["To Min"].default_value = 1.0; bmr.inputs["To Max"].default_value = 0.0
L.new(pe.outputs["Distance"], bmr.inputs["Value"])
bund = N.new("ShaderNodeMix"); bund.data_type = "RGBA"; bund.inputs[7].default_value = (0.34, 0.30, 0.22, 1)
L.new(fur.outputs[2], bund.inputs[6]); L.new(bmr.outputs["Result"], bund.inputs[0])
# green irrigated farmland: the same plots, recoloured with crop greens (paddy, cane, banana, coconut) and a little fallow
gr = N.new("ShaderNodeValToRGB"); gcr = gr.color_ramp; gcr.interpolation = "CONSTANT"
gcols = [(0.0, (0.26, 0.36, 0.14)), (0.18, (0.36, 0.46, 0.18)), (0.36, (0.20, 0.31, 0.12)), (0.52, (0.44, 0.50, 0.24)),
         (0.66, (0.30, 0.40, 0.16)), (0.82, (0.55, 0.48, 0.32)), (0.92, (0.23, 0.34, 0.13))]
gcr.elements[0].position, gcr.elements[0].color = gcols[0][0], (*gcols[0][1], 1)
gcr.elements[1].position, gcr.elements[1].color = gcols[-1][0], (*gcols[-1][1], 1)
for pos_, c in gcols[1:-1]:
    e = gcr.elements.new(pos_); e.color = (*c, 1)
L.new(ps.outputs[0], gr.inputs["Fac"])
gfur = N.new("ShaderNodeMix"); gfur.data_type = "RGBA"; gfur.blend_type = "MULTIPLY"; gfur.inputs[7].default_value = (0.90, 0.90, 0.86, 1)
L.new(fmr.outputs["Result"], gfur.inputs[0]); L.new(gr.outputs["Color"], gfur.inputs[6])
gmix = N.new("ShaderNodeMix"); gmix.data_type = "RGBA"
L.new(bund.outputs[2], gmix.inputs[6]); L.new(gfur.outputs[2], gmix.inputs[7]); L.new(sep.outputs[2], gmix.inputs[0])
gbund = N.new("ShaderNodeMix"); gbund.data_type = "RGBA"; gbund.inputs[7].default_value = (0.20, 0.24, 0.12, 1)
L.new(gmix.outputs[2], gbund.inputs[6]); L.new(bmr.outputs["Result"], gbund.inputs[0])
gsel = N.new("ShaderNodeMath"); gsel.operation = "MULTIPLY"; L.new(sep.outputs[2], gsel.inputs[0]); gsel.inputs[1].default_value = 1.0
fin = N.new("ShaderNodeMix"); fin.data_type = "RGBA"
L.new(gmix.outputs[2], fin.inputs[6]); L.new(gbund.outputs[2], fin.inputs[7]); L.new(gsel.outputs[0], fin.inputs[0])
L.new(fin.outputs[2], mix1.inputs[7])

# ---------------- trees: as CH01 (4 kinds, random size / turn / colour, clumped), only where the camera looks ----------------
def blob(parts, name, squash=0.85, sub=2):
    bm = bmesh.new()
    for cx, cy, cz, r in parts:
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        for v in tmp.verts:
            n_ = random.uniform(0.9, 1.1); v.co = Vector((cx + v.co.x * n_, cy + v.co.y * n_, cz + v.co.z * squash * n_))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= zmin + 0.08
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    for p in m.polygons: p.use_smooth = True
    return m


m_tree = bpy.data.materials.new("ACV_tree"); m_tree.use_nodes = True
tn = m_tree.node_tree; TB = tn.nodes["Principled BSDF"]
oi = tn.nodes.new("ShaderNodeObjectInfo"); ramp = tn.nodes.new("ShaderNodeValToRGB")
cr = ramp.color_ramp; cr.interpolation = "LINEAR"
stops = [(0.0, (0.06, 0.18, 0.06)), (0.35, (0.11, 0.27, 0.08)), (0.65, (0.18, 0.31, 0.10)), (0.85, (0.26, 0.31, 0.12)), (1.0, (0.33, 0.29, 0.15))]
cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
for pos_, c in stops[1:-1]:
    e = cr.elements.new(pos_); e.color = (*c, 1)
tn.links.new(oi.outputs["Random"], ramp.inputs["Fac"]); tn.links.new(ramp.outputs["Color"], TB.inputs["Base Color"])
TB.inputs["Roughness"].default_value = 0.85; TB.inputs["Specular IOR Level"].default_value = 0.2
tl_n = tn.nodes.new("ShaderNodeTexNoise"); tl_n.inputs["Scale"].default_value = 6000; tl_n.inputs["Detail"].default_value = 4
tb_b = tn.nodes.new("ShaderNodeBump"); tb_b.inputs["Strength"].default_value = 0.35; tb_b.inputs["Distance"].default_value = 0.0004
tn.links.new(tl_n.outputs["Fac"], tb_b.inputs["Height"]); tn.links.new(tb_b.outputs["Normal"], TB.inputs["Normal"])
tcol = bpy.data.collections.new("ACV_tree_protos"); scn.collection.children.link(tcol)
protos = {
    "t0_cluster": blob([(0, 0, 0.55, 0.62), (0.45, 0.2, 0.45, 0.5), (-0.35, 0.35, 0.4, 0.48), (0.05, -0.45, 0.42, 0.5)], "t0"),
    "t1_round": blob([(0, 0, 0.6, 0.8)], "t1"),
    "t2_tall": blob([(0, 0, 0.9, 0.55), (0, 0, 1.45, 0.38)], "t2", squash=1.25),
    "t3_shrub": blob([(0, 0, 0.3, 0.7), (0.5, 0.1, 0.25, 0.45)], "t3", squash=0.55, sub=1),
}
for nm, me_p in protos.items():
    me_p.materials.append(m_tree); o = bpy.data.objects.new(nm, me_p); tcol.objects.link(o)
bpy.context.view_layer.layer_collection.children["ACV_tree_protos"].exclude = True

forest = (1 - water) * (1 - field) * (1 - d["road"])   # trees keep off the water, the fields and the road corridors
cg = rng.random((80, 80))


def clump_at(x, y):
    gx = (x / (W * S) + 0.5) * (cg.shape[1] - 1); gy = (y / (Hh * S) + 0.5) * (cg.shape[0] - 1)
    x0 = np.clip(np.floor(gx).astype(int), 0, cg.shape[1] - 2); y0 = np.clip(np.floor(gy).astype(int), 0, cg.shape[0] - 2)
    fx = gx - x0; fy = gy - y0
    return cg[y0, x0] * (1 - fx) * (1 - fy) + cg[y0, x0 + 1] * fx * (1 - fy) + cg[y0 + 1, x0] * (1 - fx) * fy + cg[y0 + 1, x0 + 1] * fx * fy


bx0, bx1 = max(fp[:, 0].min(), -W * S / 2), min(fp[:, 0].max(), W * S / 2)
by0, by1 = max(fp[:, 1].min(), -Hh * S / 2), min(fp[:, 1].max(), Hh * S / 2)
area_km2 = (bx1 - bx0) * (by1 - by0) / (S * S) / 1e6   # the box; most tries outside the mask are dropped below
TREE_SCALE = 1.7                   # this stage is seen from ~30 km, CH01 from ~20 km: bigger blobs keep the same clay canopy on screen
N_TRY = int(2690 * area_km2 / TREE_SCALE ** 2 * 1.15)   # CH01 density (1.4 M tries on 520 km2), fewer because each tree is bigger
tx = rng.uniform(bx0, bx1, N_TRY); ty = rng.uniform(by0, by1, N_TRY)
keep = in_fp(tx, ty); tx, ty = tx[keep], ty[keep]
prob = mask_at(forest, tx, ty) * (0.35 + 0.65 * clump_at(tx, ty))
keep = rng.random(len(tx)) < prob
tx, ty = tx[keep], ty[keep]; n = len(tx)
kind = rng.choice(4, n, p=[0.34, 0.26, 0.14, 0.26])
rad_m = np.select([kind == 0, kind == 1, kind == 2, kind == 3],
                  [rng.uniform(16, 30, n), rng.uniform(12, 24, n), rng.uniform(10, 18, n), rng.uniform(6, 12, n)]) * TREE_SCALE
tz = height_at(tx, ty)
pm = bpy.data.meshes.new("tree_pts"); pm.vertices.add(n)
pm.vertices.foreach_set("co", np.stack([tx, ty, tz], -1).astype(np.float32).ravel())
for an, at_, val in (("kind", "INT", kind.astype(np.int32)), ("scale", "FLOAT", (rad_m * S).astype(np.float32)),
                     ("rot", "FLOAT", rng.uniform(0, 6.283, n).astype(np.float32))):
    pm.attributes.new(an, at_, "POINT").data.foreach_set("value", val)
trees_ob = new_obj("ACV_trees", pm)
ng = bpy.data.node_groups.new("ACV_tree_scatter", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
GN = ng.nodes; GL = ng.links
gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
ci.inputs["Collection"].default_value = tcol; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
na_k = GN.new("GeometryNodeInputNamedAttribute"); na_k.data_type = "INT"; na_k.inputs["Name"].default_value = "kind"
na_s = GN.new("GeometryNodeInputNamedAttribute"); na_s.data_type = "FLOAT"; na_s.inputs["Name"].default_value = "scale"
na_r = GN.new("GeometryNodeInputNamedAttribute"); na_r.data_type = "FLOAT"; na_r.inputs["Name"].default_value = "rot"
cxyz = GN.new("ShaderNodeCombineXYZ")
GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"])
GL.new(ci.outputs[0], iop.inputs["Instance"]); iop.inputs["Pick Instance"].default_value = True
GL.new(na_k.outputs["Attribute"], iop.inputs["Instance Index"])
GL.new(na_r.outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
GL.new(na_s.outputs["Attribute"], iop.inputs["Scale"])
GL.new(iop.outputs["Instances"], go.inputs[0])
mod = trees_ob.modifiers.new("scatter", "NODES"); mod.node_group = ng
print("trees", n, "in", round(area_km2), "km2 box", flush=True)

# ---------------- villages: white boxes in the clearings, as CH01 ----------------
m_house = mat("ACV_house", (0.90, 0.89, 0.87), 0.6)
box = bpy.data.meshes.new("house"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(box); bm.free()
box.materials.append(m_house)
hx_all, hy_all = [], []
for p in vec["places"]:
    n_ = {"city": 3200, "town": 900, "village": 260}.get(p["kind"], 90)      # city: Erode (east stage, 2026-12-19)
    spread = {"city": 1900, "town": 650}.get(p["kind"], 260)
    rx = rng.normal(p["x"], spread, n_ * 4); ry = rng.normal(p["y"], spread, n_ * 4)
    fm = mask_at(field, rx * S, ry * S) > 0
    hx_all += list(rx[fm][:n_]); hy_all += list(ry[fm][:n_])
hx = np.array(hx_all) * S; hy = np.array(hy_all) * S
keep = in_fp(hx, hy); hx, hy = hx[keep], hy[keep]
hz = height_at(hx, hy); hs = 14 * S
hm = bpy.data.meshes.new("houses_pts"); hm.vertices.add(len(hx))
hm.vertices.foreach_set("co", np.stack([hx, hy, hz + hs * 0.4], -1).astype(np.float32).ravel())
hholder = new_obj("ACV_houses", hm); hholder.instance_type = "VERTS"
hproto = new_obj("ACV_house_proto", box); hproto.parent = hholder; hproto.scale = (hs, hs * 0.8, hs * 0.8)


# ---------------- roads (draped curves), a little wider than CH01 because this view is higher ----------------
def drape(pts, step=40):
    out = []
    for p0, p1 in zip(pts[:-1], pts[1:]):
        p0 = np.array(p0); p1 = np.array(p1); k = max(1, int(np.linalg.norm(p1 - p0) / step))
        for i in range(k):
            out.append(p0 + (p1 - p0) * i / k)
    out.append(np.array(pts[-1])); out = np.array(out) * S
    return out, height_at(out[:, 0], out[:, 1])


def curve_obj(name, lines, radius, material, lift):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 1
    for pts in lines:
        cur, parts = [], []
        for q in pts:
            if abs(q[0]) < W / 2 - 80 and abs(q[1]) < Hh / 2 - 80:
                cur.append(q)
            else:
                if len(cur) > 1: parts.append(cur)
                cur = []
        if len(cur) > 1: parts.append(cur)
        for pp in parts:
            xy, z = drape(pp)
            sp = cu.splines.new("POLY"); sp.points.add(len(xy) - 1)
            for i, (p, zz) in enumerate(zip(xy, z)):
                sp.points[i].co = (p[0], p[1], zz + lift, 1)
    ob = new_obj(name, cu); cu.materials.append(material); return ob


m_road = mat("ACV_road", (0.70, 0.68, 0.64), 0.85)
# seen from ~30 km up, CH01's 10 m roads would be under a pixel: wider here, half sunk so they read as cut strips
curve_obj("ACV_roads_main", [r["pts"] for r in vec["roads"] if r["cls"] in ("trunk", "primary", "secondary")], 22 * S, m_road, 12 * S)
curve_obj("ACV_roads_minor", [r["pts"] for r in vec["roads"] if r["cls"] == "tertiary"], 12 * S, m_road, 7 * S)

# ---------------- table, light, world ----------------
tb = bpy.data.meshes.new("table"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
bm.to_mesh(tb); bm.free(); table = new_obj("ACV_table", tb); table.location.z = BASE
table.data.materials.append(mat("ACV_table", (0.025, 0.024, 0.023), 0.55))
sun = bpy.data.lights.new("sun", "SUN"); so = new_obj("ACV_sun", sun)
az_s, el_s = PL.SUNS[P["light"]]   # sun position (azimuth from north, elevation); the light travels the other way
so.rotation_euler = (math.radians(90 - el_s), 0, math.radians(-((az_s + 180) % 360)))
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
LIGHT = P["light"]
if LIGHT == "golden":      # CH01_S04 golden preset, with the real sun direction for the hour (S10)
    sun.energy = 4.2; sun.color = (1.0, 0.74, 0.50); sun.angle = math.radians(3)
    bg.inputs["Color"].default_value = (0.36, 0.40, 0.50, 1); bg.inputs["Strength"].default_value = 0.42
elif LIGHT == "overcast":  # a monsoon day: no hard shadows, soft cool light from a bright grey sky
    sun.energy = 1.9; sun.color = (0.93, 0.96, 1.0); sun.angle = math.radians(20)
    bg.inputs["Color"].default_value = (0.50, 0.54, 0.60, 1); bg.inputs["Strength"].default_value = 0.80
elif LIGHT == "night":     # CH01_S05 night: a dark model, a dim cool sky, small warm pools of village light (no moon on 30 Jul 2000)
    sun.energy = 0.80; sun.color = (0.60, 0.72, 1.0); sun.angle = math.radians(8)
    so.visible_glossy = False
    bg.inputs["Color"].default_value = (0.10, 0.14, 0.26, 1); bg.inputs["Strength"].default_value = 0.055
    if os.environ.get("VEER_NIGHT") == "gpt":   # ChatGPT's night (2026-12-19 test): a teal-blue moonless sky
        sun.color = (0.55, 0.82, 0.88); sun.energy = 0.62
        bg.inputs["Color"].default_value = (0.06, 0.16, 0.18, 1); bg.inputs["Strength"].default_value = 0.05
else:                      # Look V1 day light (CH01)
    sun.energy = 3.6; sun.color = (1.0, 0.95, 0.88); sun.angle = math.radians(6)
    bg.inputs["Color"].default_value = (0.42, 0.44, 0.47, 1); bg.inputs["Strength"].default_value = 0.55

if LIGHT == "night":
    # lit windows: about one house in four glows warm (as CH01 night)
    hn = m_house.node_tree; HB = hn.nodes["Principled BSDF"]
    oi_ = hn.nodes.new("ShaderNodeObjectInfo"); gt_ = hn.nodes.new("ShaderNodeMath"); gt_.operation = "GREATER_THAN"; gt_.inputs[1].default_value = 0.72
    mu_ = hn.nodes.new("ShaderNodeMath"); mu_.operation = "MULTIPLY"; mu_.inputs[1].default_value = 3.0
    hn.links.new(oi_.outputs["Random"], gt_.inputs[0]); hn.links.new(gt_.outputs[0], mu_.inputs[0]); hn.links.new(mu_.outputs[0], HB.inputs["Emission Strength"])
    HB.inputs["Emission Color"].default_value = (1.0, 0.42, 0.10, 1) if os.environ.get("VEER_NIGHT") == "gpt" else (1.0, 0.55, 0.22, 1)
    # pools of lamp light on the clay around the villages and towns the camera sees (this stage is seen from twice
    # CH01's distance, so the pools are a little bigger and brighter)
    nl = 0
    for p in vec["places"]:
        if p["kind"] not in ("village", "town", "city"):
            continue
        x0_, y0_ = p["x"] * S, p["y"] * S
        if not in_fp(np.array([x0_]), np.array([y0_]))[0]:
            continue
        for k in range({"city": 9, "town": 4}.get(p["kind"], 2)):
            ang = k * 2.1 + 0.4
            x = x0_ + math.cos(ang) * 0.016 * k; y = y0_ + math.sin(ang) * 0.016 * k
            li = bpy.data.lights.new(f"lamp_{nl}", "POINT"); nl += 1
            li.energy = 0.05 if p["kind"] in ("town", "city") else 0.03; li.color = (1.0, 0.45, 0.12) if os.environ.get("VEER_NIGHT") == "gpt" else (1.0, 0.58, 0.26); li.shadow_soft_size = 0.004
            ob = new_obj(li.name, li); ob.location = (x, y, float(height_at(x, y)) + 0.012)
    print("night lamps", nl, flush=True)

    # street lamps (user, 2026-12-19: "add some minimal lights to the roads as well. Place them very subtle, as if the
    # roads are lit by the street lamps"). As in a real village of 2000: a lamp about every 40 m on the road where it
    # runs through a village or town, about one in four out; the roads through the forest between them stay dark.
    # Each lamp is a flat pool of warm light lying on the road, seen by the camera only and added on top of what is
    # under it, so it lights nothing else and adds no render noise. LAMP = brightness (VEER_LAMP to try others).
    LAMP = float(os.environ.get("VEER_LAMP", "1.3"))
    cen_ = np.array([[p["x"], p["y"]] for p in vec["places"]])
    rad_ = np.array([{"city": 3800.0, "town": 1300.0, "village": 450.0}.get(p["kind"], 200.0) for p in vec["places"]])
    rng_l = np.random.default_rng(2000)
    lamps = {"main": [], "minor": []}
    for r in vec["roads"]:
        pts = np.array(r["pts"], float)
        if len(pts) < 2:
            continue
        seg = np.diff(pts, axis=0); L_ = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0.0], np.cumsum(L_)])
        if cum[-1] < 40:
            continue
        s_ = np.arange(rng_l.uniform(0, 40), cum[-1], 40.0)
        i_ = np.clip(np.searchsorted(cum, s_, side="right") - 1, 0, len(L_) - 1)
        q = pts[i_] + seg[i_] * ((s_ - cum[i_]) / np.maximum(L_[i_], 1e-9))[:, None]
        near = (((q[:, None, :] - cen_[None]) ** 2).sum(-1) < rad_[None] ** 2).any(1)
        edge = (np.abs(q[:, 0]) < W / 2 - 80) & (np.abs(q[:, 1]) < Hh / 2 - 80)
        keep = near & edge & (rng_l.random(len(q)) < 0.75)
        if keep.any():
            lamps["main" if r["cls"] in ("trunk", "primary", "secondary") else "minor"].append(q[keep])
    ml = bpy.data.materials.new("ACV_streetlamp"); ml.use_nodes = True
    nt = ml.node_tree; N_ = nt.nodes; K_ = nt.links
    for n_ in list(N_):
        N_.remove(n_)

    def mth(op, a=None, b=None, clamp=False):
        n_ = N_.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
        for k_, v_ in ((0, a), (1, b)):
            if isinstance(v_, (int, float)):
                n_.inputs[k_].default_value = v_
            elif v_ is not None:
                K_.new(v_, n_.inputs[k_])
        return n_.outputs[0]
    tc_ = N_.new("ShaderNodeTexCoord"); ln_ = N_.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"
    K_.new(tc_.outputs["Object"], ln_.inputs[0]); r_ = ln_.outputs["Value"]          # 0 at the lamp, 1 at the pool's edge
    pool_ = mth("POWER", mth("SUBTRACT", 1.0, r_, True), 2.5)                         # the pool on the road
    head_ = mth("MULTIPLY", mth("POWER", mth("SUBTRACT", 1.0, mth("MULTIPLY", r_, 4.0), True), 2.0), 1.6)   # the lamp itself
    oi_l = N_.new("ShaderNodeObjectInfo"); vr_ = N_.new("ShaderNodeMapRange")
    vr_.inputs["To Min"].default_value = 0.55; vr_.inputs["To Max"].default_value = 1.0
    K_.new(oi_l.outputs["Random"], vr_.inputs["Value"])                               # each lamp a little different
    st_ = mth("MULTIPLY", mth("MULTIPLY", mth("ADD", pool_, head_), vr_.outputs["Result"]), LAMP)
    em_ = N_.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (1.0, 0.40, 0.09, 1) if os.environ.get("VEER_NIGHT") == "gpt" else (1.0, 0.52, 0.20, 1)
    K_.new(st_, em_.inputs["Strength"])
    ad_ = N_.new("ShaderNodeAddShader"); t1_ = N_.new("ShaderNodeBsdfTransparent"); t2_ = N_.new("ShaderNodeBsdfTransparent")
    K_.new(t1_.outputs[0], ad_.inputs[0]); K_.new(em_.outputs[0], ad_.inputs[1])
    lp_ = N_.new("ShaderNodeLightPath"); mx_ = N_.new("ShaderNodeMixShader"); out_ = N_.new("ShaderNodeOutputMaterial")
    K_.new(lp_.outputs["Is Camera Ray"], mx_.inputs[0]); K_.new(t2_.outputs[0], mx_.inputs[1]); K_.new(ad_.outputs[0], mx_.inputs[2])
    K_.new(mx_.outputs[0], out_.inputs["Surface"])
    dm_ = bpy.data.meshes.new("lamp_pool"); bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=20, radius=1.0); bm.to_mesh(dm_); bm.free()
    dm_.materials.append(ml)
    for grp_, (lift_, rr_, pool_r) in {"main": (12 * S, 22 * S, 30 * S), "minor": (7 * S, 12 * S, 22 * S)}.items():
        if not lamps[grp_]:
            continue
        q = np.concatenate(lamps[grp_]) * S
        q = q[in_fp(q[:, 0], q[:, 1])]
        z_ = height_at(q[:, 0], q[:, 1]) + lift_ + rr_ + 2 * S                      # just above the road's crown
        lm_ = bpy.data.meshes.new(f"streetlamps_{grp_}"); lm_.vertices.add(len(q))
        lm_.vertices.foreach_set("co", np.stack([q[:, 0], q[:, 1], z_], -1).astype(np.float32).ravel())
        hl_ = new_obj(f"ACV_streetlamps_{grp_}", lm_); hl_.instance_type = "VERTS"
        pr_ = new_obj(f"ACV_streetlamp_{grp_}", dm_); pr_.parent = hl_; pr_.scale = (pool_r, pool_r, pool_r)
        pr_.visible_shadow = False; pr_.visible_diffuse = False; pr_.visible_glossy = False
        pr_.visible_transmission = False; pr_.visible_volume_scatter = False
        print("street lamps", grp_, len(q), flush=True)

# ---------------- render settings ----------------
scn.render.engine = "CYCLES"
c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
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
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.use_persistent_data = True
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = 100
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
print("SAVED", OUTB, "in", round(time.time() - T0), "s", flush=True)
