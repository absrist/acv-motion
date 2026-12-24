"""CH03_S02_verandah v5 (24 Dec): v4, but the near post leaves the picture after 6 s (posts 4.2 m apart, not 3.3), so nothing passes in front of the lantern's last light, and the lantern stands .35 m nearer the post: it's whole in the picture when it goes out. the look of the ambulance road. 7 EMPTY mats, flat and simple with their real weave, blankets with 2 or 3 big folds, 1 lantern, 1 pot, 1 tumbler; outside a plain yard and a few big trees in the mist. The camera is a bit higher.
Ramapura, the night of 19 May 1992. Nobody, no weapons, no blood, no station: what the building looked like isn't known. On "come in from the dark" the lantern burns down and goes out."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[verandah]", *a, flush=True)
rng = random.Random(1992); C.reset(); M = P.materials()
stone = photo_grey("ACV_floor_stone", "concrete_wall_006", "#5a5f5b", "#868b85", (.5, .8), .30, nstr=.6); lime = photo_grey("ACV_wall_lime", "white_plaster_02", "#8e928b", "#b6b8b0", (.8, .96), .25, nstr=.6)
wood = Y.grain_wood("ACV_post_wood", "#3a3c37", "#6b6c65", "z"); wood_x = Y.grain_wood("ACV_beam_wood", "#3a3c37", "#6b6c65", "x"); mud = photo_grey("ACV_yard_plain", "gravelly_sand", "#5c5c54", "#85837a", (.86, .97), .30, nstr=.8); cloth = [grain(solid(f"ACV_cloth_{i}", h, .92), 420, .35, .001) for i, h in enumerate(("#8b908a", "#6c716d", "#a3a69f", "#555b58"))]
X0, X1, Y1, FZ = -7.2, 12.6, 2.75, .42                              # floor: x along the verandah, y 0 = its open edge
for i in range(9):                                              # long slabs
    a, b = X0 + (X1 - X0) * i / 9, X0 + (X1 - X0) * (i + 1) / 9
    for j in range(2): y0, y1 = Y1 * j / 2, Y1 * (j + 1) / 2; C.box("ACV_slab", ((a + b) / 2, (y0 + y1) / 2, FZ - .06 + rng.uniform(-.0025, .0025)), (b - a - .006, y1 - y0 - .006, .12), stone, .006)
C.box("ACV_plinth", ((X0 + X1) / 2, Y1 / 2 + .03, FZ / 2 - .12), (X1 - X0 - .05, Y1 - .1, FZ), lime, .01)
w = C.box("ACV_wall_back", ((X0 + X1) / 2, Y1 + .12, 1.8), (X1 - X0 + 1, .24, 3.6), lime, .01)
for i, x in enumerate((-7.0, -3.3, .9, 5.1, 9.3)):                        # plain wooden posts on stone feet
    C.box("ACV_post_foot", (x, .16, FZ + .07), (.27, .27, .14), stone, .012); C.box("ACV_post", (x, .16, (FZ + 2.88) / 2), (.13, .13, 2.75 - FZ - .13), wood, .012)
C.box("ACV_beam", ((X0 + X1) / 2, .16, 2.79), (X1 - X0 + .6, .12, .16), wood_x, .008); C.box("ACV_fascia", ((X0 + X1) / 2, -.82, 2.44), (X1 - X0 + 1.1, .035, .17), wood_x, .006)
for i in range(12): x = X0 + (X1 - X0) * i / 11; C.cyl("ACV_rafter", (x, Y1, 3.55), (x, -.75, 2.42), .045, wood, seg=6)
tl = Q.tiles(); Q.quad("ACV_eave", [(X0 - .5, Y1, 3.63), (X1 + .5, Y1, 3.63), (X1 + .5, -.8, 2.48), (X0 - .5, -.8, 2.48)], [(0, 0), (20.8, 0), (20.8, 3.7), (0, 3.7)], tl, .05)
log("verandah")

def simple_blanket(name, mat, seed, w=.84, l=1.02, n=70):
    """a blanket pushed towards the feet: it lies flat, 1 rolled upper edge and 2 or 3 big soft folds. Middle at 0,0, floor at z 0"""
    r_ = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-.5, .5, n) * w, np.linspace(-.5, .5, n) * l); z = np.full_like(u, .012); k_ = int(r_.integers(2, 4))
    for i in range(k_):
        a = r_.uniform(-.35, .35); c_ = (i - (k_ - 1) / 2) * .30 + r_.uniform(-.04, .04); d = (v - c_) * math.cos(a) - u * math.sin(a) + .05 * np.sin(3.2 * u + r_.uniform(0, 6)); z += r_.uniform(.040, .060) * np.exp(-(d / r_.uniform(.055, .080)) ** 2) * np.clip(1.12 - (np.abs(u) / (w / 2)) ** 3 * .75, 0, 1)
    z += .040 * np.exp(-((v - l / 2 + .07) / .050) ** 2); e_ = np.clip((1 - np.maximum(np.abs(u) * 2 / w, np.abs(v) * 2 / l)) / .16, 0, 1); z = .004 + (z - .004) * (.22 + .78 * e_ * e_ * (3 - 2 * e_)); x = u * (1 + .05 * np.sin(4 * v + seed)); y = v + .035 * np.sin(4.5 * u + seed)
    q = K.mesh(name, [(float(a), float(b), float(c)) for a, b, c in zip(x.ravel(), y.ravel(), z.ravel())], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], mat); t = q.modifiers.new("t", "SOLIDIFY"); t.thickness = .005; t.offset = 1; return q
MATS = [-3.55 + 1.02 * i for i in range(7)]; nf = lambda v, a, w: np.exp(-(v / w) ** 2) * a                       # 7, side by side, heads to the wall
for i, x in enumerate(MATS):
    rot = rng.gauss(0, .035); o = P.flat_mat(f"ACV_mat_{i}", x, 1.62 + rng.uniform(-.05, .05), .80, 1.86, rot, M, FZ - .012); c1_ = rng.uniform(.6, 1.6)
    for v in o.data.vertices: v.co.z = .004
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=14, size=.5); uvl = bm.loops.layers.uv.new("UVMap"); ph = rng.uniform(0, 6)      # a thin pillow, dented
    top = [v.co.copy() for v in bm.verts]
    for v in bm.verts:
        u, q = v.co.x * 2, v.co.y * 2; e = (1 - abs(u) ** 5) * (1 - abs(q) ** 5); v.co = Vector((u * .235, q * .15, .078 * max(0, e) ** .5 - .016 * math.exp(-((u - .05) / .5) ** 2 - (q / .7) ** 2)))
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    p = FB.new_obj(f"ACV_pillow_{i}", bm, [cloth[i % 4]], smooth=True); p.location = (x + rng.uniform(-.05, .05), 2.20 + rng.uniform(-.03, .03), FZ + .012); p.rotation_euler.z = rot + rng.gauss(0, .12)
    if i in (0, 2, 3, 5, 6):                                      # a thin sheet, thrown back towards the feet
        s = simple_blanket(f"ACV_sheet_thrown_{i}", cloth[(1, 1, 3, 3, 1, 1, 3)[i]], 11 + i); s.location = (x + rng.uniform(-.04, .04), 1.10 + rng.uniform(-.10, .10), FZ + .024); s.rotation_euler.z = rng.gauss(0, .10)
LX, LY = .37, .46
C.box("ACV_lantern_stool", (LX, LY, FZ + .13), (.30, .24, .26), wood_x, .012); FB.lantern((LX, LY, FZ + .26)); P.point_flame(); L_ = bpy.data.lights["ACV_lantern_light"]; L_.energy = 46; L_.shadow_soft_size = .03
P.tumbler(0, .10, .27, M, FZ); pt = K.lathe("ACV_pot", [(r * .82, h * .82) for r, h in Q.spline([(.0, .004), (.06, .0), (.135, .035), (.182, .11), (.178, .19), (.125, .255), (.088, .278), (.084, .298), (.104, .318), (.112, .326), (.106, .332), (.078, .30), (.08, .27)], 90)], M["clay"], 96); pt.location = (-2.95, .48, FZ)
log("mats", len(MATS))

# ---------------------------------------------------------------- outside: a yard, the road, the foot of the hills
def H(X, Y): return .05 * np.sin(X * .3 + 1) * np.cos(Y * .3) - .02 + np.clip((-Y - 34) / 30, 0, 1) ** 1.3 * 12
g, FLD = C.terrain("ACV_yard", -60, 75, -100, 14, (300, 260), H, mud); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_yard_trees", LF, [(9.5, -13.5, 0, 9.5), (3.0, -18, 1, 10.5), (16.5, -17, 2, 11), (23, -13, 4, 11), (11, -21.5, 0, 12), (20, -26, 1, 13), (31, -26.5, 2, 13), (0, -27, 4, 12), (38, -20, 0, 13), (46, -28, 2, 14)], gz, .25, .05, seed=5)
T.plant("ACV_yard_bushes", LF, [(7.0, -9.5, 5, 1.6), (13.8, -10.2, 5, 1.9), (19.5, -12, 5, 1.5)], gz, .10, .04, .5, seed=6, feet=False)
C.light("night", key_energy=1.15, key_rot=(52, 0, 28), world_strength=.42, haze=((8, -20, 4), (110, 60, 11), .010))
CAM0, CAM1 = (-5.55, 1.62, FZ + 1.46), (-2.30, .62, FZ + 1.16)
P.mist_cards((CAM0[0], 0, 1.3), (6.0, -14, 1.3), ((17, .20, .42, 4.0), (22, .32, .55, 6.5), (30, .46, .78, 10.5), (40, .58, .92, 15)))
for i in range(4): bpy.data.objects[f"ACV_mist_{i}"].location.z = .62      # the mist starts at the ground: no hard line where a layer meets it
P.area("ACV_sky_edge", (1.5, -4.0, 3.2), (.5, 1.0, FZ), (5, 1.6), 46)
NW = bpy.data.collections.new("ACV_no_wall_light"); NW.objects.link(w); NW.collection_objects[0].light_linking.link_state = "EXCLUDE"      # the sky's blue light stays off the wall: only the lantern and the night reach it
for q in ("ACV_sky_edge", "ACV_key"): bpy.data.objects[q].light_linking.receiver_collection = NW
log("recolour", RC.recolour(subjects=["ACV_lantern", "ACV_tumbler"], warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky"])); P.grey_leaves()
for m_ in cloth:
    b_ = next(q for q in m_.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b_.inputs['Coat Weight'].default_value = 0; b_.inputs['Specular IOR Level'].default_value = .08; b_.inputs['Sheen Weight'].default_value = .25; b_.inputs['Sheen Roughness'].default_value = .6
    [m_.node_tree.links.remove(l_) for l_ in list(b_.inputs['Roughness'].links)]; b_.inputs['Roughness'].default_value = 1.0
# night: the leaves stay grey (PC, 24 Dec)
# the lantern burns down between 10.6 s and 12.6 s, two flickers, then out
F1, F2 = int(FRAMES * .66), int(FRAMES * .79); fl = bpy.data.objects["ACV_lantern_flame"]
for f, k in ((1, 1), (F1, 1), (F1 + 10, .55), (F1 + 18, .8), (F1 + 30, .30), (F1 + 38, .42), (F2, 0)):
    L_.energy = 46 * k; L_.keyframe_insert("energy", frame=f); fl.scale = (max(k, .001),) * 3; fl.keyframe_insert("scale", frame=f)
C.camera_move("camA", CAM0, CAM1, (-.6, .95, FZ + .02), (3.2, -3.7, FZ + .22), 30, focus=(LX, LY, FZ + .35), fstop=4.0, frames=FRAMES); bpy.data.cameras["camA"].clip_start = .03
fo = bpy.data.objects["camA_focus"]; fo.keyframe_insert("location", frame=int(FRAMES * .62)); fo.location = (4.5, -7, .5); fo.keyframe_insert("location", frame=int(FRAMES * .95))
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "90", .9, log)
