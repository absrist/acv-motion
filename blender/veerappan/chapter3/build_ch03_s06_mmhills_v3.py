"""v3: the pale field right of the temple calmed (ground_v2.png).
v2 (24 Dec, the PC's note): real ground (prep_mmhills_ground_v1.py) with the roads worn into it, dark tiled and flat roofs, 4 matte wall greys, trees between the houses and along the field edges, relief on the far ridges.
CH03_S06_mmhills: M.M. Hills from far, dusk to night (Mac, 2026-12-24). The REAL land (AWS Terrarium z13) and the real roads (OpenStreetMap, checked against Google Maps 24 Dec): prep_mmhills_data_v1.py.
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
g, FLD = C.terrain("ACV_land", -5200, 9500, -9000, 9000, (700, 860), lambda X, Y: Z(X, Y) + 5 * Q.fbm(X, Y, 120, 3, 2) + np.clip((np.hypot(X, Y) - 3600) / 1600, 0, 1) * (190 * (Q.fbm(X, Y, 1150, 6, 12, True) - .55)), land_m)
gz = lambda x, y: C.ground_z(FLD, np.atleast_1d(np.asarray(x, np.float32)), np.atleast_1d(np.asarray(y, np.float32)))
gm = land_m.node_tree; N_, L_n = gm.nodes, gm.links; bs = next(n for n in N_ if n.type == "BSDF_PRINCIPLED"); old = bs.inputs["Base Color"].links[0].from_socket; ge = N_.new("ShaderNodeNewGeometry"); mp = N_.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 4000, 1 / 4000, 0); mp.inputs["Location"].default_value = (.5, .5, 0); L_n.new(ge.outputs["Position"], mp.inputs["Vector"])
def pic(n, nc):
    t = N_.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(D, n)); t.extension = "CLIP"; L_n.new(mp.outputs[0], t.inputs["Vector"])
    if nc: t.image.colorspace_settings.name = "Non-Color"
    return t.outputs["Color"]
mot = N_.new("ShaderNodeTexNoise"); mot.inputs["Scale"].default_value = .011; mot.inputs["Detail"].default_value = 9; mot.inputs["Roughness"].default_value = .72; L_n.new(ge.outputs["Position"], mot.inputs["Vector"]); mr_ = N_.new("ShaderNodeMapRange"); mr_.inputs[1].default_value = .36; mr_.inputs[2].default_value = .64; mr_.inputs[3].default_value = .16; mr_.inputs[4].default_value = 1.5; L_n.new(mot.outputs["Fac"], mr_.inputs[0])
fl_ = N_.new("ShaderNodeMix"); fl_.data_type = "RGBA"; fl_.blend_type = "MULTIPLY"; fl_.inputs[0].default_value = 1; L_n.new(old, fl_.inputs[6]); L_n.new(mr_.outputs[0], fl_.inputs[7])      # the far slopes: patches of forest and open rock
mx_ = N_.new("ShaderNodeMix"); mx_.data_type = "RGBA"; L_n.new(pic("ground_mask_v2.png", True), mx_.inputs[0]); L_n.new(fl_.outputs[2], mx_.inputs[6]); L_n.new(pic("ground_v2.png", False), mx_.inputs[7]); L_n.new(mx_.outputs[2], bs.inputs["Base Color"])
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
    F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(P_) - 1)]
    if np.hypot(*P_.T).min() > 1950: K.mesh(f"ACV_road_{i}", V, F, road_m)                      # nearer than that the road is part of the ground picture
    for j, q in enumerate(P_):
        RP.append(q)
        if np.hypot(*q) < 620: STREETS.append((q, d[j]))
RP = np.array(RP); log("roads", len(RP), "streets", len(STREETS))

# ---------------------------------------------------------------- the town: low plain houses along its streets, all alike; one small tower
WALLS = [photo_grey(f"ACV_house_wall_{i}", "white_plaster_02", a, b, (.9, .98), .3) for i, (a, b) in enumerate((("#85877f", "#a2a49a"), ("#6e716b", "#8a8d85"), ("#93958b", "#aeb0a5"), ("#61645f", "#7b7e77")))]; ROOFS = [photo_grey(f"ACV_house_roof_{i}", "concrete_floor_worn_001", a, b, (.9, .98), .35) for i, (a, b) in enumerate((("#454843", "#62655e"), ("#54564e", "#73756b"), ("#3a3e3d", "#545958")))]; flat = photo_grey("ACV_house_flat", "concrete_floor_worn_001", "#474b47", "#666a64", (.9, .98), .2); HS, LAMPS = [], []
for n in range(5200):
    q, d = STREETS[rng.randrange(len(STREETS))]; s = rng.choice((-1, 1)); off = rng.uniform(9, 30); x, y = q[0] - d[1] * s * off, q[1] + d[0] * s * off; r = math.hypot(x, y)
    if len(HS) >= 330: break
    if r > 640 or rng.random() < (r / 640) ** 2 * .75 or np.min(np.hypot(RP[:, 0] - x, RP[:, 1] - y)) < 7.5 or any(math.hypot(x - a, y - b) < 13 for a, b in HS) or math.hypot(x - J["temple"][0], y - J["temple"][1]) < 45: continue
    HS.append((x, y)); L_, D_, h = rng.uniform(8, 15), rng.uniform(6, 9), rng.choice((3.2, 3.2, 3.4, 6.0)); yaw = math.atan2(d[1], d[0]) + rng.gauss(0, .06); zz = float(gz(x, y)[0]) - 1.0
    lime = WALLS[nr.integers(4)]
    if rng.random() < .55 or n % 3: Q.tiled_range(f"ACV_h{n}", x, y, yaw, L_, D_, min(h, 3.6) + 1, rng.uniform(1.9, 2.7), lime, ROOFS[nr.integers(3)], zz)
    else: C.box(f"ACV_h{n}_b", (x, y, zz + h / 2 + .5), (L_, D_, h + 1), lime, .05, rot_z=yaw); C.box(f"ACV_h{n}_t", (x, y, zz + h + 1.15), (L_ + .7, D_ + .7, .3), flat, .03, rot_z=yaw)
    if rng.random() < .42: a = rng.uniform(0, 6.28); LAMPS.append((x + 8 * math.cos(a), y + 8 * math.sin(a), zz + 5.2))
tx, ty = J["temple"]; tz = float(gz(tx, ty)[0]); tw = photo_grey("ACV_temple", "white_plaster_02", "#666a64", "#84877f", (.9, .98), .3)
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
kq = 26000; ex, ey = nr.uniform(-1250, 1250, kq), nr.uniform(-1250, 1250, kq); im_ = bpy.data.images.load(os.path.join(D, "ground_v2.png"), check_existing=True); sz = im_.size[0]; pxs = np.empty(sz * sz * 4, np.float32); im_.pixels.foreach_get(pxs); pxs = pxs.reshape(sz, sz, 4)[..., 1]
dk = pxs[np.clip(((ey / 4000 + .5) * sz).astype(int), 0, sz - 1), np.clip(((ex / 4000 + .5) * sz).astype(int), 0, sz - 1)]; er = np.hypot(ex, ey); town = nr.random(kq) < np.where(dk < .215, .60, .03) + .10 * (er < 620); del pxs              # trees stand on the dark field edges, and between the houses
FX, FY = X, Y; nT = int(town.sum()); X = np.concatenate([X, ex[town]]); Y = np.concatenate([Y, ey[town]]); dd = np.concatenate([dd, np.hypot(ex[town] - cx, ey[town] - cy)]); small = np.concatenate([np.zeros(len(FX), bool), np.ones(nT, bool)])
kd = KDTree(len(RP) + len(HS)); [kd.insert((p[0], p[1], 0), i) for i, p in enumerate(list(RP) + HS)]; kd.balance(); ok = np.array([kd.find((x, y, 0))[2] > (8 if s_ else 15) for x, y, s_ in zip(X, Y, small)]); X, Y, dd, small = X[ok], Y[ok], dd[ok], small[ok]; log('town trees', int(small.sum()))
C.scatter("ACV_forest", TP, X.astype(np.float32), Y.astype(np.float32), nr.choice([0, 1, 2, 3, 4], len(X)).astype(np.int32), (np.where(small, nr.uniform(3.2, 8.5, len(X)), nr.uniform(7, 11.5, len(X))) * (1 + dd / 12000)).astype(np.float32), nr.uniform(0, 6.283, len(X)).astype(np.float32), z=C.ground_z(FLD, X.astype(np.float32), Y.astype(np.float32)) - .5); log("trees", len(X))

# ---------------------------------------------------------------- dusk falls: the sky and the key go down together, the lamps come up, all in the same moment
bg = Q.sky((.10, .17, .19), (.42, .50, .50), .95, .30); C.light_ = None; ky = Q.sun(1.5, 24, 285, 14)
log("recolour", RC.recolour(subjects=[], warm=[], warm_emit=["ACV_town_lamp"], sat=.12, support_dim=.85, keep=["ACV_sun"])); P.grey_leaves(); RC.green_leaves(float(os.environ.get("GREEN", ".5")))
ems = Q.air([m for m in bpy.data.materials if m.name != "ACV_town_lamp"], 900, 9500, .60, (.27, .345, .35), .60)
le = [q for q in bulb.node_tree.nodes if q.type == "EMISSION"][0]; _o = [q for q in bulb.node_tree.nodes if q.type == "OUTPUT_MATERIAL"][0]; _s = _o.inputs[0].links[0].from_socket; _d = bulb.node_tree.nodes.new("ShaderNodeBsdfDiffuse"); _d.inputs[0].default_value = (.34, .36, .34, 1); _a = bulb.node_tree.nodes.new("ShaderNodeAddShader"); bulb.node_tree.links.new(_s, _a.inputs[0]); bulb.node_tree.links.new(_d.outputs[0], _a.inputs[1]); bulb.node_tree.links.new(_a.outputs[0], _o.inputs[0]); bulb.cycles.emission_sampling = "NONE"
for f, k in ((1, 1.0), (int(FRAMES * .85), .17), (FRAMES, .15)):
    bg.inputs[1].default_value = .95 * k; bg.inputs[1].keyframe_insert("default_value", frame=f); ky.data.energy = 1.5 * k; ky.data.keyframe_insert("energy", frame=f)
    for e in ems: e.inputs[1].default_value = .62 * k; e.inputs[1].keyframe_insert("default_value", frame=f)
for f, v in ((1, 0), (int(FRAMES * .16), 0), (int(FRAMES * .42), 9.0), (FRAMES, 9.0)): le.inputs[1].default_value = v; le.inputs[1].keyframe_insert("default_value", frame=f)
c0 = Vector((cx, cy, cz)) - rt * 34; c1 = Vector((cx, cy, cz)) + rt * 34; lk = Vector((0, 0, 945)) + rt * 90
C.camera_move("camA", tuple(c0), tuple(c1), tuple(lk), tuple(lk + rt * 25), 56, frames=FRAMES); bpy.data.cameras["camA"].clip_start = 2; bpy.data.cameras["camA"].clip_end = 20000
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "210", 1.0, log)
