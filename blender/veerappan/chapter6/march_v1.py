"""CH06 S24 + S25: the march of 1982 (PC, 27 Dec 2026). Until now 12.6 seconds of an empty field with a microphone and 5.5 of a closed cinema; user, 27 Dec, 19:22: "consider how I might ask you to change things. So you do them early."
What the voice says (silent test v4, chapter time) and what we see, in 1 shot:
  231.2  "That's not a small thing to ask here."                                              feet on a town road at dusk; we walk with them
  235.9  "In 1982, Karnataka was on the streets for Kannada, and its place in schools."       up, past the backs and a few plain flags
  243.8  "It got huge when 1 man joined. Rajkumar."                                           the man in gold comes in from the left; the street lamps come on one after another, away from us, and under each of them walk hundreds more
Demonstrations, meetings and processions in several districts are in the records of Parliament (July 1982). It is an evening walk: no fire, no stick, no word on a flag, no party colour, no real street (and not the shut street of 1991 that follows). Everybody is seen from behind.
How the crowd works: 3 of our men, made lighter, plain and mirrored, each with his own walk in 4 phases = 24 walkers on the spot; geometry nodes put them on some 3,000 points, and the points move on together. The nearest 5 metres: only men in trousers, with more detail (a long cloth seen from close by shows where the foot was cut off it; and the man with his hand at his shoulder looked as if he was on the phone). 1 second spare at both ends.
  blender -b --factory-startup -y --python march_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ["FB1_FRAMES"] = "482"
HERE = os.path.dirname(os.path.abspath(__file__)); V_ = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(V_, "chapter7"), os.path.join(V_, "figures")]
from wood6 import *
import people3d as PP, walk3d as W, ch07_cam as MV, gait_human as GH
from borrow import borrow
from mathutils.kdtree import KDTree
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[march]", *a, flush=True); rs = random.Random(1982); C.reset(); M = P.materials(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES
borrow("chapter6/town_v1.py", "corrugated bake_node", globals()); borrow("figures/move_people_v1.py", "body only_him", globals())
CV = E("CV", ".85"); off = lambda f: CV * (f - 1) / 24      # the crowd walks .85 metres a second: a slow, close march
RW, FX, BW, YEND = 6.4, 8.5, 4.3, 236
# ---------------------------------------------------------------- the street: tar, low pavements, closed shops with a floor above, a few lit windows
road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#33373a", "#565b59", (.55, .85), .6); side_dust(road, 4.2, 6.5, "#6b675c"); C.plane("ACV_road", -RW - .1, RW + .1, -40, 420, 0, road, 1, 1); pav = Q.photo_grey("ACV_pave", "concrete_floor_worn_001", "#55544d", "#85827a", (.75, .95), .5, nstr=.6); soil = Q.photo_grey("ACV_ground", "gravelly_sand", "#3c3b34", "#605d52", (.8, .97), .5, nstr=.6); C.plane("ACV_ground", -120, 120, -60, 480, -.06, soil, 1, 1)
for s in (-1, 1): C.box(f"ACV_pavement{s}", (s * (RW + 1.05), 180, .07), (2.1, 440, .18), pav, .02)
tones = [("painted_plaster_wall", "#77736a", "#aaa599"), ("white_plaster_02", "#8b877b", "#c0bbae"), ("beige_wall_001", "#6d685d", "#a29b8c"), ("concrete_wall_008", "#66645d", "#94908a")]; walls = [Q.photo_grey(f"ACV_shop_wall{i}", s, a, b, (.8, .96), .6, nstr=.5) for i, (s, a, b) in enumerate(tones)]; [Q.rain(w, amt=.5, wide=.5, speck=.12) for w in walls]
steel = [solid(f"ACV_shutter{i}", h, .45, .5) for i, h in enumerate(("#6f7675", "#5b6261", "#7f837e"))]; tin = Q.photo_grey("ACV_tin", "concrete_wall_006", "#565b58", "#838884", (.45, .8), .6, nstr=.3); iron = solid("ACV_iron", "#33383a", .6, .5); trim = Q.photo_grey("ACV_shop_trim", "concrete_wall_006", "#66645c", "#969289", (.8, .95), .7, nstr=.5); dark = solid("ACV_shop_dark", "#101413", .7); lit, lst = glow("ACV_win_lit", (1.0, .56, .22), E("WIN", "1.5"))
def bay(i, side, k):
    """1 shop: shutter, blank board, tin awning, a floor above"""
    r = random.Random(1000 * (side + 2) + k); y = -14 + BW * k + BW / 2; Mb = at(side * FX, y, .16, math.radians(90 if side < 0 else -90)); nm = f"ACV_shop_{i}"; w = walls[(k // 3 + (2 if side > 0 else 0) + k // 7) % 4]; gk = (k + (1 if side > 0 else 0)) // 2; rg = random.Random(77 * (side + 2) + gk); fl = rg.choice((1, 1, 2, 1, 2)); up = rg.uniform(-.25, .55); near = k < 18; Mb = Mb @ at(0, rg.uniform(-.05, .45), 0); it = [((-BW / 2 + .24, .25, 1.65), (.48, .5, 3.3)), ((BW / 2 - .24, .25, 1.65), (.48, .5, 3.3)), ((0, .25, 3.02), (BW, .5, .56)), ((0, 4.5, 1.65), (BW, 8.0, 3.3))]; zt = 3.3; tr = []; wi = []
    for q in range(fl):
        z = zt + 3.1 * q; it += [((0, .25, z + .45), (BW, .5, .9)), ((0, .25, z + 2.70), (BW, .5, .8)), ((-BW / 2 + .42, .25, z + 1.6), (.84, .5, 1.4)), ((BW / 2 - .42, .25, z + 1.6), (.84, .5, 1.4)), ((0, .25, z + 1.6), (.52, .5, 1.4)), ((0, 4.6, z + 1.55), (BW, 8.0, 3.1))]; tr += [((0, -.02 - (.28 if q == 0 else 0), z + .02), (BW + .02, .62 + (.5 if q == 0 else 0), .13))]; wi += [(s * 1.05, z + .9) for s in (-1, 1)]
    H_ = zt + 3.1 * fl; it.append(((0, .10, H_ + .40 + up / 2), (BW, .2, .80 + up))); tr.append(((0, -.02, H_ + .84 + up), (BW + .02, .5, .10))); o = Y.boxes(nm, it, w); o.matrix_world = Mb; q = Y.boxes(nm + "_trim", tr, trim); q.matrix_world = Mb
    if near: shutter(nm + "_sh", Mb @ at(0, .16, 0), BW - 1.0, 2.62, steel[r.randrange(3)], iron)
    if near and r.random() < .7: a = corrugated(nm + "_awn", Mb @ at(0, 0, 3.0) @ Matrix.Rotation(math.radians(17), 4, "X"), BW - .1, 1.35, tin)
    if rg.random() < .5: q = Y.boxes(nm + "_rail", [((0, -.50, zt + 1.02), (BW, .06, .07))] + [((-BW / 2 + .16 * j_ + .1, -.50, zt + .55), (.026, .026, .90)) for j_ in range(int(BW / .16))], iron); q.matrix_world = Mb
    for j, (x, z) in enumerate(wi): on = r.random() < E("LIT", ".20"); window(f"{nm}_u{j}", Mb @ at(x, .10, z), 1.05, 1.38, lit if on else dark, trim, bars=5 if near else 0, d=.10)
i = 0
for side in (-1, 1):
    for k in range(int((YEND + 14) / BW)): bay(i, side, k); i += 1
log("shops", i)
TP, LF = woods(.56); T.plant("ACV_wood_march", LF, [(-15.5, 34, 0, 13), (16, 52, 2, 14), (-16, 88, 1, 14), (15.5, 118, 0, 14), (-9, 262, 2, 15), (4, 275, 0, 16), (14, 268, 1, 15), (-20, 270, 0, 15), (25, 262, 2, 14), (-3, 292, 1, 17)], lambda x, y: 0, .2, .05, seed=3); log("trees")
# ---------------------------------------------------------------- the street lamps, left and right in turn, with their wires; the first 3 are on, the others come on when he joins
pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#4a4d49", "#787b75", (.8, .95), .5); LP = [((-1) ** (n + 1), 4.0 + 12.0 * n) for n in range(20)]; ON = 3; T0, DT = E("T0", "334"), E("DT", "5.4"); CY = (.42, 1.0, .90); tops = {-1: [((-7.4, -44, 6.9), 0)], 1: [((7.4, -32, 6.9), 0)]}
def start(f, t):      # an old tube: 2 tries, then it burns
    d = f - t; return 0.0 if d < 0 else (.9 if d < 2 else (.03 if d < 5 else (.8 if d < 6 else (.08 if d < 8 else 1.0))))
for n, (s, y) in enumerate(LP):
    x = s * 7.4; C.cyl(f"ACV_pole_{n}", (x, y, -.2), (x, y, 7.0), .105, pm, seg=12, r2=.075); C.box(f"ACV_lamp_bracket{n}", (x - s * .85, y, 6.52), (1.75, .06, .06), pm, .01); C.box(f"ACV_lamp_fitting{n}", (x - s * 1.55, y, 6.44), (.16, 1.24, .08), pm, .01); tops[s].append(((x, y, 6.9), 0))
    tm = emit(f"ACV_tube_light{n}", "#8affe8", 7.0); C.box(f"ACV_tube_light{n}", (x - s * 1.55, y, 6.38), (.07, 1.18, .06), tm, .015); l = P.area(f"ACV_tube{n}", (x - s * 1.55, y, 6.33), (x - s * 2.3, y, 0), (.10, 1.18), E("TUBE", "380"), CY); l.visible_camera = False; ho, hs = halo(f"st{n}", (x - s * 1.55, y, 6.36), E("HR", "2.6"), E("HALO", ".20"), CY, 2.4); on = [1.0 if n < ON else start(f, T0 + DT * (n - ON)) for f in range(1, FRAMES + 1)]
    if n >= ON: e0, h0, em_ = l.data.energy, hs.inputs[1].default_value, next(q for q in tm.node_tree.nodes if q.type in ("EMISSION", "BSDF_PRINCIPLED")); bake(l.data, "energy", [e0 * v for v in on]); bake_node(hs, [h0 * v for v in on]); si = em_.inputs["Strength" if em_.type == "EMISSION" else "Emission Strength"]; s0 = si.default_value; [(setattr(si, "default_value", s0 * v), si.keyframe_insert("default_value", frame=f + 1)) for f, v in enumerate(on)]
for s in (-1, 1): wires(f"ACV_wires{s}", tops[s] + [((s * 7.4, 262, 6.9), 0)], solid("ACV_wire", "#0f1212", .6), .55, r=.008, side=(-.2, .2))
log("recolour", RC.recolour(subjects=[], warm=[], warm_emit=["ACV_win"], sat=.12, support_dim=.95, keep=["ACV_tube", "ACV_sun", "ACV_star", "ACV_win", "ACV_lantern"])); P.grey_leaves(.2, .8)
# ---------------------------------------------------------------- the crowd: 4 men x 5 phases, lighter copies that walk on the spot
col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); PP.LOOKS["plain"] = ((.44, .45, .42), .72, E("PLAIN", ".80"), .0, .85); pc = bpy.data.collections.new("ACV_crowd_protos"); KINDS = (("man-trousers", 1.68, .5, True), ("man-trousers", 1.68, .16, False), ("man-lungi", 1.65, .16, False), ("man-dhoti", 1.70, .16, False)); NP_ = 4; HT = []; NEAR_ = []; CLOSE = E("CLOSE", "4.9")
def tone(m, lo, hi):
    """every man of the crowd gets his own light or dark clothes"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(q for q in N if q.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; oi = N.new("ShaderNodeObjectInfo"); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = lo; mr.inputs[4].default_value = hi; pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.4; L.new(oi.outputs["Random"], pw.inputs[0]); L.new(pw.outputs[0], mr.inputs[0]); v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(bc.links[0].from_socket, v.inputs[0]); L.new(mr.outputs[0], v.inputs["Scale"]); L.new(v.outputs[0], bc)
