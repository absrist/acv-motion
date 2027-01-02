# Night with rain for render_still.py (look "night"), run inside its globals. The idea of the PC's approved v5 night (realify): three kinds of street lamp,
# mixed window lamps, lit shops on the busy roads, wet roads and roofs, traffic as white and red lights; the glow and the falling rain come after (post_finish.py).
# Lamps and shops are ours (light, not fact); roads, houses, heights and the lake are the real ones. Env: UL_LAMPW, UL_NLAMPS, UL_HEADS, UL_SHOP, UL_WINK.
nr = np.random.default_rng(77); EYE = np.array([float(v) for v in E("UL_EYE", "-420,60").split(",")]); WIDTH = {"major": 15, "primary": 13, "secondary": 10, "tertiary": 8, "minor": 5.5}
def nlin(h): h = h.lstrip("#"); c_ = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c_] + [1.0]
def coords(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)
def emat(name, hexs, k, sample=False):
    m = bpy.data.materials.new(name); t = m.node_tree; t.nodes.clear(); e_, o_ = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial"); e_.inputs[0].default_value = nlin(hexs); e_.inputs[1].default_value = k; t.links.new(e_.outputs[0], o_.inputs[0]); m.cycles.emission_sampling = "AUTO" if sample else "NONE"; return m
