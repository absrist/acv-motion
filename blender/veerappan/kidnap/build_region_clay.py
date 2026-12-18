"""Veerappan CH10 (kidnap route): regional clay stage in the CH01 Look V1 clay, plus overlay geometry.

  blender -b --factory-startup --python build_region_clay.py -- <out.png> [samples] [scale%] [view] [save]

Reads data/region_grid.npz + data/region_vectors.json (made by prep_region_data.py). Same clay, trees, field
plots, houses and road look as the CH01 model (../build_clay_forest.py + the field detail pass in ../shots.py),
so the chapters match. Trees are placed only where the camera can see (the model is ~60 x 60 km).
Writes <out>.png (the clay plate, no text or lines) and <out>_overlay.json: screen positions (1920x1080) of the
pins, the two route lines and the zone outline, draped on the terrain, each point flagged visible or hidden by
hills (ray cast). HyperFrames draws all the information on top of the plate from that file.
Device: CPU unless VEER_GPU=1 (the PC's GPU is for ComfyUI; full renders go to the Mac).
"""
import bpy, bmesh, json, math, os, sys, random, time
T0 = time.time()
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, "renders", "region_test.png")
SAMPLES = int(argv[1]) if len(argv) > 1 else 64
SCALE = int(argv[2]) if len(argv) > 2 else 100
VIEW = argv[3] if len(argv) > 3 else "S10"
SAVE = len(argv) > 4 and argv[4] == "save"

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


# ---------------- camera first (trees are placed only where it looks) ----------------
VIEWS = {
    # 28 Sep 2000, about 5 pm: Nagappa reaches the farm. High oblique looking north-east: the farm and Talavadi on
    # the left, the forests in the middle, Bannari on the right. Real sun for that hour: azimuth 264, elevation 17.5.
    "S10": dict(look=(11.6656, 77.0727), az=35.0, tilt=55.0, dist=7.5, lens=32, fstop=0.4,   # camera ~32 km up; f/0.4 = tilt-shift
                sun=(264.0, 17.5), light="golden"),
}
V = VIEWS[VIEW]
lx, ly = model_xy(*V["look"]); lz = float(height_at(lx, ly))
a, t = math.radians(V["az"]), math.radians(V["tilt"])
dirv = Vector((math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), -math.sin(t)))
look = Vector((lx, ly, lz)); campos = look - dirv * V["dist"]
cam = bpy.data.cameras.new("cam"); cam.lens = V["lens"]; cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 0.05; cam.clip_end = 100
camo = new_obj("ACV_cam", cam); scn.camera = camo
camo.location = campos; camo.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
cam.dof.use_dof = True; cam.dof.aperture_fstop = V["fstop"]
focus = bpy.data.objects.new("ACV_focus", None); col.objects.link(focus); focus.location = look; cam.dof.focus_object = focus
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = SCALE
bpy.context.view_layer.update()

# footprint of the frame on the lowest ground (conservative), grown by 12 %, in model x, y
fwd = dirv.normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
fp = []
for u, v in ((-1.12, -1.12), (1.12, -1.12), (1.12, 1.12), (-1.12, 1.12)):
    ray = fwd + right * (u * 18 / V["lens"]) + up * (v * 10.125 / V["lens"])
    s = (0.0 - campos.z) / ray.z if ray.z < 0 else 60.0
    p = campos + ray * min(s, 60.0); fp.append((p.x, p.y))
fp = np.array(fp)