def light_copy(kind, H, ratio):
    """1 man: his 24 poses, moved over to a mesh with a tenth of the points"""
    f = PP.person("ACV_tmp", kind, 1.0, False, col); PP.look(f, "plain"); o = body(f); mats = [s.material for s in o.material_slots]; [tone(m, .28, 1.75) for m in mats]; way = W.MEN[kind]["way"]; stride = round(GH.stride_for(CV, H), 2); src = W.ready(kind, o.data, way == "cloth"); Po = W.bake(kind, src, way, stride)
    t = bpy.data.objects.new("ACV_tmp2", src.copy()); col.objects.link(t); md = t.modifiers.new("d", "DECIMATE"); md.ratio = ratio; dm = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = len(src.vertices); a = np.empty(n * 3, np.float32); src.vertices.foreach_get("co", a); a = a.reshape(-1, 3); kd = KDTree(n); [kd.insert(v, j) for j, v in enumerate(a)]; kd.balance(); q = np.empty(len(dm.vertices) * 3, np.float32); dm.vertices.foreach_get("co", q); q = q.reshape(-1, 3); ix = np.array([kd.find(v)[1] for v in q]); PO = [Po[j][ix] + (q - a[ix]) for j in range(W.POSES)]
    dm.materials.clear(); [dm.materials.append(m) for m in mats]; [setattr(p, "use_smooth", True) for p in dm.polygons]; [bpy.data.objects.remove(x) for x in list(f.children_recursive) + [f, t]]; log(kind, n, "->", len(dm.vertices), "points, stride", stride); return dm, PO, stride * H * 24 / CV
