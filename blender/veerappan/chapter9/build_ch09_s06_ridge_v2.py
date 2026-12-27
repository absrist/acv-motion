"""CH09 S06: a long forested ridge at first light (Mac, 26 Dec 2026). The REAL land of Chapter III S06 (M.M. Hills, chapter3/data_mmhills), a ridge west of the town, forest all over it. A zone, never a pin; no road, no house, nobody.
  The camera rises along the dark slope, close over the crowns, over the ridge; behind it lies the whole range in mist. Black at frame 1 (from the cut)
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s06_ridge_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "864"); sys.path[:0] = [os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[ridge]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); C.reset(); M = P.materials(); FILL = 0; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
Ld = np.load(os.path.join(Q.HERE, "data_mmhills", "land.npz")); XS, YS, Hh = Ld["xs"], Ld["ys"], Ld["H"].astype(float); DX = float(XS[1] - XS[0]); k = np.array([1, 4, 6, 4, 1.]) / 16
for _ in range(3): Hh = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, "edge"), k, "valid"), 0, np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, "edge"), k, "valid"), 1, Hh))
def Z(X, Y):      # smooth between the 19 m points (cubic), so a close slope shows no facets
    fx = np.clip((np.asarray(X, float) - XS[0]) / DX, 1, len(XS) - 3.01); fy = np.clip((np.asarray(Y, float) - YS[0]) / DX, 1, len(YS) - 3.01); i, j = fy.astype(int), fx.astype(int); u, v = fx - j, fy - i
    cr = lambda a, b, c, d, t: b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); rows = [cr(Hh[i + r, j - 1], Hh[i + r, j], Hh[i + r, j + 1], Hh[i + r, j + 2], u) for r in (-1, 0, 1, 2)]; return cr(*rows, v)
OX, OY = -5600.0, E("RY", "-150"); z1 = lambda x, y: float(Z(np.array([x]), np.array([y]))[0]); col_ = Z(np.linspace(-6100, -5000, 1101), np.full(1101, OY)); XC = -6100 + int(np.argmax(col_)); ZC = float(col_.max()); log("crest", XC, round(ZC))
OX = XC; loc = lambda X, Y: (np.asarray(X) + OX, np.asarray(Y) + OY)      # the scene's 0,0 = the crest under the camera's way
def crowns(X, Y, s, seed):      # soft round heaps: a forest from far
    gx, gy = np.floor(X / s), np.floor(Y / s); best = np.zeros(np.shape(X))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cx, cy = gx + a, gy + b; h = np.sin(cx * 127.1 + cy * 311.7 + seed) * 43758.5453; h -= np.floor(h); q = np.sin(cx * 269.5 + cy * 183.3 + seed) * 43758.5453; q -= np.floor(q); d = np.hypot(X - (cx + .2 + .6 * h) * s, Y - (cy + .2 + .6 * q) * s) / (s * .72); best = np.maximum(best, np.sqrt(np.clip(1 - d * d, 0, 1)) * (.65 + .35 * h))
    return best
def far_h(X, Y): return Z(*loc(X, Y)) - ZC + 9 * crowns(X, Y, 34, 3) * SS((np.hypot(X, Y) - 600) / 500)
def near_h(X, Y): e = 1 - SS((np.maximum(np.abs(X - 150) - 640, np.abs(Y) - 640)) / 60); return Z(*loc(X, Y)) - ZC + 5.5 * crowns(X, Y, 9.5, 5) * (.35 + .65 * SS((np.hypot(X + 100, Y) - 330) / 160)) + 1.2 * e
land_m = photo_grey("ACV_rg_land", "ms_dry_fallen_leaves", "#3d453c", "#6c7565", (.9, .98), .05, nstr=.6)
def forest_mat(name):      # tones of crowns, bigger patches over them
    m = photo_grey(name, "ms_dried_leaves_sticks", "#38413a", "#69735f", (.9, .98), .035, nstr=.5); N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; g = N.new("ShaderNodeNewGeometry"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 1 / 11.0; L.new(g.outputs["Position"], v.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .05; mr.inputs[2].default_value = .75; mr.inputs[3].default_value = 1.35; mr.inputs[4].default_value = .30; L.new(v.outputs["Distance"], mr.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[0].default_value = 1; L.new(src, q.inputs[6]); L.new(mr.outputs[0], q.inputs[7]); L.new(q.outputs[2], B.inputs["Base Color"]); return m
fm = forest_mat("ACV_rg_forest"); near, FN = C.terrain("ACV_rg_near", -490, 790, -640, 640, (760, 760), near_h, fm); far, FF = C.terrain("ACV_rg_far", -900, 13500, -9000, 9000, (1000, 1200), lambda X, Y: far_h(X, Y) - 14 * (1 - SS((np.maximum(np.abs(X - 150) - 560, np.abs(Y) - 560)) / 90)), fm); log("land")
gz = lambda x, y: float(Z(*loc(np.array([x]), np.array([y])))[0]) - ZC
# ---------------------------------------------------------------- real trees along the camera's way
TP = C.tree_protos(); LF = T.tidy(TP); q_ = random.Random(11); pts, used = [], {}; WAY = [(-330, 0), (-180, 0), (-60, 0), (120, 0)]
while len(pts) < int(E("TREES", "9000")):
    x, y = q_.uniform(-460, 330), q_.gauss(0, 190); g = (int(x / 5.2), int(y / 5.2))
    if abs(y) > 480 or g in used: continue
    used[g] = 1; k = q_.choice((0, 1, 2, 3)); h = q_.uniform(8.5, 13.5); pts.append((x, y, gz(x, y) - .5, k, h))
n2 = int(E("TREES2", "42000")); nr = np.random.default_rng(5); x2 = 330 + 2500 * nr.random(n2) ** .8; y2 = (nr.random(n2) - .5) * 2 * (300 + .75 * x2)
a = np.concatenate([np.array(pts), np.stack([x2, y2, 0 * x2, nr.integers(0, 4, n2), nr.uniform(11, 19, n2)], 1)]); a[:, 2] = Z(*loc(a[:, 0], a[:, 1])) - ZC - .4; a = a[np.hypot(a[:, 0] + 333.8, a[:, 1] + 28.7) > 2.0]; Q.put("ACV_wood_ridge", TP, a, 4); log("trees", len(a))
RC.recolour(subjects=[], warm=["ACV_lantern"], warm_emit=[], subject_sat=.3, sat=.16, keep=["ACV_sun"]); P.grey_leaves(.2, .8); Q.green(.35)
# ---------------------------------------------------------------- first light: a pale band behind the range, a little warm where the sun will come
sc = bpy.context.scene; LOW, TOP, SK = (.30, .355, .345), (.055, .085, .092), E("SKY", ".70"); bg = Q.sky(TOP, LOW, SK, .42); N, L = sc.world.node_tree.nodes, sc.world.node_tree.links; src = bg.inputs[0].links[0].from_socket; tc = N.new("ShaderNodeTexCoord"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; vm.inputs[1].default_value = Vector((1, .10, .035)).normalized(); nm = N.new("ShaderNodeVectorMath"); nm.operation = "NORMALIZE"; L.new(tc.outputs["Generated"], nm.inputs[0]); L.new(nm.outputs[0], vm.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[1].default_value = .72; mr.inputs[2].default_value = 1.0; mr.inputs[4].default_value = 1.0; L.new(vm.outputs["Value"], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (.92, .62, .36, 1); sz = N.new("ShaderNodeSeparateXYZ"); L.new(nm.outputs[0], sz.inputs[0]); rz = N.new("ShaderNodeMapRange"); rz.interpolation_type = "SMOOTHERSTEP"; rz.inputs[1].default_value = -.01; rz.inputs[2].default_value = .19; rz.inputs[3].default_value = E("GLOW", ".42"); rz.inputs[4].default_value = 0; L.new(sz.outputs[2], rz.inputs[0]); mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; L.new(mr.outputs[0], mz.inputs[0]); L.new(rz.outputs[0], mz.inputs[1]); L.new(mz.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], bg.inputs[0])
s_ = Q.sun(E("SUN", "1.5"), 5.0, 84, 2.0, (1.0, .74, .48)); s_.data.color = (1.0, .74, .48); s_.visible_glossy = False; f_ = Q.sun(E("FILL", ".55"), 62, 250, 60, (.74, .90, .92)); f_.data.color = (.74, .90, .92); f_.visible_glossy = False
def mist_air(mats, colour, strength):
    """distance and depth: the valleys fill with mist, the ridges stand out of it, 1 behind the other"""
    for m in mats:
        if not m.use_nodes or m.library: continue
        N, L = m.node_tree.nodes, m.node_tree.links; out = next((n for n in N if n.type == "OUTPUT_MATERIAL"), None)
        if not out or not out.inputs["Surface"].links or any(n.label == "ACV_air" for n in N): continue
        dst = out.inputs["Surface"]; sn = dst.links[0].from_node; sh = [i for i in sn.inputs if i.type == "SHADER"] if sn.type == "MIX_SHADER" else []
        if len(sh) == 2 and sh[0].links and sh[0].links[0].from_node.type == "BSDF_TRANSPARENT" and sh[1].links: dst = sh[1]
        src = dst.links[0].from_socket; em = N.new("ShaderNodeEmission"); em.label = "ACV_air"; em.inputs[0].default_value = (*colour, 1); em.inputs[1].default_value = strength; cd = N.new("ShaderNodeCameraData"); g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0])
        def mr(s, a, b, c, d, kind="SMOOTHSTEP"): r = N.new("ShaderNodeMapRange"); r.interpolation_type = kind; L.new(s, r.inputs[0]); [setattr(r.inputs[i + 1], "default_value", v) for i, v in enumerate((a, b, c, d))]; return r.outputs[0]
        def ma(op, a, b): q = N.new("ShaderNodeMath"); q.operation = op; [L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return q.outputs[0]
        no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1 / 900; no.inputs["Detail"].default_value = 3; L.new(g.outputs["Position"], no.inputs["Vector"]); z = ma("ADD", sp.outputs[2], ma("MULTIPLY", ma("SUBTRACT", no.outputs[0], .5), 150)); dist = mr(cd.outputs["View Distance"], 150, 11500, 0, .93, "LINEAR"); dist = ma("POWER", dist, .62); low = ma("MULTIPLY", mr(z, E("MZ1", "-90"), E("MZ0", "-420"), 0, .92), mr(cd.outputs["View Distance"], 500, 2600, 0, 1)); f = ma("SUBTRACT", 1.0, ma("MULTIPLY", ma("SUBTRACT", 1.0, dist), ma("SUBTRACT", 1.0, low)))
        mx = N.new("ShaderNodeMixShader"); L.new(f, mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], dst); m.cycles.emission_sampling = "NONE"
mist_air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern",))], tuple(v * 1.02 for v in LOW), SK)
g0 = gz(-330, 0); log("start ground", round(g0)); A = (-345, -26, gz(-345, -26) + 21); B = (-268, -20, gz(-268, -20) + 25); D = (-178, -10, gz(-178, -10) + 40); G = (-112, -4, E("GZ", "37"))
MV.path(FRAMES, [(0, A, (-120, 0, gz(-120, 0) + 24), (0, 0, 0), 0, 32), (.34, B, (60, 6, 14), (0, 0, 0), 0, 32), (.62, D, (700, 30, 8), (300, 0, 0), 0, 32), (1, G, (1200, 60, -34), (900, 0, 0), 0, 32)], fstop=None, a=.22, clip=.5, hold=60); sc.camera.data.clip_end = 40000
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".25"), log)
