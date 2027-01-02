"""city_fill.py: fill the empty plots of a Living Terrain scene with dense Bengaluru houses, roof dressing and trees.

OSM has footprints for only some buildings, so a realistic shot looks empty between the roads. This script
casts rays down on a grid around the aim point and puts a house only where the ray lands on bare terrain
(never on a road, flyover, lake, drain or a real building). Real photos (01 Research/Images/Silk Board real refs v1):
3 to 5 storeys, cream, white, pale pink and light blue walls, flat roofs with black water tanks and stair rooms,
a few taller blocks, trees in the gaps.

v3 (2 Jan 2027): the street side of a house faces the nearest road (found by rays); houses on main roads are taller
and get lit shops with signs; setback top floors, balconies with tube lights, sunshade ledges, floor bands;
roofs with 8-sided black tanks, solar water heaters, blue tarps, grey, white or red-oxide slabs; the OSM
buildings' flat roofs get the same tanks; rain-tree clusters and coconut palms. Low-poly on purpose (flat faces,
few polygons): the realism comes from the light, the PBR maps and the amount of detail.

usage: blender -b <scene.blend> --python city_fill.py -- <out.blend> [radius_m 1300] [cell_m 15]
env:   CF_NIGHT=1 lit windows; CF_CAM="dx,dy,dz,lens" moves the camera relative to the aim point (fixed camera)
       CF_CENTER="x,y" fill around this point instead of the aim; CF_FRUST=1 only where the camera looks (wide aerials:
       a 3 km view took over 15 min without it); CF_FAR=m no fill farther than this from the camera;
       CF_TREES=1 every tree of the build becomes one of these rain trees or palms (the stylised map trees go)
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
if os.environ.get("CF_CENTER"):
    _cc = [float(v) for v in os.environ["CF_CENTER"].split(",")]; c0 = Vector((_cc[0], _cc[1], c0.z))
from bpy_extras.object_utils import world_to_camera_view as _w2c
_FR = os.environ.get("CF_FRUST") == "1"; _FAR = float(os.environ.get("CF_FAR", "1e9"))
_camo = scn.camera; _CP = _camo.matrix_world.translation.copy()


def inview(x, y):
    """is (x, y) where the fixed camera looks (with a margin), and near enough"""
    if math.hypot(x - _CP.x, y - _CP.y) > _FAR: return False
    if not _FR: return True
    for z_ in (c0.z + 40.0, c0.z + 75.0):
        v = _w2c(scn, _camo, Vector((x, y, z_)))
        if v.z > 0 and -0.12 < v.x < 1.12 and -0.2 < v.y < 1.12: return True
    return False
MAIN = {"ACV_road_primary", "ACV_road_secondary", "ACV_road_major", "ACV_junction_roads", "ACV_flyovers"}
MINOR = {"ACV_road_tertiary", "ACV_road_minor"}
SIDES = ((0, 1), (0, -1), (1, 0), (-1, 0))


def lin(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [a])


def hit(x, y):
    """(object name, z, normal) of what a ray straight down at (x, y) lands on first (the haze box is skipped)"""
    o = Vector((x, y, 900.0))
    for _ in range(4):
        h, loc, nor, idx, ob, mx = scn.ray_cast(dg, o, Vector((0, 0, -1)))
        if not h or ob is None: return None, None, None
        if "haze" in ob.name.lower(): o = loc + Vector((0, 0, -0.05)); continue
        return ob.name, loc.z, nor
    return None, None, None


def pick(weighted):
    t = rnd.random() * sum(w for _, w in weighted)
    for v, w in weighted:
        t -= w
        if t <= 0: return v
    return weighted[-1][0]


WALLS = [("#EFE6D2", 4), ("#F3F1EC", 4), ("#E6D08A", 2), ("#A9D3B0", 2), ("#93BEDF", 2), ("#E8A47E", 2), ("#F0DDA6", 2),   # 2 Jan: Bengaluru colours
         ("#C9B6DE", 1), ("#DDA98F", 1), ("#BFD98E", 1), ("#D7D5CF", 2), ("#C8795A", 1), ("#7FB9B0", 1), ("#EDC860", 1)]
ROOFS = [("#9A968D", 55), ("#D9D7D0", 30), ("#93503C", 10), ("#6E6A62", 5)]
SIGNS = ["#D8262E", "#F2C230", "#2E8B57", "#F4F1E8", "#1F6FB8", "#E86A1C", "#F2A33A", "#24C6D8", "#19A7A0"]   # no pink or purple
# face codes: the alpha of the "hc" face colour tells the material what a face is
BODY, BLIGHT, SIGN, SHOP, SHUT, PLAIN, TARP, ROOF, SOLAR, STEEL, TANK = 1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.45, 0.4, 0.35, 0.3, 0.25

# ---- where the houses go ----
houses, trees = [], []
n = int(RAD // CELL)
for i in range(-n, n + 1):
    if (i + n) % 15 == 0: print("city_fill: row", i + n, "of", 2 * n + 1, "houses so far", len(houses), flush=True)
    for j in range(-n, n + 1):
        cx = c0.x + i * CELL + rnd.uniform(-1.5, 1.5); cy = c0.y + j * CELL + rnd.uniform(-1.5, 1.5)
        if math.hypot(cx - c0.x, cy - c0.y) > RAD or not inview(cx, cy): continue
        ang = math.radians(8.0 * noise.noise(Vector((cx / 400.0, cy / 400.0, 0.3))) + 4.0)   # layouts run roughly N-S
        w = rnd.uniform(9.5, CELL - 1.8); d = rnd.uniform(9.5, CELL - 1.8)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(0, 0)] + [(sx * (w / 2 + 1.0), sy * (d / 2 + 1.0)) for sx in (-1, 1) for sy in (-1, 1)] + [(0, d / 2 + 1), (0, -d / 2 - 1), (w / 2 + 1, 0), (-w / 2 - 1, 0)]
        zs = []
        for px, py in pts:
            nm, z, _ = hit(cx + px * ca - py * sa, cy + px * sa + py * ca)
            if nm != terrain.name: break
            zs.append(z)
        if len(zs) < len(pts):
            continue
        if rnd.random() < 0.13:                                                  # a gap with a tree or two
            trees.append((cx, cy, min(zs))); continue
        best = None                                                              # the side that faces a road
        for fx, fy in SIDES:
            for dist in (4.0, 8.0):
                ox, oy = fx * (w / 2 + dist), fy * (d / 2 + dist)
                nm, _, _ = hit(cx + ox * ca - oy * sa, cy + ox * sa + oy * ca)
                k = 2 if nm in MAIN else (1 if nm in MINOR else 0)
                if k:
                    if best is None or k > best[0]: best = (k, (fx, fy))
                    break
        roadk, street = best if best else (0, rnd.choice(SIDES))
        u = rnd.random()
        fl = rnd.randint(2, 3) if u < 0.6 else (4 if u < 0.92 else rnd.randint(5, 7))   # south Bengaluru: mostly G+2, G+3
        if roadk == 2: fl = min(7, fl + rnd.choice((0, 1, 1, 2)))                       # main roads: taller, shops below
        houses.append((cx, cy, min(zs) - 0.5, w, d, ang, fl, street, roadk))
print("city_fill: houses", len(houses), "tree spots", len(trees), "on main roads", sum(1 for h in houses if h[8] == 2), flush=True)

# ---- geometry helpers (a house's local frame: H = (cx, cy, cos, sin)) ----
bm = bmesh.new()
cl = bm.faces.layers.float_color.new("hc")
zl = bm.faces.layers.float.new("hz")          # the house's ground level: window rows count from it
ZB = [0.0]


def quad(vs, col):
    f = bm.faces.new(vs); f[cl] = col; f[zl] = ZB[0]; return f


def lbox(H, ox, oy, sx, sy, z0, z1, col, top=True, topcol=None):
    cx, cy, ca, sa = H
    vs = []
    for zz in (z0, z1):
        for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = ox + px * sx / 2, oy + py * sy / 2
            vs.append(bm.verts.new((cx + x * ca - y * sa, cy + x * sa + y * ca, zz)))
    if top: quad([vs[k] for k in (4, 5, 6, 7)], topcol or col)
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): quad([vs[k] for k in f], col)


def lcyl(H, ox, oy, r, z0, z1, col, seg=8):
    cx, cy, ca, sa = H
    rings = []
    for zz in (z0, z1):
        rr = []
        for k in range(seg):
            a = k * math.tau / seg; x, y = ox + r * math.cos(a), oy + r * math.sin(a)
            rr.append(bm.verts.new((cx + x * ca - y * sa, cy + x * sa + y * ca, zz)))
        rings.append(rr)
    quad(rings[1], col)
    for k in range(seg):
        k2 = (k + 1) % seg; quad([rings[0][k], rings[0][k2], rings[1][k2], rings[1][k]], col)


def solar(H, ox, oy, zr):
    """a solar water heater: a glass panel tilted 20 degrees to the south, a steel tank along its top edge"""
    cx, cy, ca, sa = H
    sx, sy, t = 2.0, 1.15, math.radians(20)

    def P(x, y, z): return bm.verts.new((cx + x * ca - y * sa, cy + x * sa + y * ca, z))
    y0, y1 = oy - sy / 2 * math.cos(t), oy + sy / 2 * math.cos(t)
    z0, z1 = zr + 0.35, zr + 0.35 + sy * math.sin(t)
    quad([P(ox - sx / 2, y0, z0), P(ox + sx / 2, y0, z0), P(ox + sx / 2, y1, z1), P(ox - sx / 2, y1, z1)], lin("#1C2B45", SOLAR))
    r = 0.24; rings = []
    for xx in (ox - sx / 2 - 0.1, ox + sx / 2 + 0.1):
        rings.append([P(xx, y1 + 0.2 + r * math.cos(k * math.tau / 6), z1 + 0.15 + r * math.sin(k * math.tau / 6)) for k in range(6)])
    col = lin("#C9CED2", STEEL)
    for k in range(6):
        k2 = (k + 1) % 6; quad([rings[0][k], rings[0][k2], rings[1][k2], rings[1][k]], col)
    quad(rings[0][::-1], col); quad(rings[1], col)


def tanks(H, rx, ry, rw, rd, rz, n_):
    for k in range(n_):
        tc_ = pick([(lin("#0B0B0B", TANK), 85), (lin("#D9DCDD", STEEL), 8), (lin("#2F5E9E", STEEL), 7)])
        lcyl(H, rx + rnd.uniform(-rw / 3, rw / 3), ry + rnd.uniform(-rd / 3, rd / 3), rnd.uniform(0.55, 0.75), rz, rz + rnd.uniform(1.1, 1.5), tc_)


# ---- the houses ----
for (cx, cy, z0, w, d, ang, fl, street, roadk) in houses:
    H = (cx, cy, math.cos(ang), math.sin(ang)); fx, fy = street; ZB[0] = z0
    wc = lin(pick(WALLS)); body = wc[:3] + (BODY,); plain = wc[:3] + (PLAIN,)
    slab = tuple(x * 0.86 for x in wc[:3]) + (PLAIN,)
    roofc = lin(pick(ROOFS), ROOF)
    setback = fl >= 3 and rnd.random() < 0.45                                  # the top floor is one room, the rest a terrace
    nb = fl - 1 if setback else fl
    hb = nb * 3.2 + 0.3
    lbox(H, 0, 0, w, d, z0, z0 + hb, body, topcol=roofc)
    lbox(H, 0, 0, w, d, z0 + hb, z0 + hb + 0.9, plain, top=False)             # roof parapet
    for f_ in range(1, nb + 1):                                                # floor bands (the RCC slabs)
        zf = z0 + f_ * 3.2
        lbox(H, 0, 0, w + 0.24, d + 0.24, zf - 0.1, zf + 0.12, slab)
    if rnd.random() < 0.5:                                                     # sunshade ledges over the window rows
        for f_ in range(nb):
            zc = z0 + f_ * 3.2 + 2.5
            lbox(H, 0, 0, w + 1.0, d + 1.0, zc, zc + 0.07, slab)
    sides = [street] + ([rnd.choice([s for s in SIDES if s != street])] if rnd.random() < 0.33 else [])
    for (sx_, sy_) in sides:                                                   # balconies, some with a tube light
        along = w if sy_ else d
        for f_ in range(1, nb):
            if rnd.random() >= 0.6: continue
            bw = along * rnd.uniform(0.35, 0.65); off = rnd.uniform(-0.2, 0.2) * along; dep = 1.3
            zb = z0 + f_ * 3.2
            if sy_:
                box1 = (off, sy_ * (d / 2 + dep / 2), bw, dep); box2 = (off, sy_ * (d / 2 + dep - 0.06), bw, 0.12); lt = (off, sy_ * (d / 2 + 0.03), 0.9, 0.06)
            else:
                box1 = (sx_ * (w / 2 + dep / 2), off, dep, bw); box2 = (sx_ * (w / 2 + dep - 0.06), off, 0.12, bw); lt = (sx_ * (w / 2 + 0.03), off, 0.06, 0.9)
            lbox(H, *box1, zb - 0.12, zb + 0.1, slab)
            lbox(H, *box2, zb + 0.1, zb + 1.05, plain)
            if NIGHT and rnd.random() < 0.3:
                lbox(H, *lt, zb + 2.55, zb + 2.62, lin("#EEF4FF", BLIGHT))
    if rnd.random() < (0.06, 0.35, 0.85)[roadk]:                              # a shop on the ground floor of the street side
        along = w if fy else d; sw = along * rnd.uniform(0.7, 0.92)

        def fc_(o, t): return (0, fy * (d / 2 + o), sw, t) if fy else (fx * (w / 2 + o), 0, t, sw)
        lbox(H, *fc_(0.04, 0.08), z0 + 0.3, z0 + 2.7, lin("#FFD9A0", SHOP) if rnd.random() < 0.8 else (0.3, 0.3, 0.3, SHUT))
        lbox(H, *fc_(0.14, 0.2), z0 + 2.75, z0 + 3.45, lin(rnd.choice(SIGNS), SIGN))
        if rnd.random() < 0.4:                                                 # a tin awning
            lbox(H, *fc_(0.6, 1.1), z0 + 2.58, z0 + 2.64, lin("#7D7F80", STEEL))
    if setback:
        rw, rd = w * 0.5, d * 0.55
        rx, ry = -fx * (w - rw) / 2 * 0.8, -fy * (d - rd) / 2 * 0.8          # the room sits at the back, the terrace in front
        lbox(H, rx, ry, rw, rd, z0 + hb, z0 + hb + 3.2, body, topcol=roofc)
        lbox(H, rx, ry, rw, rd, z0 + hb + 3.2, z0 + hb + 3.7, plain, top=False)
        tanks(H, rx, ry, rw, rd, z0 + hb + 3.2, pick([(0, 1), (1, 4), (2, 3), (3, 1)]))
        sxy = (fx * w * 0.22, fy * d * 0.22)
    else:
        if rnd.random() < 0.55:                                                # stair room
            ox, oy = rnd.uniform(-w / 4, w / 4), rnd.uniform(-d / 4, d / 4)
            lbox(H, ox, oy, 3.2, 3.6, z0 + hb, z0 + hb + 2.6, plain, topcol=roofc)
            tanks(H, ox, oy, 3.2, 3.6, z0 + hb + 2.6, pick([(0, 3), (1, 3), (2, 1)]))
        tanks(H, 0, 0, w, d, z0 + hb, pick([(0, 2), (1, 3), (2, 2)]))
        sxy = (rnd.uniform(-w / 4, w / 4), rnd.uniform(-d / 4, d / 4))
    if rnd.random() < 0.22 and w > 9 and d > 9:
        solar(H, sxy[0], sxy[1], z0 + hb)
    if rnd.random() < 0.07:                                                    # a tarpaulin on the roof
        lbox(H, rnd.uniform(-w / 5, w / 5), rnd.uniform(-d / 5, d / 5), rnd.uniform(3, 5), rnd.uniform(2.5, 4), z0 + hb, z0 + hb + 0.06,
             lin(pick([("#2D64AD", 8), ("#3A7A4A", 1), ("#B8442F", 1)]), TARP))

# ---- the OSM buildings' flat roofs: the same black tanks, stair rooms and solar heaters ----
nr = 0
m_ = int(RAD // 12.0)
for i in range(-m_, m_ + 1):
    for j in range(-m_, m_ + 1):
        x, y = c0.x + i * 12.0 + rnd.uniform(-3, 3), c0.y + j * 12.0 + rnd.uniform(-3, 3)
        if math.hypot(x - c0.x, y - c0.y) > RAD or rnd.random() > 0.55 or not inview(x, y): continue
        nm, z, nor = hit(x, y)
        if nm != "ACV_buildings" or nor is None or nor.z < 0.95: continue
        ok = all(abs((hit(x + ex, y + ey)[1] or -1e9) - z) < 0.05 for ex, ey in ((2.2, 0), (-2.2, 0), (0, 2.2), (0, -2.2)))
        if not ok: continue
        ZB[0] = z - 3.0
        H = (x, y, 1.0, 0.0); u = rnd.random()
        if u < 0.07:
            lbox(H, 0, 0, 2.6, 3.0, z, z + 2.4, lin(pick([("#A9A397", 3), ("#B8AE9C", 2), ("#9C9A94", 2)]), PLAIN), topcol=lin(pick(ROOFS), ROOF))
            tanks(H, 0, 0, 3.0, 3.4, z + 2.6, rnd.choice((1, 2)))
        elif u < 0.2:
            solar(H, 0, 0, z)
        else:
            tanks(H, 0, 0, 3.0, 3.0, z, rnd.choice((1, 1, 2, 3)))
        nr += 1
print("city_fill: OSM roof items", nr, flush=True)

# ---- street lights over the inner lanes (mostly white LED, some old sodium): the blocks are lit from the street ----
nl = 0
if NIGHT:
    led = bpy.data.lights.new("lane_led", "SPOT"); led.energy = 450.0; led.color = (0.88, 0.93, 1.0)
    sod = bpy.data.lights.new("lane_sodium", "SPOT"); sod.energy = 650.0; sod.color = (1.0, 0.62, 0.3)
    for ld in (led, sod): ld.spot_size = math.radians(125); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.15
    lcoll = bpy.data.collections.new("CF_lane_lights"); scn.collection.children.link(lcoll)
    g = 28.0; m2 = int(RAD // g)
    for i in range(-m2, m2 + 1):
        for j in range(-m2, m2 + 1):
            x, y = c0.x + i * g + rnd.uniform(-6, 6), c0.y + j * g + rnd.uniform(-6, 6)
            r = math.hypot(x - c0.x, y - c0.y)
            if r > RAD: continue
            nm, z, _ = hit(x, y)
            if nm not in MINOR: continue
            ZB[0] = z; H = (x, y, 1.0, 0.0); warm = rnd.random() < 0.25
            lbox(H, 0, 0, 0.14, 0.14, z, z + 7.0, lin("#5E6164", STEEL))                      # pole
            lbox(H, 0.55, 0, 1.1, 0.1, z + 6.9, z + 7.0, lin("#5E6164", STEEL))                 # arm
            lbox(H, 1.05, 0, 0.55, 0.25, z + 6.78, z + 6.9, lin("#FFB060" if warm else "#EEF4FF", BLIGHT))
            if r < 750:
                lo = bpy.data.objects.new("lane_%04d" % nl, sod if warm else led); lcoll.objects.link(lo)
                lo.location = (x + 1.05, y, z + 6.7)
            nl += 1
print("city_fill: lane lights", nl, flush=True)
me = bpy.data.meshes.new("ACV_fill_houses"); bm.to_mesh(me); bm.free()
ho = bpy.data.objects.new("ACV_fill_houses", me); scn.collection.objects.link(ho)

# ---- material: codes -> walls with real-size windows, dark glass, lit rooms, shops, signs, tube lights, roofs ----
m = bpy.data.materials.new("ACV_fill_houses"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(bs.outputs[0], out.inputs[0])
Lk = nt.links.new


def node(kind, **kw):
    n_ = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n_.inputs: n_.inputs[k].default_value = v
        else: setattr(n_, k, v)
    return n_


def M_(op, a, b=None):
    n_ = node("ShaderNodeMath", operation=op)
    for i, s in enumerate((a, b)):
        if s is None: continue
        if isinstance(s, (int, float)): n_.inputs[i].default_value = s
        else: Lk(s, n_.inputs[i])
    return n_.outputs[0]


def band(s, a, b): return M_("MULTIPLY", M_("GREATER_THAN", s, a), M_("LESS_THAN", s, b))


def mixc(f, a, b):
    n_ = node("ShaderNodeMix", data_type="RGBA"); Lk(f, n_.inputs[0])
    for i, s in ((6, a), (7, b)):
        if isinstance(s, tuple): n_.inputs[i].default_value = s
        else: Lk(s, n_.inputs[i])
    return n_.outputs[2]


def mixv(f, a, b):
    n_ = node("ShaderNodeMix", data_type="FLOAT"); Lk(f, n_.inputs[0])
    for i, s in ((2, a), (3, b)):
        if isinstance(s, (int, float)): n_.inputs[i].default_value = s
        else: Lk(s, n_.inputs[i])
    return n_.outputs[0]


def ramp_(fac, stops):
    r = node("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; el = r.color_ramp.elements
    while len(el) > 1: el.remove(el[-1])
    el[0].position, el[0].color = stops[0][0], lin(stops[0][1])
    for p, c in stops[1:]:
        e = el.new(p); e.color = lin(c)
    Lk(fac, r.inputs[0]); return r.outputs[0]


at = node("ShaderNodeAttribute", attribute_name="hc"); hz = node("ShaderNodeAttribute", attribute_name="hz")
code = at.outputs["Alpha"]


def is_(c): return M_("LESS_THAN", M_("ABSOLUTE", M_("SUBTRACT", code, c)), 0.024)


geo = node("ShaderNodeNewGeometry")
cr = node("ShaderNodeVectorMath", operation="CROSS_PRODUCT"); Lk(geo.outputs["Normal"], cr.inputs[0]); cr.inputs[1].default_value = (0, 0, 1)
nr_ = node("ShaderNodeVectorMath", operation="NORMALIZE"); Lk(cr.outputs[0], nr_.inputs[0])
dt = node("ShaderNodeVectorMath", operation="DOT_PRODUCT"); Lk(geo.outputs["Position"], dt.inputs[0]); Lk(nr_.outputs[0], dt.inputs[1])
sz = node("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Position"], sz.inputs[0])
nz = node("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Normal"], nz.inputs[0])
vert = M_("LESS_THAN", M_("ABSOLUTE", nz.outputs["Z"]), 0.3)
zr = M_("SUBTRACT", sz.outputs["Z"], hz.outputs["Fac"])
u = M_("DIVIDE", dt.outputs["Value"], 3.0); v = M_("DIVIDE", zr, 3.2)
body = is_(BODY)
win = M_("MULTIPLY", M_("MULTIPLY", band(M_("FRACT", u), 0.26, 0.74), band(M_("FRACT", v), 0.28, 0.78)), M_("MULTIPLY", vert, body))
cmb = node("ShaderNodeCombineXYZ"); Lk(M_("FLOOR", u), cmb.inputs[0]); Lk(M_("FLOOR", v), cmb.inputs[1]); Lk(hz.outputs["Fac"], cmb.inputs[2])
wn = node("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); Lk(cmb.outputs[0], wn.inputs["Vector"])
of = node("ShaderNodeVectorMath", operation="ADD"); Lk(cmb.outputs[0], of.inputs[0]); of.inputs[1].default_value = (0.37, 0.71, 0.13)
wn2 = node("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); Lk(of.outputs[0], wn2.inputs["Vector"])
r1, r2 = wn.outputs["Value"], wn2.outputs["Value"]
lit = M_("MULTIPLY", win, M_("GREATER_THAN", r1, 0.78 if NIGHT else 2.0))
wcol = ramp_(r2, [(0.0, "#FFB46A"), (0.3, "#FFD9A3"), (0.55, "#FFF3DE"), (0.7, "#DDEBFF"), (0.9, "#C4F2E4")])
# base colour: wall x grime, a plaster texture on top; glass in the windows; roofs of concrete
gr = node("ShaderNodeTexNoise", Scale=0.35, Detail=6.0); tc = node("ShaderNodeTexCoord"); Lk(tc.outputs["Object"], gr.inputs["Vector"])
grr = node("ShaderNodeMapRange", **{"From Min": 0.35, "From Max": 0.7, "To Min": 0.62, "To Max": 1.0}); Lk(gr.outputs["Fac"], grr.inputs[0])
mp = node("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.14, 0.14, 0.035); Lk(tc.outputs["Object"], mp.inputs["Vector"])
st = node("ShaderNodeTexNoise", Scale=5.0, Detail=3.0); Lk(mp.outputs[0], st.inputs["Vector"])
stn = node("ShaderNodeMapRange", **{"From Min": 0.55, "From Max": 0.78, "To Min": 1.0, "To Max": 0.8}); Lk(st.outputs["Fac"], stn.inputs[0])
g2 = M_("MULTIPLY", grr.outputs[0], stn.outputs[0])
cg = node("ShaderNodeCombineColor"); [Lk(g2, cg.inputs[k]) for k in range(3)]
wc = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); wc.inputs[0].default_value = 1.0
Lk(at.outputs["Color"], wc.inputs[6]); Lk(cg.outputs[0], wc.inputs[7])
TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"   # the same files on both machines:
if not os.path.isdir(TEX):    # the Mac (and a PC without S:) uses the tools copy
    TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "blender-assets", "polyhaven", "textures").replace("\\", "/") + "/"


def boximg(name, non_color=False, scale=0.25):
    im = bpy.data.images.load(TEX + name, check_existing=True)
    if non_color: im.colorspace_settings.name = "Non-Color"
    t = node("ShaderNodeTexImage", projection="BOX", projection_blend=0.25); t.image = im
    mp_ = node("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (scale, scale, scale)
    tco = node("ShaderNodeTexCoord"); Lk(tco.outputs["Object"], mp_.inputs["Vector"]); Lk(mp_.outputs[0], t.inputs["Vector"]); return t


pl = boximg("white_plaster_02_diff_2k.jpg"); pln = boximg("white_plaster_02_nor_gl_2k.jpg", True)
cc = boximg("concrete_floor_worn_001_diff_2k.jpg", False, 0.12)
pm = node("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); pm.inputs[0].default_value = 0.3
Lk(wc.outputs[2], pm.inputs[6]); Lk(pl.outputs["Color"], pm.inputs[7])
roofm = is_(ROOF)
rm_ = node("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); rm_.inputs[0].default_value = 0.75
Lk(wc.outputs[2], rm_.inputs[6]); Lk(cc.outputs["Color"], rm_.inputs[7])
wall = mixc(roofm, pm.outputs[2], rm_.outputs[2])
if NIGHT:
    dimc = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dimc.inputs[0].default_value = 1.0
    Lk(wall, dimc.inputs[6]); dimc.inputs[7].default_value = (0.75, 0.75, 0.75, 1); wall = dimc.outputs[2]
shut = is_(SHUT)
slat = M_("MULTIPLY", shut, M_("LESS_THAN", M_("FRACT", M_("DIVIDE", sz.outputs["Z"], 0.12)), 0.5))
wall = mixc(slat, wall, lin("#2A2C2E"))
base = mixc(win, wall, lin("#161B20"))
Lk(base, bs.inputs["Base Color"])
nm = node("ShaderNodeNormalMap", Strength=0.3); Lk(pln.outputs["Color"], nm.inputs["Color"]); Lk(nm.outputs[0], bs.inputs["Normal"])
# roughness and metal: glass and solar glass shiny, tanks satin plastic, steel a little metallic, damp patches on roofs
wet = node("ShaderNodeTexNoise", Scale=0.08, Detail=4.0); Lk(tc.outputs["Object"], wet.inputs["Vector"])
wetr = node("ShaderNodeMapRange", **{"From Min": 0.55, "From Max": 0.62, "To Min": 0.82, "To Max": 0.35}); Lk(wet.outputs["Fac"], wetr.inputs[0])
ro = mixv(roofm, 0.85, wetr.outputs[0])
ro = mixv(win, ro, 0.08); ro = mixv(is_(SOLAR), ro, 0.05); ro = mixv(is_(TANK), ro, 0.45); ro = mixv(is_(STEEL), ro, 0.35); ro = mixv(is_(TARP), ro, 0.6)
Lk(ro, bs.inputs["Roughness"])
Lk(M_("MULTIPLY", is_(STEEL), 0.6), bs.inputs["Metallic"])
# light: windows, shop interiors, signs in their own colour, tube lights on balconies
sign, shop, blt = is_(SIGN), is_(SHOP), is_(BLIGHT)
ec = mixc(sign, wcol, at.outputs["Color"]); ec = mixc(shop, ec, lin("#FFD6A0")); ec = mixc(blt, ec, at.outputs["Color"])
Lk(ec, bs.inputs["Emission Color"])
if NIGHT:
    es = M_("ADD", M_("MULTIPLY", lit, M_("ADD", 1.2, M_("MULTIPLY", r2, 1.2))), M_("MULTIPLY", sign, 1.3))
    es = M_("ADD", es, M_("ADD", M_("MULTIPLY", shop, 2.2), M_("MULTIPLY", blt, 16.0)))
    Lk(es, bs.inputs["Emission Strength"])
ho.data.materials.append(m)

# ---- trees in the gaps: rain-tree clusters (low-poly, one green per face) and coconut palms ----
tb = bmesh.new(); tcl = tb.faces.layers.float_color.new("tc")
GREENS = ["#2F4A22", "#3A5A28", "#27401D", "#445F2C", "#35502A", "#4A6A30"]


def shade(f, base):
    s = rnd.uniform(0.8, 1.18); f[tcl] = (base[0] * s, base[1] * s, base[2] * s, 1.0)


def rain_tree(px, py, z):
    Hc = rnd.uniform(8.0, 12.5); R = rnd.uniform(4.0, 6.5)
    t = bmesh.ops.create_cone(tb, cap_ends=False, segments=6, radius1=0.42, radius2=0.22, depth=Hc * 0.7)
    for vv in t["verts"]: vv.co += Vector((px, py, z + Hc * 0.35))
    for f in {f for vv in t["verts"] for f in vv.link_faces}: f[tcl] = lin("#3B2E22")
    base = lin(rnd.choice(GREENS))
    for k in range(rnd.randint(3, 5)):
        r_ = R * rnd.uniform(0.45, 0.72); a = rnd.uniform(0, math.tau); dd = rnd.uniform(0, R * 0.55)
        gx, gy, gz = px + dd * math.cos(a), py + dd * math.sin(a), z + Hc - r_ * 0.25 + rnd.uniform(-0.8, 0.8)
        g = bmesh.ops.create_icosphere(tb, subdivisions=1, radius=r_)
        for vv in g["verts"]: vv.co = Vector((vv.co.x + gx, vv.co.y + gy, vv.co.z * 0.62 + gz))
        for f in {f for vv in g["verts"] for f in vv.link_faces}: shade(f, base)


def palm(px, py, z):
    """low-poly coconut palm: a leaning 6-sided trunk and 9 drooping fronds"""
    H = rnd.uniform(9.0, 14.0); lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(0.6, 1.6)
    top = Vector((px, py, z)) + Vector((0, 0, H)) + lean
    for i in range(4):
        t0, t1 = i / 4, (i + 1) / 4
        a0 = Vector((px, py, z)) + Vector((0, 0, H * t0)) + lean * t0 * t0
        a1 = Vector((px, py, z)) + Vector((0, 0, H * t1)) + lean * t1 * t1
        c = bmesh.ops.create_cone(tb, cap_ends=False, segments=6, radius1=0.24 - 0.05 * t0, radius2=0.24 - 0.05 * t1, depth=(a1 - a0).length)
        q = (a1 - a0).to_track_quat("Z", "Y")
        for vv in c["verts"]: vv.co = q @ vv.co + (a0 + a1) / 2
        for f in {f for vv in c["verts"] for f in vv.link_faces}: f[tcl] = lin("#5A4A3A")
    base = lin(rnd.choice(["#3F6A2A", "#4C7430", "#355E25"]))
    for k in range(9):
        ang = k * math.tau / 9 + rnd.uniform(-0.2, 0.2); L_ = rnd.uniform(4.0, 5.5)
        d_ = Vector((math.cos(ang), math.sin(ang), 0)); side = Vector((-d_.y, d_.x, 0)) * 0.55
        pts = [top + d_ * L_ * u_ + Vector((0, 0, 1.2 * u_ - 3.2 * u_ * u_)) for u_ in (0.0, 0.35, 0.7, 1.0)]
        vs = [(tb.verts.new(pp + side * wdt), tb.verts.new(pp - side * wdt)) for pp, wdt in zip(pts, (0.15, 1.0, 0.8, 0.1))]
        for j in range(3):
            shade(tb.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1])), base)


for (x, y, z) in trees:
    if rnd.random() < 0.4:
        for k in range(rnd.randint(1, 3)): palm(x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4), z)
    else:
        for k in range(rnd.randint(1, 2)): rain_tree(x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3), z)
tme = bpy.data.meshes.new("ACV_fill_trees"); tb.to_mesh(tme); tb.free()
to = bpy.data.objects.new("ACV_fill_trees", tme); scn.collection.objects.link(to)
tm = bpy.data.materials.new("ACV_fill_trees"); tm.use_nodes = True; tbs = tm.node_tree.nodes["Principled BSDF"]
ta = tm.node_tree.nodes.new("ShaderNodeAttribute"); ta.attribute_name = "tc"; tm.node_tree.links.new(ta.outputs["Color"], tbs.inputs["Base Color"])
tbs.inputs["Roughness"].default_value = 0.75
to.data.materials.append(tm)

# ---- CF_TREES=1: the build's stylised trees take these shapes (same places, same sizes) ----
if os.environ.get("CF_TREES") == "1":
    def _tpl_mesh(kind, seed):
        global tb, tcl
        keep = (tb, tcl); tb = bmesh.new(); tcl = tb.faces.layers.float_color.new("tc"); rnd.seed(seed)
        (palm if kind == "palm" else rain_tree)(0.0, 0.0, 0.0)
        me = bpy.data.meshes.new("ACV_treereal_" + kind + str(seed)); tb.to_mesh(me); tb.free(); tb, tcl = keep
        return me
    nsw = 0
    for tpl in [o for o in bpy.data.objects if o.name.startswith("ACV_tree_tpl_") or o.name == "ACV_tree_template"]:
        import numpy as _np
        old = tpl.data; vs = _np.empty(len(old.vertices) * 3, _np.float32); old.vertices.foreach_get("co", vs); vs = vs.reshape(-1, 3)
        h_old = float(vs[:, 2].max() - vs[:, 2].min())
        kind = "palm" if "palm" in tpl.name else "rain"
        me = _tpl_mesh(kind, 100 + nsw)
        vn = _np.empty(len(me.vertices) * 3, _np.float32); me.vertices.foreach_get("co", vn); vn = vn.reshape(-1, 3)
        k_ = 0.85 * h_old / max(1e-3, float(vn[:, 2].max()))
        vn *= k_; me.vertices.foreach_set("co", vn.ravel()); me.update()
        me.materials.append(tm); tpl.data = me; nsw += 1
    print("city_fill: build trees now rain trees and palms, templates", nsw, flush=True)

# ---- optional new fixed camera ----
cc_ = os.environ.get("CF_CAM")
if cc_:
    dx, dy, dz, lens = [float(x) for x in cc_.split(",")]
    cam = scn.camera
    cam.animation_data_clear()
    for c in list(cam.constraints): cam.constraints.remove(c)
    cam.location = c0 + Vector((dx, dy, dz))
    cam.rotation_euler = (c0 - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if cam.data.animation_data: cam.data.animation_data_clear()

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("city_fill: saved", OUT, flush=True)
