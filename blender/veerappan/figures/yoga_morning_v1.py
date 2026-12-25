"""CH04, the yoga at first light (PC, 25 Dec 2026). User: "Rajkumar doing yoga in the morning mist - done, maybe a shot from the back with some subtle yoga movements". Script: "Then yoga, for nearly an hour. He's 71."
He sits on a flat stone at the edge of still water, from behind; his arms rise and sink slowly, his back breathes. Gold, soft. Mist between half-green trees.
    blender -b --factory-startup -y --python yoga_morning_v1.py -- <out.blend | out.png> [w h samples frame]        VEER_GPU=1 for the graphics chip"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "chapter2"), HERE]
import ch02_mac_common as K
from ch02_mac_common import *
import ch02_common as P, people3d as PP
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RW, RH, SMP, FR = (int(v) for v in (A[1:5] if len(A) > 4 else (1920, 1080, 96, 200))); FRAMES = 384; t0 = time.time()
C.reset(); M = P.materials(); sc = bpy.context.scene
rs = np.random.RandomState(11); PH = rs.uniform(0, 6.28, (12, 2)); FQ = rs.uniform(.35, 2.4, (12, 2)) * rs.choice([-1, 1], (12, 2)); SX, SY = 0.0, 7.4      # the stone
def H(X, Y):
    z = sum(.055 / (1 + abs(a) + abs(b)) * np.sin(X * a + p) * np.cos(Y * b + q) for (a, b), (p, q) in zip(FQ, PH)); pool = np.exp(-(((X - .5) / 5.6) ** 2 + ((Y - 11.6) / 2.6) ** 2) ** 2)
    return z - .55 * pool + .5 * np.clip((Y - 16) / 24, 0, 1)
g, FIELD = C.terrain("ACV_floor", -46, 46, -6, 74, (560, 520), H, M["leaves"]); gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])
wt = P.water(); C.plane("ACV_pool", -9, 10, 7.8, 15.5, -.20, wt)      # still water, it only trembles
# the flat stone: a wide slab with broken edges, dark and damp, low-poly with a real stone's skin
stone = FB.photo_mat("ACV_flat_stone", FB.pbr_paths("ACV_mud_lane_wet", FB.VIL), (1.3, 1.3, 1), coords="BOX", rough=(.40, .80), bump=(.8, .012), coat=(.10, .35), gain=1.7); FB.desat(stone, .10, 1.0)
def slab(name, c, rx, ry, h, seed, n=15):
    r_ = random.Random(seed); ring = [(1 + r_.uniform(-.13, .13)) for _ in range(n)]; V, Fc = [], []
    for lvl, (k, z) in enumerate(((1.06, -.25), (1.03, h * .35), (1.0, h * .86), (.94, h), (.55, h * 1.02))):
        for i in range(n): a = 2 * math.pi * i / n; V.append((c[0] + rx * k * ring[i] * math.cos(a), c[1] + ry * k * ring[i] * math.sin(a), c[2] + z + r_.uniform(-.012, .012) * (lvl < 4)))
    V.append((c[0], c[1], c[2] + h * 1.02)); m_ = len(V) - 1
    for l in range(4): Fc += [(l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)]
    Fc += [(4 * n + i, 4 * n + (i + 1) % n, m_) for i in range(n)]; return K.mesh(name, V, Fc, stone, smooth=False, bevel=.018, seg=2)
z0 = gz(SX, SY); TOP = z0 + .34 * 1.02; slab("ACV_stone_seat", (SX, SY, z0), 1.02, .74, .34, 4)
for i, (x, y, r, h) in enumerate(((-2.3, 8.6, .52, .26), (-1.75, 9.15, .30, .16), (2.35, 8.9, .62, .30), (3.15, 8.3, .34, .18), (1.7, 9.6, .26, .14), (-3.6, 8.2, .44, .22), (.35, 12.6, .40, .30), (-1.3, 13.2, .55, .34))): slab(f"ACV_stone_{i}", (x, y, min(gz(x, y), -.02) - .03), r, r * .8, h, 20 + i, 11)
P.flat_mat("ACV_seat_mat", SX, SY - .02, 1.15, .86, .05, M, TOP - .004)
# ---- him: arms and breath on 5 bones
f = PP.person("ACV_yogi", "elder-yoga", 1.68 / 1.87); f.location = (SX, SY, TOP + .010); f.rotation_euler.z = math.radians(-7); PP.look(f, "gold"); body = f.children[0]; body.data = body.data.copy(); me = body.data; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
print("YOGI size", a.min(0).round(3), a.max(0).round(3)); X, Z = np.abs(a[:, 0]), a[:, 2]; ss = lambda v, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))
SHX, SHZ = .185, .665      # the shoulder joint, as a share of his sitting height
arm = ss(X, SHX - .035, SHX + .110) * ss(Z, .44, .52); head = ss(Z, .745, .80) * (1 - arm); chest = ss(Z, .20, .42) * (1 - arm) * (1 - head)
for nm, w in (("armL", arm * (a[:, 0] < 0)), ("armR", arm * (a[:, 0] > 0)), ("head", head), ("chest", chest), ("base", 1 - arm - head - chest)):
    vg = body.vertex_groups.new(name=nm); q = np.round(w * 40).astype(int)
    for lv in range(1, 41):
        ix = np.nonzero(q == lv)[0]
        if len(ix): vg.add(ix.tolist(), lv / 40, "REPLACE")
ad = bpy.data.armatures.new("ACV_yogi_rig"); rig = bpy.data.objects.new("ACV_yogi_rig", ad); C.col().objects.link(rig); rig.parent = f; rig.scale = body.scale; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def bone(nm, h, t, par=None): b = ad.edit_bones.new(nm); b.head = h; b.tail = t; b.parent = ad.edit_bones[par] if par else None; b.use_connect = False
bone("base", (0, 0, 0), (0, 0, .2)); bone("chest", (0, 0, .22), (0, 0, .62), "base"); bone("head", (0, 0, .74), (0, 0, .95), "chest"); bone("armL", (-SHX, 0, SHZ), (-.5, 0, SHZ), "chest"); bone("armR", (SHX, 0, SHZ), (.5, 0, SHZ), "chest"); bpy.ops.object.mode_set(mode="OBJECT")
md = body.modifiers.new("rig", "ARMATURE"); md.object = rig; md.use_deform_preserve_volume = True
for b in rig.pose.bones: b.rotation_mode = "XYZ"
def turn(b, ang, fr):      # turn in the plane of his back: + = the hand goes up
    s = 1 if b == "armR" else -1; pb = rig.pose.bones[b]; R_ = pb.bone.matrix_local.to_3x3(); pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (R_.inverted() @ Matrix.Rotation(-s * math.radians(ang), 3, "Y") @ R_).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=fr)
UP = [(-30, -20), (24, -26), (170, 32), (215, 35), (372, -24), (430, -26)]      # breathing in, the arms rise for 6 s; held; breathing out, they sink
def at(fr):
    for (f0, v0), (f1, v1) in zip(UP, UP[1:]):
        if f0 <= fr <= f1: t = (fr - f0) / (f1 - f0); return v0 + (v1 - v0) * t * t * t * (t * (6 * t - 15) + 10)
    return UP[-1][1]
for fr in range(-10, 405, 6):
    v = at(fr); turn("armR", v, fr); turn("armL", at(fr - 5) + 1.2, fr); k = (v + 26) / 70; ch = rig.pose.bones["chest"]; ch.scale = (1 + .014 * k, 1 + .012 * k, 1 + .030 * k); ch.rotation_euler = (math.radians(-1.6 * k), 0, math.radians(.5) * math.sin(fr / 60)); ch.keyframe_insert("scale", frame=fr); ch.keyframe_insert("rotation_euler", frame=fr); hd = rig.pose.bones["head"]; hd.rotation_euler = (math.radians(-5.5 * k + 1.5), 0, 0); hd.keyframe_insert("rotation_euler", frame=fr)
print("YOGA him %.0f s" % (time.time() - t0), flush=True)
# ---- the forest: half green by day, mist in 5 layers, the light comes low from beyond the water
TP = C.tree_protos()
def clear(x, y):
    if y < 5.0 or math.hypot(x - SX, y - SY) < 2.4: return False
    if 7.4 < y < 15.8 and -8 < x < 9: return False
    return not (y < 30 and abs(x - .3) < 1.0 + .085 * y)      # an open gate of light behind him
P.forest(FIELD, 90, (-17, 17, 5, 24), clear, seed=31, scale=(6.5, 11.0), kinds=(0, 1, 2, 3, 4), TP=TP); P.forest(FIELD, 1500, (-44, 44, 24, 66), clear, seed=32, scale=(7, 13), TP=TP); P.forest(FIELD, 190, (-14, 14, 5, 22), clear, seed=33, scale=(1.1, 2.2), kinds=(5, 5, 1), TP=TP)
try: ms.scatter("Dry Grass", 420, area=(-8, 8, 4, 17), seed=12, lod=1, scale=(.45, .9), avoid=[(SX, SY, 1.5), (.5, 11.6, 3.4)])
except Exception as e: print("grass", e)
C.light("dusk", key_energy=3.1, key_rot=(68, 0, 158), world_strength=1.35, haze=None); bpy.data.lights["ACV_key"].color = (1.0, .86, .66)
P.area("ACV_sky_top", (0, 2.5, 7.5), (SX, SY, .5), (6, 5), 420); P.area("ACV_glow_back", (.6, 17.5, 3.4), (SX, SY, 1.0), (5, 3), 420, (1.0, .84, .62))
P.mist_cards((0, 0, 1.3), (.15, 13, 1.3), ((10.2, .34, .34, 1.5), (12.6, .34, .40, 2.6), (17.0, .46, .50, 5.0), (21.0, .70, .62, 7.0), (27.0, .95, .80, 10.0), (36.0, 1.25, .95, 15.0)), colour=(.72, .80, .75))
only = bpy.data.collections.new("LL_yogi"); only.objects.link(body)
for nm, at_, e in (("L", (-1.7, 9.4, 2.4), 70), ("R", (1.5, 9.6, 2.6), 95), ("back", (-1.6, 4.2, 2.8), 85)): o = P.point("ACV_yogi_" + nm, at_, e, .35); o.data.color = (1.0, .72, .38); o.light_linking.receiver_collection = only
RC.recolour(subjects=["PPL_"], keep=["PPL_", "ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky", "ACV_glow", "ACV_yogi", "ACV_puddle", "ACV_flat_stone"]); RC.green_leaves(.5)
C.camera_move("camY", (-1.35, .35, 1.52), (-.62, 1.15, 1.40), (.02, SY, .98), (.02, SY, 1.00), 50.0, focus=(SX, SY - .2, TOP + .6), fstop=2.2, frames=FRAMES)
sc.view_settings.exposure = .32; sc.frame_set(1); print("YOGA built %.0f s" % (time.time() - t0), flush=True)
if OUT.endswith(".blend"): K.finish(OUT, None, None, None, 1.0, print); sc.view_settings.exposure = .32; bpy.ops.wm.save_as_mainfile(filepath=OUT)
else:
    r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, 100; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; sc.frame_set(FR); r.filepath = OUT; t = time.time(); bpy.ops.render.render(write_still=True); print("YOGA frame %.1f s" % (time.time() - t))
