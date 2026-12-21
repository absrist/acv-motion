"""Veerappan flashback 1, FB1-S06: the sandalwood hideout, v3 (Mac, 2026-12-21).

User (21 Dec): "The scene of the hut with sandal woods needs bigger sandal logs, it still looks empty. The hut doesn't look
good yet, get GPT reference, the hut can be grey or white (the one we use), but the logs, and main characters should be lit
with some colors we use to showcase. And I think we need some camera motion, subtle panning, cinematic zoom, aerial camera
looks. Also the visuals need some depth, like some blurs, but very subtle touch."
Look frame: 03 Storyboard/GPT References/10 Flashback 1 fixes/GPT_FB1_S06_sandalwood_hideout_look_v1.png
  - an open shed, four rough poles, a ragged thatch roof with a tarp over it: matte grey / off-white (our village look)
  - two tall stacks of big logs under it (1.6-2.4 m long, 25-40 cm thick), cut ends facing the camera
  - in front: split heartwood billets glowing warm (the subject), gunny sacks, a chopping stump with an axe,
    a cooking pot on three stones with embers
  - one hurricane lantern hanging from the roof beam = the only warm light; the logs are the glossy subject
  - forest all round: teal-grey trees from the farm kit, mist; leaves close to the lens, out of focus
Camera: a slow push in with a slight crane down (16 s), lens 35 mm, f/2.8 focused on the front billets.

  blender -b --factory-startup --python build_fb1_hideout_v3.py -- <out.blend> [still.png] [samples]
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb1_common as C
FB, ms, RC = C.FB, C.ms, C.RC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(C.HERE, "fb1_hideout_v3.blend")
STILL = argv[1] if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
FRAMES = int(os.environ.get("FB1_FRAMES", "384"))
R = random.Random(21); rng = np.random.default_rng(21); random.seed(21)
log = lambda *a: print("[hideout]", *a, flush=True)

C.reset()
LIB = FB.ACV + "/Assets/_Channel Assets/Library/03 Textures"
FLASH = LIB + "/Flashback set (ChatGPT generated, ours)"

# ---------------------------------------------------------------- materials
sp = FB.pbr_paths("ACV_sandal_side"); ep = FB.pbr_paths("ACV_sandal_end")
bark_sandal = FB.photo_mat("ACV_sandal_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (0.8, 0.8, 1), rough=(0.5, 0.85), bump=(0.9, 0.01), coat=(0.1, 0.2))
side = FB.photo_mat("ACV_sandal_side", sp, (0.6, 0.6, 1), rough=(0.32, 0.58), bump=(0.5, 0.005), coat=(0.3, 0.12))
def end_grain(name):
    """a sandalwood cut end: dark warm heartwood core, pale sapwood rim, growth rings, a thin bark ring (UV centred on the end)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]
    uv = N.new("ShaderNodeUVMap"); sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0)
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(uv.outputs[0], sub.inputs[0]); L.new(sub.outputs[0], ln.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; L.new(uv.outputs[0], nz.inputs["Vector"])
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; wob.inputs[1].default_value = 0.04
    L.new(nz.outputs["Fac"], wob.inputs[0]); L.new(ln.outputs["Value"], wob.inputs[2])
    rings = N.new("ShaderNodeTexWave"); rings.wave_type = "RINGS"; rings.inputs["Scale"].default_value = 9.0; rings.inputs["Distortion"].default_value = 2.0
    L.new(uv.outputs[0], rings.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = 0.0; E[0].color = (*FB.srgb("#7a3c16"), 1); E[1].position = 0.50; E[1].color = (*FB.srgb("#d9b47c"), 1)
    for pos, h in ((0.30, "#a65f2a"), (0.40, "#c98f52"), (0.47, "#6a5240")): e = E.new(pos); e.color = (*FB.srgb(h), 1)
    L.new(wob.outputs[0], cr.inputs["Fac"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 0.25
    L.new(cr.outputs["Color"], mix.inputs[6]); L.new(rings.outputs["Color"], mix.inputs[7]); L.new(mix.outputs[2], B.inputs["Base Color"])
    B.inputs["Roughness"].default_value = 0.42; B.inputs["Coat Weight"].default_value = 0.3; B.inputs["Coat Roughness"].default_value = 0.12
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; L.new(rings.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    return m


end = end_grain("ACV_sandal_end")
heart = FB.wood_proc("ACV_sandal_heart", FB.srgb("#c9853f"), FB.srgb("#8f4f22"), rings=False, rough=0.32, coat=(0.4, 0.1))
pole = FB.photo_mat("ACV_pole", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (1.0, 1.0, 2.0), coords="BOX", rough=(0.6, 0.9), bump=(0.7, 0.008), coat=(0.0, 0.3))
thp = FB.pbr_paths("ACV_thatch")
thatch = FB.photo_mat("ACV_thatch", thp, (1.2, 1.2, 1), rough=(0.7, 0.95), bump=(0.9, 0.02), coat=(0.0, 0.3)) if thp else FB.flat("ACV_thatch", FB.srgb("#9c9a92"), rough=0.85)
tarp = FB.photo_mat("ACV_tarp", FB.pbr_paths("ACV_tarpaulin_canvas", FB.VIL), (1.5, 1.5, 1), rough=(0.6, 0.9), bump=(0.6, 0.006), coat=(0.0, 0.3))
jp = FB.pbr_paths("ACV_jute")
jute = FB.photo_mat("ACV_jute", jp, (0.5, 0.5, 1), rough=(0.7, 0.95), bump=(0.7, 0.004), coat=(0.0, 0.3)) if jp else FB.flat("ACV_jute", FB.srgb("#8a8478"), rough=0.9)
iron = FB.flat("ACV_pot_iron", FB.srgb("#26292a"), rough=0.45, metal=0.8, coat=(0.0, 0.3))
steel = FB.flat("ACV_axe_steel", FB.srgb("#7d8384"), rough=0.3, metal=1.0, coat=(0.0, 0.3))
stone = FB.flat("ACV_stone", FB.srgb("#55585a"), rough=0.8, coat=(0.0, 0.3))
ember = bpy.data.materials.new("ACV_ember"); ember.use_nodes = True
_N = ember.node_tree.nodes; _em = _N.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (1.0, 0.36, 0.08, 1); _em.inputs["Strength"].default_value = 18
ember.node_tree.links.new(_em.outputs[0], _N["Material Output"].inputs["Surface"])
tmp = bpy.data.materials.new("tmp")


def scan_mat(name, metres):
    pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres)
    bpy.data.objects.remove(pl); return m_


soil = scan_mat("Dry Fallen Leaves", (2.0, 2.0))
for m_ in (soil,): FB.desat(m_, 0.35, 0.28)
FB.desat(jute, 0.5, 0.45)

# ---------------------------------------------------------------- ground: a trodden clearing, the forest floor rising gently away
def Hf(X, Y):
    r = np.sqrt(X ** 2 + (Y - 1.0) ** 2)
    return np.clip((r - 7.0) / 30.0, 0, 1) ** 1.4 * 3.0 + (np.sin(X * 0.21) * np.cos(Y * 0.17)) * 0.08 * np.clip(r / 6.0, 0, 1)


ground, FIELD = C.terrain("ACV_ground", -80, 80, -60, 120, (120, 135), Hf, soil)
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])


# ---------------------------------------------------------------- a log: rough round section with bark, two pale cut ends
def log_obj(name, M, L, r, mats, n=12, jit=0.05, heart_end=False):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rings = []
    nseg = 6
    for i in range(nseg + 1):
        t = i / nseg; z = (t - 0.5) * L; bow = math.sin(t * math.pi) * r * R.uniform(-0.15, 0.15)
        rr_ = r * (1.0 + R.uniform(-0.04, 0.04) - 0.06 * t)
        rings.append([bm.verts.new((rr_ * (1 + R.uniform(-jit, jit)) * math.cos(2 * math.pi * k / n) + bow,
                                    rr_ * (1 + R.uniform(-jit, jit)) * math.sin(2 * math.pi * k / n), z)) for k in range(n)])
    for i in range(nseg):
        for k in range(n):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k])); f.material_index = 0
            for lp, uv in zip(f.loops, ((k / n * 2 * math.pi * r, i / nseg * L), ((k + 1) / n * 2 * math.pi * r, i / nseg * L),
                                        ((k + 1) / n * 2 * math.pi * r, (i + 1) / nseg * L), (k / n * 2 * math.pi * r, (i + 1) / nseg * L))):
                lp[uvl].uv = uv
    for rg in (rings[0][::-1], rings[-1]):
        f = bm.faces.new(rg); f.material_index = 1
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / (2 * r) + 0.5, lp.vert.co.y / (2 * r) + 0.5)
    ob = FB.new_obj(name, bm, mats, smooth=True); ob.matrix_world = M
    bv = ob.modifiers.new("bevel", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    return ob


# ---------------------------------------------------------------- the shed: 6.2 x 3.6 m, front 2.9 m, back 2.3 m
W, D, HF, HB = 6.2, 3.6, 2.9, 2.3
for i, (x, y, h) in enumerate([(-W / 2, -D / 2, HF), (W / 2, -D / 2, HF), (-W / 2, D / 2, HB), (W / 2, D / 2, HB), (0.0, D / 2, HB)]):   # no front-middle post: a thick front beam spans it
    M = Matrix.Translation((x, y, h / 2)) @ Euler((R.uniform(-0.03, 0.03), R.uniform(-0.03, 0.03), R.uniform(0, 3))).to_matrix().to_4x4()
    FB.bevel(FB.prism_obj(f"ACV_pole_{i}", M, h + 0.1, 0.075, [pole, pole], n=9, jit=0.07, cap_mi=0, rng=R), 0.01)
for i, (y, h) in enumerate(((-D / 2, HF), (D / 2, HB))):
    M = Matrix.Translation((0, y, h + 0.03)) @ Euler((0, math.radians(90), 0)).to_matrix().to_4x4()
    FB.bevel(FB.prism_obj(f"ACV_beam_{i}", M, W + 0.7, 0.10 if i == 0 else 0.07, [pole, pole], n=9, jit=0.05, cap_mi=0, rng=R), 0.01)
slope = math.atan2(HF - HB, D)
for i in range(7):                                              # rafters
    x = -W / 2 + W * i / 6
    M = Matrix.Translation((x, 0, (HF + HB) / 2 + 0.09)) @ Euler((math.pi / 2 - slope, 0, 0)).to_matrix().to_4x4()
    FB.prism_obj(f"ACV_rafter_{i}", M, D + 0.9, 0.04, [pole, pole], n=7, jit=0.05, cap_mi=0, rng=R)
# roof: thatch rows with ragged ends, a tarp laid over the middle and tied down
rows, depth, Wt = 9, 0.75, W + 1.0
for k in range(rows):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx = 52
    top = [bm.verts.new((-Wt / 2 + Wt * i / nx, 0.0, 0.0)) for i in range(nx + 1)]
    bot = [bm.verts.new((-Wt / 2 + Wt * i / nx + R.uniform(-0.02, 0.02), depth + (0.10 if i % 2 else 0.0) + R.uniform(0, 0.06), -0.02)) for i in range(nx + 1)]
    for i in range(nx):
        f = bm.faces.new((top[i], bot[i], bot[i + 1], top[i + 1]))
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.08)
    o = FB.new_obj(f"ACV_thatch_{k}", bm, [thatch], smooth=True)
    y0, y1 = -D / 2 - 0.45, D / 2 + 0.55 - depth; yb = y0 + (y1 - y0) * k / (rows - 1)
    o.location = (R.uniform(-0.03, 0.03), yb, HF + 0.16 - (yb + D / 2) * math.tan(slope) + 0.035 * (rows - 1 - k))
    o.rotation_euler = (-slope - math.radians(4), 0, R.uniform(-0.01, 0.01))
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")      # the tarp: a sagging sheet over the middle 70 %
nxs, nys = 40, 16
vv = [[bm.verts.new((-W * 0.36 + W * 0.72 * i / nxs, -D / 2 - 0.2 + (D + 0.5) * j / nys, 0.0)) for i in range(nxs + 1)] for j in range(nys + 1)]
for j in range(nys):
    for i in range(nxs):
        f = bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x * 0.5, lp.vert.co.y * 0.5)
