"""Veerappan film: white clay scale model of the forest around Gopinatham (LEMMiNO JFK look).

Background build + still render (PC fallback; Blender renders normally go to the Mac):
  blender -b --factory-startup --python build_clay_forest.py -- <out.png> [samples] [shot]
Reads data/grid.npz + data/vectors.json (made by prep_forest_data.py).
Saves veer_clay_forest_v1.blend next to this script and <out>.json with 2D screen
positions of the named places (for the label / marker overlay).
"""
import bpy, bmesh, json, math, os, sys, random
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, "renders", "clay_test.png")
SAMPLES = int(argv[1]) if len(argv) > 1 else 64
SHOT = argv[2] if len(argv) > 2 else "gopinatham"

S = 1 / 5000.0      # model scale: 1 m real = 0.2 mm
ZE = 1.6            # vertical exaggeration
SUB = 1             # full 20 m grid (detail pass, 2026-12-18)
random.seed(7); rng = np.random.default_rng(7)

d = np.load(os.path.join(DATA, "grid.npz"))
vec = json.load(open(os.path.join(DATA, "vectors.json")))
g = vec["grid"]
H0 = d["height"]
HMIN = float(H0.min())
hgt = H0[::SUB, ::SUB]; water = d["water"][::SUB, ::SUB]; field = d["field"][::SUB, ::SUB]
ny, nx = hgt.shape
W, Hh = g["w"], g["h"]
xs = np.linspace(-W / 2, W / 2, nx) * S
ys = np.linspace(-Hh / 2, Hh / 2, ny) * S
Z = (hgt - HMIN) * ZE * S
# water: flatten to a level surface a touch below the banks
Zw = Z.copy()


def height_at(x, y):
    """model-space height at model x,y (bilinear on the full-res grid)."""
    gx = (x / S + W / 2) / g["step"]; gy = (y / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, H0.shape[1] - 1.001); gy = np.clip(gy, 0, H0.shape[0] - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int)
    fx = gx - x0; fy = gy - y0
    h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy)
         + H0[y0 + 1, x0] * (1 - fx) * fy + H0[y0 + 1, x0 + 1] * fx * fy)
    return (h - HMIN) * ZE * S


def mask_at(m, x, y):
    gx = ((x / S + W / 2) / g["step"]).astype(int); gy = ((y / S + Hh / 2) / g["step"]).astype(int)
    gx = np.clip(gx, 0, m.shape[1] - 1); gy = np.clip(gy, 0, m.shape[0] - 1)
    return m[gy, gx]


# ---------------- scene reset ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection


def new_obj(name, me):
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob


def mat(name, color, rough=0.75, spec=0.3, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    return m


# ---------------- terrain block ----------------
verts = np.stack([np.repeat(xs[None, :], ny, 0), np.repeat(ys[:, None], nx, 1), Z], -1).reshape(-1, 3)
idx = np.arange(nx * ny).reshape(ny, nx)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
# skirt down to the table (cut-model edges)
BASE = -0.06
ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
bot0 = len(verts)
bot = verts[ring].copy(); bot[:, 2] = BASE
verts = np.concatenate([verts, bot])
skirt = [(ring[i], ring[(i + 1) % len(ring)], bot0 + (i + 1) % len(ring), bot0 + i)[::-1] for i in range(len(ring))]
bottom = [tuple(range(bot0 + len(ring) - 1, bot0 - 1, -1))]
me = bpy.data.meshes.new("terrain")
me.from_pydata(verts.tolist(), [], quads.tolist() + skirt + bottom)
me.update()
for p in me.polygons:
    p.use_smooth = True
terrain = new_obj("ACV_terrain", me)
# masks as a per-vertex colour attribute: R = water, G = fields (soft edges)
def soft(m):
    a = m.astype(np.float32)
    k = np.ones(3) / 3
    a = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, a)
    return np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, a)
cw = np.concatenate([soft(water).ravel(), np.zeros(len(verts) - nx * ny)])
cf = np.concatenate([soft(field).ravel(), np.zeros(len(verts) - nx * ny)])
ca = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
cols = np.stack([cw, cf, np.zeros_like(cw), np.ones_like(cw)], -1).astype(np.float32)
ca.data.foreach_set("color", cols.ravel())

# clay material: warm white, fields a little warmer, water muted blue (water stays blue, ACV rule)
m_clay = bpy.data.materials.new("ACV_clay"); m_clay.use_nodes = True
nt = m_clay.node_tree; N = nt.nodes; L = nt.links
bsdf = N["Principled BSDF"]
att = N.new("ShaderNodeAttribute"); att.attribute_name = "mask"
sep = N.new("ShaderNodeSeparateColor"); L.new(att.outputs["Color"], sep.inputs["Color"])
class _T:  # keep the old names below working: t_w = water, t_f = fields
    pass
