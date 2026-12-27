"""The forest as a kit for Chapters VI, VIII and X (PC, 26 Dec 2026): ground with a trodden patch, trees, far woods, light for night, dawn, dusk and day, a real fire, stars, leaves near the lens, leaf shadows, an old camera.
from wood6 import *"""
from camp6 import *

MOOD = {"night": dict(low=(.028, .0415, .0405), top=(.0085, .015, .0162), soft=.60, sky=.90, sun=.95, el=52, az=262, ang=38, col=(.80, .95, .93), a0=9, a1=46, am=.94, mist=.95, exp=1.25),
        "dawn": dict(low=(.060, .090, .094), top=(.026, .044, .049), soft=.60, sky=.85, sun=1.3, el=52, az=262, ang=38, col=(.80, .95, .93), a0=9, a1=46, am=.94, mist=.95, exp=1.25),
        "day": dict(low=(.66, .74, .72), top=(.46, .55, .55), soft=.60, sky=1.0, sun=3.4, el=58, az=120, ang=60, col=(.80, .95, .93), a0=10, a1=70, am=.94, mist=.80, exp=.25)}
NOAIR = ("ACV_star", "ACV_ember", "ACV_lantern", "ACV_flame", "ACV_sun", "ACV_leaf_near", "ACV_nair")


def mood(name, **over):
    """sky and one soft light. Returns the settings (mist included) for done()"""
    m = dict(MOOD[name], **over); m = {k: (E("M_" + k.upper(), str(v)) if isinstance(v, (int, float)) else v) for k, v in m.items()}; m["bg"] = Q.sky(m["top"], m["low"], m["sky"], m["soft"]); s = Q.sun(m["sun"], m["el"], m["az"], m["ang"], m["col"]); s.visible_glossy = False; m["lamp"] = s; return m


def done(m, subjects, warm, keep, args, log, sat=.14, ssat=.35, sup=.95, warm_emit=(), green=0.0, leaves=(.2, .95), coat=None, air=None):
    """recolour, leaves, distance in the colour of the horizon, save, stills"""
    log("recolour", RC.recolour(subjects=list(subjects), warm=list(warm), warm_emit=list(warm_emit), sat=sat, support_dim=sup, keep=["ACV_star", "ACV_sun", "ACV_ember", "ACV_ash", "ACV_lantern"] + list(keep), subject_sat=ssat, **({} if coat is None else {"subject_coat": coat}))); P.grey_leaves(*leaves)
    if green: Q.green(green)
    m["air"] = Q.air([q for q in bpy.data.materials if not q.name.startswith(NOAIR)], m["a0"], m["a1"], m["am"], tuple(v * m["mist"] for v in (air or m["low"])), m["sky"]); sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    if m.get("late"): m["late"](m)
    OUTB, STILL, SMP, FR = args; Q.finish(OUTB, STILL, SMP, FR or "1", m["exp"], log)


# ---------------------------------------------------------------- ground
def fade_edge(mat, sc=6):
    """the patch dissolves, unevenly, into the ground under it: point attribute "edge" 1 = patch, 0 = gone"""
    N, L = mat.node_tree.nodes, mat.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = sc; ns.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.5; ad.inputs[2].default_value = -.75; L.new(ns.outputs[0], ad.inputs[0]); a2 = N.new("ShaderNodeMath"); L.new(a.outputs["Fac"], a2.inputs[0]); L.new(ad.outputs[0], a2.inputs[1]); m = N.new("ShaderNodeMapRange"); m.interpolation_type = "SMOOTHSTEP"; m.inputs[1].default_value = .25; m.inputs[2].default_value = .75; L.new(a2.outputs[0], m.inputs[0]); mx = N.new("ShaderNodeMixShader"); L.new(m.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(B.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); return mat


def patch(name, box, n, H, mat, inside, up=.012):
    """trodden earth on the leaf floor: inside(X, Y) 1 in the middle, 0 outside"""
    o, F = C.terrain(name, *box, n, lambda X, Y_: H(X, Y_) + up, mat); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); o.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", np.clip(inside(v[:, 0], v[:, 1]), 0, 1).astype(np.float32)); fade_edge(mat); return o, F


