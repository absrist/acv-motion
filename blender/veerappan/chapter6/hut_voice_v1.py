"""Chapter VI, S46 (PC, 27 Dec 2026): "She answers in Kannada. It was music to his ears." Chapter II's hut by day. Her voice makes rings on the water in his steel tumbler, and the sun throws them on the wall, where they dance. Nobody in the picture.
Replaces the plain woven wall (hutday_v1.py HUTWALL). 288 frames: 1 to 24 spare, rings from 38, the camera goes up from the water to the light on the wall from about 90 to 175.
The light on the wall is computed: 400,000 rays a frame, bent by the slope of the water, make the net of thin bright lines that water throws. 1 packed picture holds all the frames as tiles.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python hut_voice_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "288"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camp6 import *
ARGS = K.args(); log = lambda *a: print("[voice]", *a, flush=True); random.seed(6); C.reset(); M = P.materials(); P.R.seed(6); info = P.hut(M, tarp=False)
hx0, hy0 = -P.HW / 2, -P.HD / 2; WX = P.HW / 2
H = lambda X, Y_: .05 * Q.fbm(X, Y_, 4, 3, 4) * SS((np.abs(Y_ + .0) - 1.9) / 1.5 + SS((np.abs(X) - 2.4) / 1.5)) + .008 * Q.fbm(X, Y_, .8, 3, 8) + np.clip((-Y_ - 9) / 40, 0, 1) ** 1.2 * 7
earth = Q.photo_grey("ACV_hut_earth", "ms_dried_leaves_sticks", "#2f3027", "#6a6552", (.86, .98), .42, nstr=.6); mud = Q.photo_grey("ACV_hut_floor", "beige_wall_001", "#4a4236", "#857a68", (.78, .96), 1.1, nstr=1.0); ob, F_ = C.terrain("ACV_hut_ground", -30, 30, -30, 12, (240, 240), H, earth); C.terrain("ACV_hut_floor", hx0 + .02, -hx0 - .02, hy0 - .25, -hy0 - .02, (110, 90), lambda X, Y_: H(X, Y_) + .014 + .006 * Q.fbm(X, Y_, .5, 3, 14), mud)
gi = lambda x, y: float(H(np.array([x]), np.array([y]))[0]) + .014 + .006 * float(Q.fbm(np.array([x]), np.array([y]), .5, 3, 14)[0])
[bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.startswith("ACV_daub_right")]]
# the lower part of the wall is plastered with mud on the inside; towards its top the mud thins out and goes behind the sticks
ys, zs = np.linspace(hy0 + .03, -hy0 - .03, 420), np.linspace(-.02, .95, 190); YY, ZZ = np.meshgrid(ys, zs); top = E("MUDTOP", ".53") + .055 * Q.fbm(YY[0], YY[0] * 0, .55, 3, 21) + .030 * Q.fbm(YY[0], YY[0] * 0, .09, 3, 22)
thin = np.clip((ZZ - (top[None] - .05)) / .07, 0, 1); XX = WX - .041 - .007 * Q.fbm(YY, ZZ, .42, 3, 23) - .0022 * Q.fbm(YY, ZZ, .06, 3, 24) - .0008 * Q.fbm(YY, ZZ, .014, 2, 25) + .085 * thin ** 1.5
mv = [(float(a), float(b), float(c)) for a, b, c in zip(XX.ravel(), YY.ravel(), ZZ.ravel())]; nc = len(ys); mf = [(j * nc + i, (j + 1) * nc + i, (j + 1) * nc + i + 1, j * nc + i + 1) for j in range(len(zs) - 1) for i in range(nc - 1)]
plaster = Q.photo_grey("ACV_daub_right_mud", "beige_wall_001", "#4d4436", "#8b7e69", (.84, .98), .9, nstr=.8); K.mesh("ACV_daub_right_in", mv, mf, plaster, smooth=True)
# ---------------------------------------------------------------- his tumbler on the mat, full to just under the brim
tx, ty = E("TX", "1.66"), E("TY", ".22"); P.flat_mat("ACV_hut_mat", tx - .30, ty, 1.0, 1.9, .04, M, gi(tx - .3, ty) - .012); z = gi(tx, ty) + .012; P.tumbler("sub", tx, ty, M, z); RW, ZW = .0372, z + E("FILLW", ".0985"); N = FRAMES
wa = K.lathe("ACV_sub_water", [(0, 0), (.012, 0), (.024, 0), (RW, 0), (RW + .0006, .0007)], solid("ACV_sub_water", "#26302d", .03), 96); wa.location = (tx, ty, ZW)
# ---------------------------------------------------------------- the rings: h(r, t) of small packets that run outwards, 1 for each beat of her voice
lam, step = E("LAM", ".0088"), E("STEP", "11"); k_ = 2 * math.pi / lam; c_ = lam / step; w_ = 1.25 * lam; beats = [(36, .75), (45, 1.0), (57, .8), (66, 1.05), (79, .6)] + [(f, a) for f, a in zip((112, 124, 131, 143, 155, 162, 174, 186, 193, 205, 217, 224, 236, 248, 255, 267, 279), (.7, .95, .6, 1.05, .9, .6, 1.1, .95, .65, 1.05, .9, .6, 1.0, .9, .6, .95, .8))]
def g1(x): e = np.exp(-(x / w_) ** 2); return e * (-k_ * np.sin(k_ * x) - 2 * x / w_ ** 2 * np.cos(k_ * x)) / k_      # the slope of 1 packet, at most about 1
wav = lambda f, s: sum(a * math.sin(f / 24 * w + s * (i + 1.7)) for i, (a, w) in enumerate(((.5, .9), (.3, 2.1), (.2, 3.7)))); talk = lambda f: .12 + .88 * min(1, max(0, (f - 36) / 30))
NT, TP, SPAN = math.ceil(math.sqrt(N)), int(E("TILE", "128")), 1.30; ng = int(E("RAYS", "720")); gx = (np.arange(ng) + .5) / ng * 2 - 1; GXg, GYg = np.meshgrid(gx, gx); ins_ = (GXg ** 2 + GYg ** 2 < 1) & (GXg ** 2 + (GYg - E("RIM", ".26")) ** 2 < 1);      # the low sun comes over the brim: the near edge of the water lies in its shade
X1, Y1 = GXg[ins_] * RW, GYg[ins_] * RW
tc = ((np.arange(TP) + .5) / TP * 2 - 1) * SPAN * RW; TX_, TY_ = np.meshgrid(tc, tc); rb = np.random.default_rng(4); mids = [(q * math.cos(t), q * math.sin(t)) for q, t in ((E("OFF", ".015") * math.sqrt(rb.uniform(0, 1)), rb.uniform(0, 6.283)) for _ in beats)]; small = [(rb.uniform(0, 6.283), rb.uniform(.55, 1.2), rb.uniform(0, 6.283), rb.uniform(.6, 1.3)) for _ in range(7)]; rl = np.linspace(0, 2.6 * RW, 900)
def slopes(X, Y_, f):
    """the slope of the water at the points X, Y_ in frame f: rings that run out from her words, come back from the rim, and a small unrest"""
    sx, sy = np.zeros(X.shape), np.zeros(X.shape)
    for (f0, a), (mx_, my_) in zip(beats, mids):
        ta = f - f0
        if ta <= 0 or ta > 130: continue
        on = min(1, ta / 5) * math.exp(-ta / 46) * a; prof = on * ((g1(rl - c_ * ta) + g1(rl + c_ * ta)) / np.sqrt(1 + rl / .012) - E("BACK", ".55") * g1(rl + c_ * ta - 2 * RW)) * np.clip(rl / .0012, 0, 1); dx, dy = X - mx_, Y_ - my_; r = np.hypot(dx, dy) + 1e-9; v = np.interp(r, rl, prof); sx += v * dx / r; sy += v * dy / r
    t = f / 24; lv_ = E("UNREST", ".26") * talk(f)
    for an, kk, ph, w in small: q = np.sin((X * math.cos(an) + Y_ * math.sin(an)) * k_ * .55 * kk - t * 3.1 * w + ph) * lv_; sx += q * math.cos(an); sy += q * math.sin(an)
    if E("WIN", "0"): q = np.clip((1 - np.hypot(X, Y_) / RW) / E("WIN", "0"), 0, 1); q = q * q * (3 - 2 * q); sx, sy = sx * q, sy * q      # 29 Dec: calm at the rim, so the light keeps a round, soft edge (v4: WIN=.22 BACK=.12 UNREST=.08 OFF=.005 SOFTPX=1.5; before that it looked like cracked glass to 2 strangers)
    return sx * E("SLOPE", ".155"), sy * E("SLOPE", ".155")
atlas = np.zeros((NT * TP, NT * TP, 4), np.float32); atlas[..., 3] = 1; bl = np.exp(-.5 * (np.arange(-4, 5) / E("SOFTPX", "1.15")) ** 2); bl /= bl.sum(); flat_ = (TP / (2 * SPAN)) ** 2 * 4 / ng ** 2; DEFF = E("DEFF", ".0105")
for f in range(1, N + 1):
    sx, sy = slopes(X1, Y1, f); px, py = ((X1 + 2 * DEFF * sx) / RW / SPAN + 1) / 2 * TP - .5, ((Y1 + 2 * DEFF * sy) / RW / SPAN + 1) / 2 * TP - .5; ix, iy = np.floor(px).astype(int), np.floor(py).astype(int); fx, fy = px - ix, py - iy; I = np.zeros(TP * TP)
    for ox, wx in ((0, 1 - fx), (1, fx)):
        for oy, wy in ((0, 1 - fy), (1, fy)): ok = (ix + ox >= 0) & (ix + ox < TP) & (iy + oy >= 0) & (iy + oy < TP); I += np.bincount(((iy + oy) * TP + ix + ox)[ok], weights=(wx * wy)[ok], minlength=TP * TP)
    I = I.reshape(TP, TP) * flat_; I = np.apply_along_axis(lambda v: np.convolve(v, bl, "same"), 0, np.apply_along_axis(lambda v: np.convolve(v, bl, "same"), 1, I)); tsx, tsy = slopes(TX_, TY_, f); r0, c0 = (f - 1) // NT * TP, (f - 1) % NT * TP; atlas[r0:r0 + TP, c0:c0 + TP, 0] = I; atlas[r0:r0 + TP, c0:c0 + TP, 1] = tsx; atlas[r0:r0 + TP, c0:c0 + TP, 2] = tsy
log("light and rings:", N, "pictures, light at most", round(float(atlas[..., 0].max()), 2), "flat water", round(float(np.median(atlas[TP // 2 - 9:TP // 2 + 9, TP // 2 - 9:TP // 2 + 9, 0])), 2), "slope at most", round(float(np.abs(atlas[..., 1:3]).max()), 3))
PA = bpy.data.images.new("ACV_rings", NT * TP, NT * TP, alpha=False, float_buffer=True, is_data=True); PA.pixels.foreach_set(atlas.ravel()); PA.update(); PA.pack()
if os.environ.get("SEE"): np.save(os.environ["SEE"], atlas)
tilt = [(E("TILT", ".010") * talk(f) * wav(f, 1.0), E("TILT", ".010") * talk(f) * wav(f, 2.6)) for f in range(1, N + 1)]
def val(nt, vals, name):
    n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name
    for i, v in enumerate(vals): n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=1 + i)
    return n.outputs[0]
def tile(nt, x, y):
    """the picture of this frame out of the big one; x, y = -SPAN to SPAN over the water's disc"""
    c = val(nt, [(f - 1) % NT for f in range(1, N + 1)], "column"); r = val(nt, [(f - 1) // NT for f in range(1, N + 1)], "row"); im = nt.nodes.new("ShaderNodeTexImage"); im.image = PA; im.extension = "EXTEND"; im.interpolation = "Cubic"; U = []
    for q, o in ((x, c), (y, r)): U.append(nd(nt, "ShaderNodeMath", "DIVIDE", nd(nt, "ShaderNodeMath", "ADD", nd(nt, "ShaderNodeClamp", None, nd(nt, "ShaderNodeMath", "MULTIPLY_ADD", q, .5 / SPAN, .5).outputs[0], .02, .98).outputs[0], o).outputs[0], float(NT)).outputs[0])
    nt.links.new(nd(nt, "ShaderNodeCombineXYZ", None, U[0], U[1], 0.0).outputs[0], im.inputs[0]); return nd(nt, "ShaderNodeSeparateXYZ", None, im.outputs[0]).outputs
def nd(nt, typ, op=None, *ins):
    n = nt.nodes.new(typ)
    if op: n.operation = op
    for i, v in enumerate(ins):
        if v is None: continue
        if hasattr(v, "is_output") or isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n
# ---------------------------------------------------------------- light: a low sun through a gap in the leaves falls on the tumbler, the wall behind stays in their shade
az, el = E("AZ", "252"), E("EL", "25"); ra, re = math.radians(az), math.radians(el); sd = Vector((math.sin(ra) * math.cos(re), math.cos(ra) * math.cos(re), math.sin(re))); su = Q.sun(E("SUN", "10"), el, az, E("SOFT", "1.0"), (1.0, .82, .58))
C.light("night", key_energy=0, key_rot=(50, 0, 0), world_strength=.05, haze=((0, 0, 1.3), (P.HW - .1, P.HD - .1, 2.4), E("HAZE", ".020"))); Q.sky((.40, .47, .46), (.66, .72, .69), E("SKYS", ".40"))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_thatch", "ACV_post", "ACV_wall_front", "ACV_wall_left", "ACV_daub_front", "ACV_daub_left", "ACV_wall_back", "ACV_daub_back")): o.visible_shadow = False
Y.boxes("ACV_hut_wood", [((6.5, 0, 2.0), (.1, 16, 7))], solid("ACV_hut_wood", "#070a08", 1.0), 0)      # deep shade under the trees behind the wall
D = (WX - .02 - tx) / -sd.x; pc = Vector((WX - .02, ty - sd.y * D, ZW + sd.z * D)); log("the light lands on the wall at", [round(v, 3) for v in pc])
tgt = Vector((tx, ty, z + .07)); gob = bpy.data.objects.new("ACV_leaf_sway", None); C.col().objects.link(gob); cx = tgt + sd * 2.4; rr = random.Random(17); Ve, Fa = [], []; u_ = sd.orthogonal().normalized(); v_ = sd.cross(u_); hole = E("HOLE", ".10"); op = E("OPEN", ".25"); card = solid("ACV_leaf_card", "#0b0d0b", 1.0)
for a0, a1, b0, b1 in ((-4, -op, -4, 4), (op, 4, -4, 4), (-op, op, op, 4), (-op, op, -4, -op)):      # deep shade round the gap: no sun on the wall
    q_ = K.mesh("ACV_leaf_card", [tuple(cx + u_ * a + v_ * b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], [(0, 1, 2, 3)], card, smooth=False); q_.visible_camera = q_.visible_glossy = q_.visible_diffuse = False
for i in range(int(E("GN", "2300"))):
    a, b = rr.uniform(-1.7, 1.7), rr.uniform(-1.6, 1.6); rad = math.hypot(a, b * 1.25); an = math.atan2(b, a)
    if rad < hole * (1 + .30 * math.sin(3 * an + 1) + .18 * math.sin(5 * an)) + .045: continue
    if math.sin(a * 5.1 + 1.3 * math.sin(b * 4.3)) + math.sin(b * 6.7 + a) * .7 > E("GAPS", "1.35") and rad > .32: continue      # a few gaps: small spots of sun elsewhere
    L_, W_ = rr.uniform(.07, .12), rr.uniform(.024, .042); t = rr.uniform(0, 6.283); e1 = u_ * math.cos(t) + v_ * math.sin(t); e2 = sd.cross(e1); c = u_ * a + v_ * b + sd * rr.uniform(-.3, .3); k = len(Ve); Ve += [tuple(c + e1 * L_ * p + e2 * W_ * q) for p, q in ((-1, 0), (-.72, .62), (-.25, 1), (.30, .80), (.72, .36), (1, 0), (.72, -.36), (.30, -.80), (-.25, -1), (-.72, -.62))]; Fa.append(tuple(range(k, k + 10)))
lv = K.mesh("ACV_leaf_gobo", Ve, Fa, solid("ACV_leaf_gobo", "#2c3327", .9), smooth=False); lv.parent = gob; lv.visible_camera = lv.visible_glossy = False
for f in range(1, N + 1): q = f / 24; gob.location = cx + u_ * (.020 * math.sin(q * .86) + .008 * math.sin(q * 2.1 + 1)) + v_ * (.014 * math.sin(q * .57 + .8) + .006 * math.sin(q * 1.7)); gob.keyframe_insert("location", frame=f)
fi = K.lamp("ACV_hutfill", "AREA", (.2, hy0 + .2, 1.1), E("FILL", "9"), (.78, .92, .90), (WX, .3, .4), size=1.0); fi.visible_camera = fi.visible_glossy = False
# ---------------------------------------------------------------- the camera: on the water, then up to the wall, and the focus goes with it
wall = Vector((WX - .045, pc.y, pc.z)); mid = Vector((WX - .045, ty + .60 * (pc.y - ty), ZW + .100 + E("AIMZ", ".004"))); fly([(0, (tx - .42, ty - .15, ZW + .158), (tx + .02, ty + .006, ZW + .016), (tx, ty, ZW + .002)), (.30, (tx - .425, ty - .150, ZW + .156), (tx + .02, ty + .008, ZW + .017), (tx, ty, ZW + .002)), (.64, (tx - .60, ty - .135, ZW + .106), mid, wall), (1, (tx - .625, ty - .125, ZW + .098), mid + Vector((0, .004, .004)), wall)], E("LENS", "39"), E("FST", "3.2"), warp=lambda x: x)
def late():
    """after the recolour: the water's mirror gets its rings, the wall gets the light"""
    m = wa.data.materials[0]; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; co = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; sx = nd(nt, "ShaderNodeSeparateXYZ", None, co); flat = nd(nt, "ShaderNodeCombineXYZ", None, sx.outputs[0], sx.outputs[1], 0.0).outputs[0]
    ch = tile(nt, nd(nt, "ShaderNodeMath", "DIVIDE", sx.outputs[0], RW).outputs[0], nd(nt, "ShaderNodeMath", "DIVIDE", sx.outputs[1], RW).outputs[0]); sc_ = nd(nt, "ShaderNodeCombineXYZ", None, nd(nt, "ShaderNodeMath", "MULTIPLY", ch[1], -1.0).outputs[0], nd(nt, "ShaderNodeMath", "MULTIPLY", ch[2], -1.0).outputs[0], 0.0)
    ti = nd(nt, "ShaderNodeCombineXYZ", None, val(nt, [t[0] for t in tilt], "tilt x"), val(nt, [t[1] for t in tilt], "tilt y"), 1.0).outputs[0]; no = nd(nt, "ShaderNodeVectorMath", "NORMALIZE", nd(nt, "ShaderNodeVectorMath", "ADD", sc_.outputs[0], ti).outputs[0]).outputs[0]; nt.links.new(no, b.inputs["Normal"]); b.inputs["IOR"].default_value = E("IOR", "2.1"); b.inputs["Roughness"].default_value = .03
    for i in ("Coat Weight",): b.inputs[i].default_value = 0
    n = 0
    for mt in {s.material for o in bpy.data.objects if o.name.startswith(("ACV_wall_right", "ACV_daub_right", "ACV_post_c1", "ACV_post_c2", "ACV_post_r1")) for s in o.material_slots if s.material}:
        if not mt.use_nodes: continue
        m2 = mt.copy(); m2.name = mt.name + "_light"; nt = m2.node_tree; b = nt.nodes.get("Principled BSDF")
        if b is None: continue
        for o in bpy.data.objects:
            if o.name.startswith(("ACV_wall_right", "ACV_daub_right", "ACV_post_c1", "ACV_post_c2", "ACV_post_r1")):
                for s in o.material_slots:
                    if s.material == mt: s.material = m2
        ge = nd(nt, "ShaderNodeNewGeometry"); po = nd(nt, "ShaderNodeSeparateXYZ", None, ge.outputs["Position"]); sway = E("SWAY", "1.3")
        cy = val(nt, [pc.y + sway * .05 * t[1] / max(1e-6, E("TILT", ".010")) for t in tilt], "light y"); cz = val(nt, [pc.z + sway * .035 * t[0] / max(1e-6, E("TILT", ".010")) for t in tilt], "light z"); RA = E("SIZE", ".150")
        a_ = nd(nt, "ShaderNodeMath", "DIVIDE", nd(nt, "ShaderNodeMath", "SUBTRACT", po.outputs[1], cy).outputs[0], RA).outputs[0]; b_ = nd(nt, "ShaderNodeMath", "DIVIDE", nd(nt, "ShaderNodeMath", "SUBTRACT", po.outputs[2], cz).outputs[0], RA * E("FLAT", ".62")).outputs[0]
        fl = nd(nt, "ShaderNodeCombineXYZ", None, a_, b_, 0.0).outputs[0]; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 2.1; nz.inputs["Detail"].default_value = 1; nt.links.new(fl, nz.inputs["Vector"]); nt.links.new(val(nt, [i / 24 * .9 for i in range(N)], "warp time"), nz.inputs["W"])
        wp = nt.nodes.new("ShaderNodeVectorMath"); wp.operation = "SCALE"; nt.links.new(nd(nt, "ShaderNodeVectorMath", "SUBTRACT", nz.outputs["Color"], (.5, .5, .5)).outputs[0], wp.inputs[0]); wp.inputs["Scale"].default_value = E("WARP", ".10"); q2 = nd(nt, "ShaderNodeVectorMath", "ADD", fl, wp.outputs[0]).outputs[0]; q3 = nd(nt, "ShaderNodeVectorMath", "MULTIPLY", q2, (1.0, 1.0, 0.0)).outputs[0]
        rh = nd(nt, "ShaderNodeVectorMath", "LENGTH", q3).outputs["Value"]; sp = nd(nt, "ShaderNodeSeparateXYZ", None, q3); im = tile(nt, sp.outputs[0], sp.outputs[1])
        L_ = (Vector((tx, ty, ZW)) - pc).normalized(); fc = nd(nt, "ShaderNodeMath", "MAXIMUM", nd(nt, "ShaderNodeVectorMath", "DOT_PRODUCT", ge.outputs["Normal"], tuple(L_)).outputs["Value"], 0.0).outputs[0]; ins = nd(nt, "ShaderNodeMath", "LESS_THAN", rh, SPAN * .95).outputs[0]
        st = nd(nt, "ShaderNodeMath", "MULTIPLY", nd(nt, "ShaderNodeMath", "MULTIPLY", im[0], fc).outputs[0], nd(nt, "ShaderNodeMath", "MULTIPLY", ins, E("LIGHT", "2.2")).outputs[0]).outputs[0]
        bc = b.inputs["Base Color"]; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        cs = [s for s in mx.inputs if s.type == "RGBA"]; (nt.links.new(bc.links[0].from_socket, cs[0]) if bc.is_linked else setattr(cs[0], "default_value", bc.default_value)); cs[1].default_value = (1.0, .80, .52, 1); nt.links.new([s for s in mx.outputs if s.type == "RGBA"][0], b.inputs["Emission Color"]); nt.links.new(st, b.inputs["Emission Strength"]); n += 1
    log("light of the water on", n, "materials")
wrap(["ACV_sub", "ACV_tumbler"], ["ACV_sun"], ["ACV_sun", "ACV_hutfill", "ACV_beam_haze", "ACV_key", "ACV_sub_water"], E("EXP", ".9"), ARGS, log, sat=.18, ssat=.55, sup=.95, green=E("GREEN", ".5"), leaves=(.3, .95), coat=.05, late=late)
