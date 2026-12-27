"""The Ending S06, version 2 (PC, 27 Dec 2026, night). "An old woman's there too.": straight down on 1 print of a small bare foot, alone; the camera goes straight up: her line of short steps,
then hundreds of others, coming and going, then the edge of the lake. Version 1 had prints like stamps (steep walls, flat floors) in ground like asphalt. Now: soft pressed feet (heel and ball deepest, a low arch),
some in slippers, some already worn, in the same dried lake mud as the 2 cloth pictures (cloth_v2.py).
  FB1_RES=1920x1080 blender -b --factory-startup -y --python prints_v2.py -- <out.blend> <still.png> <samples> <frame,frame>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "384"); os.environ.setdefault("SHOT", "PRINTS"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[prints]", *a, flush=True); random.seed(20); P.R.seed(20); C.reset(); M = P.materials(); rs = random.Random(20)
# ---------------------------------------------------------------- 2 height maps: the wide one (4 mm a cell) and the fine one round her print (1.5 mm)
class Map:
    def __init__(s, W0, H0, CE): s.W0, s.H0, s.CE = W0, H0, CE; s.xs, s.ys = (np.arange(int(W0 / CE)) + .5) * CE - W0 / 2, (np.arange(int(H0 / CE)) + .5) * CE - H0 / 2; s.Z = np.zeros((len(s.ys), len(s.xs)), np.float32); s.D = np.zeros_like(s.Z)
    def at(s, X, Y_, D=False):
        Z = s.D if D else s.Z; ny, nx = Z.shape; i, j = np.clip((X + s.W0 / 2) / s.CE - .5, 0, nx - 1.001), np.clip((Y_ + s.H0 / 2) / s.CE - .5, 0, ny - 1.001); a, b = i.astype(int), j.astype(int); fx, fy = i - a, j - b
        return (Z[b, a] * (1 - fx) + Z[b, a + 1] * fx) * (1 - fy) + (Z[b + 1, a] * (1 - fx) + Z[b + 1, a + 1] * fx) * fy
WIDE, FINE = Map(13.8, 8.8, .004), Map(1.5, 1.1, .0015)
def ell(u, v, cu, cv, ru, rv, rot=0.0):      # about the distance to an ellipse, negative inside
    a, b = (u - cu) * math.cos(rot) + (v - cv) * math.sin(rot), -(u - cu) * math.sin(rot) + (v - cv) * math.cos(rot); k0 = np.hypot(a / ru, b / rv); k1 = np.hypot(a / ru ** 2, b / rv ** 2) + 1e-6; return k0 * (k0 - 1) / k1
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
SEED = [0]
def foot(x, y, yaw, left, L, dp, kind="bare", soft=.034):
    """1 print. yaw: where the toes point. L length in m, dp depth in m, soft: how wide the walls are (older = wider, shallower)"""
    SEED[0] += 1
    for m in (WIDE, FINE):
        r = L * .80; i0, i1, j0, j1 = int((x - r + m.W0 / 2) / m.CE), int((x + r + m.W0 / 2) / m.CE), int((y - r + m.H0 / 2) / m.CE), int((y + r + m.H0 / 2) / m.CE); i0, j0, i1, j1 = max(0, i0), max(0, j0), min(len(m.xs), i1), min(len(m.ys), j1)
        if i1 - i0 < 3 or j1 - j0 < 3: continue
        X, Y_ = np.meshgrid(m.xs[i0:i1], m.ys[j0:j1]); dx, dy = X - x, Y_ - y; c, s = math.cos(yaw), math.sin(yaw); n1, n2 = Q.fbm(X, Y_, .045, 3, SEED[0] % 50), Q.fbm(X + 9, Y_, .045, 3, SEED[0] % 47)
        v = (dx * c + dy * s) / L + .016 * n1; u = (-dx * s + dy * c) / L * (1 if left else -1) + .016 * n2      # v towards the toes; the big toe lies at negative u
        if kind == "bare":
            sole = smin(smin(ell(u, v, .004, -.372, .104, .122), ell(u, v, .050, -.11, .080, .27, .05), .085), ell(u, v, .004, .172, .186, .116, -.20), .075); toes = 9.0
            for cu, cv, ru, rv in ((-.112, .398, .050, .068), (-.020, .430, .030, .041), (.043, .413, .027, .036), (.098, .380, .025, .033), (.147, .334, .024, .030)): toes = np.minimum(toes, ell(u, v, cu, cv, ru, rv))
            q = smin(sole, toes, .012); pr = .50 + .50 * np.exp(-((v + .37) / .15) ** 2) + .40 * np.exp(-((v - .165) / .12) ** 2 - ((u + .045) / .17) ** 2) + .22 * np.exp(-((v - .40) / .10) ** 2) + .16 * np.exp(-((u + .112) / .05) ** 2 - ((v - .40) / .07) ** 2)
        else:
            q = smin(smin(ell(u, v, 0, -.355, .128, .140), ell(u, v, .012, -.08, .104, .30), .10), ell(u, v, -.004, .235, .176, .245), .10); pr = .62 + .16 * np.exp(-((v + .36) / .18) ** 2) + .14 * np.exp(-((v - .22) / .18) ** 2) - .10 * (np.sin(v * L / .0092 * 2 * math.pi) > .25) * SS((-q - .02) / .02)      # a slipper: flat, faint ribs
        k = SS((soft - q) / (2 * soft)); rim = np.exp(-((q - soft * 1.55) / (soft * .95)) ** 2) * (.7 + .5 * n1); Z = m.Z[j0:j1, i0:i1]; m.Z[j0:j1, i0:i1] = Z * (1 - k) - dp * pr * k + dp * .20 * rim * (1 - k); m.D[j0:j1, i0:i1] = np.maximum(m.D[j0:j1, i0:i1] * (1 - k), k * min(1, dp / .010))
# the others: lines of people between the land (below) and the water (above), coming and going; nobody steps where hers is at first
LN = []; cnt = 0
for i in range(int(E("LINES", "38"))): x0 = rs.gauss(-.6, 3.5); LN.append((x0, x0 * .45 + rs.gauss(.6, 2.6), rs.choice((1, 1, -1)), rs.uniform(.215, .262), rs.uniform(-.3, .3), rs.choice(("bare", "slip", "slip")), rs.uniform(.0070, .0125), rs.uniform(.034, .052)))
for i, (xa, xb, dr, L, ph, kd, dp, sf) in enumerate(LN):
    y, s_, k = -4.7 + ph, .60 * L / .245, 0
    while y < 2.0 + .55 * math.sin(i * 1.7):
        t = (y + 4.7) / 8.6; x = xa + (xb - xa) * t + .12 * math.sin(18 * t + i); yaw = math.atan2(8.6, xb - xa) + rs.gauss(0, .07) + (math.pi if dr < 0 else 0); lf = k % 2 == 0; off = .080 * (1 if lf else -1); xx, yy = x - math.sin(yaw) * off, y + math.cos(yaw) * off
        if math.hypot(xx, yy * 1.15) > E("FREE", ".86"): foot(xx, yy, yaw + (.12 if lf else -.12), lf, L * (1.05 if kd == "slip" else 1), dp * rs.uniform(.75, 1.15), kd, sf); cnt += 1
        y += s_ * rs.uniform(.92, 1.08); k += 1
# hers: a small bare foot, short steps, the last ones there; the one in the middle is a left foot
YAW = math.radians(E("YAW", "96")); STEP = .43
for k in range(-10, 5):
    a = YAW + .035 * math.sin(k * .9); d = k * STEP * (1 + .04 * math.sin(k * 2.3)); lf = k % 2 == 0; off = 0.0 if lf else -.135; xx, yy = d * math.cos(YAW) - math.sin(YAW) * off + .02 * math.sin(k * 1.3) * (k != 0), d * math.sin(YAW) + math.cos(YAW) * off
    if yy < 1.75: foot(xx, yy, a + (.10 if lf else -.10) + (0 if k else -.02), lf, .222, .0110 + .0012 * math.sin(k * 3.1), "bare", .031); cnt += 1
log("prints", cnt)
# ---------------------------------------------------------------- the ground
base = lambda X, Y_: .007 * Q.fbm(X, Y_, .55, 3, 4) + .045 * Q.fbm(X, Y_, 3.2, 2, 8) + .0016 * Q.fbm(X, Y_, .07, 3, 5); lake = lambda X, Y_: -.16 * SS((Y_ - 1.62 - .30 * np.sin(X * .8 + 2.2) - .13 * np.sin(X * 2.3 + 1)) / 1.1)
near = lambda X, Y_: FINE.at(X, Y_) + base(X, Y_) + lake(X, Y_); ZH = lambda X, Y_: WIDE.at(X, Y_) + base(X, Y_) + lake(X, Y_); f1 = lambda x, y: float(ZH(np.array([x]), np.array([y]))[0])
soil = Q.photo_grey("ACV_shore_soil", "dry_ground_01c", "#4a4339", "#a0957f", (.84, .98), E("GSC", "1.15"), nstr=E("GN", "1.0"))
two_ways(soil, E("CLOSE", ".62")); hole = lambda w, h, H: lambda X, Y_: H(X, Y_) - .06 * SS((w - np.abs(X)) / .04) * SS((h - np.abs(Y_)) / .04)
o1, F1 = C.terrain("ACV_shore_near", -.66, .66, -.46, .46, (820, 580), near, soil); o2, _ = C.terrain("ACV_shore_mid", -2.5, 2.5, -1.7, 1.6, (1000, 660), hole(.63, .43, ZH), soil); o3, _ = C.terrain("ACV_shore_wide", -6.8, 6.8, -4.3, 4.3, (1360, 860), hole(2.46, 1.56, ZH), soil)
for o, m in ((o1, FINE), (o2, WIDE), (o3, WIDE)):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); z = v.reshape(-1, 3); pr = np.clip(m.at(z[:, 0], z[:, 1], True), 0, 1); wet = np.clip(1 - SS((z[:, 2] + .115) / .10), 0, 1)
    o.data.attributes.new("damp", "FLOAT", "POINT").data.foreach_set("value", np.clip(wet + (E("DARK", ".28") + E("DARKW", ".30") * SS((np.hypot(z[:, 0], z[:, 1]) - .5) / 1.4)) * pr, 0, 1).astype(np.float32)); o.data.attributes.new("press", "FLOAT", "POINT").data.foreach_set("value", np.clip(pr + .5 * wet, 0, 1).astype(np.float32))
damp(soil, .33, .34)
wt = bpy.data.materials.new("ACV_stream_edge"); wt.use_nodes = True; B = wt.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.05, .065, .062, 1); B.inputs["Roughness"].default_value = .05; B.inputs["IOR"].default_value = 1.33; B.inputs["Alpha"].default_value = .80; N, L = wt.node_tree.nodes, wt.node_tree.links; tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.8; L.new(tc.outputs["Object"], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .02; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); wo = C.plane("ACV_stream_edge", -7, 7, .3, 4.6, -.105, wt)
for f in range(1, FRAMES + 1, 4): wo.location.z = .014 * math.sin(f / 24 * 1.15) + .004 * math.sin(f / 24 * 2.6); wo.keyframe_insert("location", frame=f); nz.inputs["W"].default_value = f / 24 * .35; nz.inputs["W"].keyframe_insert("default_value", frame=f)
# ---------------------------------------------------------------- small stones and clods, half in the ground, none in her print
def clod(seed, sub=2):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); r_ = np.random.default_rng(seed); p = np.array([v.co for v in b.verts]); n = Q.fbm(p[:, 0] * 1.3 + seed * 3.1, p[:, 1] * 1.3 + p[:, 2] * 1.7, 1.0, 3, seed); p = p * (1 + .42 * n[:, None]) * np.array([1, r_.uniform(.7, .95), r_.uniform(.55, .85)]); f = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); return p, f
PR = [clod(i) for i in range(8)]; gst = Q.photo_grey("ACV_shore_stone", "concrete_wall_006", "#4c473d", "#968d7a", (.70, .95), .8, nstr=.8); VV_, FF_, k = [], [], 0
for i in range(int(E("BITS", "1500"))):
    x, y = rs.uniform(-6.6, 6.6), rs.uniform(-4.1, 2.5); r = min(.020, .0016 + rs.expovariate(1 / .0034))
    if math.hypot(x, y) < .17 or float(WIDE.at(np.array([x]), np.array([y]), True)[0]) > .15: continue
    p, f = PR[rs.randrange(8)]; a = rs.uniform(0, 6.28); ca, sa = math.cos(a), math.sin(a); VV_.append(p @ np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]) * r + np.array([x, y, f1(x, y) + r * .15])); FF_.append(f + k); k += len(p)
bits = K.mesh("ACV_shore_bits", [tuple(map(float, v)) for v in np.concatenate(VV_)], [tuple(map(int, v)) for v in np.concatenate(FF_)], gst, smooth=False); C.uv_metres(bits)
# ---------------------------------------------------------------- light as in the cloth pictures, a little lower, so every print has a soft side; the camera as in version 1
m = mood("dawn", low=(.62, .64, .60), top=(.30, .37, .39), soft=.4, sky=E("SKY", ".56"), sun=E("SUN", "2.7"), el=E("EL", "17"), az=E("AZ", "-62"), ang=E("ANG", "5"), col=(1.0, .89, .74), a0=30, a1=120, am=.8, mist=.9, exp=E("EXP", ".74"))
up = [(0, (.0, -.0, .66), (.0, .0005, 0), None), (.14, (.0, .0, .68), (.0, .0005, 0), None), (.9, (.10, -.35, E("ZT", "7.2")), (.10, -.3495, 0), None), (1, (.10, -.36, E("ZT", "7.2") + .22), (.10, -.3595, 0), None)]; cam = fly(up, E("LENS", "24"), roll=lambda x: -5 + 13 * ease(x, .24), warp=rising(up, 0, .20, .05))
done(m, [], [], ["ACV_stream"], ARGS, log, sat=.18, ssat=.30, leaves=(.25, .9))
