"""Veerappan flashback 1, FB1-S01: Mettur dam, 1934, at dusk (Blender 5.3, PC, 2026-12-20).

  blender -b --factory-startup --python build_fb1_dam.py -- <out.blend> [still.png] [samples]

Real place, checked on photos and Google Maps (01 Research/Images/Flashback 1 refs (Mettur dam)/): a long, straight
masonry gravity dam across the Kaveri, a road on the crest between two parapets, a vertical upstream face and a sloping
downstream face, a row of sluices near the river, low hills at both ends. Built 1925-1934. Behind it the new Stanley
Reservoir: villages went under; at low water a temple and an old church still show. Here: the tops of a drowned village
(tiled ridges, a temple tower, dead trees) just above the water.
v3 (Mac, 2026-12-23, user: "the village doesn't just appear right before the dam walls"): the village is far up the lake.
Google Maps: dam 11.8035, 77.8061; the drowned Nandi and temple at Pannavadi 11.9085, 77.7635 = 12.5 km, past the bend, on the
left. The lake runs north leaning right, then opens west. Squeezed here to about 1.5 km, so mist and size still say "far".
Only the lake, the village's place and the end of the camera's aim changed; dam, sluices, lamps, light are as in v2.
v4 (PC, 2026-12-23, user: "we move the camera from the city, which is close up shot and then we show the whole dam, its like the
dam revealing shot"): 1 move, 576 frames (24 s). Close on the stone bull and the small temple, back low over the water, up, over the wall,
and the whole dam opens below. The village keeps its real textures close by and turns to v3's dark shapes as it gets far.
What stands in the water there is real (Google Maps "Nandhi statue", 11.9084739, 77.7634728; photos in Flashback 1 refs):
a seated brick bull about 8 m tall on a stepped base, and a small ruined brick temple beside it. They replace the made-up tower.
  FB1_STILLS=1,150,300,400,576 renders those frames. Everything else is as in v3.
Look: Frame Rules 2026-12-20 19:00 (ambulance road colours; warm only from the dam's own crest lamps; blue hour;
gloss on the subject, the dam). Scale is real; the dam's length is shortened (real ~1.7 km; ~840 m here).
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb1_common as C
FB, AV, ms, RC = C.FB, C.AV, C.ms, C.RC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(C.HERE, "fb1_dam_v5.blend")
STILL = argv[1] if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
rng = np.random.default_rng(1934); random.seed(1934)
log = lambda *a: print("[dam]", *a, flush=True)

C.reset()
FLASH = FB.ACV + r"/Assets/_Channel Assets/Library/03 Textures/Flashback set (ChatGPT generated, ours)"
tmp = bpy.data.materials.new("tmp")


def scan_mat(name, metres):
    pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres)
    bpy.data.objects.remove(pl); return m_


def darken(m_, g):
    N, L = m_.node_tree.nodes, m_.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if not B.inputs["Base Color"].links: return m_
    src = B.inputs["Base Color"].links[0].from_socket
    mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs[0].default_value = 1.0
    mm.inputs[7].default_value = (g, g, g, 1); L.new(src, mm.inputs[6]); L.new(mm.outputs[2], B.inputs["Base Color"])
    return m_


mas_paths = FB.pbr_paths("ACV_dam_masonry", FLASH)
if mas_paths:
    masonry = FB.photo_mat("ACV_dam_masonry", mas_paths, (4.0, 4.0, 1), rough=(0.55, 0.9), bump=(0.9, 0.03), coat=(0.0, 0.3))
    log("masonry: ChatGPT set")
    _N, _L = masonry.node_tree.nodes, masonry.node_tree.links; _B = next(n for n in _N if n.type == "BSDF_PRINCIPLED")
    _src = _B.inputs["Base Color"].links[0].from_socket          # water streaks and weathering, big enough to read at 300 m
    _tc = _N.new("ShaderNodeTexCoord"); _mp = _N.new("ShaderNodeMapping"); _mp.inputs["Scale"].default_value = (0.22, 0.012, 0.012)
    _nz = _N.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 1.0; _nz.inputs["Detail"].default_value = 6.0
    _cr = _N.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].position = 0.3; _cr.color_ramp.elements[1].position = 0.7
    _cr.color_ramp.elements[0].color = (0.42, 0.42, 0.42, 1); _cr.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1)
    _mm = _N.new("ShaderNodeMix"); _mm.data_type = "RGBA"; _mm.blend_type = "MULTIPLY"; _mm.inputs[0].default_value = 1.0
    _L.new(_tc.outputs["Object"], _mp.inputs["Vector"]); _L.new(_mp.outputs[0], _nz.inputs["Vector"]); _L.new(_nz.outputs["Fac"], _cr.inputs[0])
    _L.new(_src, _mm.inputs[6]); _L.new(_cr.outputs[0], _mm.inputs[7]); _L.new(_mm.outputs[2], _B.inputs["Base Color"])
else:
    masonry = darken(scan_mat("Worn Concrete", (1.0, 1.0)), 0.85); masonry.name = "ACV_dam_masonry"; log("masonry: Worn Concrete stand-in")
caps = darken(scan_mat("Worn Painted Plaster Wall", (1.0, 1.0)), 0.9); caps.name = "ACV_dam_caps"
road = scan_mat("Asphalt Road (coarse)", (1.0, 1.0))
ground_m = scan_mat("Dry Riverbed", (1.0, 1.0))
tile = darken(FB.photo_mat("ACV_drowned_tile", FB.pbr_paths("ACV_tile_mangalore_wet", FB.VIL), (1.2, 1.2, 1), rough=(0.3, 0.7), bump=(0.7, 0.01), coat=(0.0, 0.3)), 0.9)
temple_m = darken(scan_mat("Brick Wall Worn", (1.0, 1.0)), 0.45); temple_m.name = "ACV_drowned_temple"
dead_m = C.solid("ACV_drowned_deadwood", "#626762", 0.8)
iron = C.solid("ACV_lamp_iron", "#303532", 0.5)
lamp_glass = C.emit("ACV_crest_lamp_glass", "#ffb56b", 12.0)
dark = C.solid("ACV_sluice_dark", "#0b0e0d", 0.9, spec=0.1)


def water_mat(name, base, rough, wave_scale, wave_str):
    m_ = bpy.data.materials.new(name); m_.use_nodes = True; N, L = m_.node_tree.nodes, m_.node_tree.links
    B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (*base, 1); B.inputs["Roughness"].default_value = rough
    B.inputs["IOR"].default_value = 1.333
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 3.5, 1.0)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = wave_scale; nz.inputs["Detail"].default_value = 6.0
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = wave_str; bp.inputs["Distance"].default_value = 0.02
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs[0], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], B.inputs["Normal"]); return m_


lake_m = water_mat("ACV_water_lake", FB.srgb("#0d1615"), 0.05, 0.35, 0.18)
river_m = water_mat("ACV_water_river", FB.srgb("#141c1a"), 0.12, 0.9, 0.35)
spray_m = bpy.data.materials.new("ACV_spray_jet"); spray_m.use_nodes = True
_N, _L = spray_m.node_tree.nodes, spray_m.node_tree.links; _B = _N["Principled BSDF"]
_tc = _N.new("ShaderNodeTexCoord"); _mp = _N.new("ShaderNodeMapping"); _mp.inputs["Scale"].default_value = (6.0, 0.6, 1.0)
_nz = _N.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 3.0; _nz.inputs["Detail"].default_value = 10.0
_cr = _N.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color = (*FB.srgb("#858984"), 1); _cr.color_ramp.elements[1].color = (*FB.srgb("#F2F0E9"), 1)
_cr.color_ramp.elements[0].position = 0.35; _cr.color_ramp.elements[1].position = 0.65
_L.new(_tc.outputs["UV"], _mp.inputs["Vector"]); _L.new(_mp.outputs[0], _nz.inputs["Vector"]); _L.new(_nz.outputs["Fac"], _cr.inputs[0])
_L.new(_cr.outputs[0], _B.inputs["Base Color"]); _B.inputs["Roughness"].default_value = 0.45
_B.inputs["Subsurface Weight"].default_value = 0.3

# ---------------------------------------------------------------- the dam: section in (y, z), extruded along x
H = 58.0; XA, XB = -440.0, 440.0; WL = 54.0
SEC = [(0.0, -4.0), (0.0, H), (-7.0, H), (-7.0, H - 5.0), (-47.0, -4.0)]
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
xs_ = np.linspace(XA, XB, 89)
rings = [[bm.verts.new((x, y, z)) for (y, z) in SEC] for x in xs_]
acc = [0.0]
for a, b in zip(SEC, SEC[1:] + SEC[:1]):
    acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
for i in range(len(xs_) - 1):
    for k in range(len(SEC)):
        k2 = (k + 1) % len(SEC)
        f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
        for lp, (u, v) in zip(f.loops, ((xs_[i], acc[k]), (xs_[i], acc[k + 1]), (xs_[i + 1], acc[k + 1]), (xs_[i + 1], acc[k]))):
            lp[uvl].uv = (u, v)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
dam = FB.new_obj("ACV_dam_body", bm, [masonry]); FB.bevel(dam, 0.04)
# crest road and parapets (caps every 12 m)
rd = C.plane("ACV_dam_crest_road", XA, XB, -6.4, -0.6, H + 0.03, road, nx=88, ny=1); C.uv_metres(rd)
for yp in (-0.3, -6.7):
    p_ = C.box(f"ACV_dam_parapet_{yp:+.1f}", ((XA + XB) / 2, yp, H + 0.55), (XB - XA, 0.55, 1.1), masonry, 0.03); C.uv_metres(p_)
    bmc = bmesh.new()
    for x in np.arange(XA + 6, XB, 12.0):
        r = bmesh.ops.create_cube(bmc, size=1.0)["verts"]
        bmesh.ops.scale(bmc, vec=(0.85, 0.75, 1.35), verts=r); bmesh.ops.translate(bmc, vec=(x, yp, H + 0.68), verts=r)
    pc = FB.new_obj(f"ACV_dam_caps_{yp:+.1f}", bmc, [caps]); FB.bevel(pc, 0.03); C.uv_metres(pc)
log("dam")

# ---------------------------------------------------------------- crest lamps: the warm light is the dam's own
lamp_x = np.arange(XA + 30, XB - 20, 44.0)
for i, x in enumerate(lamp_x):
    y0 = -6.7
    C.cyl(f"ACV_lamp_post_{i:02d}", (x, y0, H + 1.1), (x, y0, H + 5.6), 0.07, iron, seg=10)
    C.cyl(f"ACV_lamp_arm_{i:02d}", (x, y0, H + 5.5), (x, y0 + 0.75, H + 5.5), 0.035, iron, seg=8)
    C.box(f"ACV_crest_lamp_{i:02d}_head", (x, y0 + 0.75, H + 5.25), (0.42, 0.42, 0.56), lamp_glass, 0.01)
    C.box(f"ACV_crest_lamp_{i:02d}_cap", (x, y0 + 0.75, H + 5.5), (0.44, 0.44, 0.08), iron, 0.01)
    li = bpy.data.lights.new(f"ACV_crest_lamp_{i:02d}", "POINT"); li.energy = 220; li.color = RC.SODIUM; li.shadow_soft_size = 0.08
    lo = bpy.data.objects.new(f"ACV_crest_lamp_{i:02d}", li); C.col().objects.link(lo); lo.location = (x, y0 + 0.75, H + 5.0)
log("lamps", len(lamp_x))

# ---------------------------------------------------------------- sluices running: 8 outlets on the downstream face, jets falling to the river
face_y = lambda z: -7.0 + (z - (H - 5.0)) * 40.0 / (H - 1.0)
SLX = np.arange(-56.0, 57.0, 16.0); ZS = 17.0
for i, x in enumerate(SLX):
    y_ = face_y(ZS)
    C.box(f"ACV_sluice_{i}_mouth", (x, y_ - 0.4, ZS + 2.2), (4.2, 1.6, 4.6), dark, 0.0)
    C.box(f"ACV_sluice_{i}_hood", (x, y_ - 1.2, ZS + 4.9), (5.4, 2.6, 0.8), masonry, 0.03)
    bmj = bmesh.new(); uvj = bmj.loops.layers.uv.new("UVMap"); prev = None; v, g = 9.5, 9.81
    tmax = math.sqrt(2 * (ZS - 0.4) / g); T = np.linspace(0, tmax, 18)
    for t in T:
        y = y_ - 1.2 - v * t; z = ZS + 0.3 - 0.5 * g * t * t; w = 2.0 + 1.6 * t / tmax
        row = (bmj.verts.new((x - w, y, z)), bmj.verts.new((x + w, y, z)))
        if prev:
            f = bmj.faces.new((prev[0], prev[1], row[1], row[0]))
            for lp in f.loops: lp[uvj].uv = ((lp.vert.co.x - x) / 4.0, -lp.vert.co.y / 6.0 + lp.vert.co.z / 6.0)
        prev = row
    bmesh.ops.solidify(bmj, geom=list(bmj.faces), thickness=0.6)
    FB.new_obj(f"ACV_spray_jet_{i}", bmj, [spray_m], smooth=True)
foam_m = bpy.data.materials.new("ACV_spray_foam"); foam_m.use_nodes = True; fN, fL = foam_m.node_tree.nodes, foam_m.node_tree.links
fB = fN["Principled BSDF"]; fB.inputs["Base Color"].default_value = (*FB.srgb("#A8AAA5"), 1); fB.inputs["Roughness"].default_value = 0.6
ftc = fN.new("ShaderNodeTexCoord"); fmp = fN.new("ShaderNodeMapping"); fmp.inputs["Scale"].default_value = (0.25, 0.08, 1.0)
fnz = fN.new("ShaderNodeTexNoise"); fnz.inputs["Scale"].default_value = 2.5; fnz.inputs["Detail"].default_value = 8.0
fgr = fN.new("ShaderNodeSeparateXYZ"); fmath = fN.new("ShaderNodeMapRange"); fmath.inputs["From Min"].default_value = -46; fmath.inputs["From Max"].default_value = -120
fmath.inputs["To Min"].default_value = 0.0; fmath.inputs["To Max"].default_value = 0.8
fsub = fN.new("ShaderNodeMath"); fsub.operation = "SUBTRACT"; fcr = fN.new("ShaderNodeMath"); fcr.operation = "MULTIPLY"; fcr.inputs[1].default_value = 4.0; fcr.use_clamp = True
ftr = fN.new("ShaderNodeBsdfTransparent"); fmx = fN.new("ShaderNodeMixShader")
fL.new(ftc.outputs["Object"], fmp.inputs["Vector"]); fL.new(fmp.outputs[0], fnz.inputs["Vector"]); fL.new(ftc.outputs["Object"], fgr.inputs[0])
fL.new(fgr.outputs["Y"], fmath.inputs["Value"]); fL.new(fnz.outputs["Fac"], fsub.inputs[0]); fL.new(fmath.outputs[0], fsub.inputs[1])
fx_ = fN.new("ShaderNodeMath"); fx_.operation = "ABSOLUTE"; fL.new(fgr.outputs["X"], fx_.inputs[0]); fe = fN.new("ShaderNodeMapRange"); fe.inputs["From Min"].default_value = 52; fe.inputs["From Max"].default_value = 92; fe.inputs["To Max"].default_value = .75; fL.new(fx_.outputs[0], fe.inputs["Value"]); fs2 = fN.new("ShaderNodeMath"); fs2.operation = "SUBTRACT"; fL.new(fsub.outputs[0], fs2.inputs[0]); fL.new(fe.outputs[0], fs2.inputs[1]); fL.new(fs2.outputs[0], fcr.inputs[0]); fL.new(fcr.outputs[0], fmx.inputs[0]); fL.new(ftr.outputs[0], fmx.inputs[1]); fL.new(fB.outputs[0], fmx.inputs[2])
fL.new(fmx.outputs[0], fN["Material Output"].inputs["Surface"])
C.plane("ACV_spray_foam", -95, 95, -130, -46, 0.75, foam_m, nx=8, ny=4)
log("sluices")

# ---------------------------------------------------------------- land: a gorge for the dam, a basin for the lake, a river below


def Hf(X, Y):
    nz = (np.sin(X * 0.009 + 0.7) * np.cos(Y * 0.011) + 0.6 * np.sin(X * 0.021 - Y * 0.015) + 0.35 * np.sin(X * 0.047 + Y * 0.039)) / 2.0
    t_ = np.clip((Y - 300) / 1300, 0, 1); xc = 380 * t_ * t_ * (3 - 2 * t_)          # the lake leans right, and widens up the valley
    side = np.clip((np.abs(X - xc) - 330 - 0.21 * np.clip(Y - 100, 0, 1900)) / 160, 0, 1) ** 1.2 * 150
    isl = 44 * np.exp(-((X - 330) ** 2 + (Y - 760) ** 2) / 160 ** 2) + 36 * np.exp(-((X + 220) ** 2 + (Y - 1350) ** 2) / 190 ** 2)
    up = 30 + isl + np.clip((Y - 2250) / 700, 0, 1) * 160
    mid = 25 * np.sin(Y / 180.0)
    hw = 40 + 30 * np.exp(np.minimum(Y, 0) / 120)
    chan = np.clip((np.abs(X - mid) - hw) / 30, 0, 1)
    down = -1.5 + chan * 8.5
    base = np.where(Y > 0, up, down)
    h = np.maximum(base, side)
    lump = .55 * np.sin(X * .0031 + 1.9 * np.sin(Y * .0017 + .6)) + .45 * np.sin(Y * .0043 + X * .0019 + 2.1) + .30 * np.sin(X * .0089 - Y * .0061 + .8)      # v5: no flat top any more
    away = np.clip((np.abs(X - xc) - 330 - 0.21 * np.clip(Y - 100, 0, 1900) - 120) / 620, 0, 1); away = np.maximum(away * away * (3 - 2 * away), np.clip((Y - 2450) / 500, 0, 1))      # they rise slowly, away from the water
    h = h + np.where(Y > 60, np.clip((h - 95) / 75, 0, 1), 0) * away * (40 + 78 * lump) - np.where(Y > 60, np.clip((h - 105) / 45, 0, 1), 0) * (1 - away) * (22 + 20 * lump)
    rough = np.clip(np.maximum(side / 40, np.where(Y > 0, isl / 20 + np.clip((Y - 2250) / 300, 0, 1), chan)), 0, 1)
    return h + nz * 22 * rough


ground, FIELD = C.terrain("ACV_land", -2200, 2200, -1600, 3400, (250, 280), Hf, ground_m)
near_land, FIELDN = C.terrain("ACV_land_near", -760, 760, -900, -44, (520, 300), lambda X, Y: np.where(np.abs(X - 25 * np.sin(Y / 180.0)) > 72 + 30 * np.exp(np.minimum(Y, 0) / 120), np.maximum(Hf(X, Y), 3.0), Hf(X, Y)) + .06 + 1.5 * np.sin(X * .061 + 1.3 * np.sin(Y * .043)) * np.cos(Y * .057 - X * .021) * np.clip((Hf(X, Y) - .3) / 5, 0, 1) + .7 * np.sin(X * .17 + Y * .11) * np.cos(Y * .19) * np.clip((Hf(X, Y) - .3) / 5, 0, 1), ground_m)
C.plane("ACV_water_lake", -2200, 2200, 0.2, 3400, WL, lake_m)
C.plane("ACV_water_river", -2200, 2200, -1600, -40.0, 0.6, river_m)
log("land, water")

# ---------------------------------------------------------------- the drowned village: ridges, a temple tower, dead trees just above the water
DX, DY = 150.0, 1370.0                                       # how far up the lake the village lies
VX, VY = 10.0 + DX, 120.0 + DY
plas = darken(scan_mat("Worn Painted Plaster Wall", (1.5, 1.5)), 0.42); plas.name = "ACV_drowned_plaster"
k = 0
def way(x, y): return 1380 < y < 1515 and abs(x - 172) < 17          # the camera starts here
LANES = [((-150 + DX, 60 + DY), (130 + DX, 110 + DY)), ((-110 + DX, 175 + DY), (120 + DX, 250 + DY))]          # the drowned village's two lanes
for _ in range(46):
    (ax, ay), (bx, by) = random.choice(LANES); t_ = random.random(); sd = random.choice((-1, 1)) * random.uniform(7, 11)
    dx, dy = bx - ax, by - ay; ln = math.hypot(dx, dy); x = ax + dx * t_ - dy / ln * sd; y = ay + dy * t_ + dx / ln * sd
    if abs(x - DX) > 300 or way(x, y) or math.hypot(x - VX - 32, y - VY - 45) < 30: continue
    yaw = math.atan2(dy, dx) + random.uniform(-0.5, 0.5)
    L_, W_ = random.uniform(6, 10), random.uniform(4.5, 6.0); rise = random.uniform(1.4, 1.9); top = WL + random.uniform(.9, 2.2); hip = random.uniform(1.0, 1.9)
    M = Matrix.Translation((x, y, top)) @ Matrix.Rotation(yaw, 4, "Z")
    b2 = bmesh.new(); uv2 = b2.loops.layers.uv.new("UVMap")
    P = [(-L_ / 2 + hip, 0, random.uniform(-.15, 0)), (L_ / 2 - hip, 0, random.uniform(-.15, 0)), (L_ / 2, -W_ / 2, -rise), (-L_ / 2, -W_ / 2, -rise), (L_ / 2, W_ / 2, -rise), (-L_ / 2, W_ / 2, -rise)]
    V = [b2.verts.new(M @ Vector(p)) for p in P]
    for quad in ((V[0], V[1], V[2], V[3]), (V[1], V[0], V[5], V[4])):
        f = b2.faces.new(quad)
        for lp, uvv in zip(f.loops, ((0, 0), (L_, 0), (L_, W_ * 0.6), (0, W_ * 0.6))): lp[uv2].uv = uvv
    for tri in ((V[1], V[4], V[2]), (V[0], V[3], V[5])):
        f = b2.faces.new(tri)
        for lp, uvv in zip(f.loops, ((W_ / 2, 0), (0, W_ * .6), (W_, W_ * .6))): lp[uv2].uv = uvv
    bmesh.ops.recalc_face_normals(b2, faces=list(b2.faces)); bmesh.ops.solidify(b2, geom=list(b2.faces), thickness=0.08)
    FB.bevel(FB.new_obj(f"ACV_drowned_roof_{k:02d}", b2, [tile]), 0.01)
    ev = top - rise + 0.05                                    # walls down into the water, so no roof floats
    if ev > WL: wl_ = C.box(f"ACV_drowned_wall_{k:02d}", (0, 0, 0), (L_ * 0.94, W_ * 0.88, ev - WL + 2.0), plas, 0.0); wl_.location = (x, y, (ev + WL - 2.0) / 2); wl_.rotation_euler = (0, 0, yaw)
    k += 1
TX0, TY0 = VX + 25, VY + 35                                   # the brick bull; the small temple stands about 24 m behind it to the right
brick = darken(scan_mat("Brick Wall Worn", (1.6, 1.6)), 0.80); brick.name = "ACV_drowned_brick"; stone_ = darken(scan_mat("Worn Concrete", (2.0, 2.0)), 0.55); stone_.name = "ACV_drowned_stone"
def courses(name, prof, plan, loc, yaw, mat, ch=.11, wear=.035, seed=1):
    """a brick mass laid course by course: prof = [(z, scale)], plan(scale) = outline; every course slips and is chewed by the water a little"""
    rg = random.Random(seed); bm = bmesh.new(); z = prof[0][0]; zs, ss = [q[0] for q in prof], [q[1] for q in prof]
    while z < zs[-1]:
        sc_ = float(np.interp(z + ch / 2, zs, ss)); pts = plan(sc_, z); jx, jy = rg.uniform(-.02, .02), rg.uniform(-.02, .02); out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            n_ = max(1, int(math.hypot(x1 - x0, y1 - y0) / .24))
            for q in range(n_): t = q / n_; bite = rg.uniform(.05, .16) if rg.random() < .07 else 0; k_ = 1 - (rg.uniform(0, wear) + bite) / max(.5, math.hypot(x0, y0)); out.append(((x0 + (x1 - x0) * t) * k_ + jx, (y0 + (y1 - y0) * t) * k_ + jy))
        gap = .014; lo = [bm.verts.new((x, y, z)) for x, y in out]; hi = [bm.verts.new((x, y, z + ch - gap)) for x, y in out]; bm.faces.new(lo[::-1]); bm.faces.new(hi)
        for q in range(len(out)): bm.faces.new((lo[q], lo[(q + 1) % len(out)], hi[(q + 1) % len(out)], hi[q]))
        z += ch
    o = FB.new_obj(name, bm, [mat]); C.uv_metres(o); o.location = loc; o.rotation_euler.z = yaw; return o
rect = lambda a, b: (lambda k_, z: [(-a * k_, -b * k_), (a * k_, -b * k_), (a * k_, b * k_), (-a * k_, b * k_)])
BZ, BYAW = WL - 1.55, math.radians(-24)                        # the water stands halfway up the steps
def at(x, y, z=0): c_, s_ = math.cos(BYAW), math.sin(BYAW); return (TX0 + x * c_ - y * s_, TY0 + x * s_ + y * c_, BZ + z)
b_ = C.box("ACV_drowned_bull_slab", at(0, 0, .45), (8.6, 5.4, .55), stone_, .05); b_.rotation_euler.z = BYAW; C.uv_metres(b_)
STEP = []
for i in range(9): STEP += [(.70 + i * .33, 1 - i * .036), (.70 + i * .33 + .329, 1 - i * .036)]      # 9 steps, each 3 courses high
courses("ACV_drowned_bull_steps", STEP, rect(3.95, 2.45), at(0, 0), BYAW, brick, seed=3)
def bull():
    """the seated bull: soft clay masses melted into one, then worn; about 4.4 m from its knees to its ears, head up, facing +x"""
    parts = []
    def blob(c, rr, rot=(0, 0, 0)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); mt = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*rr, 1)); bmesh.ops.transform(bm, matrix=mt, verts=bm.verts); parts.append(bm)
    def limb(p, q, r0, r1, n=9):
        for i in range(n + 1): t = i / n; blob(Vector(p).lerp(Vector(q), t), (r0 + (r1 - r0) * t,) * 3)
    # v5 (23 Dec): from the real one at Pannavadi (REF_pannavadi_01, 03, 04): cone of a neck, upright in front; ball hump; flat back; its right knee up; blunt face, horns worn to stubs
    limb((-1.65, 0, 1.02), (.55, 0, 1.08), .98, .98, 10); blob((-1.80, 0, .98), (.92, 1.12, 1.06)); blob((-.12, 0, 2.30), (.47, .42, .43))                                                      # barrel, rump, hump
    limb((.55, 0, 1.12), (1.16, 0, 3.12), 1.12, .50, 16); blob((1.22, 0, 3.42), (.50, .47, .45)); limb((1.34, 0, 3.38), (1.84, 0, 3.27), .39, .29); blob((1.93, 0, 3.27), (.22, .32, .24))   # neck, head, muzzle, nose
    for t, rr_g in ((.42, .115), (.56, .10)):                                                                                                                                              # two garlands round the neck
        c = Vector((.55, 0, 1.12)).lerp(Vector((1.16, 0, 3.12)), t); R = 1.12 + (.50 - 1.12) * t
        for q in range(40): an = q / 40 * 2 * math.pi; blob(c + Vector((math.cos(an) * R * .985, math.sin(an) * R * .985, -.16 * math.cos(an) - .10)), (rr_g,) * 3)
    for sd in (-1, 1):
        blob((1.03, sd * .27, 3.80), (.17, .15, .15)); limb((1.02, sd * .42, 3.50), (.90, sd * .68, 3.36), .14, .09, 4)                                                                    # horn stubs, ears
        blob((-1.45, sd * .84, .74), (.88, .40, .72)); limb((-.85, sd * 1.02, .22), (.10, sd * 1.06, .17), .23, .17, 6)                                                                    # folded hind legs
    limb((1.00, -.64, .80), (1.96, -.72, 1.18), .42, .30); limb((1.96, -.72, 1.18), (1.94, -.72, .20), .27, .20); limb((1.94, -.72, .14), (2.26, -.72, .12), .19, .16, 3)                     # right front leg, knee up
    limb((1.00, .66, .52), (1.80, .74, .34), .36, .25); limb((1.80, .74, .32), (1.15, .92, .17), .21, .16)                                                                                 # left front leg, tucked in
    limb((1.60, 0, 2.6), (1.42, 0, 1.0), .22, .34, 7); limb((-2.62, .10, 1.2), (-2.50, .55, .25), .13, .09, 6)                                                                             # dewlap, tail
    al = bmesh.new()
    for bm in parts: me = bpy.data.meshes.new("t"); bm.to_mesh(me); al.from_mesh(me); bpy.data.meshes.remove(me); bm.free()
    o = FB.new_obj("ACV_drowned_bull", al, [brick], smooth=True); rm = o.modifiers.new("melt", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = .050; sm = o.modifiers.new("soft", "SMOOTH"); sm.factor = .5; sm.iterations = 5
    for nm_, sz, st in (("worn", .85, .15), ("chips", .16, .055)):
        tx = bpy.data.textures.new("ACV_" + nm_, "CLOUDS"); tx.noise_scale = sz; tx.noise_depth = 4; dm = o.modifiers.new(nm_, "DISPLACE"); dm.texture = tx; dm.strength = st; dm.mid_level = .55
    dg_ = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg_)); o.modifiers.clear(); o.data = me
    if not me.materials: me.materials.append(brick)
    C.uv_metres(o); return o
bl = bull(); bl.location = at(-.25, 0, 3.58); bl.rotation_euler.z = BYAW; bl.scale = (1.0,) * 3
def bays(a):                                                   # the temple's outline: a square with a deep middle bay and corner piers on each side
    def f(k_, z):
        P_ = []; w_ = a * k_; o1, o2 = .16 * w_, .30 * w_
        for q in range(4):
            c_, s_ = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
            for x, y in ((-w_, -w_), (-.62 * w_, -w_), (-.62 * w_, -w_ + o1), (-.36 * w_, -w_ + o1), (-.36 * w_, -w_ - o1 * .7), (.36 * w_, -w_ - o1 * .7), (.36 * w_, -w_ + o1), (.62 * w_, -w_ + o1), (.62 * w_, -w_)): P_.append((x * c_ - y * s_, x * s_ + y * c_))
        return P_
    return f
SX, SY = TX0 + 13.5, TY0 + 20.0
courses("ACV_drowned_shrine", [(0, 1.08), (.25, 1.08), (.26, .98), (1.75, .96), (1.76, 1.06), (2.0, 1.08), (2.2, 1.0), (2.45, .90), (2.46, .84), (3.0, .82), (3.01, .93), (3.25, .97), (3.5, .84), (3.75, .70), (3.76, .56), (4.75, .53), (4.76, .60), (4.95, .66), (5.15, .56), (5.16, .46), (5.45, .47), (5.46, .58), (5.85, .66)],
        bays(2.25), (SX, SY, WL - .95), math.radians(12), brick, wear=.06, seed=8)
C.box("ACV_drowned_shrine_door", (SX + .46, SY - 2.42, WL + .02), (.62, .5, 1.5), dark, 0).rotation_euler.z = math.radians(12)
rr_ = random.Random(5)
for i in range(46):                                            # fallen bricks and lumps round both, half under water
    an, (cx, cy, r0_) = rr_.uniform(0, 6.283), rr_.choice(((TX0, TY0, 4.6), (SX, SY, 2.9))); q = r0_ + abs(rr_.gauss(0, 1.1)); sz = rr_.uniform(.10, .42)
    o = C.box(f"ACV_drowned_rubble_{i}", (cx + math.cos(an) * q, cy + math.sin(an) * q * .8, WL + rr_.uniform(-.22, .06)), (sz * 1.6, sz, sz * .7), brick, .02); o.rotation_euler = (rr_.uniform(-.5, .5), rr_.uniform(-.5, .5), rr_.uniform(0, 6)); C.uv_metres(o)
for i in range(14):                                           # dead trees standing in the water
    x, y = VX + random.uniform(-180, 200), VY + random.uniform(-120, 220)
    if abs(x - DX) > 300 or way(x, y) or math.hypot(x - 192, y - 1532) < 22 or (y < 1510 and abs(x - 150) < 75): continue
    hgt = random.uniform(3, 8); base = Vector((x, y, WL - 2)); top = base + Vector((random.uniform(-1, 1), random.uniform(-1, 1), hgt))
    C.cyl(f"ACV_drowned_tree_{i}", base, top, 0.25, dead_m, seg=7, r2=0.06)
    for j in range(random.randint(2, 4)):
        s = base.lerp(top, random.uniform(0.45, 0.85)); a = random.uniform(0, 6.28)
        e = s + Vector((math.cos(a) * random.uniform(1.5, 3.2), math.sin(a) * random.uniform(1.5, 3.2), random.uniform(1.0, 2.6)))
        C.cyl(f"ACV_drowned_tree_{i}_br{j}", s, e, 0.1, dead_m, seg=6, r2=0.03)
log("drowned village", k)

# ---------------------------------------------------------------- trees on the hills and the river banks (none in the lake)
TP = C.tree_protos()
CAM = dict(loc=(-250.0, -210.0, 140.0), look=(30.0, 130.0, 40.0), lens=40.0)
pts = rng.uniform((-2200, -1600), (2200, 3400), (90000, 2)); hz = C.ground_z(FIELD, pts[:, 0], pts[:, 1])
TX, TY, TZ, TK, TS = [], [], [], [], []
for (x, y), z in zip(pts, hz):
    if y > 0 and z < WL + 1.5: continue
    if y <= 0 and z < 3.5: continue
    if -60 < y < 8 and abs(x) < 450: continue
    if math.hypot(x - CAM["loc"][0], y - CAM["loc"][1]) < 60: continue
    if y <= 0 and math.hypot(x + 60, y) < 900 and random.random() < .9: pass
    elif random.random() > min(1.0, 0.35 + max(0, z - (WL if y > 0 else 4)) / 40): continue
    TX.append(x); TY.append(y); TZ.append(z - 0.3); TK.append(random.choice((0, 1, 2, 3, 3, 4))); TS.append(random.uniform(8.0, 15.0))
C.scatter("ACV_trees", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32), np.array(TS, np.float32),
          rng.uniform(0, 6.283, len(TX)).astype(np.float32), z=np.array(TZ, np.float32))
log("trees", len(TX))

# ---------------------------------------------------------------- light (blue hour), colours, camera
C.light("dusk", key_energy=3.2, key_rot=(74, 0, 40), world_strength=1.15, haze=((0, 800, 90), (4400, 3600, 180), 0.0006))
log("recolour", RC.recolour(subjects=["ACV_dam", "ACV_crest_lamp"], warm=["ACV_crest_lamp"], warm_emit=["ACV_crest_lamp"],
                            keep=["ACV_key", "ACV_beam_haze", "ACV_water", "ACV_spray"]))
RC.green_leaves(.5)                                             # user, 23 Dec: half green in the trees, "lets use the same tone"
SKY = (.040, .070, .064)
def air(m_, d0, d1, most, least=0.0):                          # far things take the sky's colour: real distance, no noise in the render
    N, L = m_.node_tree.nodes, m_.node_tree.links; out = N["Material Output"]; src = out.inputs["Surface"].links[0].from_socket; em = N.new("ShaderNodeEmission"); em.label = "ACV_air"; em.inputs["Color"].default_value = (*SKY, 1); em.inputs["Strength"].default_value = 1.15
    c_ = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = d0; mr.inputs["From Max"].default_value = d1; mr.inputs["To Min"].default_value = least; mr.inputs["To Max"].default_value = most
    mx = N.new("ShaderNodeMixShader"); L.new(c_.outputs["View Distance"], mr.inputs["Value"]); L.new(mr.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); m_.cycles.emission_sampling = "NONE"
def far_hills():                                               # the real lake has mountains behind it (REF_pannavadi_03); the highest stands right of the bull, never behind its head
    def Hm(X, Y):
        z = np.full_like(X, -20.0)
        for px, py, hh, wx, wy in ((2350, 5000, 640, 900, 520), (3700, 5300, 520, 1000, 600), (1150, 5250, 330, 800, 480), (-300, 5400, 390, 900, 520), (-1750, 5100, 560, 850, 520), (-3300, 5200, 470, 1100, 600), (-5000, 5000, 420, 1100, 700), (5300, 5000, 430, 1100, 700)):
            z = z + (hh + 20) * np.exp(-np.abs((X - px) / wx) ** 1.55 - ((Y - py) / wy) ** 2) * .82
        n_ = np.sin(X * .0061 + 1.3 * np.sin(Y * .0043)) * np.cos(Y * .0071 - X * .0021) + .55 * np.sin(X * .0143 + Y * .0112) + .3 * np.sin(X * .031 - Y * .027)
        return z + n_ * np.clip(z / 420, 0, 1) * 42
    m_ = C.solid("ACV_hills_far", "#5d625f", 1.0, spec=0.0); C.terrain("ACV_hills_far", -6500, 6800, 3600, 6400, (260, 60), Hm, m_); return m_
air(far_hills(), 2000, 5600, .80, .56)
for m_ in list(bpy.data.materials):
    if m_.use_nodes and (m_.name.startswith(("ACV_leaf", "ACV_trunk")) or m_ in list(ground.data.materials)): air(m_, 1500, 4300, .80)
# at 1.5 km only shapes are left: the village is dark against a low bank of pale mist lying on the water behind it
far_m = C.solid("ACV_drowned_far", "#0f1413", 1.0, spec=0.0)
near_ = {}
def nearfar(m_):
    if m_.name in near_: return near_[m_.name]
    q = m_.copy(); q.name = m_.name + "_nearfar"; N, L = q.node_tree.nodes, q.node_tree.links; out = N["Material Output"]; src = out.inputs["Surface"].links[0].from_socket
    cd_ = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 180; mr.inputs["From Max"].default_value = 800; mx = N.new("ShaderNodeMixShader"); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*FB.srgb("#0f1413"), 1)
    B_ = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if B_ and B_.inputs["Base Color"].links:
        gp = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); nw = N.new("ShaderNodeTexNoise"); nw.inputs["Scale"].default_value = 1.3; nw.inputs["Detail"].default_value = 5; ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = -.9; wb = N.new("ShaderNodeMapRange"); wb.inputs["From Min"].default_value = WL - .35; wb.inputs["From Max"].default_value = WL + .45; wb.inputs["To Min"].default_value = .22; wb.inputs["To Max"].default_value = 1.0
        L.new(gp.outputs["Position"], sp.inputs[0]); L.new(gp.outputs["Position"], nw.inputs["Vector"]); L.new(nw.outputs[0], ma.inputs[0]); L.new(sp.outputs["Z"], ma.inputs[2]); L.new(ma.outputs[0], wb.inputs["Value"]); mw = N.new("ShaderNodeMix"); mw.data_type = "RGBA"; mw.blend_type = "MULTIPLY"; mw.inputs[0].default_value = 1; L.new(B_.inputs["Base Color"].links[0].from_socket, mw.inputs[6]); L.new(wb.outputs[0], mw.inputs[7]); L.new(mw.outputs[2], B_.inputs["Base Color"])
    L.new(cd_.outputs["View Distance"], mr.inputs["Value"]); L.new(mr.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(df.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); near_[m_.name] = q; return q
for o in bpy.data.objects:
    if o.name.startswith("ACV_drowned_") and o.type == "MESH":
        for sl in o.material_slots: m_ = sl.material; sl.link = "OBJECT"; sl.material = nearfar(m_)
bk = bpy.data.materials.new("ACV_beam_haze_bank"); bk.use_nodes = True; _N, _L = bk.node_tree.nodes, bk.node_tree.links; _N.remove(_N["Principled BSDF"])
_pv = _N.new("ShaderNodeVolumePrincipled"); _pv.inputs["Color"].default_value = (0.9, 0.95, 0.94, 1); _pv.inputs["Anisotropy"].default_value = 0.3; _L.new(_pv.outputs[0], _N["Material Output"].inputs["Volume"])
_g = _N.new("ShaderNodeNewGeometry"); _s = _N.new("ShaderNodeSeparateXYZ"); _L.new(_g.outputs["Position"], _s.inputs[0]); _m = _N.new("ShaderNodeMapRange")
_m.inputs["From Min"].default_value = WL; _m.inputs["From Max"].default_value = WL + 42; _m.inputs["To Min"].default_value = 1.0; _m.inputs["To Max"].default_value = 0.0
_n = _N.new("ShaderNodeTexNoise"); _n.inputs["Scale"].default_value = 0.006; _n.inputs["Detail"].default_value = 3; _L.new(_g.outputs["Position"], _n.inputs["Vector"]); _L.new(_s.outputs["Z"], _m.inputs["Value"])
_a = _N.new("ShaderNodeMath"); _a.operation = "MULTIPLY"; _L.new(_m.outputs[0], _a.inputs[0]); _L.new(_n.outputs["Fac"], _a.inputs[1])
_b = _N.new("ShaderNodeMath"); _b.operation = "MULTIPLY"; _b.inputs[1].default_value = 0.016; _L.new(_a.outputs[0], _b.inputs[0]); _L.new(_b.outputs[0], _pv.inputs["Density"])
C.box("ACV_beam_haze_bank", (250, 1960, WL + 21.2), (2100, 560, 42), bk, 0.0).visible_shadow = False
# the reveal: 1 smooth path through these keys (frame, place, aim, lens), slow at both ends; water, spray and foam move (4D noise)
FRAMES = int(os.environ.get("FB1_FRAMES", "576"))
log("moving noises", C.animate_noise({"ACV_water_lake": 0.7, "ACV_water_river": 1.9, "ACV_spray_jet": 12.0, "ACV_spray_foam": 5.5}, FRAMES))
KEYS = [(1, (177.5, 1499, WL + 2.5), (187.5, 1526, WL + 2.7), 46), (90, (173, 1466, WL + 4.6), (187, 1527, WL + 2.4), 43), (165, (154, 1290, 76), (180, 1515, 53), 39), (245, (88, 740, 132), (142, 1250, 40), 34),
        (335, (-34, 80, 188), (76, 640, 34), 29.5), (440, (-84, -340, 226), (16, 130, 42), 26.5), (576, (-80, -640, 250), (-26, 20, 40), 24)]
T = np.array([k[0] for k in KEYS], float); V = np.array([[*k[1], *k[2], k[3]] for k in KEYS], float); D = np.zeros_like(V)
for i in range(1, len(T) - 1):                                    # monotone tangents: no overshoot, no bump in the speed
    h0, h1 = T[i] - T[i - 1], T[i + 1] - T[i]; d0, d1 = (V[i] - V[i - 1]) / h0, (V[i + 1] - V[i]) / h1; w0, w1 = 2 * h1 + h0, h1 + 2 * h0
    with np.errstate(divide="ignore", invalid="ignore"): D[i] = np.where(d0 * d1 > 0, (w0 + w1) / (w0 / d0 + w1 / d1), 0)
def path(f):
    f = 1 + (f - 1) * (T[-1] - 1) / max(1, FRAMES - 1); i = min(len(T) - 2, max(0, int(np.searchsorted(T, f, "right")) - 1)); h = T[i + 1] - T[i]; t = (f - T[i]) / h
    return (2 * t ** 3 - 3 * t ** 2 + 1) * V[i] + (t ** 3 - 2 * t ** 2 + t) * h * D[i] + (-2 * t ** 3 + 3 * t ** 2) * V[i + 1] + (t ** 3 - t ** 2) * h * D[i + 1]
cam = C.camera_move("camA", KEYS[0][1], KEYS[-1][1], KEYS[0][2], KEYS[-1][2], 40.0, focus=None, frames=FRAMES); tgt = bpy.data.objects["camA_target"]; cd = cam.data; cd.clip_start = 1.0; cd.clip_end = 14000
for o in (cam, tgt): o.animation_data_clear()
P = np.array([path(f) for f in range(1, FRAMES + 1)]); ker = np.exp(-(np.arange(-24, 25) / 10.0) ** 2 / 2); ker /= ker.sum(); P = np.stack([np.convolve(np.pad(P[:, c], 24, mode="edge"), ker, "valid") for c in range(7)], 1)
for f in range(1, FRAMES + 1):
    v = P[f - 1]; cam.location = v[:3]; tgt.location = v[3:6]; cd.lens = v[6]; cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f); cd.keyframe_insert("lens", frame=f)
sc = bpy.context.scene; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
from bpy_extras.object_utils import world_to_camera_view as w2c
prev, worst = {}, {}
for f in range(1, FRAMES + 1):                                    # how fast things cross the picture (px a frame at 1080p)
    sc.frame_set(f)
    for n_, q in (("bull", (TX0, TY0, WL + 4)), ("roof", (120, 1450, WL)), ("wall mid", (0, 0, H)), ("wall left", (-300, 0, H)), ("sluice", (0, -40, 17))):
        u = w2c(sc, cam, Vector(q)); inside = u.z > 0 and 0 <= u.x <= 1 and 0 <= u.y <= 1
        if inside and n_ in prev: dpx = math.hypot((u.x - prev[n_].x) * 1920, (u.y - prev[n_].y) * 1080); worst[n_] = max(worst.get(n_, (0, 0)), (round(dpx, 1), f))
        if inside: prev[n_] = u.copy()
        else: prev.pop(n_, None)
log("fastest, px a frame", worst)
STILLS = [int(x) for x in os.environ.get("FB1_STILLS", "").split(",") if x]
sc.frame_set(1); C.finish(OUTB, None if STILLS else STILL, SAMPLES, exposure=1.0, log=log)
if STILLS:
    gdev = "METAL" if sys.platform == "darwin" else "OPTIX"; cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = gdev; cp.get_devices()
    for d in cp.devices: d.use = d.type == gdev
    sc.cycles.device = "GPU"; sc.render.image_settings.color_depth = "8"
    for f in STILLS: sc.frame_set(f); sc.render.filepath = STILL.replace(".png", f"_{f:03d}.png"); bpy.ops.render.render(write_still=True); log("still", f)
