"""Empty bullet shells (PC, 2 Jan 2027).
  VIEW=ROAD    XII, 57:00 to 57:12 and 57:59: on the wet road at night, a red light behind them. User: "Instead of these markers on paper, lets show bullet shell casings on road with dark tone, red light in the background"
  VIEW=LEAVES  IX, 47:56: "A few hundred metres away, there are 27 empty bullet shells." By day among dry leaves, exactly 27
Brass, 39 mm long, open at the end: fired. No blood, no body, no number tags.
  VIEW=ROAD FB1_RES=960x540 blender -b --factory-startup -y --python shells_v1.py -- <out.blend> <still.png> <samples> 1"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); VIEW = os.environ.get("VIEW", "ROAD"); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [os.path.join(VEER, k) for k in ("chapter6", "chapter3", "chapter2", "flashback")]
from wood6 import *
import numpy as np
from mathutils import Vector, Matrix
ARGS = K.args(); log = lambda *a: print("[shells]", *a, flush=True); random.seed(27); C.reset(); M = P.materials(); rs = random.Random(int(os.environ.get("SEED", "27"))); E = lambda k, d: float(os.environ.get(k, d))
# ---------------------------------------------------------------- 1 shell, as a turned piece of brass
def brass(n, base, rough):
    m = solid(n, base, rough, 1.0); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .35, .72, rough * .7, rough * 1.9; L.new(nz.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Roughness"]); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"; s.inputs[1].default_value, s.inputs[2].default_value = .026, .0385; L.new(sp.outputs[2], s.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*lin(base), 1); mx.inputs[7].default_value = (*lin("#3a2c1c"), 1); L.new(s.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], b.inputs["Base Color"]); return m      # soot at the mouth
BR = [brass("ACV_sh_brass0", "#b98d4c", .24), brass("ACV_sh_brass1", "#a77c40", .32), brass("ACV_sh_brass2", "#c39a5a", .20)]; prof = [(0, .0006), (.0021, .0006), (.0022, .0), (.0026, .0), (.0053, .0), (.00567, .0005), (.00567, .0013), (.0049, .0017), (.0049, .0025), (.00562, .0032), (.0054, .0300), (.0053, .0306), (.0044, .0332), (.0043, .0340), (.0043, .0387), (.00385, .0387), (.00385, .0340), (.0047, .0300), (.0050, .0050), (0, .0045)]; protos = []
for i, m in enumerate(BR): o = K.lathe(f"ACV_sh_proto{i}", prof, m, 40); o.location = (0, -50, 0); protos.append(o.data)
def shell(i, x, y, z, yaw, n=(0, 0, 1), sink=0.0, roll=0.0): o = bpy.data.objects.new(f"ACV_shell_{i}", protos[i % 3]); C.col().objects.link(o); n = Vector(n).normalized(); d = Vector((math.cos(yaw), math.sin(yaw), 0)); d = (d - n * d.dot(n)).normalized(); s = n.cross(d); R = Matrix((s, n, d)).transposed().to_4x4(); o.matrix_world = Matrix.Translation(Vector((x, y, z)) + n * (.0055 - sink)) @ R @ Matrix.Rotation(roll, 4, "Z"); return o
if VIEW == "ROAD":
    road = Q.photo_grey("ACV_sh_tar", "asphalt_02", "#0d1011", "#2b2f2f", (.42, .80), .9, nstr=1.1); Q.wet(road, .9, .46, .60, .05, .5); n = 260; xs = np.linspace(-1.6, 1.6, n); ys = np.linspace(-.9, 2.3, n); XX, YY = np.meshgrid(xs, ys, indexing="ij"); ZZ = .0030 * Q.fbm(XX, YY, .35, 4, 3); me = bpy.data.meshes.new("ACV_sh_near"); me.from_pydata(np.stack([XX, YY, ZZ], -1).reshape(-1, 3).tolist(), [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(road); g = bpy.data.objects.new("ACV_sh_near", me); C.col().objects.link(g); C.plane("ACV_sh_road", -30, 30, -2, 90, -.0045, road, 1, 1)
    gzz = lambda x, y: float(ZZ[int(np.clip((x + 1.6) / 3.2 * (n - 1), 0, n - 1)), int(np.clip((y + .9) / 3.2 * (n - 1), 0, n - 1))]); put_ = []; k = 0
    for _ in range(4000):      # thick in the middle distance, 3 or 4 near the lens, none on top of another
        u = rs.random(); y = -.20 + 1.75 * u ** .85; x = rs.gauss(.05 + .10 * y, .20 + .26 * max(0, y)); 
        if abs(x) > 1.2 or any(math.hypot(x - a, y - b) < .030 for a, b in put_): continue
        if y < .0 and sum(b < .0 for a, b in put_) > 5: continue
        put_.append((x, y)); shell(k, x, y, gzz(x, y), rs.uniform(0, 6.28), roll=rs.uniform(0, 6.28)); k += 1
        if k >= int(E("N", "74")): break
    log("shells", k)
    Q.sky((.035, .060, .062), (.060, .095, .092), E("SKY", ".55"), .8); K.lamp("ACV_sh_key", "AREA", (-1.5, -.5, 1.9), E("KEY", "13"), (.80, .95, .93), (.1, .35, 0), size=.9).visible_camera = False
    l = K.lamp("ACV_sh_red", "AREA", (.9, 5.2, 1.15), E("RED", "11"), (1.0, .055, .025), (.0, .1, .0), size=1.1); l.visible_camera = False; l2 = K.lamp("ACV_sh_red2", "AREA", (-1.7, 7.5, 1.0), E("RED2", "6"), (1.0, .05, .022), (.0, .2, .0), size=.6); l2.visible_camera = False
    if E("SOFTRED", "1"):      # 2 Jan: the lamp's mirror image in the puddle was a hard red square: only a soft round glow is mirrored now
        l.visible_glossy = l2.visible_glossy = False
        for i, (p_, r_, k_) in enumerate((((.9, 5.2, 1.15), 1.25, 2.3), ((-1.7, 7.5, 1.0), 1.1, 1.3))):
            m = bpy.data.materials.new(f"ACV_lit_redglow{i}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o_ = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); tr = N.new("ShaderNodeBsdfTransparent"); e_ = N.new("ShaderNodeEmission"); e_.inputs[0].default_value = (1.0, .050, .022, 1); tc = N.new("ShaderNodeTexCoord"); le = N.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; L.new(tc.outputs["Object"], le.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(le.outputs["Value"], mr.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; L.new(mr.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.label = "k"; mu.inputs[1].default_value = k_ * E("GLOWK", "1"); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], e_.inputs[1]); L.new(tr.outputs[0], ad.inputs[0]); L.new(e_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o_.inputs[0])
            bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON", location=p_, rotation=(math.radians(90), 0, 0)); q = bpy.context.object; q.name = f"ACV_lit_redglow{i}"; q.scale = (r_,) * 3; q.data.materials.append(m); q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_volume_scatter = False
    em = lambda n, c, s: glow(n, c, s)[0] if isinstance(glow(n, c, s), tuple) else glow(n, c, s)
    for i, (x, y, z, r_, s_) in enumerate(((1.05, 8.2, .92, .085, 5.0), (1.95, 8.2, .92, .085, 5.0), (-1.6, 13.0, .9, .10, 2.2), (3.6, 16, 2.4, .16, 1.0))):      # out of focus: the lights that are still on
        m = bpy.data.materials.new(f"ACV_lit_red{i}"); m.use_nodes = True; m.node_tree.nodes.clear(); o_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"); e_ = m.node_tree.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value = (1.0, .045, .020, 1); e_.inputs[1].default_value = s_ * E("BOK", ".42"); m.node_tree.links.new(e_.outputs[0], o_.inputs[0]); Y.ell(f"ACV_lit_bokeh{i}", (x, y, z), (r_, .02, r_), m, 24, 12)
    K.haze((0, 6, 1.6), (16, 16, 3.4), E("HAZE", ".014"), .6); c0, l0, lens, fst, foc = (-.02, -.58, .150), (.045, .42, .020), 42, 3.2, (.05, .16, .0); subj = ["ACV_sh_brass"]; keep = ["ACV_sh_red", "ACV_lit"]
else:
    soil = leaf_floor("ACV_sh_soil", "#2f2d25", "#77705c"); n = 320; xs = np.linspace(-2.2, 2.2, n); ys = np.linspace(-1.3, 3.1, n); XX, YY = np.meshgrid(xs, ys, indexing="ij"); ZZ = .022 * Q.fbm(XX, YY, .9, 4, 3) + .006 * Q.fbm(XX, YY, .16, 3, 8); me = bpy.data.meshes.new("ACV_sh_near"); me.from_pydata(np.stack([XX, YY, ZZ], -1).reshape(-1, 3).tolist(), [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(soil); g = bpy.data.objects.new("ACV_sh_near", me); C.col().objects.link(g); gi = lambda x, y: (int(np.clip((x + 2.2) / 4.4 * (n - 1), 1, n - 2)), int(np.clip((y + 1.3) / 4.4 * (n - 1), 1, n - 2)))
    def gzz(x, y): a, b = gi(x, y); return float(ZZ[a, b])
    def nrm(x, y): a, b = gi(x, y); h = 4.4 / (n - 1); return Vector((-(ZZ[a + 1, b] - ZZ[a - 1, b]) / (2 * h), -(ZZ[a, b + 1] - ZZ[a, b - 1]) / (2 * h), 1)).normalized()
    put_ = []
    while len(put_) < 27:
        x, y = rs.gauss(.02, .21), .30 + rs.gauss(0, .24)
        if y < -.12 or y > .95 or abs(x) > .52 or any(math.hypot(x - a, y - b) < .052 for a, b in put_): continue
        put_.append((x, y))
    for k, (x, y) in enumerate(put_): shell(k, x, y, gzz(x, y) + .004, rs.uniform(0, 6.28), nrm(x, y), 0.0, rs.uniform(0, 6.28))
    log("shells", len(put_)); assert len(put_) == 27
    # dry leaves: bent little blades that lie on the ground, never on a shell
    LC = [Y.leaf_mat(f"ACV_sh_leaf{i}", a, b) for i, (a, b) in enumerate((("#6b5537", "#8a7351"), ("#54452f", "#786446"), ("#7d6a46", "#9a8660"), ("#4a4431", "#6c6449")))]; V_, F_, mi = [], [], []
    for k in range(int(E("LEAVES", "1500"))):
        x, y = rs.uniform(-1.9, 1.9), -1.1 + 4.0 * rs.random() ** 1.2; l_ = rs.uniform(.035, .075)
        if any(math.hypot(x - a, y - b) < l_ * .5 + .020 for a, b in put_): continue
        w_ = l_ * rs.uniform(.30, .46); a = rs.uniform(0, 6.28); up = nrm(x, y); d = Vector((math.cos(a), math.sin(a), 0)); d = (d - up * d.dot(up)).normalized(); s_ = up.cross(d); cu, cv = rs.uniform(-.25, .5), rs.uniform(.1, .7); b0 = len(V_); z = gzz(x, y) + .003 + rs.uniform(0, .004)
        for i in range(8):
            t = i / 7; wd = math.sin(math.pi * min(1, t * .94 + .03)) ** .8 * w_ * .5
            for q in (-1, 0, 1): p = Vector((x, y, z)) + d * (t - .5) * l_ + s_ * q * wd + up * (cu * l_ * (t - .5) ** 2 * 1.6 + cv * wd * abs(q) * .8); V_.append(tuple(p))
        F_ += [(b0 + i * 3 + j, b0 + i * 3 + j + 1, b0 + i * 3 + j + 4, b0 + i * 3 + j + 3) for i in range(7) for j in range(2)]; mi += [k % 4] * 14
    me = bpy.data.meshes.new("ACV_sh_leaves"); me.from_pydata(V_, [], F_); [me.materials.append(m) for m in LC]; me.polygons.foreach_set("material_index", mi); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("ACV_sh_leaves", me); C.col().objects.link(o); tw = solid("ACV_sh_twig", "#4b4335", .9)
    Q.tubes("ACV_sh_twigs", [([(x + math.cos(a) * l_ * (t - .5) + .006 * math.sin(7 * t + a), y + math.sin(a) * l_ * (t - .5), gzz(x + math.cos(a) * l_ * (t - .5), y + math.sin(a) * l_ * (t - .5)) + .006) for t in np.linspace(0, 1, 9)], rs.uniform(.0018, .004), .0012, 6) for x, y, a, l_ in [(rs.uniform(-1.2, 1.2), rs.uniform(-.5, 1.9), rs.uniform(0, 6.28), rs.uniform(.12, .42)) for _ in range(46)] if all(math.hypot(x - a_, y - b_) > .10 for a_, b_ in put_)], tw)
    Q.sky((.30, .36, .34), (.42, .46, .42), E("SKY", ".75"), .8); Q.sun(E("SUN", "3.4"), 33, E("AZ", "-48"), 1.2, (1.0, .88, .68)); gobo("ACV_sh_gobo", (-2.6, 3.4, 3.4), 1.5, 900, 1.0) if False else None; c0, l0, lens, fst, foc = (.06, -.66, .50), (.02, .34, .0), 36, 4.0, (.02, .28, .0); subj = ["ACV_sh_brass"]; keep = ["ACV_sun"]
if os.environ.get("CAMP"): q = [float(v) for v in os.environ["CAMP"].split()]; c0, l0, lens = q[:3], q[3:6], q[6]
KEYS = [(0, tuple(c0), tuple(l0), foc)]
if E("MOVE", "0"):
    KEYS = [(0, (-.24, -.60, .112), (.00, .42, .020), (.00, .02, .0)), (1, (.17, -.57, .156), (.07, .42, .020), (.06, .30, .0))] if VIEW == "ROAD" else [(0, (-.17, -.60, .40), (-.02, .31, .0), (.0, .06, .0)), (1, (.24, -.66, .54), (.03, .35, .0), (.03, .42, .0))]
    if VIEW == "ROAD":      # slowly brighter and darker, 1 breath in 2.9 seconds: a warning lamp out of the picture (far below 3 flashes a second)
        br = lambda f, p=0.0: .80 + .26 * math.sin(2 * math.pi * (f / 24 / 2.9 + p)); n_ = int(os.environ["FB1_FRAMES"]); em_ = [(q.inputs[1], q.inputs[1].default_value, p) for k_, p in ((0, 0), (1, 0), (2, .35), (3, .6)) for q in bpy.data.materials[f"ACV_lit_red{k_}"].node_tree.nodes if q.type == "EMISSION"] + [(q.inputs[1], q.inputs[1].default_value, p) for k_, p in ((0, 0), (1, .35)) for q in bpy.data.materials[f"ACV_lit_redglow{k_}"].node_tree.nodes if q.label == "k"]; e0 = [(l.data, l.data.energy, 0.0), (l2.data, l2.data.energy, .35)]
        for f in range(1, n_ + 1):
            for d_, v_, p in e0: d_.energy = v_ * br(f, p); d_.keyframe_insert("energy", frame=f)
            for s_, v_, p in em_: s_.default_value = v_ * br(f, p); s_.keyframe_insert("default_value", frame=f)
fly(KEYS, lens, E("FST", str(fst)), r=.16); bpy.context.scene.camera.data.clip_start = .01
wrap(subj, [], keep, E("EXP", ".7" if VIEW == "ROAD" else ".35"), ARGS, log, sat=.18 if VIEW == "ROAD" else .32, ssat=E("SSAT", ".75"), sup=.95)