def on_the_spot(name, dm, PO, cyc, phase, mirror=False):
    o = bpy.data.objects.new(name, dm.copy()); pc.objects.link(o); sg = np.array([-1, 1, 1] if mirror else [1, 1, 1], np.float32)
    if mirror: q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); o.data.vertices.foreach_set("co", (q.reshape(-1, 3) * sg).ravel()); o.data.flip_normals()
    o.shape_key_add(name="rest", from_mix=False)
    for j in range(W.POSES + 1): o.shape_key_add(name=f"p{j:02d}", from_mix=False).data.foreach_set("co", (PO[j % W.POSES] * sg).astype(np.float32).ravel())
    KE = o.data.shape_keys; KE.use_relative = False; [setattr(kb, "interpolation", "KEY_LINEAR") for kb in KE.key_blocks]; t = [kb.frame for kb in KE.key_blocks]; s = 1 - phase * cyc
    for j in range(math.ceil((FRAMES + 10 - s) / cyc) + 1):
        for f, v in ((s + j * cyc, t[1]), (s + (j + 1) * cyc - .05, t[-1])): KE.eval_time = v; KE.keyframe_insert("eval_time", frame=f)
    c = W.curves(KE.animation_data.action)[0]; [setattr(k, "interpolation", "LINEAR") for k in c.keyframe_points]; [setattr(k, "interpolation", "CONSTANT") for k in list(c.keyframe_points)[1::2]]; return o