def earth_mat(name="ACV_camp_earth", stem="gravelly_sand", dark="#4a463c", light="#837b6d", sc=.42): return Q.photo_grey(name, stem, dark, light, (.82, .97), sc, nstr=.7)
def leaf_floor(name="ACV_slope_soil", dark="#33342c", light="#6b6756"): return Q.photo_grey(name, "ms_dried_leaves_sticks", dark, light, (.9, 1), .42, nstr=.55)


def far_woods(TP, gf, n, box, keep, seed=31, big=(7.0, 12.0), small=(1.4, 2.4), shadow=False, name="ACV_wood_far"):
    rn = np.random.default_rng(seed); up = []; tries = 0
    while len(up) < n and tries < n * 30:
        tries += 1; x, y = rn.uniform(box[0], box[1]), rn.uniform(box[2], box[3])
        if not keep(x, y): continue
        k = int(rn.choice((0, 1, 2, 3, 5, 5))); up.append((x, y, gf(x, y) - .25, k, rn.uniform(*small) if k == 5 else rn.uniform(*big)))
    o = Q.put(name, TP, up, 6); o.visible_shadow = shadow; return o


# ---------------------------------------------------------------- leaves: near the lens, and as shadows
def spray(name, p0, p1, n, size, mat, seed=1, face=(0, -1, 0), sag=.12, r=.006):
    """a twig with real leaves on both sides, turned towards `face` (the lens)"""
    rs = random.Random(seed); p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; ln = d.length; d.normalize(); f = Vector(face).normalized(); pt = lambda t: p0.lerp(p1, t) + Vector((0, 0, -sag * ln * t * t)) + f * (.03 * math.sin(t * 7 + seed)); K.tube(name + "_twig", [tuple(pt(t)) for t in np.linspace(0, 1, 12)], r, solid("ACV_nair_twig", "#2b2a24", .9), 2); V, F_ = [], []; pr = ((0, .0), (.10, .10), (.28, .22), (.48, .255), (.68, .205), (.85, .11), (1, 0))
    for i in range(n):
        t = (i + .6) / n * .97 + .03; c = pt(t); s = 1 if i % 2 else -1; side = d.cross(f).normalized() * s; ax = (side * rs.uniform(.55, 1.0) + d * rs.uniform(.45, .9) + f * rs.uniform(-.35, .35) + Vector((0, 0, -rs.uniform(.05, .45)))).normalized(); nr = (f + Vector((rs.gauss(0, .33), rs.gauss(0, .33), rs.gauss(0, .33)))).normalized(); w = ax.cross(nr).normalized(); nr = w.cross(ax).normalized(); L_ = size * rs.uniform(.72, 1.2); b = len(V); curl = rs.uniform(.05, .30)
        for a, q in pr:
            m = c + ax * L_ * (a + .06) - nr * L_ * curl * a * a; V += [tuple(m - w * L_ * q + nr * L_ * q * .28), tuple(m), tuple(m + w * L_ * q + nr * L_ * q * .28)]
        for j in range(len(pr) - 1): k = b + 3 * j; F_ += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
    o = K.mesh(name, V, F_, mat); return o


def gobo(name, centre, sd, n, area, leaf=(.10, .035), clump=1.0, thr=-.15, seed=17):
    """leaves between the sun and the ground that only their shadows show. sd = the direction to the sun. Returns the empty that carries them"""
    e = bpy.data.objects.new(name, None); C.col().objects.link(e); e.location = centre; r = random.Random(seed); V, F_ = [], []; sd = Vector(sd).normalized(); u = sd.orthogonal().normalized(); v = sd.cross(u); a_, b_ = area
    for i in range(n):
        a, b = r.uniform(-a_, a_), r.uniform(-b_, b_); q = clump
        if math.sin(a * 3.1 / q + 1.3 * math.sin(b * 2.3 / q)) + math.sin(b * 3.7 / q + a / q) * .7 + r.uniform(-.7, .7) < thr: continue
        L_, W_ = leaf[0] * r.uniform(.75, 1.3), leaf[1] * r.uniform(.75, 1.3); t = r.uniform(0, 6.283); d1 = u * math.cos(t) + v * math.sin(t); d2 = sd.cross(d1); c = u * a + v * b + sd * r.uniform(-.4, .4); k = len(V); V += [tuple(c - d1 * L_), tuple(c + d2 * W_ - d1 * L_ * .2), tuple(c + d1 * L_), tuple(c - d2 * W_ - d1 * L_ * .2)]; F_.append((k, k + 1, k + 2, k + 3))
    o = K.mesh("ACV_leaf_gobo_" + name, V, F_, solid("ACV_leaf_gobo", "#2c3327", .9), smooth=False); o.parent = e; o.visible_camera = o.visible_glossy = o.visible_diffuse = False; return e