for v in bm.verts:
    y = v.co.y; v.co.z = HF + 0.48 - (y + D / 2) * math.tan(slope) - 0.06 * math.sin(math.pi * (v.co.x + W * 0.36) / (W * 0.72) * 3) ** 2 + R.uniform(-0.01, 0.01)
    if abs(v.co.x) > W * 0.33: v.co.z -= 0.12 * (abs(v.co.x) - W * 0.33) / (W * 0.03)
tp = FB.new_obj("ACV_tarp", bm, [tarp], smooth=True); so = tp.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.01
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")      # ragged fringe along the front eave and the sides
y0f = -D / 2 - 0.45; zf = HF + 0.16 + 0.035 * (rows - 1) + 0.02
def strip(P, down, sidev, w, l):
    a_ = bm.verts.new(P - sidev * w / 2); b_ = bm.verts.new(P + sidev * w / 2); t_ = bm.verts.new(P + down * l)
    f = bm.faces.new((a_, b_, t_))
    for lp, uv_ in zip(f.loops, ((0, 0), (w, 0), (w / 2, l))): lp[uvl].uv = (uv_[0] + R.uniform(0, 1), uv_[1] + R.uniform(0, 1))
for i in range(520):
    x = -Wt / 2 + Wt * (i + R.uniform(0, 1)) / 520; a = math.radians(R.uniform(12, 32))
    strip(Vector((x, y0f + R.uniform(-0.03, 0.06), zf + R.uniform(-0.04, 0.01))), Vector((0, -math.sin(a), -math.cos(a))), Vector((1, 0, 0)),
          R.uniform(0.04, 0.1), R.uniform(0.10, 0.34) * (1.4 if R.random() < 0.12 else 1.0))
