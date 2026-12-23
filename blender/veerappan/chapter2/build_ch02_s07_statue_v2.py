"""CH02_S07_covered-statue: the poet under sackcloth, Ulsoor, Bengaluru, a night of August 2000 (Mac, 2026-12-23).
Only a shape: a seated figure wrapped and roped in sackcloth on a grey granite plinth (~2.5 m) with wide steps, a paved path
with weeds, spiked iron gates, trees, the dark lake behind. No canopy, no gold, no plaque (those are later). One sodium street
lamp at the gate is the warm light. Move: a slow rise from the gate, over the spikes, to the wrapped head, 16 s.
Refs: 01 Research/Images/Chapter II refs (hut, statue). The cloth is a real cloth simulation, tied at three ropes, then frozen."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch02_mac_common as K
from ch02_mac_common import *
OUTB, STILL, SMP, FR = K.args()
log = lambda *a: print("[statue]", *a, flush=True)
rng = random.Random(1991); nr = np.random.default_rng(1991); C.reset()

# ---------------------------------------------------------------- materials
M = C.append_materials(["ACV_fields_mud"]); mud = M["ACV_fields_mud"]
granite = photo_grey("ACV_granite", "beige_wall_001", "#3f4441", "#757a75", (0.55, 0.85), 1.7, nstr=0.8)
granite2 = photo_grey("ACV_granite_dark", "beige_wall_001", "#3c413e", "#6d726d", (0.55, 0.85), 1.4, nstr=0.8)
K.stain(granite, (120, 0.5), (1.1, 0.45), 0.5); K.stain(granite2, (120, 0.5), (0.9, 0.5), 0.35)
pave = [grain(solid(f"ACV_paver_{i}", h, 0.72), 90, 0.5, 0.002) for i, h in enumerate(("#7d827d", "#8b8f8a", "#717671", "#969a94"))]
iron = grain(solid("ACV_iron_gate", "#2b302e", 0.5, metal=0.5), 260, 0.3, 0.0006); plaster = photo_grey("ACV_pillar_plaster", "beige_wall_001", "#6a6f6a", "#a8aaa5", (0.85, 0.96), 1.1, nstr=1.0)
conc = grain(solid("ACV_lamp_pole", "#a8aaa5", 0.7), 60, 0.4, 0.002); kerb = [solid("ACV_kerb_a", "#b9bbb5", 0.8), solid("ACV_kerb_b", "#565b57", 0.8)]
rope = grain(solid("ACV_sack_rope", "#b8b5aa", 0.85), 500, 0.6, 0.001)
FLASH = FB.ACV + r"/Assets/_Channel Assets/Library/03 Textures/Flashback set (ChatGPT generated, ours)"
sack = FB.photo_mat("ACV_sack", FB.pbr_paths("ACV_jute", FLASH) or FB.pbr_paths("ACV_jute"), (0.42, 0.42, 1), rough=(0.68, 0.95), bump=(1.0, 0.012), coat=(0.0, 0.3), gain=1.3)
N, L = sack.node_tree.nodes, sack.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED")      # sacks sewn together: each a little different, dark seams
uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"; br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.offset = 0.4
for k_, v_ in (("Brick Width", 0.62), ("Row Height", 0.46), ("Mortar Size", 0.006), ("Mortar Smooth", 0.4), ("Bias", 0.0)): br.inputs[k_].default_value = v_
br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.55, 0.55, 0.55, 1); br.inputs["Mortar"].default_value = (0.30, 0.30, 0.30, 1)
L.new(uvn.outputs["UV"], br.inputs["Vector"]); src = B.inputs["Base Color"].links[0].from_socket
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
L.new(src, mx.inputs[6]); L.new(br.outputs["Color"], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
ghost = solid("ACV_dark_hidden", "#141816", 0.9)

# ---------------------------------------------------------------- plinth and steps
ST, SN = 0.155, 3
for i in range(SN):
    w, d = 5.4 - i * 0.72, 4.8 - i * 0.72; z = ST * i
    k = 5
    for j in range(k):                                           # each step is laid in slabs
        x0 = -w / 2 + w * j / k; C.box("ACV_step", (x0 + w / k / 2, 0, z + ST / 2), (w / k - 0.008, d, ST - 0.004 + rng.uniform(-0.002, 0.002)), granite2, 0.012)
ZP = ST * SN; PWX, PDY = 1.72, 1.52
C.box("ACV_plinth_foot", (0, 0, ZP + 0.13), (PWX + 0.42, PDY + 0.42, 0.26), granite, 0.018); C.box("ACV_plinth_foot2", (0, 0, ZP + 0.31), (PWX + 0.2, PDY + 0.2, 0.10), granite, 0.015)
z = ZP + 0.36; courses = 4; ch = 0.445
for i in range(courses):
    cuts = [0, 0.5, 1] if i % 2 else [0, 0.28, 0.72, 1]
    for a, b in zip(cuts, cuts[1:]):
        o = C.box("ACV_ashlar", ((a + b - 1) / 2 * PWX, 0, z + ch / 2), ((b - a) * PWX - 0.010, PDY + rng.uniform(-0.012, 0.012), ch - 0.010), granite, 0.014)
    z += ch
C.box("ACV_plinth_core", (0, 0, ZP + 1.2), (PWX - 0.05, PDY - 0.05, 2.0), granite2, 0)
for w_, h_ in ((0.14, 0.07), (0.34, 0.12), (0.12, 0.08)): C.box("ACV_cornice", (0, 0, z + h_ / 2), (PWX + w_, PDY + w_, h_), granite, 0.014); z += h_
TOPZ = z; log("plinth top", round(TOPZ, 2))

# ---------------------------------------------------------------- the hidden figure (collision only) and the sackcloth
# (z, half width x, half depth y, y offset): legs folded, hands in the lap, shoulders, neck, bearded head with a knot of hair
BODY = [(0.00, 0.82, 0.56, -0.10), (0.13, 0.88, 0.60, -0.12), (0.25, 0.82, 0.55, -0.10), (0.36, 0.60, 0.42, -0.04), (0.47, 0.49, 0.32, 0.02), (0.64, 0.50, 0.28, 0.05), (0.82, 0.51, 0.27, 0.06),
        (0.93, 0.45, 0.24, 0.06), (1.00, 0.28, 0.20, 0.03), (1.05, 0.165, 0.175, 0.00), (1.13, 0.185, 0.205, -0.02), (1.25, 0.200, 0.220, -0.01), (1.37, 0.172, 0.190, 0.01), (1.45, 0.105, 0.115, 0.02), (1.49, 0.012, 0.012, 0.02)]


def ring(z):
    for a, b in zip(BODY, BODY[1:]):
        if z <= b[0]:
            t = max(0.0, (z - a[0]) / (b[0] - a[0])); t = t * t * (3 - 2 * t); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return list(BODY[-1][1:])


def rad(ax, ay, th, p=2.4): return (abs(math.cos(th) / ax) ** p + abs(math.sin(th) / ay) ** p) ** (-1 / p)


NT0 = 72; v, f = [], []; zs = np.linspace(0, 1.49, 60)
for z_ in zs:
    ax, ay, oy = ring(z_)
    for k in range(NT0): th = 2 * math.pi * k / NT0; r = rad(ax, ay, th); v.append((math.cos(th) * r, oy + math.sin(th) * r, z_))
f = [(i * NT0 + k, i * NT0 + (k + 1) % NT0, (i + 1) * NT0 + (k + 1) % NT0, (i + 1) * NT0 + k) for i in range(59) for k in range(NT0)] + [tuple(range(NT0))[::-1], tuple(range(59 * NT0, 60 * NT0))]
fig = K.mesh("ACV_hidden_figure", v, f, ghost); fig.location = (0, 0, TOPZ)
slab = C.box("ACV_sim_slab", (0, 0, TOPZ - 0.05), (4, 4, 0.10), ghost, 0)
BANDS = [(1.035, 0.018), (0.46, 0.020)]                      # rope heights on the figure and half widths of the tied strip
CT, CZ = 264, 150
prof = []                                                        # the sack's outline from the crown down: tents from shoulder to knee, then a skirt on the stone
for s in np.linspace(0, 1, CZ):
    prof.append(s)
Zc = np.interp(prof, [0, 0.10, 0.93, 1.0], [1.512, 1.44, 0.02, 0.012]); spill = np.interp(prof, [0.93, 1.0], [0.0, 0.11])
v, uv0 = [], []
for i, (s, z_) in enumerate(zip(prof, Zc)):
    ax, ay, oy = ring(z_); tied = max([math.exp(-((z_ - b) / 0.055) ** 2) for b, _ in BANDS])
    slack = 1.10 - 0.075 * tied; ax, ay = ax * slack + spill[i] + 0.012, ay * slack + spill[i] + 0.012
    if 0.20 < z_ < 0.92:                                          # straight from the shoulders to the knees, not into the waist
        t = (0.92 - z_) / 0.72; ax = max(ax, (0.50 + 0.36 * t ** 2.6) * (1 - 0.06 * tied)); ay = max(ay, (0.29 + 0.27 * t ** 2.2) * (1 - 0.06 * tied))
    for k in range(CT):
        th = 2 * math.pi * k / CT; r = rad(ax, ay, th, 2.3)
        amp = 0.034 * min(1.0, r / 0.45) * (0.35 + 0.65 * (1 - tied)) * min(1, s / 0.08)          # loose folds, no two alike: they lean, split and fade
        w1 = 0.5 + 0.5 * math.sin(2 * th + 0.9 + 1.5 * z_); w2 = 0.5 + 0.5 * math.sin(3 * th - 1.3 - 2.2 * z_)
        r += amp * (0.95 * w1 * math.sin(8 * th + 4.2 * z_ + 1.2 * math.sin(2 * th + 0.4)) + 0.75 * w2 * math.sin(13 * th - 5.5 * z_ + 1.7 * math.sin(3 * th))
                    + 0.40 * (1 - w1) * math.sin(23 * th + 3.0 * z_ + 2.3 * math.sin(2 * th + 1)) + 0.5 * tied * math.sin(41 * th + 2 * math.sin(5 * th)))
        v.append((math.cos(th) * r, oy + math.sin(th) * r, z_))
f = [(i * CT + k, i * CT + (k + 1) % CT, (i + 1) * CT + (k + 1) % CT, (i + 1) * CT + k) for i in range(CZ - 1) for k in range(CT)] + [tuple(range(CT))]
me = bpy.data.meshes.new("ACV_sackcloth"); me.from_pydata(v, [], f); me.materials.append(sack)
uvl = me.uv_layers.new(name="UVMap").data; arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Zc), 0.006))])
for p in me.polygons:
    ks = [me.loops[li].vertex_index % CT for li in p.loop_indices]; wrap = len(p.loop_indices) == 4 and max(ks) - min(ks) > CT / 2
    for li, k in zip(p.loop_indices, ks):
        i = me.loops[li].vertex_index // CT; uvl[li].uv = (((k + CT if wrap and k < CT / 2 else k) / CT) * 3.3, 2.30 - arc[min(i, CZ - 1)])
for p in me.polygons: p.use_smooth = True
cl = bpy.data.objects.new("ACV_sackcloth", me); C.col().objects.link(cl); cl.location = (0, 0, TOPZ)
vg = cl.vertex_groups.new(name="pin")
for i, z_ in enumerate(Zc):
    w = max([1.0 if abs(z_ - b) < h else 0.0 for b, h in BANDS])
    if w and prof[i] < 0.93: vg.add([i * CT + k for k in range(CT)], w, "REPLACE")
for o in (fig, slab):
    md = o.modifiers.new("col", "COLLISION"); o.collision.thickness_outer = 0.006; o.collision.cloth_friction = 25
md = cl.modifiers.new("cloth", "CLOTH"); s = md.settings; s.quality = 7; s.mass = 0.35; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 8; s.bending_stiffness = 0.9
s.vertex_group_mass = "pin"; s.pin_stiffness = 1.0; s.air_damping = 2.0; cs = md.collision_settings; cs.distance_min = 0.006; cs.collision_quality = 3; cs.use_self_collision = False
SIM = int(os.environ.get("SIM", "60")); md.point_cache.frame_start, md.point_cache.frame_end = 1, SIM; sc = bpy.context.scene; sc.render.fps = 24
import time; t0 = time.time()
CACHE = os.path.join(K.HERE, "ch02_s07_sackcloth_v1.npy")               # the settled cloth; delete the file to simulate again
if not os.path.exists(CACHE):
    for f_ in range(1, SIM + 1): sc.frame_set(f_)
else: cl.modifiers.clear(); cl.data.vertices.foreach_set("co", np.load(CACHE).ravel()); cl.data.update()
dg = bpy.context.evaluated_depsgraph_get(); done = bpy.data.meshes.new_from_object(cl.evaluated_get(dg)); cl.modifiers.clear(); cl.data = done; sc.frame_set(1)
co = np.empty(len(done.vertices) * 3); done.vertices.foreach_get("co", co); co = co.reshape(-1, 3); np.save(CACHE, co)
G_ = co[:CT * CZ].reshape(CZ, CT, 3).copy()                             # iron out crossed threads (they showed as dark holes), lap most
for _ in range(9):
    A_ = (np.roll(G_, 1, 1) + np.roll(G_, -1, 1)) / 4; A_[1:-1] += (G_[2:] + G_[:-2]) / 4; w_ = np.where(G_[..., 2:] < 0.50, 0.60, 0.22); G_[1:-1] += (A_[1:-1] - G_[1:-1]) * w_[1:-1]
co = np.concatenate([G_.reshape(-1, 3), co[CT * CZ:]]); done.vertices.foreach_set("co", co.astype(np.float32).ravel()); done.update()
log("cloth %.1f s" % (time.time() - t0), "z", co[:, 2].min().round(3), co[:, 2].max().round(3), "r max", np.hypot(co[:, 0], co[:, 1]).max().round(2))
for o in (fig, slab): bpy.data.objects.remove(o)
sb = cl.modifiers.new("soft", "SUBSURF"); sb.levels = 0; sb.render_levels = 1
# wind: the loose cloth breathes a little, never at the ropes
wg = cl.vertex_groups.new(name="wind"); tied = np.max([np.exp(-((co[:, 2] - b) / 0.10) ** 2) for b, _ in BANDS], 0); wv = np.clip(1 - tied, 0, 1) * np.clip(co[:, 2] / 0.12, 0, 1)
for i, w in enumerate(wv): wg.add([i], float(w), "REPLACE")
tx = bpy.data.textures.new("ACV_wind", "CLOUDS"); tx.noise_scale = 0.42; dp = cl.modifiers.new("wind", "DISPLACE"); dp.texture = tx; dp.vertex_group = "wind"; dp.strength = 0.030; dp.mid_level = 0.5
em_ = bpy.data.objects.new("ACV_wind_mover", None); C.col().objects.link(em_); dp.texture_coords = "OBJECT"; dp.texture_coords_object = em_
em_.location = (0, 0, TOPZ); em_.keyframe_insert("location", frame=1); em_.location = (-2.6, 1.0, TOPZ + 0.3); em_.keyframe_insert("location", frame=FRAMES)
cl.modifiers.move(1, 0)
th_ = np.arctan2(co[:, 1], co[:, 0]); r_ = np.hypot(co[:, 0], co[:, 1])


def rope_at(zf, turns=1.0, th0=0.0, seg=150, wid=0.03, r=0.011, smooth=9):
    """a rope laid on the outside of the cloth: it takes the outermost cloth near it and spans the hollows"""
    P, RR, ZZ = [], [], []
    for i in range(seg):
        a = th0 + 2 * math.pi * turns * i / seg; z_ = zf(i / seg); d = np.abs((th_ - a + math.pi) % (2 * math.pi) - math.pi)
        m = (d < 0.09) & (np.abs(co[:, 2] - z_) < wid); RR.append(r_[m].max() if m.any() else np.nan); ZZ.append(z_)
    RR = np.array(RR); ok = ~np.isnan(RR); RR = np.interp(np.arange(seg), np.arange(seg)[ok], RR[ok]); h = smooth // 2
    RR = np.array([max(RR[(i + j) % seg] if turns == 1 else RR[min(seg - 1, max(0, i + j))] for j in range(-h, h + 1)) for i in range(seg)])
    RR = np.array([np.mean([RR[(i + j) % seg] if turns == 1 else RR[min(seg - 1, max(0, i + j))] for j in range(-h, h + 1)]) for i in range(seg)])
    for i in range(seg): a = th0 + 2 * math.pi * turns * i / seg; P.append((math.cos(a) * (RR[i] + r * 0.4), math.sin(a) * (RR[i] + r * 0.4), TOPZ + ZZ[i]))
    return P


for b, _ in BANDS + [(0.17, 0)]:
    for dz in (-0.010, 0.012): K.tube("ACV_sack_ropering", rope_at(lambda t, b=b, dz=dz: b + dz + 0.004 * math.sin(6 * t), wid=0.014, smooth=3 if b > 0.9 else 5, r=0.0085), 0.0085, rope, 3, True)
for a0, tr in ((-2.75, 0.34), (-0.39, -0.34)):                        # two ropes from the shoulders, crossing on the chest, down to the lap
    K.tube("ACV_sack_ropecross", rope_at(lambda t: 0.93 - 0.47 * t, turns=tr, th0=a0, seg=70, smooth=9, r=0.008), 0.008, rope, 3)
kz = 0.46; m = (np.abs(th_ + 1.35) < 0.1) & (np.abs(co[:, 2] - kz) < 0.03); kr = r_[m].max() + 0.012; kp = Vector((math.cos(-1.35) * kr, math.sin(-1.35) * kr, TOPZ + kz))
for s_ in (-1, 1): K.tube("ACV_sack_knot", [kp + Vector((math.cos(a) * 0.026 * 1.0 + s_ * 0.018, -0.006 + 0.004 * s_, math.sin(a) * 0.020)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.0095, rope, 3, True)
K.tube("ACV_sack_ropetail", [kp + Vector(d) for d in ((0.0, -0.008, 0), (0.012, -0.04, -0.05), (0.03, -0.15, -0.13), (0.05, -0.27, -0.22), (0.06, -0.32, -0.33))], 0.0095, rope, 3, kind="NURBS")
log("sack")

# ---------------------------------------------------------------- path, kerbs, weeds, ground
gz = lambda X, Y: 0.05 * np.sin(X * 0.5 + 1) * np.cos(Y * 0.4) + 0.03 * np.sin(X * 1.7) - 0.06 - np.clip((Y - 12) / 5, 0, 1) * 1.5
ter, fld = C.terrain("ACV_ground", -60, 60, -30, 18, (240, 120), gz, mud)
GY = -7.6; PW2 = 1.55
y = -2.42; i = 0
while y > GY - 5.5:                                               # pavers, a little uneven, some sunk, some lost to weeds
    x = -PW2 + (0.0 if i % 2 else -0.15)
    while x < PW2 - 0.02:
        w = min(0.30, PW2 - x) - 0.006; xx = max(x, -PW2)
        if w > 0.08 and rng.random() > 0.05:
            o = C.box("ACV_paver", (xx + w / 2, y - 0.10, 0.012 + rng.gauss(0, 0.004)), (w, 0.194, 0.06), rng.choice(pave), 0.004); o.rotation_euler = (rng.gauss(0, 0.012), rng.gauss(0, 0.012), rng.gauss(0, 0.006))
        x += 0.30
    y -= 0.20; i += 1
for s_ in (-1, 1):
    for j in range(24):
        o = C.box("ACV_kerb", (s_ * (PW2 + 0.09), -2.6 - j * 0.42, 0.08), (0.13, 0.405, 0.2), kerb[j % 2], 0.015); o.rotation_euler = (rng.gauss(0, 0.02), rng.gauss(0, 0.03), rng.gauss(0, 0.02))
try:
    for area, n_, sd_, sc_ in (((-1.5, -8.5, 1.5, -2.5), 46, 5, (0.25, 0.55)), ((-7, -7.2, -1.75, 3), 300, 6, (0.7, 1.4)), ((1.75, -7.2, 7, 3), 300, 7, (0.7, 1.4)), ((-2.6, -2.75, 2.6, -2.4), 26, 8, (0.35, 0.7)), ((-8, 3, 8, 11), 220, 9, (0.8, 1.6))):
        ms.scatter("Dry Grass", n_, area=area, seed=sd_, lod=1, scale=sc_)
    ms.add_model("Forest Rock", (-3.6, -4.2), rot_z=40, scale=0.45)
except Exception as e: log("grass", e)
log("path")

# ---------------------------------------------------------------- spiked iron gates, pillars, railing on a low wall
GW = 2.05


def spike(x, z, p): bm_ = K.lathe("ACV_gate_spike", [(0.0, 0.115), (0.016, 0.03), (0.010, 0.0), (0.0, 0.0)], iron, 8); bm_.location = (x, 0, z); p.append(bm_)


def gate(side):
    p = []; s_ = side
    topz = lambda u: 2.05 + 0.42 * (abs(2 * u - 1) ** 2.0) * (1 if u < 0.5 else 0.55)       # u 0 at the pillar, 1 at the middle: the swoop in the photos
    for u in (0.0, 1.0): p.append(C.box("ACV_gate_stile", (s_ * -GW * u, 0, 0.08 + topz(u) / 2 - 0.02), (0.045, 0.045, topz(u) - 0.06), iron, 0.004)); spike(s_ * -GW * u, topz(u) + 0.01, p)
    for z_ in (0.16, 0.95, 1.10): p.append(C.box("ACV_gate_rail", (s_ * -GW / 2, 0, z_), (GW, 0.035, 0.035), iron, 0.003))
    p.append(K.tube("ACV_gate_toprail", [(s_ * -GW * u, 0, topz(u) - 0.10) for u in np.linspace(0, 1, 21)], 0.017, iron, 3))
    for i in range(1, 17): u = i / 17; x = s_ * -GW * u; p.append(C.cyl("ACV_gate_bar", (x, 0, 0.13), (x, 0, topz(u)), 0.0095, iron, 10)); spike(x, topz(u) - 0.005, p)
    for i in range(17):
        u = (i + 0.5) / 17; p.append(K.tube("ACV_gate_ring", [(s_ * -GW * u + 0.045 * math.cos(a), 0, 1.025 + 0.045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.006, iron, 2, True))
    K.group(f"ACV_gate_{side:+d}", p, (s_ * GW + 0.0, GY, 0.0), (0, 0, s_ * -4.0))


gate(1); gate(-1)
ch_ = [Vector((0.085 * math.cos(math.pi * a), GY - 0.055 - 0.05 * math.sin(math.pi * a), 1.17 - 0.21 * math.sin(math.pi * a) ** 0.8)) for a in np.linspace(0, 1, 24)]
for i in range(23):                                                # a chain and a padlock where the leaves meet
    o = K.tube("ACV_chain", [(0.0145 * math.cos(t), 0.0075 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.0026, iron, 2, True)
    d_ = (ch_[i + 1] - ch_[i]).normalized(); s_ = d_.cross(Vector((0, 1, 0))).normalized(); u_ = d_.cross(s_); a_ = s_ if i % 2 else u_; b_ = d_.cross(a_)
    o.matrix_world = Matrix.Translation((ch_[i] + ch_[i + 1]) / 2) @ Matrix((d_, a_, b_)).transposed().to_4x4()
C.box("ACV_padlock", (0.0, GY - 0.110, 0.915), (0.050, 0.022, 0.048), iron, 0.006)
for s_ in (-1, 1):
    x = s_ * (GW + 0.32); C.box("ACV_pillar", (x, GY, 1.28), (0.50, 0.50, 2.56), plaster, 0.02); C.box("ACV_pillar_cap", (x, GY, 2.60), (0.62, 0.62, 0.10), plaster, 0.02); C.box("ACV_pillar_cap2", (x, GY, 2.69), (0.46, 0.46, 0.10), plaster, 0.02)
    x0 = GW + 0.57
    for yy, ln in ((GY, 16.0),): C.box("ACV_lowwall", (s_ * (x0 + ln / 2), yy, 0.38), (ln, 0.26, 0.80), plaster, 0.02)
    C.box("ACV_rail_b", (s_ * (x0 + 8), GY, 0.98), (16, 0.03, 0.03), iron, 0); C.box("ACV_rail_t", (s_ * (x0 + 8), GY, 1.82), (16, 0.03, 0.03), iron, 0)
    for i in range(105): xx = s_ * (x0 + 0.1 + i * 0.15); C.cyl("ACV_rail_bar", (xx, GY, 0.78), (xx, GY, 1.98), 0.009, iron, 6, 0.004)
for i in range(170):                                               # the railing on the lake side
    xx = -17 + i * 0.2; C.cyl("ACV_backrail_bar", (xx, 11.0, 0.2), (xx, 11.0, 1.35), 0.010, iron, 5)
C.box("ACV_backwall", (0, 11.0, 0.12), (34, 0.25, 0.5), plaster, 0.02); C.box("ACV_backrail", (0, 11.0, 1.22), (34, 0.03, 0.03), iron, 0)
log("gates")

# ---------------------------------------------------------------- the lake, the far bank
wm = bpy.data.materials.new("ACV_lake"); wm.use_nodes = True; N, L = wm.node_tree.nodes, wm.node_tree.links; B = N["Principled BSDF"]
B.inputs["Base Color"].default_value = (*lin("#102F48"), 1); B.inputs["Roughness"].default_value = 0.09; B.inputs["Specular IOR Level"].default_value = 0.6
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 1.6, 1); L.new(tc.outputs["Object"], mp.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 4; L.new(mp.outputs[0], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05
L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
C.plane("ACV_lake", -400, 400, 13, 330, -1.05, wm)
TP = C.tree_protos()
X, Y, Kd, S = [], [], [], []
for _ in range(460): X.append(rng.uniform(-330, 330)); Y.append(rng.uniform(300, 345)); Kd.append(rng.choice((0, 1, 2, 3, 3, 4))); S.append(rng.uniform(9, 17))
C.scatter("ACV_farbank", TP, np.array(X), np.array(Y), np.array(Kd), np.array(S), nr.uniform(0, 6.28, len(X)), np.full(len(X), -1.2))
C.plane("ACV_farground", -400, 400, 298, 420, -0.9, mud)
far = emit("ACV_far_window", "#8affe8", 4.0)
for i in range(7): C.box("ACV_far_window", (rng.uniform(-190, 190), 297, rng.uniform(1.5, 7)), (0.8, 0.1, 0.8), far, 0)

# ---------------------------------------------------------------- trees of the little park: kept off the line from the camera to the figure
CAM0, CAM1, MID = (0.30, -11.8, 1.32), (0.95, -5.4, 4.02), (0.60, -9.7, 2.80)
L0, L1 = (0.05, 0, 2.35), (-0.05, 0, TOPZ + 0.82)
X, Y, Kd, S = [], [], [], []


def add(x, y, k, s): X.append(x); Y.append(y); Kd.append(k); S.append(s)


for x, y, k, s in ((-6.6, 1.5, 1, 7.4), (-8.6, -3.6, 0, 8.4), (6.9, 2.4, 3, 7.6), (9.0, -2.4, 1, 8.2), (-5.4, 8.0, 1, 7.0), (5.0, 9.0, 0, 7.8), (-11.5, 6, 4, 8.6), (12.0, 6.5, 2, 9.2), (-14.5, -1, 3, 9.4), (15.5, 0.5, 0, 9.6), (-19, 7, 1, 10), (20, 7.5, 3, 10)): add(x, y, k, s)
for _ in range(60):
    x = rng.choice((-1, 1)) * rng.uniform(3.4, 16); y = rng.uniform(-6.6, 10.4)
    if abs(x) < 4.6 and y < 0.5: continue
    add(x, y, 5, rng.uniform(0.9, 2.1))
for _ in range(30): add(rng.choice((-1, 1)) * rng.uniform(2.2, 4.2), rng.uniform(-6.8, -3.0), 5, rng.uniform(0.35, 0.75))
C.scatter("ACV_parktrees", TP, np.array(X), np.array(Y), np.array(Kd), np.array(S), nr.uniform(0, 6.28, len(X)), C.ground_z(fld, np.array(X), np.array(Y)))
log("trees", len(X))

# ---------------------------------------------------------------- the street lamp at the gate: 1990s sodium, the one warm light
PX, PY = -5.1, GY + 1.6; HZ = 5.75; head = Vector((PX + 1.25, PY + 0.45, HZ))
C.cyl("ACV_pole", (PX, PY, -0.1), (PX, PY, 5.75), 0.095, conc, 12, 0.07)
K.tube("ACV_lamp_arm", [(PX, PY, 5.35), (PX + 0.35, PY + 0.12, 5.78), (PX + 0.85, PY + 0.30, 5.88), tuple(head + Vector((-0.12, -0.05, 0.05)))], 0.024, iron, 3, kind="NURBS")
hdm = K.lathe("ACV_lamp_hood", [(0.0, 0.10), (0.05, 0.095), (0.11, 0.05), (0.17, -0.03), (0.175, -0.04)], iron, 28); hdm.location = head; hdm.scale = (1.35, 0.9, 1); hdm.rotation_euler.z = math.radians(20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=20, ring_count=12, location=head + Vector((0, 0, -0.03))); bb = bpy.context.object; bb.name = "ACV_lamp_bulb"; bb.data.materials.append(emit("ACV_lamp_bulb", "#ffb76a", 60)); bb.scale = (1.3, 0.8, 0.7); bb.visible_shadow = False
K.lamp("ACV_lamp_street", "SPOT", head + Vector((0, 0, -0.06)), 1150, SODIUM, (0.0, -0.2, TOPZ - 0.1), spot_size=math.radians(58), spot_blend=0.85, shadow_soft_size=0.07)
K.lamp("ACV_lamp_pool", "SPOT", head + Vector((0, 0, -0.06)), 260, SODIUM, head + Vector((0.5, 0.3, -5)), spot_size=math.radians(110), spot_blend=0.9, shadow_soft_size=0.07)
C.light("night", key_energy=1.0, key_rot=(48, 0, 140), world_strength=0.15)
K.haze((0, 0, 4.0), (46, 34, 8.2), 0.011)
log("recolour", RC.recolour(subjects=["ACV_sack"], warm=["ACV_lamp_street", "ACV_lamp_pool"], warm_emit=["ACV_lamp_bulb"], keep=["ACV_lake", "ACV_beam_haze", "ACV_key", "ACV_far_window"], subject_coat=0.02))
RC.green_leaves(.5)      # user, 23 Dec: some green in the trees
B = next(n for n in sack.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); B.inputs["Coat Weight"].default_value = 0.03; B.inputs["Coat Roughness"].default_value = 0.6; B.inputs["Specular IOR Level"].default_value = 0.18   # sackcloth drinks light
B.inputs["Sheen Weight"].default_value = 0.25; B.inputs["Sheen Roughness"].default_value = 0.6

C.camera_move("camA", CAM0, CAM1, L0, L1, 34, focus=(0, -0.4, TOPZ + 0.8), fstop=3.2, frames=FRAMES, mid=MID)
K.finish(OUTB, STILL, SMP, FR, 1.0, log)