sundir = lambda el, az: Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))


# ---------------------------------------------------------------- fire, stars, torch
def flick(f, seed=0.0): return 1 + .13 * math.sin(f * .43 + seed) + .10 * math.sin(f * .97 + 1.7 + seed) + .07 * math.sin(f * 2.31 + .6 * seed) + .05 * math.sin(f * 3.9 + 2 * seed)


def fire(x, y, z, power=20.0, gain=28.0, first=37, scale=1.0, sparks=22):
    """Chapter II's flames (fire_bake_v1.py) as a sequence of volumes, their light and a few sparks"""
    res = os.environ.get("FIRE_RES", "64"); d = os.path.join(VEER, "renders", "fire_vdb", "r" + res, "data"); v = bpy.data.volumes.new("ACV_ember_fire"); v.filepath = os.path.join(d, "fluid_data_0001.vdb"); v.is_sequence = True; v.frame_duration = 430; v.frame_start = 1; v.frame_offset = first - 1; v.sequence_mode = "PING_PONG"; o = bpy.data.objects.new("ACV_ember_fire", v); C.col().objects.link(o); o.location = (x - .36 * scale, y - .36 * scale, z - .04 * scale); o.scale = (scale,) * 3; o.visible_shadow = False
    fm = bpy.data.materials.new("ACV_ember_flames"); fm.use_nodes = True; N, L = fm.node_tree.nodes, fm.node_tree.links; N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); L.new(pv.outputs[0], N["Material Output"].inputs["Volume"]); a = N.new("ShaderNodeAttribute"); a.attribute_name = "flame"; rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp; e.elements[0].position = .08; e.elements[0].color = (.55, .10, .006, 1); e.elements[1].position = .85; e.elements[1].color = (1, .46, .085, 1); k = e.elements.new(.42); k.color = (1, .235, .014, 1); L.new(a.outputs["Fac"], rp.inputs[0]); L.new(rp.outputs[0], pv.inputs["Emission Color"])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.1; L.new(a.outputs["Fac"], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = gain; L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], pv.inputs["Emission Strength"]); dn = N.new("ShaderNodeAttribute"); dn.attribute_name = "density"; m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = .55; L.new(dn.outputs["Fac"], m2.inputs[0]); L.new(m2.outputs[0], pv.inputs["Density"]); pv.inputs["Density Attribute"].default_value = ""; pv.inputs["Color"].default_value = (.30, .32, .32, 1); v.materials.append(fm)
    hi = P.point("ACV_lantern_flames", (x, y, z + .34 * scale), power, .13); hi.data.color = (1.0, .50, .17); lo = P.point("ACV_lantern_low", (x + .03, y - .03, z + .08), power * .11, .07); lo.data.color = (1.0, .32, .07); [setattr(q, "visible_glossy", False) for q in (hi, lo)]; bake(hi.data, "energy", [power * flick(f) for f in range(1, FRAMES + 1)]); bake(lo.data, "energy", [power * .11 * flick(f, 3) for f in range(1, FRAMES + 1)])
    for f in range(1, FRAMES + 1): hi.location = (x + .035 * math.sin(f * .61), y + .03 * math.sin(f * .47 + 2), z + scale * (.34 + .05 * math.sin(f * .83 + 1))); hi.keyframe_insert("location", frame=f)
    sp = emit("ACV_ember_spark", "#ff8a24", 22); R = random.Random(5)
    for i in range(sparks):      # thin, quick, drifting, gone after about a second
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=.0014, radius2=.0006, depth=R.uniform(.010, .022)); q_ = FB.new_obj(f"ACV_ember_spark_{i}", bm, [sp]); q_.visible_shadow = q_.visible_diffuse = False; f = R.randint(-40, 24)
        while f < FRAMES:
            life = R.randint(22, 46); a_, b_ = R.gauss(0, .06), R.gauss(0, .06); vx, vy, vz = R.gauss(.004, .16) / 24, R.gauss(0, .16) / 24, R.uniform(.55, 1.25) / 24; w = R.uniform(.004, .016); ph = R.uniform(0, 6.3); last = None
            for j in range(0, life + 1, 2):
                po = Vector((x + a_ + vx * j + w * math.sin(j * .35 + ph), y + b_ + vy * j + w * math.cos(j * .29 + ph), z + .22 + vz * j * (1 - j / life * .35))); q_.location = po; q_.keyframe_insert("location", frame=f + j)
                if last is not None: q_.rotation_euler = (po - last).to_track_quat("Z", "Y").to_euler(); q_.keyframe_insert("rotation_euler", frame=f + j)
                q_.scale = (1, 1, 1) if 0 < j < life else (0, 0, 0); q_.keyframe_insert("scale", frame=f + j); last = po
            f += life + R.randint(2, 60)
    return hi