def qmesh(name, V, F, mats, mi=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
# ---- road segments back from the road strips: a0, a1 = left and right edge at the start, b0, b1 at the end ----
SEG = []
for kn in WIDTH:
    o = bpy.data.objects.get("UL_road_" + kn)
    if not o: continue
    c_ = coords(o); f_ = np.empty(len(o.data.polygons) * 4, np.int32); o.data.polygons.foreach_get("vertices", f_); f_ = f_.reshape(-1, 4); s0, s1 = (c_[f_[:, 0]] + c_[f_[:, 3]]) / 2, (c_[f_[:, 1]] + c_[f_[:, 2]]) / 2; SEG.append(np.c_[s0, s1, np.full(len(s0), WIDTH[kn])])
SEG = np.concatenate(SEG); mid = (SEG[:, :2] + SEG[:, 3:5]) / 2; dE = np.hypot(*(mid - EYE).T); dv = SEG[:, 3:5] - SEG[:, :2]; ln = np.linalg.norm(dv, axis=1) + 1e-6; dv /= ln[:, None]; lf = np.c_[-dv[:, 1], dv[:, 0]]
# ---- lamps: (x, y, z of the head, kind, distance) ----
LAMPS = []
for i in np.where(dE < 3200)[0]:
    w_ = SEG[i, 6]; every = 2 if w_ >= 10 else 3
    if i % every: continue
    for sd in ((1, -1) if w_ >= 13 else ((1,) if (i // every) % 2 else (-1,))): p_ = mid[i] + lf[i] * sd * (w_ / 2 - .6); LAMPS.append((*p_, (SEG[i, 2] + SEG[i, 5]) / 2 + (9 if w_ >= 10 else 7), -1, dE[i], w_))
bw_ = bpy.data.objects.get("UL_bank_wall")
if bw_:
    c_ = coords(bw_); n_ = len(c_) // 4; P_ = c_[:n_, :2]; Q_ = np.roll(P_, -1, 0); sl = np.r_[0, np.cumsum(np.linalg.norm(Q_ - P_, axis=1))]; at_ = np.arange(0, sl[-1], 21.0); PP = np.r_[P_, P_[:1]]; lx, ly = np.interp(at_, sl, PP[:, 0]), np.interp(at_, sl, PP[:, 1]); ctr = P_.mean(0)
    for x_, y_ in zip(lx, ly): u_ = np.array([x_, y_]) - ctr; u_ /= np.linalg.norm(u_); LAMPS.append((x_ + u_[0] * 2.2, y_ + u_[1] * 2.2, LVL + 2.0 + 4.6, -1, float(np.hypot(x_ - EYE[0], y_ - EYE[1])) * .5, 99))
LAMPS = np.array(LAMPS); patch = lambda x, y: (np.floor(x / 220) * 7 + np.floor(y / 220) * 13).astype(int) % 5; k_ = np.array([0, 1, 2, 0, 1])[patch(LAMPS[:, 0], LAMPS[:, 1])]; LAMPS[:, 3] = np.where(LAMPS[:, 3] < 0, k_, LAMPS[:, 3]); LAMPS = LAMPS[np.argsort(LAMPS[:, 4] - 90 * (LAMPS[:, 5] >= 10))]
COL = [(1, .50, .17), (1, .76, .48), (.80, .90, 1)]; HEX = ["#FF7A12", "#FFB45A", "#A9CCFF"]      # deeper than they look: AgX pales bright lights
NL_, LW = int(E("UL_NLAMPS", "1200")), float(E("UL_LAMPW", "14000")); ld = []
for k in range(3): l_ = bpy.data.lights.new(f"UL_lamp_{k}", "SPOT"); l_.color = COL[k]; l_.energy = LW * (1.0, 1.0, .9)[k]; l_.spot_size = math.radians(150); l_.spot_blend = .6; l_.shadow_soft_size = .18; ld.append(l_)
for x_, y_, z_, k, *_r in LAMPS[:NL_]: o = bpy.data.objects.new("UL_lampo", ld[int(k)]); o.location = (x_, y_, z_ - .15); sc.collection.objects.link(o)
cb = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float); cf_ = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
def boxes(name, C, H, mats, mi): n_ = len(C); qmesh(name, (C[:, None] + cb[None] * H[:, None]).reshape(-1, 3), (cf_[None] + 8 * np.arange(n_)[:, None, None]).reshape(-1, 4), mats, np.repeat(mi, 6))
hs = np.maximum(.2, LAMPS[:, 4] * .00042); hs = np.where(LAMPS[:, 5] == 99, np.maximum(.3, LAMPS[:, 4] * 2 * .00085), hs);      # the lamps round the lake carry the picture
HE = float(E("UL_HEADS", "42")); boxes("UL_lampheads", LAMPS[:, :3], np.c_[hs, hs, hs * .55], [emat(f"UL_head_{k}", HEX[k], HE) for k in range(3)], LAMPS[:, 3].astype(int))
nearL = LAMPS[LAMPS[:, 4] < 420]; pole = bpy.data.materials.new("UL_npole"); pole.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = nlin("#3A3D40"); hp = np.where(nearL[:, 5] == 99, 2.3, np.where(nearL[:, 5] >= 10, 4.5, 3.5)); boxes("UL_lamppoles", np.c_[nearL[:, :2], nearL[:, 2] - hp - .1], np.c_[np.full(len(nearL), .06), np.full(len(nearL), .06), hp], [pole], np.zeros(len(nearL), int))
# ---- traffic on the busier roads: dark bodies, white in front, red behind, on the left side ----
CB, CH_, LP, LM = [], [], [], []
for i in np.where((SEG[:, 6] >= 8) & (dE < 2400))[0]:
    for sg in (1, -1):
        for _ in range(nr.poisson(ln[i] / (17 if SEG[i, 6] >= 10 else 34))):
            t_ = nr.random(); f = dv[i] * sg; l_ = lf[i] * sg; p_ = SEG[i, :2] * (1 - t_) + SEG[i, 3:5] * t_ + l_ * SEG[i, 6] * nr.uniform(.14, .36); z_ = SEG[i, 2] * (1 - t_) + SEG[i, 5] * t_; r_ = max(.11, dE[i] * .00034); two = nr.random() < .5; hw = 0 if two else .68; CB.append((*p_, z_ + .75)); CH_.append((f, l_, .9 if two else 2.0, .3 if two else .85, .62))
            for s_ in ((0,) if two else (-1, 1)): LP += [(*(p_ + f * ((.95 if two else 2.05)) + l_ * s_ * hw), z_ + .75, r_), (*(p_ - f * (.95 if two else 2.05) + l_ * s_ * hw), z_ + .8, r_ * .9)]; LM += [0 if nr.random() < .6 else 1, 2]
CB = np.array(CB); VV = []
for c0, (f, l_, a_, b_, h_) in zip(CB, CH_): VV.append(c0 + cb[:, :1] * np.r_[f, 0] * a_ + cb[:, 1:2] * np.r_[l_, 0] * b_ + cb[:, 2:] * np.array([0, 0, h_]))
bodym = bpy.data.materials.new("UL_nbody"); q_ = bodym.node_tree.nodes["Principled BSDF"]; q_.inputs["Base Color"].default_value = nlin("#4A4E54"); q_.inputs["Roughness"].default_value = .25; qmesh("UL_ncars", np.concatenate(VV), (cf_[None] + 8 * np.arange(len(CB))[:, None, None]).reshape(-1, 4), [bodym]); LP = np.array(LP); boxes("UL_carlights", LP[:, :3], np.repeat(LP[:, 3:4], 3, 1), [emat("UL_hl_w", "#FFF1D8", 16), emat("UL_hl_c", "#DDE9FF", 18), emat("UL_tl", "#FF2A16", 5)], np.array(LM))
# ---- lit shops: ground floors that look onto a busy road ----
bl = bpy.data.objects["UL_buildings"]; me = bl.data; nf = len(me.polygons); cc = np.empty(nf * 3, np.float32); me.polygons.foreach_get("center", cc); cc = cc.reshape(-1, 3); nn_ = np.empty(nf * 3, np.float32); me.polygons.foreach_get("normal", nn_); nn_ = nn_.reshape(-1, 3); R0, RS, RN = EYE - 2600, 4.0, 1300; RA = np.zeros((RN, RN), bool); RBm = np.zeros((RN, RN), bool)
for s_ in SEG[dE < 2500]:
    for t_ in np.linspace(0, 1, 5): g_ = ((s_[:2] * (1 - t_) + s_[3:5] * t_ - R0) / RS).astype(int); (RA if s_[6] >= 8 else RBm)[np.clip(g_[1], 2, RN - 3), np.clip(g_[0], 2, RN - 3)] = True
def dil(a_, k):
    for _ in range(k): a_ = a_ | np.roll(a_, 1, 0) | np.roll(a_, -1, 0) | np.roll(a_, 1, 1) | np.roll(a_, -1, 1)
    return a_
RA, RBm = dil(RA, 2), dil(RBm, 1); pj = ((cc[:, :2] + nn_[:, :2] * 8 - R0) / RS).astype(int); ok = ((pj >= 0) & (pj < RN)).all(1); pj = np.clip(pj, 0, RN - 1); shop = (RA[pj[:, 1], pj[:, 0]] & (nr.random(nf) < .8) | RBm[pj[:, 1], pj[:, 0]] & (nr.random(nf) < .16)) & ok; _wn = np.empty(nf, np.float32); me.attributes["win"].data.foreach_get("value", _wn); shop &= _wn > .5; at2 = me.attributes.new("shop", "FLOAT", "FACE"); at2.data.foreach_set("value", shop.astype(np.float32))
def nd(t, kind, op=None, a_=None, b_=None):
    x = t.nodes.new("ShaderNode" + kind)
    if op: x.operation = op
    for i, v in enumerate((a_, b_)):
        if v is not None: t.links.new(v, x.inputs[i]) if hasattr(v, "node") else setattr(x.inputs[i], "default_value", v)
    return x
SK, WINK = float(E("UL_SHOP", "3.2")), float(E("UL_WINK", "2.6"))
t = bpy.data.materials["UL_wall"].node_tree; p_ = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); uvn = next(n for n in t.nodes if n.type == "UVMAP"); sx = nd(t, "SeparateXYZ"); t.links.new(uvn.outputs[0], sx.inputs[0]); u_, v_ = sx.outputs[0], sx.outputs[1]; fu = nd(t, "Math", "FRACT", u_).outputs[0]; an = t.nodes.new("ShaderNodeAttribute"); an.attribute_name = "shop"; bi = t.nodes.new("ShaderNodeAttribute"); bi.attribute_name = "bid"
M2 = lambda a_, b_, op="MULTIPLY": nd(t, "Math", op, a_, b_).outputs[0]; cl2 = nd(t, "CombineXYZ"); t.links.new(M2(u_, None, "FLOOR"), cl2.inputs[0]); t.links.new(bi.outputs["Fac"], cl2.inputs[1]); wn = t.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; t.links.new(cl2.outputs[0], wn.inputs["Vector"]); sc3 = nd(t, "SeparateColor"); t.links.new(wn.outputs["Color"], sc3.inputs[0])
mask = M2(M2(M2(v_, .06, "GREATER_THAN"), M2(v_, .74, "LESS_THAN")), M2(M2(fu, .06, "GREATER_THAN"), M2(fu, .94, "LESS_THAN"))); mask = M2(M2(mask, an.outputs["Fac"]), M2(wn.outputs["Value"], .62, "LESS_THAN")); rp = t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; el = rp.color_ramp.elements; st = [(0, "#FFE2B8"), (.3, "#F2F6FF"), (.55, "#FFB866"), (.7, "#CFE6FF"), (.8, "#FF5A3C"), (.86, "#5CE0A8"), (.91, "#5AA0FF"), (.95, "#FF6FB0")]; el[0].position, el[0].color = 0, nlin(st[0][1]); el[1].position, el[1].color = st[-1][0], nlin(st[-1][1])
for q2, h2 in st[1:-1]: el.new(q2).color = nlin(h2)
t.links.new(sc3.outputs[0], rp.inputs[0]); mxc = t.nodes.new("ShaderNodeMix"); mxc.data_type = "RGBA"; oldc = p_.inputs["Emission Color"].links[0].from_socket; olds = p_.inputs["Emission Strength"].links[0].from_socket; t.links.new(mask, mxc.inputs[0]); t.links.new(oldc, mxc.inputs[6]); t.links.new(rp.outputs[0], mxc.inputs[7]); t.links.new(mxc.outputs[2], p_.inputs["Emission Color"]); t.links.new(M2(olds, M2(mask, M2(M2(sc3.outputs[1], .9), .35, "ADD")), "MAXIMUM") if SK == 1 else M2(olds, M2(M2(mask, SK), M2(M2(sc3.outputs[1], .9), .35, "ADD")), "MAXIMUM"), p_.inputs["Emission Strength"])
for n_ in ("UL_wall", "UL_glass"):
    m = bpy.data.materials[n_]; m.cycles.emission_sampling = "NONE"
    for x in m.node_tree.nodes:                 # the window lamps: bulb, warm LED, warm white, cool tube, mint CFL
        if x.type == "VALTORGB" and len(x.color_ramp.elements) == 5 and abs(x.color_ramp.elements[1].position - .35) < .01: [setattr(e_, "color", nlin(h_)) for e_, h_ in zip(x.color_ramp.elements, ("#FF8A28", "#FFB060", "#FFD69A", "#B9D6FF", "#8FEBC4"))]
# ---- everything is wet: darker, and shiny where the water stands ----
def wet(mn, dark, lo, hi, scale, a0=.42, a1=.6):
    m = bpy.data.materials.get(mn)
    if not m: return
    t = m.node_tree; p_ = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); g_ = t.nodes.new("ShaderNodeNewGeometry"); nz_ = t.nodes.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = scale; nz_.inputs["Detail"].default_value = 5; t.links.new(g_.outputs["Position"], nz_.inputs["Vector"]); mr = t.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; t.links.new(nz_.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = a0, a1, hi, lo; t.links.new(mr.outputs[0], p_.inputs["Roughness"]); p_.inputs["Specular IOR Level"].default_value = .55; bc = p_.inputs["Base Color"]; dk = t.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs[0].default_value = 1; dk.inputs[7].default_value = (dark, dark, dark, 1)
    if bc.links: t.links.new(bc.links[0].from_socket, dk.inputs[6])
    else: dk.inputs[6].default_value = bc.default_value
    t.links.new(dk.outputs[2], bc)
wet("UL_road", .5, .04, .22, .12); wet("UL_roof", .55, .05, .5, .22, .5, .62); wet("UL_ground", .5, .12, .6, .1, .5, .66); wet("UL_stone", .5, .15, .5, .3); wet("LEAF", .8, .25, .45, 1.5); wet("UL_pave", .5, .05, .3, .2)
WATP = [n for n in bpy.data.materials["UL_water"].node_tree.nodes if n.type == "TEX_NOISE"] if "UL_water" in bpy.data.materials else []
# the lit, wet air over the city fills the shadows (walls keep their colour); the camera and the reflections still see the dark sky
_w = sc.world.node_tree; _lp = _w.nodes.new("ShaderNodeLightPath"); _b = next(n for n in _w.nodes if n.type == "BACKGROUND"); _c = _b.inputs[0].links[0].from_socket; _x = _w.nodes.new("ShaderNodeMix"); _x.data_type = "RGBA"; _w.links.new(_lp.outputs["Is Diffuse Ray"], _x.inputs[0]); _w.links.new(_c, _x.inputs[6]); _f = float(E("UL_FILL", "7")); _x.inputs[7].default_value = (.44 * _f, .37 * _f, .31 * _f, 1); _w.links.new(_x.outputs[2], _b.inputs[0])
print("night: lamps", len(LAMPS), "with light", min(NL_, len(LAMPS)), "cars", len(CB), "shop walls", int(shop.sum()), flush=True)
