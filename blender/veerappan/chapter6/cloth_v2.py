"""The Ending S05 and its answer, version 2 (PC, 27 Dec 2026, night). Version 1 looked like a porcelain bulb beside black pellets, and the empty cloth like rubber.
SHOT=EARTH  "At the grave, somebody wraps a handful of earth in a cloth, to take home.": a white hand-woven cotton cloth on the dry shore, a handful of dark earth in it, 2 corners already folded over
SHOT=EMPTY  "Nothing, they said.": the same cloth, the same place, open and empty
The folds are a real cloth simulation (5 times bigger, then scaled down). Nobody, no hands, no name, nothing red.
  SHOT=EARTH FB1_RES=1920x1080 blender -b --factory-startup -y --python cloth_v2.py -- <out.blend> <still.png> <samples> 1"""
import os, sys, time
SHOT = os.environ.get("SHOT", "EARTH"); os.environ.setdefault("FB1_FRAMES", "24"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
from mathutils.bvhtree import BVHTree
ARGS = K.args(); log = lambda *a: print("[cloth]", *a, flush=True); random.seed(20); P.R.seed(20); C.reset(); M = P.materials(); rs = random.Random(20); rn = np.random.default_rng(7)
W, BIG, N_ = .40, 5.0, int(E("GRID", "84")); CX_, CY_ = 0.0, .10; YAW = math.radians(E("YAW", "36")); sc = bpy.context.scene
base = lambda X, Y_: .007 * Q.fbm(X, Y_, .55, 3, 4) + .05 * Q.fbm(X, Y_, 3.2, 2, 8) + .0016 * Q.fbm(X, Y_, .07, 3, 5)
f1 = lambda f, x, y: float(f(np.array([x]), np.array([y]))[0])
# ---------------------------------------------------------------- the shore: dry, cracked earth
ground = Q.photo_grey("ACV_shore_soil", "dry_ground_01", "#4a4339", "#a0957f", (.84, .98), E("GSC", "1.15"), nstr=E("GN", "1.0"))
o1, F1 = C.terrain("ACV_shore_near", -1.3, 1.3, -.9, 2.2, (650, 780), base, ground); C.terrain("ACV_shore_wide", -14, 14, -1.0, 24, (280, 250), lambda X, Y_: base(X, Y_) - .05 * SS((1.25 - np.abs(X)) / .1) * SS((2.15 - Y_) / .1), ground)
# ---------------------------------------------------------------- the cloth
R_, HD = .27, E("HEAP", ".17")      # the handful of earth, 5 times bigger
def sim(kind):
    """returns the settled points (N_ x N_, 3), in the big size, middle at 0,0, floor 0"""
    g = np.linspace(-1, 1, N_); U, V_ = np.meshgrid(g, g); L_ = W * BIG / 2; X, Y_, Z = U * L_, V_ * L_, np.full_like(U, .03)
    if kind == "EMPTY":      # pushed together a little, then dropped: it keeps the wrinkles of having been a bundle
        wob = Q.fbm(U * 1.6 + 3, V_ * 1.6, 1.0, 3, 3); k = E("SQ", ".980"); X, Y_ = X * k + .05 * wob, Y_ * k + .05 * Q.fbm(U * 1.6, V_ * 1.6 + 5, 1.0, 3, 9); rr, aa = np.hypot(U, V_), np.arctan2(V_, U)
        Z = .10 + E("WAV", ".034") * np.sin(2 * np.pi * (1.15 * U + .8 * wob + .2)) * np.sin(2 * np.pi * (.95 * V_ + .6 * wob)) + E("RAY", ".020") * np.cos(7 * aa + 4 * wob) * np.clip(rr * 1.6, 0, 1) * np.exp(-((rr - .55) / .5) ** 2)
    else:      # not like a sheet of paper: soft waves, none under the heap and at the 2 corners that go over
        wob = Q.fbm(U * 1.5 + 7, V_ * 1.5, 1.0, 3, 5); Z += E("WAVE_", ".040") * np.sin(2 * np.pi * (1.05 * U + .7 * wob)) * np.sin(2 * np.pi * (.90 * V_ + .6 * wob + .2)) * SS((np.hypot(X, Y_) - R_) / .30) * SS((np.minimum(np.hypot(U - 1, V_ - 1), np.hypot(U + 1, V_ - 1)) - .12) / .30); Z = np.maximum(Z, .02)
    bm = bmesh.new(); vs = [bm.verts.new((float(a), float(b), float(c))) for a, b, c in zip(X.ravel(), Y_.ravel(), Z.ravel())]; [bm.faces.new((vs[j * N_ + i], vs[j * N_ + i + 1], vs[(j + 1) * N_ + i + 1], vs[(j + 1) * N_ + i])) for j in range(N_ - 1) for i in range(N_ - 1)]
    o = FB.new_obj("sim_cloth", bm, [], smooth=True); bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); fl = bpy.context.object; fl.modifiers.new("c", "COLLISION"); fl.collision.thickness_outer = .006; fl.collision.cloth_friction = 30; tmp = [o, fl]; END = int(E("END", "88"))
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.quality = int(E("SQ1", "5")); s.mass = .25; s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 12; s.bending_stiffness = E("BEND", ".7" if kind == "EARTH" else "2.2"); s.shrink_min = E("SHR", "-.03" if kind == "EARTH" else "0"); s.bending_damping = .8; s.air_damping = 1.6; q = c.collision_settings; q.use_self_collision = True; q.self_distance_min = .010; q.distance_min = .008; q.collision_quality = int(E("SQ2", "2")); c.point_cache.frame_start = 1; c.point_cache.frame_end = END
    if kind == "EARTH":
        pts = np.stack([X.ravel(), Y_.ravel()], 1); corners = [(1, 1), (-1, 1)]; bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, .045)); d = bpy.context.object; d.scale = (R_, R_ * .92, HD); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for v in d.data.vertices: v.co.z = max(0.0, v.co.z)      # flat below: it lies on the cloth
        d.modifiers.new("c", "COLLISION"); d.collision.thickness_outer = .008; d.collision.cloth_friction = 25; tmp.append(d); vg = o.vertex_groups.new(name="pin"); mid = np.where(np.hypot(pts[:, 0], pts[:, 1]) < R_ * .85)[0]; vg.add([int(i) for i in mid], 1.0, "REPLACE")
        o.shape_key_add(name="Basis"); tips = []; dend = (E("D0", "-.02"), E("D1", ".26")); dside = (E("S0", ".16"), E("S1", "-.10")); zend = (E("Z0", ".25"), E("Z1", ".22")); t0 = (4, 20); T_ = 38
        for (cx, cy) in corners: tip = np.where(np.hypot(pts[:, 0] - cx * L_, pts[:, 1] - cy * L_) < .075)[0]; vg.add([int(i) for i in tip], 1.0, "REPLACE"); tips.append(tip)
        s.vertex_group_mass = "pin"; s.pin_stiffness = 1.0; ST_ = 9      # the corners go over in small steps, each step a shape key
        for q_ in range(1, ST_ + 1):
            for n_, tip in enumerate(tips):
                kb = o.shape_key_add(name=f"c{n_}_{q_}", from_mix=False); t = q_ / ST_; e_ = t * t * (3 - 2 * t); r0 = math.hypot(L_, L_); u_ = Vector((corners[n_][0], corners[n_][1], 0)).normalized(); r = r0 + (dend[n_] - r0) * e_; z = .03 + (zend[n_] - .03) * e_ + E("ARC", ".62") * math.sin(math.pi * e_)
                for i in tip: p = Vector((pts[i, 0], pts[i, 1], 0)); w_ = p - u_ * r0; al, side = w_.dot(u_), w_ - u_ * w_.dot(u_); th = math.pi * e_ * .94; kb.data[int(i)].co = u_ * (r + al * math.cos(th)) + side + Vector((-u_.y, u_.x, 0)) * dside[n_] * e_ + Vector((0, 0, z - al * math.sin(th) * .8))
                fr = [t0[n_] + T_ * (q_ - 1) / ST_, t0[n_] + T_ * q_ / ST_, t0[n_] + T_ * (q_ + 1) / ST_]
                for f, v in zip(fr, (0, 1, 0 if q_ < ST_ else 1)): kb.value = v; kb.keyframe_insert("value", frame=f)
        for fc in W3.curves(o.data.shape_keys.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
    t_ = time.time()
    for f in range(1, END + 1):
        sc.frame_set(f)
        if f in (3, 10) or f % 20 == 0: log(kind, "sim frame", f, "of", END, round(time.time() - t_, 1), "s")
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).copy()
    for t in tmp: bpy.data.objects.remove(t)
    sc.frame_set(1); log(kind, "settled: height", round(float(co[:, 2].max()), 3), "spread", np.round(co.min(0), 2), np.round(co.max(0), 2)); return co
