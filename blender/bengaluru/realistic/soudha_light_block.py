# Light for shot 6.6, run inside render_still.py (look "night", UL_BLOCK=soudha_light_block.py). Mac, 2 Jan 2027.
# 13 of the 108 windows of the 2 front wings are lit = 12.0% (the 5 guarantees: 12.4% of the state's spending, 2026-27, without debt repayment), in 5 groups: 7, 3, 1, 1, 1.
# SB_N = how many of the 5 groups are on (0 to 5); SB_WIN lamp strength; SB_FLOOD the soft light on the stone; SB_PORCH; SB_MOON cool fill.
SBY = np.array(sc["vs_bays"]).reshape(2, 3, 18, 3); SZ = float(sc["vs_z0"]); sU, sN, sC = np.array([.6919, .7220, 0]), np.array([.7220, -.6919, 0]), np.array([*sc["vs_c"], 0.]); sp_ = lambda u, n, z: tuple(sC + sU * u + sN * n + [0, 0, SZ + z])
GR = [("#FF9A2A", [(0, 1, c_) for c_ in range(4, 11)]), ("#CFE0FF", [(1, 1, c_) for c_ in range(6, 9)]), ("#FFD23A", [(1, 2, 12)]), ("#FF6E9C", [(0, 2, 14)]), ("#35E0AE", [(1, 1, 14)])]      # money for women, power, food grains, bus travel, graduates; (side: 0 = right, floor, window from the middle)
nw = 0
for h_, W_ in GR[:int(E("SB_N", "5"))]:
    l_ = bpy.data.lights.new("SB_win", "POINT"); l_.color = nlin(h_)[:3]; l_.energy = float(E("SB_WIN", "520")); l_.shadow_soft_size = .25; em_ = emat("SB_lamp", h_, 14)
    for s_, f_, c_ in W_: p_ = SBY[s_, f_, c_]; o = bpy.data.objects.new("SB_win", l_); o.location = (p_[0], p_[1], p_[2] + 3.9); sc.collection.objects.link(o); qmesh("SB_disc", [p_ + [0, 0, 4.7] + sU * a_ + sN * b_ for a_, b_ in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], [(0, 1, 2, 3)], [em_]); nw += 1
