"""A real walk for the men in a long dhoti or lungi (PC, 25 Dec 2026). User: "I saw Rajkumar's walk a bit weird without actual left and right limbs moving... Keep the motion realistic please."
2 legs walk like a man's legs (heel, flat foot, toe, swing; hips turn and tip, the weight goes from foot to foot) and REAL CLOTH (Blender's cloth simulation) hangs over them. Above the shirt's hem it stays the detailed model.
    blender -b --factory-startup -y --python dhoti_sim.py -- <kind> <out.npz>          e.g. elder-white-dhoti
    env STRIDE=.64 (2 steps, as a share of his height) WIDE=.022 (more cloth at the hem) CYC=50 TS=.5 (finer time): the quicker walk, about 1 m/s, saved as <kind>_walk-fast_v1.npz (28 Dec 2026)
The result (1 cycle = 2 steps, 24 poses) is used by dhoti3d.py. Lengths are shares of the man's height; x = right, y = forward, z = up."""
import sys, os, bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP, walk3d as W, gait_human as GH
kind, OUT, *MORE = sys.argv[sys.argv.index("--") + 1:]; HH = 1.68; N = 24; pi = math.pi
SET = {"elder-white-dhoti": dict(hem=.092, foot="L", colour=(.66, .635, .60), stride=.48), "man-dhoti": dict(hem=.085, foot="R", colour=(.50, .485, .44), stride=.50), "man-lungi": dict(hem=.085, foot="R", colour=(.30, .30, .30), stride=.50)}[kind]
D = float(os.environ.get("STRIDE", SET["stride"])); WIDE = float(os.environ.get("WIDE", "0")); TS = float(os.environ.get("TS", "1")); LEG = dict(ankle=(0, 0, .046), ball=(0, .073, .012), heel=(0, -.032, .010), pitch=0); L1, L2, LANE, HIPX = .245, .236, .043, .052
ease = W.ease


HU = GH.human(D, L1, L2, LEG, 240); HZ = float(np.mean([h["hz"] for h in HU]))      # the human walk: straight standing legs, hips that ride over them


def gait(p):
    """p = 0: the left heel lands. Pelvis, chest and both legs at this moment"""
    s, c = math.sin(2 * pi * (p - .06)), math.cos(2 * pi * p); x = (p % 1) * 240; i, u = int(x) % 240, x - int(x); mix = lambda f: f(HU[i]) * (1 - u) + f(HU[(i + 1) % 240]) * u; g = dict(sway=-.0135 * s, bob=mix(lambda h: h["hz"]) - HZ, surge=mix(lambda h: h["hy"]), yaw=math.radians(-5.0) * c, tip=math.radians(2.6) * s, chest=math.radians(3.6) * math.cos(2 * pi * (p - .04)), lean=math.radians(-1.6) * s, nod=math.radians(.9) * math.cos(4 * pi * (p - .10)))
    for k in "LR": v = mix(lambda h: np.array(h[k])); g[k] = (v[:2], float(v[2]))
    return g


def hips(g, hz):
    out = {}
    for k, sd in (("L", -1), ("R", 1)): x = sd * HIPX; out[k] = np.array([x * math.cos(g["yaw"]) + g["sway"], x * math.sin(g["yaw"]) + g["surge"], hz + g["bob"] - x * math.sin(g["tip"])])
    return out


print("SIM hip height %.3f" % HZ)


def legs(p, amount=1.0):
    """hip, knee, ankle, pitch of both feet; amount 0 = standing still"""
    g = gait(p % 1); g = {k: (v if isinstance(v, tuple) else v * amount) for k, v in g.items()}; h = hips(g, HZ); out = {}
    for k, sd in (("L", -1), ("R", 1)):
        (ay, az), P = g[k]; a = np.array([sd * LANE, ay * amount, az * amount + .046 * (1 - amount)]); P *= amount; d = a - h[k]; n = min(np.linalg.norm(d), .9995 * (L1 + L2)); u = d / np.linalg.norm(d); f = np.array([sd * .06, 1, 0]); f = f - u * (f @ u); f /= np.linalg.norm(f); co = (L1**2 + n**2 - L2**2) / (2 * L1 * n); out[k] = (h[k], h[k] + L1 * (u * co + f * math.sqrt(max(0, 1 - co * co))), h[k] + u * n, P)
    return out, g


bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
# ---------------------------------------------------------------- the 2 legs the cloth lies on: solid parts that follow the bones
def lathe(name, prof, seg=20):
    """prof = (z, radius) from the top down, along -Z from the origin"""
    V, F = [], []
    for z, r in prof: V += [(r * math.cos(2 * pi * i / seg) * HH, r * math.sin(2 * pi * i / seg) * HH, z * HH) for i in range(seg)]
    for j in range(len(prof) - 1): F += [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for i in range(seg)]
    F += [tuple(range(seg)), tuple(range((len(prof) - 1) * seg, len(prof) * seg))[::-1]]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.rotation_mode = "QUATERNION"; m = o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .006; o.collision.thickness_inner = .03; o.collision.cloth_friction = 2; o.collision.damping = .6; return o
TH = [(.012, .030), (0, .046), (-.05, .0485), (-.12, .0425), (-.19, .0345), (-.245, .031), (-.262, .022)]; SH = [(.016, .022), (0, .031), (-.05, .0315), (-.085, .0325), (-.13, .027), (-.19, .0205), (-.236, .0205), (-.25, .016)]
parts = {k: (lathe(k + "_thigh", TH), lathe(k + "_shin", SH)) for k in "LR"}; bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16); pel = bpy.context.object; pel.name = "pelvis"; pel.scale = (.098 * HH, .072 * HH, .075 * HH); pel.modifiers.new("c", "COLLISION"); pel.collision.thickness_outer = .006; pel.collision.cloth_friction = 2; pel.rotation_mode = "XYZ"
def aim(o, a, b, f):
    d = Vector(b) - Vector(a); q = d.to_track_quat("-Z", "Y"); o.location = Vector(a) * HH; o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