co = sim(SHOT) / BIG
def ironed(co, n):      # the simulation buckles in a zigzag, 1 cell wide, like a zip: a few rounds of smoothing take only that out
    q = co.reshape(N_, N_, 3).copy()
    for _ in range(n): a = np.pad(q, ((1, 1), (1, 1), (0, 0)), mode="reflect", reflect_type="odd"); q = q * .5 + (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]) * .125
    return q.reshape(-1, 3)
co = ironed(co, int(E("IRON", "1" if SHOT == "EARTH" else "3"))); c_, s_ = math.cos(YAW), math.sin(YAW); X, Y_ = co[:, 0] * c_ - co[:, 1] * s_ + CX_, co[:, 0] * s_ + co[:, 1] * c_ + CY_; Z = co[:, 2] + base(X, Y_) + .0004; g = np.linspace(-1, 1, N_) * W / 2; UU, VV = np.meshgrid(g, g); UU, VV = UU.ravel(), VV.ravel()
cl = solid("ACV_cloth_white", "#e2ded2", .96); N, L = cl.node_tree.nodes, cl.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord")
def math_(op, a, b=None, c=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def noise(scale, detail=2, mp=(1, 1, 1), off=0):
    m = N.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = mp; m.inputs["Location"].default_value = (off, off, 0); L.new(tc.outputs["UV"], m.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; L.new(m.outputs[0], n.inputs["Vector"]); return n.outputs["Fac"]
# thick and thin threads (hand-woven), a hem, a few pressed fold lines, a little earth where the handful lay
tone = N.new("ShaderNodeMapRange"); tone.inputs[1].default_value = .30; tone.inputs[2].default_value = .70; tone.inputs[3].default_value = .80; tone.inputs[4].default_value = 1.06; L.new(math_("MULTIPLY_ADD", math_("ADD", noise(1, 3, (26, 1500, 1)), noise(1, 3, (1500, 26, 1), 3)), .5, 0.0), tone.inputs[0])
sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0]); au, av = (math_("ABSOLUTE", sp.outputs[i]) for i in (0, 1)); ed = math_("SUBTRACT", W / 4, math_("MAXIMUM", au, av)); hem = math_("LESS_THAN", ed, .0036); st = math_("MULTIPLY", math_("LESS_THAN", math_("ABSOLUTE", math_("SUBTRACT", ed, .0036)), .00030), 1.0)      # UV = metres x .5
ds = N.new("ShaderNodeMapRange"); ds.interpolation_type = "SMOOTHSTEP"; rr = math_("SQRT", math_("ADD", math_("MULTIPLY", sp.outputs[0], sp.outputs[0]), math_("MULTIPLY", sp.outputs[1], sp.outputs[1]))); L.new(math_("MULTIPLY_ADD", noise(70, 5), .030, rr), ds.inputs[0]); ds.inputs[1].default_value = .030; ds.inputs[2].default_value = .062; ds.inputs[3].default_value = E("STAIN", ".55" if SHOT == "EARTH" else ".40"); ds.inputs[4].default_value = 0.0
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.76, .73, .64, 1); mx.inputs[7].default_value = (.30, .235, .165, 1); L.new(ds.outputs[0], mx.inputs[0]); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; L.new(mx.outputs[2], vm.inputs[0]); L.new(math_("MULTIPLY", tone.outputs[0], math_("SUBTRACT", 1.0, math_("MULTIPLY", st, .22))), vm.inputs["Scale"]); L.new(vm.outputs[0], B.inputs["Base Color"])
weave(cl, E("PITCH", ".00090"), E("DEPTH", ".00024"), .16); bw = next(n for n in N if n.type == "BUMP"); b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 1.0; b2.inputs["Distance"].default_value = .0011; fold = math_("ADD", *(math_("SUBTRACT", 1.0, math_("SMOOTH_MIN", math_("MULTIPLY", math_("ABSOLUTE", math_("SUBTRACT", a, .050)), 900), 1.0, .3)) for a in (au, av))); L.new(math_("ADD", math_("MULTIPLY", hem, .55), math_("ADD", math_("MULTIPLY", fold, .40), math_("MULTIPLY", noise(26, 4), .55))), b2.inputs["Height"]); L.new(b2.outputs[0], bw.inputs["Normal"])
if "Sheen Weight" in B.inputs: B.inputs["Sheen Weight"].default_value = .25
bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); vs = [bm.verts.new((float(a), float(b), float(c))) for a, b, c in zip(X, Y_, Z)]
for j in range(N_ - 1):
    for i in range(N_ - 1):
        ix = (j * N_ + i, j * N_ + i + 1, (j + 1) * N_ + i + 1, (j + 1) * N_ + i); f = bm.faces.new([vs[k] for k in ix])
        for lp, k in zip(f.loops, ix): lp[uv].uv = (UU[k] * .5, VV[k] * .5)
