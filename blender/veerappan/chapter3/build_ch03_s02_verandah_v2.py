"""v2 (24 Dec, the PC's note): only the blankets changed: flat, soft, large folds, matte cotton.
CH03_S02_verandah: Ramapura, the night of 19 May 1992 (Mac, 2026-12-24). 7 EMPTY mats side by side on a stone floor, thin pillows, a tumbler, a pot, a lantern; beyond 2 posts the dark road.
Nobody, no weapons, no blood, no station: what the building looked like isn't known, so only the floor and the posts are built. On "come in from the dark" the lantern burns down and goes out; the moon is left.
Camera: a slow slide along the mats, ends on the road. 16 s."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[verandah]", *a, flush=True)
rng = random.Random(1992); C.reset(); M = P.materials()
stone = photo_grey("ACV_floor_stone", "concrete_floor_worn_001", "#474c49", "#8d928d", (.5, .85), .55, nstr=.9); K.stain(stone, (90, .3), (1.0, .35)); lime = photo_grey("ACV_wall_lime", "beige_wall_001", "#7d827c", "#b1b4ad", (.8, .96), .8, nstr=.9); Q.rain(lime, .45)
wood = M["pole"]; cloth = [grain(solid(f"ACV_cloth_{i}", h, .92), 420, .35, .001) for i, h in enumerate(("#8b908a", "#6c716d", "#a3a69f", "#555b58"))]
X0, X1, Y1, FZ = -7.2, 12.6, 2.75, .42                              # floor: x along the verandah, y 0 = its open edge
for i in range(22):                                              # long slabs
    a, b = X0 + (X1 - X0) * i / 22, X0 + (X1 - X0) * (i + 1) / 22
    for j in range(3): y0, y1 = Y1 * j / 3, Y1 * (j + 1) / 3; C.box("ACV_slab", ((a + b) / 2, (y0 + y1) / 2, FZ - .06 + rng.uniform(-.0025, .0025)), (b - a - .006, y1 - y0 - .006, .12), stone, .006)
C.box("ACV_plinth", ((X0 + X1) / 2, Y1 / 2 + .03, FZ / 2 - .12), (X1 - X0 - .05, Y1 - .1, FZ), lime, .01)
w = C.box("ACV_wall_back", ((X0 + X1) / 2, Y1 + .12, 1.8), (X1 - X0 + 1, .24, 3.6), lime, .01)
for i, x in enumerate((-1.55, 1.75, 5.05, 8.35, 11.65)):                        # plain wooden posts on stone feet
    C.box("ACV_post_foot", (x, .16, FZ + .07), (.27, .27, .14), stone, .012); C.cyl("ACV_post", (x, .16, FZ + .13), (x + .01, .16, 2.75), .066, wood, seg=14, r2=.058)
C.box("ACV_beam", ((X0 + X1) / 2, .16, 2.79), (X1 - X0 + .6, .11, .13), wood, .008)
for i in range(38): x = X0 + (X1 - X0) * i / 37; C.cyl("ACV_rafter", (x, Y1, 3.55), (x, -.75, 2.42), .036, wood, seg=8)
tl = Q.tiles(); Q.quad("ACV_eave", [(X0 - .5, Y1, 3.63), (X1 + .5, Y1, 3.63), (X1 + .5, -.8, 2.48), (X0 - .5, -.8, 2.48)], [(0, 0), (20.8, 0), (20.8, 3.7), (0, 3.7)], tl, .05)
log("verandah")

SHEETS = [Q.blanket(f"ACV_sheet_proto_{i}", cloth[i], cloth[3], back=bk, seed=sd) for i, (bk, sd) in enumerate(((.42, 3), (.50, 5), (.36, 8)))]; [setattr(o, "hide_render", True) for o in SHEETS]; log("cloth")
MATS = [-3.55 + 1.02 * i for i in range(7)]                       # 7, side by side, heads to the wall
for i, x in enumerate(MATS):
    rot = rng.gauss(0, .035); o = P.flat_mat(f"ACV_mat_{i}", x, 1.62 + rng.uniform(-.05, .05), .80, 1.86, rot, M, FZ - .012); c1_ = rng.uniform(.6, 1.6)
    for v in o.data.vertices: v.co.z = min(v.co.z, .010) + .022 * c1_ * max(0, (v.co.y - .80) / .13) ** 2 * (1 + .5 * math.sin(5 * v.co.x + c1_))
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=14, size=.5); uvl = bm.loops.layers.uv.new("UVMap"); ph = rng.uniform(0, 6)      # a thin pillow, dented
    top = [v.co.copy() for v in bm.verts]
    for v in bm.verts:
        u, q = v.co.x * 2, v.co.y * 2; e = (1 - abs(u) ** 5) * (1 - abs(q) ** 5); v.co = Vector((u * .235, q * .15, .078 * max(0, e) ** .5 - .030 * math.exp(-((u - .05) / .5) ** 2 - (q / .7) ** 2) + .004 * math.sin(9 * u + ph) * e))
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    p = FB.new_obj(f"ACV_pillow_{i}", bm, [cloth[i % 4]], smooth=True); p.location = (x + rng.uniform(-.05, .05), 2.34 + rng.uniform(-.03, .03), FZ + .012); p.rotation_euler.z = rot + rng.gauss(0, .12)
    if i in (0, 2, 3, 5, 6):                                      # a thin sheet, thrown back towards the feet
        s = SHEETS[i % 3].copy(); s.data = SHEETS[i % 3].data.copy(); s.data.materials[0] = cloth[(1, 1, 3, 3, 1, 1, 3)[i]]; s.data.materials[1] = cloth[(3, 3, 1, 1, 3, 3, 1)[i]]; s.name = f"ACV_sheet_thrown_{i}"; s.hide_render = False; C.col().objects.link(s); s.location = (x + rng.uniform(-.05, .05), 1.12 + rng.uniform(-.12, .12), FZ + .018); rng.choice((0, math.pi)); s.rotation_euler.z = rng.gauss(0, .25) * .45; s.scale = (.86, .92, 1)
        continue
        n1, n2 = 44, 30; V, Fc = [], []; w_, l_ = rng.uniform(.70, .80), rng.uniform(.55, .80); a1, a2, a3 = (rng.uniform(0, 6) for _ in range(3)); yc = rng.uniform(.95, 1.25)
        for b in range(n2 + 1):
            for a in range(n1 + 1):
                u, q = a / n1 - .5, b / n2 - .5; r = 1 - (2 * abs(q)) ** 6; h = .020 + .018 * math.sin(17 * q + 3 * math.sin(4 * u + a1)) + .014 * math.sin(9 * u + 6 * q + a2) + .010 * math.sin(23 * u - 11 * q + a3)
                V.append((u * w_ * (1 + .08 * math.sin(5 * q + a1)), q * l_ + .035 * math.sin(6 * u + a2), .012 + max(.002, h * r * (1 - (2 * abs(u)) ** 8))))
        Fc = [(b * (n1 + 1) + a, b * (n1 + 1) + a + 1, (b + 1) * (n1 + 1) + a + 1, (b + 1) * (n1 + 1) + a) for b in range(n2) for a in range(n1)]
        s = K.mesh(f"ACV_sheet_thrown_{i}", V, Fc, cloth[(i + 1) % 4]); s.location = (x + rng.uniform(-.04, .04), yc, FZ + .014); s.rotation_euler.z = rot + rng.gauss(0, .1); s.modifiers.new("t", "SOLIDIFY").thickness = .004
LX, LY = .02, .46
FB.lantern((LX, LY, FZ)); P.point_flame(); L_ = bpy.data.lights["ACV_lantern_light"]; L_.energy = 46; L_.shadow_soft_size = .03
P.tumbler(0, .34, .52, M, FZ); P.tumbler(1, -2.06, .62, M, FZ); pt = K.lathe("ACV_pot", [(r * .82, h * .82) for r, h in Q.spline([(.0, .004), (.06, .0), (.135, .035), (.182, .11), (.178, .19), (.125, .255), (.088, .278), (.084, .298), (.104, .318), (.112, .326), (.106, .332), (.078, .30), (.08, .27)], 90)], M["clay"], 96); pt.location = (-2.95, .48, FZ); P.slippers(0, .98, .30, .3, M, FZ); P.slippers(1, -1.08, .28, -.2, M, FZ); P.slippers(2, 2.55, .32, .1, M, FZ)
log("mats", len(MATS))

# ---------------------------------------------------------------- outside: a yard, the road, the foot of the hills
def H(X, Y): return .05 * np.sin(X * .6 + 1) * np.cos(Y * .5) + .03 * np.sin(X * 1.9 + Y) - .02 - .05 * np.exp(-((Y + 9.0 + .3 * np.sin(X * .2)) / .28) ** 2) - .05 * np.exp(-((Y + 10.6 + .3 * np.sin(X * .2)) / .28) ** 2) + np.clip((-Y - 34) / 30, 0, 1) ** 1.3 * 16 + .10 * np.exp(-((Y + 7.4) / .5) ** 2) * (1 + .5 * np.sin(X * 2.2))
g, FLD = C.terrain("ACV_yard", -60, 75, -100, 14, (420, 380), H, M["mud"]); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
TP = C.tree_protos(); P.forest(FLD, 26, (-14, 34, -24, -13), lambda x, y: True, seed=31, scale=(5, 8.5), kinds=(0, 1, 2, 3, 4), TP=TP); P.forest(FLD, 1300, (-50, 72, -96, -30), lambda x, y: True, seed=32, scale=(7, 12), TP=TP); P.forest(FLD, 60, (-14, 34, -22, -12), lambda x, y: True, seed=33, scale=(1.0, 2.0), kinds=(5,), TP=TP)
try: ms.scatter("Dry Grass", 170, area=(-5, -7.4, 16, -5.4), seed=4, lod=1, scale=(.5, 1.0)); ms.scatter("Dry Grass", 150, area=(-5, -15, 18, -12), seed=5, lod=1, scale=(.6, 1.2))
except Exception as e: log("grass", e)
C.light("night", key_energy=1.15, key_rot=(52, 0, 28), world_strength=.42, haze=((8, -20, 4), (110, 60, 11), .010))
CAM0, CAM1 = (-5.55, 1.62, FZ + 1.12), (-2.70, 1.30, FZ + .80)
P.mist_cards((CAM0[0], 0, 1.3), (6.0, -14, 1.3), ((17, .16, .40, 3.4), (22, .28, .55, 5.0), (30, .42, .75, 8.5), (40, .55, .9, 13)))
P.area("ACV_sky_edge", (1.5, -4.0, 3.2), (.5, 1.0, FZ), (5, 1.6), 46)
log("recolour", RC.recolour(subjects=["ACV_lantern", "ACV_tumbler"], warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky"])); P.grey_leaves()
for m_ in cloth:
    b_ = next(q for q in m_.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b_.inputs['Coat Weight'].default_value = 0; b_.inputs['Specular IOR Level'].default_value = .08; b_.inputs['Sheen Weight'].default_value = .25; b_.inputs['Sheen Roughness'].default_value = .6
    [m_.node_tree.links.remove(l_) for l_ in list(b_.inputs['Roughness'].links)]; b_.inputs['Roughness'].default_value = 1.0
# night: the leaves stay grey (PC, 24 Dec)
# the lantern burns down between 11.5 s and 13 s, two flickers, then out
F1, F2 = int(FRAMES * .70), int(FRAMES * .83); fl = bpy.data.objects["ACV_lantern_flame"]
for f, k in ((1, 1), (F1, 1), (F1 + 10, .55), (F1 + 18, .8), (F1 + 30, .30), (F1 + 38, .42), (F2, 0)):
    L_.energy = 46 * k; L_.keyframe_insert("energy", frame=f); fl.scale = (max(k, .001),) * 3; fl.keyframe_insert("scale", frame=f)
C.camera_move("camA", CAM0, CAM1, (-.6, .95, FZ + .02), (3.2, -2.2, FZ + .22), 30, focus=(LX, LY, FZ + .15), fstop=4.0, frames=FRAMES); bpy.data.cameras["camA"].clip_start = .03
fo = bpy.data.objects["camA_focus"]; fo.keyframe_insert("location", frame=int(FRAMES * .62)); fo.location = (4.5, -7, .5); fo.keyframe_insert("location", frame=int(FRAMES * .95))
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "90", .9, log)
