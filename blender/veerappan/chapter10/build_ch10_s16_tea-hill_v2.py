"""CH10 S16, S17, S21: a small guest house on a tea hill near Kotagiri, evening mist (Mac, 27 Dec 2026). Our own house, not a copy of a real one, no pin; another house than 1986's: higher up, a roof with 4 slopes, a chimney, tea rows in front. Nobody in the picture.
  S16 the camera comes up over the tea rows like over waves, and the house appears behind the last one | S17 stands still: smoke from the kitchen, a stack of firewood (2 typed labels come in the edit) | S21 the same frame: the lamp on the verandah goes out (frame 150)
  SHOT=S16 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch10_s16_tea-hill_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S16"); os.environ.setdefault("FB1_FRAMES", {"S16": "432", "S17": "408", "S21": "312"}[SHOT]); sys.path[:0] = [os.path.join(VEER, "chapter9"), os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV, house9 as HS
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[tea-hill]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(4); random.seed(4); C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the hill: it rises to a small terrace at 0,0 where the house stands; tea in rows along the slope; behind it the ground falls away
RP = 1.45      # from row to row
def base(X, Y_): s = np.clip(-Y_ - 5.2, 0, None); f = -(.20 * s + .0035 * s ** 2) * (1 + .12 * np.sin(X * .05)); f = np.maximum(f, -26); b = -SS((Y_ - 8.5) / 40) * 22; r = 1.1 * Q.fbm(X, Y_, 34, 2, 3) * SS((np.maximum(np.abs(X) - 7, np.abs(Y_) - 6)) / 14); return f + b + r - .0022 * np.clip(np.abs(X) - 8, 0, None) ** 2
def ridge_far(X, Y_): d = np.hypot(X, Y_); return SS((d - 190) / 260) * (95 * Q.fbm(X, Y_, 260, 4, 12) + 34)
yard = lambda X, Y_: np.maximum(np.abs(X) - 6.4, np.abs(Y_ + .6) - 5.4)
warp = lambda X, Y_: Y_ + 1.7 * np.sin(X * .085 + 1.0) + .55 * np.sin(X * .23)
PATHX = lambda Y_: .9 + 1.1 * np.sin(Y_ * .12)      # 1 footpath goes up through the rows
def tea(X, Y_):      # the height of the clipped bushes, 0 on the way between
    u = np.abs((warp(X, Y_) / RP) % 1 - .5) * 2; row = np.floor(warp(X, Y_) / RP); prof = 1 - SS((u - .52) / .24); gap = SS((np.abs(X - PATHX(Y_) - 6.0) - .55) / .25); lump = 1 + .13 * Q.fbm(X, Y_, 1.3, 3, 8) + .05 * np.sin(row * 2.4); return .74 * prof * gap * lump * SS((yard(X, Y_) - .8) / .5) * (Y_ < 26)
H = lambda X, Y_: base(X, Y_) + .03 * Q.fbm(X, Y_, 1.2, 3, 5)
earth = photo_grey("ACV_th_earth", "gravelly_sand", "#4d463a", "#857a66", (.88, .98), .32, nstr=.8); land, FL = C.terrain("ACV_th_land", -420, 420, -160, 620, (560, 560), lambda X, Y_: H(X, Y_) + ridge_far(X, Y_) - .06, earth); near, FN = C.terrain("ACV_th_near", -30, 30, -52, 14, (560, 620), H, earth); gz = lambda x, y: float(C.ground_z(FN if abs(x) < 29.9 and -51.9 < y < 13.9 else FL, np.array([x]), np.array([y]))[0])
tm = FB.flat("ACV_th_tea", FB.srgb("#4d5a45"), rough=.55); N, L = tm.node_tree.nodes, tm.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); g = N.new("ShaderNodeNewGeometry"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 58; L.new(g.outputs["Position"], v.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .6; mr.inputs[3].default_value = .62; mr.inputs[4].default_value = .26; L.new(v.outputs["Distance"], mr.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[0].default_value = 1; q.inputs[6].default_value = (*lin("#4b5a41"), 1); L.new(mr.outputs[0], q.inputs[7]); L.new(q.outputs[2], B.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .014; bp.invert = True; L.new(v.outputs["Distance"], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
# the bushes: 1 clipped skin over the ground, cut away between the rows
def skin(nm, x0, x1, y0, y1, nx, ny):
    xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); X, Y_ = np.meshgrid(xs, ys); t = tea(X, Y_); Z_ = H(X, Y_) + t - .10 + .035 * Q.fbm(X, Y_, .16, 2, 3) * (t > .2); V = np.stack([X, Y_, Z_], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nx), np.arange(ny)); a = (j * (nx + 1) + i).ravel(); keep = t.ravel(); F = np.stack([a, a + 1, a + nx + 2, a + nx + 1], 1); F = F[np.max(keep[F], axis=1) > .02]; use = np.zeros(len(V), bool); use[F.ravel()] = True; new = np.cumsum(use) - 1; return K.mesh(nm, V[use].tolist(), new[F].tolist(), tm)
skin("ACV_th_teanear", -15, 15, -46, 9, 460, 1150); [skin("ACV_th_teaside", a, b, -62, 24, 300, 900) for a, b in ((-58, -15), (15, 58))]; skin("ACV_th_teafront", -15, 15, -62, -46, 200, 300); log("tea")
# a sprinkling of real leaves on the near bushes: they stand up at the edge against the light
lm = FB.flat("ACV_th_leafmat", FB.srgb("#73875f"), rough=.45)
def sprig(i):
    r = random.Random(20 + i); V, F = [], []
    for k in range(7):
        an = r.uniform(0, 6.28); el = r.uniform(.35, 1.25); o = Vector((math.cos(an) * math.cos(el), math.sin(an) * math.cos(el), math.sin(el))); s = o.cross(Vector((0, 0, 1))).normalized(); l = r.uniform(.045, .075); w = l * .24; c = Vector((r.uniform(-.02, .02), r.uniform(-.02, .02), r.uniform(-.01, .02))); n = len(V); up = s.cross(o); V += [tuple(c), tuple(c + o * l * .45 + s * w + up * .004), tuple(c + o * l), tuple(c + o * l * .45 - s * w + up * .004)]; F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    return K.mesh(f"ACV_th_sprig_{i}", V, F, lm, smooth=False)
SP = Y.protos("ACV_th_sprigs", [sprig(i) for i in range(6)]); nr = np.random.default_rng(3); n = int(E("SPR", "900000")); x = nr.uniform(-15, 15, n); y = -34 + 41 * nr.random(n); t = tea(x, y); ok = t > .20; x, y, t = x[ok], y[ok], t[ok]; Q.put("ACV_th_tips", SP, np.stack([x, y, H(x, y) + t - .105, nr.integers(0, 6, len(x)), nr.uniform(.7, 1.45, len(x))], 1), 5); log("tips", len(x))
# ---------------------------------------------------------------- the house
HO = HS.house("ACV_th", Matrix.Translation((-.6, 0, 0)), L=8.2, D=4.6, ph=.45, hw=2.75, pit=.80, vd=1.9, door=(0, 1.0, 2.0), wins=((-2.5, .95, 1.1, .85), (2.5, .95, 1.1, .85)), posts=[-3.98, -1.35, 1.35, 3.98], steps=2, seed=5, over=.6, hip=True, rail=True, chim=(3.1, 3.4, 1.7)); W = HO["W"]; [setattr(o, "hide_render", True) for o in HO["open"]]; log("house")
wd = Y.grain_wood("ACV_th_log", "#3a3027", "#7d6c55", "x", rough=(.7, .92), fine=30, long_=1.5); cut = solid("ACV_th_cut", "#a08e70", .85); r_ = random.Random(5); WXc, WYc = 5.55, -1.0      # firewood beside the house, split logs with pale ends
for row in range(6):
    for i in range(9 - (row % 2)):
        cx = WXc + (i - 4) * .155 + (row % 2) * .078; cz = gz(cx, WYc) + .085 + row * .125; rr = r_.uniform(.058, .075); y0 = WYc - .42 + r_.uniform(-.04, .04); C.cyl("ACV_th_wood", (cx, y0, cz), (cx, y0 + .84, cz), rr, wd, 9); C.cyl("ACV_th_woodend", (cx, y0 - .002, cz), (cx, y0 + .001, cz), rr * .93, cut, 9)
for s in (-1, 1): C.cyl("ACV_th_stake", (WXc + s * .78, WYc, gz(WXc, WYc) - .1), (WXc + s * .80, WYc, gz(WXc, WYc) + 1.05), .032, wd, 9)
LXl, LYl, LZl = W(-.92, -1.32, .45 + 1.52); FB.lantern((LXl, LYl, LZl), hang=.42); P.point_flame(30); Lg = bpy.data.lights["ACV_lantern_light"]; Lg.energy = E("LANT", "70"); Lg.shadow_soft_size = .03; bpy.data.objects["ACV_lantern_light"].visible_glossy = False
# ---------------------------------------------------------------- trees: tall silver oaks stand alone in the tea, a wood behind
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_wood_near", LF, [(-10.5, 5.5, 1, 12), (9.6, 9.5, 0, 11), (-15, -11, 3, 11.5), (15.5, -5.5, 3, 12)], gz, .15, .06, seed=9); q_ = random.Random(6); far = []
while len(far) < 190:
    x, y = q_.uniform(-190, 190), q_.uniform(16, 230)
    if abs(x) < 14 and y < 24: continue
    k = q_.choice((0, 1, 2, 3)); far.append((x, y, float(C.ground_z(FL, np.array([x]), np.array([y]))[0]) - .3, k, q_.uniform(9, 14)))
Q.put("ACV_wood_far", TP, far, 5).visible_shadow = False
# ---------------------------------------------------------------- smoke from the kitchen: 1 soft card that turns to nobody, its noise climbs
def smoke():
    x, y, z = HO["chim"]; x, y, z = W(x, y, z); w, h = 3.4, 6.4; m = bpy.data.materials.new("ACV_smoke"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (*[v * 1.25 for v in LOW], 1); em_.inputs[1].default_value = SK; uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
    def mth(op, a, b=None, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None: L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v)
        return q.outputs[0]
    def mrg(v, a, b, c=0.0, d=1.0): r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; L.new(v, r.inputs[0]); [setattr(r.inputs[i + 1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return r.outputs[0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (w * .75, h * .42, 1); L.new(uv.outputs[0], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 5; no.inputs["Distortion"].default_value = .5; L.new(mp.outputs[0], no.inputs["Vector"])
    for f in (1, FRAMES): mp.inputs["Location"].default_value = (0, -.155 * (f - 1) / 24, 0); mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=f)
    for fc in m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
    v = sp.outputs[1]; lean = mth("MULTIPLY", mth("POWER", v, 1.4), .34); sway = mth("MULTIPLY", mth("MULTIPLY", mth("SUBTRACT", no.outputs[0], .5), v), .5); c = mth("ADD", mth("ADD", .30, lean), sway); wd_ = mth("ADD", .045, mth("MULTIPLY", v, .24)); d = mth("DIVIDE", mth("ABSOLUTE", mth("SUBTRACT", sp.outputs[0], c)), wd_); a = mth("MULTIPLY", mrg(d, 0, 1, 1, 0), mth("MULTIPLY", mrg(v, 0, .04), mrg(v, .25, .98, 1, 0))); a = mth("MULTIPLY", mth("MULTIPLY", a, mrg(no.outputs[0], .30, .68, .25, 1)), E("SMOKE", ".62")); L.new(a, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
    x0 = x - .30 * w; o = K.mesh("ACV_smoke", [(x0, y, z - .1), (x0 + w, y, z - .1), (x0 + w, y, z + h), (x0, y, z + h)], [(0, 1, 2, 3)], m); q = o.data.uv_layers.new(name="UVMap"); [setattr(q.data[i], "uv", c_) for i, c_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
RC.recolour(subjects=["ACV_th_tile"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.30, sat=.15, keep=["ACV_sun", "ACV_lantern", "ACV_th_tea", "ACV_th_leafmat"]); P.grey_leaves(.25, .9); Q.green(.45)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith("ACV_th"): q.inputs["Coat Weight"].default_value = 0
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; LOW, TOP, SK = (.155, .205, .205), (.050, .078, .084), E("SKY", "1.0"); Q.sky(TOP, LOW, SK, .5); s_ = Q.sun(E("SUN", "2.3"), 26, E("AZ", "-112"), 14, (.80, .92, .94)); s_.data.color = (.80, .92, .94); s_.visible_glossy = False
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_star", "ACV_th_black"))], 14, E("AIR", "105"), .96, tuple(v * .97 for v in LOW), SK); smoke()
# the evening mist: 3 soft banks that drift behind the house and between the rows far down
def mist(name, y, z0, z1, w, al, sp, seed):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (*[v * 1.18 for v in LOW], 1); em_.inputs[1].default_value = SK; uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp_ = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp_.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (w / 20, (z1 - z0) / 7, 1); L.new(uv.outputs[0], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 4; L.new(mp.outputs[0], no.inputs["Vector"])
    for f, a in ((1, 0), (FRAMES, 1)): mp.inputs["Location"].default_value = (seed + sp * a * FRAMES / 24, seed, 0); mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    for fc in m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
    r1 = N.new("ShaderNodeMapRange"); r1.interpolation_type = "SMOOTHSTEP"; r1.inputs[1].default_value = .30; r1.inputs[2].default_value = .70; L.new(no.outputs[0], r1.inputs[0]); rz = N.new("ShaderNodeValToRGB"); e = rz.color_ramp; e.interpolation = "EASE"; e.elements[0].color = (0, 0, 0, 1); e.elements[1].color = (0, 0, 0, 1); k = e.elements.new(.35); k.color = (1, 1, 1, 1); L.new(sp_.outputs[1], rz.inputs[0]); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(r1.outputs[0], a.inputs[0]); L.new(rz.outputs[0], a.inputs[1]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = al; L.new(a.outputs[0], b.inputs[0]); L.new(b.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
    o = K.mesh(name, [(-w / 2, y, z0), (w / 2, y, z0), (w / 2, y, z1), (-w / 2, y, z1)], [(0, 1, 2, 3)], m); q = o.data.uv_layers.new(name="UVMap"); [setattr(q.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
for i, (y, z0, z1, w, al, sp) in enumerate(((11.5, -5, 7, 90, .75, .022), (22, -9, 12, 130, .8, -.016), (46, -20, 18, 200, .85, .012))): mist(f"ACV_mistbank_{i}", y, z0, z1, w, al, sp, i * 3.1)
if SHOT == "S21":      # the lamp burns down and is out; what is left is the evening
    G0 = int(E("OUT", "150")); K_ = [(1, 1), (G0 - 5, 1), (G0 - 2, .55), (G0, .8), (G0 + 4, .22), (G0 + 7, .34), (G0 + 13, 0)]
    _fl = bpy.data.objects["ACV_lantern_flame"]
    for f_, h_ in ((1, False), (G0 + 10, True)): _fl.hide_render = h_; _fl.keyframe_insert("hide_render", frame=f_)      # no white dot left behind
    for f, v in K_: Lg.energy = E("LANT", "70") * v; Lg.keyframe_insert("energy", frame=f)
    for m in bpy.data.materials:
        if m.name.startswith("ACV_lantern") and m.node_tree:
            for q in m.node_tree.nodes:
                s = q.inputs.get("Emission Strength") if q.type == "BSDF_PRINCIPLED" else (q.inputs[1] if q.type == "EMISSION" else None)
                if s and not s.links and s.default_value > 0: e0 = s.default_value; [(setattr(s, "default_value", e0 * v), s.keyframe_insert("default_value", frame=f)) for f, v in K_]
FO = (LXl, LYl, LZl); top = lambda y, a=0.0: float(H(np.array([.0]), np.array([y]))[0]) + .74 + a      # over the bushes, never through them
END = ((1.9, -15.6, top(-15.6, 2.75)), (.55, 0, 1.75))
if SHOT == "S16":      # over the crests like over waves: a long rise with a soft swell in it
    B0 = (-1.6, -30.5, top(-30.5, .10)); MV.path(FRAMES, [(0, B0, (-.8, -14, top(-14, .55)), (-1.2, -24, 0), 0, 34), (.30, (-.6, -26.0, top(-26.0, .55)), (-.4, -6, top(-6, .9)), (-.8, -14, 0), 0, 34), (.62, (.7, -20.6, top(-20.6, 1.25)), (0, 0, 1.1), FO, 0, 34), (1, *END, FO, 0, 34)], fstop=E("FST", "4"), a=.24, hold=54, even=E("EVEN", "1"))
else: MV.path(FRAMES, [(0, *END, FO, 0, 34), (1, *END, FO, 0, 34)], fstop=E("FST", "4"))
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".45"), log)