cloth = FB.new_obj("ACV_cloth_open", bm, [cl], smooth=True); so = cloth.modifiers.new("t", "SOLIDIFY"); so.thickness = .0010; so.offset = 1; ss = cloth.modifiers.new("s", "SUBSURF"); ss.levels = 1; ss.levels, ss.render_levels = 2, 3
# ---------------------------------------------------------------- the earth: a loose heap, small clods, crumbs, a few grains that fell beside
soil = Q.photo_grey("ACV_mound_earth", "gravelly_sand", "#2b2219", "#77624b", (.90, .99), 5.5, nstr=1.0)
def clod(seed, sub=2):      # a small angular lump
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); r_ = np.random.default_rng(seed); p = np.array([v.co for v in b.verts]); n = Q.fbm(p[:, 0] * 1.3 + seed * 3.1, p[:, 1] * 1.3 + p[:, 2] * 1.7, 1.0, 3, seed); p = p * (1 + .42 * n[:, None]) * np.array([1, r_.uniform(.7, .95), r_.uniform(.55, .85)]); f = np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); return p, f
PR = [clod(i) for i in range(8)]
def lumps(name, P_, R0, mat):
    VV_, FF_, k = [], [], 0
    for (x, y, z), r in zip(P_, R0):
        p, f = PR[rs.randrange(len(PR))]; a, t = rs.uniform(0, 6.28), rs.gauss(0, .5); ca, sa, ct, st_ = math.cos(a), math.sin(a), math.cos(t), math.sin(t); M_ = np.array([[ca, -sa * ct, sa * st_], [sa, ca * ct, -ca * st_], [0, st_, ct]]); VV_.append(p @ M_.T * r + np.array([x, y, z])); FF_.append(f + k); k += len(p)
    o = K.mesh(name, [tuple(map(float, v)) for v in np.concatenate(VV_)], [tuple(map(int, v)) for v in np.concatenate(FF_)], mat, smooth=False); C.uv_metres(o); return o
