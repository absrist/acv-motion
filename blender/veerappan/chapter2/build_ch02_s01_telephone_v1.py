"""CH02_S01_telephone: a magazine office in Chennai, the night of 31 July 2000 (Mac, 2026-12-23).
A plain push-button desk phone of the 1990s (off-white, no brand) under one warm desk lamp; everything else matte and darker.
Teal night through slatted shutters, a table fan turning, stacks of blank grey magazines, a blotter, a steel tumbler.
Calm dark space upper left for the 13-calls counter. Camera: 16 s, a slow push from the desk's edge to the phone.
  FB1_RES=960x540 blender -b --factory-startup --python build_ch02_s01_telephone_v1.py -- out.blend still.png 64 start,end"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch02_mac_common as K
from ch02_mac_common import *
OUTB, STILL, SMP, FR = K.args()
log = lambda *a: print("[tel]", *a, flush=True)
rng = random.Random(31072000); C.reset()
T = 0.76                                                         # desk top height (m)

# ---------------------------------------------------------------- materials
desk = photo_grey("ACV_desk_wood", "dark_wooden_planks", "#252927", "#5a5e59", (0.5, 0.78), 2.3, nstr=0.45, rot=(0, 0, math.radians(90)))
wall = photo_grey("ACV_office_wall", "beige_wall_001", "#4a4f4b", "#868a85", (0.88, 0.97), 0.8, nstr=0.9)
shut = photo_grey("ACV_shutter_wood", "dark_wooden_planks", "#2a2f2c", "#666b66", (0.7, 0.88), 2.6)
phone = grain(solid("ACV_phone_shell", "#e5e3dc", 0.34, spec=0.5), 1400, 0.10, 0.0001)
pdark = grain(solid("ACV_phone_panel", "#626762", 0.5), 1400, 0.1, 0.0001)
key = solid("ACV_phone_key", "#d8d7d1", 0.4); ink = solid("ACV_phone_ink", "#303532", 0.6)
cordm = solid("ACV_phone_cord", "#d8d7d1", 0.42); hole = solid("ACV_dark_hole", "#141816", 0.9)
steel = grain(solid("ACV_steel_tumbler", "#a8aaa5", 0.32, metal=0.9), 300, 0.08, 0.0002)
lampm = grain(solid("ACV_lampshade_paint", "#4c524e", 0.42, metal=0.2), 700, 0.12, 0.0002)
lampin = solid("ACV_lampshade_inside", "#e5e3dc", 0.5); bulb = emit("ACV_lamp_bulb", "#ffb76a", 26.0)
fanm = solid("ACV_fan_paint", "#7d827d", 0.5, metal=0.3); fanb = solid("ACV_fan_blade", "#a8aaa5", 0.45)
leather = grain(solid("ACV_blotter_leather", "#2b302d", 0.62), 420, 0.35, 0.0006); paper = grain(solid("ACV_paper", "#c9c8c2", 0.85), 260, 0.15, 0.0003)
covers = [grain(solid(f"ACV_cover_{i}", h, 0.5), 200, 0.08, 0.0002) for i, h in enumerate(("#6b706b", "#858984", "#a8aaa5", "#767b76", "#93978f"))]
floor = solid("ACV_floor", "#2c302d", 0.85)

# ---------------------------------------------------------------- the desk and the room
DX, DY = 1.9, 0.92
C.box("ACV_desk_top", (0, 0.10, T - 0.02), (DX, DY, 0.04), desk, 0.004)
C.box("ACV_desk_edge", (0, 0.10 - DY / 2 - 0.006, T - 0.024), (DX + 0.01, 0.014, 0.05), desk, 0.004)
C.box("ACV_desk_front", (0, 0.10 - DY / 2 + 0.06, T - 0.20), (DX - 0.1, 0.03, 0.32), desk, 0.004)
C.box("ACV_floor", (0, 0.4, -0.01), (7, 7, 0.02), floor, 0)
WX, WZ, WW, WH = 0.62, 1.42, 1.02, 1.05; YW = 1.75                 # window centre and size, wall plane
for nm, x0, x1, z0, z1 in (("L", -3, WX - WW / 2, 0, 3), ("R", WX + WW / 2, 3, 0, 3), ("B", WX - WW / 2, WX + WW / 2, 0, WZ - WH / 2), ("T", WX - WW / 2, WX + WW / 2, WZ + WH / 2, 3)):
    C.box(f"ACV_wall_{nm}", ((x0 + x1) / 2, YW + 0.09, (z0 + z1) / 2), (x1 - x0, 0.18, z1 - z0), wall, 0)
C.box("ACV_wall_right", (2.3, 0.4, 1.5), (0.1, 4, 3), wall, 0); C.box("ACV_wall_left", (-2.4, 0.4, 1.5), (0.1, 4, 3), wall, 0)
C.box("ACV_skirting", (0, YW - 0.01, 0.06), (6, 0.02, 0.12), shut, 0.003)
FT = 0.055
for nm, c, s in (("L", (WX - WW / 2 + FT / 2, YW + 0.02, WZ), (FT, 0.12, WH)), ("R", (WX + WW / 2 - FT / 2, YW + 0.02, WZ), (FT, 0.12, WH)),
                 ("T", (WX, YW + 0.02, WZ + WH / 2 - FT / 2), (WW, 0.12, FT)), ("U", (WX, YW + 0.02, WZ - WH / 2 + FT / 2 + 0.004), (WW, 0.10, FT + 0.012)), ("S", (WX, YW - 0.02, WZ - WH / 2 + 0.02), (WW + 0.1, 0.2, 0.04))):
    C.box("ACV_win_" + nm, c, s, shut, 0.003)
LW = (WW - 2 * FT) / 2 - 0.001; LH = WH - 2 * FT


def leaf(side, open_deg):
    """one louvred shutter leaf, hinged at the frame; slats tilt so the night only comes through in lines"""
    o = []; s = 1 if side == "L" else -1
    for nm, cx, cz, sx, sz in (("a", 0.022, 0, 0.044, LH), ("b", LW - 0.022, 0, 0.044, LH), ("t", LW / 2, LH / 2 - 0.025, LW, 0.05), ("m", LW / 2, -0.03, LW, 0.045), ("u", LW / 2, -LH / 2 + 0.03, LW, 0.06)):
        o.append(C.box(f"ACV_shut_{side}{nm}", (s * cx, 0, cz), (sx, 0.028, sz), shut, 0.0025))
    z = -LH / 2 + 0.08
    while z < LH / 2 - 0.06:
        if abs(z + 0.03) > 0.036:
            b = C.box(f"ACV_slat_{side}", (s * LW / 2, 0, z), (LW - 0.08, 0.036, 0.006), shut, 0.0015); b.rotation_euler.x = math.radians(38 + rng.uniform(-2.5, 2.5)); o.append(b)
        z += 0.030
    K.group(f"ACV_leaf_{side}", o, (WX - s * (WW / 2 - FT), YW + 0.01, WZ), (0, 0, -s * open_deg))


leaf("L", 0.6); leaf("R", 7.0)
night = emit("ACV_window_night", "#7fd8c8", 0.34); C.box("ACV_window_night", (WX, YW + 0.7, WZ), (3.2, 0.02, 2.6), night, 0)
log("room")

# ---------------------------------------------------------------- the phone: wedge body, handset lengthwise on the left, keypad on the right
PW, PD = 0.182, 0.222; h0, h1 = 0.036, 0.074                       # width, depth, front and back height
slope = lambda y: h0 + (h1 - h0) * (y + PD / 2) / PD
parts = [K.extrude_x("ACV_phone_body", [(-PD / 2, 0.006), (-PD / 2, h0 - 0.004), (-PD / 2 + 0.008, h0 + 0.001), (PD / 2 - 0.03, slope(PD / 2 - 0.03)), (PD / 2, h1 - 0.012), (PD / 2, 0.006)], PW, phone, 0.0055, 4)]
parts.append(K.extrude_x("ACV_phone_foot", [(-PD / 2 + 0.008, 0.0), (-PD / 2 + 0.008, 0.007), (PD / 2 - 0.008, 0.007), (PD / 2 - 0.008, 0.0)], PW - 0.016, ink))
sl = math.atan2(h1 - h0, PD)


def on_face(nm, x, y, w, d, t, m_, lift=0.0, b=0.001):
    o = C.box(nm, (x, y, slope(y) + 0.001 + lift), (w, d, t), m_, b); o.rotation_euler.x = sl; parts.append(o); return o


KX, KY = 0.040, -0.030                                             # keypad centre
on_face("ACV_phone_padframe", KX, KY, 0.078, 0.092, 0.003, pdark, 0.0, 0.0018)
f_ = bpy.data.curves.new("ACV_digit", "FONT")
for r_, row in enumerate(("123", "456", "789", "*0#")):
    for c_, ch in enumerate(row):
        x, y = KX + (c_ - 1) * 0.0225, KY + (1.5 - r_) * 0.0205
        on_face(f"ACV_phone_key_{ch}", x, y, 0.0165, 0.0130, 0.006, key, 0.0035, 0.0014)
        cu = bpy.data.curves.new("ACV_digit", "FONT"); cu.body = ch; cu.size = 0.0095; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.00004; cu.materials.append(ink)
        o = bpy.data.objects.new("ACV_digit", cu); C.col().objects.link(o); o.location = (x, y - (0.0026 if ch == "*" else 0.0004), slope(y) + 0.001 + 0.0035 + 0.00315); o.rotation_euler.x = sl; parts.append(o)
for i in range(3): on_face(f"ACV_phone_fn_{i}", KX + (i - 1) * 0.0245, KY - 0.0605, 0.0185, 0.0085, 0.005, pdark, 0.001, 0.0012)
on_face("ACV_phone_card", KX, 0.050, 0.074, 0.030, 0.0012, pdark, 0.0, 0.0006); on_face("ACV_phone_card_paper", KX, 0.050, 0.068, 0.025, 0.0008, key, 0.0007, 0.0003)
HX = -0.050                                                       # cradle (two wells) and the handset
for yy in (-0.071, 0.071): on_face("ACV_phone_well", HX, yy, 0.054, 0.052, 0.0012, pdark, 0.0, 0.0005)
on_face("ACV_phone_hook", HX, 0.030, 0.012, 0.014, 0.012, key, 0.002, 0.002)
v, f = [], []; NS, NR = 41, 16; HL = 0.212
for i in range(NS):
    s = -1 + 2 * i / (NS - 1); e = min(1.0, max(0.0, (abs(s) - 0.50) / 0.16)); e = e * e * (3 - 2 * e)      # 0 = the grip, 1 = ear and mouth pieces
    cap = min(1.0, (1 - abs(s)) / 0.05); cap = 0.80 + 0.20 * math.sin(cap * math.pi / 2)
    w = (0.033 + 0.016 * e) * cap; top = 0.041 + 0.009 * (1 - s * s); bot = top - (0.018 + 0.021 * e) * (0.88 + 0.12 * cap)
    for k in range(NR):
        a = 2 * math.pi * k / NR; ca, sa = math.cos(a), math.sin(a); q = 0.42
        v.append((math.copysign(abs(ca) ** q, ca) * w / 2, s * HL / 2, (top + bot) / 2 + math.copysign(abs(sa) ** q, sa) * (top - bot) / 2))
f = [(i * NR + k, i * NR + (k + 1) % NR, (i + 1) * NR + (k + 1) % NR, (i + 1) * NR + k) for i in range(NS - 1) for k in range(NR)] + [tuple(range(NR)), tuple(range(NS * NR - 1, (NS - 1) * NR - 1, -1))]
hs = K.mesh("ACV_phone_handset", v, f, phone); sd = hs.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 1
hs.location = (HX, 0, slope(0) - 0.0045); hs.rotation_euler.x = sl; parts.append(hs)
PH = Vector((0.10, 0.02, T + 0.0045)); PR = -14.0
tel = K.group("ACV_phone", parts, PH, (0, 0, PR))
# coiled cord: from the mouthpiece end, out over the desk in a lazy loop, back into the body's left side
M = Matrix.Translation(PH) @ Matrix.Rotation(math.radians(PR), 4, "Z")
a0 = M @ Vector((HX, -HL / 2 + 0.004, slope(-0.1) + 0.014)); a1 = M @ Vector((-PW / 2 + 0.002, -0.02, 0.016)); zt = T + 0.0118
ctl = [a0, a0 + Vector((-0.004, -0.03, -0.012)), Vector((a0.x - 0.02, a0.y - 0.055, zt)), Vector((a0.x - 0.10, a0.y - 0.075, zt)), Vector((a0.x - 0.175, a0.y - 0.02, zt)),
       Vector((a0.x - 0.165, a0.y + 0.055, zt)), Vector((a1.x - 0.06, a1.y + 0.005, zt)), a1 + Vector((-0.02, 0, 0)), a1]


def cat(P, t):
    i = min(int(t), len(P) - 2); u = t - i; p = [P[max(0, min(len(P) - 1, i + d))] for d in (-1, 0, 1, 2)]
    return 0.5 * ((2 * p[1]) + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)


n = 2400; path = [cat(ctl, (len(ctl) - 1) * i / n) for i in range(n + 1)]; turns = 62; coil = []
for i, p in enumerate(path):
    t = i / n; d = (path[min(n, i + 1)] - path[max(0, i - 1)]).normalized(); sd_ = d.cross(Vector((0, 0, 1))).normalized(); up = sd_.cross(d)
    r = 0.0046 * min(1.0, t / 0.05, (1 - t) / 0.05); a = 2 * math.pi * turns * t; coil.append(p + sd_ * math.cos(a) * r + up * math.sin(a) * r)
K.tube("ACV_phone_cord", coil, 0.00155, cordm, 2)
b0 = M @ Vector((0.03, PD / 2 - 0.004, 0.012))
K.tube("ACV_phone_line", [b0, b0 + Vector((0.02, 0.05, -0.010)), Vector((b0.x + 0.09, 0.30, T + 0.003)), Vector((b0.x + 0.05, 0.44, T + 0.003)), Vector((b0.x + 0.05, 0.575, T + 0.002)), Vector((b0.x + 0.05, 0.60, T - 0.2))], 0.0021, cordm, 3, kind="NURBS")
log("phone")

# ---------------------------------------------------------------- the desk lamp: the one warm light
LX, LY = 0.415, 0.215; HEAD = Vector((0.235, 0.075, T + 0.375)); aim = Vector((0.085, 0.0, T + 0.03))
b_ = K.lathe("ACV_lampbase", [(0.0, 0.030), (0.022, 0.030), (0.030, 0.026), (0.082, 0.018), (0.090, 0.010), (0.090, 0.0), (0.0, 0.0)], lampm, 48); b_.location = (LX, LY, T)
J = Vector((LX + 0.045, LY + 0.03, T + 0.235)); C.cyl("ACV_lamparm_1", (LX, LY, T + 0.025), J, 0.0065, lampm, 16)
hd = (aim - HEAD).normalized(); back = HEAD - hd * 0.055; C.cyl("ACV_lamparm_2", J, back, 0.0055, lampm, 16)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.013, segments=20, ring_count=12, location=J); bpy.context.object.data.materials.append(lampm); bpy.context.object.name = "ACV_lampjoint"
sh = K.lathe("ACV_lampshade", [(0.0, -0.075), (0.022, -0.075), (0.026, -0.070), (0.028, -0.030), (0.040, -0.018), (0.078, 0.052), (0.081, 0.055)], lampm, 48)
si = K.lathe("ACV_lampshade_in", [(0.080, 0.054), (0.075, 0.050), (0.037, -0.016), (0.0, -0.018)], lampin, 48)
q = hd.to_track_quat("Z", "Y").to_euler()
for o in (sh, si): o.location = HEAD; o.rotation_euler = q
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.021, segments=24, ring_count=14, location=HEAD + hd * 0.016); bo = bpy.context.object; bo.data.materials.append(bulb); bo.name = "ACV_lamp_bulb"; bo.visible_shadow = False
K.lamp("ACV_lamp_spot", "SPOT", HEAD + hd * 0.02, 7.5, SODIUM, aim, spot_size=math.radians(104), spot_blend=0.55, shadow_soft_size=0.022)
log("lamp")

# ---------------------------------------------------------------- blotter, magazines, tumbler, pen
C.box("ACV_blotter", (-0.02, -0.225, T + 0.002), (0.50, 0.20, 0.004), leather, 0.0015, math.radians(-2)); C.box("ACV_blotter_paper", (-0.02, -0.225, T + 0.0045), (0.44, 0.165, 0.001), paper, 0.0003, math.radians(-2))
K.tube("ACV_pen", [(0.10, -0.245, T + 0.0095), (0.205, -0.205, T + 0.0095)], 0.0043, ink, 4); K.tube("ACV_pen_cap", [(0.178, -0.2153, T + 0.0095), (0.212, -0.2023, T + 0.0095)], 0.0052, steel, 4)


def stack(x, y, n_, rz, jit=0.010):
    z = T
    for i in range(n_):
        t = rng.uniform(0.0036, 0.0062); a = math.radians(rz + rng.gauss(0, 2.2)); ox, oy = rng.gauss(0, jit), rng.gauss(0, jit); w, d = 0.203, 0.272
        C.box(f"ACV_mag_pages", (x + ox, y + oy, z + t / 2), (w - 0.002, d - 0.002, t - 0.0008), paper, 0, a)
        cv = rng.choice(covers)
        for zz in (z + 0.0002, z + t - 0.0002): C.box("ACV_mag_cover", (x + ox, y + oy, zz), (w, d, 0.0005), cv, 0, a)
        z += t + 0.0003
    R_ = Matrix.Rotation(a, 3, "Z"); top = Vector((x + ox, y + oy, z))      # the top cover: a darker picture block and a plain band, no words
    for dy, h_, m_ in ((-0.022, 0.185, covers[0]), (0.102, 0.036, covers[2])):
        C.box("ACV_mag_block", top + R_ @ Vector((0, dy, 0.0002)), (0.180, h_, 0.0003), m_, 0, a)


stack(-0.47, 0.20, 25, 9); stack(-0.70, 0.02, 14, -6); stack(-0.40, 0.42, 33, -3); stack(0.72, 0.02, 9, 12)
tb = K.lathe("ACV_tumbler", [(0.0, 0.002), (0.026, 0.002), (0.028, 0.0), (0.030, 0.004), (0.0365, 0.098), (0.0385, 0.101), (0.0375, 0.102), (0.0350, 0.098), (0.0285, 0.007), (0.0, 0.006)], steel, 48); tb.location = (-0.205, -0.02, T)
log("props")

# ---------------------------------------------------------------- the table fan, behind, against the window; it turns
FX, FY, FZ = 0.60, 0.44, T + 0.30; R_F = 0.155; fan = []
b2 = K.lathe("ACV_fan_base", [(0.0, 0.05), (0.030, 0.05), (0.045, 0.035), (0.095, 0.018), (0.100, 0.0), (0.0, 0.0)], fanm, 40); b2.location = (FX, FY, T)
C.cyl("ACV_fan_stem", (FX, FY, T + 0.04), (FX, FY, FZ), 0.013, fanm, 20)
mt = K.lathe("ACV_fan_motor", [(0.0, -0.13), (0.032, -0.125), (0.048, -0.09), (0.050, -0.03), (0.040, -0.012), (0.0, -0.012)], fanm, 32); fan.append(mt)
for z_, r_ in ((-0.040, R_F), (0.030, R_F)): fan.append(K.tube("ACV_fan_ring", [(math.cos(a) * r_, math.sin(a) * r_, z_ * 0.2) for a in np.linspace(0, 2 * math.pi, 65)[:-1]], 0.0032, fanm, 2, True))
for z_, r_ in ((0.034, 0.03), (0.030, 0.085)): fan.append(K.tube("ACV_fan_ring", [(math.cos(a) * r_, math.sin(a) * r_, z_) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], 0.0014, fanm, 2, True))
for i in range(44):
    a = 2 * math.pi * i / 44; ca, sa = math.cos(a), math.sin(a)
    fan.append(K.tube("ACV_fan_wire", [(ca * r_, sa * r_, z_) for r_, z_ in ((0.028, 0.034), (0.085, 0.031), (0.135, 0.018), (R_F, 0.004), (0.135, -0.034), (0.05, -0.052))], 0.0010, fanm, 1))
cp_ = K.lathe("ACV_fan_cap", [(0.0, 0.040), (0.024, 0.038), (0.030, 0.032), (0.0, 0.030)], fanm, 32); fan.append(cp_)
v, f = [], []
for b in range(3):
    o0 = len(v)
    for i in range(9):
        r_ = 0.018 + (0.132 - 0.018) * i / 8; hw = math.radians(16 + 26 * math.sin(min(1, i / 6) * math.pi / 2))
        for j in range(5):
            a = 2 * math.pi * b / 3 + (j / 4 - 0.5) * 2 * hw; v.append((math.cos(a) * r_, math.sin(a) * r_, (j / 4 - 0.5) * 0.036 * (0.4 + 0.6 * i / 8)))
    f += [(o0 + i * 5 + j, o0 + i * 5 + j + 1, o0 + (i + 1) * 5 + j + 1, o0 + (i + 1) * 5 + j) for i in range(8) for j in range(4)]
bl = K.mesh("ACV_fan_blades", v, f, fanb); fan.append(bl)
bl.rotation_euler.z = 0; bl.keyframe_insert("rotation_euler", index=2, frame=1); bl.rotation_euler.z = math.radians(102) * (FRAMES - 1); bl.keyframe_insert("rotation_euler", index=2, frame=FRAMES)
try:
    act = bl.animation_data.action; fcs = getattr(act, "fcurves", None) or act.layers[0].strips[0].channelbags[0].fcurves
    for fc in fcs:
        fc.extrapolation = "LINEAR"
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    log("fan linear")
except Exception as e: log("FAN KEYS NOT LINEAR", e)
K.group("ACV_fan", fan, (FX, FY, FZ), (90 - 4, 0, -24))
log("fan")

# ---------------------------------------------------------------- light: teal night through the slats, a little sky, thin room haze
K.lamp("ACV_window_moon", "AREA", (WX + 0.25, YW + 0.55, WZ + 0.55), 36, CYAN, (0.1, 0.3, T), shape="RECTANGLE", size=1.0, size_y=0.9).visible_camera = False
K.lamp("ACV_window_fill", "AREA", (-1.3, -1.1, 2.2), 2.2, MOON, (0.0, 0.3, T), shape="DISK", size=1.6).visible_glossy = False
C.light("night", key_energy=0.0, world_strength=0.30); bpy.data.objects["ACV_key"].hide_render = True
K.haze((0, 0.55, 1.4), (4.4, 2.35, 2.8), 0.030)
log("recolour", RC.recolour(subjects=["ACV_phone"], warm=["ACV_lamp_spot"], warm_emit=["ACV_lamp_bulb"], keep=["ACV_window", "ACV_beam_haze", "ACV_dark"]))

# ---------------------------------------------------------------- camera: from the desk's edge to the phone; calm dark space upper left
C.camera_move("camA", (-0.33, -0.98, T + 0.40), (-0.115, -0.50, T + 0.225), (0.015, 0.10, T + 0.125), (0.035, 0.05, T + 0.075), 38, focus=(0.10, 0.0, T + 0.05), fstop=5.6, frames=FRAMES)
sc = bpy.context.scene; bpy.data.cameras["camA"].clip_start = 0.02; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; bl.cycles.motion_steps = 4
K.finish(OUTB, STILL, SMP, FR, 1.0, log)