def spot(pos, to, w, col, size=60, soft=.6):
    l_ = bpy.data.lights.new("SB_spot", "SPOT"); l_.energy = w; l_.color = nlin(col)[:3]; l_.spot_size = math.radians(size); l_.spot_blend = .8; l_.shadow_soft_size = soft; o = bpy.data.objects.new("SB_spot", l_); o.location = pos; from mathutils import Vector as _V; o.rotation_euler = (_V(to) - _V(pos)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
FK = float(E("SB_FLOOD", "1")); WARM = "#FFC388"
for u_ in (-9, 9): spot(sp_(u_, 59, 21.5), sp_(0, 41, 40), 9000 * FK, WARM, 75)                              # dome, from the porch roof
for u_, n_ in ((-34, 38), (34, 38), (-30, 46), (30, 46)): spot(sp_(u_, n_, 18.2), sp_(0, 41.5, 41), 7000 * FK, WARM, 42)      # dome and lions, from the roofs of the wings
for u_, n_, w_ in ((-89, 44, 1), (89, 44, 1), (-89, -51, 1), (89, -51, 1), (-17.4, 50.5, .7), (17.4, 50.5, .7)): spot(sp_(u_ * .84 if abs(u_) > 50 else u_ * 1.7, n_ - 6, 18.4), sp_(u_, n_, 31), 3000 * w_ * FK, WARM, 60)      # the small domes
for u_ in (-30, 30): spot(sp_(u_, 66, .6), sp_(u_ * .55, 50, 26), 16000 * FK, WARM, 55)                       # turrets
for u_ in (-20, 20): spot(sp_(u_, 84, .6), sp_(u_ * .2, 58, 15), 9000 * FK, "#FFD2A0", 60)                    # porch front
for s_ in (1, -1): spot(sp_(s_ * 89, 66, .6), sp_(s_ * 89, 46, 22), 15000 * FK, WARM, 62)                     # corner towers
for s_ in (1, -1):
    for u_ in (28, 40, 52, 64, 76): spot(sp_(s_ * u_, 53.5, .3), sp_(s_ * u_, 47.3, 14), 330 * FK, "#FFC995", 110)      # a low wash on the wings, so that the stone is there but the windows stay dark
PK_ = float(E("SB_PORCH", "1"))
for u_ in (-8.8, -4.6, 0, 4.6, 8.8): l_ = bpy.data.lights.new("SB_porch", "POINT"); l_.energy = 420 * PK_; l_.color = nlin("#FFC98E")[:3]; l_.shadow_soft_size = .3; o = bpy.data.objects.new("SB_porch", l_); o.location = sp_(u_, 54, 15.3); sc.collection.objects.link(o)
# garden lamps on white posts along the drive: 2 round globes each (photo)
gl_ = emat("SB_globe", "#FFF0D2", 22); pm_ = bpy.data.materials.new("SB_post"); pm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.75, .75, .72, 1); gC, gH, gW = [], [], []
for s_ in (1, -1):
    for u_ in (20, 42, 64, 86, 108):
        for n_ in ((86.5,) if u_ > 30 else (80, 127)): c_ = np.array(sp_(s_ * u_, n_, 0)); gC.append(c_ + [0, 0, 1.9]); gH.append((.06, .06, 2.3)); gW.append(0); l_ = bpy.data.lights.new("SB_gl", "POINT"); l_.energy = float(E("SB_GARDEN", "260")); l_.color = nlin("#FFE2B8")[:3]; l_.shadow_soft_size = .22; o = bpy.data.objects.new("SB_gl", l_); o.location = tuple(c_ + [0, 0, 4.75]); sc.collection.objects.link(o); [(gC.append(c_ + sU * d_ + [0, 0, 4.35]), gH.append((.17, .17, .2)), gW.append(1)) for d_ in (-.35, .35)]
