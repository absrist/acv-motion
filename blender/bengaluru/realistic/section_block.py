# Shot 7.3, a cut through the ground under a real street (run inside render_still.py with UL_BLOCK=section_block.py, look "hard", scene = UL_PLACE=onekm).
# The cut runs along 100 Feet Road, Indiranagar, on the west side of the footpath; everything on the camera's side is gone. TRUE SCALE: 1,500 feet = 457 m.
# Layers: red loam, weathered rock to about 30 m, then grey gneiss with cracks (CGWB, Bangalore city: 10 to 30 m weathered, granite and gneiss below).
# Env: SEC_STAGE = past (open ground, full well) | now (built over, dry) | deep (the wells down to 1,500 feet); SEC_S = middle of the close view, metres north of the road's middle.
STAGE = E("SEC_STAGE", "now"); C0 = np.array([-5274.62, 2490.53]); U_ = np.array([-.0445, .999]); U_ /= np.linalg.norm(U_); W_ = np.array([-U_[1], U_[0]]); OFF = float(E("SEC_OFF", "18.5")); S0 = float(E("SEC_S", "0")); rs = np.random.default_rng(73); FT = .3048
P3 = lambda s, n, z: (float(C0[0] + U_[0] * s + W_[0] * n), float(C0[1] + U_[1] * s + W_[1] * n), float(z))      # s north along the road, n west (towards the camera)
def sn(c): q = c[:, :2] - C0; return q @ U_, q @ W_
def rd(o): c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)
def wr(o, c): o.data.vertices.foreach_set("co", c.ravel()); o.data.update()
def lin8(h): v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v] + [1]
def mat8(name): m = bpy.data.materials.new(name); t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); return m, t, p, (lambda kind, **k: (lambda n: ([n.inputs[a].__setattr__("default_value", b) if a in n.inputs else setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new("ShaderNode" + kind)))
def mesh8(name, V, F, mats, mi=None, at=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    for k, v in (at or {}).items(): v = np.asarray(v, np.float32); a = me.attributes.new(k, "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT", "POINT"); a.data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def box8(V, F, s0, s1, n0, n1, z0, z1): k = len(V); V += [P3(s, n, z) for z in (z0, z1) for s, n in ((s0, n0), (s1, n0), (s1, n1), (s0, n1))]; F += [tuple(k + i for i in f) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
if STAGE != "past": _t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "night_block.py")).read(); exec(_t[_t.index("# ---- everything is wet"):_t.index("WATP = ")])
# ---- 1. take away what stands on the camera's side. Hidden things collapse into one point far below (quick, no rebuild) ----
HID = np.array([-5270., 2490., -9000.], np.float32); import bmesh; from mathutils import Vector
def islands(o):
    n = len(o.data.vertices); e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); l = np.arange(n)
    while True:
        m_ = np.minimum(l[e[:, 0]], l[e[:, 1]]); l2 = l.copy(); np.minimum.at(l2, e[:, 0], m_); np.minimum.at(l2, e[:, 1], m_); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == l).all(): break
        l = l2
    return np.unique(l, return_inverse=True)[1]
BOX = []
for nm in ("UL_buildings", "UL_roofs", "UL_slabs", "UL_stairrooms", "UL_tanks", "UL_lamps"):
    o = bpy.data.objects.get(nm)
    if not o: continue
    c = rd(o)
    if STAGE == "past": c[:] = HID; wr(o, c); o.hide_render = True; continue
    l = islands(o); k = l.max() + 1; s, n = sn(c); mx_, mn_ = np.full(k, -1e9), np.full(k, 1e9); np.maximum.at(mx_, l, n); np.minimum.at(mn_, l, n); gone = mx_ > OFF - .3
    if nm == "UL_buildings":      # a house the cut would slice goes as a whole, with its roof, slabs and tank
        st = np.where(gone & (mn_ < OFF))[0]; s1, s2 = np.full(k, 1e9), np.full(k, -1e9); np.minimum.at(s1, l, s); np.maximum.at(s2, l, s); BOX = [(s1[i] - .8, s2[i] + .8, mn_[i] - .8) for i in st]; print("section: houses on the cut line, taken away:", len(st), flush=True)
    else:
        cnt = np.bincount(l); ms, mn2 = np.bincount(l, s) / cnt, np.bincount(l, n) / cnt
        for a, b, n0 in BOX: gone |= (ms > a) & (ms < b) & (mn2 > n0)
    c[gone[l]] = HID; wr(o, c)
