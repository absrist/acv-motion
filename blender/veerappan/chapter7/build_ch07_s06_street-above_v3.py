"""CH07 S06: the firecrackers before Rajkumar's house, from straight above (street and boxes: Mac, 26 Dec 2026; version 3: PC, 27 Dec 2026). User, 27 Dec, 19:22: "consider how I might ask you to change things. So you do them early." Version 2 showed only grey scraps, and the sweet boxes came after the cut.
  SHOT=FIRE   126.0-130.2  "Fans light firecrackers outside Rajkumar's house."   straight down: the long string burns along the street, gold sparks, torn paper, thin smoke in the morning sun; we rise, and a ring of fans stands around it: hair, shoulders, sandals, long shadows, never a face
  SHOT=BOXES  130.2-135.0  "His wife sends out boxes of sweets."                 low, from the house: the plain boxes on the step, 1 is open; behind them, soft, the fire runs past the fans' feet
Gold, never red. The fire is a steady glow of many small sparks: at most 2 bigger flashes a second. Nothing readable. 1 second spare at both ends.
How: paper, crackers and sparks are points; geometry nodes work out from the frame number where each of them is (birth, flight, rest).
  SHOT=FIRE FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s06_street-above_v3.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "FIRE"); os.environ["FB1_FRAMES"] = {"FIRE": "152", "BOXES": "164"}[SHOT]; sys.path[:0] = [HERE, os.path.join(VEER, "chapter3"), os.path.join(VEER, "chapter6"), os.path.join(VEER, "figures")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[street]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(7); random.seed(7); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); r = np.random.default_rng(12)
# ---------------------------------------------------------------- ground: street, kerb, pavement, 2 steps, a stone platform before a house (up in the picture = +x)
asph = photo_grey("ACV_st_asphalt", "asphalt_02", "#3a403f", "#6d736f", (.72, .95), .55, nstr=.8); slab = photo_grey("ACV_st_slab", "concrete_wall_006", "#747a74", "#a3a79e", (.70, .92), .6, nstr=.5); step = photo_grey("ACV_st_step", "concrete_wall_008", "#848980", "#b2b4a8", (.62, .85), .7, nstr=.5); kw = grain(solid("ACV_st_kerb_white", "#b9bcb2", .75), 220, .4, .0012); kb = grain(solid("ACV_st_kerb_black", "#2a2f2e", .75), 220, .4, .0012); gap = solid("ACV_st_gap", "#2b302e", .95)
def gz(x, y): return np.where(x < 2.0, .012 * (1 - (x / 2.0) ** 2) * (np.abs(x) < 6), np.where(x < 3.22, .15, np.where(x < 3.58, .31, .47)))
fz = C.terrain("ACV_st_road", -6, 2.06, -8, 8, (161, 320), lambda X, Y_: .012 * (1 - np.clip(X / 2.0, -1, 1) ** 2) + .004 * Q.fbm(X, Y_, 1.4, 3, 3), asph)
for i in range(-14, 15): b = C.box(f"ACV_st_kerb{i}", (2.085, i * .60 + .1, .07), (.15, .592, .165), kw if i % 2 else kb, .012); C.uv_metres(b)
C.box("ACV_st_bed", (2.8, 0, .06), (1.4, 16, .12), gap, 0)
for i in range(-13, 14):
    for j in range(2): b = C.box(f"ACV_st_pave{i}_{j}", (2.165 + .264 + j * .531, i * .62 + (.31 if j else 0) + r.uniform(-.004, .004), .12 + r.uniform(-.004, .004)), (.522, .611, .06), slab, .006, rot_z=r.uniform(-.006, .006)); C.uv_metres(b)
for i in range(-5, 6): b = C.box(f"ACV_st_step{i}", (3.41, i * 1.42 + .5, .19), (.37, 1.412, .24), step, .012); C.uv_metres(b); b = C.box(f"ACV_st_plat{i}", (4.60, i * 1.10 + .18, .33), (2.03, 1.093, .28), step, .012); C.uv_metres(b)
# ---------------------------------------------------------------- where the long string burnt: a soft curl along the street, soot under it
PL_ = [(-.55, -4.6, 0), (.05, -3.2, 0), (-.05, -2.2, 0), (.62, -1.35, 0), (.78, -.45, 0), (1.12, .35, 0), (.72, 1.35, 0), (1.25, 2.4, 0), (.90, 4.4, 0)]
LN = Q.spline(PL_, 900)[:, :2] if isinstance(Q.spline([(0, 0, 0), (1, 1, 0)], 3), np.ndarray) else np.array([p[:2] for p in Q.spline(PL_, 260)])
# the fire runs along it: ARR[i] = the frame in which it reaches point i
SL = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(LN, axis=0).T))]); YA, YB_ = {"FIRE": (-1.95, -.25), "BOXES": (-1.10, .95)}[SHOT]; i0 = int(np.argmin(np.abs(LN[:, 1] - YA))); i1 = int(np.argmin(np.abs(LN[:, 1] - YB_))); FA, FB_ = 1, FRAMES; ARR = FA + (SL - SL[i0]) / (SL[i1] - SL[i0]) * (FB_ - FA); front = lambda f: np.array([np.interp(f, ARR, LN[:, 0]), np.interp(f, ARR, LN[:, 1])]); log("fire", round((SL[i1] - SL[i0]) / (FB_ - FA) * 24, 2), "metres a second; it reaches the end in frame", round(float(ARR[-1])))
N, L = asph.node_tree.nodes, asph.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); W_ = 900; gx, gy = np.meshgrid(np.linspace(-2, 2, W_ // 2), np.linspace(-5, 5, W_)); d2 = np.full(gx.shape, 9.0)
ta = np.zeros(gx.shape)
for q_, p in enumerate(LN[::9]): d_ = (gx - p[0]) ** 2 + (gy - p[1]) ** 2; ta = np.where(d_ < d2, ARR[q_ * 9], ta); d2 = np.minimum(d2, d_)
so = np.exp(-(np.sqrt(d2) / (.13 + .05 * Q.fbm(gx, gy, .5, 3, 8))) ** 2) * (.75 + .5 * Q.fbm(gx, gy, .09, 3, 2)); so = 1 - .80 * np.clip(so, 0, 1); im = bpy.data.images.new("ACV_st_soot", W_ // 2, W_, float_buffer=True); im.colorspace_settings.name = "Non-Color"; a_ = np.ones((W_, W_ // 2, 4), np.float32); a_[..., 0] = so; a_[..., 1] = ta; im.pixels.foreach_set(a_.ravel()); im.pack()
gm = N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (.5, .5, 0); mp.inputs["Scale"].default_value = (.25, .1, 1); L.new(gm.outputs["Position"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = im; t.extension = "EXTEND"; L.new(mp.outputs[0], t.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(B.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); sc3 = N.new("ShaderNodeSeparateColor"); L.new(t.outputs[0], sc3.inputs[0]); fv = N.new("ShaderNodeValue"); fv.label = "ACV_frame"
for f in (1, FRAMES): fv.outputs[0].default_value = f; fv.outputs[0].keyframe_insert("default_value", frame=f)
mr_ = N.new("ShaderNodeMapRange"); su = N.new("ShaderNodeMath"); su.operation = "SUBTRACT"; L.new(fv.outputs[0], su.inputs[0]); L.new(sc3.outputs[1], su.inputs[1]); L.new(su.outputs[0], mr_.inputs[0]); mr_.inputs[1].default_value = 0; mr_.inputs[2].default_value = 9; mr_.inputs[3].default_value = 1; L.new(sc3.outputs[0], mr_.inputs[4]); cb = N.new("ShaderNodeCombineColor"); [L.new(mr_.outputs[0], cb.inputs[q]) for q in range(3)]; L.new(cb.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
import walk3d as W3
for c in W3.curves(asph.node_tree.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
# ---------------------------------------------------------------- the paper: small torn, curled pieces, 1 mesh per colour
cols = {"grey": ("#8b908b", .34), "cream": ("#c9c4b0", .36), "gold": ("#a08a56", .20), "dark": ("#4a4e4b", .10)}; pm = {k: grain(solid(f"ACV_st_paper_{k}", c, .86), 500, .25, .0003) for k, (c, w) in cols.items()}
def shred(rg, big=1.0):
    """a strip of torn paper, bent around its length: (points, faces)"""
    l, w = rg.uniform(.010, .036) * big, rg.uniform(.006, .015) * big; k = rg.uniform(-95, 95) * (1 if rg.random() < .75 else 2.2) / big; n, m = 6, 2; V = []; tw = rg.uniform(-.9, .9); hh = max(0, .5 * abs(k) * (l / 2) ** 2) if k > 0 else 0
    ed = rg.uniform(-.22, .22, (n + 1, 2)); e0, e1 = rg.uniform(-.3, .3, 2)
    for i in range(n + 1):
        u = (i / n - .5) * l; an = max(-2.4, min(2.4, u * k)); x = math.sin(an) / k if abs(k) > 1e-3 else u; z = (1 - math.cos(an)) / k if abs(k) > 1e-3 else 0
        for j in range(m + 1): v = (j / m - .5) * w * (1 + (ed[i, 0] if j == 0 else ed[i, 1] if j == m else 0)); ex = (e0 if i == 0 else e1 if i == n else 0) * v; q = tw * u / l; V.append((x + ex, v * math.cos(q), z + v * math.sin(q)))
    z0 = min(p[2] for p in V); return [(x, y, z - z0) for x, y, z in V], [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
PRO = [shred(r, 1.0 if i < 44 else 1.5) for i in range(60)]
def spot():
    u = r.random()
    if u < .60: p = LN[r.integers(len(LN))]; w = abs(r.normal(0, .17)) + .01; a = r.uniform(0, 6.28); return p[0] + w * math.cos(a), p[1] + w * math.sin(a)
    if u < .80: p = LN[r.integers(len(LN))]; w = abs(r.normal(0, .62)); a = r.uniform(0, 6.28); return p[0] + w * math.cos(a), p[1] + w * math.sin(a)
    if u < .93: return 1.995 - abs(r.normal(0, .06)) - .008, r.uniform(-4.5, 4.5)      # the wind pushed it against the kerb
    if u < .985: return r.uniform(2.0, 3.2), r.uniform(-3.5, 3.5)
    return r.uniform(3.2, 4.6), r.uniform(-3, 3)
def mth(op, *a, clamp=False):
    n = GN.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp; [GL.new(v, q) if hasattr(v, "links") else setattr(q, "default_value", v) for q, v in zip(n.inputs, a)]; return n.outputs[0]
def vmt(op, a, b):
    n = GN.new("ShaderNodeVectorMath"); n.operation = op; q = n.inputs["Scale"] if op == "SCALE" else n.inputs[1]; [GL.new(v, k) if hasattr(v, "links") else setattr(k, "default_value", v) for k, v in ((n.inputs[0], a), (q, b))]; return n.outputs[0]
def vxyz(x, y, z): n = GN.new("ShaderNodeCombineXYZ"); [GL.new(v, q) if hasattr(v, "links") else setattr(q, "default_value", v) for q, v in zip(n.inputs, (x, y, z))]; return n.outputs[0]
def att(name, t="FLOAT"): n = GN.new("GeometryNodeInputNamedAttribute"); n.data_type = t; n.inputs["Name"].default_value = name; return n.outputs["Attribute"]
def points(name, co, coll, attrs, rule):
    """points with numbers; rule() gives (place, rotation, scale) for the frame that is shown"""
    global GN, GL
    pm_ = bpy.data.meshes.new(name + "_pts"); pm_.vertices.add(len(co)); pm_.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    for k, v in attrs.items(): v = np.asarray(v); ty = "INT" if v.dtype.kind == "i" else ("FLOAT_VECTOR" if v.ndim == 2 else "FLOAT"); pm_.attributes.new(k, ty, "POINT").data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", v.astype(np.int32 if ty == "INT" else np.float32).ravel())
    ob = bpy.data.objects.new(name, pm_); C.col().objects.link(ob); ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); [ng.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry") for d in ("INPUT", "OUTPUT")]; GN, GL = ng.nodes, ng.links; gi, go = GN.new("NodeGroupInput"), GN.new("NodeGroupOutput"); m2 = GN.new("GeometryNodeMeshToPoints"); sp = GN.new("GeometryNodeSetPosition"); io = GN.new("GeometryNodeInstanceOnPoints"); ci = GN.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; pos, rot, sca = rule(GN.new("GeometryNodeInputSceneTime").outputs["Frame"], GN.new("GeometryNodeInputPosition").outputs[0])
    GL.new(gi.outputs[0], m2.inputs["Mesh"]); GL.new(m2.outputs[0], sp.inputs["Geometry"]); GL.new(pos, sp.inputs["Position"]); GL.new(sp.outputs[0], io.inputs["Points"]); GL.new(ci.outputs[0], io.inputs["Instance"]); io.inputs["Pick Instance"].default_value = True; GL.new(att("kind", "INT"), io.inputs["Instance Index"]); GL.new(rot, io.inputs["Rotation"]); GL.new(sca, io.inputs["Scale"]); GL.new(io.outputs[0], go.inputs[0]); ob.modifiers.new("when", "NODES").node_group = ng; return ob
NP = int(E("PAPER", "21000")); keys = list(cols); cw = np.array([cols[k][1] for k in keys]); heap = {}; NS_ = 26; pcol = bpy.data.collections.new("ACV_paper_protos")
for q, k in enumerate(keys):
    for w in range(NS_): me = bpy.data.meshes.new(f"s{q}{w:02d}"); me.from_pydata([tuple(p) for p in PRO[w * 2][0]], [], PRO[w * 2][1]); me.materials.append(pm[k]); [setattr(p, "use_smooth", True) for p in me.polygons]; pcol.objects.link(bpy.data.objects.new(f"s{q}{w:02d}", me))
kdl = __import__("mathutils").kdtree.KDTree(len(LN)); [kdl.insert((p[0], p[1], 0), j) for j, p in enumerate(LN)]; kdl.balance(); P1, P0, RT, SPN, BI, DU, HI, KI = [], [], [], [], [], [], [], []
for i in range(NP):
    x, y = spot(); k = r.choice(4, p=cw / cw.sum()); w = int(r.integers(NS_)); V = PRO[w * 2][0]; a = r.uniform(0, 6.28); cell = (int(x / .022), int(y / .022)); lay = heap.get(cell, 0); heap[cell] = lay + 1
    if lay > 7: continue
    tilt = r.normal(0, .16 + .10 * min(lay, 3)); tilt2 = r.normal(0, .14 + .08 * min(lay, 3)); z = float(gz(x, y)) + .0018 + lay * .0042 + abs(tilt) * .006; eu = Euler((tilt + (math.pi if r.random() < .4 else 0), tilt2, a)); dz = -min((eu.to_matrix() @ Vector(p)).z for p in V); _, j, d = kdl.find((x, y, 0)); far = x > 1.8 or r.random() < .045      # what lies at the kerb and on the step was there before
    b = -50 if far else float(ARR[max(0, j - int(r.uniform(0, 14)))]) + r.uniform(0, 2.5); P1.append((x, y, z + dz)); P0.append((LN[j][0] + r.normal(0, .015), LN[j][1] + r.normal(0, .015), .015)); RT.append(tuple(eu)); SPN.append(tuple(r.normal(0, 5, 3))); BI.append(b); DU.append(5 + 15 * min(1, d / .9) + r.uniform(0, 5)); HI.append((.05 + .34 * min(1.2, d)) * r.uniform(.5, 1.3)); KI.append(int(k) * NS_ + w)
def fly_paper(fr, pos):
    t = mth("DIVIDE", mth("SUBTRACT", fr, att("birth")), att("dur"), clamp=True); q = mth("SUBTRACT", 1.0, t); e = mth("SUBTRACT", 1.0, mth("POWER", q, 2.2)); up = mth("MULTIPLY", att("high"), mth("MULTIPLY", 4.0, mth("MULTIPLY", t, q))); p = vmt("ADD", vmt("ADD", vmt("SCALE", att("from", "FLOAT_VECTOR"), mth("SUBTRACT", 1.0, e)), vmt("SCALE", pos, e)), vxyz(0.0, 0.0, up)); ro = vmt("ADD", att("rest", "FLOAT_VECTOR"), vmt("SCALE", att("spin", "FLOAT_VECTOR"), mth("SUBTRACT", 1.0, e))); on = mth("GREATER_THAN", fr, att("birth")); return p, ro, vxyz(on, on, on)
points("ACV_st_paper", P1, pcol, {"from": np.array(P0), "rest": np.array(RT), "spin": np.array(SPN), "birth": np.array(BI), "dur": np.array(DU), "high": np.array(HI), "kind": np.array(KI, int)}, fly_paper); log("paper", len(P1))
# ---------------------------------------------------------------- the string itself: pairs of crackers, twisted, gone when the fire has passed
tubep = grain(solid("ACV_st_cracker", "#a39c84", .8), 420, .3, .0004); strg = solid("ACV_st_string", "#c6c0ab", .9); ccol = bpy.data.collections.new("ACV_cracker_protos")
for q in range(5):
    bm = bmesh.new()
    for s_ in (-1, 1): g = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.0046, radius2=.0046, depth=.038); an = s_ * r.uniform(.95, 1.35); bmesh.ops.rotate(bm, verts=g["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y")); bmesh.ops.translate(bm, vec=(.023, 0, 0), verts=g["verts"]); bmesh.ops.rotate(bm, verts=g["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(an, 3, "Z") @ Matrix.Rotation(r.uniform(-.12, .22), 3, "Y")); [setattr(f_, "material_index", 0) for f_ in bm.faces]
    n0 = len(bm.faces); bm.faces.ensure_lookup_table(); g = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.0013, radius2=.0013, depth=.0125); bmesh.ops.rotate(bm, verts=g["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y")); bmesh.ops.translate(bm, vec=(0, 0, .004), verts=g["verts"]); bm.faces.ensure_lookup_table(); [setattr(bm.faces[j], "material_index", 1) for j in range(n0, len(bm.faces))]; me = bpy.data.meshes.new(f"k{q}"); bm.to_mesh(me); bm.free(); me.materials.append(tubep); me.materials.append(strg); [setattr(p, "use_smooth", True) for p in me.polygons]; ccol.objects.link(bpy.data.objects.new(f"k{q}", me))
sk = np.arange(0, SL[-1], .0112); cx, cy = np.interp(sk, SL, LN[:, 0]) + .012 * np.sin(sk * 9), np.interp(sk, SL, LN[:, 1]) + .010 * np.cos(sk * 7); hd = np.arctan2(np.gradient(cy), np.gradient(cx)); points("ACV_st_string", np.stack([cx, cy, np.array([float(gz(a, b)) for a, b in zip(cx, cy)]) + .012 + r.uniform(0, .004, len(cx))], 1), ccol, {"birth": np.interp(sk, SL, ARR) + r.uniform(-.6, .6, len(cx)), "rest": np.stack([r.normal(0, .25, len(cx)), r.normal(0, .10, len(cx)), hd + r.normal(0, .12, len(cx))], 1), "kind": r.integers(0, 5, len(cx))}, lambda fr, pos: (vmt("ADD", pos, (0, 0, 0)), att("rest", "FLOAT_VECTOR"), (lambda on: vxyz(on, on, on))(mth("LESS_THAN", fr, att("birth"))))); log("crackers", 2 * len(cx))
# ---------------------------------------------------------------- sparks: short gold streaks that fly out of the fire and die
sm = emit("ACV_ember_spark", "#ffab45", E("SPARK", "15")); scol = bpy.data.collections.new("ACV_spark_protos")
for q in range(3): bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=.0007, radius2=.0019, depth=1.0); me = bpy.data.meshes.new(f"e{q}"); bm.to_mesh(me); bm.free(); me.materials.append(sm); ccol_ = bpy.data.objects.new(f"e{q}", me); scol.objects.link(ccol_)
BIG = list(range(10, FRAMES, 14)); q0, vv, b0, li, ln_ = [], [], [], [], []      # the bigger bangs: never more than 2 a second
for f in np.arange(FA - 12, FRAMES + 6, .5):
    p = front(f); n = r.poisson(E("RATE", "9")) + (26 if any(abs(f - b) < .3 for b in BIG) else 0)
    for _ in range(n): a = r.uniform(0, 6.28); el = abs(r.normal(.35, .45)); sp_ = (r.gamma(2.2, .95) + .5) * (1.35 if n > 25 else 1); q0.append((p[0] + r.normal(0, .022), p[1] + r.normal(0, .022), .02)); vv.append((sp_ * math.cos(a) * math.cos(el), sp_ * math.sin(a) * math.cos(el), sp_ * math.sin(el) * .8 + .2)); b0.append(f + r.uniform(0, .5)); li.append(r.uniform(3.5, 10)); ln_.append(r.uniform(.022, .060) * min(1.6, sp_ / 2 + .4))
def fly_spark(fr, pos):
    n = mth("SUBTRACT", fr, att("birth")); s_ = mth("DIVIDE", mth("MAXIMUM", n, 0.0), 24.0); K_ = 4.2; ex = mth("EXPONENT", mth("MULTIPLY", s_, -K_)); v0 = att("speed", "FLOAT_VECTOR"); p = vmt("ADD", vmt("ADD", pos, vmt("SCALE", v0, mth("DIVIDE", mth("SUBTRACT", 1.0, ex), K_))), vxyz(0.0, 0.0, mth("MULTIPLY", mth("MULTIPLY", s_, s_), -2.6))); sx = GN.new("ShaderNodeSeparateXYZ"); GL.new(p, sx.inputs[0]); p = vxyz(sx.outputs[0], sx.outputs[1], mth("MAXIMUM", sx.outputs[2], .006)); al = GN.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; GL.new(vmt("ADD", vmt("SCALE", v0, ex), vxyz(0.0, 0.0, mth("MULTIPLY", s_, -5.2))), al.inputs["Vector"]); lf = mth("SUBTRACT", 1.0, mth("DIVIDE", n, att("life")), clamp=True); on = mth("MULTIPLY", mth("GREATER_THAN", n, 0.0), mth("POWER", lf, .5)); return p, al.outputs[0], vxyz(on, on, mth("MULTIPLY", on, att("long")))
o_ = points("ACV_ember_sparks", q0, scol, {"speed": np.array(vv), "birth": np.array(b0), "life": np.array(li), "long": np.array(ln_), "kind": r.integers(0, 3, len(q0))}, fly_spark); o_.visible_shadow = False; log("sparks", len(q0))
# the fire's own light and glow: steady, with a little life in it; it goes out when the string has left the picture
gl = P.point("ACV_ember_light", (0, 0, .10), 1, .035); gl.data.color = (1.0, .56, .19); gl.visible_camera = gl.visible_glossy = False; hm = bpy.data.materials.new("ACV_ember_glow"); hm.use_nodes = True; N, L = hm.node_tree.nodes, hm.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); tr = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (1.0, .50, .15, 1); tc = N.new("ShaderNodeTexCoord"); le = N.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; L.new(tc.outputs["Object"], le.inputs[0]); m1 = N.new("ShaderNodeMapRange"); m1.inputs[3].default_value = 1; m1.inputs[4].default_value = 0; L.new(le.outputs["Value"], m1.inputs[0]); p1 = N.new("ShaderNodeMath"); p1.operation = "POWER"; p1.inputs[1].default_value = 3.2; L.new(m1.outputs[0], p1.inputs[0]); oi = N.new("ShaderNodeObjectInfo"); sr = N.new("ShaderNodeSeparateColor"); L.new(oi.outputs["Color"], sr.inputs[0]); m2_ = N.new("ShaderNodeMath"); m2_.operation = "MULTIPLY"; L.new(p1.outputs[0], m2_.inputs[0]); L.new(sr.outputs[0], m2_.inputs[1]); L.new(m2_.outputs[0], em_.inputs[1]); L.new(tr.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], ou.inputs[0]); hm.cycles.emission_sampling = "NONE"
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1); hg = FB.new_obj("ACV_ember_glow", bm, [hm]); hg.scale = (E("GR", ".42"),) * 3; hg.visible_shadow = hg.visible_diffuse = hg.visible_glossy = False
for f in range(1, FRAMES + 1):
    p = front(f); on = 1.0; fl = 1 + .10 * math.sin(f * 1.1) + .08 * math.sin(f * 1.83 + 1) + .55 * max([0] + [math.exp(-(f - b) / 2.2) for b in BIG if f >= b]); gl.location = (p[0], p[1], .11); gl.data.energy = E("FIRE", "11") * on * fl; hg.location = (p[0], p[1], .13); hg.color = (E("GLOW", "1.1") * on * fl, 0, 0, 1); gl.keyframe_insert("location", frame=f); gl.data.keyframe_insert("energy", frame=f); hg.keyframe_insert("location", frame=f); hg.keyframe_insert("color", frame=f)
# ---------------------------------------------------------------- smoke: soft puffs that rise from the fire and drift down the street, gold when they are born, then white in the sun
pf = bpy.data.materials.new("ACV_ash_smoke"); pf.use_nodes = True; N, L = pf.node_tree.nodes, pf.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); mxs = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.30, .31, .30, 1); eg = N.new("ShaderNodeEmission"); eg.inputs[0].default_value = (.92, 1.0, .98, 1); eg.inputs[1].default_value = E("SELF", ".115"); ag = N.new("ShaderNodeAddShader"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (1.0, .50, .17, 1); ad = N.new("ShaderNodeAddShader"); oi = N.new("ShaderNodeObjectInfo"); sr = N.new("ShaderNodeSeparateColor"); L.new(oi.outputs["Color"], sr.inputs[0]); L.new(sr.outputs[1], em_.inputs[1]); tc = N.new("ShaderNodeTexCoord"); le = N.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; L.new(tc.outputs["Object"], le.inputs[0]); m1 = N.new("ShaderNodeMapRange"); m1.interpolation_type = "SMOOTHERSTEP"; m1.inputs[1].default_value = .10; m1.inputs[3].default_value = 1; m1.inputs[4].default_value = 0; L.new(le.outputs["Value"], m1.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.15; nz.inputs["Detail"].default_value = 3.5; nz.inputs["Roughness"].default_value = .50; nz.inputs["Distortion"].default_value = .15; rw = N.new("ShaderNodeMath"); rw.operation = "MULTIPLY"; rw.inputs[1].default_value = 40; L.new(oi.outputs["Random"], rw.inputs[0]); L.new(rw.outputs[0], nz.inputs["W"]); L.new(tc.outputs["Object"], nz.inputs["Vector"]); m3 = N.new("ShaderNodeMapRange"); m3.inputs[1].default_value = .36; m3.inputs[2].default_value = .72; m3.interpolation_type = "SMOOTHSTEP"; L.new(nz.outputs[0], m3.inputs[0]); a1 = N.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; L.new(m1.outputs[0], a1.inputs[0]); L.new(m3.outputs[0], a1.inputs[1]); a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; L.new(a1.outputs[0], a2.inputs[0]); L.new(sr.outputs[0], a2.inputs[1]); L.new(df.outputs[0], ag.inputs[0]); L.new(eg.outputs[0], ag.inputs[1]); L.new(ag.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(a2.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(ad.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], ou.inputs[0]); pf.cycles.emission_sampling = "NONE"
nq = 0
for fb in np.arange(-70, FRAMES, E("PUFF", "3.4")):
    p = front(fb); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); o = FB.new_obj(f"ACV_ash_smoke{nq}", bm, [pf]); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False; nq += 1; vx, vy = r.normal(-.42, .16), r.normal(-.20, .16); r0, r1 = r.uniform(.10, .16), r.uniform(.40, .95); th_ = r.uniform(.45, 1.35); zz = r.uniform(.35, 1.25); lf = r.uniform(60, 105) if fb > -40 else 110 + abs(fb) * .1; a0 = r.uniform(0, 6.28); sw = r.uniform(-.5, .5)
    if fb + lf < 6: bpy.data.objects.remove(o); continue
    for f in range(max(1, int(fb)), min(FRAMES, int(fb + lf) + 2) + 1, 3): n = max(0, f - fb); t = n / 24; u = n / lf; e = 1 - math.exp(-t * 1.1); o.location = (p[0] + r.normal(0, .0) + vx * t, p[1] + vy * t, .14 + zz * e); q = r0 + (r1 - r0) * (1 - math.exp(-t * .75)); o.scale = (q, q, q); o.rotation_euler = (0, 0, a0 + sw * t); al = float(SS(n / 5) * (1 - SS((u - .30) / .70))) * E("SMOKE", ".30") * th_; o.color = (al, E("WARM", "1.5") * math.exp(-n / 7), 0, 1); [o.keyframe_insert(k, frame=f) for k in ("location", "scale", "rotation_euler", "color")]
    if fb > 1: o.color = (0, 0, 0, 1); o.keyframe_insert("color", frame=max(0, int(fb) - 1))
log("puffs", nq)
# loose pieces that the wind moves: they slide, stop, turn over
for i in range(30):
    k = keys[r.choice(4, p=cw / cw.sum())]; V, F = PRO[r.integers(60)]; x = r.uniform(.2, 1.7); y = r.uniform(-1.6, 1.2); o = K.mesh(f"ACV_st_loose{i}", V, F, pm[k]); a0 = r.uniform(0, 6.28); f0 = int(r.uniform(60, 230)); n = int(r.uniform(26, 60)); dx, dy = r.uniform(.05, .22), r.uniform(.10, .46)
    if x + dx > 1.9: dx = 1.9 - x
    for f in range(f0, f0 + n + 1, 2): u = (f - f0) / n; e = float(1 - (1 - u) ** 2.2); o.location = (x + dx * e, y + dy * e + .02 * math.sin(6 * u), float(gz(x + dx * e, 0)) + .008 + .020 * abs(math.sin(math.pi * 2.5 * u)) * (1 - u)); o.rotation_euler = (3.1 * 2 * e * (i % 2), .5 * math.sin(9 * u) * (1 - u), a0 + 2.4 * e); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- a faded rangoli before the step: dots and 1 looped line in white powder
pw = bpy.data.materials.new("ACV_st_powder"); pw.use_nodes = True; N, L = pw.node_tree.nodes, pw.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.80, .81, .76, 1); B.inputs["Roughness"].default_value = 1; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 60; no.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], no.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .48; mr.inputs[4].default_value = .92; L.new(no.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], B.inputs["Alpha"])
RX, RY = 2.68, -.78
def ribbon(name, pts, w):
    pts = np.asarray(pts); n = len(pts); V, F = [], []
    for i in range(n): d = pts[(i + 1) % n] - pts[i - 1]; d = d / (np.hypot(*d) + 1e-9); ww = w * (1 + .35 * math.sin(i * .9) * r.uniform(.3, 1)); V += [(pts[i][0] - d[1] * ww, pts[i][1] + d[0] * ww, .1562), (pts[i][0] + d[1] * ww, pts[i][1] - d[0] * ww, .1562)]
    for i in range(n): j = (i + 1) % n; F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    K.mesh(name, V, F, pw)
th = np.linspace(0, 2 * math.pi, 361)[:-1]
for k_, R0, am, ph in ((8, .25, .075, 0), (8, .25, .075, math.pi)): rr = R0 + am * np.cos(k_ / 2 * th + ph); ribbon("ACV_st_rangoli", np.stack([RX + rr * np.cos(th), RY + rr * np.sin(th)], 1), .0065)
ribbon("ACV_st_rangoli", np.stack([RX + .085 * np.cos(th[::6]), RY + .085 * np.sin(th[::6])], 1), .006)
for i in range(8): a = i * math.pi / 4; [ribbon("ACV_st_dot", np.stack([RX + q * math.cos(a + o) + .006 * np.cos(th[::40]), RY + q * math.sin(a + o) + .006 * np.sin(th[::40])], 1), .006) for q, o in ((.25, math.pi / 8), (.37, 0), (.155, 0))]
# ---------------------------------------------------------------- the sweet boxes: plain card, thin string, 1 is open
card = grain(solid("ACV_st_box", "#cfc9b4", .72), 260, .15, .0004); card2 = grain(solid("ACV_st_box2", "#b0a98f", .74), 260, .15, .0004); inn = solid("ACV_st_box_in", "#ddd9c9", .6); twine = solid("ACV_st_twine", "#8c7a4c", .9); sweet = grain(FB.flat("ACV_st_sweet", FB.srgb("#c29a4a"), rough=.5), 700, .5, .0012)
def sbox(x, y, z, yaw, mat, tie=True, w=.235, d=.165, h=.062):
    y_ = math.radians(yaw); C.box("ACV_st_box", (x, y, z + h / 2 - .002), (w - .004, d - .004, h - .004), mat, .0025, rot_z=y_); C.box("ACV_st_box_lid", (x, y, z + h - .015), (w, d, .030), mat, .003, rot_z=y_); c, s = math.cos(y_), math.sin(y_); Wd = lambda a, b, q: (x + a * c - b * s, y + a * s + b * c, z + q); e = .0015
    if tie:
        K.tube("ACV_st_twine", [Wd(-w / 2 - e, .006, .002), Wd(-w / 2 - e, .006, h + e), Wd(w / 2 + e, -.004, h + e), Wd(w / 2 + e, -.004, .002)], .0011, twine, 2); K.tube("ACV_st_twine", [Wd(.010, -d / 2 - e, .002), Wd(.010, -d / 2 - e, h + e), Wd(-.006, d / 2 + e, h + e), Wd(-.006, d / 2 + e, .002)], .0011, twine, 2)
        for sg in (-1, 1): K.tube("ACV_st_bow", [Wd(0, 0, h + .002)] + [Wd(.022 * math.sin(q) * sg, .013 * math.sin(2 * q) + .010 * math.sin(q), h + .005) for q in np.linspace(.2, 2.9, 14)] + [Wd(0, 0, h + .003)], .0011, twine, 2)
ST = .31
sbox(3.40, .02, ST, 6, card); sbox(3.395, .015, ST + .063, -4, card2); sbox(3.405, .03, ST + .126, 13, card); sbox(3.42, .235, ST, -7, card2); sbox(3.415, .24, ST + .063, 5, card); sbox(3.86, .17, .47, 24, card, True)
ox, oy, oa = (3.385, .475, math.radians(-14)) if SHOT == "FIRE" else (3.88, .615, math.radians(28)); ST = .31 if SHOT == "FIRE" else .47; c, s = math.cos(oa), math.sin(oa); Wo = lambda a, b, q: (ox + a * c - b * s, oy + a * s + b * c, ST + q); C.box("ACV_st_open_b", Wo(0, 0, .002), (.231, .161, .003), inn, 0, rot_z=oa)
for a, b, w, d in ((-.114, 0, .003, .161), (.114, 0, .003, .161), (0, -.079, .231, .003), (0, .079, .231, .003)): C.box("ACV_st_open_w", Wo(a, b, .029), (w, d, .056), card, 0, rot_z=oa)
sweet = solid("ACV_st_sweet", "#d08a2e", .48); N, L = sweet.node_tree.nodes, sweet.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "ball"; hs = N.new("ShaderNodeMix"); hs.data_type = "RGBA"; hs.inputs[6].default_value = (*FB.srgb("#a9691d")[:3], 1); hs.inputs[7].default_value = (*FB.srgb("#dda24a")[:3], 1); L.new(vc.outputs[0], hs.inputs[0]); L.new(hs.outputs[2], B.inputs["Base Color"]); B.inputs["Coat Weight"].default_value = .22; B.inputs["Coat Roughness"].default_value = .35
def laddu(k_):
    g = np.random.default_rng(100 + k_); n = 250; q = np.arange(n) + .5; ph, th = np.arccos(1 - 2 * q / n), math.pi * (1 + 5 ** .5) * q; P_ = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + g.normal(0, .04, (n, 3)); P_ /= np.linalg.norm(P_, axis=1)[:, None]; tone_ = g.uniform(0, 1, n); size_ = g.uniform(.85, 1.15, n)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); co = np.array([v.co for v in bm.verts]); an = np.arccos(np.clip(co @ P_.T, -1, 1)) / size_; w = an.argmin(1); d = an.min(1) / .128; big = 1 + .035 * np.sin(co @ g.normal(0, 2.2, 3) + g.uniform(0, 6)); rr = .0205 * big * (.965 + .075 * np.sqrt(np.clip(1 - d * d, 0, 1)))
    for v, x_ in zip(bm.verts, co * rr[:, None]): v.co = x_
    ly_ = bm.verts.layers.float_color.new("ball")
    for v, t_, d_ in zip(bm.verts, tone_[w], d): c_ = float(np.clip(t_ * .8 + .2 - .55 * max(0, d_ - .75), 0, 1)); v[ly_] = (c_, c_, c_, 1)
    return bm
for k_, (a, b) in enumerate([(-.088 + .044 * i + .004 * (j % 2), -.050 + .050 * j) for j in range(3) for i in range(5) if (i, j) not in ((3, 0), (4, 1))]): o = FB.new_obj("ACV_st_sweet", laddu(k_), [sweet], smooth=True); o.location = Wo(a, b, .023); o.rotation_euler = tuple(r.uniform(0, 6.28, 3))
C.box("ACV_st_lid", (3.415, .50, .326), (.235, .165, .029), card2, .003, rot_z=math.radians(-19))
# ---------------------------------------------------------------- above the street: 3 cables pass the lens, a tree throws its shadow
cab = solid("ACV_st_cable", "#171b1b", .5)
for xo, z, sag, w in (): K.tube("ACV_st_cable", [(xo + .16 * t, t * 9, z + sag * t * t * 4) for t in np.linspace(-1, 1, 30)], w, cab, 3)
wl = photo_grey("ACV_st_wall", "painted_plaster_wall", "#77756b", "#a19d90", (.8, .96), .5, nstr=.5); Q.rain(wl, amt=.5, wide=.5, speck=.1); C.box("ACV_st_wall", (-6.2, 0, .95), (.22, 160, 2.1), wl, .01); C.box("ACV_st_wallcap", (-6.2, 0, 2.03), (.32, 160, .09), step, .01); C.plane("ACV_st_far", -30, -5.9, -90, 90, -.01, asph, 1, 1); C.plane("ACV_st_far2", -6, 2.06, 4.7, 90, -.004, asph, 1, 1); C.plane("ACV_st_far3", -6, 2.06, -90, -4.7, -.004, asph, 1, 1)
Q.put("ACV_wood_street", C.tree_protos(), [(9.4, 21.2, 0, 0, 8.0)], 3)
RC.recolour(subjects=["ACV_st_paper_gold", "ACV_st_sweet", "ACV_st_twine", "ACV_st_box", "ACV_st_loose"], warm=[], warm_emit=[], subject_sat=.55, sat=.14, keep=["ACV_sun", "ACV_ember", "ACV_ash", "ACV_st_sweet"])
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED": q.inputs["Coat Weight"].default_value = 0
# ---------------------------------------------------------------- the fans: a loose ring around the fire. From straight above there is no face, only hair, shoulders, sandals
import people3d as PP, walk3d as W
from borrow import borrow
col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); sc = bpy.context.scene; borrow("figures/move_people_v1.py", "standing dark_face stand body", globals()); PP.LOOKS["plain"] = ((.42, .43, .40), .72, .70, .0, .85); EL, AZ_ = E("EL", "27" if SHOT == "FIRE" else "21"), E("AZ", "24"); gz0 = gz; gz = lambda x, y: float(gz0(x, y))
RING = {"FIRE": (("man-trousers", 1.70, -.66, -1.58), ("man-dhoti", 1.64, -.62, -.86), ("man-trousers", 1.74, -.28, -.18), ("man-dhoti", 1.68, .10, .50), ("man-trousers", 1.62, 1.78, .92), ("man-dhoti", 1.72, 1.74, .10), ("man-trousers", 1.66, 1.78, -.74), ("man-dhoti", 1.70, 1.46, -1.62), ("man-trousers", 1.68, -1.35, -.42), ("man-trousers", 1.71, -.95, .42), ("man-trousers", 1.67, 2.48, -.34)),
        "BOXES": (("man-trousers", 1.70, -.10, -1.35), ("man-lungi", 1.64, -.16, -.55), ("man-dhoti", 1.70, -.20, .22), ("man-trousers", 1.66, .02, .95), ("man-lungi", 1.68, .10, 1.75), ("man-trousers", 1.72, -.85, -.15), ("man-trousers", 1.69, -.80, .72), ("man-dhoti", 1.66, -.72, -1.05))}[SHOT]
for n_, (kd_, h_, x_, y_) in enumerate(RING):
    j_ = int(np.argmin(np.hypot(LN[:, 0] - x_, LN[:, 1] - y_ + .1))); tu = math.degrees(math.atan2(-(LN[j_][0] - x_), LN[j_][1] - y_)); f_ = stand(f"fan{n_}", kd_, h_, "plain", x_, y_, tu)
    for f in range(1, FRAMES + 1, 5): f_.rotation_euler = (math.radians(1.1) * math.sin(f / 24 * 2.1 + n_), math.radians(1.6) * math.sin(f / 24 * 1.5 + 2 * n_), math.radians(tu + 5 * math.sin(f / 24 * .9 + n_))); f_.keyframe_insert("rotation_euler", frame=f)
for m in bpy.data.materials:      # dry clothes, dry hair
    if m.name.startswith("PPL_") and m.use_nodes:
        B = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        for k in ("Roughness", "Specular IOR Level", "Coat Weight") if B else ():
            i = B.inputs[k]
            if i.links and i.links[0].from_node.type == "MAP_RANGE": q = i.links[0].from_node.inputs; q[3].default_value, q[4].default_value = {"Roughness": (.92, .90), "Specular IOR Level": (.22, 0), "Coat Weight": (0, 0)}[k]
            elif not i.links and k != "Roughness": i.default_value = {"Specular IOR Level": .22, "Coat Weight": 0}[k]
gz = gz0
# ---------------------------------------------------------------- light: a low sun along the street
Q.sky((.16, .21, .22), (.36, .43, .42), E("SKY", "1.0"), .5); sn = Q.sun(E("SUN", "4.6"), EL, AZ_, 1.1, (1.0, .80, .56)); sn.data.color = (1.0, .79, .55); sc = bpy.context.scene
Hx = lambda x, y, h: (x, y, h)
def down(x, y, h, x2=None, y2=None): return (x, y, h), (x + 1e-4, y, 0)       # straight down; up in the picture stays +x turned by the roll
if SHOT == "FIRE":      # straight down, up in the picture = along the street
    kk = [(0, (.06, -1.62, 1.62), -20), (.35, (.34, -1.16, 2.70), -13), (1, (.58, -.50, 5.05), -4)]; cam = MV.path(FRAMES, [(t, p, (p[0], p[1] + .0001, 0), (p[0], p[1], .02 + .9 * t * t), a, 35) for t, p, a in kk], fstop=E("FST", "4.0"), a=.12, even=E("EVEN", ".5")); cam.rotation_mode = "XYZ"; act = cam.animation_data.action.layers[0].strips[0].channelbags[0]; [act.fcurves.remove(fc) for fc in list(act.fcurves) if "rotation" in fc.data_path]
    for f in range(1, FRAMES + 1): a = float(MV.curve([q[0] for q in kk], [[q[2]] for q in kk], MV.LAST[f - 1])[0]); cam.rotation_euler = (0, 0, math.radians(a)); cam.keyframe_insert("rotation_euler", frame=f)
else: cam = MV.path(FRAMES, [(0, (4.62, -.46, .86), (3.20, .24, .40), (3.42, .10, .42), 0, 40), (.5, (4.68, .16, .92), (3.15, .28, .42), (3.60, .24, .48), 0, 40), (1, (4.60, .86, 1.02), (3.10, .42, .40), (3.90, .60, .50), 0, 40)], fstop=E("FST", "2.8"), a=.14, even=.6)
for o in bpy.data.objects:      # smoke and glow always turn to the lens
    if o.name.startswith(("ACV_ash_smoke", "ACV_ember_glow")): c = o.constraints.new("TRACK_TO"); c.target = cam; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
sc.cycles.transparent_max_bounces = 48; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1,70,140", E("EXP", "-.1"), log)