for sg in (-1, 1):
    for i in range(260):
        t_ = (i + R.uniform(0, 1)) / 260; y = y0f + t_ * (D + 1.0); z = zf - (y - y0f) * math.tan(slope) - 0.02; a = math.radians(R.uniform(12, 32))
        strip(Vector((sg * Wt / 2, y, z)), Vector((sg * math.sin(a), 0, -math.cos(a))), Vector((0, 1, 0)), R.uniform(0.04, 0.1), R.uniform(0.08, 0.28))
fr = FB.new_obj("ACV_thatch_fringe", bm, [thatch]); so = fr.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.006
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")      # woven palm mat under the rafters: the roof reads solid from below
q = [bm.verts.new(v) for v in ((-W / 2 - 0.3, -D / 2 - 0.3, HF + 0.11), (W / 2 + 0.3, -D / 2 - 0.3, HF + 0.11),
                               (W / 2 + 0.3, D / 2 + 0.3, HB + 0.11 - 0.0), (-W / 2 - 0.3, D / 2 + 0.3, HB + 0.11))]
f = bm.faces.new(q)
for lp in f.loops: lp[uvl].uv = (lp.vert.co.x * 0.8, lp.vert.co.y * 0.8)
FB.new_obj("ACV_thatch_mat", bm, [thatch])
log("shed")

