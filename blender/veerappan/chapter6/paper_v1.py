"""Gopinatham's street, October 2004 (PC, 27 Dec 2026): the Ending S04. "And in Gopinatham, his own village, they set off firecrackers." ... "For years, the police had kept coming there. Because of him."
The same village as V S12 and S14, now under a grey sky. The lane is covered in scraps of cracker paper. The wind takes 1 scrap along; the camera goes with it, low over the ground; it comes to rest, and we look down the empty street. Nobody.
The scraps are brown and grey, nothing is red.
  VILLAGE_BLEND=... FB1_RES=1920x1080 blender -b --factory-startup -y --python paper_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "360"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.open_mainfile(filepath=os.environ["VILLAGE_BLEND"])
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[paper]", *a, flush=True); sc = bpy.context.scene; random.seed(4); rs = random.Random(4)
for o in [o for o in bpy.data.objects if o.type in ("CAMERA", "LIGHT") or o.name in ("ACV_brass_pot", "ACV_water_pot", "ACV_tap_wetpatch")]: bpy.data.objects.remove(o, do_unlink=True)
sc.camera = None; sc.world.animation_data_clear(); LOW, TOP, SK = (.60, .62, .59), (.31, .37, .385), E("SKY", ".80"); Q.sky(TOP, LOW, SK, E("SOFT", ".95")); s = Q.sun(E("SUN", "1.35"), 50, 150, 36, (1.0, .96, .88)); s.visible_glossy = False
for m_ in bpy.data.materials:      # the gold air of the morning becomes grey
    if m_.use_nodes:
        for n in m_.node_tree.nodes:
            if n.type == "EMISSION": n.inputs[0].default_value = (*[v * E("MIST", ".90") for v in LOW], 1); n.inputs[1].default_value = SK
g1 = bpy.data.objects["ACV_village_ground"]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ge = g1.evaluated_get(dg)
def gz(x, y): ok, p, n, i = ge.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1))); return p.z if ok else 0.0
LX = lambda y: np.interp(y, [-60, -20, 5, 24, 41], [-1.5, -.5, .6, .2, 0]); Y0, Y1 = E("Y0", "-3.6"), E("Y1", "1.5")
# ---------------------------------------------------------------- the scraps: 9 little shapes (torn strips, curled bits, small tubes), thousands of them, thick in the middle of the lane
MS = [solid(f"ACV_scrap_{i}", c, .95) for i, c in enumerate(("#a39a86", "#7d705c", "#c4bdac", "#5d5447", "#8f8a7e"))]; GP = bpy.data.collections.new("ACV_scrap_protos"); C.col().children.link(GP)
def scrap(i, w, l, curl, mat):
    r = random.Random(i); n1, n2 = 9, 4; V, F_ = [], []
    for a in range(n1 + 1):
        u = a / n1 - .5; tw = r.uniform(-.0006, .0006)
        for b in range(n2 + 1): v = b / n2 - .5; e1, e2 = .10 * math.sin(7 * v + i) + .06 * math.sin(19 * v + 2 * i), .09 * math.sin(9 * u + i * 2) + .05 * math.sin(23 * u); V.append((l * (u * (1 + .0) + (e1 * .5 if a in (0, n1) else 0)), w * (v + (e2 if b in (0, n2) else 0)), curl * (4 * u * u * l - .10 * l) + .10 * curl * math.sin(5 * v + u * 3) * w + tw))
    F_ = [(a * (n2 + 1) + b, a * (n2 + 1) + b + 1, (a + 1) * (n2 + 1) + b + 1, (a + 1) * (n2 + 1) + b) for a in range(n1) for b in range(n2)]; o = K.mesh(f"ACV_scrap_p{i}", V, F_, mat); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .0005; return o
PR = [scrap(i, w, l, c, MS[k]) for i, (w, l, c, k) in enumerate(((.012, .034, .30, 0), (.018, .022, .20, 1), (.009, .046, .42, 2), (.022, .030, .16, 0), (.014, .018, .35, 3), (.010, .028, .50, 4), (.020, .040, .22, 2)))]
for i, k in ((7, 1), (8, 3)): t = K.lathe(f"ACV_scrap_p{i}", [(.0035, 0), (.0036, .016), (.0045, .022), (.0060, .025), (.0055, .0252), (.0038, .0215), (.0030, .016), (.0030, 0)], MS[k], 10); t.data.transform(Matrix.Rotation(math.radians(90), 4, "Y")); PR.append(t)
for o in PR: C.col().objects.unlink(o) if o.name in C.col().objects else None; GP.objects.link(o)
bpy.context.view_layer.layer_collection.children[GP.name].exclude = True; rn = np.random.default_rng(12); n = int(E("N", "120000")); Yc = Y0 + (40 - Y0) * rn.random(n) ** 1.35 - 1.0; Xc = LX(Yc) + rn.normal(0, 1, n) * (1.15 + .5 * np.sin(Yc * .8)) + .5 * np.sin(Yc * 1.7); hp = Q.fbm(Xc, Yc, .9, 3, 4); ok = rn.random(n) < np.clip(.20 + 1.5 * hp, .04, 1); Xc, Yc = Xc[ok], Yc[ok]; ok = np.abs(Xc - LX(Yc)) < 3.8; Xc, Yc = Xc[ok], Yc[ok]
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromObject(g1, dg); mi_ = g1.matrix_world.inverted(); zz = np.array([(lambda h: h[0].z if h[0] else 0.0)(bv.ray_cast(Vector((a, b, 5)), Vector((0, 0, -1)))) for a, b in zip(Xc, Yc)], np.float32); C.scatter("ACV_scraps", GP, Xc.astype(np.float32), Yc.astype(np.float32), rn.integers(0, 9, len(Xc)).astype(np.int32), rn.uniform(.75, 1.55, len(Xc)).astype(np.float32), rn.uniform(0, 6.283, len(Xc)).astype(np.float32), z=zz + .004); log("scraps", len(Xc))
# ---------------------------------------------------------------- the 1 scrap: it hops along the lane in the wind, turning over; then it lies still. A few others stir
def tumble(name, me, x0, y0, x1, y1, f0, f1, hops, hmax, sc_, seed):
    r = random.Random(seed); o = bpy.data.objects.new(name, me); C.col().objects.link(o); o.scale = (sc_,) * 3; W = sorted([0, 1] + [min(.985, max(.02, (k + r.uniform(-.25, .25)) / hops)) for k in range(1, hops)]); hh = [hmax * r.uniform(.35, 1.0) * (1 if k < hops - 1 else .3) for k in range(len(W) - 1)]; sp = [r.choice((1, 1, 2, .5)) for _ in hh]; rot = 0.0; R0 = r.uniform(0, 6.28); st = r.uniform(0, 6.28)
    for f in range(1, FRAMES + 1):
        t = min(1, max(0, (f - f0) / (f1 - f0))); u = t - (E("GUST", ".05") if name.endswith("hero") else .13) * math.sin(2 * math.pi * t) * .6; k = max(i for i, w in enumerate(W[:-1]) if u >= w); q = (u - W[k]) / (W[k + 1] - W[k]); x, y = x0 + (x1 - x0) * u + .10 * math.sin(5 * u + st) * u * (1 - u) * 4, y0 + (y1 - y0) * u; z = gz(x, y) + .008 + hh[k] * 4 * q * (1 - q); a = 2 * math.pi * (sum(sp[:k]) + sp[k] * float(SS(q))); o.location = (x, y, z); o.keyframe_insert("location", frame=f); o.rotation_euler = (a, .35 * math.sin(a * .5) * math.sin(math.pi * q), R0 + 1.4 * u); o.keyframe_insert("rotation_euler", frame=f)
    return o
YF = Y1 + 1.7; wh = solid("ACV_leaf_scrap_white", "#e2dccb", .9); hm = PR[2].data.copy(); hm.materials.clear(); hm.materials.append(wh); hero = tumble("ACV_leaf_scrap_hero", hm, float(LX(Y0 + 1.15)) + .10, Y0 + 1.15, float(LX(YF)) + .16, YF, 18, 274, 8, .17, 3.0, 3)
for i in range(16): y = rs.uniform(Y0 + 1, Y1 + 9); x = float(LX(y)) + rs.gauss(0, 1.1); f0 = int(30 + 250 * (y - Y0) / 22 + rs.uniform(-40, 40)); d = rs.uniform(1.0, 3.2); tumble(f"ACV_leaf_scrap{i}", PR[rs.randrange(7)].data, x, y, x + rs.uniform(-.3, .3), y + d, f0, f0 + int(d * 26), max(2, int(d * 2.2)), .06, rs.uniform(.9, 1.5), 40 + i)
# ---------------------------------------------------------------- the camera goes with it, then it stands up a little and looks down the street
HP = {}
for f in range(1, FRAMES + 1): sc.frame_set(f); HP[f] = hero.location.copy()
sm = lambda f, w=26: sum((HP[min(FRAMES, max(1, g))] for g in range(f - w, f + w + 1)), Vector()) / (2 * w + 1); KS = []
for j in range(13):
    f = 1 + round((FRAMES - 1) * j / 12); h = sm(f); up = float(SS((f - 225) / 125)); cy = max(Y0 - .15, h.y - 1.15) - .50 * up; cx = float(LX(cy)) - .02; zg = gz(cx, cy); KS.append(((f - 1) / (FRAMES - 1), (cx, cy, zg + E("CAMH", ".28") + .30 * float(SS((f - 1) / 130)) * .5 + .92 * up), tuple(Vector((h.x * .5 + cx * .5, h.y + 1.6 + 9 * up, zg + .10 + 1.05 * up)))))
def look(f): u = (f - 1) / (FRAMES - 1); return u
F0 = [(k[0], k[1], k[2], tuple(sm(1 + round((FRAMES - 1) * k[0]), 6)) if k[0] < .74 else (0, KS[-1][1][1] + (7.5 if k[0] > .9 else 3.4), .6)) for k in KS]; cam = fly(F0, E("LENS", "30"), E("FST", "3.2"), r=.05)
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; OUTB, STILL, SMP, FR = ARGS; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".74"), log)