def flat_stone(n, x, y, rx, ry, top, seed, stone, h=.42, bump=.06):
    """a natural flat rock, its top at the height `top`"""
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); cut = r.normal(size=(9, 3)); cut[:, 2] *= .4; cut /= np.linalg.norm(cut, axis=1)[:, None]; cd = r.uniform(.74, .93, 9)
    for v_ in bm.verts:
        q = np.array(v_.co)
        for c_, d0 in zip(cut, cd): q = q - c_ * max(0.0, float(c_ @ q) - d0) * .90
        q[2] = min(q[2], .42 + .035 * math.sin(3 * q[0] + seed) + .025 * math.sin(4.1 * q[1] + 2 * seed) + (q[2] - .42) * .06); v_.co = Vector(q)
    o = FB.new_obj(n, bm, [stone]); o.scale = (rx, ry, h); o.location = (x, y, top - h * .42); o.rotation_euler = (0, 0, r.uniform(-.5, .5)); C.uv_metres(o); [setattr(p, "use_smooth", True) for p in o.data.polygons]; tx = bpy.data.textures.new(n, "CLOUDS"); tx.noise_scale = .22; d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = bump; d.mid_level = .5; return o


def lamp_body(name, c, s=1.25, stone=None, seed=1, ground=0.0):
    """the dark frame of a hurricane lantern round a far flame at c (tank, 2 side tubes, cap, handle), on a flat stone. Only the tank throws a shadow: it keeps the stone from burning out, as in a real lantern"""
    pm = bpy.data.materials.get("ACV_lampframe") or FB.flat("ACV_lampframe", FB.srgb("#1d2224"), rough=.45, metal=.5); c = Vector(c); z0 = -.17
    def part(nm, prims, shadow):
        bm = bmesh.new()
        for (x, z, r1, r2, h, n) in prims: q = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h); bmesh.ops.translate(bm, vec=(x, 0, z + z0), verts=q["verts"])
        o = FB.new_obj(f"ACV_lampframe_{nm}_{name}", bm, [pm], smooth=True); o.location = c; o.scale = (s,) * 3; o.rotation_euler = (0, 0, (seed * 1.7) % 1.0 - .5); o.visible_shadow = shadow; return o
    part("tank", [(0, .035, .085, .080, .07, 24)], True); part("top", [(0, .088, .045, .036, .034, 16), (0, .262, .066, .076, .012, 24), (0, .290, .074, .030, .050, 24), (0, .322, .026, .022, .022, 16), (-.080, .165, .0085, .0085, .21, 8), (.080, .165, .0085, .0085, .21, 8), (-.040, .268, .008, .008, .012, 8), (.040, .268, .008, .008, .012, 8)], False)
    h_ = K.tube(f"ACV_lampframe_handle_{name}", [(.080 * math.cos(a), 0, .285 + .105 * math.sin(a) + z0) for a in np.linspace(0, math.pi, 14)], .0042, pm, 6); h_.location = c; h_.scale = (s,) * 3; h_.rotation_euler = (0, 0, (seed * 1.7) % 1.0 - .5); h_.visible_shadow = False
    if stone: flat_stone(f"ACV_lampstone_{name}", c.x, c.y, .27, .21, c.z + z0 * s + .004, 60 + seed, stone, h=max(.30, (c.z + z0 * s - ground) * 2.2), bump=.014)


