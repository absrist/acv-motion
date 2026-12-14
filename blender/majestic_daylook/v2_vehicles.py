"""Majestic v2: Bengaluru vehicles in the ACV day look (matte, bevelled, detailed).

Run inside Blender: exec(open(path).read()); build_vehicle_kit()
Every vehicle has its origin at the middle of its footprint, on the road (z=0),
and points along +X (front). India drives on the left, so bus doors are on the
left side of the bus, which is +Y.

BMTC liveries (research 2026-12-15: Wikipedia's BMTC page, Deccan Herald):
  Sarige (ordinary, non-AC): dark blue + white (BS-IV); light blue + white or
  turquoise + white (BS-VI).  Vajra / Vayu Vajra (AC Volvo): light blue.
  Astra (non-AC electric): violet + white (Switch), turquoise (JBM).
The colours are close matches by eye, not official paint codes.
"""
import bpy, bmesh
from mathutils import Vector

KIT = "ACV_vehicle_kit"


def _lin(h):
    """sRGB hex -> linear RGB (Base Color is linear)."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _mat(name, hexcol, rough=0.55, metal=0.0, grime=True, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.location = (300, 0)
    nt.links.new(b.outputs[0], out.inputs[0])
    rgb = (*_lin(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = rgb
        b.inputs["Emission Strength"].default_value = emit
    if not grime:
        b.inputs["Base Color"].default_value = rgb
        return m
    # road dust and paint wear: soft noise + darker towards the wheels
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-700, 150)
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeMapRange"); r1.location = (-500, 150)
    r1.inputs["From Min"].default_value = 0.35; r1.inputs["From Max"].default_value = 0.7
    r1.inputs["To Min"].default_value = 0.82; r1.inputs["To Max"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], r1.inputs["Value"])
    sz = nt.nodes.new("ShaderNodeSeparateXYZ"); sz.location = (-700, -150)
    nt.links.new(tc.outputs["Object"], sz.inputs[0])
    r2 = nt.nodes.new("ShaderNodeMapRange"); r2.location = (-500, -150)
    r2.inputs["From Min"].default_value = 0.1; r2.inputs["From Max"].default_value = 1.3
    r2.inputs["To Min"].default_value = 0.72; r2.inputs["To Max"].default_value = 1.0
    nt.links.new(sz.outputs["Z"], r2.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.location = (-300, 0)
    nt.links.new(r1.outputs[0], mul.inputs[0]); nt.links.new(r2.outputs[0], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.location = (0, 100); mix.inputs["Factor"].default_value = 1.0
    mix.inputs["A"].default_value = rgb
    nt.links.new(mul.outputs[0], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.location = (0, -200)
    rr.inputs["To Min"].default_value = rough + 0.1; rr.inputs["To Max"].default_value = rough - 0.1
    nt.links.new(r1.outputs[0], rr.inputs["Value"])
    rr.inputs["From Min"].default_value = 0.82; rr.inputs["From Max"].default_value = 1.0
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    return m


def _box(bm, cx, cy, cz, sx, sy, sz, mi=0):
    """Axis-aligned box from its centre and full size."""
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r["verts"]
    for v in vs:
        v.co.x = cx + v.co.x * sx
        v.co.y = cy + v.co.y * sy
        v.co.z = cz + v.co.z * sz
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi
    return vs


def _span(bm, x0, x1, y0, y1, z0, z1, mi=0):
    """Box from its min/max corners."""
    return _box(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, mi)


def _wheel(bm, x, y, r, w, tyre_mi, hub_mi):
    for rad, dep, mi in ((r, w, tyre_mi), (r * 0.55, w + 0.02, hub_mi)):
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=rad, radius2=rad, depth=dep)
        for v in res["verts"]:
            v.co = Vector((v.co.x + x, v.co.z + y, v.co.y + r))   # axle across the vehicle
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi


def _obj(name, bm, mats, bevel=0.03):
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    # set the material slots first: clearing them later resets every face to slot 0
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    ob.data = me
    b = ob.modifiers.get("bevel") or ob.modifiers.new("bevel", "BEVEL")
    b.width = bevel
    b.segments = 2
    b.limit_method = "ANGLE"
    b.harden_normals = False
    for p in me.polygons:
        p.use_smooth = False
    return ob


# livery: lower body, upper body (window band and pillars), roof, accent stripe, roof type
LIVERIES = {
    "sarige_dkblue": ("#203f86", "#eceae3", "#dcdad2", "#203f86", "hatch"),
    "sarige_ltblue": ("#4f9fd8", "#eef0ee", "#dfe1df", "#2c6fb0", "hatch"),
    "sarige_turq":   ("#1aa29d", "#eef0ec", "#dfe1dc", "#137a76", "hatch"),
    "vajra":         ("#5aa8de", "#5aa8de", "#e8ecee", "#e8ecee", "ac"),
    "astra_violet":  ("#6a4a9b", "#eeecf1", "#e2e0e6", "#6a4a9b", "battery"),
    "astra_turq":    ("#13a3a8", "#13a3a8", "#e6ecec", "#eef2f2", "battery"),
}


def _bus(tag, lower, upper, roof, stripe, rooftype, common):
    glass, dark, hub, lamp, tail, led = common
    L, W = 12.0, 2.55
    x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2
    bm = bmesh.new()
    # mat index: 0 lower, 1 upper, 2 roof, 3 stripe, 4 glass, 5 dark, 6 hub, 7 lamp, 8 tail, 9 led
    # lower body in pieces, leaving open wheel arches (wheels at XW)
    XW = (x0 + 2.6, x1 - 2.9)
    AR = 0.66                                                     # half width of an arch
    cuts = [x0] + [v for xw in XW for v in (xw - AR, xw + AR)] + [x1]
    for i in range(0, len(cuts), 2):
        _span(bm, cuts[i], cuts[i + 1], y0, y1, 0.35, 1.30, 0)
    for xw in XW:
        _span(bm, xw - AR, xw + AR, y0, y1, 1.10, 1.30, 0)          # body over the arch
        _span(bm, xw - AR, xw + AR, y0 + 0.36, y1 - 0.36, 0.35, 1.10, 5)  # dark wheel well
    _span(bm, x0 + 0.02, x1 - 0.02, y0 - 0.005, y1 + 0.005, 1.22, 1.36, 3)   # belt-line stripe
    _span(bm, x0, x1, y0 + 0.02, y1 - 0.02, 1.36, 2.78, 1)       # upper body (pillars)
    _span(bm, x0 + 0.1, x1 - 0.1, y0 + 0.05, y1 - 0.05, 2.78, 2.98, 2)   # roof
    for i in range(0, len(cuts), 2):
        _span(bm, cuts[i] - (0.01 if i == 0 else 0), cuts[i + 1] + (0.01 if i == len(cuts) - 2 else 0),
              y0 - 0.01, y1 + 0.01, 0.22, 0.42, 5)                    # dark skirt / chassis
    # side windows: glass panes set slightly proud, pillars stay between them
    win_z0, win_z1 = 1.48, 2.55
    for side in (-1, 1):
        y = (y1 + 0.012) if side > 0 else (y0 - 0.012)
        # door positions on the kerb side (+Y): front door and middle door
        doors = [(x1 - 1.75, x1 - 0.65), (-0.6, 0.65)] if side > 0 else []
        xs = x0 + 0.5
        n = 8
        pane = (L - 2.6) / n
        for i in range(n):
            a = xs + i * pane + 0.09
            b = a + pane - 0.18
            if any(not (b < d0 or a > d1) for d0, d1 in doors):
                continue
            _span(bm, a, b, y - 0.02, y + 0.02, win_z0, win_z1, 4)
        for d0, d1 in doors:
            _span(bm, d0, d1, y - 0.03, y + 0.03, 0.42, 2.6, 4)   # glazed door
            _span(bm, (d0 + d1) / 2 - 0.02, (d0 + d1) / 2 + 0.02, y - 0.04, y + 0.04, 0.42, 2.6, 5)  # door split
    # front: big windscreen, LED route board, headlamps, bumper, mirrors
    _span(bm, x1, x1 + 0.03, y0 + 0.12, y1 - 0.12, 1.25, 2.55, 4)
    _span(bm, x1, x1 + 0.04, y0 + 0.25, y1 - 0.25, 2.6, 2.86, 9)
    for yy in (y0 + 0.32, y1 - 0.32):
        _span(bm, x1, x1 + 0.04, yy - 0.2, yy + 0.2, 0.72, 0.9, 7)
    _span(bm, x1, x1 + 0.12, y0 + 0.02, y1 - 0.02, 0.3, 0.6, 5)
    for yy in (y0 - 0.18, y1 + 0.18):
        _span(bm, x1 - 0.05, x1 + 0.05, yy - 0.15, yy + 0.15, 1.6, 2.3, 5)   # mirror
        _span(bm, x1 - 0.03, x1 + 0.03, min(yy, 0) - 0.0 if yy < 0 else y1, max(yy, 0) if yy > 0 else y0,
              2.25, 2.3, 5)                                                   # mirror arm
    # rear: window, route board, tail lamps, bumper
    _span(bm, x0 - 0.03, x0, y0 + 0.3, y1 - 0.3, 1.9, 2.5, 4)
    _span(bm, x0 - 0.04, x0, y0 + 0.4, y1 - 0.4, 2.55, 2.75, 9)
    for yy in (y0 + 0.2, y1 - 0.2):
        _span(bm, x0 - 0.04, x0, yy - 0.12, yy + 0.12, 0.7, 1.15, 8)
    _span(bm, x0 - 0.12, x0, y0 + 0.02, y1 - 0.02, 0.3, 0.6, 5)
    # wheel arches (dark) and wheels with hubs
    for xw in XW:
        for side in (-1, 1):
            yy = y1 if side > 0 else y0
            _wheel(bm, xw, yy - side * 0.19, 0.5, 0.32, 5, 6)
    # roof equipment
    if rooftype == "ac":
        _span(bm, -1.6, 1.8, -0.9, 0.9, 2.98, 3.32, 2)
        _span(bm, -1.4, 1.6, -0.75, 0.75, 3.32, 3.38, 5)
    elif rooftype == "battery":
        _span(bm, -3.4, 0.6, -1.0, 1.0, 2.98, 3.28, 2)
        _span(bm, 1.2, 3.0, -0.8, 0.8, 2.98, 3.24, 2)
    else:
        for xh in (-2.5, 2.0):
            _span(bm, xh - 0.45, xh + 0.45, -0.45, 0.45, 2.98, 3.06, 5)
    return _obj(f"ACV_bus_{tag}", bm, [lower, upper, roof, stripe, glass, dark, hub, lamp, tail, led], 0.025)


def build_vehicle_kit():
    kit = bpy.data.collections.get(KIT) or bpy.data.collections.new(KIT)
    if kit.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(kit)
    dark = _mat("ACV_v_dark", "#202022", 0.5)
    glass = _mat("ACV_v_glass", "#1c262d", 0.08, grime=False)
    hub = _mat("ACV_v_hub", "#8a8c8e", 0.4, metal=0.6, grime=False)
    lamp = _mat("ACV_v_lamp", "#f4efe2", 0.2, grime=False, emit=0.4)
    tail = _mat("ACV_v_tail", "#b0221c", 0.3, grime=False, emit=0.3)
    led = _mat("ACV_v_led", "#e8962a", 0.4, grime=False, emit=1.2)
    common = (glass, dark, hub, lamp, tail, led)
    made = []

    for tag, (lo, up, rf, st, rt) in LIVERIES.items():
        mats = [_mat(f"ACV_v_bus_{tag}_{k}", c) for k, c in (("lower", lo), ("upper", up), ("roof", rf), ("stripe", st))]
        made.append(_bus(tag, *mats, rt, common))

    # Auto rickshaw (Bengaluru: green body, yellow upper panels, black canvas hood), 2.65 x 1.3 x 1.75 m
    auto_g = _mat("ACV_v_auto_green", "#1f6b34", 0.45)
    auto_y = _mat("ACV_v_auto_yellow", "#e3b21c", 0.5)
    canvas = _mat("ACV_v_canvas", "#1b1b1b", 0.85)
    seat = _mat("ACV_v_seat", "#5a2a22", 0.7)
    bm = bmesh.new()
    # 0 green, 1 yellow, 2 canvas, 3 glass, 4 dark, 5 hub, 6 lamp, 7 seat
    _span(bm, -1.3, 0.55, -0.65, 0.65, 0.3, 0.85, 0)        # rear tub
    _span(bm, -1.3, 0.55, -0.66, 0.66, 0.85, 0.98, 1)       # yellow waist band
    _span(bm, -1.32, -0.95, -0.66, 0.66, 0.98, 1.2, 0)      # rear panel
    _span(bm, 0.55, 1.3, -0.42, 0.42, 0.35, 1.15, 0)        # front cowl
    _span(bm, 0.8, 1.32, -0.35, 0.35, 1.0, 1.15, 1)         # yellow nose top
    _span(bm, 1.3, 1.34, -0.1, 0.1, 0.85, 1.0, 6)           # headlamp
    _span(bm, 0.65, 0.72, -0.55, 0.55, 1.1, 1.62, 3)        # windscreen
    _span(bm, -1.32, 0.78, -0.67, 0.67, 1.62, 1.75, 2)      # canvas roof
    _span(bm, -1.32, -1.2, -0.67, 0.67, 1.0, 1.62, 2)       # canvas back
    for y in (-0.62, 0.62):
        _span(bm, 0.6, 0.66, y - 0.03, y + 0.03, 0.98, 1.62, 4)   # roof posts
    _span(bm, -1.0, -0.2, -0.6, 0.6, 0.85, 1.05, 7)          # passenger seat
    _span(bm, 0.25, 0.45, -0.45, 0.45, 1.15, 1.2, 4)         # handlebar
    _wheel(bm, 1.05, 0, 0.22, 0.15, 4, 5)
    for y in (-0.55, 0.55):
        _wheel(bm, -0.85, y, 0.22, 0.15, 4, 5)
    made.append(_obj("ACV_auto", bm, [auto_g, auto_y, canvas, glass, dark, hub, lamp, seat], 0.03))

    # Scooter with an anonymous rider, 1.8 x 0.7 x 1.6 m
    pants = _mat("ACV_v_pants", "#2d3442", 0.8)
    shirts = {"cream": "#d9d1c0", "dark": "#7a2f2a", "blue": "#3d6a9e"}
    bodies = {"cream": "#d8d2c4", "dark": "#2a2b2e", "blue": "#2f5f9a"}
    for tag in ("cream", "dark", "blue"):
        body = _mat(f"ACV_v_scooter_{tag}", bodies[tag], 0.4)
        shirt = _mat(f"ACV_v_shirt_{tag}", shirts[tag], 0.8)
        bm = bmesh.new()
        # 0 body, 1 shirt, 2 dark, 3 hub, 4 lamp, 5 pants
        _span(bm, -0.75, 0.35, -0.2, 0.2, 0.3, 0.62, 0)      # rear body
        _span(bm, -0.6, 0.1, -0.17, 0.17, 0.62, 0.72, 2)     # seat
        _span(bm, 0.3, 0.48, -0.25, 0.25, 0.3, 1.0, 0)       # front shield
        _span(bm, 0.42, 0.52, -0.08, 0.08, 0.92, 1.02, 4)    # headlamp
        _span(bm, 0.25, 0.32, -0.33, 0.33, 1.02, 1.06, 2)    # handlebar
        _wheel(bm, 0.62, 0, 0.25, 0.12, 2, 3)
        _wheel(bm, -0.6, 0, 0.25, 0.12, 2, 3)
        _span(bm, -0.3, 0.1, -0.2, 0.2, 0.72, 1.35, 1)       # rider torso
        _span(bm, -0.05, 0.3, -0.24, -0.14, 1.05, 1.25, 1)   # arms to the handlebar
        _span(bm, -0.05, 0.3, 0.14, 0.24, 1.05, 1.25, 1)
        _span(bm, -0.25, 0.3, -0.2, 0.2, 0.62, 0.78, 5)      # legs
        _span(bm, -0.22, 0.04, -0.13, 0.13, 1.35, 1.62, 2)   # helmet
        made.append(_obj(f"ACV_scooter_{tag}", bm, [body, shirt, dark, hub, lamp, pants], 0.02))

    # old two-livery buses are replaced by the six BMTC liveries
    for old in ("ACV_bus_blue", "ACV_bus_green"):
        o = bpy.data.objects.get(old)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    for ob in made:
        if ob.name not in kit.objects:
            kit.objects.link(ob)
        ob.location = (0, 0, 0)
    kit.hide_render = True
    kit.hide_viewport = True
    return [o.name for o in made]