# ---------------------------------------------------------------- the logs: two tall stacks, cut ends to the camera (length along Y)
logs = []
def stack(cx, cy, rows_, L0, r0, tag):
    z = 0.0; k = 0
    for li, cnt in enumerate(rows_):
        z = r0 + li * r0 * 1.78
        for j in range(cnt):
            r = r0 * R.uniform(0.85, 1.12); x = cx + (j - (cnt - 1) / 2) * r0 * 2.06 + R.uniform(-0.03, 0.03)
            L = L0 * R.uniform(0.88, 1.08); yoff = R.uniform(-0.18, 0.18)
            M = Matrix.Translation((x, cy + yoff, z + 0.01)) @ Euler((math.radians(90), 0, R.uniform(-0.05, 0.05))).to_matrix().to_4x4() @ \
                Euler((0, 0, R.uniform(0, 6.28))).to_matrix().to_4x4()
            logs.append(log_obj(f"ACV_sandal_log_{tag}{k:02d}", M, L, r, [bark_sandal if R.random() < 0.85 else side, end])); k += 1
stack(-1.55, 0.35, (7, 7, 7, 6, 6, 5, 5, 4), 2.3, 0.165, "A")          # left stack: ~1.9 m high
stack(1.65, 0.45, (6, 6, 6, 5, 5, 4, 3), 2.0, 0.16, "B")           # right stack
stack(2.75, 1.10, (2, 2, 1), 1.7, 0.15, "C")                    # a short stack at the back right
# in front: split and squared heartwood billets, the warm glossy subject
billets = []                                                    # a loose pile in front, laid by hand (the physics drop threw one 4 m)
PILE = [(-0.45, -1.85, 0, 0.35), (-0.15, -1.85, 0, -0.2), (0.17, -1.82, 0, 0.1), (0.47, -1.88, 0, -0.4),
        (-0.30, -1.86, 1, 1.2), (0.05, -1.84, 1, 1.45), (0.32, -1.87, 1, 1.0), (-0.10, -1.85, 2, 0.6), (0.95, -2.25, 0, 0.9)]