j = 0
for kind, H, ratio, near in KINDS:
    dm, PO, cyc = light_copy(kind, H, ratio)
    for p in range(NP_ * 2): on_the_spot(f"p{j:02d}", dm, PO, cyc, (p / 2 + .13 * j) / NP_ % 1, p % 2 == 1); HT.append(H); NEAR_.append(near); j += 1
# ---------------------------------------------------------------- the man in gold: out of the crowd at the left, into the middle, on with them
JOIN, YJ = 404, E("YJ", "6.9"); GS = 1.06; wx = lambda y: .12 - 4.9 * (1 - float(SS((y - (YJ + off(JOIN) - 8.2)) / 8.2)))
def line(y0):
    ys = y0 + np.arange(0, GS * (FRAMES + 10) / 24 * 1.2 + 2, .02); xs = np.array([wx(y) for y in ys]); ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]); return lambda f: (float(np.interp(GS * (f - 1) / 24, ln, xs)), float(np.interp(GS * (f - 1) / 24, ln, ys)))
lo_, hi_ = -20.0, 20.0
for _ in range(40): mid = (lo_ + hi_) / 2; lo_, hi_ = (mid, hi_) if line(mid)(JOIN)[1] < YJ + off(JOIN) else (lo_, mid)
yg = (lo_ + hi_) / 2; pg = line(yg); gm = PP.person("ACV_gold_man", os.environ.get("GKIND", "man-dhoti"), 1.72, False, col); PP.LOOKS["gold"] = (PP.LOOKS["gold"][0], .90, PP.LOOKS["gold"][2], .06, .86); PP.look(gm, "gold"); gm.location = (wx(yg), yg, 0); W.walk(gm, start=(wx(yg), yg), frames=(1, FRAMES + 8), phase=.2, speed=GS, ground=lambda x, y: 0.0, path=wx); only_him(gm, "gold_back", (.7, -2.4, 3.0), E("GOLD", "17"), .7, (1.0, .66, .32)); gl = P.point("ACV_gold_pool", (0, 0, 0), E("POOL", "16"), .35); gl.data.color = (1.0, .56, .20); gl.parent = gm; gl.location = (0, -.15, 2.35); gl.visible_camera = gl.visible_glossy = False; log("the man in gold, seen from the crowd:", [(f, round(pg(f)[0], 1), round(pg(f)[1] - off(f), 1)) for f in (1, 200, 260, 300, 326, 350, 380, 404, 440, 482)])
gp = np.array([(pg(f)[0], pg(f)[1] - off(f)) for f in range(1, FRAMES + 1, 3)])
# ---------------------------------------------------------------- where everybody walks (seen from the moving crowd); free: our way in the middle, his way in from the left
pts = []; y = -16.0
while y < 226:
    d = 1.12 if y < 10 else 1.0; x = -RW + .5 + rs.uniform(0, .5)
    while x < RW - .35:
        px, py = x + rs.uniform(-.17, .17), y + rs.uniform(-.26, .26)
        if rs.random() < (.93 if y > 8 else .86) and not (abs(px) < .82 and -3.2 < py < YJ + 1.2) and not (abs(px) < 1.15 and -1.4 < py < 1.5) and np.hypot(gp[:, 0] - px, gp[:, 1] - py).min() > .66: pts.append((px, py))
        x += (.92 if y < 10 else .80) * rs.uniform(.86, 1.16)
    y += d
