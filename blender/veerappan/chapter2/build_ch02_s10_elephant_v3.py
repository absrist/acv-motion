"""CH02_S10_elephant-trick: dusk, a wall of thin scrub forest, mist, a cattle bell left on the path (Mac, 2026-12-23).
Nothing moves. Then ONE tree shakes (frames 170 to 260) and leaves fall. Camera locked, then a very small push. 16 s.
v2 (user, 23 Dec: "You can add some mist or fog for some of the forest scenes to give it a mood"): low mist between the trunks and at
the path's far end, thickest behind the tree that shakes, so it stands dark against it. Dusk light, bell and move as in v1.
No people, no elephant: the elephant is a man shaking branches, and we never see him. The one light: the last light behind the trees."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch02_mac_common as K
from ch02_mac_common import *
import ch02_common as PCK                                        # the PC's pieces: mist_cards
OUTB, STILL, SMP, FR = K.args()
log = lambda *a: print("[elephant]", *a, flush=True)
rng = random.Random(5082000); nr = np.random.default_rng(5082000); C.reset(); ACT0, ACT1 = 170, 260

# ---------------------------------------------------------------- ground: a worn cattle path through leaf litter
tmp = bpy.data.materials.new("tmp")
def scan(name, metres):
    pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres); bpy.data.objects.remove(pl); return m_
litter = scan("Dry Fallen Leaves", (1.6, 1.6)); FB.desat(litter, 0.3, 0.55); mud = scan("Dry Mud Ground", (1.3, 1.3)); FB.desat(mud, 0.3, 1.05)
cx = lambda y: 0.15 + 0.55 * np.sin(y * 0.22 + 0.3) + 0.018 * np.clip(y, 0, 40) ** 1.35
def bumps(X, Y): return 0.030 * np.sin(X * 1.9 + 0.6 * np.sin(Y)) * np.cos(Y * 1.4) + 0.016 * np.sin(X * 5.1 + Y * 3.7) + 0.010 * np.sin(X * 9 - Y * 7.3)
HOOF = [(rng.uniform(-0.55, 0.55), rng.uniform(-1.5, 9.5), rng.gauss(0, 0.35)) for _ in range(330)]
def hoof(X, Y):                                                   # cattle went through here: cloven prints, half worn away
    Z = np.zeros_like(X)
    for u, y, a in HOOF:
        x = float(cx(y)) + u; m = (np.abs(X - x) < 0.12) & (np.abs(Y - y) < 0.12)
        if not m.any(): continue
        dx, dy = X[m] - x, Y[m] - y; p = dx * math.cos(a) + dy * math.sin(a); q = -dx * math.sin(a) + dy * math.cos(a)
        Z[m] = np.maximum(Z[m], 0.016 * np.exp(-((np.abs(p) - 0.026) / 0.020) ** 2 - (q / 0.045) ** 2)) - 0.004 * np.exp(-((np.hypot(p, q) - 0.085) / 0.02) ** 2)
    return Z
def Hp(X, Y): return bumps(X, Y) * 0.7 - hoof(X, Y) + 0.02 * np.cos((X - cx(Y)) * 9) * np.exp(-((X - cx(Y)) / 0.8) ** 2)
def Hl(X, Y):
    d = np.abs(X - cx(Y)); wob = 0.07 * np.sin(Y * 1.3) + 0.05 * np.sin(Y * 4.9 + 1 + np.sin(X * 3)) + 0.06 * np.sin(X * 11 + Y * 7) + 0.04 * np.sin(X * 23 - Y * 17)
    return bumps(X, Y) + 0.10 * np.clip((d - 0.66 - wob) / 0.55, -0.7, 1) + 0.10 * np.clip((d - 1.5) / 3, 0, 1)
gp, Fp = C.terrain("ACV_path", -1.6, 4.2, -2.2, 14, (380, 1060), Hp, mud); gl, Fl = C.terrain("ACV_litter", -45, 45, -4, 70, (560, 460), Hl, litter)
gz = lambda x, y: float(max(C.ground_z(Fl, np.array([x]), np.array([y]))[0], C.ground_z(Fp, np.array([x]), np.array([y]))[0] if -1.6 < x < 4.2 and -2.2 < y < 14 else -9))
log("ground")

# ---------------------------------------------------------------- the cattle bell: old brass, on its side, with its rope collar
brass = grain(solid("ACV_bell_brass", "#b9aa84", 0.34, metal=0.9), 160, 0.35, 0.0008, 0.12); wood = solid("ACV_clapper", "#6c675c", 0.7)
rope = FB.photo_mat("ACV_bell_rope", FB.pbr_paths("ACV_jute"), (0.05, 0.05, 1), rough=(0.7, 0.95), bump=(0.8, 0.002), coat=(0, .3), gain=0.9)
bell = K.lathe("ACV_bell", [(0.0, 0.118), (0.020, 0.117), (0.034, 0.108), (0.041, 0.090), (0.045, 0.060), (0.050, 0.030), (0.058, 0.010), (0.066, 0.0), (0.063, -0.002), (0.054, 0.010), (0.046, 0.030), (0.041, 0.060), (0.037, 0.088), (0.028, 0.104), (0.0, 0.110)], brass, 48)
rib = [K.tube("ACV_bell_rib", [(math.cos(a) * r_, math.sin(a) * r_, z_) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], 0.0016, brass, 2, True) for r_, z_ in ((0.0462, 0.052), (0.0480, 0.043), (0.0425, 0.086))]
loop = K.tube("ACV_bell_loop", [(0.017 * math.cos(a), 0, 0.120 + 0.017 * math.sin(a)) for a in np.linspace(-0.3, math.pi + 0.3, 15)], 0.0042, brass, 3)
clap = C.cyl("ACV_clapper", (0.012, 0, 0.085), (0.036, 0, -0.012), 0.0045, wood, 10); knob = C.cyl("ACV_clapper_knob", (0.032, 0, 0.004), (0.040, 0, -0.022), 0.0095, wood, 12)
BX, BY = -0.24, 0.42; bz = gz(BX, BY)
bg = K.group("ACV_bellset", [bell, loop, clap, knob] + rib, (BX, BY, bz + 0.0560), (97, 0, 128))
top = Matrix.Translation(bg.location) @ bg.rotation_euler.to_matrix().to_4x4() @ Vector((0, 0, 0.137))
hide = grain(solid("ACV_strap_leather", "#5a534a", 0.55), 140, 0.4, 0.0009)      # v3 (PC, 23 Dec): an old leather strap, open, one long end and one short; the closed rope read as a noose
def strap(n, ctrl, w=0.0125, th=0.0022, lift=0.0):
    c = np.array(ctrl, float); q = np.linspace(0, len(c) - 1, 46); xy = np.stack([np.interp(q, range(len(c)), c[:, k]) for k in (0, 1)], 1)
    for _ in range(10): xy[1:-1] = (xy[:-2] + 2 * xy[1:-1] + xy[2:]) / 4
    V, F_ = [], []
    for i, (x, y) in enumerate(xy):
        t = xy[min(i + 1, 45)] - xy[max(i - 1, 0)]; t = t / np.hypot(*t); s_ = np.array([-t[1], t[0]]) * w; u = i / 45; g = max(gz(x, y), gz(*(xy[i] + s_)), gz(*(xy[i] - s_))) + 0.003 + lift * math.sin(u * math.pi) ** 2; up = max(0.0, 1 - u / 0.16) ** 1.5; z = g + (top.z - g) * up; tw = 0.004 * math.sin(u * 9 + 1)
        for sg, dz in ((1, th + tw), (-1, th - tw), (-1, -tw - th), (1, tw - th)): V.append((x + sg * s_[0], y + sg * s_[1], z + dz))
    for i in range(45): F_ += [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for k in range(4)]
    o = K.mesh("ACV_bell_strap_" + n, V, F_ + [(3, 2, 1, 0), (180, 181, 182, 183)], hide); return xy, o
strap("long", [(top.x, top.y), (top.x + .08, top.y - .015), (top.x + .17, top.y + .035), (top.x + .27, top.y + .030), (top.x + .36, top.y - .030), (top.x + .47, top.y - .035)], lift=.006)
xs, _ = strap("short", [(top.x, top.y), (top.x + .05, top.y - .045), (top.x + .075, top.y - .10), (top.x + .13, top.y - .15)])
bx_, by_ = xs[-1]; K.group("ACV_bell_buckle", [K.tube("ACV_buckle", [(-.017, -.013, 0), (.017, -.013, 0), (.017, .013, 0), (-.017, .013, 0)], .0022, brass, 2, True)], (bx_ + .010, by_ - .010, gz(bx_, by_) + .007), (4, 6, -45))
log("bell")

# ---------------------------------------------------------------- the forest: thin, many-stemmed, low; layers going back into the mist
TP = C.tree_protos(); protos = sorted(TP.objects, key=lambda o: o.name)
HX, HY, HS = 1.75, 8.6, 2.75                                     # the tree that shakes
bark = FB.photo_mat("ACV_stem", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (0.6, 0.6, 1.2), coords="BOX", rough=(0.6, 0.9), bump=(0.7, 0.006), coat=(0, .3))
X, Y, Kd, S = [], [], [], []
def add(x, y, k, s): X.append(x); Y.append(y); Kd.append(k); S.append(s)
def free(x, y, r): return math.hypot(x - HX, y - HY) > r and not (abs(x - float(cx(y))) < 0.95 and y < 11.5)
for lo, hi, n_, s0, s1 in ((7.4, 10.0, 24, 1.7, 2.9), (10.0, 15.0, 26, 2.2, 3.8), (15.0, 26.0, 44, 2.6, 4.4), (26.0, 44.0, 70, 3.2, 5.2)):
    for _ in range(n_):
        y = rng.uniform(lo, hi); x = rng.uniform(-1, 1) * (y * 0.62 + 5.5); k = rng.choice((0, 1, 2, 3, 3, 4, 5))
        if free(x, y, 1.75 if y < 11 else 1.0): add(x, y, k, rng.uniform(s0, s1) * (0.8 if k == 5 else 1))
for _ in range(110):                                              # low scrub at the foot of the wall and along the path
    y = rng.uniform(3.2, 12); x = rng.uniform(-1, 1) * (y * 0.6 + 3)
    if free(x, y, 0.7) and abs(x - float(cx(y))) > (1.5 if y < 6 else 1.0): add(x, y, 5, rng.uniform(0.35, 1.25) * (0.6 if y < 5 else 1))
C.scatter("ACV_forest", TP, np.array(X), np.array(Y), np.array(Kd), np.array(S), nr.uniform(0, 6.28, len(X)), np.array([gz(a, b) for a, b in zip(X, Y)]) - 0.05)
for i in range(230):                                              # thin bare stems, leaning, forked: scrub jungle
    y = rng.uniform(6.8, 30); x = rng.uniform(-1, 1) * (y * 0.62 + 3)
    if not free(x, y, 0.6): continue
    h = rng.uniform(1.5, 2.5) * (1 + max(0, y - 8) * 0.035); lx, ly = rng.gauss(0, 0.6), rng.gauss(0, 0.4); z0 = gz(x, y) - 0.05; r0 = rng.uniform(0.012, 0.035); ph = rng.uniform(0, 6)
    P = [(x + lx * t ** 1.4 + 0.05 * math.sin(5 * t + ph), y + ly * t ** 1.3 + 0.04 * math.cos(4 * t + ph), z0 + h * t) for t in np.linspace(0, 1, 9)]
    o = K.tube("ACV_stem", P, r0, bark, 1)
    for j, p in enumerate(o.data.splines[0].points): p.radius = 1.0 - 0.75 * j / 8
    if rng.random() < 0.6:
        q = P[4]; o2 = K.tube("ACV_stem", [(q[0] + s_ * t * 0.9, q[1] + 0.1 * t, q[2] + 1.5 * t) for s_ in (rng.choice((-1, 1)),) for t in np.linspace(0, 1, 5)], r0 * 0.5, bark, 1)
try:
    ms.scatter("Dry Grass", 230, area=(-6.5, 2.2, -0.75, 9), seed=4, lod=1, scale=(0.5, 1.2)); ms.scatter("Dry Grass", 230, area=(1.7, 2.2, 7, 9), seed=6, lod=1, scale=(0.5, 1.2)); ms.scatter("Dry Grass", 26, area=(-2.0, 0.6, -0.95, 2.4), seed=9, lod=1, scale=(0.35, 0.7))
    ms.scatter("Dry Grass", 24, area=(1.15, 0.4, 2.4, 2.4), seed=12, lod=1, scale=(0.35, 0.7)); ms.add_model("Forest Rock", (-2.7, 4.6), rot_z=70, scale=0.45)
except Exception as e: log("grass", e)
log("forest", len(X))

# ---------------------------------------------------------------- the one tree that shakes: bent from its foot, leaves fluttering
src = protos[1]; hero = src.copy(); hero.data = src.data.copy(); hero.name = "ACV_hero_tree"; C.col().objects.link(hero)
hero.location = (HX, HY, gz(HX, HY) - 0.04); hero.scale = (HS,) * 3; hero.rotation_euler = (0, 0, 2.1); hero.modifiers.clear()
n = len(hero.data.vertices); co = np.empty(n * 3); hero.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); h = np.clip(co[:, 2] / co[:, 2].max(), 0, 1); rxy = np.hypot(co[:, 0], co[:, 1])
hero.shape_key_add(name="Basis"); keys = {}
def skey(nm, d):
    k = hero.shape_key_add(name=nm); k.slider_min, k.slider_max = -3, 3; k.data.foreach_set("co", (co + d).astype(np.float32).ravel()); keys[nm] = k
skey("sway_x", np.stack([0.085 * h ** 1.5, 0 * h, -0.010 * h ** 2], -1)); skey("sway_y", np.stack([0 * h, 0.085 * h ** 1.5, -0.010 * h ** 2], -1))
for j in range(3):                                                # twigs whip about at their own time
    f = 7.0; p = nr.uniform(0, 6.28, 9); a = np.clip(rxy / 0.55, 0, 1) ** 1.3 * np.clip((h - 0.15) / 0.3, 0, 1)
    skey(f"flut_{j}", np.stack([0.040 * a * np.sin(f * co[:, (q + 1) % 3] + p[q]) * np.cos(f * 0.8 * co[:, (q + 2) % 3] + p[q + 3]) for q in range(3)], -1))
def env(f):
    if f < ACT0: return 0.0
    a = min(1, (f - ACT0) / 5); b1 = 1.0 if f < 208 else math.exp(-(f - 208) / 7); b2 = 0 if f < 220 else (min(1, (f - 220) / 4) * 1.15 if f < ACT1 else 1.15 * math.exp(-(f - ACT1) / 13))
    return a * max(b1, b2)
for f in range(ACT0 - 2, FRAMES + 1):
    e, t = env(f), (f - ACT0) / 24
    vals = dict(sway_x=e * (math.sin(2 * math.pi * 3.0 * t) + 0.35 * math.sin(2 * math.pi * 4.7 * t + 1)), sway_y=0.55 * e * math.sin(2 * math.pi * 2.6 * t + 0.8),
                **{f"flut_{j}": 1.25 * e ** 0.7 * math.sin(2 * math.pi * (4.1 + 0.9 * j) * t + 2 * j) for j in range(3)})
    for nm, v in vals.items(): keys[nm].value = v; keys[nm].keyframe_insert("value", frame=f)

# leaves come down: loose from the crown while it shakes, flutter, lie still on the ground
leafm = [grain(solid(f"ACV_falling_leaf_{i}", c, 0.6), 80, 0.3, 0.001) for i, c in enumerate(("#a8aaa5", "#858984", "#c4c5be"))]
def lkey(o, f, p, r): o.location = p; o.rotation_euler = r; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
for i in range(95):
    L_, W_ = rng.uniform(0.055, 0.095), rng.uniform(0.022, 0.034)
    v = [(-L_ / 2, 0, 0), (-L_ / 5, W_ / 2, 0.006), (L_ / 5, W_ / 2.2, 0.006), (L_ / 2, 0, 0.004), (L_ / 5, -W_ / 2.2, 0.006), (-L_ / 5, -W_ / 2, 0.006), (0, 0, -0.002)]
    o = K.mesh("ACV_falling_leaf", v, [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], rng.choice(leafm))
    a, r_ = rng.uniform(0, 6.28), 1.45 * math.sqrt(rng.random()); x, y = HX + math.cos(a) * r_, HY + math.sin(a) * r_ - 0.25; z = rng.uniform(1.5, 3.3)
    f0 = int(rng.triangular(ACT0 + 4, ACT1 + 18, ACT0 + 45)); vz = rng.uniform(0.85, 1.35); w = rng.uniform(0.7, 1.5); am = rng.uniform(0.08, 0.24); ph = rng.uniform(0, 6.28); dx, dy = rng.gauss(0, 0.13), rng.gauss(-0.08, 0.13); spin = rng.choice((-1, 1)) * rng.uniform(1.5, 4.5)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=f0)
    f = f0
    while f <= FRAMES + 4:
        t = (f - f0) / 24; g = min(1, t / 0.35); px = x + dx * t + am * g * math.sin(6.28 * w * t + ph); py = y + dy * t + 0.6 * am * g * math.cos(6.28 * w * t + ph); pz = z - vz * (t - 0.17 * g); gg = gz(px, py) + 0.012
        if pz <= gg: lkey(o, f, (px, py, gg), (rng.gauss(0, 0.15), rng.gauss(0, 0.15), ph + spin * t)); break
        lkey(o, f, (px, py, pz), (0.9 * math.sin(6.28 * w * t + ph), 0.8 * math.cos(6.28 * w * t + ph), ph + spin * t)); f += 3
log("shaking tree, leaves")

# ---------------------------------------------------------------- the last light: low behind the trees, through the mist
gm = bpy.data.materials.new("ACV_dusk_glow"); gm.use_nodes = True; N, L = gm.node_tree.nodes, gm.node_tree.links; N.remove(N["Principled BSDF"])
tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); cr = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -9; mr.inputs["From Max"].default_value = 26; L.new(sp.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs[0], cr.inputs[0]); el = cr.color_ramp.elements
el[0].color = (0.62, 0.40, 0.21, 1); el[0].position = 0.02; el[1].color = (0.045, 0.085, 0.080, 1); el[1].position = 0.34; e2 = el.new(0.13); e2.color = (0.27, 0.25, 0.18, 1)
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; L.new(cr.outputs[0], em.inputs["Color"]); L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
C.box("ACV_dusk_glow", (4, 47, 9), (150, 0.1, 40), gm, 0); bpy.data.objects["ACV_dusk_glow"].visible_shadow = False   # the low sun must pass it
K.lamp("ACV_last_light", "SUN", (7, 46, 17), 0.28, (1.0, 0.60, 0.28), (-2.5, 3, 0), angle=math.radians(4))
C.light("dusk", key_energy=0.75, key_rot=(38, 0, -35), world_strength=0.75)
K.haze((0, 25.2, 4.4), (110, 43, 9.6), 0.062, 0.6)
PCK.mist_cards((0.05, -1.75, 0.4), (-1.78, 8.6, 0.4), ((12.6, .20, .60, 3.4), (15.5, .24, .70, 4.2), (20.0, .30, .80, 5.2), (28.0, .38, .90, 7.0)), colour=(.70, .70, .62))
log("recolour", RC.recolour(subjects=["ACV_bell_brass"], warm=[], keep=["ACV_dusk_glow", "ACV_last_light", "ACV_key", "ACV_beam_haze", "ACV_mist"], subject_sat=0.35))
RC.green_leaves(.5)      # user, 23 Dec: half green in the trees, "lets use the same tone"

# ---------------------------------------------------------------- camera: locked; when the tree shakes, a very small push
A, B_ = Vector((0.05, -1.75, 0.40)), Vector((0.10, -1.56, 0.41)); LK = Vector((0.55, 8.6, 1.02))
C.camera_move("camA", A, B_, LK, LK + Vector((0.08, 0, 0)), 34, focus=(HX, HY, 1.8), fstop=4.0, frames=FRAMES); sc = bpy.context.scene; bpy.data.cameras["camA"].clip_start = 0.03
for nm in ("camA", "camA_target"):                                # nothing moves until the tree does
    o = bpy.data.objects[nm]; sc.frame_set(1); p = {"camA": A, "camA_target": LK}[nm]; o.location = p; o.keyframe_insert("location", frame=ACT0 + 14)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.frame_set(1)
K.finish(OUTB, STILL, SMP, FR, 1.0, log)
