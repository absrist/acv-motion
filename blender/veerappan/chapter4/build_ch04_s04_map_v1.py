"""Chapter IV, S04 (PC, 27 Dec 2026): the map of 14 August 1992. "Shakeel takes it to his chief. ... And the chief decides to go himself."
The real land at noon, in haze: under us the fields and roofs of Ramapura, and the only road out of them to the south. The camera looks straight down, then it lifts its head along the road: forest, forest, and no roof for the whole way to Meenyam (Google Maps: 23.7 km).
The gold line, the names and the date are layers (track mode writes their places for every frame).
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch04_s04_map_v1.py -- <out.blend> <still.png> <samples> <frames>
  blender -b <out.blend> -y --python build_ch04_s04_map_v1.py -- track <out.json>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "312"); H4 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H4, "..", "chapter6"))
import json, math
import numpy as np
Z = np.load(H4 + "/data/m4_land.npz"); XS, YS, HG = Z["xs"], Z["ys"], Z["h"]; EX = 2.0; ny, nx = HG.shape; MX, MY = 111.320 * math.cos(math.radians(11.96)), 110.574; km = lambda la, lo: ((lo - 77.12) * MX, (la - 11.96) * MY); RAM, MEE = km(12.00367, 77.39789), km(11.83604, 77.32606)
def samp(A, x, y):
    x, y = np.clip(np.asarray(x, float), XS[0], XS[-1] - 1e-6), np.clip(np.asarray(y, float), YS[0], YS[-1] - 1e-6); j, i = np.searchsorted(XS, x, "right") - 1, np.searchsorted(YS, y, "right") - 1; b, a = (x - XS[j]) / (XS[j + 1] - XS[j]), (y - YS[i]) / (YS[i + 1] - YS[i]); return A[i, j] * (1 - a) * (1 - b) + A[i + 1, j] * a * (1 - b) + A[i, j + 1] * (1 - a) * b + A[i + 1, j + 1] * a * b
elev = lambda x, y: samp(HG, x, y) / 1000 * EX - 1.0; UP = .020      # km; UP = the road's height over the bare ground, so the trees don't cover it
def along(R_, st): d = np.r_[0, np.cumsum(np.hypot(*np.diff(R_, axis=0).T))]; t = np.arange(0, d[-1], st); return np.interp(t, d, R_[:, 0]), np.interp(t, d, R_[:, 1])
if "track" in sys.argv:
    import bpy; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as W2C
    sc = bpy.context.scene; cam = sc.camera; ob = bpy.data.objects["ACV_m4_land"]; P_ = [Vector((x, y, float(elev(x, y)) + UP)) for x, y in zip(*along(Z["route"], .12))]; PV = {k: Vector((*p, float(elev(*p)) + UP)) for k, p in {"RAMAPURA": RAM, "MEENYAM": MEE}.items()}; dg = bpy.context.evaluated_depsgraph_get(); out = {"frames": sc.frame_end, "route": [], "pins": {k: [] for k in PV}}
    def scr(p, cp): v = W2C(sc, cam, p); q = p - cp; ok = ob.ray_cast(cp, q.normalized(), distance=q.length - .15)[0]; return [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), int(v.z > 0 and not ok)]
    for f in range(1, sc.frame_end + 1): sc.frame_set(f); cp = cam.matrix_world.translation.copy(); out["route"].append([scr(p, cp) for p in P_]); [out["pins"][k].append(scr(p, cp)) for k, p in PV.items()]
    json.dump(out, open(sys.argv[-1], "w"), separators=(",", ":")); print("TRACK", len(P_), "points", sc.frame_end, "frames", flush=True); sys.exit()
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[map4]", *a, flush=True); random.seed(4); C.reset(); rs = random.Random(4); rn = np.random.default_rng(4); lin4 = lambda h: (*AV.lin(h), 1)
# ---------------------------------------------------------------- noon in the haze: a pale sky, 1 colour for the horizon and the far land
HZ, TOPC = tuple(E("HZ", ".42") * v for v in (.94, 1.0, .985)), (.17, .235, .25); w = bpy.data.worlds.new("ACV_noon"); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[2].default_value = .40; L.new(sp.outputs[2], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*HZ, 1); mx.inputs[7].default_value = (*TOPC, 1); L.new(mr.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = E("SKY", "1.0")
s = Q.sun(E("SUN", "3.0"), E("EL", "35"), E("AZ", "112"), 2.5, (1.0, .95, .86)); s.visible_glossy = False
# ---------------------------------------------------------------- the land
gx, gy = np.meshgrid(XS, YS); fr_ = Z["forest"]; V = np.dstack([gx, gy, HG / 1000 * EX - 1.0]).reshape(-1, 3); rx, ry = along(Z["road"], .04); dm = np.full(fr_.shape, 9.0, np.float32)
import mathutils
kd = mathutils.kdtree.KDTree(len(rx)); [kd.insert((float(a), float(b), 0), i) for i, (a, b) in enumerate(zip(rx, ry))]; kd.balance(); I_, J_ = np.where((gx > 8) & (gx < 60) & (gy > -44) & (gy < 16)); dm[I_, J_] = [kd.find((float(gx[i, j]), float(gy[i, j]), 0))[2] for i, j in zip(I_, J_)]; clear_ = np.clip((dm - .045) / .075, 0, 1); V[:, 2] += (fr_ * clear_ * (.022 + .050 * rn.random(fr_.shape))).ravel(); fr2 = fr_ * (.35 + .65 * clear_)
idx = np.arange(nx * ny).reshape(ny, nx); FC = np.dstack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]]).reshape(-1, 4); me = bpy.data.meshes.new("ACV_m4_land"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(FC.size); me.loops.foreach_set("vertex_index", FC.astype(np.int32).ravel()); me.polygons.add(len(FC)); me.polygons.foreach_set("loop_start", np.arange(0, FC.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(FC), bool)); me.update(calc_edges=True)
for nm, A in (("forest", fr2), ("water", Z["water"]), ("fine", Z["fine"])): at_ = me.attributes.new(nm, "FLOAT", "POINT"); at_.data.foreach_set("value", A.astype(np.float32).ravel())
land = bpy.data.objects.new("ACV_m4_land", me); C.col().objects.link(land); m = bpy.data.materials.new("ACV_m4_land"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .92; B.inputs["Specular IOR Level"].default_value = .12; me.materials.append(m)
at1 = lambda n: (lambda q: (setattr(q, "attribute_name", n), q)[1])(N.new("ShaderNodeAttribute")); mix = lambda f, a, b, t="MIX": (lambda q: (setattr(q, "data_type", "RGBA"), setattr(q, "blend_type", t), [L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v) for i, v in ((0, f), (6, a), (7, b))], q.outputs[2])[-1])(N.new("ShaderNodeMix")); geo = N.new("ShaderNodeNewGeometry")
def noise(sc_, det=5, ro=.55): q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc_; q.inputs["Detail"].default_value = det; q.inputs["Roughness"].default_value = ro; L.new(geo.outputs["Position"], q.inputs["Vector"]); return q.outputs["Fac"]
def rng_(v, a, b, c=0, d=1): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; [setattr(q.inputs[i + 1], "default_value", x) for i, x in enumerate((a, b, c, d))]; L.new(v, q.inputs[0]); return q.outputs[0]
vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 8.6; vo.inputs["Randomness"].default_value = .72; vo.distance = "CHEBYCHEV"; L.new(geo.outputs["Position"], vo.inputs["Vector"]); hs = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], hs.inputs[0]); fld = mix(hs.outputs[0], lin4("#9a9689"), lin4("#bbb7aa")); fld = mix(rng_(at1("fine").outputs["Fac"], -.7, .7), mix(.45, fld, lin4("#6e6b5e")), fld); fld = mix(rng_(noise(14.0, 4, .7), .60, .74, 0, .75), fld, lin4("#4d574b")); fld = mix(rng_(noise(1.1, 3), .40, .66, 0, .35), fld, lin4("#7d7b70"))      # fields, with trees and bushes between them
cn = noise(9.0, 6, .70); can = mix(rng_(cn, .34, .68), lin4("#1d2723"), lin4("#5e6c5d")); can = mix(rng_(noise(.55, 4), .35, .70, 0, .55), can, lin4("#6c6f5c")); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.1; ad.inputs[2].default_value = -.55; L.new(noise(2.6, 7, .62), ad.inputs[0]); ad2 = N.new("ShaderNodeMath"); L.new(ad.outputs[0], ad2.inputs[0]); L.new(at1("forest").outputs["Fac"], ad2.inputs[1]); col = mix(rng_(ad2.outputs[0], .34, .60), fld, can); wt = at1("water").outputs["Fac"]; col = mix(wt, col, lin4("#2a4a5a")); L.new(col, B.inputs["Base Color"])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .05; L.new(cn, bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
def air4(m_, A0, A1, most=.965):      # the haze: everything far away takes the colour of the horizon
    N, L = m_.node_tree.nodes, m_.node_tree.links; o = N["Material Output"].inputs["Surface"]; sh = o.links[0].from_socket; em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*HZ, 1); em.inputs[1].default_value = E("SKY", "1.0"); cd = N.new("ShaderNodeCameraData"); fg = N.new("ShaderNodeMapRange"); fg.interpolation_type = "SMOOTHSTEP"; fg.inputs[1].default_value = A0; fg.inputs[2].default_value = A1; fg.inputs[4].default_value = most; L.new(cd.outputs["View Distance"], fg.inputs[0]); ms = N.new("ShaderNodeMixShader"); L.new(fg.outputs[0], ms.inputs[0]); L.new(sh, ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o)
A0, A1 = E("A0", "9"), E("A1", "62"); log("land", nx, ny)
# ---------------------------------------------------------------- the road and the roofs
z_ = elev(rx, ry) + UP; T = np.gradient(np.c_[rx, ry], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; wd = E("RW", ".013"); lf, rt_ = np.c_[rx - T[:, 1] * wd, ry + T[:, 0] * wd, z_], np.c_[rx + T[:, 1] * wd, ry - T[:, 0] * wd, z_]; n = len(rx); road = solid("ACV_m4_road", "#c9c3b4", .9, 0); K.mesh("ACV_m4_road", [tuple(map(float, p)) for p in np.vstack([lf, rt_])], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], road)
opn = lambda x, y: float(samp(fr_, x, y)) < .15 and float(samp(Z["water"], x, y)) < .2; HS = []
def village(cx, cy, r_, n_):
    t = 0
    while t < n_:
        x, y = cx + rs.gauss(0, r_), cy + rs.gauss(0, r_)
        if opn(x, y): HS.append((x, y, rs.uniform(.009, .019), rs.uniform(.007, .012), rs.uniform(0, 3.14), rs.uniform(.007, .013)))
        t += 1
village(RAM[0] + .15, RAM[1] + .25, .34, 420); village(*km(12.02, 77.41), .30, 160); village(*km(12.0884, 77.3008), .5, 420)
while len(HS) < 5200:
    x, y = rs.uniform(6, 60), rs.uniform(-40, 20)
    if opn(x, y) and math.hypot(x - RAM[0], y - RAM[1]) > 1.3: village(x, y, rs.uniform(.06, .16), rs.choice((4, 6, 9, 14, 22)))
VV, FF = [], []
for x, y, a, b, r_, h_ in HS:
    c_, s_ = math.cos(r_), math.sin(r_); z0 = float(elev(x, y)) - .004; k = len(VV); VV += [(x + u * a * c_ - v * b * s_, y + u * a * s_ + v * b * c_, z0 + zz) for zz in (0, h_ + .004) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; FF += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
roof = solid("ACV_m4_roof", "#e2dfd6", .8, 0); K.mesh("ACV_m4_roofs", VV, FF, roof); log("roofs", len(HS)); [air4(q, A0, A1) for q in (m, road, roof)]
# ---------------------------------------------------------------- the camera: straight down on Ramapura, then it lifts its head along the road
dv = np.array([MEE[0] - RAM[0], MEE[1] - RAM[1]]); D_ = np.linalg.norm(dv); dv /= D_; sd = np.array([-dv[1], dv[0]]); at = lambda s_, lat, z: (float(RAM[0] + dv[0] * s_ + sd[0] * lat), float(RAM[1] + dv[1] * s_ + sd[1] * lat), z); g0 = float(elev(*RAM)); log("ground", round(g0, 2), "end", round(float(elev(*MEE)), 2), "straight", round(D_, 1), "km")
KS = [(0, at(-2.3, .9, g0 + 9.6), at(.75, .2, g0)), (.30, at(-1.7, .8, g0 + 10.2), at(4.2, .2, g0)), (.66, at(-.2, .4, g0 + 11.0), at(11.6, 0, g0)), (1, at(1.2, -.3, g0 + 11.4), at(23.5, -.6, g0))]
cam = fly([(t, p, q, None) for t, p, q in KS], E("LENS", "27"), 16, r=.18, even=1); cam.data.dof.use_dof = False; cam.data.clip_start, cam.data.clip_end = .1, 600; face(cam); OUTB, STILL, SMP, FR = ARGS; bpy.context.scene.cycles.max_bounces = 3; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".55"), log)