X, Y_ = (np.array(v, np.float32) for v in zip(*pts)); nr = np.random.default_rng(82); ia, ib = (np.array([k for k, v in enumerate(NEAR_) if v == w]) for w in (True, False)); KD = np.where(Y_ < CLOSE, ia[nr.integers(0, len(ia), len(X))], ib[nr.integers(0, len(ib), len(X))]); HS = np.array(HT)[KD] * nr.uniform(.965, 1.035, len(X)); RO = np.radians(nr.normal(0, 2.0, len(X))); crowd = C.scatter("ACV_crowd", pc, X, Y_, KD.astype(np.int32), HS.astype(np.float32), RO.astype(np.float32)); log("people:", len(X))
# plain flags, a few in every hundred; the cloth waves behind the pole
fc = bpy.data.collections.new("ACV_flag_protos"); wood = solid("ACV_flagpole", "#6d6452", .7); cm = [weave(solid(f"ACV_flagcloth{i}", c, .95), .004, .0005, .2) for i, c in enumerate(("#7d7b72", "#5f5e57", "#6e6c63"))]
for q in range(6):
    r = random.Random(q); nx_, nz_ = 40, 18; W0, H0 = r.uniform(.88, 1.05), r.uniform(.54, .62); V = [(0, 0, 0)] * (nx_ * nz_); F_ = [(a * nz_ + b, a * nz_ + b + 1, (a + 1) * nz_ + b + 1, (a + 1) * nz_ + b) for a in range(nx_ - 1) for b in range(nz_ - 1)]; tl = math.radians(r.uniform(3, 10)); hp = r.uniform(2.75, 3.15)
    def cloth(t):
        out = []
        for a in range(nx_):
            for b in range(nz_): u, v = a / (nx_ - 1), b / (nz_ - 1); w_ = u ** .7 * (.080 * math.sin(7.5 * u - 2 * math.pi * t + 1.1 * v + q) + .045 * math.sin(14 * u + 2.2 * v - 4 * math.pi * t + 2 + q) + .016 * math.sin(26 * u - 3 * v - 6 * math.pi * t)); out.append((.012 + W0 * u * (1 - .10 * u), -.10 * u + 1.5 * w_, -H0 * v - .20 * u * u - .035 * math.sin(6 * u - 2 * math.pi * t)))      # it flies to the side, in the evening wind
        return np.array(out, np.float32)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=.016, radius2=.012, depth=hp - .85); bmesh.ops.translate(bm, vec=(0, 0, .85 + (hp - .85) / 2), verts=bm.verts[:]); n0 = len(bm.verts); vs = [bm.verts.new(p) for p in V]; bm.verts.ensure_lookup_table(); [setattr(bm.faces.new([vs[a] for a in f]), "material_index", 1) for f in F_]; me = bpy.data.meshes.new(f"f{q}"); bm.to_mesh(me); bm.free(); me.materials.append(wood); me.materials.append(cm[q % 3]); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new(f"f{q}", me); fc.objects.link(o); base = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", base); base = base.reshape(-1, 3); o.shape_key_add(name="rest", from_mix=False); T_ = 16
    def pose(t): p = base.copy(); p[n0:] = cloth(t) + np.array([0, 0, hp - .03]); z = p[:, 2] - 1.0; p[:, 1] += z * math.sin(tl); return p
    for a in range(T_ + 1): o.shape_key_add(name=f"w{a:02d}", from_mix=False).data.foreach_set("co", pose(a / T_).ravel())
    KE = me.shape_keys; KE.use_relative = False; t = [kb.frame for kb in KE.key_blocks]; [setattr(kb, "interpolation", "KEY_LINEAR") for kb in KE.key_blocks]; cy_ = 34 + 3 * q
    for a in range(math.ceil((FRAMES + 40) / cy_) + 1):
        for f, v in ((-20 + a * cy_, t[1]), (-20 + (a + 1) * cy_ - .05, t[-1])): KE.eval_time = v; KE.keyframe_insert("eval_time", frame=f)
    c = W.curves(KE.animation_data.action)[0]; [setattr(k, "interpolation", "LINEAR") for k in c.keyframe_points]; [setattr(k, "interpolation", "CONSTANT") for k in list(c.keyframe_points)[1::2]]
