"""CH04_S12, the stream (PC, 26 Dec 2026). "And Rajkumar? ... He bathes." Early morning in the forest: shallow water over round stones, 1 big tree, a white cloth on a low branch, moving a little. Nobody in the picture.
Our reading: where the camp was on this trip isn't known, so no pin and no name. Look: low-poly, minimal, real textures, leaves half green, 1 warm light: the low sun on the cloth.
  FB1_FRAMES=384 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch04_s12_stream_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); os.environ.setdefault("FB1_GLOSS", "0.02"); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T, walk3d as W3
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[stream]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(12)
C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); rs = random.Random(12)
# ---------------------------------------------------------------- land: the stream comes towards us from the mist, a bend, low banks
cx = lambda y: 1.55 + 1.15 * np.sin(np.asarray(y, float) * .165 - .5) + .30 * np.sin(np.asarray(y, float) * .47) + .055 * np.asarray(y, float); WL = -.34
def H(X, Y):
    d = np.abs(X - cx(Y)); w = 1.75 + .35 * np.sin(Y * .6 + 1) + .30 * np.sin(Y * .23); bed = -.30 * (1 - SS((d - w * .55) / (w * .75))) - .34 * (1 - SS((d - w) / 1.5)); hill = np.clip((d - 6) / 55, 0, 1) ** 1.1 * 24 * SS((Y + 6) / 20)
    return bed + hill + .10 * Q.fbm(X, Y, 3.2, 3, 4) * SS((d - w) / 1.6) + .55 * Q.fbm(X, Y, 15, 2, 6) * SS((d - 4) / 7) + .05 * Q.fbm(X, Y, .8, 3, 7) * SS((d - 1) / 1.5) + .02 * Q.fbm(X, Y, .35, 2, 9)
bank = photo_grey("ACV_bank_sand", "gravelly_sand", "#4d483c", "#8c8372", (.72, .95), .40, nstr=.7); soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#3a3b2f", "#6f6a55", (.9, 1), .42, nstr=.5)
near, FN = C.terrain("ACV_bank", -9, 12, -6, 30, (520, 860), H, bank); land, FL = C.terrain("ACV_forest_floor", -70, 80, -20, 120, (760, 720), lambda X, Y: H(X, Y) - .02, soil)
v_ = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3).astype(float); d_ = np.abs(v_[:, 0] - cx(v_[:, 1])) + .7 * Q.fbm(v_[:, 0], v_[:, 1], 2.1, 3, 21); near.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", (1 - SS((d_ - 2.9) / 1.5)).astype(np.float32)); near.data.attributes.new("damp", "FLOAT", "POINT").data.foreach_set("value", (1 - SS((v_[:, 2] - WL - .02) / .13)).astype(np.float32))
N, L = bank.node_tree.nodes, bank.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
da = N.new("ShaderNodeAttribute"); da.attribute_name = "damp"; mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[7].default_value = (.36, .37, .37, 1); src = B.inputs["Base Color"].links[0].from_socket; L.new(da.outputs["Fac"], mu.inputs[0]); L.new(src, mu.inputs[6]); L.new(mu.outputs[2], B.inputs["Base Color"])      # wet and dark at the water's edge
at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6; ns.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"])
ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.5; ad.inputs[2].default_value = -.75; L.new(ns.outputs[0], ad.inputs[0]); a2 = N.new("ShaderNodeMath"); L.new(at_.outputs["Fac"], a2.inputs[0]); L.new(ad.outputs[0], a2.inputs[1])
m3 = N.new("ShaderNodeMapRange"); m3.interpolation_type = "SMOOTHSTEP"; m3.inputs[1].default_value = .25; m3.inputs[2].default_value = .75; L.new(a2.outputs[0], m3.inputs[0]); mxs = N.new("ShaderNodeMixShader"); L.new(m3.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(B.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs["Surface"])
gf = lambda x, y: float(C.ground_z(FL, np.array([x]), np.array([y]))[0]); gn = lambda x, y: float(C.ground_z(FN, np.array([x]), np.array([y]))[0]); gz = lambda x, y: gn(x, y) if -8.9 < x < 11.9 and -5.9 < y < 29.9 else gf(x, y)
# ---------------------------------------------------------------- the water: clear and shallow, small ripples that run towards us
wat = bpy.data.materials.new("ACV_stream_water"); wat.use_nodes = True; N, L = wat.node_tree.nodes, wat.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.020, .026, .024, 1); B.inputs["Roughness"].default_value = .06; B.inputs["IOR"].default_value = 1.33; B.inputs["Alpha"].default_value = E("WALPHA", ".62")
tc = N.new("ShaderNodeTexCoord"); hs = []
for sc_, sp, amt, st in ((1.5, .55, 1.0, (1.5, .6, 1)), (4.6, .80, .42, (1.3, .7, 1)), (12, .9, .12, (1.2, .8, 1))):
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = st; L.new(tc.outputs["Object"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 2; L.new(mp.outputs[0], nz.inputs["Vector"])
    for fr, t in ((1, 0), (FRAMES + 2, (FRAMES + 1) / 24)): mp.inputs["Location"].default_value = (0, sp * t * st[1], 0); mp.inputs["Location"].keyframe_insert("default_value", frame=fr); nz.inputs["W"].default_value = .30 * t; nz.inputs["W"].keyframe_insert("default_value", frame=fr)
    ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = amt; L.new(nz.outputs["Fac"], ml.inputs[0]); hs.append(ml)
for c in W3.curves(wat.node_tree.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
s1 = N.new("ShaderNodeMath"); L.new(hs[0].outputs[0], s1.inputs[0]); L.new(hs[1].outputs[0], s1.inputs[1]); s2 = N.new("ShaderNodeMath"); L.new(s1.outputs[0], s2.inputs[0]); L.new(hs[2].outputs[0], s2.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .040; L.new(s2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
C.plane("ACV_stream_water", -9, 12, -6, 60, WL, wat); log("land")
# ---------------------------------------------------------------- round stones in the water and on the banks
stone = photo_grey("ACV_creek_stone", "concrete_wall_006", "#4b4d49", "#92928a", (.55, .88), .9, nstr=.8); STN = []
for k in range(7):
    r = np.random.default_rng(50 + k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); cut = r.normal(size=(10, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; cd_ = r.uniform(.72, .93, 10)
    for v in bm.verts:
        q = np.array(v.co)
        for c_, d0 in zip(cut, cd_): q = q - c_ * max(0.0, float(c_ @ q) - d0) * .92
        v.co = Vector(q); v.co.z *= .66
    me = bpy.data.meshes.new(f"ACV_stone_{k}"); bm.to_mesh(me); bm.free(); me.materials.append(stone); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); STN.append(me)
def put_stone(x, y, s, sink=.30, zz=None): o = bpy.data.objects.new(f"ACV_stone_{len(bpy.data.objects)}", STN[rs.randrange(7)]); C.col().objects.link(o); o.location = (x, y, (gz(x, y) if zz is None else zz) + s * (.62 - 1.24 * sink)); o.rotation_euler = (rs.uniform(-.12, .12), rs.uniform(-.12, .12), rs.uniform(0, 6.28)); o.scale = (s * rs.uniform(.95, 1.3), s, s * rs.uniform(.85, 1.1))
for dx, y, s in ((-1.75, 2.0, .42), (1.55, 1.4, .36), (.55, 3.6, .30), (-.65, 5.2, .24), (1.9, 4.6, .62), (-1.5, 7.9, .55), (.9, 7.2, .40), (2.3, 8.6, .85), (-.3, 9.8, .34), (-2.2, 11.0, .60), (1.6, 12.4, .70), (.2, 14.0, .42), (-1.6, 15.5, .66), (2.6, 16.5, .80), (-2.5, .1, .30), (2.55, 2.6, .30)): put_stone(float(cx(y)) + dx, y, s, .30)
for i in range(300):
    y = rs.uniform(-3, 27); sd = rs.choice((-1, 1)); put_stone(float(cx(y)) + sd * abs(rs.gauss(1.75, .62)), y, rs.uniform(.045, .17) * (1.6 if i % 11 == 0 else 1), .34)
for i in range(150): y = rs.uniform(-1, 20); put_stone(float(cx(y)) + rs.gauss(0, .9), y, rs.uniform(.05, .13), .35)
# ---------------------------------------------------------------- the big tree with a low branch over the water, and the forest
TP = C.tree_protos(); LF = T.tidy(TP); SL = .60
for o in LF[:5]: [setattr(v, "co", Vector((v.co.x * SL, v.co.y * SL, v.co.z))) for v in o.data.vertices]
bark = LF[0].data.materials[0]; TX, TY = -2.35, 6.3; tz = gz(TX, TY); BR_ = Q.spline([(TX + .05, TY, tz + 1.55), (TX + .75, TY - .45, tz + 2.22), (TX + 1.75, TY - .85, tz + 2.62), (TX + 2.75, TY - 1.05, tz + 2.72), (TX + 3.7, TY - 1.05, tz + 2.98)], 40)
tw = lambda i, v, l: [BR_[i], tuple(Vector(BR_[i]) + Vector(v) * l * .5 + Vector((0, 0, .06))), tuple(Vector(BR_[i]) + Vector(v) * l)]
Q.tubes("ACV_low_branch", [(BR_, .125, .034, 14)] + [(Q.spline(tw(i, v, l), 10), .020, .004, 7) for i, v, l in ((33, (.75, .55, .10), 1.0), (36, (.7, -.45, -.05), .8), (38, (.9, .1, .02), .9))], bark)
T.plant("ACV_wood_hero", LF, [(TX, TY, 1, 11.5)], gz, .15, .04, seed=2)
RING = [(-6.2, 9.5, 0, 10.5), (-5.4, 2.6, 2, 11.0), (6.8, 6.4, 0, 11.0), (7.4, 11.5, 1, 11.0), (5.4, 15.5, 2, 10.5), (-4.2, 15.0, 1, 11.5), (-8.2, 14.5, 2, 11), (9.6, 3.6, 2, 11.5), (-1.6, 20.5, 0, 11), (7.6, 20.5, 0, 11.5), (-6.8, 21.0, 1, 11), (11.0, 16.0, 1, 12), (3.6, 25.5, 1, 11)]
T.plant("ACV_wood_ring", LF, RING, gz, .15, .10, seed=8)
T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in ((-4.3, 6.2, 1.3), (-4.8, 8.4, 1.6), (6.2, 8.4, 1.5), (5.6, 11.6, 1.5), (-3.9, 11.4, 1.5), (6.0, 4.4, 1.1), (-5.6, 12.6, 1.8), (6.8, 14.0, 1.8), (-3.0, 17.5, 1.7), (5.2, 19.0, 1.8), (-6.8, 5.0, 1.7))], gz, .20, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); up = []
while len(up) < 760:
    x, y = rn.uniform(-55, 62), rn.uniform(-14, 105); d = abs(x - float(cx(y)))
    if d < 4.5 + .05 * max(y, 0) or (y < 24 and d < 10) or y < 1: continue
    k = int(rn.choice((0, 1, 2, 3, 5, 5))); up.append((x, y, gf(x, y) - .25, k, rn.uniform(1.3, 2.3) if k == 5 else rn.uniform(8, 12)))
fw = Q.put("ACV_wood_far", TP, up, 6); fw.visible_shadow = False; log("trees", len(up))
# grass on the banks
gm = solid("ACV_leaf_grass", "#6f7a52", .8); gm2 = solid("ACV_leaf_grass_b", "#8a8660", .85); GP = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(GP)
for k in range(4):
    V, F_, mi = [], [], []
    for i in range(26):
        a = rs.uniform(0, 6.283); h = rs.uniform(.10, .32); w = rs.uniform(.0035, .007); bx, by = rs.gauss(0, .045), rs.gauss(0, .045); lean = rs.uniform(.15, .8); dx, dy = math.cos(a), math.sin(a); b_ = len(V)
        for q in range(5): t = q / 4; o_ = h * lean * t * t; z = h * (t - .22 * lean * t * t); ww = w * (1 - t ** 1.6) + .0004; V += [(bx + dx * o_ - dy * ww, by + dy * o_ + dx * ww, z), (bx + dx * o_ + dy * ww, by + dy * o_ - dx * ww, z)]
        F_ += [(b_ + 2 * q, b_ + 2 * q + 1, b_ + 2 * q + 3, b_ + 2 * q + 2) for q in range(4)]; mi += [int(rs.random() < .4)] * 4
    o = K.mesh(f"ACV_grass_{k}", V, F_, [gm, gm2], smooth=False); [setattr(p, "material_index", m) for p, m in zip(o.data.polygons, mi)]; C.col().objects.unlink(o); GP.objects.link(o)
bpy.context.view_layer.layer_collection.children[GP.name].exclude = True; gr = []
for i in range(24000):
    x, y = rs.uniform(-9, 12), rs.uniform(-3, 26); d = abs(x - float(cx(y))) + .9 * float(Q.fbm(x, y, 2.0, 2, 5)); z = gz(x, y)
    if z > WL + .16 and rs.random() < float(SS((d - 2.2) / 2.0)) * (.5 + .5 * float(Q.fbm(x, y, 1.4, 2, 8))): gr.append((x, y, z - .005, rs.randrange(4), rs.uniform(.6, 1.4)))
Q.put("ACV_grass", GP, gr, 12); log("grass", len(gr))
# ---------------------------------------------------------------- the white cloth: over the branch, 2 soft sides, a breath of wind
white = bpy.data.materials.new("ACV_white_cloth"); white.use_nodes = True; N, L = white.node_tree.nodes, white.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.86, .85, .81, 1); B.inputs["Roughness"].default_value = .9; tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs[0].default_value = (.92, .88, .78, 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .42; L.new(B.outputs[0], mx.inputs[1]); L.new(tl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .001; L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
i0, i1 = 21, 29; pa, pb = Vector(BR_[i0]), Vector(BR_[i1]); ax = (pb - pa); cw = ax.length; ax.normalize(); nrm = Vector((ax.y, -ax.x, 0)).normalized(); mid = (pa + pb) / 2; nu, nv = 64, 90; LA, LB, R0 = 1.02, .70, .112
def cloth(ph):
    V = []
    for j in range(nv + 1):
        s = -LB + (LA + LB) * j / nv      # s < 0 behind the branch, > 0 in front of it; 0 on top
        for i in range(nu + 1):
            u = i / nu - .5; p = mid + ax * u * cw * (1.0 - .16 * min(1, abs(s) / .9)); arc = R0 * math.pi / 2
            if abs(s) < arc: a = s / R0; off, z = R0 * math.sin(a), R0 * math.cos(a)
            else: off, z = math.copysign(R0, s), -(abs(s) - arc)
            hang = max(0, abs(s) - arc); k = min(1, hang / .55); side = 1 if s > 0 else -1
            f = .030 * k * math.sin(u * 21 + 1.4 * side + ph * .5) + .020 * k * math.sin(u * 37 + 2 + hang * 2) + .010 * math.sin(u * 9 + hang * 5); wind = (.055 * math.sin(ph + hang * 2.2 + u * 1.6) + .028 * math.sin(ph * 2 + u * 4 + 1)) * k * k * (1.0 if s > 0 else .6)
            V.append(p + nrm * (off + (f + wind) * (1 if s > 0 else 1)) + Vector((0, 0, z - .016 * k * math.cos(u * 21 + 1.4 * side) - .05 * k * abs(u) * (1 if s > 0 else .4))))
    return V
F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
cl = K.mesh("ACV_white_cloth", cloth(0), F_, white); so = cl.modifiers.new("t", "SOLIDIFY"); so.thickness = .0025; cl.shape_key_add(name="Basis"); NK = 8; per = int(4.0 * 24)
for q in range(1, NK):
    sk = cl.shape_key_add(name=f"w{q}"); co = np.array([tuple(v) for v in cloth(2 * math.pi * q / NK)], np.float32).ravel(); sk.data.foreach_set("co", co)
f = 1 - per
while f < FRAMES + per:      # 1 swing is 4 s, 8 poses, each fades into the next
    for q in range(1, NK):
        for dq, v in ((-1, 0), (0, 1), (1, 0)): sk = cl.data.shape_keys.key_blocks[f"w{q}"]; sk.value = v; sk.keyframe_insert("value", frame=f + (q + dq) * per / NK)
    f += per
for c in W3.curves(cl.data.shape_keys.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
log("cloth")
# ---------------------------------------------------------------- light: a pale misty morning, the low sun from behind on the right
LOW, TOP, SK = (.40, .475, .455), (.20, .265, .27), E("SKY", ".80"); Q.sky(TOP, LOW, SK, .55); s = Q.sun(E("SUN", "3.4"), 19, E("AZ", "38"), 6, (1.0, .80, .56)); s.visible_glossy = False; s2 = Q.sun(E("SUN2", "1.0"), 58, 205, 60, (.80, .95, .93)); s2.visible_glossy = False
lc = bpy.data.collections.new("LL_cloth"); lc.objects.link(cl); cm = mid + Vector((0, 0, -.5))
for n, at, e, sz, co in (("ACV_light_cloth_sun", cm + Vector((2.6, 2.8, 1.5)), E("CSUN", "95"), .7, (1.0, .84, .62)), ("ACV_light_cloth_fill", cm + Vector((.9, -3.2, .8)), E("CFILL", "40"), 1.4, (1.0, .97, .90))):      # the morning sun, on the cloth only
    l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.size = sz; l.color = co; o = bpy.data.objects.new(n, l); C.col().objects.link(o); o.location = at; o.rotation_euler = (cm - at).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_glossy = False; o.light_linking.receiver_collection = lc
log("recolour", RC.recolour(subjects=["ACV_white"], warm=[], sat=.14, support_dim=.95, keep=["ACV_sun", "ACV_light", "ACV_stream_water", "ACV_white"], subject_sat=.6)); P.grey_leaves(.2, .95); Q.green(.5)
AIRC = tuple(v * E("MIST", ".92") for v in LOW); Q.air([m for m in bpy.data.materials if m.name not in ("ACV_stream_water",)], E("A0", "7"), E("A1", "44"), .95, AIRC, SK); Q.air([wat], 9, 46, .85, AIRC, SK)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
C.camera_move("cam", (.25, -2.6, .92), (1.35, -1.75, .84), (.55, 5.2, .98), (.75, 5.4, 1.08), 30, focus=(.15, 5.3, 1.6), fstop=5.6, frames=FRAMES)
Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", ".50"), log)