t_w = _T(); t_w.outputs = {"Color": sep.outputs[0]}
t_f = _T(); t_f.outputs = {"Color": sep.outputs[1]}
# ShaderNodeMix has several sockets named A/B (float, vector, colour): use the colour ones by index
mix1 = N.new("ShaderNodeMix"); mix1.data_type = "RGBA"
mix1.inputs[6].default_value = (0.47, 0.48, 0.40, 1)    # forest floor (under the canopy)
# fields: a patchwork of plots in two earth tones (Voronoi cells), not flat white
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420
vsep = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], vsep.inputs["Color"])
mixf = N.new("ShaderNodeMix"); mixf.data_type = "RGBA"
mixf.inputs[6].default_value = (0.62, 0.53, 0.40, 1); mixf.inputs[7].default_value = (0.74, 0.68, 0.56, 1)
L.new(vsep.outputs[0], mixf.inputs[0]); L.new(mixf.outputs[2], mix1.inputs[7])
L.new(t_f.outputs["Color"], mix1.inputs[0])
mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"
mix2.inputs[7].default_value = (0.10, 0.26, 0.40, 1)     # Kaveri, deeper blue so it reads as water
# rock on steep slopes
geo = N.new("ShaderNodeNewGeometry"); sxyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sxyz.inputs[0])
slope = N.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value = 0.80; slope.inputs["From Max"].default_value = 0.93
slope.inputs["To Min"].default_value = 1.0; slope.inputs["To Max"].default_value = 0.0
L.new(sxyz.outputs["Z"], slope.inputs["Value"])
mixr = N.new("ShaderNodeMix"); mixr.data_type = "RGBA"; mixr.inputs[7].default_value = (0.50, 0.46, 0.41, 1)
L.new(mix1.outputs[2], mixr.inputs[6]); L.new(slope.outputs["Result"], mixr.inputs[0])
# large patches of lighter / darker ground
pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 14; pn.inputs["Detail"].default_value = 5
mixv = N.new("ShaderNodeMix"); mixv.data_type = "RGBA"; mixv.blend_type = "MULTIPLY"
mixv.inputs[7].default_value = (0.80, 0.80, 0.78, 1)
L.new(mixr.outputs[2], mixv.inputs[6]); L.new(pn.outputs["Fac"], mixv.inputs[0])
L.new(mixv.outputs[2], mix2.inputs[6]); L.new(t_w.outputs["Color"], mix2.inputs[0])
L.new(mix2.outputs[2], bsdf.inputs["Base Color"])
rmix = N.new("ShaderNodeMapRange")
rmix.inputs["To Min"].default_value = 0.78; rmix.inputs["To Max"].default_value = 0.18
L.new(t_w.outputs["Color"], rmix.inputs["Value"]); L.new(rmix.outputs["Result"], bsdf.inputs["Roughness"])
bsdf.inputs["Specular IOR Level"].default_value = 0.35
# fine clay grain
noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 900; noi.inputs["Detail"].default_value = 6
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0005
L.new(noi.outputs["Fac"], bump.inputs["Height"])
# erosion-scale bump on top of the fine grain
en = N.new("ShaderNodeTexNoise"); en.inputs["Scale"].default_value = 160; en.inputs["Detail"].default_value = 8; en.inputs["Roughness"].default_value = 0.65
bump2 = N.new("ShaderNodeBump"); bump2.inputs["Strength"].default_value = 0.25; bump2.inputs["Distance"].default_value = 0.002
L.new(en.outputs["Fac"], bump2.inputs["Height"]); L.new(bump.outputs["Normal"], bump2.inputs["Normal"])
L.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
terrain.data.materials.append(m_clay)

