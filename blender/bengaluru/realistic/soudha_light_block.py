# Light for shot 6.6, run inside render_still.py (look "night", UL_BLOCK=soudha_light_block.py). Mac, 2 Jan 2027.
# 13 of the 108 windows of the 2 front wings are lit = 12.0% (the 5 guarantees: 12.4% of the state's spending, 2026-27, without debt repayment), in 5 groups: 7, 3, 1, 1, 1.
# SB_N = how many of the 5 groups are on (0 to 5); SB_WIN lamp strength; SB_FLOOD the soft light on the stone; SB_PORCH; SB_MOON cool fill.
SBY = np.array(sc["vs_bays"]).reshape(2, 3, 18, 3); SZ = float(sc["vs_z0"]); sU, sN, sC = np.array([.6919, .7220, 0]), np.array([.7220, -.6919, 0]), np.array([-3180., -368., 0]); sp_ = lambda u, n, z: tuple(sC + sU * u + sN * n + [0, 0, SZ + z])
GR = [("#FFA63C", [(0, 1, c_) for c_ in range(4, 11)]), ("#CFE0FF", [(1, 1, c_) for c_ in range(6, 9)]), ("#FFD23A", [(1, 2, 12)]), ("#FF6E9C", [(0, 2, 14)]), ("#35E0AE", [(1, 1, 14)])]      # money for women, power, food grains, bus travel, graduates; (side: 0 = right, floor, window from the middle)
nw = 0
for h_, W_ in GR[:int(E("SB_N", "5"))]:
    l_ = bpy.data.lights.new("SB_win", "POINT"); l_.color = nlin(h_)[:3]; l_.energy = float(E("SB_WIN", "900")); l_.shadow_soft_size = .25; em_ = emat("SB_lamp", h_, 26)
    for s_, f_, c_ in W_: p_ = SBY[s_, f_, c_]; o = bpy.data.objects.new("SB_win", l_); o.location = (p_[0], p_[1], p_[2] + 3.9); sc.collection.objects.link(o); qmesh("SB_disc", [p_ + [0, 0, 4.7] + sU * a_ + sN * b_ for a_, b_ in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], [(0, 1, 2, 3)], [em_]); nw += 1
def spot(pos, to, w, col, size=60, soft=.6):
    l_ = bpy.data.lights.new("SB_spot", "SPOT"); l_.energy = w; l_.color = nlin(col)[:3]; l_.spot_size = math.radians(size); l_.spot_blend = .8; l_.shadow_soft_size = soft; o = bpy.data.objects.new("SB_spot", l_); o.location = pos; from mathutils import Vector as _V; o.rotation_euler = (_V(to) - _V(pos)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
FK = float(E("SB_FLOOD", "1")); WARM = "#FFC388"
for u_ in (-9, 9): spot(sp_(u_, 59, 21.5), sp_(0, 41, 40), 9000 * FK, WARM, 75)                              # dome, from the porch roof
for u_ in (-30, 30): spot(sp_(u_, 66, .6), sp_(u_ * .55, 50, 26), 16000 * FK, WARM, 55)                       # turrets
for u_ in (-20, 20): spot(sp_(u_, 84, .6), sp_(u_ * .2, 58, 15), 9000 * FK, "#FFD2A0", 60)                    # porch front
for s_ in (1, -1): spot(sp_(s_ * 89, 66, .6), sp_(s_ * 89, 46, 22), 15000 * FK, WARM, 62)                     # corner towers
for s_ in (1, -1):
    for u_ in (28, 40, 52, 64, 76): spot(sp_(s_ * u_, 53.5, .3), sp_(s_ * u_, 47.3, 14), 560 * FK, "#FFC995", 110)      # a low wash on the wings, so that the stone is there but the windows stay dark
PK_ = float(E("SB_PORCH", "1"))
for u_ in (-8.8, -4.6, 0, 4.6, 8.8): l_ = bpy.data.lights.new("SB_porch", "POINT"); l_.energy = 420 * PK_; l_.color = nlin("#FFC98E")[:3]; l_.shadow_soft_size = .3; o = bpy.data.objects.new("SB_porch", l_); o.location = sp_(u_, 54, 15.3); sc.collection.objects.link(o)
# garden lamps on white posts along the drive: 2 round globes each (photo)
gl_ = emat("SB_globe", "#FFF0D2", 22); pm_ = bpy.data.materials.new("SB_post"); pm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.75, .75, .72, 1); gC, gH, gW = [], [], []
for s_ in (1, -1):
    for u_ in (20, 42, 64, 86, 108):
        for n_ in ((86.5,) if u_ > 30 else (80, 127)): c_ = np.array(sp_(s_ * u_, n_, 0)); gC.append(c_ + [0, 0, 2.1]); gH.append((.06, .06, 2.1)); gW.append(0); l_ = bpy.data.lights.new("SB_gl", "POINT"); l_.energy = float(E("SB_GARDEN", "260")); l_.color = nlin("#FFE2B8")[:3]; l_.shadow_soft_size = .22; o = bpy.data.objects.new("SB_gl", l_); o.location = tuple(c_ + [0, 0, 4.75]); sc.collection.objects.link(o); [(gC.append(c_ + sU * d_ + [0, 0, 4.35]), gH.append((.17, .17, .2)), gW.append(1)) for d_ in (-.35, .35)]
boxes("SB_posts", np.array(gC), np.array(gH), [pm_, gl_], np.array(gW))
# wet stone and wet ground: rain darkens them and makes them mirror; puddles where the noise says so
for nm_, lo_, hi_ in (("VS_plinth", .12, .4), ("VS_granite", .42, .7), ("VS_dome", .35, .6)):
    m_ = bpy.data.materials.get(nm_)
    if m_: q_ = next(n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q_.inputs["Roughness"].default_value = (lo_ + hi_) / 2; q_.inputs["Coat Weight"].default_value = .35; q_.inputs["Coat Roughness"].default_value = .15
print("SB: windows lit", nw, "of", SBY.size // 3, "=", round(100 * nw / (SBY.size // 3), 1), "%", flush=True)