def halo(name, loc, r, strength, colour=(1, .50, .18), power=2.4):
    """the glow of a light in the mist: a soft round card that always faces the camera (put face(cam) after the camera is made)"""
    m = bpy.data.materials.new("ACV_lantern_halo_" + name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); t = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (*colour, 1); tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeVectorMath"); gr.operation = "LENGTH"; L.new(tc.outputs["Object"], gr.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(gr.outputs["Value"], mr.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power; L.new(mr.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength; L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], em_.inputs[1]); L.new(t.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], ou.inputs[0]); m.cycles.emission_sampling = "NONE"
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1); o = FB.new_obj("ACV_lantern_halo_" + name, bm, [m]); o.scale = (r,) * 3; o.location = loc; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o["halo"] = 1; return o, mu


def soft_foot(part):
    """glow domes over far towns rise softly from the ground, instead of being cut by it in a straight line (call it after the halos are made)"""
    for o in bpy.data.objects:
        if "halo" not in o or part not in o.name: continue
        N, L = o.data.materials[0].node_tree.nodes, o.data.materials[0].node_tree.links; em = next(x for x in N if x.type == "EMISSION"); src = em.inputs["Strength"].links[0].from_socket
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(next(x for x in N if x.type == "TEX_COORD").outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = -.08; mr.inputs[2].default_value = .14; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1; L.new(sp.outputs["Y"], mr.inputs[0])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(src, mu.inputs[0]); L.new(mr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], em.inputs["Strength"]); o.location.z += .08 * o.scale.x


def face(cam):
    for q in bpy.data.objects:
        if "halo" in q: c = q.constraints.new("TRACK_TO"); c.target = cam; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"


def dim(prefixes, k):
    """darker colours for some materials, after recolour"""
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.name.startswith(tuple(prefixes)): continue
        N, L = m.node_tree.nodes, m.node_tree.links
        for B in [q for q in N if q.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT")]:
            s = B.inputs["Base Color" if B.type == "BSDF_PRINCIPLED" else "Color"]; v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs["Scale"].default_value = k
            if s.links: L.new(s.links[0].from_socket, v.inputs[0])
            else: v.inputs[0].default_value = tuple(s.default_value)[:3]
            L.new(v.outputs[0], s); n += 1
    return n


def firewood(cp, x, y, z, n=9, seed=4):
    """sticks leaning on each other, black where they meet"""
    r = random.Random(seed)
    for i in range(n): t = i * 6.283 / n + r.uniform(-.25, .25); f_ = r.uniform(.24, .36); h = r.uniform(.24, .42); o_ = r.uniform(-.02, .10); rr = r.uniform(.013, .024); p, q = Vector((x + f_ * math.cos(t), y + f_ * math.sin(t), z + rr * .4)), Vector((x - o_ * math.cos(t), y - o_ * math.sin(t), z + h)); m = p.lerp(q, .42); C.cyl(f"ACV_stick_f{i}", tuple(p), tuple(m), rr, cp.M["pole"], seg=9, r2=rr * .85); C.cyl(f"ACV_burnt_f{i}", tuple(m), tuple(q), rr * .85, cp.char, seg=9, r2=rr * .5)


def stars(n, az=(-70, 70), el=(13, 60), seed=9, strength=1.7, size=(.26, .30, .34, .34, .42, .55, .80)):
    rs = random.Random(seed); m = emit("ACV_star", "#dfeaff", strength); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); sm = bpy.data.meshes.new("ACV_star"); bm.to_mesh(sm); bm.free(); sm.materials.append(m)
    for i in range(n): a, e_ = math.radians(rs.uniform(*az)), math.radians(rs.uniform(*el)); o = bpy.data.objects.new(f"ACV_star_{i}", sm); C.col().objects.link(o); o.location = (900 * math.sin(a) * math.cos(e_), 900 * math.cos(a) * math.cos(e_), 900 * math.sin(e_)); o.scale = (rs.choice(size),) * 3; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def radio(x, y, z, rot, M, dial=0.0):
    """Chapter II's small transistor radio, no brand; dial > 0 = its little window is lit"""
    root = bpy.data.objects.new("ACV_radio_root", None); C.col().objects.link(root); P_ = []; gl = emit("ACV_ember_dial", "#ffb35c", dial) if dial else M["glass"]
    def b(n, c, s, m_, r=.003): o = C.box("ACV_radio_" + n, c, s, m_, rnd=r); P_.append(o); return o
    def t(n, p, q, r, m_): o = C.cyl("ACV_radio_" + n, p, q, r, m_, seg=20); P_.append(o); return o
    b("body", (0, 0, .062), (.205, .052, .124), M["black"], .010); b("face", (0, -.0255, .062), (.190, .004, .110), M["grey"], .004); b("window", (.043, -.0285, .092), (.092, .003, .030), gl, .002); b("needle", (.030, -.0302, .092), (.0016, .001, .024), M["steel"], 0)
    for r_ in range(5):
        for k in range(1 if r_ == 0 else r_ * 6): an = 2 * math.pi * k / max(1, r_ * 6); t(f"h{r_}_{k}", (-.052 + math.cos(an) * r_ * .0088, -.0272, .062 + math.sin(an) * r_ * .0088), (-.052 + math.cos(an) * r_ * .0088, -.0290, .062 + math.sin(an) * r_ * .0088), .0030, M["black"])
    for i, kx in enumerate((.024, .066)): t(f"k{i}", (kx, -.027, .040), (kx, -.038, .040), .0125, M["black"])
    P_.append(K.tube("ACV_radio_handle", [(-.095, 0, .118), (-.09, 0, .150), (0, 0, .160), (.09, 0, .150), (.095, 0, .118)], .005, M["black"], 2)); t("aer1", (.088, .012, .122), (.150, .040, .300), .0028, M["steel"]); t("aer2", (.150, .040, .300), (.196, .061, .432), .0018, M["steel"])
    for o in P_: o.parent = root
    root.location = (x, y, z); root.rotation_euler.z = rot; return root


