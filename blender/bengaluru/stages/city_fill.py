"""city_fill.py: fill the empty plots of a Living Terrain scene with dense Bengaluru houses, roof tanks and trees.

OSM has footprints for only some buildings, so a realistic shot looks empty between the roads. This script
casts rays down on a grid around the aim point and puts a house only where the ray lands on bare terrain
(never on a road, flyover, lake, drain or a real building). Real photos (01 Research/Images/Silk Board real refs v1):
3 to 5 storeys, cream, white, pale pink and light blue walls, flat roofs with black water tanks and stair rooms,
a few taller blocks, trees in the gaps.

usage: blender -b <scene.blend> --python city_fill.py -- <out.blend> [radius_m 1300] [cell_m 15]
env:   CF_NIGHT=1 lit windows; CF_CAM="dx,dy,dz,lens" moves the camera relative to the aim point (fixed camera)
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RAD = float(argv[1]) if len(argv) > 1 else 1300.0
CELL = float(argv[2]) if len(argv) > 2 else 15.0
NIGHT = os.environ.get("CF_NIGHT", "1") == "1"
rnd = random.Random(7)
scn = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
aim = bpy.data.objects.get("aim")
c0 = aim.matrix_world.translation.copy() if aim else Vector((0, 0, 0))
terrain = bpy.data.objects["ACV_terrain"]


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0])


def ground(x, y):
    """z of bare terrain at (x, y), or None if anything else is there"""
    o = Vector((x, y, 900.0))
    for _ in range(4):
        hit, loc, nor, idx, ob, mx = scn.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit or ob is None: return None
        if "haze" in ob.name.lower(): o = loc + Vector((0, 0, -0.05)); continue   # the haze box is not ground
        return loc.z if ob.name == terrain.name else None
    return None


WALLS = ["#EDE3CF", "#F2ECE0", "#E8D9C0", "#F3E6DD", "#E9E1D3", "#DCE3E6", "#E7D2CC", "#F1E9D0", "#D9D6CF", "#EFE0C4"]
houses, trees = [], []
n = int(RAD // CELL)
for i in range(-n, n + 1):
    for j in range(-n, n + 1):
        cx = c0.x + i * CELL + rnd.uniform(-1.5, 1.5); cy = c0.y + j * CELL + rnd.uniform(-1.5, 1.5)
        r = math.hypot(cx - c0.x, cy - c0.y)
        if r > RAD: continue
        ang = math.radians(8.0 * noise.noise(Vector((cx / 400.0, cy / 400.0, 0.3))) + 4.0)   # layouts run roughly N-S
        w = rnd.uniform(9.5, CELL - 1.8); d = rnd.uniform(9.5, CELL - 1.8)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(0, 0)] + [(sx * (w / 2 + 1.0), sy * (d / 2 + 1.0)) for sx in (-1, 1) for sy in (-1, 1)] + [(0, d / 2 + 1), (0, -d / 2 - 1), (w / 2 + 1, 0), (-w / 2 - 1, 0)]
        zs = []
        for px, py in pts:
            z = ground(cx + px * ca - py * sa, cy + px * sa + py * ca)
            if z is None: break
            zs.append(z)
        if len(zs) < len(pts):
            continue
        if rnd.random() < 0.13:                                                  # a gap with a tree or two
            trees.append((cx, cy, min(zs))); continue
        u = rnd.random()
        fl = rnd.randint(2, 3) if u < 0.6 else (4 if u < 0.92 else rnd.randint(5, 7))   # south Bengaluru: mostly G+2, G+3
        houses.append((cx, cy, min(zs) - 0.5, w, d, ang, fl))
print("city_fill: houses", len(houses), "tree spots", len(trees), flush=True)

# ---- the houses: boxes, a roof parapet, water tanks and stair rooms ----
bm = bmesh.new()
cl = bm.faces.layers.float_color.new("hc")


def box(cx, cy, z0, z1, w, d, ang, col, top=True):
    ca, sa = math.cos(ang), math.sin(ang)
    vs = []
    for zz in (z0, z1):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = sx * w / 2, sy * d / 2
            vs.append(bm.verts.new((cx + x * ca - y * sa, cy + x * sa + y * ca, zz)))
    fs = [(4, 5, 6, 7)] if top else []
    fs += [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for f in fs:
        fc = bm.faces.new([vs[k] for k in f]); fc[cl] = col


for (cx, cy, z0, w, d, ang, fl) in houses:
    wall = lin(rnd.choice(WALLS)); wall = (wall[0], wall[1], wall[2], 1.0)
    h = fl * 3.2 + 0.3
    box(cx, cy, z0, z0 + h, w, d, ang, wall)
    pw = wall[:3] + (0.5,)                                                     # alpha 0.5 = parapet (no windows)
    box(cx, cy, z0 + h, z0 + h + 0.9, w, d, ang, pw, top=False)
    ca, sa = math.cos(ang), math.sin(ang)
    if rnd.random() < 0.55:                                                    # stair room
        ox, oy = rnd.uniform(-w / 4, w / 4), rnd.uniform(-d / 4, d / 4)
        box(cx + ox * ca - oy * sa, cy + ox * sa + oy * ca, z0 + h, z0 + h + 2.6, 3.2, 3.6, ang, pw)
    for k in range(rnd.choice((0, 1, 1, 2))):                                  # black water tanks
        ox, oy = rnd.uniform(-w / 3, w / 3), rnd.uniform(-d / 3, d / 3)
        box(cx + ox * ca - oy * sa, cy + ox * sa + oy * ca, z0 + h, z0 + h + 1.5, 1.3, 1.3, ang + 0.3, (0.02, 0.02, 0.02, 0.25))
me = bpy.data.meshes.new("ACV_fill_houses"); bm.to_mesh(me); bm.free()
ho = bpy.data.objects.new("ACV_fill_houses", me); scn.collection.objects.link(ho)

# material: wall colour, lit windows on a 3 m x 3.2 m grid, parapets and tanks plain
m = bpy.data.materials.new("ACV_fill_houses"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(bs.outputs[0], out.inputs[0])
Lk = nt.links.new


def node(kind, **kw):
    n_ = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n_.inputs: n_.inputs[k].default_value = v
        else: setattr(n_, k, v)
    return n_


def math_(op, a, b):
    n_ = node("ShaderNodeMath", operation=op)
    for i, s in enumerate((a, b)):
        if isinstance(s, (int, float)): n_.inputs[i].default_value = s
        else: Lk(s, n_.inputs[i])
    return n_.outputs[0]


at = node("ShaderNodeAttribute", attribute_name="hc")
geo = node("ShaderNodeNewGeometry")
cr = node("ShaderNodeVectorMath", operation="CROSS_PRODUCT"); Lk(geo.outputs["Normal"], cr.inputs[0]); cr.inputs[1].default_value = (0, 0, 1)
nr = node("ShaderNodeVectorMath", operation="NORMALIZE"); Lk(cr.outputs[0], nr.inputs[0])
dt = node("ShaderNodeVectorMath", operation="DOT_PRODUCT"); Lk(geo.outputs["Position"], dt.inputs[0]); Lk(nr.outputs[0], dt.inputs[1])
sz = node("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Position"], sz.inputs[0])
nz = node("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Normal"], nz.inputs[0])
az = math_("ABSOLUTE", nz.outputs["Z"], 0)
vert = math_("LESS_THAN", az, 0.3)
u = math_("DIVIDE", dt.outputs["Value"], 3.0); v = math_("DIVIDE", sz.outputs["Z"], 3.2)
fu = math_("FRACT", u, 0); fv = math_("FRACT", v, 0)
inu = math_("MULTIPLY", math_("GREATER_THAN", fu, 0.3), math_("LESS_THAN", fu, 0.66))
inv = math_("MULTIPLY", math_("GREATER_THAN", fv, 0.32), math_("LESS_THAN", fv, 0.78))
body = math_("GREATER_THAN", at.outputs["Alpha"], 0.9)
win = math_("MULTIPLY", math_("MULTIPLY", inu, inv), math_("MULTIPLY", vert, body))
cmb = node("ShaderNodeCombineXYZ"); Lk(math_("FLOOR", u, 0), cmb.inputs[0]); Lk(math_("FLOOR", v, 0), cmb.inputs[1])
wn = node("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); Lk(cmb.outputs[0], wn.inputs["Vector"])
lit = math_("MULTIPLY", win, math_("GREATER_THAN", wn.outputs["Value"], 0.80 if NIGHT else 2.0))
warm = node("ShaderNodeMix", data_type="RGBA"); Lk(math_("GREATER_THAN", wn.outputs["Value"], 0.8), warm.inputs[0])
warm.inputs[6].default_value = lin("#FFC27A"); warm.inputs[7].default_value = lin("#E8F0FF")
# walls: attribute colour with grime that darkens toward the ground, windows dark glass when off
gr = node("ShaderNodeTexNoise", Scale=0.35, Detail=6.0); tc = node("ShaderNodeTexCoord"); Lk(tc.outputs["Object"], gr.inputs["Vector"])
grr = node("ShaderNodeMapRange", **{"From Min": 0.35, "From Max": 0.7, "To Min": 0.62, "To Max": 1.0}); Lk(gr.outputs["Fac"], grr.inputs[0])
wc = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); wc.inputs[0].default_value = 1.0
Lk(at.outputs["Color"], wc.inputs[6]); cg = node("ShaderNodeCombineColor"); [Lk(grr.outputs[0], cg.inputs[k]) for k in range(3)]; Lk(cg.outputs[0], wc.inputs[7])
dim = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dim.inputs[0].default_value = 1.0; Lk(wc.outputs[2], dim.inputs[6])
dim.inputs[7].default_value = (0.55, 0.55, 0.55, 1) if NIGHT else (1, 1, 1, 1)
fin = node("ShaderNodeMix", data_type="RGBA"); Lk(win, fin.inputs[0]); Lk(dim.outputs[2], fin.inputs[6]); fin.inputs[7].default_value = lin("#15191D")
Lk(fin.outputs[2], bs.inputs["Base Color"])
ro = node("ShaderNodeMix", data_type="FLOAT"); Lk(win, ro.inputs[0]); ro.inputs[2].default_value = 0.9; ro.inputs[3].default_value = 0.12
Lk(ro.outputs[0], bs.inputs["Roughness"])
Lk(warm.outputs[2], bs.inputs["Emission Color"])
es = math_("MULTIPLY", lit, 2.0); Lk(es, bs.inputs["Emission Strength"])
ho.data.materials.append(m)

# ---- trees in the gaps: low-poly crowns, several greens ----
tb = bmesh.new(); tcl = tb.faces.layers.float_color.new("tc")
GREENS = ["#2F4A22", "#3A5A28", "#27401D", "#445F2C", "#35502A"]
for (x, y, z) in trees:
    for k in range(rnd.randint(1, 3)):
        r_ = rnd.uniform(3.0, 5.5); px, py = x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4)
        g = bmesh.ops.create_icosphere(tb, subdivisions=1, radius=r_)
        col = lin(rnd.choice(GREENS))
        for vv in g["verts"]:
            vv.co.x = vv.co.x + px; vv.co.y = vv.co.y + py; vv.co.z = vv.co.z * 0.85 + z + r_ * 1.5
        for f in {f for vv in g["verts"] for f in vv.link_faces}: f[tcl] = col
        t = bmesh.ops.create_cone(tb, cap_ends=False, segments=5, radius1=0.35, radius2=0.25, depth=r_ * 1.4)
        for vv in t["verts"]:
            vv.co.x += px; vv.co.y += py; vv.co.z += z + r_ * 0.7
        for f in {f for vv in t["verts"] for f in vv.link_faces}: f[tcl] = lin("#3B2E22")
tme = bpy.data.meshes.new("ACV_fill_trees"); tb.to_mesh(tme); tb.free()
to = bpy.data.objects.new("ACV_fill_trees", tme); scn.collection.objects.link(to)
tm = bpy.data.materials.new("ACV_fill_trees"); tm.use_nodes = True; tbs = tm.node_tree.nodes["Principled BSDF"]
ta = tm.node_tree.nodes.new("ShaderNodeAttribute"); ta.attribute_name = "tc"; tm.node_tree.links.new(ta.outputs["Color"], tbs.inputs["Base Color"])
tbs.inputs["Roughness"].default_value = 0.85
to.data.materials.append(tm)

# ---- optional new fixed camera ----
cc = os.environ.get("CF_CAM")
if cc:
    dx, dy, dz, lens = [float(x) for x in cc.split(",")]
    cam = scn.camera
    cam.animation_data_clear()
    for c in list(cam.constraints): cam.constraints.remove(c)
    cam.location = c0 + Vector((dx, dy, dz))
    cam.rotation_euler = (c0 - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if cam.data.animation_data: cam.data.animation_data_clear()

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("city_fill: saved", OUT, flush=True)