# ---------------- trees: 4 kinds, random size / turn / colour, clumped (Geometry Nodes) ----------------
def blob(parts, name, squash=0.85, sub=2):
    """merge a few spheres (cx, cy, cz, r) into one canopy, base at z = 0"""
    bm = bmesh.new()
    for cx, cy, cz, r in parts:
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        for v in tmp.verts:
            n = random.uniform(0.9, 1.1)
            v.co = Vector((cx + v.co.x * n, cy + v.co.y * n, cz + v.co.z * squash * n))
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
stops = [(0.0, (0.06, 0.18, 0.06)), (0.35, (0.11, 0.27, 0.08)), (0.65, (0.18, 0.31, 0.10)),
         (0.85, (0.26, 0.31, 0.12)), (1.0, (0.33, 0.29, 0.15))]   # deep green .. olive .. dry brown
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
protos = {  # names sort alphabetically = instance index
    "t0_cluster": blob([(0, 0, 0.55, 0.62), (0.45, 0.2, 0.45, 0.5), (-0.35, 0.35, 0.4, 0.48), (0.05, -0.45, 0.42, 0.5)], "t0"),
    "t1_round": blob([(0, 0, 0.6, 0.8)], "t1"),
    "t2_tall": blob([(0, 0, 0.9, 0.55), (0, 0, 1.45, 0.38)], "t2", squash=1.25),
    "t3_shrub": blob([(0, 0, 0.3, 0.7), (0.5, 0.1, 0.25, 0.45)], "t3", squash=0.55, sub=1),
}
for nm, me_p in protos.items():
    me_p.materials.append(m_tree); o = bpy.data.objects.new(nm, me_p); tcol.objects.link(o)
bpy.context.view_layer.layer_collection.children["ACV_tree_protos"].exclude = True

forest = (1 - d["water"]) * (1 - d["field"])
# clumps: smooth random field
cg = rng.random((40, 52)); 
from numpy.fft import fft2, ifft2
def clump_at(x, y):
    gx = (x / (W * S) + 0.5) * (cg.shape[1] - 1); gy = (y / (Hh * S) + 0.5) * (cg.shape[0] - 1)
    x0 = np.clip(np.floor(gx).astype(int), 0, cg.shape[1] - 2); y0 = np.clip(np.floor(gy).astype(int), 0, cg.shape[0] - 2)
    fx = gx - x0; fy = gy - y0
    return (cg[y0, x0] * (1 - fx) * (1 - fy) + cg[y0, x0 + 1] * fx * (1 - fy) + cg[y0 + 1, x0] * (1 - fx) * fy + cg[y0 + 1, x0 + 1] * fx * fy)
N_TRY = 1_400_000
tx = rng.uniform(-W / 2, W / 2, N_TRY) * S; ty = rng.uniform(-Hh / 2, Hh / 2, N_TRY) * S
prob = mask_at(forest, tx, ty) * (0.35 + 0.65 * clump_at(tx, ty))
keep = rng.random(N_TRY) < prob
tx, ty = tx[keep], ty[keep]
n = len(tx)
kind = rng.choice(4, n, p=[0.34, 0.26, 0.14, 0.26])
rad_m = np.select([kind == 0, kind == 1, kind == 2, kind == 3],
                  [rng.uniform(16, 30, n), rng.uniform(12, 24, n), rng.uniform(10, 18, n), rng.uniform(6, 12, n)])
tz = height_at(tx, ty)
pm = bpy.data.meshes.new("tree_pts"); pm.vertices.add(n)
pm.vertices.foreach_set("co", np.stack([tx, ty, tz], -1).astype(np.float32).ravel())
for an, at, val in (("kind", "INT", kind.astype(np.int32)), ("scale", "FLOAT", (rad_m * S).astype(np.float32)),
                    ("rot", "FLOAT", rng.uniform(0, 6.283, n).astype(np.float32))):
    pm.attributes.new(an, at, "POINT").data.foreach_set("value", val)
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
print("trees", n)

# ---------------- villages (white boxes in the clearings) ----------------
m_house = mat("ACV_house", (0.90, 0.89, 0.87), 0.6)
box = bpy.data.meshes.new("house"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(box); bm.free()
box.materials.append(m_house)
hx_all, hy_all = [], []
for p in vec["places"]:
    px, py = p["x"], p["y"]
    n = 260 if p["kind"] == "village" else 90
    rx = rng.normal(px, 260, n * 4); ry = rng.normal(py, 260, n * 4)
    fm = mask_at(d["field"], rx * S, ry * S) > 0
    rx, ry = rx[fm][:n], ry[fm][:n]
    hx_all += list(rx); hy_all += list(ry)
hx = np.array(hx_all) * S; hy = np.array(hy_all) * S
hz = height_at(hx, hy)
hs = 14 * S
pts = np.stack([hx, hy, hz + hs * 0.4], -1)
hm = bpy.data.meshes.new("houses_pts"); hm.from_pydata(pts.tolist(), [], [])
hholder = new_obj("ACV_houses", hm); hholder.instance_type = "VERTS"
hproto = new_obj("ACV_house_proto", box); hproto.parent = hholder; hproto.scale = (hs, hs * 0.8, hs * 0.8)

# ---------------- roads and the state border (draped curves) ----------------
def drape(pts, step=30):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a); b = np.array(b); n = max(1, int(np.linalg.norm(b - a) / step))
        for t in range(n):
            out.append(a + (b - a) * t / n)
    out.append(np.array(pts[-1]))
    out = np.array(out) * S
    return out, height_at(out[:, 0], out[:, 1])