# ---------------------------------------------------------------- an SLR of the early 90s, no name on it
def slr(name, M_, long=False):
    """x = its width, -y = where it looks, z = up; its foot in the middle at 0. Returns where the strap is tied (2 places)"""
    ch = grain(solid("ACV_sub_chrome", "#a4a9a6", .34, 1.0), 900, .20, .0001); bl = grain(solid("ACV_sub_leather", "#191c1d", .60), 1400, .55, .0003); bk = solid("ACV_sub_black", "#131516", .38); rub = solid("ACV_sub_rubber", "#0f1112", .72); gl = solid("ACV_sub_lensglass", "#0b1a22", .05); next(n for n in gl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 1.0; wh = solid("ACV_sub_mark", "#c9ccc6", .6); P_ = []
    B_ = lambda n, it, m, r=.0015: P_.append(Y.boxes(f"{name}_{n}", it, m, r)); cy = lambda n, p, q, r, m, seg=40, r2=None: P_.append(C.cyl(f"{name}_{n}", p, q, r, m, seg=seg, **({} if r2 is None else dict(r2=r2))))
    B_("base", [((0, 0, .004), (.143, .049, .008))], ch, .0025); B_("body", [((0, 0, .036), (.140, .046, .057))], bl, .008); B_("top", [((0, 0, .0715), (.143, .049, .016))], ch, .004)
    V = [(-.030, -.024, .079), (.030, -.024, .079), (.030, .022, .079), (-.030, .022, .079), (-.0165, -.0265, .100), (.0165, -.0265, .100), (.0165, .018, .102), (-.0165, .018, .102)]; pr = K.mesh(f"{name}_prism", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [ch], smooth=False, bevel=.003, seg=3); P_.append(pr); B_("shoe", [((0, -.002, .1035), (.021, .019, .003))], bk, .0006)
    cy("dial", (-.040, .002, .079), (-.040, .002, .0885), .0095, ch, 36); cy("dialtop", (-.040, .002, .0885), (-.040, .002, .0892), .0070, bk, 30); cy("button", (-.0245, -.010, .079), (-.0245, -.010, .0845), .0042, ch, 24); cy("wind", (-.058, .002, .079), (-.058, .002, .0850), .0100, ch, 36); B_("lever", [((-.071, .010, .0830), (.030, .007, .0026))], bk, .001); cy("rewind", (.052, 0, .079), (.052, 0, .0870), .0115, ch, 36); B_("crank", [((.052, 0, .0885), (.019, .005, .0022))], ch, .0008); cy("mount", (0, -.022, .042), (0, -.0315, .042), .0330, ch, 56)
    if long: seg = ((-.031, -.058, .0325, bk), (-.058, -.100, .0345, rub), (-.100, -.118, .0350, bk), (-.118, -.1205, .0355, ch), (-.1205, -.190, .0420, bk), (-.190, -.255, .0445, rub)); end, rl = -.255, .0400
    else: seg = ((-.031, -.040, .0315, bk), (-.040, -.057, .0325, rub), (-.057, -.063, .0300, bk), (-.063, -.069, .0290, bk)); end, rl = -.069, .0215
    for i, (a, b, r, m) in enumerate(seg): cy(f"lens{i}", (0, a, .042), (0, b, .042), r, m, 64)
    for i in range(28 if not long else 34):      # the ribs of the focus ring
        a, b, r = (-.041, -.056, .0325) if not long else (-.062, -.096, .0345); t = i * 6.283 / (28 if not long else 34); P_.append(C.cyl(f"{name}_rib{i}", (math.cos(t) * r, a, .042 + math.sin(t) * r), (math.cos(t) * r, b, .042 + math.sin(t) * r), .0010, rub, seg=6))
    ring = K.lathe(f"{name}_front", [(rl * .94, .0), (rl * .97, .0052), (rl * 1.05, .0056), (rl * 1.08, .0)], bk, 64); g = K.lathe(f"{name}_glass", [(0, .0046), (rl * .30, .0043), (rl * .60, .0032), (rl * .88, .0010), (rl * .95, .0)], gl, 64)
    for o in (ring, g): o.matrix_world = Matrix.Translation((0, end, .042)) @ Matrix.Rotation(math.pi / 2, 4, "X"); P_.append(o)
    cy("dot", (.0, -.0325, .0745), (.0, -.0335, .0745), .0016, wh, 12); lug = []
    for s in (-1, 1): P_.append(K.tube(f"{name}_lug{s}", [(s * .0735 + .0042 * math.cos(t), 0, .068 + .0042 * math.sin(t)) for t in np.linspace(0, 6.283, 14)], .0009, ch, 2)); lug.append(M_ @ Vector((s * .0745, 0, .0640)))
    bpy.context.view_layer.update()      # a new cylinder knows its place only after this
    for o in P_: o.matrix_world = M_ @ o.matrix_world
    return lug


def strap(name, pts, w, mat, up=None, thick=.0016, ends=.10, thin=.30):
    """a flat band along points; up = the way its flat side looks at each point"""
    q = [Vector(p) for p in Q.spline([tuple(p) for p in pts], 160)]; U = [Vector(u) for u in Q.spline([tuple(u) for u in (up or [(0, 0, 1)] * len(pts))], 160)]; V = []
    for i, p in enumerate(q):
        d = (q[min(len(q) - 1, i + 1)] - q[max(0, i - 1)]).normalized(); u = (U[i] - d * U[i].dot(d)).normalized(); s = d.cross(u) * w / 2; t = i / (len(q) - 1); k = min(1, min(t, 1 - t) / ends); s = s * (thin + (1 - thin) * float(SS(k))); V += [tuple(p - s), tuple(p + s)]
    F_ = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(q) - 1)]; o = K.mesh(name, V, F_, mat, smooth=False); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = thick; so.offset = 1; return o


def drop(x, y, z=6.0, skip=()):
    """the height of whatever lies under (x, y), and which way it faces"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); p = Vector((x, y, z))
    for _ in range(12):
        ok, h, n, _i, ob, _m = bpy.context.scene.ray_cast(dg, p, Vector((0, 0, -1)))
        if not ok: return 0.0, Vector((0, 0, 1))
        if not any(ob.name.startswith(s) for s in skip): return h.z, n
        p = h - Vector((0, 0, .001))
    return 0.0, Vector((0, 0, 1))