sel = np.where((nr.random(len(X)) < E("FLAGS", ".020")) & ~((np.abs(X) < 2.2) & (Y_ < 16)))[0]; near_ = [q for q in range(len(X)) if (2.4 < abs(X[q]) < 3.6 and 8 < Y_[q] < 13)][:2]; sel = np.unique(np.concatenate([sel, near_])).astype(int); flags = C.scatter("ACV_flags", fc, X[sel] + .20, Y_[sel] + .14, nr.integers(0, 6, len(sel)).astype(np.int32), np.ones(len(sel), np.float32), np.radians(nr.normal(0, 7, len(sel))).astype(np.float32)); log("flags:", len(sel))
walk_ = bpy.data.objects.new("ACV_walk", None); C.col().objects.link(walk_)
for o in (crowd, flags, walk_):
    for f in (1, FRAMES): o.location.y = off(f); o.keyframe_insert("location", index=1, frame=f)
    for c in W.curves(o.animation_data.action): [setattr(k, "interpolation", "LINEAR") for k in c.keyframe_points]; c.extrapolation = "LINEAR"
for m in bpy.data.materials:      # dry evening: no wet shine on hair and shoulders
    if m.name.startswith("PPL_") and m.use_nodes:
        B = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        for k in ("Roughness", "Specular IOR Level", "Coat Weight") if B else ():
            i = B.inputs[k]
            if i.links and i.links[0].from_node.type == "MAP_RANGE": q = i.links[0].from_node.inputs; q[3].default_value, q[4].default_value = {"Roughness": (.92, .90), "Specular IOR Level": (.22, 0), "Coat Weight": (0, 0)}[k]
            elif not i.links and k != "Roughness": i.default_value = {"Specular IOR Level": .22, "Coat Weight": 0}[k]
# ---------------------------------------------------------------- the last light at the end of the street, mist by distance
LOW, TOP_ = (E("LR", ".225"), E("LG", ".285"), E("LB", ".265")), (.030, .062, .072); SK = E("SKY", ".50"); Q.sky(TOP_, LOW, SK, E("SOFT", ".30")); s_ = Q.sun(E("SUN", ".40"), 34, E("AZ", "0"), 60, (.86, .92, .90)); s_.visible_glossy = False
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_star", "ACV_tube"))], E("A0", "14"), E("A1", "250"), E("AM", ".90"), tuple(v * E("MIST", ".74") for v in LOW), SK)
# ---------------------------------------------------------------- the camera goes along with the crowd: feet, backs, heads, everybody
TK = lambda f: (f - 1) / (FRAMES - 1); cam = MV.path(FRAMES, [(TK(f), p, q, fo, 0, ln) for f, p, q, fo, ln in (
    (1, (.02, -1.05, .40), (.06, 3.0, .36), (.7, 2.2, .3), 32), (90, (.02, -1.0, .46), (.05, 3.2, .50), (.7, 2.3, .4), 32), (190, (.05, -1.1, .95), (.03, 4.2, 1.02), (.7, 3.0, 1.0), 32), (270, (.10, -1.4, 1.62), (.02, 6.0, 1.42), (0, 5.0, 1.3), 32), (334, (.14, -1.9, 2.25), (-.35, 7.0, 1.42), (-1.2, 6.8, 1.3), 32), (400, (.14, -3.6, 4.2), (.0, 13, 1.0), (.1, 7.0, 1.3), 31), (458, (.05, -6.2, 6.8), (.0, 23.5, .9), (.1, 7.6, 1.2), 30), (482, (.02, -6.9, 7.5), (.0, 25.5, .9), (.1, 7.8, 1.2), 30))], fstop=E("FSTOP", "4.0"), clip=.05, at=TK); cam.parent = walk_; face(cam)
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".80"), log)