def curve_obj(name, lines, radius, material, lift):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = radius; cu.bevel_resolution = 1
    clipped = []
    for pts in lines:  # keep only the parts inside the model block
        cur = []
        for q in pts:
            if abs(q[0]) < W / 2 - 60 and abs(q[1]) < Hh / 2 - 60:
                cur.append(q)
            else:
                if len(cur) > 1: clipped.append(cur)
                cur = []
        if len(cur) > 1: clipped.append(cur)
    for pts in clipped:
        xy, z = drape(pts)
        sp = cu.splines.new("POLY"); sp.points.add(len(xy) - 1)
        for i, (p, zz) in enumerate(zip(xy, z)):
            sp.points[i].co = (p[0], p[1], zz + lift, 1)
    ob = new_obj(name, cu); cu.materials.append(material); return ob


m_road = mat("ACV_road", (0.70, 0.68, 0.64), 0.85)
m_border = mat("ACV_border", (0.05, 0.05, 0.05), 0.6)
roads = [r["pts"] for r in vec["roads"] if r["cls"] in ("secondary", "tertiary", "unclassified", "primary")]
curve_obj("ACV_roads", roads, 5 * S, m_road, 2 * S)
# border line off (read as a road next to the river, user 2026-12-18); state names go in the overlay
# curve_obj("ACV_border", vec["border"], 9 * S, m_border, 6 * S)

# ---------------- table + light + world ----------------
tb = bpy.data.meshes.new("table"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40)
bm.to_mesh(tb); bm.free(); table = new_obj("ACV_table", tb); table.location.z = BASE
table.data.materials.append(mat("ACV_table", (0.025, 0.024, 0.023), 0.55))

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.6; sun.angle = math.radians(6)
sun.color = (1.0, 0.95, 0.88)
so = new_obj("ACV_sun", sun); so.rotation_euler = (math.radians(56), 0, math.radians(-118))
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.42, 0.44, 0.47, 1)
bg.inputs["Strength"].default_value = 0.55

# ---------------- camera ----------------
P = {p["name"]: np.array([p["x"] * S, p["y"] * S]) for p in vec["places"]}
gop = P["Gopinatham"]; hog = P["Hogenakkal"]
gz = float(height_at(np.array([gop[0]]), np.array([gop[1]]))[0])
dirv = (hog - gop) / np.linalg.norm(hog - gop)
cam = bpy.data.cameras.new("cam"); cam.lens = 40; cam.sensor_width = 36
camo = new_obj("ACV_cam", cam); scn.camera = camo
if SHOT == "wide":
    # the whole block on the dark table, seen from the south-west corner
    # full screen, edge to edge (solved 2026-12-18 so no model edge or table shows; Gopinatham and Hogenakkal both in frame)
    target = Vector((-0.185, 0.187, 0.2))
    pos = Vector((-0.339, -0.801, 4.25)); cam.lens = 35
    cam.dof.use_dof = True; cam.dof.aperture_fstop = 8.0
else:  # gopinatham: low oblique, Gopinatham in the lower third, the gorge running away to Hogenakkal
    target = Vector((*(gop + dirv * 0.55), gz + 0.02))
    pos = Vector((*(gop - dirv * 1.25 + np.array([-dirv[1], dirv[0]]) * 0.25), gz + 1.45))
    cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.2
camo.location = pos
camo.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
focus = bpy.data.objects.new("ACV_focus", None); col.objects.link(focus)
focus.location = Vector((gop[0], gop[1], gz)) if SHOT != "wide" else Vector((0.0, 0.0, 0.0)); cam.dof.focus_object = focus

# ---------------- render ----------------
scn.render.engine = "CYCLES"
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type in ("OPTIX",)
    scn.cycles.device = "GPU"
except Exception as e:
    print("GPU setup failed, CPU:", e)
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# screen positions of places for the overlay
bpy.context.view_layer.update()
pos2d = {}
for name, xy in P.items():
    z = float(height_at(np.array([xy[0]]), np.array([xy[1]]))[0])
    v = world_to_camera_view(scn, camo, Vector((xy[0], xy[1], z)))
    pos2d[name] = {"x": round(v.x * 1920, 1), "y": round((1 - v.y) * 1080, 1), "in_front": v.z > 0}
json.dump(pos2d, open(os.path.splitext(OUT)[0] + ".json", "w"), indent=1)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "veer_clay_forest_v1.blend"), compress=True)
bpy.ops.render.render(write_still=True)
print("DONE", OUT)
