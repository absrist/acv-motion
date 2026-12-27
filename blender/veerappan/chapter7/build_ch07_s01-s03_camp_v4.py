"""CH07 S01 and S03 (Mac, 26 Dec 2026), on the ground of Chapter V's camp (chapter5/build_ch05_camp_v1.py by the PC: read, not changed; its text is run with a few parts exchanged).
  S01 the path at night: we walk round the trunks, 1 torch from behind us, a trunk close to the lens hides the path, and behind it, very far, stands 1 tiny warm light: the camp. Nobody, no number of people, no place name
  S03 the camp at first light: a low quarter circle round the dead fire, the stones slide past the lens; behind the 1st folded blanket lies a 2nd one, it only shows at the end
  SHOT=S01 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s01-s03_camp_v4.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); W = os.environ.get("SHOT", "S01"); os.environ.setdefault("FB1_FRAMES", {"S01": "528", "S03": "504"}[W]); os.environ["SHOT"] = "S08" if W == "S03" else "S09"; os.environ.setdefault("MIST", ".96"); os.environ.setdefault("GRASS", "26000" if W == "S03" else "42000"); SRC = os.path.join(VEER, "chapter5", "build_ch05_camp_v1.py"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter3")]
s = open(SRC).read()
import inspect, ch03_trees as T_      # v3 (full-size check, 27 Dec): the feet of the trees are round, not 20-cornered
fs_ = inspect.getsource(T_.foot); assert fs_.count("rn.uniform(0, 6), 20;") == 1; exec(compile(fs_.replace("rn.uniform(0, 6), 20;", "rn.uniform(0, 6), 84;"), "foot84", "exec"), T_.__dict__)
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:70]; s = s.replace(a, b)
def cut(a, b, new=""):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
cut('# ---------------------------------------------------------------- cameras', 'sc.render.use_motion_blur', ''); s = s[:s.index('sc.render.use_motion_blur')]
cut('if SHOT == "S08":\n    # 26 Dec', 'if SHOT == "S10":\n    rope')      # no men, no lanterns in hands
if W == "S01":
    r('RAD = lambda X, Y:', '''PX = lambda y: 1.05 * np.sin((np.asarray(y, float) + 6) * .27) * SS((8.5 - np.asarray(y, float)) / 6) + 1.25 * SS((np.asarray(y, float) - 1) / 6) + .012 * np.clip(np.asarray(y, float) - 7, 0, 99)
EDGE = lambda X, Y: 3.3 + (np.abs(np.asarray(X, float) - PX(Y)) - .42) * 2.6
RAD = lambda X, Y:''')
    cut('def H(X, Y):', 'earth = photo_grey', '''def H(X, Y):
    d = np.abs(X - PX(Y)); return .16 * Q.fbm(X, Y, 5, 3, 4) * SS((d - .3) / 1.6) + .016 * Q.fbm(X, Y, .9, 3, 8) + .55 * Q.fbm(X, Y, 19, 2, 6) * SS((d - 2) / 9) - .05 * np.exp(-(d / .5) ** 2) + np.clip((np.abs(X) - 12) / 50, 0, 1) ** 1.2 * 9 + .085 * np.exp(-(np.hypot(X - .52, Y - 8.05) / (.98 + .16 * Q.fbm(X, Y, .5, 2, 31))) ** 4)
''')      # v3: the soil rises a little at the foot of the big tree
    r('-8, 8, -7, 8, (400, 375)', '-8, 8, -9, 32, (320, 820)'); r('r_ = RAD(v_[:, 0], v_[:, 1])', 'r_ = EDGE(v_[:, 0], v_[:, 1])'); r('abs(x) < 7.9 and -6.9 < y < 7.9 and RAD(x, y) < 3.6', 'abs(x) < 7.9 and -8.9 < y < 31 and EDGE(x, y) < 3.6')
    cut('for i in range(230): q = abs', '# ---------------------------------------------------------------- blankets')      # no fire on the path
    cut('C.terrain("ACV_ash_bed"', '# ---------------------------------------------------------------- blankets')
    r('if SHOT == "S09": RING =', '''TRUNK = (.52, 8.05); LX_, LY_ = 2.55, 64.0
RING = [(*TRUNK, 0, 14.5), (-.95, -3.2, 1, 12.0), (1.95, -1.1, 2, 12.5), (-.55, 1.9, 0, 12.0), (2.55, 4.4, 1, 13.0), (-1.7, 5.6, 2, 12.0), (3.5, 9.6, 0, 12.0)]; q_ = random.Random(5); n_ = 0
while len(RING) < 40 and n_ < 9000:
    n_ += 1; x, y = q_.uniform(-13, 13), q_.uniform(-6, 17)
    if abs(x - float(PX(y))) < 1.5 or abs(x - (1.3 + (y - 6.6) * (LX_ - 1.3) / (LY_ - 6.6))) < 1.1 and y > 6 or any(math.hypot(x - a, y - b) < 2.5 for a, b, *_ in RING): continue
    RING.append((x, y, q_.randrange(3), q_.uniform(10.5, 13)))
if SHOT == "never": RING =''')
    r('gap = lambda x, y:', 'gap = lambda x, y: abs(x - (1.3 + (y - 6.6) * (LX_ - 1.3) / (LY_ - 6.6))) < 1.0 + .010 * (y - 7) and y > 5\ngap_ = lambda x, y:'); r('and y < 60', 'and y < 74')
    r('bush = [(-5.6', 'bush = [(-3.4, 1.0, 1.5), (3.9, 2.4, 1.7), (-3.0, 7.6, 1.6), (4.8, 7.4, 1.9), (-4.4, -2.4, 1.5), (4.2, -2.6, 1.4), (-2.6, 12.0, 1.8), (5.4, 13.0, 2.0)]\nbush_ = [(-5.6')
    r('x, y = rs.uniform(-13, 13), rs.uniform(-9, 15); r = float(RAD(x, y))', 'x, y = rs.uniform(-7, 8), rs.uniform(-8, 20); r = float(EDGE(x, y)) * .92'); r('BED = [(-1.9, 1.2, .5, 1.0, .25), (.4, 2.7, .5, 1.0, 1.3), (2.6, 1.6, .5, 1.0, -.5), (2.5, -.5, .5, 1.0, 1.1), (-4.35, 2.65, 1.65, 1.25, .66)] if DAY else [(-4.35, 2.65, 1.5, 1.1, .66)]', 'BED = []')
    r('if r < 14.5 or', 'if r < 14.5 and y < 14 or y < 17.5 and abs(x) < 13.5 and y > -7 or')
else:
    r('for i, (x, y, rot, k) in enumerate(((-1.75, .35, .25, 0), (-1.15, 1.95, -.35, 1), (.55, 2.25, .18, 2), (-1.35, -1.25, .75, 3), (3.15, 2.15, -.5, 0))): folded(f"ACV_blanket_{i}", x, y, rot, k)', '''GS = open(os.path.join(VEER, "chapter7", "build_ch07_s04_gift_v4.py")).read(); GS = GS[GS.index("def stack("):GS.index("# ---- the dhoti in front")]
    for a_, b_ in ((".0055 * (1 - lobe)", ".010 * (1 - lobe)"), (".0022 * math.sin", ".0035 * math.sin"), ("** 16 + abs(b / m_) ** 16) ** (-1 / 16)", "** 6 + abs(b / m_) ** 6) ** (-1 / 6)"), ("h * .30 *", "h * .46 *"), (".0012 * min(1,", ".004 * min(1,")): assert GS.count(a_) == 1, a_; GS = GS.replace(a_, b_)
    i_ = GS.index("w / 2 - abs(v.x) if"); j_ = GS.index("1 + v.x", i_); GS = GS[:i_] + "v.x * .5" + GS[j_ + len("1 + v.x"):]; assert GS.count("v.y + (0 if abs(f.normal.z) > .5 else v.z))") == 1; GS = GS.replace("v.y + (0 if abs(f.normal.z) > .5 else v.z))", "(v.y + (0 if abs(f.normal.z) > .5 else -v.z)) * .5)")
    exec(compile(GS, "stack", "exec"), globals())
    def topb(k):      # a soft, thick wool: it sags at the edges and has a few low waves
        def f(x, y): e = float(SS(max(0, min(1, (.32 - abs(x)) / .17, (.232 - abs(y)) / .13)))); return .034 * e + e * (.007 * math.sin(x * 9 + k + 1.6 * math.sin(y * 6)) + .006 * math.sin(y * 11 + 2 * k + x * 4))
        return f
    for i_, (x_, y_, a_, w_, l_, h_) in enumerate(((.78, 1.78, -.16, .64, .46, .105), (1.62, 2.40, -.10, .60, .45, .092))): o_ = stack(f"ACV_blanket_{i_}", M["jute"], w_, l_, h_, 4, topb(i_ * 2.1), y_, x_, a_, 11 + i_); o_.location.z = min(gz(x_ + p_, y_ + q_) for p_ in (-.25, 0, .25) for q_ in (-.18, 0, .18)) - .004
    sys.path.insert(0, os.path.join(VEER, "chapter6")); import kit6 as K6; bw = [K6.weave(K6.stripes(solid(f"ACV_blanketwool_{i}", c, .95), d, ((.075, .115), (.128, .138)), w_), .0024, .0005, .26) for i, (c, d, w_) in enumerate((("#8f938c", "#3d4a4a", .64), ("#6a7270", "#a9aea6", .60)))]
    for i in (0, 1): o_ = bpy.data.objects[f"ACV_blanket_{i}"]; [setattr(sl, "material", bw[i]) for sl in o_.material_slots]''')
    r('K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + hr + .03), tuple((p + q) / 2 + Vector((0, 0, (g0 + hr) / 2 - .05))), tuple(q)], .007, M["jute"], 2)', 'K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + hr + .03), tuple((p + q) / 2 + Vector((0, 0, (g0 + hr) / 2 - .05))), (q.x, q.y, q.z + .07)], .007, M["jute"], 2); C.cyl(f"ACV_peg_e{i}", (q.x - .015 * e_, q.y, q.z - .08), (q.x + .05 * e_, q.y, q.z + .15), .017, M["pole"], seg=9)')      # v3: a peg where the rope ends
    cut('    th = Q.thrown_sheet(', '# ---------------------------------------------------------------- the shelter')
    r('elif DAWN: LOW, TOP, SK, SN = (.060, .090, .094), (.026, .044, .049), E("SKY", ".85"), E("SUN", "1.3")', 'elif DAWN: LOW, TOP, SK, SN = (.142, .190, .192), (.070, .102, .108), E("SKY", ".95"), E("SUN", "1.5")')
    r('"S08": "1.2"}.get', '"S08": ".85"}.get'); r('"S08": .8, "S10"', '"S08": .75, "S10"')
    r('E("AZ", "262"', 'E("AZ", "58"'); r('star = emit(', 'star = None and emit('); cut('    star = None', 'log("recolour"', '    pass\n'); r('E("TX", "-3.75"), E("TY", "2.9")', 'E("TX", "-2.9"), E("TY", "5.2")')
s = s.replace('__file__', 'SRC')
exec(compile(s, SRC, "exec"))
import ch07_cam as MV
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
if W == "S01":
    WS = open(os.path.join(VEER, "chapter6", "wood6.py")).read(); i_ = WS.index("def flat_stone("); exec(compile(WS[i_:WS.index("def lamp_body(")], "stone", "exec"), globals())      # v3: the far light is a lantern on a stone, it does not hang in the air
    gl_ = gf(LX_, LY_); flat_stone("ACV_lampstone", LX_, LY_, .42, .34, gl_ + E("STONEZ", ".34"), 63, photo_grey("ACV_lamprock", "concrete_wall_006", "#3a3f3c", "#80847d", (.62, .9), .9, nstr=.9), h=1.5, bump=.03)
    an_ = [(n, m_) for m_ in bpy.data.materials if m_.node_tree for n in m_.node_tree.nodes if n.label == "ACV_air"]; e0_, m0_ = an_[0]; mr_ = next(n for n in m0_.node_tree.nodes if n.type == "MAP_RANGE" and n.outputs[0].links and n.outputs[0].links[0].to_node.type == "MIX_SHADER"); log("haze of", m0_.name, [round(mr_.inputs[k_].default_value, 3) for k_ in (1, 2, 4)])
    Q.air([bpy.data.materials["ACV_lamprock"]], mr_.inputs[1].default_value, mr_.inputs[2].default_value, mr_.inputs[4].default_value * .97, tuple(e0_.inputs[0].default_value)[:3], e0_.inputs[1].default_value)
    lp = lamp("camp", LX_, LY_, gl_ + E("STONEZ", ".34") + .212, E("LAMPW", "90"), E("HALO_R", "2.7")); yy = lambda y, h: (float(PX(y)), y, gn(float(PX(y)), y) + h); L_ = (LX_, LY_, gl_ + .47)
    KEYS = [(0, yy(-6.6, 1.42), yy(-2.2, 1.25), yy(-3.2, 1.0)), (.22, yy(-4.2, 1.42), yy(-.2, 1.30), yy(-1.1, 1.0)), (.46, yy(-1.4, 1.42), yy(2.6, 1.32), yy(1.9, 1.0)), (.72, yy(2.3, 1.42), (.62, 7.2, gn(.5, 7) + 1.35), (.5, 8, 1.2)), (.88, (.62, 5.0, gn(.6, 5) + 1.43), (.80, 9.6, gn(.6, 8) + 1.40), (.5, 8, 1.2)), (1, (1.36, 6.5, gn(1.3, 6.5) + 1.45), (1.36 + (LX_ - 1.36) * .12 - .10, 6.5 + 57.5 * .12, gn(1.3, 6.5) + 1.45 + (L_[2] - gn(1.3, 6.5) - 1.45) * .12), (1.7, 24, 1.4))]
    cam = MV.path(FRAMES, KEYS, lens=E("LENS", "28"), fstop=E("FST", "4.0"), a=.12, hold=60)
    ld = bpy.data.lights.new("ACV_torch", "SPOT"); ld.energy = E("TORCH", "420"); ld.color = (1.0, .84, .62); ld.spot_size = math.radians(46); ld.spot_blend = .75; ld.shadow_soft_size = .035; to = bpy.data.objects.new("ACV_torch", ld); C.col().objects.link(to); to.visible_glossy = False; to.rotation_mode = "QUATERNION"; pq = None
    for f in range(1, FRAMES + 1):
        sc.frame_set(f); mw = cam.matrix_world; t = f / 24; u = float(SS((f - (FRAMES - 150)) / 100)); to.location = mw @ Vector((.42 + .03 * math.sin(t * 5.2), -.22 + .02 * math.sin(t * 10.4), .55)); yaw = .20 * math.sin(t * .72 + .6) + .09 * math.sin(t * 1.65); pit = -.10 + .05 * math.sin(t * 1.1 + 2)
        d = mw.to_3x3() @ Vector((math.sin(yaw) * (1 - u) + .10 * u, math.sin(pit) * (1 - u) - .36 * u, -1)); q = d.to_track_quat("-Z", "Y")      # at the end the torch sinks to the ground: the far light stands alone
        if pq and q.dot(pq) < 0: q.negate()
        pq = q.copy(); to.rotation_quaternion = q; ld.energy = E("TORCH", "420") * (1 - .30 * u) * (1 - .55 * float(SS((f - 250) / 110))); to.keyframe_insert("location", frame=f); to.keyframe_insert("rotation_quaternion", frame=f); ld.keyframe_insert("energy", frame=f)
    import glow_soft_v1 as GL; GL.soft(bpy.data.materials["ACV_lantern_halo"], E("HALO_K", ".32"), E("HALO_A", ".045"), E("HALO_E", ".7"))      # v4: bright only at the flame, then a long weak tail: no ball, no rim (PC, 27 Dec)
    for q in [lp] + list(lp.children):      # the far light is only there from the moment the big trunk hides its place
        for f, h_ in ((1, True), (int(E("SHOWF", "392")), False)): q.hide_render = h_; q.keyframe_insert("hide_render", frame=f)
    for q in bpy.data.objects:
        if "halo" in q:
            r0 = q.scale.x; q.scale = (r0 * .45,) * 3      # v3: the glow stands more than half way to us, always in line with the flame: the ground does not cut it
            for f in range(int(E("SHOWF", "392")) - 2, FRAMES + 2): sc.frame_set(f); q.location = (cam.matrix_world.translation - Vector((LX_, LY_, gl_ + E("STONEZ", ".34") + .212))) * .55; q.keyframe_insert("location", frame=f)
            c_ = q.constraints.new("TRACK_TO"); c_.target = cam; c_.track_axis = "TRACK_Z"; c_.up_axis = "UP_Y"
    # v4 (27 Dec, the PC's find in X S18): the torch lights the feet of the trunks, so grass hides the line where they meet the ground
    rg = random.Random(77); tf = []
    for q in [o for o in bpy.data.objects if o.type == "MESH" and o.data.name.startswith("ACV_foot_")]:
        p0 = q.matrix_world.translation
        if not (-8 < p0.y < 16 and abs(p0.x - float(PX(p0.y))) < 3.2): continue
        n_ = 84; vs = [q.matrix_world @ v.co for v in q.data.vertices]
        for i in range(n_):
            c_ = [vs[j * n_ + i] for j in range(len(vs) // n_)]; h_ = [p.z - gz(p.x, p.y) for p in c_]; j = next((j for j in range(len(h_) - 1) if h_[j] <= 0 < h_[j + 1]), None)
            if j is None: continue
            p = c_[j].lerp(c_[j + 1], -h_[j] / (h_[j + 1] - h_[j])); d_ = Vector((p.x - p0.x, p.y - p0.y, 0)).normalized()
            for _ in range(int(E("FEET", "3"))):
                if rg.random() > .35 + .65 * float(SS((Q.fbm(p.x, p.y, .35, 2, 19) + .45) / .5)): continue
                e_ = rg.uniform(.0, .06) if rg.random() < .6 else rg.uniform(.05, .24); x, y = p.x + d_.x * e_, p.y + d_.y * e_; tf.append((x, y, gz(x, y) - .012, rg.randrange(4), rg.uniform(.45, .95)))
    Q.put("ACV_grass_feet", GP, tf, 13); log("grass at the feet", len(tf))
    EX = "1.35"
else:
    P_ = lambda a, rad, h: (rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a)), gz(rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a))) + h)
    KEYS = [(0, P_(196, 1.42, .245), (.34, .82, .10), (0, 0, .06), 0, 30), (.34, P_(226, 1.40, .27), (.46, .98, .10), (.2, .4, .06), 0, 30), (.68, P_(260, 1.42, .33), (.80, 1.45, .09), (.7, 1.6, .1), 0, 33), (1, P_(312, 1.38, .50), (1.20, 2.00, .26), (1.0, 1.95, .1), 0, 41)]; cam = MV.path(FRAMES, KEYS, fstop=E("FST", "4.0"), a=.14, hold=60)
    # a thread of smoke over the ash, almost nothing
    m = bpy.data.materials.new("ACV_smoke_thread"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (.30, .37, .37, 1); em_.inputs[1].default_value = E("SMK", "1.0"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
    def mt(op, a, b=None, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if hasattr(v, "links"): L.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    v = sp.outputs[1]; tm = N.new("ShaderNodeValue"); tm.outputs[0].default_value = 0; tm.outputs[0].keyframe_insert("default_value", frame=1); tm.outputs[0].default_value = 2.4; tm.outputs[0].keyframe_insert("default_value", frame=FRAMES)
    for fc in m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k_, "interpolation", "LINEAR") for k_ in fc.keyframe_points]
    def nz(sc_, off): q = N.new("ShaderNodeTexNoise"); q.noise_dimensions = "1D"; q.inputs["Detail"].default_value = 2; q.inputs["Scale"].default_value = 1; L.new(mt("ADD", mt("MULTIPLY", mt("SUBTRACT", v, mt("MULTIPLY", tm.outputs[0], .55)), sc_), off), q.inputs["W"]); return q.outputs[0]
    cx = mt("ADD", .5, mt("MULTIPLY", mt("MULTIPLY", mt("SUBTRACT", nz(3.2, 3.0), .5), .95), mt("POWER", v, .8))); d = mt("ABSOLUTE", mt("SUBTRACT", sp.outputs[0], cx)); w_ = mt("ADD", .011, mt("MULTIPLY", v, .060)); g = mt("EXPONENT", mt("MULTIPLY", mt("POWER", mt("DIVIDE", d, w_), 2), -1)); fa = mt("MULTIPLY", mt("SMOOTH_MIN", mt("MULTIPLY", v, 14), 1, .3), mt("POWER", mt("SUBTRACT", 1, v), 1.6)); L.new(mt("MULTIPLY", mt("MULTIPLY", g, fa), E("SMOKE", ".13")), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
    o = K.mesh("ACV_smoke_thread", [(-.35, 0, 0), (.35, 0, 0), (.35, 0, 1.5), (-.35, 0, 1.5)], [(0, 1, 2, 3)], m); q = o.data.uv_layers.new(name="UVMap"); [setattr(q.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.location = (.02, .03, gz(0, 0) + .05); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; c_ = o.constraints.new("LOCKED_TRACK"); c_.target = cam; c_.track_axis = "TRACK_NEGATIVE_Y"; c_.lock_axis = "LOCK_Z"
    k_ = P.area("ACV_dawn_soft", (3.6, -1.6, 2.6), (1.1, 2.0, .1), (1.6, 1.0), E("SOFT", "70"), (.80, .95, .95)); k_.visible_glossy = False
    EX = ".95"
sc.render.use_motion_blur = False; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", EX), log)
