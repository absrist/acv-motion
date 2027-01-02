"""The film's last 2 pictures with white flowers and with movement (PC, 2 Jan 2027). User, 2 Jan: "Add some flowers around the temple at the end, maybe white flowers"; 2 Jan, 20:18: "Render everything". Crape jasmine (nandi battalu):
5 white petals like a pinwheel, a small yellow middle, dark glossy leaves; built after photos on Wikimedia Commons (Tabernaemontana divaricata). Opens ENDING_S13_temple-flame_v2.blend and saves a scene that renders in 1 pass:
  VIEW=DAY  N=288  the camera comes up out of the flowers and finds the temple ("And in Gopinatham, there's a temple.")
  VIEW=EVE  N=744  slowly closer between the flowers: the lamp burns from the start (LIT=-60; 62 = lit at picture 62), the evening comes (FADE), the lamp stays. Later, in the edit, the shrine can sink into the dark: sink_v1.py, times from the voice
  VIEW=DAY N=288 blender -b <scene> -y --python temple_flowers_v3.py -- <out.blend or -> [<still.png> <samples> <percent> <picture>]
The evening is the one of the test picture (day x .281 .402 .462, flame x 1.1), made with 1 shared colour that sun, sky and haze are multiplied with. env GAR=0|1 garlands ; FALLEN=blossoms on the steps ; LIT, FADE, N"""
import bpy, sys, os, math, random, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "figures")); import move_cam as MC; a = sys.argv[sys.argv.index("--") + 1:]; OUTB = a[0]; STILL = a[1] if len(a) > 1 else None; smp = int(a[2]) if len(a) > 2 else 64; pct = int(a[3]) if len(a) > 3 else 50; AT = int(a[4]) if len(a) > 4 else 1; E = os.environ.get; VIEW = E("VIEW", "DAY"); N = int(E("N", "288" if VIEW == "DAY" else "744")); D = bpy.data; sc = bpy.context.scene; rs = random.Random(12); rn = np.random.default_rng(12); sc.frame_set(1)
col = D.collections.new("ACV_flowers"); sc.collection.children.link(col)
# ------------------------------------------------ materials
def base(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def plain(name, c, rough=.5, trans=0.0):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; q = base(m); q.inputs["Base Color"].default_value = (*c, 1); q.inputs["Roughness"].default_value = rough; q.inputs["Specular IOR Level"].default_value = .25
    if trans: t = n.new("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value = (*c, 1); x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = trans; o = next(k for k in n if k.type == "OUTPUT_MATERIAL"); l.new(q.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    return m
leaf = plain("ACV_flower_leaf", tuple(float(v) for v in E("LEAF", ".060 .085 .038").split()), .36, .18); lf2 = plain("ACV_flower_leaf2", tuple(float(v) for v in E("LEAF2", ".095 .118 .056").split()), .42, .22)
pet = plain("ACV_flower_petal", (.93, .925, .88), .55, .34); mid = plain("ACV_flower_middle", (.72, .48, .10), .6); core = plain("ACV_flower_core", (.018, .024, .015), 1.0); stem = plain("ACV_flower_stem", (.09, .085, .065), .9)
# ------------------------------------------------ small meshes: numbers only
def grid(nu, nv): return [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
def leaf_pts(L, W, droop=.35, fold=.30):
    P = []
    for i in range(6):
        u = i / 5; w = W * max(.02, math.sin(math.pi * (.03 + .94 * u ** .85))) ** .85
        for v in (-1, 0, 1): P.append((v * w, L * u, -droop * L * u * u + fold * w * abs(v)))
    return np.array(P)
LF = grid(6, 3)
def flower_pts(r):
    P, F, M = [], [], []
    for k in range(5):
        an = k * 2 * math.pi / 5; o = len(P)
        for i in range(5):
            u = i / 4; w = r * .30 * (math.sin(math.pi * (.10 + .80 * u ** .9)) ** .7) * (.55 + .45 * u if u < .5 else 1); cx = .30 * r * u * u; z = .10 * r * math.sin(math.pi * u) - .16 * r * u * u
            for v in (-1, 0, 1): x, y = cx + v * w, r * (.06 + .94 * u); P.append((x * math.cos(an) - y * math.sin(an), x * math.sin(an) + y * math.cos(an), z + .05 * r * v)); 
        F += [tuple(o + q for q in t) for t in grid(5, 3)]; M += [1] * 8
    o = len(P); P += [(.10 * r * math.cos(t * math.pi / 3), .10 * r * math.sin(t * math.pi / 3), .045 * r) for t in range(6)]; F.append(tuple(o + t for t in range(6))); M.append(2); return np.array(P), F, M
FP, FF, FM = flower_pts(1.0)
def frame(n, spin):      # a turn that puts z on n
    n = n / np.linalg.norm(n); t = np.array([1.0, 0, 0]) if abs(n[0]) < .8 else np.array([0, 1.0, 0]); x = np.cross(t, n); x /= np.linalg.norm(x); y = np.cross(n, x); c, s = math.cos(spin), math.sin(spin); return np.stack([c * x + s * y, -s * x + c * y, n], 1)
class Mesh:
    def __init__(s): s.v, s.f, s.m, s.n = [], [], [], 0
    def add(s, P, F, M): s.v.append(P); s.f += [tuple(s.n + q for q in t) for t in F]; s.m += M; s.n += len(P)
    def build(s, name, mats):
        me = D.meshes.new(name); me.from_pydata(np.concatenate(s.v).tolist(), [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", [True] * len(s.f)); me.update(); return me
def bush(name, R, H, tips, bloom, seed):
    r = np.random.default_rng(seed); G = Mesh(); lump = [(r.normal(0, 1, 3), r.uniform(0, 6.28)) for _ in range(5)]
    for i in range(tips):
        ph = math.acos(1 - 1.08 * (i + .5) / tips); th = i * 2.399963 + r.normal(0, .12); d = np.array([math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)]); k = .88 + .13 * sum(math.sin(3.1 * d @ q + w) for q, w in lump) / 2 + r.uniform(-.06, .08); pos = np.array([d[0] * R, d[1] * R, max(.05, .16 * H + d[2] * .84 * H)]) * k; n = d + np.array([0, 0, .55]) + r.normal(0, .22, 3); T = frame(n, r.uniform(0, 6.28)); nl = int(r.integers(6, 9))
        for q in range(nl):      # a rosette of leaves round every tip
            an = q * 2 * math.pi / nl + r.normal(0, .2); el = math.radians(r.uniform(8, 48)); L = r.uniform(.085, .135); P = leaf_pts(L, L * r.uniform(.17, .21), r.uniform(.2, .55)); c, s = math.cos(el), math.sin(el); P = P @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T; c, s = math.cos(an), math.sin(an); P = P @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T; G.add(P @ T.T + pos, LF, [4 if (q + i) % 4 == 0 else 0] * len(LF))
        if r.random() < bloom:
            for q in range(int(r.choice([1, 2, 2, 3, 3]))): ro = r.uniform(.029, .037); off = T @ np.array([r.uniform(-.045, .045), r.uniform(-.045, .045), r.uniform(.045, .085)]); nn = n / np.linalg.norm(n) + d * .5 + r.normal(0, .28, 3); G.add(FP * ro @ frame(nn, r.uniform(0, 6.28)).T + pos + off, FF, FM)
    for _ in range(tips * 3):      # leaves inside
        d = r.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); pos = np.array([d[0] * R, d[1] * R, .10 * H + d[2] * .84 * H]) * r.uniform(.60, .86); L = r.uniform(.08, .12); P = leaf_pts(L, L * .19); G.add(P @ frame(d + r.normal(0, .6, 3), r.uniform(0, 6.28)).T + pos, LF, [0] * len(LF))
    o = []
    for i in range(9):
        for j in range(14): ph, th = math.pi * .5 * i / 8, 2 * math.pi * j / 14; o.append((math.sin(ph) * math.cos(th) * R * .66, math.sin(ph) * math.sin(th) * R * .66, math.cos(ph) * H * .66))
    G.add(np.array(o), [(i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j) for i in range(8) for j in range(14)], [3] * 112); return G.build(name, [leaf, pet, mid, core, lf2])
B = [bush("ACV_flower_bush_%d" % i, *v) for i, v in enumerate([(.50, .74, 130, .86, 3), (.44, .62, 110, .88, 5), (.58, .90, 165, .82, 8), (.36, .50, 84, .90, 13)])]; print("[flowers] bush faces", [len(m.polygons) for m in B], flush=True)
dg = bpy.context.evaluated_depsgraph_get()
def top(x, y, z=3.0, skip=("ACV_flower", "ACV_grass", "ACV_lantern", "ACV_flame")):      # what lies under this point
    o = Vector((x, y, z))
    for _ in range(12):
        hit, loc, nor, _i, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit: return None
        if ob.name.startswith(skip) or "wood" in ob.name or "bush" in ob.name: o = loc - Vector((0, 0, .002)); continue
        return loc, nor, ob.name
n_ = 0
def put(k, x, y, s=1.0, sink=.03):
    global n_; h = top(x, y); z = h[0].z if h else 0; o = D.objects.new("ACV_flower_b%02d" % n_, B[k]); n_ += 1; col.objects.link(o); o.location = (x, y, z - sink); o.rotation_euler = (rs.uniform(-.05, .05), rs.uniform(-.05, .05), rs.uniform(0, 6.28)); o.scale = (s * rs.uniform(.94, 1.06), s * rs.uniform(.94, 1.06), s)
# in front of the platform, low next to the steps, higher to the outside; then along both sides; then along the path
for sx in (-1, 1):
    for k, x, y, s in ((3, 1.98, 42.82, .95), (1, 2.58, 42.78, .95), (0, 3.28, 42.80, .96), (2, 4.06, 42.92, .92), (0, 4.42, 43.95, 1.0), (1, 4.36, 44.9, 1.05), (2, 4.46, 46.0, .95), (0, 4.40, 47.2, 1.0), (1, 4.42, 48.3, 1.0)): put(k, sx * (x + rs.uniform(-.05, .05)), y + rs.uniform(-.05, .05), s)
    for k, x, y, s in ((3, 1.95, 41.5, .90), (1, 2.05, 40.45, .95), (3, 2.0, 39.45, 1.0), (1, 1.98, 38.55, 1.0), (0, 2.75, 39.9, .9), (0, 2.6, 41.2, .9)) if E("BYPATH", "0") == "1" else (): put(k, sx * (x + rs.uniform(-.07, .07)) + .05, y + rs.uniform(-.1, .1), s)
bl = D.meshes.new("ACV_flower_single"); G = Mesh(); G.add(FP * .030, FF, FM); bl = G.build("ACV_flower_single", [leaf, pet, mid]); put_ = 0; tries = 0; NF = int(E("FALLEN", "90"))
while put_ < NF and tries < NF * 12:      # blossoms that fell or were laid down: more at the sides of the steps than in the middle, never in a heap
    tries += 1; x = rs.choice((-1, 1)) * (.16 + 1.5 * rs.random() ** .6); y = rs.uniform(41.2, 46.7); h = top(x, y)
    if not h or h[1].z < .9 or (abs(x) < .45 and rs.random() < .7): continue
    o = D.objects.new("ACV_flower_f%03d" % put_, bl); col.objects.link(o); o.location = h[0] + Vector((0, 0, .006)); o.rotation_euler = (rs.uniform(-.25, .25) + (math.pi if rs.random() < .15 else 0), rs.uniform(-.25, .25), rs.uniform(0, 6.28)); o.scale = (rs.uniform(.85, 1.1),) * 3; put_ += 1
def string(name, pts, r=.019, step=.024):      # a string of jasmine: small buds, 3 round the thread
    G = Mesh(); P = np.array(pts, float); sg = np.linalg.norm(np.diff(P, axis=0), axis=1); cu = np.r_[0, np.cumsum(sg)]; n = int(cu[-1] / step); ico = D.meshes.new("tmp"); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); IV = np.array([v.co[:] for v in bm.verts]); IF = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    for i in range(n):
        s = (i + .5) * step; c = np.array([np.interp(s, cu, P[:, q]) for q in range(3)]); j = min(len(sg) - 1, int(np.searchsorted(cu, s)) - 1); t = (P[j + 1] - P[j]) / sg[j]; T = frame(t, i * .9)
        for q in range(3): an = q * 2.094; off = T @ np.array([r * math.cos(an), r * math.sin(an), 0]); G.add(IV * np.array([.011, .011, .017]) * rn.uniform(.85, 1.15) @ frame(off + t * .02 + rn.normal(0, .004, 3), 0).T + c + off, IF, [0] * len(IF))
    o = D.objects.new(name, G.build(name, [pet])); col.objects.link(o)
sw = lambda x0, x1, y, z, sag, n=22: [(x0 + (x1 - x0) * i / n, y, z - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
if E("GAR", "1") == "1":
    X = (-1.72, -.58, .58, 1.72)
    for i in range(3): string("ACV_flower_swag%d" % i, sw(X[i], X[i + 1], 44.09, 3.20, .20))
    for i, x in enumerate(X): string("ACV_flower_drop%d" % i, [(x, 44.085, 3.20), (x + .004, 44.085, 3.20 - (.42 if i in (0, 3) else .30))], .022)
    string("ACV_flower_door", sw(-.80, .80, 46.84, 2.70, .15)); [string("ACV_flower_doors%d" % q, [(q * .80, 46.84, 2.70), (q * .805, 46.84, 1.72)], .021) for q in (-1, 1)]
# ------------------------------------------------ the light: 1 colour for the whole day
def curves(i): x = i.animation_data.action; return [c for l in x.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves] if len(getattr(x, "layers", [])) else list(x.fcurves)
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1)); LIT = int(E("LIT", "-60")); F0, F1 = (int(v) for v in E("FADE", "96-300").split("-")); EVE = [float(v) for v in E("EVE", ".281 .402 .462").split()]; EV2 = [float(v) for v in E("EVE2", ".20 .31 .37").split()]
def left(n):      # how much daylight is left at picture n
    if VIEW == "DAY": return (1, 1, 1)
    u = ss((n - F0) / (F1 - F0)); w = ss((n - F1) / (N - F1)); return tuple((e * (1 - w) + e2 * w) + (1 - e) * (1 - u) ** 2.2 * (1 - u * (1 - (.55 + .45 * t))) for e, e2, t in zip(EVE, EV2, (.40, .80, 1.0)))
g = D.node_groups.new("ACV_daylight", "ShaderNodeTree"); g.interface.new_socket("Colour", in_out="OUTPUT", socket_type="NodeSocketColor"); go = g.nodes.new("NodeGroupOutput"); rgb = g.nodes.new("ShaderNodeRGB"); g.links.new(rgb.outputs[0], go.inputs[0]); rgb.outputs[0].default_value = (1, 1, 1, 1)
def dim(t, sock):      # this colour is multiplied with the daylight that is left
    q = t.nodes.new("ShaderNodeGroup"); q.node_tree = g; m_ = t.nodes.new("ShaderNodeMix"); m_.data_type = "RGBA"; m_.blend_type = "MULTIPLY"; m_.inputs[0].default_value = 1; (t.links.new(sock.links[0].from_socket, m_.inputs[6]) if sock.links else setattr(m_.inputs[6], "default_value", sock.default_value)); t.links.new(q.outputs[0], m_.inputs[7]); t.links.new(m_.outputs[2], sock)
n_ = 0
for m in D.materials:
    if m.node_tree: m.node_tree.animation_data_clear() if m.name not in ("ACV_lantern_halo_fl1", "ACV_lantern_halo_fl2") else None
    if m.node_tree and m.name not in ("ACV_flame_hot", "ACV_lantern_halo_fl1", "ACV_lantern_halo_fl2"):
        for q in [q for q in m.node_tree.nodes if q.type == "EMISSION"]: dim(m.node_tree, q.inputs[0]); n_ += 1
# the flowers stand in the same haze as the other plants: they are close, so they need none
w = sc.world.node_tree; w.animation_data_clear(); [dim(w, q.inputs[0]) for q in list(w.nodes) if q.type == "BACKGROUND"]; sun = D.lights["ACV_sun"]; sun.animation_data_clear(); SC = tuple(sun.color); SE = 6.4; sun.energy = SE; KEYS = list(range(1, N + 3, 6)) + [N + 3]
for k in KEYS:
    c = left(k); rgb.outputs[0].default_value = (*c, 1); sun.color = tuple(x * y for x, y in zip(SC, c)); (rgb.outputs[0].keyframe_insert("default_value", frame=k), sun.keyframe_insert("color", frame=k)) if VIEW != "DAY" else None
# ------------------------------------------------ the flame: lit at picture LIT (negative = long before the first picture), then it burns; the 100 pictures of a standing flame, blended into each other where they start again
TR = [D.objects["ACV_flame_drop"], D.objects["ACV_flame_root"], D.lights["ACV_flame_lamp"], D.lights["ACV_flame_lamp_rim"], D.materials["ACV_lantern_halo_fl1"].node_tree, D.materials["ACV_lantern_halo_fl2"].node_tree]; A0, A1, X = 745, 844, 24; LOOP = A1 - A0 + 1 - X; GAIN = float(E("FLAME", "1.1"))
def val(c, n):
    t = n - LIT - 1
    if t < 0: return c.evaluate(268)
    j = (t - 24) % LOOP if t >= 24 else 0; b = c.evaluate(A0 + X + j)
    if t >= 24 and j >= LOOP - X: u = ss((j - (LOOP - X) + 1) / (X + 1)); b = (1 - u) * b + u * c.evaluate(A0 + j - (LOOP - X))      # the next round fades in
    if t < 48: g_ = c.evaluate(min(268 + t, 291)); u = ss((t - 24 + 1) / (X + 1)) if t >= 24 else 0; b = u * b + (1 - u) * g_
    return b
if True:      # the lamp burns from the first picture, by day too (promised to the user on the page of 2 Jan: "The lamp is burning from the start now, it doesn't light up by itself")
    for o in sc.objects:      # the painted ceiling mirrored the flame: a second flame in the air
        if o.name.startswith(("ACV_flame_drop", "ACV_lantern_halo_fl")) or o.name == "ACV_flame_lamp": o.visible_glossy = False
    for i in TR:
        cs = [(c.data_path, c.array_index, [val(c, n) for n in range(1, N + 3)]) for c in curves(i)]; i.animation_data_clear()
        for path, ix, vs in cs:
            gain = GAIN if path in ("energy",) or "default_value" in path else 1
            for n, v in enumerate(vs, 1):
                h_, _, last = path.rpartition("."); tgt = i.path_resolve(h_) if h_ else i; x = getattr(tgt, last)
                if hasattr(x, "__len__"): x[ix] = v; tgt.keyframe_insert(last, index=ix, frame=n)
                else: setattr(tgt, last, v * gain); tgt.keyframe_insert(last, frame=n)
# ------------------------------------------------ the camera
cam = sc.camera; V3 = lambda *v: Vector(v)
if VIEW == "DAY":      # out of the flowers beside the path, up, and there it stands
    K = [(0, V3(1.75, 39.5, .66), V3(.35, 47.0, 1.25), V3(2.2, 42.8, .5)), (.45, V3(1.05, 37.4, 1.02), V3(.10, 47.0, 2.35), V3(1.2, 44.0, .9)), (1, V3(-.15, 34.6, 1.68), V3(0, 47.5, 3.0), V3(0, 46.5, 1.6))]; MC.ride(cam, K, N, 32, float(E("FST", "3.5")), r=.2, end=.95)
else:      # closer and closer, never there; the flowers stay in the picture
    K = [(0, V3(.62, 34.6, .80), V3(.04, 47.0, 1.98), V3(0, 47.4, 1.4)), (1, V3(.42, 37.05, .90), V3(.02, 47.3, 1.92), V3(0, 48.2, 1.4))]; MC.ride(cam, K, N, 38, float(E("FST", "3.2")), r=.12)
    for o in sc.objects:
        if o.name.startswith("ACV_lantern_halo_fl"): print("[temple] halo", o.name, [round(v, 2) for v in o.matrix_world.to_euler()])
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.frame_start, sc.frame_end = 1, N; sc.frame_set(AT); print("[temple]", VIEW, N, "haze colours", n_, "objects", len(col.objects), flush=True)
if OUTB != "-": bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True); print("SAVED", OUTB, flush=True)
if STILL:
    sc.cycles.device = "CPU"; sc.cycles.samples = smp; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = pct; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = STILL; bpy.ops.render.render(write_still=True); print("DONE", STILL, flush=True)