for i, (x, y, lay, yaw) in enumerate(PILE):
    L = R.uniform(0.85, 1.15); s_ = R.uniform(0.12, 0.15)
    M = Matrix.Translation((x, y, s_ * 0.72 + lay * s_ * 1.4)) @ Euler((0, 0, yaw)).to_matrix().to_4x4() @ \
        Euler((0, math.radians(90), R.uniform(-0.15, 0.15))).to_matrix().to_4x4()
    o = FB.prism_obj(f"ACV_sandal_billet_{i}", M, L, s_, [heart, end], n=4, jit=0.08, rng=R); FB.bevel(o, 0.01, 2, 30)
    billets.append(o)
log("logs", len(logs), "billets", len(billets))

# ---------------------------------------------------------------- props: sacks, stump and axe, cooking fire
for i, (x, y, s) in enumerate(((-3.0, -1.4, 1.05), (-2.55, -1.95, 0.95), (-3.25, -2.15, 1.0), (-2.75, -0.8, 0.9))):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.0, radius2=1.0, depth=2.0)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0], cuts=6, use_grid_fill=True)
    for v in bm.verts:
        t = (v.co.z + 1) / 2; bul = 1.0 + 0.16 * math.sin(math.pi * min(t, 0.85) / 0.85) - (0.62 * ((t - 0.8) / 0.2) if t > 0.8 else 0)
        n_ = 1.0 + R.uniform(-0.05, 0.05); v.co.x *= bul * n_; v.co.y *= bul * n_
        if t > 0.97: v.co.z += 0.25
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (math.atan2(lp.vert.co.y, lp.vert.co.x) * 0.45, lp.vert.co.z * 0.45)
    o = FB.new_obj(f"ACV_sack_{i}", bm, [jute], smooth=True)
    o.scale = (0.34 * s, 0.30 * s, 0.32 * s); o.location = (x, y, 0.32 * s); o.rotation_euler = (R.uniform(-0.06, 0.06), R.uniform(-0.06, 0.06), R.uniform(0, 6))