for o in list(sc.objects):
    if o.type != "MESH" or o.name.startswith("GPT_"): continue
    if o.name.startswith(("UL_T_", "UL_V_")):
        c = rd(o); s, n = sn(c); g_ = n > OFF - (1.5 if o.name.startswith("UL_T_") else 2.5)
        if o.name.startswith("UL_V_") and STAGE == "past": g_[:] = True
        if STAGE == "past": g_ |= (np.abs(s - S0) < 40) & (n > OFF - 26) & (rs.random(len(s)) < .55)
        c[g_] = HID; wr(o, c)
    elif o.name.startswith("UL_km_line"): o.hide_render = True
    elif o.name.startswith(("UL_land", "UL_foot", "UL_kerb", "UL_lane", "UL_median", "UL_road", "UL_edge")):
        if STAGE == "past" and not o.name.startswith("UL_land"): o.hide_render = True; continue
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=P3(0, OFF, 0), plane_no=(W_[0], W_[1], 0), clear_outer=True); b.to_mesh(o.data); b.free(); o.data.update()
ed = []
for nm in ("UL_land_near", "UL_land_far"): c = rd(bpy.data.objects[nm]); s, n = sn(c); k = np.abs(n - OFF) < .02; ed.append(np.c_[s[k], c[k, 2]] if nm.endswith("near") else np.c_[s[k], c[k, 2]][np.abs(s[k]) > 905])
ed = np.concatenate(ed); ed = ed[ed[:, 0].argsort()]; LIFT = 0. if STAGE == "past" else .12; top = lambda s: np.interp(s, ed[:, 0], ed[:, 1]) + LIFT; ZT = float(top(S0)); print("section: ground at the cut", round(ZT, 2), "level", round(LVL, 2), flush=True)
if STAGE != "past" and float(E("SEC_FRONTS", "150" if STAGE == "now" else "0")) > 0:             # shops, frames, AC units on the houses across the road
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fronts.py")).read()); fronts((float(C0[0] + W_[0] * 30), float(C0[1] + W_[1] * 30)), float(E("SEC_FRONTS", "150" if STAGE == "now" else "0")), lambda m_, n_: -32 < float((m_[:2] - C0) @ W_) < -13 and float(n_[:2] @ W_) > .8)
if STAGE != "past" and E("SEC_K2", "1") == "1": exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit2.py")).read()); k2_swap(False, .8); k2_settle()      # the shared textured vehicles (user, 2 Jan: "the vehicle details aren't updated yet"); SEC_K2=0 = the old simple ones
if STAGE != "past":      # this shot counts nothing: no red two-wheelers, mixed colours as on the road
    for nm, cols in (("UL_two_wheeler", ("#1B1D20", "#2A3340", "#5A1F1C", "#70757A", "#23384A")), ("UL_car", ("#E6E6E2", "#A7ABAE", "#3A3E43", "#7C1F1E", "#27405C", "#C9C5BA")), ("UL_bus", ("#2F5E8C", "#8C3A2C", "#3E6B45", "#B8B2A2"))):
        mv = bpy.data.materials.get(nm)
        if not mv: continue
        tv = mv.node_tree; pv = next(n for n in tv.nodes if n.type == "BSDF_PRINCIPLED"); oi, rv = tv.nodes.new("ShaderNodeObjectInfo"), tv.nodes.new("ShaderNodeValToRGB"); rv.color_ramp.interpolation = "CONSTANT"; e = rv.color_ramp.elements; [e.new(.5) for _ in cols[2:]]; [(setattr(e[i], "position", i / len(cols)), setattr(e[i], "color", lin8(h))) for i, h in enumerate(cols)]; tv.links.new(oi.outputs["Random"], rv.inputs[0]); tv.links.new(rv.outputs[0], pv.inputs["Base Color"])
else:
    for nm in ("UL_land_near", "UL_land_far"):
        a = bpy.data.objects[nm].data.attributes["gcol"]; k = len(a.data); q = rs.random((k, 1)); v = np.ones((k, 4), np.float32); v[:, :3] = np.array(lin8("#3F5226")[:3]) * q + np.array(lin8("#5E6434")[:3]) * (1 - q); v[rs.random(k) < .08, :3] = lin8("#6B4A33")[:3]; a.data.foreach_set("color", v.ravel())
    print("section: still standing in the open country:", [o.name for o in sc.objects if o.type == "MESH" and not o.hide_render and not o.name.startswith(("GPT_", "UL_T_", "UL_V_", "UL_land"))], flush=True)
# ---- 2. the ground, as one painted wall: depth and place along the cut drive everything ----
WT = float(E("SEC_WT", {"past": "4.6", "now": "60", "deep": "2000"}[STAGE])); m, t, p, N8 = mat8("UL_strata"); A = lambda n_: (lambda x: (setattr(x, "attribute_name", n_), x)[1])(t.nodes.new("ShaderNodeAttribute")); sec = A("sec").outputs["Vector"]; L8 = t.links.new; sx = N8("SeparateXYZ"); L8(sec, sx.inputs[0]); ss_, dep = sx.outputs[0], sx.outputs[1]
def M(op, a, b=0., c=None, clamp=False):
    x = N8("Math", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b) if c is None else (a, b, c)): L8(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v)
    return x.outputs[0]
