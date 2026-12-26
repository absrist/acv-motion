"""Chapter VI: a rock in the forest (PC, 26 Dec 2026). SHOT picks the picture:
  ROCK1  VI S06  through leaves that fill the frame, they part: a camera with a strap on a rock. A reporter was here
  ROCK2  VI S12  the same rock, 2 cameras with long lenses. The camera stands and 14 days pass: sun, leaf shadows, night, 14 times; dry leaves fall on the rock and nobody takes them off
No name on the cameras.
  SHOT=ROCK1 FB1_RES=1920x1080 blender -b --factory-startup -y --python rock_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "ROCK1"); os.environ.setdefault("FB1_FRAMES", {"ROCK1": "240", "ROCK2": "240"}[SHOT]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[rock]", *a, flush=True); random.seed(14); P.R.seed(14); C.reset(); M = P.materials(); rs = random.Random(14); TWO = SHOT == "ROCK2"
def H(X, Y_): r = np.sqrt(X ** 2 + Y_ ** 2); return .16 * Q.fbm(X, Y_, 4, 3, 4) * SS((r - .8) / 2) + .02 * Q.fbm(X, Y_, .8, 3, 8) + .6 * Q.fbm(X, Y_, 17, 2, 6) * SS((r - 4) / 8) + np.clip((Y_ - 8) / 50, 0, 1) ** 1.1 * 12
_, FL = C.terrain("ACV_forest_floor", -50, 50, -20, 80, (620, 620), H, leaf_floor(dark="#34352b", light="#767158")); gz = gz_of(FL); cp = Camp(gz, M, 5)
cp.round_stone("ACV_rock", 0, .10, gz(0, 0) + .22, .92, int(E("RSEED", "31")), .60, (1.35, 1.0, 1.0)).rotation_euler = (0, 0, E("RROT", ".3")); cp.round_stone("ACV_rock_b", 1.55, .55, gz(1.5, .5) + .02, .52, 33, .62); cp.round_stone("ACV_rock_c", -1.75, .85, gz(-1.7, .8) + .03, .40, 35, .60); zr, nr = drop(0, 0); log("rock top", round(zr, 3), [round(v, 2) for v in nr])
def rest(x, y, yaw, L_):
    """a camera lying on the stone: on its foot and on the end of its lens"""
    R = Matrix.Rotation(yaw, 4, "Z"); z = lambda a, b: drop(*(Vector((x, y, 0)) + R @ Vector((a, b, 0)))[:2], skip=("ACV_leaf",))[0]; a, b, c, d = z(0, .015), z(0, -L_), z(-.055, 0), z(.055, 0); pit = math.atan2(b - a, L_ + .015); ro = math.atan2(d - c, .11); pit, ro = max(-.35, min(.35, pit)), max(-.22, min(.22, ro)); base = max(a, (c + d) / 2) + .002; log("rest", [round(v, 3) for v in (a, b, c, d, pit, ro)]); return Matrix.Translation((x, y, base)) @ R @ Matrix.Rotation(-pit, 4, "X") @ Matrix.Rotation(-ro, 4, "Y")
bandm = grain(solid("ACV_strapband", "#222b2d" if not TWO else "#2d322e", .9), 1500, .5, .0004)
def tie(n, M_, lug, side):
    """its strap, down on the rock in one loose loop"""
    inv = lambda a, b: M_ @ Vector((a, b, 0)); pts, up = [lug[0]], [M_.to_3x3() @ Vector((-1, 0, .2))]; loop = [(-.100, -.006), (-.122, -.040), (-.108, -.098), (-.062, -.150), (-.030, -.212), (.022, -.262), (.082, -.262), (.104, -.216), (.088, -.164), (.100, -.108), (.128, -.062), (.130, -.026), (.102, -.004)] if not TWO else [(-.102, .008), (-.136, .030), (-.150, .078), (-.106, .122), (-.040, .128), (.012, .166), (.070, .160), (.104, .118), (.132, .070), (.130, .028), (.102, .006)]
    for i, (a, b) in enumerate(loop):
        p = inv(a, b); z, q = drop(p.x, p.y, skip=("ACV_leaf", "ACV_sub", n)); lift = {0: .034, 1: .012, len(loop) - 2: .012, len(loop) - 1: .034}.get(i, .0035); pts.append(Vector((p.x, p.y, z + lift))); up.append(q if lift < .02 else (q + M_.to_3x3() @ Vector((-1 if i < 3 else 1, 0, 0)) * 1.4).normalized())
    pts.append(lug[1]); up.append(M_.to_3x3() @ Vector((1, 0, .2))); strap(n + "_strap", pts, .021, bandm, up, .0013, .16, .34)
if TWO: A = rest(-.31, -.02, .98, .25); tie("ACV_sub_a", A, slr("ACV_sub_a", A, True), 1); B2 = rest(.35, .05, -1.12, .25); tie("ACV_sub_b", B2, slr("ACV_sub_b", B2, True), -1)
else: A = rest(E("CX", ".02"), E("CY", "-.10"), E("CYAW", ".30"), .062); tie("ACV_sub_a", A, slr("ACV_sub_a", A), 1)
log("cameras")
TP, LF = woods(.56); RING = [(-3.4, 3.6, 0, 11), (2.9, 4.4, 1, 11.5), (-1.0, 7.4, 2, 11), (5.6, 2.2, 2, 11), (-6.0, 1.8, 1, 11.5), (5.0, 8.4, 0, 12), (-5.2, 8.6, 0, 11), (1.6, 11.5, 1, 12), (8.2, 6.0, 1, 11), (-8.6, 5.8, 2, 12), (-3.2, 12.5, 2, 11.5), (4.4, 13.5, 2, 12)]; T.plant("ACV_wood_ring", LF, RING, gz, .15, .10, seed=8); T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in ((-2.6, 2.4, 1.0), (3.4, 2.7, 1.2), (.6, 5.6, 1.4), (-4.6, 5.2, 1.6), (4.6, 5.6, 1.5), (-1.9, 9.8, 1.9), (2.6, 8.6, 1.8), (-7.0, 3.0, 1.6), (6.8, 3.6, 1.6))], gz, .20, .05, .85, seed=3, feet=False)
far_woods(TP, gz, 620, (-46, 46, 4, 74), lambda x, y: math.hypot(x, y) > 13.5); GP = tuft_protos(("#6f7a52", "#8a8660"), 1, (.08, .26)); xy = [(x, y) for x, y in ((rs.uniform(-7, 7), rs.uniform(-2.5, 11)) for _ in range(9000)) if math.hypot(x * .8, y) > 1.0 and rs.random() < .25 + .55 * float(Q.fbm(x, y, 1.6, 2, 8))]; tufts("ACV_grass", GP, xy, gz, 12, (.5, 1.2)); log("woods", len(xy))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_ring", "ACV_foot_ACV_wood_ring", "ACV_wood_bush")): o.visible_shadow = False
# ---------------------------------------------------------------- light and camera
C0 = A @ Vector((0, 0, .045)); m = mood("day", low=(.50, .57, .54), top=(.34, .42, .42), sky=E("SKY", ".62"), sun=E("KEY", "1.2"), a0=5, a1=34, exp=E("EXP", ".55")); warm = Q.sun(E("SUN", "8"), 52, 118, .8, (1.0, .86, .64)); warm.name = "ACV_sun_hard"
if not TWO:
    gobo("canopy", (0, 0, zr) + sundir(52, 118) * 3.2 if False else Vector((0, 0, zr)) + sundir(52, 118) * 3.2, sundir(52, 118), 900, (2.6, 2.4), (.15, .052), 1.2, E("THR", ".10")); lm = Y.leaf_mat("ACV_leaf_near", "#566a46", "#8ba36c"); G = {-1: bpy.data.objects.new("ACV_part_l", None), 1: bpy.data.objects.new("ACV_part_r", None)}
    for s, g in G.items():
        C.col().objects.link(g); g.location = (s * 1.25, -1.95, zr + .35); r = random.Random(40 + s)
        for i in range(5): z = zr - .16 + i * .155; y = -1.95 + r.uniform(-.16, .16); tip = -s * (.10 + .10 * r.random()) if i % 2 == 0 else -s * r.uniform(-.06, .06); o = spray(f"ACV_near_{s}_{i}", (s * 1.0, y, z + r.uniform(.10, .25)), (tip, y + r.uniform(-.05, .05), z), 15, .150, lm, 60 + i + 10 * s, (0, -1, .15), .10); [setattr(q, "parent", g) or setattr(q, "matrix_parent_inverse", Matrix.Translation(-Vector(g.location))) for q in (o, bpy.data.objects[o.name + "_twig"])]
        for f in range(1, FRAMES + 1): t = float(SS((f - 34 - 10 * (s > 0)) / 96)); w = .010 * math.sin(f * .07 + s) + .006 * math.sin(f * .19 + 2 * s); g.location = (s * (1.25 + .62 * t) + w, -1.95 - .10 * t, zr + .35 + .05 * math.sin(f * .05) * .2 - .06 * t); g.rotation_euler = (0, 0, s * (.42 * t) + w); g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f)
    near = Vector((-.10, -1.95, zr + .22)); fly([(0, (-.22, -2.62, zr + .36), (-.06, -1.0, zr + .20), near), (.42, (-.17, -2.02, zr + .32), (.0, -.4, zr + .12), near.lerp(C0, .7)), (1, (-.02, -.98, zr + .25), C0 + Vector((.02, 0, -.010)), C0 + Vector((0, -.05, 0)))], 42, 2.4, r=.26)
else:
    gobo("canopy", (0, 0, zr + 3.0), (0, .001, 1), 1500, (3.4, 3.4), (.17, .058), 1.25, E("THR", ".05")); DAYS = 14; dn = lambda f: DAYS * ease((f - 16) / 208, .22); dry = solid("ACV_dryleaf", "#85704a", .9); r = random.Random(3)
    for i, d in enumerate((.6, 1.5, 2.5, 3.4, 4.5, 5.5, 6.5, 7.4, 8.5, 9.5, 10.5, 11.5, 12.5, 13.4)):      # a leaf falls every night
        x, y = r.choice(((-.52, -.20), (-.33, -.34), (.05, -.30), (.42, -.26), (.60, .02), (-.02, .26), (-.55, .16), (.20, -.42), (-.10, -.08), (.33, .02))); x, y = x + r.uniform(-.10, .10), y + r.uniform(-.06, .06); z, q = drop(x, y, skip=("ACV_leaf",)); V, F_ = [], []; pr = ((0, 0), (.12, .11), (.3, .23), (.5, .26), (.7, .20), (.87, .10), (1, 0)); L_ = r.uniform(.048, .078); cu = r.uniform(.15, .4)
        for a, w in pr: u = (a - .5) * L_; h = cu * L_ * (2 * a - 1) ** 2 * .5; V += [(u, -w * L_, h + w * L_ * .45), (u, 0, h), (u, w * L_, h + w * L_ * .45)]
        for j in range(len(pr) - 1): k = 3 * j; F_ += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
        o = K.mesh(f"ACV_dryleaf_{i}", V, F_, dry); o.modifiers.new("t", "SOLIDIFY").thickness = .0006; o.matrix_world = Matrix.Translation((x, y, z + .002)) @ q.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z"); f0 = next(f for f in range(1, FRAMES + 1) if dn(f) >= d)
        for f, v in ((1, True), (f0, False)): o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
        [setattr(k, "interpolation", "CONSTANT") for c in W3.curves(o.animation_data.action) for k in c.keyframe_points]
    def late(m):
        bg, em, hd, so = m["bg"].inputs[1], [e.inputs[1] for e in m["air"]], warm, m["lamp"]; sk = m["sky"]; warm.rotation_mode = "QUATERNION"; so.rotation_mode = "XYZ"; e0 = E("SUN", "8"); k0 = so.data.energy
        for f in range(1, FRAMES + 1):
            h = 2 * math.pi * dn(f); el = 58 * math.cos(h); az = 118 + 72 * math.sin(h); day = float(SS((el + 10) / 26)); hd.rotation_quaternion = sundir(max(2.0, el), az).to_track_quat("Z", "Y"); hd.keyframe_insert("rotation_quaternion", frame=f); lo = float(SS((el - 1) / 14)); hd.data.energy = e0 * lo; hd.data.color = (1.0, .66 + .20 * float(SS((el - 4) / 30)), .36 + .28 * float(SS((el - 4) / 30))); hd.data.keyframe_insert("energy", frame=f); hd.data.keyframe_insert("color", frame=f); v = E("NIGHT", ".10") + (1 - E("NIGHT", ".10")) * day; so.data.energy = k0 * v; so.data.keyframe_insert("energy", frame=f)
            for s in [bg] + em: s.default_value = sk * v; s.keyframe_insert("default_value", frame=f)
        for idb in [bpy.context.scene.world.node_tree] + [q.node_tree for q in bpy.data.materials if q.use_nodes and q.node_tree.animation_data]:
            if idb.animation_data and idb.animation_data.action: [setattr(k, "interpolation", "LINEAR") for c in W3.curves(idb.animation_data.action) for k in c.keyframe_points]
    m["late"] = lambda m: (dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .6), late(m)); mid = (A @ Vector((0, -.09, .03)) + B2 @ Vector((0, -.09, .03))) / 2; fly([(0, (.04, -1.20, zr + .40), mid + Vector((0, 0, .01)), mid + Vector((0, -.03, 0)))], 42, 5.0)
if not TWO: m["late"] = lambda m: dim(("ACV_leaf_neem", "ACV_leaf_tamarind"), .6)
done(m, ["ACV_sub"], ["ACV_sun"], ["ACV_sun"], ARGS, log, sat=.18, ssat=.6, green=.5, leaves=(.3, .95), coat=.12)
