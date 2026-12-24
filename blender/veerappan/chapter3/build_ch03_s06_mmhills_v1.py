"""CH03_S06_mmhills: M.M. Hills from far, dusk to night (Mac, 2026-12-24). The REAL land (AWS Terrarium z13) and the real roads (OpenStreetMap, checked against Google Maps 24 Dec): prep_mmhills_data_v1.py.
We stand on the higher ground 2.3 km west-south-west of the town and look down on it: the town on its shelf, the hill road's bends below it. Every lamp is the same; no house stands out. The temple stays 1 small tower. The houses are placeholders along the real streets."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[mmhills]", *a, flush=True)
rng = random.Random(79); nr = np.random.default_rng(79); C.reset(); D = os.path.join(Q.HERE, "data_mmhills")
Ld = np.load(os.path.join(D, "land.npz")); J = json.load(open(os.path.join(D, "osm.json"))); XS, YS, Hh = Ld["xs"], Ld["ys"], Ld["H"].astype(float); DX = float(XS[1] - XS[0])
k = np.array([1, 4, 6, 4, 1.]) / 16                               # the tiles carry a little noise: one soft pass
Hh = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, "edge"), k, "valid"), 0, np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, "edge"), k, "valid"), 1, Hh))
def Z(X, Y):
    fx = np.clip((np.asarray(X, float) - XS[0]) / DX, 0, len(XS) - 1.01); fy = np.clip((np.asarray(Y, float) - YS[0]) / DX, 0, len(YS) - 1.01); i, j = fy.astype(int), fx.astype(int); u, v = fx - j, fy - i
    return Hh[i, j] * (1 - u) * (1 - v) + Hh[i, j + 1] * u * (1 - v) + Hh[i + 1, j] * (1 - u) * v + Hh[i + 1, j + 1] * u * v
z1 = lambda x, y: float(Z(np.array([x]), np.array([y]))[0])
AZ, DIST = math.radians(250), 2300.0; cx, cy = DIST * math.sin(AZ), DIST * math.cos(AZ); cz = z1(cx, cy) + 42
fw = Vector((-cx, -cy, 0)).normalized(); rt = Vector((fw.y, -fw.x, 0))
S = "ACV_land"; land_m = photo_grey(S, "dry_ground_01", "#31362f", "#777a6e", (.85, .98), .02, nstr=.4)
g, FLD = C.terrain("ACV_land", -5200, 9500, -9000, 9000, (700, 860), lambda X, Y: Z(X, Y) + 5 * Q.fbm(X, Y, 120, 3, 2), land_m)
gz = lambda x, y: C.ground_z(FLD, np.atleast_1d(np.asarray(x, np.float32)), np.atleast_1d(np.asarray(y, np.float32)))
log("land", round(cz), "camera height")

# ---------------------------------------------------------------- the real roads, laid on the land
road_m = photo_grey("ACV_hill_road", "asphalt_02", "#7c807a", "#b0b3aa", (.7, .95), .1); STREETS = []; RP = []
for i, w in enumerate(J["ways"]):
    if not w["kind"].startswith("road") or len(w["pts"]) < 2: continue
    main = w["kind"].split(":")[1] in ("primary", "secondary", "tertiary"); pts = [np.array(w["pts"][0], float)]
    for p in w["pts"][1:]:
        p = np.array(p, float); n = max(1, int(np.hypot(*(p - pts[-1])) / 12)); a = pts[-1].copy(); pts += [a + (p - a) * q / n for q in range(1, n + 1)]
    P_ = np.array(pts); d = np.gradient(P_, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); hw = 4.6 if main else 2.6; V, F = [], []
    for q, m_ in zip(P_, nn):
        a, b = q + m_ * hw, q - m_ * hw; zz = gz([a[0], q[0], b[0]], [a[1], q[1], b[1]]).max() + .9; V += [(a[0], a[1], zz), (b[0], b[1], zz)]
    F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(P_) - 1)]; K.mesh(f"ACV_road_{i}", V, F, road_m)
    for j, q in enumerate(P_):
        RP.append(q)
        if np.hypot(*q) < 620: STREETS.append((q, d[j]))
RP = np.array(RP); log("roads", len(RP), "streets", len(STREETS))

# ---------------------------------------------------------------- the town: low plain houses along its streets, all alike; one small tower
lime = photo_grey("ACV_house_lime", "white_plaster_02", "#8b8f89", "#b9bcb4", (.8, .96), .3); tl = Q.tiles(); flat = photo_grey("ACV_house_flat", "concrete_floor_worn_001", "#6f746f", "#9a9e97", (.8, .96), .2); HS, LAMPS = [], []
for n in range(5200):
    q, d = STREETS[rng.randrange(len(STREETS))]; s = rng.choice((-1, 1)); off = rng.uniform(9, 30); x, y = q[0] - d[1] * s * off, q[1] + d[0] * s * off; r = math.hypot(x, y)
    if len(HS) >= 330: break
    if r > 640 or rng.random() < (r / 640) ** 2 * .75 or np.min(np.hypot(RP[:, 0] - x, RP[:, 1] - y)) < 7.5 or any(math.hypot(x - a, y - b) < 13 for a, b in HS) or math.hypot(x - J["temple"][0], y - J["temple"][1]) < 45: continue
    HS.append((x, y)); L_, D_, h = rng.uniform(8, 15), rng.uniform(6, 9), rng.choice((3.2, 3.2, 3.4, 6.0)); yaw = math.atan2(d[1], d[0]) + rng.gauss(0, .06); zz = float(gz(x, y)[0]) - 1.0
    if rng.random() < .55: Q.tiled_range(f"ACV_h{n}", x, y, yaw, L_, D_, h + 1, rng.uniform(1.6, 2.3), lime, tl, zz)
    else: C.box(f"ACV_h{n}_b", (x, y, zz + h / 2 + .5), (L_, D_, h + 1), lime, .05, rot_z=yaw); C.box(f"ACV_h{n}_t", (x, y, zz + h + 1.15), (L_ + .7, D_ + .7, .3), flat, .03, rot_z=yaw)
    if rng.random() < .42: a = rng.uniform(0, 6.28); LAMPS.append((x + 8 * math.cos(a), y + 8 * math.sin(a), zz + 5.2))
tx, ty = J["temple"]; tz = float(gz(tx, ty)[0]); tw = photo_grey("ACV_temple", "white_plaster_02", "#8b8f89", "#b4b7af", (.8, .96), .3)
C.box("ACV_temple_wall", (tx, ty, tz + 2.2), (38, 30, 5.4), tw, .1); [C.box("ACV_temple_tier", (tx - 15, ty, tz + 5.5 + 1.75 * i), (6.4 - .72 * i, 9.2 - 1.05 * i, 1.8), tw, .12) for i in range(6)]
for i in range(0, len(STREETS), 9): q, d = STREETS[i]; LAMPS.append((q[0] - d[1] * 5, q[1] + d[0] * 5, float(gz(*q)[0]) + 6.5)) if math.hypot(*q) < 520 else None
bulb = emit("ACV_town_lamp", "#ff9a4a", 26.0); lm = bmesh.new()
for x, y, z in LAMPS: bmesh.ops.create_icosphere(lm, subdivisions=1, radius=1.05, matrix=Matrix.Translation((x, y, z)))      # every lamp the same size and strength
FB.new_obj("ACV_town_lamps", lm, [bulb]); log("houses", len(HS), "lamps", len(LAMPS))

# ---------------------------------------------------------------- the forest: thick on the slopes, thin on the town's fields
TP = C.tree_protos(); n = 1500000; dd = np.sqrt(nr.uniform(160 ** 2, 6600 ** 2, n)); aa = nr.uniform(-.42, .42, n); X = cx + fw.x * dd * np.cos(aa) + rt.x * dd * np.sin(aa); Y = cy + fw.y * dd * np.cos(aa) + rt.y * dd * np.sin(aa)
sl = np.hypot(Z(X + 90, Y) - Z(X - 90, Y), Z(X, Y + 90) - Z(X, Y - 90)) / 180; r = np.hypot(X, Y); fld = np.clip(1 - (r - 1000) / 600, 0, 1) * np.clip(1 - (sl - .20) / .14, 0, 1)      # 0 = forest, 1 = field
dens = np.clip(1.15 - dd / 5200, .28, 1) * (1 - .975 * fld) * np.clip(.72 + .55 * Q.fbm(X, Y, 260, 3, 6), .2, 1); keep = nr.random(n) < dens * .30; X, Y, dd, r = X[keep], Y[keep], dd[keep], r[keep]
from mathutils.kdtree import KDTree
kd = KDTree(len(RP) + len(HS)); [kd.insert((p[0], p[1], 0), i) for i, p in enumerate(list(RP) + HS)]; kd.balance(); ok = np.array([kd.find((x, y, 0))[2] > 15 for x, y in zip(X, Y)]); X, Y, dd = X[ok], Y[ok], dd[ok]
C.scatter("ACV_forest", TP, X.astype(np.float32), Y.astype(np.float32), nr.choice([0, 1, 2, 3, 4], len(X)).astype(np.int32), (nr.uniform(7, 11.5, len(X)) * (1 + dd / 12000)).astype(np.float32), nr.uniform(0, 6.283, len(X)).astype(np.float32), z=C.ground_z(FLD, X.astype(np.float32), Y.astype(np.float32)) - .5); log("trees", len(X))

# ---------------------------------------------------------------- dusk falls: the sky and the key go down together, the lamps come up, all in the same moment
bg = Q.sky((.10, .17, .19), (.42, .50, .50), .95, .30); C.light_ = None; ky = Q.sun(1.5, 24, 285, 14)
log("recolour", RC.recolour(subjects=[], warm=[], warm_emit=["ACV_town_lamp"], sat=.12, support_dim=.85, keep=["ACV_sun"])); P.grey_leaves(); RC.green_leaves(float(os.environ.get("GREEN", ".5")))
ems = Q.air([m for m in bpy.data.materials if m.name != "ACV_town_lamp"], 900, 9500, .84, (.27, .345, .35), .60)
le = [q for q in bulb.node_tree.nodes if q.type == "EMISSION"][0]; _o = [q for q in bulb.node_tree.nodes if q.type == "OUTPUT_MATERIAL"][0]; _s = _o.inputs[0].links[0].from_socket; _d = bulb.node_tree.nodes.new("ShaderNodeBsdfDiffuse"); _d.inputs[0].default_value = (.34, .36, .34, 1); _a = bulb.node_tree.nodes.new("ShaderNodeAddShader"); bulb.node_tree.links.new(_s, _a.inputs[0]); bulb.node_tree.links.new(_d.outputs[0], _a.inputs[1]); bulb.node_tree.links.new(_a.outputs[0], _o.inputs[0]); bulb.cycles.emission_sampling = "NONE"
for f, k in ((1, 1.0), (int(FRAMES * .85), .17), (FRAMES, .15)):
    bg.inputs[1].default_value = .95 * k; bg.inputs[1].keyframe_insert("default_value", frame=f); ky.data.energy = 1.5 * k; ky.data.keyframe_insert("energy", frame=f)
    for e in ems: e.inputs[1].default_value = .62 * k; e.inputs[1].keyframe_insert("default_value", frame=f)
for f, v in ((1, 0), (int(FRAMES * .16), 0), (int(FRAMES * .42), 9.0), (FRAMES, 9.0)): le.inputs[1].default_value = v; le.inputs[1].keyframe_insert("default_value", frame=f)
c0 = Vector((cx, cy, cz)) - rt * 34; c1 = Vector((cx, cy, cz)) + rt * 34; lk = Vector((0, 0, 945)) + rt * 90
C.camera_move("camA", tuple(c0), tuple(c1), tuple(lk), tuple(lk + rt * 25), 56, frames=FRAMES); bpy.data.cameras["camA"].clip_start = 2; bpy.data.cameras["camA"].clip_end = 20000
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "210", 1.0, log)