st = log_obj("ACV_stump", Matrix.Translation((2.2, -2.0, 0.27)), 0.55, 0.30, [pole, end], n=14, jit=0.06)
hd = C.box("ACV_axe_head", (2.22, -2.02, 0.62), (0.05, 0.20, 0.12), steel, rnd=0.01)
hd.rotation_euler = (0, math.radians(-20), math.radians(30))
C.cyl("ACV_axe_handle", Vector((2.22, -2.02, 0.6)), Vector((2.75, -1.75, 0.95)), 0.022, pole)
for i in range(3):                                              # three stones, an iron pot, embers under it
    a = i * 2.094; C.box(f"ACV_firestone_{i}", (3.35 + math.cos(a) * 0.2, -1.3 + math.sin(a) * 0.2, 0.08), (0.18, 0.14, 0.16), stone, rnd=0.05, rot_z=a)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.2)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.06], context="VERTS")
pot = FB.new_obj("ACV_pot", bm, [iron], smooth=True); pot.location = (3.35, -1.3, 0.34)
so = pot.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.01
for i in range(26):
    C.box(f"ACV_ember_{i}", (3.35 + R.uniform(-0.14, 0.14), -1.3 + R.uniform(-0.14, 0.14), 0.02), (R.uniform(0.03, 0.07),) * 3, ember if R.random() < 0.6 else stone, rnd=0.01, rot_z=R.uniform(0, 3))
fl = bpy.data.lights.new("ACV_lantern_fire", "POINT"); fl.energy = 14; fl.color = (1.0, 0.42, 0.12); fl.shadow_soft_size = 0.15
fo = bpy.data.objects.new("ACV_lantern_fire", fl); C.col().objects.link(fo); fo.location = (3.35, -1.3, 0.2)
# the lantern: hanging from the front beam over the billets, the shot's warm key
FB.lantern((0.15, -D / 2 + 0.15, HF - 0.75), hang=0.35)
bpy.data.lights["ACV_lantern_light"].energy = 70
fill = bpy.data.lights.new("ACV_lantern_fill", "AREA"); fill.size = 1.2; fill.energy = 25; fill.color = (1.0, 0.62, 0.28)
fo2 = bpy.data.objects.new("ACV_lantern_fill", fill); C.col().objects.link(fo2); fo2.location = (0.15, -1.0, 2.0)
fo2.rotation_euler = (Vector((0, 0.6, 0.8)) - fo2.location).to_track_quat("-Z", "Y").to_euler(); fo2.visible_camera = False
log("props")

# ---------------------------------------------------------------- forest: the farm kit's trees, dense behind, clear in front
TP = C.tree_protos()
pts = rng.uniform((-70, -50), (70, 110), (16000, 2)); TX, TY, TZ, TK, TS = [], [], [], [], []
for x, y in pts:
    if math.hypot(x, y - 1) < 12.0: continue
    if y < -2.0 and abs(x) < 14 + (-y) * 0.8: continue           # keep the camera's side open
    TX.append(x); TY.append(y); TZ.append(gz(x, y) - 0.3); TK.append(random.choice((0, 1, 2, 3, 3, 4, 5, 5))); TS.append(random.uniform(8.0, 15.0))
C.scatter("ACV_trees", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32), np.array(TS, np.float32),
          rng.uniform(0, 6.283, len(TX)).astype(np.float32), z=np.array(TZ, np.float32))
try: ms.scatter("Dry Grass", 420, area=(-14, -9, 14, 18), seed=3, lod=1)
except Exception as e: log("grass skipped", e)
for nm, xy, rz, s in (("Forest Rock", (-4.6, -3.4), 110, 0.9), ("Forest Boulder", (5.6, 2.5), 200, 1.0), ("Fallen Tree", (-6.0, 3.5), 40, 1.0)):
    try: ms.add_model(nm, location=(xy[0], xy[1], gz(*xy)), rot_z=math.radians(rz), scale=s)
    except Exception as e: log("model skipped", nm, e)
log("forest", len(TX))

