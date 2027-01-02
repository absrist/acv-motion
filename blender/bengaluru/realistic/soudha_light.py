# soudha_light.py: the light for shot 6.6, run by realify.py (RF_BLOCK, private Mac copy of the kit). Mac, 2 Jan 2027.
# 13 of the 108 windows of the 2 front wings are lit = 12.0% (the 5 guarantees: 12.4% of the state's spending, 2026-27, without debt repayment), in 5 groups: 7, 3, 1, 1, 1.
# SB_N = how many of the 5 groups are on (0 to 5); SB_WIN lamp strength; SB_FLOOD the soft light on the stone; SB_PORCH; SB_GARDEN.
import numpy as np
from mathutils import Vector as _V
_E = os.environ.get; SBY = np.array(scn["vs_bays"]).reshape(2, 3, 18, 3); SZ = float(scn["vs_z0"]); sU, sN, sC = np.array([.6919, .7220, 0]), np.array([.7220, -.6919, 0]), np.array([*scn["vs_c"], 0.]); sp_ = lambda u, n, z: tuple(sC + sU * u + sN * n + [0, 0, SZ + z])
def _em(name, h, s): m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = lin(h); e.inputs[1].default_value = s; o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
def _mesh(name, P, F, mats, mi=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(float(v) for v in p) for p in P], [], F); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); return o
def _light(kind, pos, w, col, r=.25): l = bpy.data.lights.new("SB_" + kind, kind); l.energy = w; l.color = lin(col)[:3]; l.shadow_soft_size = r; o = bpy.data.objects.new("SB_" + kind, l); o.location = pos; scn.collection.objects.link(o); return o
def _spot(pos, to, w, col, size=60): o = _light("SPOT", pos, w, col, .6); o.data.spot_size = math.radians(size); o.data.spot_blend = .8; o.rotation_euler = (_V(to) - _V(pos)).to_track_quat("-Z", "Y").to_euler()
# money for women, power, food grains, bus travel, graduates; (side: 0 = right, floor, window counted from the middle)
GR = [("#FFA63C", [(0, 1, c_) for c_ in range(4, 11)]), ("#CFE0FF", [(1, 1, c_) for c_ in range(6, 9)]), ("#FFD23A", [(1, 2, 12)]), ("#FF6E9C", [(0, 2, 14)]), ("#35E0AE", [(1, 1, 14)])]
nw = 0
for h_, W_ in GR[:int(_E("SB_N", "5"))]:
    em_ = _em("SB_lamp", h_, 14)
    for s_, f_, c_ in W_: p_ = SBY[s_, f_, c_]; _light("POINT", (p_[0], p_[1], p_[2] + 3.9), float(_E("SB_WIN", "260")), h_); _mesh("SB_disc", [p_ + [0, 0, 4.7] + sU * a_ + sN * b_ for a_, b_ in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], [(0, 1, 2, 3)], [em_]); nw += 1
FK_ = float(_E("SB_FLOOD", "1")); WARM = "#FFC388"
for u_ in (-9, 9): _spot(sp_(u_, 59, 21.5), sp_(0, 41, 40), 9000 * FK_, WARM, 75)                             # dome, from the porch roof
for u_, n_ in ((-34, 38), (34, 38), (-30, 46), (30, 46)): _spot(sp_(u_, n_, 18.2), sp_(0, 41.5, 41), 9000 * FK_, WARM, 42)      # dome and lions, from the roofs of the wings
for u_, n_, w_ in ((-89, 44, 1), (89, 44, 1), (-89, -51, 1), (89, -51, 1), (-17.4, 50.5, .7), (17.4, 50.5, .7)): _spot(sp_(u_ * .84 if abs(u_) > 50 else u_ * 1.7, n_ - 6, 18.4), sp_(u_, n_, 31), 3600 * w_ * FK_, WARM, 60)      # the small domes
for u_ in (-30, 30): _spot(sp_(u_, 66, .6), sp_(u_ * .55, 50, 26), 16000 * FK_, WARM, 55)                      # turrets
for u_ in (-20, 20): _spot(sp_(u_, 84, .6), sp_(u_ * .2, 58, 15), 9000 * FK_, "#FFD2A0", 60)                   # porch front
for s_ in (1, -1):
    _spot(sp_(s_ * 89, 66, .6), sp_(s_ * 89, 46, 22), 15000 * FK_, WARM, 62)                                   # corner towers
    for u_ in (28, 40, 52, 64, 76): _spot(sp_(s_ * u_, 53.5, .3), sp_(s_ * u_, 47.3, 14), 560 * FK_, "#FFC995", 110)      # a low wash on the wings: the stone is there, the other windows stay dark
for u_ in (-8.8, -4.6, 0, 4.6, 8.8): _light("POINT", sp_(u_, 54, 15.3), 420 * float(_E("SB_PORCH", "1")), "#FFC98E", .3)
# garden lamps on white posts along the drive, 2 round globes each (photo)
pm_ = bpy.data.materials.new("SB_post"); pm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.75, .75, .72, 1); gl_ = _em("SB_globe", "#FFF0D2", 22); P_, F_, I_ = [], [], []
def _cube(c, h, m):
    k = len(P_); P_.extend(np.array(c) + np.array([a, b, d]) * h for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))); F_.extend([(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)]); I_.extend([m] * 6)
for s_ in (1, -1):
    for u_ in (20, 42, 64, 86, 108):
        for n_ in ((86.5,) if u_ > 30 else (80, 127)):
            c_ = np.array(sp_(s_ * u_, n_, 0)); _cube(c_ + [0, 0, 2.1], (.06, .06, 2.1), 0); [_cube(c_ + sU * d_ + [0, 0, 4.35], (.17, .17, .2), 1) for d_ in (-.35, .35)]; _light("POINT", tuple(c_ + [0, 0, 4.75]), float(_E("SB_GARDEN", "260")), "#FFE2B8", .22)
_mesh("SB_posts", P_, F_, [pm_, gl_], I_)
# wet stone; the drive is a wet road with puddles, like the kit's roads
for nm_, r_, ct_ in (("VS_plinth", .28, .35), ("VS_granite", .56, .3), ("VS_dome", .48, .35), ("VS_terrace", .4, .3)):
    m_ = bpy.data.materials.get(nm_)
    if m_: q_ = next(n for n in m_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q_.inputs["Roughness"].default_value = r_; q_.inputs["Coat Weight"].default_value = ct_; q_.inputs["Coat Roughness"].default_value = .15
m_ = bpy.data.materials.get("VS_drive")
if m_: nt_ = m_.node_tree; q_ = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"); wm_ = wet_mask(nt_); rg_ = N(nt_, "ShaderNodeMapRange", **{"To Min": .34, "To Max": .04}); L(nt_, wm_, rg_.inputs["Value"]); L(nt_, rg_.outputs[0], q_.inputs["Roughness"]); q_.inputs["Base Color"].default_value = lin("#1E1E1F")
print("SB: windows lit", nw, "of", SBY.size // 3, "=", round(100 * nw / (SBY.size // 3), 1), "%", flush=True)