def scv(x_, y_, z_=0.): q = N8("CombineXYZ"); L8(M("MULTIPLY", ss_, x_), q.inputs[0]); L8(M("MULTIPLY", dep, y_), q.inputs[1]); q.inputs[2].default_value = z_; return q.outputs[0]
def noi(v, det=6., rou=.6): x = N8("TexNoise", Scale=1., Detail=det, Roughness=rou); L8(v, x.inputs["Vector"]); return x.outputs[0]
def mr(v, a, b, c=0., d=1.): x = N8("MapRange", interpolation_type="SMOOTHSTEP"); L8(v, x.inputs[0]); [setattr(x.inputs[i + 1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return x.outputs[0]
def mix(f, a, b, mode="MIX"):
    x = N8("Mix", data_type="RGBA", blend_type=mode); L8(f, x.inputs[0]) if hasattr(f, "node") else setattr(x.inputs[0], "default_value", f)
    for i, v in ((6, a), (7, b)): L8(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", lin8(v) if isinstance(v, str) else v)
    return x.outputs[2]
def ramp(v, st): x = N8("ValToRGB"); e = x.color_ramp.elements; [e.new(.5) for _ in st[2:]]; [(setattr(e[i], "position", a), setattr(e[i], "color", lin8(b) if isinstance(b, str) else b)) for i, (a, b) in enumerate(st)]; L8(v, x.inputs[0]); return x.outputs[0]
wob = M("ADD", M("MULTIPLY", noi(scv(.045, .03)), .9), M("MULTIPLY", noi(scv(.30, .42, 4.), 8., .7), 1.1)); dw = M("MULTIPLY", dep, M("ADD", .02, wob)); base = ramp(M("DIVIDE", dw, 40.), [(0, "#1F1711"), (.012, "#35221A"), (.035, "#5B3324"), (.12, "#6E4230"), (.17, "#7A5B42"), (.30, "#84725A"), (.55, "#726C60"), (.80, "#5A5D5E"), (1, "#4E5356")])
rock = mr(dw, 12., 30.); lay = noi(scv(.10, 2.6, 5.), 7., .72); base = mix(M("MULTIPLY", mr(dw, 1., 5.), .7), base, mix(1., base, ramp(lay, [(.36, (.55, .52, .50, 1)), (.5, (1, 1, 1, 1)), (.66, (1.5, 1.4, 1.28, 1))]), "MULTIPLY")); mott = noi(scv(.9, 1.1), 9., .68); base = mix(.75, base, ramp(mott, [(.3, (.45, .42, .40, 1)), (.5, (.95, .95, .95, 1)), (.72, (1.45, 1.38, 1.3, 1))]), "MULTIPLY"); fine = noi(scv(9., 9.), 6., .75); base = mix(.55, base, ramp(fine, [(.35, (.5, .5, .5, 1)), (.65, (1.35, 1.35, 1.35, 1))]), "MULTIPLY")
fold = M("ADD", M("MULTIPLY", dep, .16), M("ADD", M("MULTIPLY", ss_, .035), M("MULTIPLY", noi(scv(.014, .022, 9.), 4.), 9.))); band = noi((lambda q: (L8(fold, q.inputs[1]), q.outputs[0])[1])(N8("CombineXYZ")), 8., .7); base = mix(M("MULTIPLY", rock, .85), base, mix(1., base, ramp(band, [(.34, (.42, .44, .48, 1)), (.5, (.95, .97, 1, 1)), (.66, (1.75, 1.7, 1.62, 1))]), "MULTIPLY"))
def crack(x_, y_, w_, seed): v = N8("TexVoronoi", Scale=1., feature="DISTANCE_TO_EDGE", Randomness=1.); q = N8("VectorMath", operation="ADD"); L8(scv(x_, y_, seed), q.inputs[0]); nz = N8("TexNoise", Scale=1., Detail=4.); L8(scv(x_ * 2, y_ * 2, seed), nz.inputs["Vector"]); q2 = N8("VectorMath", operation="SCALE"); q2.inputs["Scale"].default_value = .45; L8(nz.outputs["Color"], q2.inputs[0]); L8(q2.outputs[0], q.inputs[1]); L8(q.outputs[0], v.inputs["Vector"]); return mr(v.outputs["Distance"], 0., w_, 1., 0.)
big = M("MULTIPLY", crack(.0042, .020, .012, 2.), mr(noi(scv(.008, .012, 3.), 3.), .40, .56)); stp = M("MULTIPLY", crack(.017, .0065, .010, 11.), mr(noi(scv(.011, .008, 8.), 3.), .50, .62)); big = M("MAXIMUM", big, stp); small = M("MULTIPLY", crack(.07, .26, .020, 7.), mr(noi(scv(.12, .16, 3.), 3.), .42, .58)); ck = M("MAXIMUM", M("MULTIPLY", big, 1. if STAGE == "deep" else 0.), M("MULTIPLY", small, .0 if STAGE == "deep" else .9)); ck = M("MULTIPLY", ck, mr(dw, 9., 22.)); base = mix(M("MULTIPLY", ck, .85), base, "#0E1012")
wtl = M("SUBTRACT", dep, M("ADD", WT - .5, M("MULTIPLY", noi(scv(.10, .0, 3.), 3.), 1.))); satu = mr(wtl, -.35, .25); moist = M("MULTIPLY", mr(dep, .2, 1.5, 1., 0.), .55 if STAGE == "past" else .0); wetf = M("MAXIMUM", satu, moist, clamp=True)
base = mix(wetf, base, mix(1., base, (.42, .46, .48, 1), "MULTIPLY")); base = mix(M("MULTIPLY", satu, .26 if STAGE == "past" else 0.), base, "#1B5F62"); LINE = M("MULTIPLY", M("SUBTRACT", mr(wtl, -.12, -.04), mr(wtl, .0, .10)), 1. if STAGE == "past" else 0.); OLD = M("MULTIPLY", M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", dep, M("ADD", 4.6 - .5, M("MULTIPLY", noi(scv(.10, .0, 3.), 3.), 1.)))), .045), M("GREATER_THAN", M("SINE", M("MULTIPLY", ss_, 6.0)), -.1)); OLD = M("MULTIPLY", OLD, 1. if STAGE == "now" else 0.); base = mix(1., base, ramp(M("DIVIDE", dep, 700.), [(0, (1, 1, 1, 1)), (.12, (.72, .74, .78, 1)), (.65, (.30, .33, .38, 1)), (1, (.10, .11, .13, 1))]), "MULTIPLY")
if STAGE != "past": slab = mr(dep, .20, .215, 1., 0.); base = mix(slab, mix(mr(dep, .55, .62, 1., 0.), base, mix(1., "#77736B", ramp(fine, [(.35, (.5, .5, .5, 1)), (.65, (1.3, 1.3, 1.3, 1))]), "MULTIPLY")), mix(.5, "#9A9790", ramp(fine, [(.3, (.6, .6, .6, 1)), (.7, (1.2, 1.2, 1.2, 1))]), "MULTIPLY"))      # a concrete slab on gravel
p.inputs["Emission Color"].default_value = lin8("#46C6C2"); L8(M("ADD", M("MULTIPLY", LINE, .9), M("MULTIPLY", OLD, .8)), p.inputs["Emission Strength"]); L8(base, p.inputs["Base Color"]); L8(mr(wetf, 0., 1., .92, .22), p.inputs["Roughness"]); b1, b2 = N8("Bump", Strength=.9, Distance=.09), N8("Bump", Strength=.7, Distance=.025 if STAGE != "deep" else .6); L8(mott, b1.inputs["Height"]); L8(fine, b2.inputs["Height"]); L8(b1.outputs[0], b2.inputs["Normal"]); L8(b2.outputs[0], p.inputs["Normal"]); STR = m
def wall(name, S_, D_, skip, amp):
    a, b = np.meshgrid(S_, D_, indexing="ij"); nn = np.zeros(a.shape)
    if amp:
        for w_, k_ in ((1.6, .5), (.6, .3), (.25, .2)):
            g1 = rs.normal(size=(int(np.ptp(S_) / w_) + 3, int(np.ptp(D_) / w_) + 3)); x, y = (a - S_[0]) / w_, (b - D_[0]) / w_; i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); nn += k_ * ((g1[i, j] * (1 - fx) + g1[i + 1, j] * fx) * (1 - fy) + (g1[i, j + 1] * (1 - fx) + g1[i + 1, j + 1] * fx) * fy)
        nn *= amp * np.clip(b / 1.2, 0, 1) * np.clip((a - S_[0]) / 2, 0, 1) * np.clip((S_[-1] - a) / 2, 0, 1)
    z = top(a) - b; q = OFF + nn - .0; V = np.stack([C0[0] + U_[0] * a + W_[0] * q, C0[1] + U_[1] * a + W_[1] * q, z], -1).reshape(-1, 3); n2 = len(D_); i, j = np.meshgrid(np.arange(len(S_) - 1), np.arange(n2 - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); ms, md = (S_[i] + S_[i + 1]) / 2, (D_[j] + D_[j + 1]) / 2; k = ~skip(ms, md); i, j = i[k], j[k]; F = np.c_[i * n2 + j, i * n2 + j + 1, (i + 1) * n2 + j + 1, (i + 1) * n2 + j]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); at_ = me.attributes.new("sec", "FLOAT_VECTOR", "POINT"); at_.data.foreach_set("vector", np.c_[a.ravel(), b.ravel(), np.zeros(a.size)].astype(np.float32).ravel()); me.materials.append(STR); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
CLOSE = STAGE != "deep"; NW, ND = 50., 36.; WELL, WR, WD = S0 + float(E("SEC_WELL", "9")), 1.9, 12.; DRN, DW, DH, DT = S0 - float(E("SEC_DRAIN", "12")), 2.6, 1.9, .62
def holes(s, d): h = (np.abs(s - WELL) < WR + .34) & (d < WD); return h | ((np.abs(s - DRN) < DW / 2 + .18) & (d > DT - .18) & (d < DT + DH + .18)) | ((np.abs(s - DRN) < .78) & (d < DT)) if STAGE == "now" else h
if CLOSE: wall("UL_ground_near", np.arange(S0 - NW, S0 + NW + .01, .1), np.arange(0, ND + .01, .1), holes, .07)
wall("UL_ground_cut", np.arange(S0 - 2600, S0 + 2601, 5.), np.r_[np.arange(0, 36, 2.), np.arange(36, 760, 6.)], (lambda s, d: (np.abs(s - S0) < NW) & (d < ND)) if CLOSE else (lambda s, d: np.zeros(len(s), bool)), 0)
def glass(name, hexs, rough=.04, emit=0., al=1.): m, t, p, N8 = mat8(name); p.inputs["Base Color"].default_value = lin8(hexs); p.inputs["Roughness"].default_value = rough; p.inputs["Emission Color"].default_value = lin8(hexs); p.inputs["Emission Strength"].default_value = emit; p.inputs["Alpha"].default_value = al; return m
WATER = glass("UL_sec_water", "#2A6F70", .04, .03)
if CLOSE:
    # ---- 3. stones left in the weathered rock ----
    import mathutils; bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=1); iv = np.array([v.co[:] for v in bm_.verts]); if_ = np.array([[v.index for v in f.verts] for f in bm_.faces]); bm_.free(); V, F, AT = [], [], []
    for _ in range(95):
        d_ = rs.triangular(7, 26, 34); s_ = S0 + rs.uniform(-48, 48); r_ = rs.uniform(.14, .45) * (1 + d_ / 13)
        if abs(s_ - WELL) < WR + .6 + r_ and d_ < WD + 1: continue
        q = iv * (1 + .16 * np.sin(iv @ rs.normal(size=3) * 3 + rs.uniform(0, 6)))[:, None] * [1, .42, rs.uniform(.55, .85)] * r_; a_ = rs.uniform(-.5, .5); x = q[:, 0] * math.cos(a_) - q[:, 2] * math.sin(a_); z = q[:, 0] * math.sin(a_) + q[:, 2] * math.cos(a_); k = len(V); zt = float(top(s_)); V += [P3(s_ + x[i], OFF + q[i, 1], zt - d_ + z[i]) for i in range(len(q))]; F += [tuple(f + k) for f in if_]; AT += [(s_ + x[i] + 300, 30 + .4 * z[i], 0) for i in range(len(q))]
    mesh8("UL_stones", V, F, [STR], at={"sec": np.array(AT)})
    # ---- 4. the open well: a ring of dressed stone, cut in half ----
    m2, t2, p2, N2 = mat8("UL_wellstone"); g2, n2_, n3_ = N2("NewGeometry"), N2("TexNoise", Scale=26., Detail=7., Roughness=.7), N2("MapRange"); t2.links.new(g2.outputs["Position"], n2_.inputs["Vector"]); r2 = N2("ValToRGB"); e = r2.color_ramp.elements; e[0].position, e[0].color = .33, lin8("#57524A"); e[1].position, e[1].color = .68, lin8("#B3AC9C"); t2.links.new(n2_.outputs[0], r2.inputs[0]); n3_.inputs[3].default_value, n3_.inputs[4].default_value = .6, 1.1; t2.links.new(g2.outputs["Random Per Island"], n3_.inputs[0]); x2 = N2("Mix", data_type="RGBA", blend_type="MULTIPLY"); x2.inputs[0].default_value = 1; t2.links.new(r2.outputs[0], x2.inputs[6]); t2.links.new(n3_.outputs[0], x2.inputs[7]); t2.links.new(x2.outputs[2], p2.inputs["Base Color"]); p2.inputs["Roughness"].default_value = .75; bu = N2("Bump", Strength=.6, Distance=.02); t2.links.new(n2_.outputs[0], bu.inputs["Height"]); t2.links.new(bu.outputs[0], p2.inputs["Normal"])
    V, F = [], []; zt = float(top(WELL)); HI = .85 if STAGE == "past" else -.02; z = zt - WD - .31; row = 0
    while z < zt + HI - .05:
        nb = 11; of = .5 * (row % 2)
        for i in range(-1, nb):
            a0, a1 = max(0, (i + of) / nb * math.pi + .012), min(math.pi, (i + 1 + of) / nb * math.pi - .012)
            if a1 - a0 < .03: continue
            k = len(V); r0, r1 = WR + rs.uniform(-.02, .03), WR + .34; V += [P3(WELL + r_ * math.cos(a_), OFF - r_ * math.sin(a_) + .03, z_) for z_ in (z + .008, z + .30) for r_, a_ in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))]; F += [tuple(k + q for q in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        z += .31; row += 1
    o = mesh8("UL_well", V, F, [m2]); b_ = o.modifiers.new("b", "BEVEL"); b_.width = .018; b_.segments = 2; Ab = np.linspace(0, math.pi, 30); mesh8("UL_well_back", [P3(WELL + (WR + .2) * math.cos(a), OFF - (WR + .2) * math.sin(a), q) for q in (zt - WD - .5, zt + HI - .1) for a in Ab], [(i, i + 1, i + 31, i + 30) for i in range(29)], [glass("UL_well_mortar", "#4A443B", .9)]); V, F = [], []; box8(V, F, WELL - WR - .5, WELL + WR + .5, OFF - 1.2, OFF - .25, zt - WD - .8, zt - WD - .02); mesh8("UL_well_under", V, F, [STR], at={"sec": np.array([(3., WD + .5, 0.)] * 8)}); fl = [P3(WELL, OFF, zt - WD)] + [P3(WELL + (WR + .3) * math.cos(a), OFF - (WR + .3) * math.sin(a), zt - WD) for a in np.linspace(0, math.pi, 20)]; mesh8("UL_well_floor", fl, [(0, i, i + 1) for i in range(1, 20)], [STR], at={"sec": np.array([(7., 9., 0.)] * 21)})
    if STAGE == "past":
        zw = zt - WT; A_ = np.linspace(0, math.pi, 28); V = [P3(WELL, OFF, zw)] + [P3(WELL + WR * math.cos(a), OFF - WR * math.sin(a), zw) for a in A_] + [P3(WELL - WR, OFF + .01, zw), P3(WELL + WR, OFF + .01, zw), P3(WELL + WR, OFF + .01, zt - WD), P3(WELL - WR, OFF + .01, zt - WD)]; mesh8("UL_well_water", V, [(0, i, i + 1) for i in range(1, 28)] + [(29, 30, 31, 32)], [WATER, (WC := glass("UL_sec_water_cut", "#1E5C60", .03, .05, .93))], [0] * 27 + [1]); tq = WC.node_tree; pq = next(n for n in tq.nodes if n.type == "BSDF_PRINCIPLED"); gq, zq, mq, rq = tq.nodes.new("ShaderNodeNewGeometry"), tq.nodes.new("ShaderNodeSeparateXYZ"), tq.nodes.new("ShaderNodeMapRange"), tq.nodes.new("ShaderNodeValToRGB"); tq.links.new(gq.outputs["Position"], zq.inputs[0]); tq.links.new(zq.outputs[2], mq.inputs[0]); mq.inputs[1].default_value, mq.inputs[2].default_value = zt - WD, zw; e = rq.color_ramp.elements; e[0].color, e[1].color = lin8("#0B2A30"), lin8("#3A8C8A"); tq.links.new(mq.outputs[0], rq.inputs[0]); tq.links.new(rq.outputs[0], pq.inputs["Base Color"]); tq.links.new(rq.outputs[0], pq.inputs["Emission Color"])
        m9, t9, p9, N9 = mat8("UL_wellwood"); p9.inputs["Base Color"].default_value = lin8("#4A3424"); p9.inputs["Roughness"].default_value = .7; V, F = [], []; zb = zt + .85      # two posts, a beam, a wheel, rope and pot
        for s_ in (-2.05, 2.05): box8(V, F, WELL + s_ - .08, WELL + s_ + .08, OFF - .28, OFF - .12, zt, zb + 1.75)
        box8(V, F, WELL - 2.3, WELL + 2.3, OFF - .27, OFF - .13, zb + 1.6, zb + 1.76); box8(V, F, WELL - .012, WELL + .012, OFF - .212, OFF - .188, zw + .5, zb + 1.3); k = len(V); A_ = np.linspace(0, 2 * math.pi, 21)[:-1]
        for r_, n_ in ((.27, -.26), (.27, -.14), (.17, -.14), (.17, -.26)): V += [P3(WELL + .0 + r_ * math.cos(a), OFF + n_, zb + 1.3 + r_ * math.sin(a)) for a in A_]
        F += [(k + q * 20 + i, k + q * 20 + (i + 1) % 20, k + ((q + 1) % 4) * 20 + (i + 1) % 20, k + ((q + 1) % 4) * 20 + i) for q in range(4) for i in range(20)]; mesh8("UL_well_frame", V, F, [m9]); V, F = [], []; pr = [(.0, .0), (.16, .03), (.23, .16), (.20, .29), (.10, .37), (.13, .43)]; k = 0
        for r_, h_ in pr: V += [P3(WELL + r_ * math.cos(a), OFF - .2 + r_ * math.sin(a) * .9, zw + .1 + h_) for a in A_]
        F = [(q * 20 + i, q * 20 + (i + 1) % 20, (q + 1) * 20 + (i + 1) % 20, (q + 1) * 20 + i) for q in range(5) for i in range(20)]; mb, tb, pb, Nb = mat8("UL_pot"); pb.inputs["Base Color"].default_value = lin8("#B5713A"); pb.inputs["Metallic"].default_value = .9; pb.inputs["Roughness"].default_value = .3; mesh8("UL_well_pot", V, F, [mb], smooth=True)
        # rain sinking in: fine threads of water, thick near the top, thinner on the way down
        V, F = [], []
        for _ in range(900):
            d_ = min(WT - .3, rs.exponential(1.5) + .05); s_ = S0 + rs.uniform(-40, 40)
            if abs(s_ - WELL) < WR + .45: continue
            z_ = float(top(s_)) - d_; l_, w_ = rs.uniform(.10, .42), rs.uniform(.010, .022); k = len(V); V += [P3(s_, OFF + .13, z_), P3(s_ - w_, OFF + .14, z_ - l_ * .8), P3(s_, OFF + .155, z_ - l_), P3(s_ + w_, OFF + .14, z_ - l_ * .8)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        mesh8("UL_seep", V, F, [glass("UL_seep", "#7FD0CC", .05, .35)])
        # the grass at the edge
        V, F, MI = [], [], []; gm = [glass("UL_blade_a", "#5C7A2E", .5), glass("UL_blade_b", "#7D8F3E", .5), glass("UL_blade_c", "#3F5E26", .5)]
        for _ in range(26000):
            n_ = OFF - .02 - rs.exponential(4.5); s_ = S0 + rs.uniform(-45, 45)
            if n_ < OFF - 26 or math.hypot(s_ - WELL, n_ - OFF) < WR + .5: continue
            z_ = float(top(s_)) + .0; h_ = rs.uniform(.12, .38); a_ = rs.uniform(0, 6.28); k = len(V)
            for j in range(4): b_ = a_ + j * 1.6 + rs.uniform(-.4, .4); le = h_ * rs.uniform(.35, .8); k = len(V); V += [P3(s_ - .014 * math.sin(b_), n_ + .014 * math.cos(b_), z_), P3(s_ + .014 * math.sin(b_), n_ - .014 * math.cos(b_), z_), P3(s_ + le * math.cos(b_), n_ + le * math.sin(b_), z_ + h_)]; F.append((k, k + 1, k + 2)); MI.append(rs.integers(3))
        mesh8("UL_grass_edge", V, F, gm, MI)
    else:
        # ---- 5. today: paving up to the cut, a slab over the dry well, a storm drain with the rain in it, a borewell that goes on down ----
        cm, tc_, pc_, Nc = mat8("UL_sec_concrete"); gg, nn_ = Nc("NewGeometry"), Nc("TexNoise", Scale=3.2, Detail=8.); tc_.links.new(gg.outputs["Position"], nn_.inputs["Vector"]); rc = Nc("ValToRGB"); e = rc.color_ramp.elements; e[0].position, e[0].color = .33, lin8("#5F5D58"); e[1].position, e[1].color = .66, lin8("#A5A29A"); tc_.links.new(nn_.outputs[0], rc.inputs[0]); tc_.links.new(rc.outputs[0], pc_.inputs["Base Color"]); pc_.inputs["Roughness"].default_value = .55; wet("UL_sec_concrete", .7, .06, .5, .5)
        S_ = np.arange(S0 - 120, S0 + 121, 4.); mesh8("UL_plot_paving", [P3(s, n, float(top(s)) + .01) for s in S_ for n in (OFF, OFF - 7.5)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(S_) - 1)], [cm])
        zt2 = float(top(DRN)) - DT; V, F = [], []; a, b = DRN - DW / 2, DRN + DW / 2
        for q in ((a - .18, a, zt2 - DH - .18, zt2 + .18), (b, b + .18, zt2 - DH - .18, zt2 + .18), (a, b, zt2, zt2 + .18), (a, b, zt2 - DH - .18, zt2 - DH)): box8(V, F, q[0], q[1], OFF - 30, OFF + .06, q[2], q[3])
        mesh8("UL_drain", V, F, [cm]); rw = glass("UL_runoff", "#4B7F7C", .06, .05); hw = .95; V = [P3(a, OFF + .03, zt2 - DH + hw), P3(b, OFF + .03, zt2 - DH + hw), P3(b, OFF - 30, zt2 - DH + hw), P3(a, OFF - 30, zt2 - DH + hw), P3(a, OFF + .03, zt2 - DH), P3(b, OFF + .03, zt2 - DH)]; o = mesh8("UL_drain_water", V, [(0, 1, 2, 3), (0, 4, 5, 1)], [rw]); tr = rw.node_tree; nr_, br_ = tr.nodes.new("ShaderNodeTexNoise"), tr.nodes.new("ShaderNodeBump"); nr_.inputs["Scale"].default_value = 5; br_.inputs["Distance"].default_value = .08; tr.links.new(nr_.outputs[0], br_.inputs["Height"]); tr.links.new(br_.outputs[0], next(n for n in tr.nodes if n.type == "BSDF_PRINCIPLED").inputs["Normal"])
        wf, tw, pw, Nw = mat8("UL_falling"); pw.inputs["Base Color"].default_value = lin8("#A9C9C6"); pw.inputs["Roughness"].default_value = .1; gw, mw, nw, aw = Nw("NewGeometry"), Nw("Mapping"), Nw("TexNoise", Scale=1., Detail=5.), Nw("MapRange"); mw.inputs["Scale"].default_value = (14, 14, .9); tw.links.new(gw.outputs["Position"], mw.inputs[0]); tw.links.new(mw.outputs[0], nw.inputs["Vector"]); tw.links.new(nw.outputs[0], aw.inputs[0]); aw.inputs[1].default_value, aw.inputs[2].default_value, aw.inputs[3].default_value, aw.inputs[4].default_value = .42, .62, .08, .85; tw.links.new(aw.outputs[0], pw.inputs["Alpha"])
        V, F = [], []
        for k_, n_ in enumerate((.0, -.18, -.4)): k = len(V); w_ = .75 - .1 * k_; V += [P3(DRN - w_, OFF + n_ + .05, zt2 + DT + .03), P3(DRN + w_, OFF + n_ + .05, zt2 + DT + .03), P3(DRN + w_ * .86, OFF + n_ + .07, zt2 - DH + hw), P3(DRN - w_ * .86, OFF + n_ + .07, zt2 - DH + hw)]; F.append((k, k + 1, k + 2, k + 3))
        mesh8("UL_drain_fall", V, F, [wf]); V, F = [], []      # rain running over the paving to the inlet, from both sides
        for sg in (-1, 1):
            for j in range(26): a_ = .7 + j * .42; b_ = a_ + rs.uniform(.3, .6); w_ = rs.uniform(.015, .04); k = len(V); V += [P3(DRN + sg * a_, OFF + .045, float(top(DRN + sg * a_)) + .005), P3(DRN + sg * b_, OFF + .045, float(top(DRN + sg * b_)) + .005), P3(DRN + sg * b_, OFF + .045, float(top(DRN + sg * b_)) + .03 + w_), P3(DRN + sg * a_, OFF + .045, float(top(DRN + sg * a_)) + .03 + w_)]; F.append((k, k + 1, k + 2, k + 3))
        mesh8("UL_runoff_film", V, F, [glass("UL_runoff_film", "#8FC4C0", .05, .12, .8)]); V, F = [], []; box8(V, F, WELL - WR - .5, WELL + WR + .5, OFF - WR - .5, OFF + .05, zt - .05, zt + .13); mesh8("UL_well_lid", V, F, [cm])
        ms_, ts_, ps_, Ns = mat8("UL_casing"); ps_.inputs["Base Color"].default_value = lin8("#9FB0BA"); ps_.inputs["Metallic"].default_value = .55; ps_.inputs["Roughness"].default_value = .32; BW = WELL - float(E("SEC_BORE", "6.5")); zb = float(top(BW)); A_ = np.linspace(0, 2 * math.pi, 25)[:-1]; V, F = [], []
        for r_, z0_, z1_ in ((.13, zb - 60, zb + .75), (.19, zb + .55, zb + .75), (.17, zb - .05, zb + .06)) + tuple((.155, zb - q, zb - q + .22) for q in np.arange(4, 60, 6.)): k = len(V); V += [P3(BW + r_ * math.cos(a), OFF + .05 + r_ * math.sin(a), z_) for z_ in (z0_, z1_) for a in A_]; F += [(k + i, k + (i + 1) % 24, k + 24 + (i + 1) % 24, k + 24 + i) for i in range(24)] + [tuple(k + 24 + i for i in range(24))]
        mesh8("UL_casing", V, F, [ms_], smooth=False)
else:
    # ---- 6. the whole depth, true to scale: wells that followed the water down. The pipes are drawn thicker than they are (a real one is 20 cm) ----
    dry, liv = glass("UL_pipe_dry", "#C9C2B2", .5, .35), glass("UL_pipe_live", "#46C6C2", .3, 2.2); tk = glass("UL_depth_marks", "#E9E2D2", .6, .55); WS = [(float(a), float(b)) for a, b in (q.split(":") for q in E("SEC_WELLS", "330:80,200:300,70:620,-60:1000,-190:1500").split(","))]
    for i, (s_, f_) in enumerate(WS):
        zt = float(top(S0 + s_)); w_ = 1.1 if i < len(WS) - 1 else 1.7; V, F = [], []; box8(V, F, S0 + s_ - w_, S0 + s_ + w_, OFF - .5, OFF + 1.2, zt - f_ * FT, zt + 1); mesh8(f"UL_pipe_{i}", V, F, [liv if i == len(WS) - 1 else dry])
    zt = float(top(S0)); V, F = [], []; X0 = S0 + float(E("SEC_SCALE", "560"))
    for f_ in range(0, 1501, 100): L_ = 34 if f_ % 500 == 0 else 12; box8(V, F, X0 - L_, X0, OFF, OFF + .8, zt - f_ * FT - .55, zt - f_ * FT + .55)
    box8(V, F, X0 - .55, X0 + .55, OFF, OFF + .8, zt - 1500 * FT, zt); mesh8("UL_depth_marks", V, F, [tk]); from mathutils import Matrix; FONT = next((bpy.data.fonts.load(f) for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf") if os.path.exists(f)), None)
    for f_, tx in ((500, "500"), (1000, "1,000"), (1500, "1,500 ft")): tc = bpy.data.curves.new(f"UL_ft_{f_}", "FONT"); tc.body = tx; tc.size = 23; tc.font = FONT or tc.font; tc.align_y = "CENTER"; tc.materials.append(tk); to = bpy.data.objects.new(f"UL_ft_{f_}", tc); sc.collection.objects.link(to); q = P3(X0 - 42, OFF + 1, zt - f_ * FT); to.matrix_world = Matrix(((-U_[0], 0, W_[0], q[0]), (-U_[1], 0, W_[1], q[1]), (0, 1, 0, q[2]), (0, 0, 0, 1)))
    # water in the cracks where the last well ends
    s_, f_ = WS[-1]; t = STR.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); N8 = lambda kind, **k: (lambda n: ([n.inputs[a].__setattr__("default_value", b) if a in n.inputs else setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new("ShaderNode" + kind)); dx_, dy_ = M("MULTIPLY", M("SUBTRACT", ss_, S0 + s_), .55), M("SUBTRACT", dep, f_ * FT + 6); r_ = M("SQRT", M("ADD", M("MULTIPLY", dx_, dx_), M("MULTIPLY", dy_, dy_))); gl = M("MULTIPLY", M("MAXIMUM", big, M("MULTIPLY", crack(.0085, .046, .011, 21.), mr(noi(scv(.020, .030, 14.), 4.), .47, .58))), mr(r_, 12., 120., 1., 0.)); p.inputs["Emission Color"].default_value = lin8("#46C6C2"); L8(M("MULTIPLY", gl, 3.2), p.inputs["Emission Strength"])
np.save(E("SEC_TOP", "/tmp/sec_top.npy"), np.array([P3(s, OFF, float(top(s))) for s in np.arange(S0 - (60 if CLOSE else 900), S0 + (60 if CLOSE else 900) + .1, 1. if CLOSE else 6.)])); print("section:", STAGE, "true scale, water at", WT, "m", flush=True)