if SHOT == "EARTH":
    na, nr = 260, 90; RD, HH = R_ / BIG, HD / BIG; V, F_ = [], []; a, r = np.meshgrid(np.linspace(0, 2 * np.pi, na, endpoint=False), np.linspace(0, 1, nr)); wob = 1 + .10 * np.sin(2 * a + 1) + .06 * np.sin(5 * a + 2); hx, hy = r * RD * 1.03 * wob * np.cos(a), r * RD * .97 * wob * np.sin(a); hz = HH * np.clip(1 - r ** 2.0, 0, 1) ** .85 * (1 + .20 * Q.fbm(hx, hy, .030, 3, 4)) + (.0042 * Q.fbm(hx, hy, .0085, 3, 5) + .0020 * Q.fbm(hx, hy, .0032, 2, 6)) * np.clip((1 - r) * 5, 0, 1)
    wx, wy = hx * c_ - hy * s_ + CX_, hx * s_ + hy * c_ + CY_; wz = hz + base(wx, wy) + .0075 - .004 * r; V = np.stack([wx, wy, wz], -1).reshape(-1, 3); F_ = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)]; heap = K.mesh("ACV_mound_heap", [tuple(map(float, v)) for v in V], F_, soil, smooth=True); C.uv_metres(heap)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); trees = [BVHTree.FromObject(o, dg) for o in ([cloth, heap] if SHOT == "EARTH" else [cloth])]