CYC = int(os.environ.get("CYC", "36")); WARM, CYCLES = int(30 / TS), 4; END = WARM + CYC * CYCLES + 1
for f in range(1, END + 1):
    am = float(ease(4, WARM, f)); L, g = legs((f - 1 - WARM) / CYC, am)
    for k in "LR": aim(parts[k][0], L[k][0], L[k][1], f); aim(parts[k][1], L[k][1], L[k][2], f)
    pel.location = (g["sway"] * HH, (g["surge"] - .004) * HH, (HZ + .012 + g["bob"]) * HH); pel.rotation_euler = (0, g["tip"], g["yaw"]); pel.keyframe_insert("location", frame=f); pel.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- the cloth: a wrapped sheet, gathered at the waist, wider at the hem
RINGS, SEG = 74, 150; top, hem = HZ + .035, SET["hem"]; V, F = [], []
for j in range(RINGS):
    t = j / (RINGS - 1); z = top + (hem - top) * t; rx, ry = .106 + (.012 + WIDE * .36) * t ** .7, .080 + (.034 + WIDE) * t ** .8
    for i in range(SEG):
        th = 2 * pi * i / SEG; front = .5 + .5 * math.cos(th - pi / 2); pl = (.0030 + .0055 * front ** 3 + .0035 * t) * math.cos(13 * th + 1.3 * math.sin(3 * th)) + .0022 * math.sin(29 * th + 2.0 * t); r = 1 + pl / .09; V.append((rx * math.cos(th) * r * HH, (ry * math.sin(th) * r + .004) * HH, z * HH))
for j in range(RINGS - 1): F += [(j * SEG + i, j * SEG + (i + 1) % SEG, (j + 1) * SEG + (i + 1) % SEG, (j + 1) * SEG + i) for i in range(SEG)]
me = bpy.data.meshes.new("dhoti"); me.from_pydata(V, [], F); me.update(); cl = bpy.data.objects.new("dhoti", me); sc.collection.objects.link(cl); vg = cl.vertex_groups.new(name="pin"); vg.add(list(range(SEG * 3)), 1, "REPLACE"); hk = cl.modifiers.new("waist", "HOOK"); hk.object = pel; hk.vertex_group = "pin"; hk.matrix_inverse = (Matrix.Translation((0, -.004 * HH, (HZ + .012) * HH))).inverted()
m = cl.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 9; s.time_scale = TS; s.mass = float(os.environ.get("MASS", ".24")); s.air_damping = float(os.environ.get("AIR", "1.2")); s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = float(os.environ.get("BEND", ".35")); s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .6; s.vertex_group_mass = "pin"; s.pin_stiffness = 1; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .006; m.collision_settings.use_self_collision = "self" in MORE; m.collision_settings.self_distance_min = .007; m.point_cache.frame_start, m.point_cache.frame_end = 1, END; sc.frame_start, sc.frame_end = 1, END
bpy.context.view_layer.update(); keep = {}
for f in range(1, END + 1):
    sc.frame_set(f)
    if f >= END - 2 * CYC: ev = cl.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(len(V) * 3, np.float32); ev.data.vertices.foreach_get("co", q); keep[f] = q.reshape(-1, 3) / HH
# the last round, closed: its first part is mixed with the round before, so the end meets the beginning
f0 = END - CYC; R = []
for i in range(N):
    x = i / N * CYC; a = int(x); u = x - a; now = keep[f0 + a] * (1 - u) + keep[min(f0 + a + 1, END)] * u; old = keep[f0 - CYC + a] * (1 - u) + keep[f0 - CYC + a + 1] * u; w = i / N; R.append(now * (1 - w) + old * w)
C = np.array(R).reshape(N, RINGS, SEG, 3)
for _ in range(3):      # tiny pinches between the legs are ironed out
    a = (np.roll(C, 1, 2) + np.roll(C, -1, 2)) / 2; b = a.copy(); b[:, 1:-1] = (C[:, :-2] + C[:, 2:]) / 2; C = .5 * C + .25 * a + .25 * b
C = C.reshape(N, -1, 3); print("SIM cloth: x %.3f to %.3f, y %.3f to %.3f, lowest %.3f; largest step between poses %.3f; round to round %.4f" % (C[..., 0].min(), C[..., 0].max(), C[..., 1].min(), C[..., 1].max(), C[..., 2].min(), np.abs(np.diff(C, axis=0)).max(), np.abs(keep[END] - keep[END - CYC]).mean()))
np.savez_compressed(OUT, cloth=C.astype(np.float32), rings=RINGS, seg=SEG, hz=HZ, stride=D, colour=SET["colour"], foot=SET["foot"], sh=np.array(SH), l1=L1, l2=L2, joints=np.array([[[legs(i / N)[0][k][j] for j in range(3)] for k in "LR"] for i in range(N)]), pitch=np.array([[legs(i / N)[0][k][3] for k in "LR"] for i in range(N)]), body=np.array([[legs(i / N)[1][n] for n in ("sway", "bob", "yaw", "tip", "chest", "lean", "nod", "surge")] for i in range(N)])); print("SIM DONE")