# ---------------------------------------------------------------- light, colours, camera
C.light("dusk", key_energy=3.2, key_rot=(58, 0, -150), world_strength=3.0, haze=((0, 30, 8), (180, 180, 18), 0.006))
log("recolour", RC.recolour(subjects=["ACV_sandal"], warm=["ACV_lantern", "ACV_sandal_heart"], warm_emit=["ACV_lantern", "ACV_flame", "ACV_ember"],
                            subject_sat=0.5, subject_coat=0.3, keep=["ACV_key", "ACV_beam_haze"]))
CAM0, CAM1, LOOK = Vector((-2.6, -11.8, 4.6)), Vector((-3.0, -7.4, 2.0)), Vector((0.55, -0.4, 1.0))
cam = C.camera("camA", tuple(CAM0), tuple(LOOK), 35.0, focus=(0.0, -1.9, 0.3), fstop=1.8, push=0.0, frames=FRAMES)
cam.animation_data_clear()
for f_, P in ((1, CAM0), (FRAMES, CAM1)):                       # push in and crane down, always on the shed
    cam.location = P; cam.rotation_euler = (LOOK - P).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f_); cam.keyframe_insert("rotation_euler", frame=f_)
cam.data.dof.focus_object = bpy.data.objects["ACV_sandal_billet_0"]
# leaves close to the lens (ChatGPT neem sprigs), out of focus; the crane passes them, so they drift through the frame edges
FOL = FB.ACV + "/Assets/_Channel Assets/Library/03 Textures/Foliage cards (ChatGPT, ours)"
leaf_m = bpy.data.materials.new("ACV_leafcard"); leaf_m.use_nodes = True; lN, lL = leaf_m.node_tree.nodes, leaf_m.node_tree.links
lB = lN["Principled BSDF"]; lt = lN.new("ShaderNodeTexImage"); lt.image = bpy.data.images.load(os.path.join(FOL, "GPT_ASSET_neem_sprigs_3x3_v1.png"))
lmul = lN.new("ShaderNodeMix"); lmul.data_type = "RGBA"; lmul.blend_type = "MULTIPLY"; lmul.inputs[0].default_value = 1.0
lmul.inputs[7].default_value = (0.16, 0.22, 0.20, 1); lL.new(lt.outputs["Color"], lmul.inputs[6]); lL.new(lmul.outputs[2], lB.inputs["Base Color"]); lL.new(lt.outputs["Alpha"], lB.inputs["Alpha"]); lB.inputs["Roughness"].default_value = 0.6
leaf_m.surface_render_method = "DITHERED"
mid = CAM0.lerp(CAM1, 0.55); fwd_ = (LOOK - mid).normalized(); rt_ = fwd_.cross(Vector((0, 0, 1))).normalized(); up_ = rt_.cross(fwd_)
for i, (u, v, dist, size, cell) in enumerate(((-1.25, 0.85, 1.6, 0.55, 0), (-1.15, 1.05, 2.0, 0.6, 4), (1.25, 0.95, 1.8, 0.55, 2),
                                               (1.3, 0.35, 1.5, 0.45, 5), (-1.3, -0.2, 1.4, 0.4, 7))):
    c_ = mid + fwd_ * dist + rt_ * u * dist * 0.55 + up_ * v * dist * 0.32
    bmc = bmesh.new(); uvc = bmc.loops.layers.uv.new("UVMap"); cu, cv = cell % 3, 2 - cell // 3
    f = bmc.faces.new([bmc.verts.new(Vector(t) * size / 2) for t in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))])
    for lp, (a_, b_) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvc].uv = ((cu + a_) / 3, (cv + b_) / 3)
    ob = FB.new_obj(f"ACV_leafcard_{i}", bmc, [leaf_m])
    ob.matrix_world = Matrix.Translation(c_) @ (fwd_.to_track_quat("Z", "Y").to_matrix().to_4x4()) @ Matrix.Rotation(R.uniform(-0.6, 0.6), 4, "Z")
bpy.context.scene.frame_set(1)
C.finish(OUTB, STILL, SAMPLES, exposure=1.0, log=log)
