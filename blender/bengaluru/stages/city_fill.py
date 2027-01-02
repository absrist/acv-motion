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


SIGNS = ["#D8262E", "#F2C230", "#2E8B57", "#F4F1E8", "#1F6FB8", "#E86A1C", "#8A2BE2", "#E23C8E"]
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
    def at_(ox, oy): return cx + ox * ca - oy * sa, cy + ox * sa + oy * ca
    slab = (wall[0] * 0.92, wall[1] * 0.92, wall[2] * 0.92, 0.5)
    for f_ in range(1, fl):                                                    # floor slabs show as bands (RCC frame)
        box(cx, cy, z0 + f_ * 3.2 - 0.1, z0 + f_ * 3.2 + 0.14, w + 0.35, d + 0.35, ang, slab)
    face = rnd.choice(((0, 1), (0, -1), (1, 0), (-1, 0)))                     # the street side
    fx, fy = face
    for f_ in range(1, fl):                                                    # balconies on the street side
        if rnd.random() < 0.55:
            bw = (w if fy else d) * rnd.uniform(0.35, 0.6); off = rnd.uniform(-0.2, 0.2) * (w if fy else d)
            depth = 1.2
            ox = off if fy else fx * ((w / 2) + depth / 2); oy = fy * ((d / 2) + depth / 2) if fy else off
            bx, by = at_(ox, oy)
            bwx, bdy = (bw, depth) if fy else (depth, bw)
            zb = z0 + f_ * 3.2
            box(bx, by, zb - 0.12, zb + 0.1, bwx, bdy, ang, slab)
            ox2 = off if fy else fx * ((w / 2) + depth - 0.05); oy2 = fy * ((d / 2) + depth - 0.05) if fy else off
            px_, py_ = at_(ox2, oy2)
            box(px_, py_, zb + 0.1, zb + 1.05, bwx if fy else 0.12, 0.12 if fy else bdy, ang, pw)   # balcony wall
    if rnd.random() < 0.38:                                                    # a shop sign over the ground floor
        sw = (w if fy else d) * rnd.uniform(0.55, 0.9)
        ox = 0 if fy else fx * (w / 2 + 0.12); oy = fy * (d / 2 + 0.12) if fy else 0
        sx_, sy_ = at_(ox, oy)
        sc = lin(rnd.choice(SIGNS)); sc = (sc[0], sc[1], sc[2], 0.75)
        box(sx_, sy_, z0 + 2.75, z0 + 3.55, sw if fy else 0.18, 0.18 if fy else sw, ang, sc)
        ox = 0 if fy else fx * (w / 2 + 0.05); oy = fy * (d / 2 + 0.05) if fy else 0
        sx_, sy_ = at_(ox, oy)
        box(sx_, sy_, z0 + 0.3, z0 + 2.6, sw if fy else 0.1, 0.1 if fy else sw, ang, (0.33, 0.33, 0.33, 0.6))   # shutter, glow behind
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
TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"
def boximg(name, non_color=False, scale=0.25):
    im = bpy.data.images.load(TEX + name, check_existing=True)
    if non_color: im.colorspace_settings.name = "Non-Color"
    t = node("ShaderNodeTexImage", projection="BOX", projection_blend=0.25); t.image = im
    mp = node("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    tco = node("ShaderNodeTexCoord"); Lk(tco.outputs["Object"], mp.inputs["Vector"]); Lk(mp.outputs[0], t.inputs["Vector"]); return t
pl = boximg("white_plaster_02_diff_2k.jpg"); pln = boximg("white_plaster_02_nor_gl_2k.jpg", True); plr = boximg("white_plaster_02_rough_2k.jpg", True)
pm = node("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); pm.inputs[0].default_value = 0.55
Lk(fin.outputs[2], pm.inputs[6]); Lk(pl.outputs["Color"], pm.inputs[7])
Lk(pm.outputs[2], bs.inputs["Base Color"])
nm = node("ShaderNodeNormalMap", Strength=0.35); Lk(pln.outputs["Color"], nm.inputs["Color"]); Lk(nm.outputs[0], bs.inputs["Normal"])
ro = node("ShaderNodeMix", data_type="FLOAT"); Lk(win, ro.inputs[0]); ro.inputs[2].default_value = 0.9; ro.inputs[3].default_value = 0.12
Lk(ro.outputs[0], bs.inputs["Roughness"])
# signs (alpha .75) glow in their own colour; shutters (alpha .6) glow warm through the slats
al = at.outputs["Alpha"]
sign = math_("MULTIPLY", math_("GREATER_THAN", al, 0.7), math_("LESS_THAN", al, 0.8))
shut = math_("MULTIPLY", math_("GREATER_THAN", al, 0.55), math_("LESS_THAN", al, 0.65))
slat = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", sz.outputs["Z"], 0.12), 0), 0.5)
shut_on = math_("MULTIPLY", math_("MULTIPLY", shut, slat), 1.0 if NIGHT else 0.0)
ec1 = node("ShaderNodeMix", data_type="RGBA"); Lk(sign, ec1.inputs[0]); Lk(warm.outputs[2], ec1.inputs[6]); Lk(at.outputs["Color"], ec1.inputs[7])
ec2 = node("ShaderNodeMix", data_type="RGBA"); Lk(shut_on, ec2.inputs[0]); Lk(ec1.outputs[2], ec2.inputs[6]); ec2.inputs[7].default_value = lin("#FFB060")
Lk(ec2.outputs[2], bs.inputs["Emission Color"])
es = math_("ADD", math_("ADD", math_("MULTIPLY", lit, 2.0), math_("MULTIPLY", sign, 3.5 if NIGHT else 0.0)), math_("MULTIPLY", shut_on, 1.2))
Lk(es, bs.inputs["Emission Strength"])
ho.data.materials.append(m)

# ---- trees in the gaps: low-poly crowns, several greens ----
tb = bmesh.new(); tcl = tb.faces.layers.float_color.new("tc")
GREENS = ["#2F4A22", "#3A5A28", "#27401D", "#445F2C", "#35502A"]
def palm(px, py, z):
    """low-poly coconut palm: a leaning 6-sided trunk and 8 drooping fronds"""
    H = rnd.uniform(9.0, 14.0); lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(0.6, 1.6)
    top = Vector((px, py, z)) + Vector((0, 0, H)) + lean
    segs = 4; prev = None
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        a0 = Vector((px, py, z)) + Vector((0, 0, H * t0)) + lean * t0 * t0
        a1 = Vector((px, py, z)) + Vector((0, 0, H * t1)) + lean * t1 * t1
        c = bmesh.ops.create_cone(tb, cap_ends=False, segments=6, radius1=0.24 - 0.05 * t0, radius2=0.24 - 0.05 * t1, depth=(a1 - a0).length)
        q = (a1 - a0).to_track_quat("Z", "Y")
        for vv in c["verts"]: vv.co = q @ vv.co + (a0 + a1) / 2
        for f in {f for vv in c["verts"] for f in vv.link_faces}: f[tcl] = lin("#5A4A3A")
    fc = lin(rnd.choice(["#3F6A2A", "#4C7430", "#355E25"]))
    for k in range(8):
        ang = k * math.tau / 8 + rnd.uniform(-0.2, 0.2); L_ = rnd.uniform(4.0, 5.5)
        d_ = Vector((math.cos(ang), math.sin(ang), 0))
        side = Vector((-d_.y, d_.x, 0)) * 0.55
        pts = [top + d_ * L_ * u + Vector((0, 0, 1.2 * u - 3.2 * u * u)) for u in (0.0, 0.35, 0.7, 1.0)]
        vs = []
        for j, pp in enumerate(pts):
            wdt = (0.15, 1.0, 0.8, 0.1)[j]
            vs.append((tb.verts.new(pp + side * wdt), tb.verts.new(pp - side * wdt)))
        for j in range(3):
            f = tb.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1])); f[tcl] = fc


for (x, y, z) in trees:
    if rnd.random() < 0.4:
        for k in range(rnd.randint(1, 3)): palm(x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4), z)
        continue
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
tbs.inputs["Roughness"].default_value = 0.8
try: tbs.inputs["Subsurface Weight"].default_value = 0.0
except Exception: pass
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