def in_fp(x, y):
    inside = np.zeros(len(x), bool); j = len(fp) - 1
    for i in range(len(fp)):
        (xi, yi), (xj, yj) = fp[i], fp[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond; j = i
    return inside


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
ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", np.stack([cw, cf, np.zeros_like(cw), np.ones_like(cw)], -1).astype(np.float32).ravel())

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
L.new(bund.outputs[2], mix1.inputs[7])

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
area_km2 = (bx1 - bx0) * (by1 - by0) / (S * S) / 1e6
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
    n_ = {"town": 900, "village": 260}.get(p["kind"], 90)
    spread = 650 if p["kind"] == "town" else 260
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
az_s, el_s = V["sun"]   # sun position (azimuth from north, elevation); the light travels the other way
so.rotation_euler = (math.radians(90 - el_s), 0, math.radians(-((az_s + 180) % 360)))
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
if V["light"] == "golden":   # CH01_S04 golden preset, with the real sun direction for the hour
    sun.energy = 4.2; sun.color = (1.0, 0.74, 0.50); sun.angle = math.radians(3)
    bg.inputs["Color"].default_value = (0.36, 0.40, 0.50, 1); bg.inputs["Strength"].default_value = 0.42
else:                        # Look V1 day light
    sun.energy = 3.6; sun.color = (1.0, 0.95, 0.88); sun.angle = math.radians(6)
    bg.inputs["Color"].default_value = (0.42, 0.44, 0.47, 1); bg.inputs["Strength"].default_value = 0.55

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
scn.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.context.view_layer.update()

# ---------------- overlay geometry: pins, routes, zone, projected to 1920x1080 ----------------
RW, RH = 1920, 1080
dg = bpy.context.evaluated_depsgraph_get()


def ground(x, y):
    ok, loc, *_ = terrain.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
    return loc.z if ok else float(height_at(x, y))


def screen(p3):
    v = world_to_camera_view(scn, camo, p3)
    d_ = p3 - campos; dist = d_.length
    ok, loc, *_ = terrain.ray_cast(campos, d_.normalized(), distance=dist - 0.004)   # hidden by a hill?
    vis = int(v.z > 0 and not ok)
    return [round(v.x * RW, 1), round((1 - v.y) * RH, 1), vis]


def at_ll(lat, lon, lift=0.0):
    x, y = model_xy(lat, lon); return Vector((x, y, ground(x, y) + lift))


PINS = {"farm": (11.7650, 76.9984), "Talavadi": (11.7771, 77.0053), "Bannari": (11.5528, 77.1389),
        "Hasanur": (11.6469, 77.1271), "Dimbam": (11.6233, 77.1290), "zone_label": (11.640, 77.020),
        "KARNATAKA": (11.900, 77.030), "TAMIL NADU": (11.560, 77.290)}
START = (11.655, 77.060)     # the camp: not known, so both lines fade in from inside the forests
ROUTES = {"A": [START, (11.690, 77.046), (11.728, 77.026), (11.7771, 77.0053), (11.7650, 76.9984)],
          "B": [START, (11.625, 77.090), (11.590, 77.118), (11.5528, 77.1389)]}


def sample_ll(path, step_m=120.0):
    out = []
    for (la0, lo0), (la1, lo1) in zip(path[:-1], path[1:]):
        dkm = math.hypot((lo1 - lo0) * g["mx"], (la1 - la0) * g["my"])
        k = max(1, int(dkm / step_m))
        for i in range(k):
            f = i / k; out.append((la0 + (la1 - la0) * f, lo0 + (lo1 - lo0) * f))
    out.append(path[-1]); return out


ov = {"view": VIEW, "res": [RW, RH], "pins": {}, "routes": {}, "zone": []}
for k_, (la, lo) in PINS.items():
    ov["pins"][k_] = screen(at_ll(la, lo, 0.002))
for k_, path in ROUTES.items():
    ov["routes"][k_] = [screen(at_ll(la, lo, 0.002)) for la, lo in sample_ll(path)]
for ring_ in vec["zone"]:
    pts = []
    for (x0, y0), (x1, y1) in zip(ring_, ring_[1:] + ring_[:1]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / 150))
        for i in range(k):
            x = (x0 + (x1 - x0) * i / k) * S; y = (y0 + (y1 - y0) * i / k) * S
            pts.append(screen(Vector((x, y, ground(x, y) + 0.002))))
    ov["zone"].append(pts)
json.dump(ov, open(os.path.splitext(OUT)[0] + "_overlay.json", "w"))
print("overlay pins", {k_: v for k_, v in ov["pins"].items()}, flush=True)

if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "veer_kidnap_region_v1.blend"), compress=True)
print("built in", round(time.time() - T0), "s", flush=True)
bpy.ops.render.render(write_still=True)
print("DONE", OUT, "total", round(time.time() - T0), "s", flush=True)