boxes("SB_posts", np.array(gC), np.array(gH), [pm_, gl_], np.array(gW))
# wet stone and wet ground: rain darkens them and makes them mirror; puddles where the noise says so
for nm_, lo_, hi_ in (("VS_plinth", .12, .4), ("VS_granite", .42, .7), ("VS_dome", .35, .6)):
    m_ = bpy.data.materials.get(nm_)
    if m_: q_ = next(n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q_.inputs["Roughness"].default_value = (lo_ + hi_) / 2; q_.inputs["Coat Weight"].default_value = .35; q_.inputs["Coat Roughness"].default_value = .15
m_ = bpy.data.materials.get("VS_drive")                             # wet asphalt: a soft sheen all over, mirrors only where the puddles stand; the biggest one (SB_PUD metres) inside the gate, before the first camera
if m_:
    t_ = m_.node_tree; q_ = next(n for n in t_.nodes if n.type == "BSDF_PRINCIPLED"); q_.inputs["Base Color"].default_value = nlin("#232323"); tc_ = t_.nodes.new("ShaderNodeNewGeometry"); n1, n2, r1, r2, b_ = [t_.nodes.new("ShaderNode" + k) for k in ("TexNoise", "TexNoise", "ValToRGB", "ValToRGB", "Bump")]
    n1.inputs["Scale"].default_value = .11; n1.inputs["Detail"].default_value = 5; n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 5; [t_.links.new(tc_.outputs["Position"], n.inputs["Vector"]) for n in (n1, n2)]; PX, PY, PR = sp_(-.5, 119, 0)[0], sp_(-.5, 119, 0)[1], float(E("SB_PUD", "17")); dv_, sm_ = t_.nodes.new("ShaderNodeVectorMath"), t_.nodes.new("ShaderNodeMath"); dv_.operation = "DISTANCE"; dv_.inputs[1].default_value = (PX, PY, SZ); t_.links.new(tc_.outputs["Position"], dv_.inputs[0]); sm_.operation = "MULTIPLY_ADD"; sm_.inputs[1].default_value = -.34 / PR; sm_.inputs[2].default_value = .34; mx_ = t_.nodes.new("ShaderNodeMath"); mx_.operation = "MAXIMUM"; mx_.inputs[1].default_value = 0; t_.links.new(dv_.outputs["Value"], sm_.inputs[0]); t_.links.new(sm_.outputs[0], mx_.inputs[0]); ad_ = t_.nodes.new("ShaderNodeMath"); ad_.operation = "ADD"; t_.links.new(n1.outputs[0], ad_.inputs[0]); t_.links.new(mx_.outputs[0], ad_.inputs[1]); r1.color_ramp.elements[0].position = .50; r1.color_ramp.elements[0].color = (.42, .42, .42, 1); r1.color_ramp.elements[1].position = .60; r1.color_ramp.elements[1].color = (.03, .03, .03, 1); t_.links.new(ad_.outputs[0], r1.inputs[0]); t_.links.new(r1.outputs[0], q_.inputs["Roughness"])
    r2.color_ramp.elements[0].position = .50; r2.color_ramp.elements[0].color = (.5, .5, .5, 1); r2.color_ramp.elements[1].position = .60; r2.color_ramp.elements[1].color = (0, 0, 0, 1); t_.links.new(ad_.outputs[0], r2.inputs[0]); t_.links.new(r2.outputs[0], b_.inputs["Strength"]); b_.inputs["Distance"].default_value = .02; t_.links.new(n2.outputs[0], b_.inputs["Height"]); t_.links.new(b_.outputs[0], q_.inputs["Normal"])
if E("SB_CARS", "1") == "1":                                        # a few of the shared textured vehicles on Dr Ambedkar Road; India drives on the left: the carriageway by the fence runs north-east, the near one south-west
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit2.py")).read()); k2_load(True, .8); HN, HS_ = 43.8, 223.8
    for nm_ in ("UL_ncars", "UL_carlights"):                            # the far traffic's plain boxes leave this stretch of road
        o_ = bpy.data.objects.get(nm_)
        if o_: q_ = coords(o_); r_ = q_[:, :2] - sC[:2]; q_[(np.abs(r_ @ sU[:2]) < 150) & (r_ @ sN[:2] > 120) & (r_ @ sN[:2] < 175), 2] -= 300; o_.data.vertices.foreach_set("co", q_.ravel()); o_.data.update()
    for kd_, u_, n_, hd_, c_, v_ in (("auto", -31, 155.6, HS_, "#F2C21A", 0), ("sedan", -12.5, 151.4, HS_, "#EDEDEA", 0), ("scooter", -2.5, 156.2, HS_, "#8E1F1F", 0), ("bus", 22, 155.4, HS_, "#EDEDEA", 0), ("hatchback", 9, 151.2, HS_, "#B9BDC0", 0), ("auto", 41, 151.6, HS_, "#F2C21A", 0), ("suv", -58, 151.4, HS_, "#1E2022", 0),
                                     ("bus", -44, 138.4, HN, "#EDEDEA", 1), ("auto", -23, 138.6, HN, "#F2C21A", 0), ("motorbike", -9, 142.9, HN, "#1E2022", 0), ("suv", 3.5, 138.5, HN, "#6E7276", 0), ("hatchback", -34, 143.0, HN, "#8E1F1F", 0), ("scooter", 15, 142.8, HN, "#2E3F5C", 0), ("sedan", 31, 138.4, HN, "#2E3F5C", 0), ("auto", 52, 142.8, HN, "#F2C21A", 0), ("truck", 74, 138.6, HN, "#C9C2B0", 0)):
        x_, y_, z_ = sp_(u_, n_, -.45); k2(kd_, x_, y_, z_, hd_, c_, True, v_, float(E("SB_CARK", "1")))
# 3 Jan 2027: the map's street lamps stood on the asphalt of our wider Dr Ambedkar Road: to the footpath (n 130.9), into the middle strip (146.7, 147.8) or behind the far kerb (168.7), with their heads and lights
pl_ = bpy.data.objects.get("UL_lamppoles")
if pl_:
    q_ = coords(pl_); r_ = q_[:, :2] - sC[:2]; PU, PN = r_ @ sU[:2], r_ @ sN[:2]; on_ = (np.abs(PU) < 150) & (PN > 131) & (PN < 168.5)
    to_ = lambda n: np.array([130.9, 146.7, 147.8, 168.7])[np.abs(np.asarray(n)[:, None] - np.array([130.9, 146.7, 147.8, 168.7])).argmin(1)] - n
    mid_ = [(PU[on_][k], PN[on_][k]) for k in np.unique(np.round(np.c_[PU[on_], PN[on_]] / 1.5).astype(int), axis=0, return_index=True)[1]]; B_ = []
    for u_, n_ in mid_:
        k = on_ & (np.hypot(PU - u_, PN - n_) < 1.2); c_ = (PU[k].mean(), PN[k].mean())
        if not any(np.hypot(c_[0] - b[0], c_[1] - b[1]) < 1.0 for b in B_): B_.append(c_)
    B_ = np.array(B_).reshape(-1, 2); sh_ = to_(B_[:, 1]) if len(B_) else []
    def lampmove(xy, reach):
        r = np.asarray(xy, float)[:, :2] - sC[:2]; u, n = r @ sU[:2], r @ sN[:2]; d = np.hypot(u[:, None] - B_[:, 0], n[:, None] - B_[:, 1]); i = d.argmin(1); return np.where(d[np.arange(len(u)), i] < reach, np.asarray(sh_)[i], 0.)[:, None] * np.asarray(sN[:2], float)[None]
    if len(B_):
        for o_ in list(bpy.data.objects):
            if not (o_.name.startswith("UL_") and "lamp" in o_.name.lower()): continue
            if o_.type == "MESH": q_ = coords(o_); q_[:, :2] += lampmove(q_, 1.2 if o_ is pl_ else 3.2); o_.data.vertices.foreach_set("co", q_.ravel()); o_.data.update()
            elif o_.type == "LIGHT": m_ = lampmove([o_.location[:2]], 3.2)[0]; o_.location.x += m_[0]; o_.location.y += m_[1]
        print("SB: street lamps moved off the road", len(B_), "by", np.round(sorted(set(np.round(sh_, 1))), 1))
for o_ in list(bpy.data.objects):                                   # street lamps of the near side out of the camera's way
    if o_.name.startswith("UL_") and ("lamp" in o_.name.lower() or "pole" in o_.name.lower()):
        if o_.type == "LIGHT": r_ = np.array(o_.location[:2]) - sC[:2]; o_.hide_render = o_.hide_render or bool(abs(r_ @ sU[:2]) < 48 and 144 < r_ @ sN[:2] < 215)
        elif o_.type == "MESH": q_ = coords(o_); r_ = q_[:, :2] - sC[:2]; q_[(np.abs(r_ @ sU[:2]) < 48) & (r_ @ sN[:2] > 144) & (r_ @ sN[:2] < 215), 2] -= 300; o_.data.vertices.foreach_set("co", q_.ravel()); o_.data.update()
for u_ in (-68, -46, -28, 28, 46, 68): spot(sp_(u_, -37.5, 1.0), sp_(u_, -41.7, 15), 1100 * FK, WARM, 80)      # yard lamps wash the back wing from below
if float(E("SB_GRASS", "0")) > 0:                                   # real blades on the lawn, SB_GRASS metres out from the gate (only for cameras near the ground)
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grass.py")).read()); gr_ = float(E("SB_GRASS")); gs_ = .8
    uu, nn_ = [v.ravel() for v in np.meshgrid(np.arange(9.4, 9.4 + gr_, gs_), np.arange(99.9, 127.8, gs_))]; uu, nn_ = np.r_[uu, -uu], np.r_[nn_, nn_]; k_ = np.hypot(uu + 1.2, nn_ - 129.4) < gr_ + 8; uu, nn_ = uu[k_], nn_[k_]; grass(np.c_[sC[:2] + uu[:, None] * sU[:2] + nn_[:, None] * sN[:2], SZ + .11 - np.clip((nn_ - 95) / 36, 0, 1) * .3], gs_)
print("SB: windows lit", nw, "of", SBY.size // 3, "=", round(100 * nw / (SBY.size // 3), 1), "%", flush=True)