def top(x, y):
    zs = [h[0].z for t in trees for h in [t.ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)))] if h[0] is not None]; return max(zs + [f1(base, x, y)])
def under(x, y): h = trees[-1].ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)))[0]; return h.z if h else None      # the heap, also below a fold
P_, R0 = [], []
if SHOT == "EARTH":
    for i in range(2300):      # on the heap, out to its very edge (else the rim is smooth, like wet mud)
        a, d = rs.uniform(0, 6.28), RD * math.sqrt(rs.random()) * 1.20; x, y = CX_ + d * math.cos(a), CY_ + d * math.sin(a); z = under(x, y); r = min(.0062, .0008 + rs.expovariate(1 / .00115))
        if z is not None: P_.append((x, y, z + r * .18)); R0.append(r)
    for i in range(1500):      # the rim itself, crumb beside crumb
        a = rs.uniform(0, 6.28); d = RD * (1.03 * (1 + .10 * math.sin(2 * a + 1) + .06 * math.sin(5 * a + 2)) + rs.gauss(-.02, .045)); lx, ly = d * math.cos(a), d * .97 / 1.03 * math.sin(a); x, y = lx * c_ - ly * s_ + CX_, lx * s_ + ly * c_ + CY_; r = min(.0042, .0007 + rs.expovariate(1 / .00095)); P_.append((x, y, top(x, y) + r * .25)); R0.append(r)
    for i in range(650):      # rolled down, on the cloth round it
        a, d = rs.uniform(0, 6.28), RD * (1.0 + abs(rs.gauss(0, .30))); x, y = CX_ + d * math.cos(a), CY_ + d * math.sin(a); r = min(.0034, .0005 + rs.expovariate(1 / .00060)); P_.append((x, y, top(x, y) + r * .35)); R0.append(r)
    for i in range(240):      # and a few that fell beside the cloth
        a, d = rs.gauss(-.35, .30), rs.gauss(.27, .035); x, y = CX_ + d * math.cos(a), CY_ + d * math.sin(a); r = min(.0045, .0006 + rs.expovariate(1 / .0009)); P_.append((x, y, top(x, y) + r * .3)); R0.append(r)
else:
    for i in range(int(E("LEFT", "46"))): a, d = rs.uniform(0, 6.28), abs(rs.gauss(0, .040)); x, y = CX_ + d * math.cos(a), CY_ + d * math.sin(a); r = min(.0016, .0004 + rs.expovariate(1 / .00035)); P_.append((x, y, top(x, y) + r * .35)); R0.append(r)      # a few grains
lumps("ACV_mound_crumbs", P_, R0, soil)
gst = Q.photo_grey("ACV_shore_stone", "concrete_wall_006", "#4c473d", "#968d7a", (.70, .95), .8, nstr=.8); PG, RG = [], []
for i in range(420):      # loose bits of the ground itself
    x, y = rs.uniform(-1.1, 1.1), rs.uniform(-.45, 1.9); r = min(.017, .0015 + rs.expovariate(1 / .0026))
    if max(abs((x - CX_) * c_ + (y - CY_) * s_), abs(-(x - CX_) * s_ + (y - CY_) * c_)) > W / 2 + .02: PG.append((x, y, f1(base, x, y) + r * .25)); RG.append(r)
lumps("ACV_shore_bits", PG, RG, gst); log("crumbs", len(P_), "bits", len(PG))
# ---------------------------------------------------------------- light and camera: as in version 1, the sun a little lower and harder, so folds and threads show
m = mood("dawn", low=(.62, .64, .60), top=(.30, .37, .39), soft=.4, sky=E("SKY", ".55"), sun=E("SUN", "2.7"), el=E("EL", "21"), az=E("AZ", "-66"), ang=E("ANG", "3.5"), col=(1.0, .89, .74), a0=30, a1=120, am=.8, mist=.9, exp=E("EXP", ".72"))
cam = fly([(0, (E("CX", ".04"), E("CY", "-.64"), E("CZ", ".49")), (E("TX", ".015"), E("TY", ".058"), E("TZ", ".010")), (0, 0, .03))], E("LENS", "46"), E("FST", "6.3"))
done(m, ["ACV_cloth", "ACV_mound"], [], ["ACV_stream"], ARGS, log, sat=.18, ssat=E("SSAT", ".55"), leaves=(.25, .9))
