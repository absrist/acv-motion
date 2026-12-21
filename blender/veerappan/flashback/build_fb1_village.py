"""Veerappan flashback 1, FB1-S05: Gopinatham in the 1960s, at dusk (Blender 5.3, PC, 2026-12-20).

  blender -b --factory-startup --python build_fb1_village.py -- <out.blend> [still.png] [samples]

Real place, checked on Google Maps (01 Research/Images/Flashback 1 refs (Gopinatham village)/fb1_gopinatham_*.png): a
village on flat land in a valley, forested hills close on the west, a small lake to the west, fields around it, the
Kaveri's rocky gorge about 3-4 km east (the Karnataka-Tamil Nadu border). 1960s: tiled (Mangalore) and thatched houses
with lime-washed or mud walls, front verandahs on posts, mud lanes, haystacks, a well, a parked bullock cart, tamarind
and coconut trees. No people (no faces); the lit doorways say people live here.
Look: Frame Rules 2026-12-20 19:00 (ambulance road colours; warm only from the village's own oil lamps; blue hour).
Layout idea from ChatGPT's FB1 board (top right): seen from a hillside through leaves, houses along a winding lane.
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb1_common as C
FB, AV, ms, RC = C.FB, C.AV, C.ms, C.RC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(C.HERE, "fb1_village_v1.blend")
STILL = argv[1] if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
rng = np.random.default_rng(1952); random.seed(1952)
log = lambda *a: print("[village]", *a, flush=True)

C.reset()
VIL = FB.VIL
tile = FB.photo_mat("ACV_house_tile", FB.pbr_paths("ACV_tile_mangalore_wet", VIL), (1.2, 1.2, 1), rough=(0.45, 0.8), bump=(0.7, 0.01), coat=(0.0, 0.3))
thatch = FB.photo_mat("ACV_house_thatch", FB.pbr_paths("ACV_thatch"), (1.2, 1.2, 1), rough=(0.6, 0.95), bump=(0.9, 0.02), coat=(0.0, 0.3))
lane_m = FB.photo_mat("ACV_mud_lane", FB.pbr_paths("ACV_mud_lane_wet", VIL), (3.0, 3.0, 1), rough=(0.6, 0.9), bump=(0.6, 0.01), coat=(0.0, 0.3))
wood = C.solid("ACV_wood_old", "#5c5b55", 0.75)
dark = C.solid("ACV_dark_opening", "#121514", 0.9, spec=0.1)
door_warm = C.emit("ACV_lamp_door_warm", "#ffb56b", 6.0)
tmp = bpy.data.materials.new("tmp")


def scan_mat(name, metres):
    """one Megascans material, made once on a throwaway plane, reused on every object (UVs in metres)"""
    pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres)
    bpy.data.objects.remove(pl); return m_


lime = scan_mat("Worn Painted Plaster Wall", (1.0, 1.0))


def darken(m_, g):
    N, L = m_.node_tree.nodes, m_.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if not B.inputs["Base Color"].links: return
    src = B.inputs["Base Color"].links[0].from_socket
    mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs[0].default_value = 1.0
    mm.inputs[7].default_value = (g, g, g, 1); L.new(src, mm.inputs[6]); L.new(mm.outputs[2], B.inputs["Base Color"])


darken(lime, 0.72)            # lime-wash weathered, a step under the white of the subject's light
mudw = scan_mat("Dry Mud Ground", (1.0, 1.0))
stone = scan_mat("River Bank Rocks", (1.0, 1.0))
fields_m = scan_mat("Dry Riverbed", (1.0, 1.0))

# ---------------------------------------------------------------- land: flat valley floor, hills west and north, the camera's slope south


def H(X, Y):
    nz = (np.sin(X * 0.011 + 1.3) * np.cos(Y * 0.009) + 0.6 * np.sin(X * 0.023 - Y * 0.017) + 0.35 * np.sin(X * 0.05 + Y * 0.041)) / 2.0
    north = np.clip((Y - 330) / 380, 0, 1) ** 1.1 * 85 + np.clip((Y - 900) / 380, 0, 1) * 130
    west = np.clip((-X - 160) / 380, 0, 1) ** 1.15 * 220
    south = np.clip((-Y - 75) / 110, 0, 1) ** 1.6 * 34
    rough = np.clip(np.maximum(np.maximum(north / 60, west / 50), south / 10), 0, 1)
    return north + west + south + nz * 48 * rough + nz * 0.25


ground, FIELD = C.terrain("ACV_land", -1100, 1100, -400, 1500, (220, 190), H, mudw)
ms.apply_surface(ground, "Dry Mud Ground", metres=(1.0, 1.0))
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])
log("land")

# ---------------------------------------------------------------- lanes (mud), fields
LANE = [(-14, -95), (-6, -60), (2, -30), (7, 0), (4, 30), (-6, 62), (-14, 95)]
LANE2 = [(7, 0), (30, 6), (55, 4), (85, 12)]


def lane_strip(name, pts, w):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); P = [Vector((x, y, 0)) for x, y in pts]
    dense = []
    for i in range(len(P) - 1):
        for t in np.linspace(0, 1, 12, endpoint=False):
            dense.append(P[i].lerp(P[i + 1], t))
    dense.append(P[-1]); L_, R_ = [], []
    for i, p in enumerate(dense):
        d = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0))
        ww = w * (1 + 0.15 * math.sin(i * 0.7))
        L_.append(bm.verts.new(p + n * ww / 2 + Vector((0, 0, 0.03)))); R_.append(bm.verts.new(p - n * ww / 2 + Vector((0, 0, 0.03))))
    for i in range(len(dense) - 1):
        f = bm.faces.new((L_[i], R_[i], R_[i + 1], L_[i + 1]))
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    return FB.new_obj(name, bm, [lane_m])


lane_strip("ACV_lane_main", LANE, 5.0); lane_strip("ACV_lane_east", LANE2, 4.0)
FIELDS = [(-70, -40, 50, 34, 0.15), (-62, 20, 44, 40, -0.1), (60, -45, 56, 38, 0.08), (75, 55, 60, 40, -0.2), (-40, 70, 40, 30, 0.3),
          (40, -85, 50, 26, 0.05), (110, 0, 40, 60, 0.0)]
for i, (fx, fy, fw, fd, rz) in enumerate(FIELDS):
    b = C.box(f"ACV_field_{i}", (fx, fy, 0.02), (fw, fd, 0.04), fields_m, 0.0, rot_z=rz)
    for s_ in (-1, 1):                                       # earth bunds around the field
        C.box(f"ACV_bund_{i}_{s_}", (fx + s_ * fw / 2 * math.cos(rz), fy + s_ * fw / 2 * math.sin(rz), 0.12), (0.5, fd, 0.24), mudw, 0.08, rot_z=rz)
log("lanes, fields")

# ---------------------------------------------------------------- houses
HOUSES = []


def house(i, x, y, yaw, w, d, h, roof, lit=False, walls="lime"):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z")
    wm = lime if walls == "lime" else mudw
    b = C.box(f"ACV_house_{i:02d}_walls", (x, y, h / 2), (w, d, h), wm, 0.03, rot_z=yaw); C.uv_metres(b)
    C.box(f"ACV_house_{i:02d}_plinth", M @ Vector((0, -0.4, 0.15)), (w + 0.6, d + 1.6, 0.3), stone if i % 3 else mudw, 0.04, rot_z=yaw)
    fr = M @ Vector((-w * 0.18, -d / 2 - 0.02, 0.95))           # the door faces the lane (local -y)
    C.box(f"ACV_house_{i:02d}_door", fr, (0.85, 0.05, 1.85), door_warm if lit else dark, 0.0, rot_z=yaw)
    for wx in (w * 0.22,):
        C.box(f"ACV_house_{i:02d}_window", M @ Vector((wx, -d / 2 - 0.02, 1.35)), (0.6, 0.05, 0.55), door_warm if (lit and i % 2) else dark, 0.0, rot_z=yaw)
    if lit:
        li = bpy.data.lights.new(f"ACV_oil_lamp_{i:02d}", "POINT"); li.energy = 70; li.color = (1.0, 0.62, 0.28); li.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(f"ACV_oil_lamp_{i:02d}", li); C.col().objects.link(lo); lo.location = M @ Vector((-w * 0.18, -d / 2 - 0.35, 1.2))
    # gable roof, ridge along local x, front eave deeper (the verandah) on two posts
    rise = 1.1 if roof == "tile" else 1.6; ovf, ovb, ovs = 1.5, 0.5, 0.35
    rm = tile if roof == "tile" else thatch
    for s_ in (-1, 1):
        ov = ovf if s_ < 0 else ovb
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        x0, x1 = -w / 2 - ovs, w / 2 + ovs; yo = s_ * (d / 2 + ov); zo = h + rise - rise * (d / 2 + ov) / (d / 2)
        pts = [(x0, 0, h + rise), (x1, 0, h + rise), (x1, yo, zo), (x0, yo, zo)]
        vs = [bm.verts.new(M @ Vector(p)) for p in pts]; f = bm.faces.new(vs if s_ < 0 else vs[::-1])
        for lp, (u, v) in zip(f.loops, ((0, 0), (w, 0), (w, abs(yo) * 1.2), (0, abs(yo) * 1.2))): lp[uvl].uv = (u, v)
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.07 if roof == "tile" else 0.22)
        FB.bevel(FB.new_obj(f"ACV_house_{i:02d}_roof_{s_:+d}", bm, [rm]), 0.012)
    for s_ in (-1, 1):                                           # gable triangles
        bm = bmesh.new()
        vs = [bm.verts.new(M @ Vector(p)) for p in ((s_ * w / 2, -d / 2, h), (s_ * w / 2, d / 2, h), (s_ * w / 2, 0, h + rise - 0.03))]
        bm.faces.new(vs if s_ > 0 else vs[::-1]); g_ = FB.new_obj(f"ACV_house_{i:02d}_gable_{s_:+d}", bm, [wm]); C.uv_metres(g_)
    zf = h + rise - rise * (d / 2 + ovf) / (d / 2)
    for px in (-w / 2 + 0.3, w / 2 - 0.3):
        C.cyl(f"ACV_house_{i:02d}_post_{px:+.1f}", M @ Vector((px, -d / 2 - ovf + 0.25, 0.3)), M @ Vector((px, -d / 2 - ovf + 0.25, zf + 0.05)), 0.07, wood, seg=8)
    HOUSES.append((x, y, max(w, d)))


hi = 0
def along(pts, step, side, off, start=0.0):
    out = []; acc = start
    for a, b in zip(pts[:-1], pts[1:]):
        A, B = Vector((*a, 0)), Vector((*b, 0)); L = (B - A).length; d = (B - A) / L; n = Vector((-d.y, d.x, 0))
        while acc < L:
            p = A + d * acc + n * side * off; out.append((p.x, p.y, math.atan2(-side * n.y, -side * n.x) + math.pi / 2, d)); acc += step * random.uniform(0.8, 1.25)
        acc -= L
    return out


LIT = {2, 5, 9, 13, 17, 22, 27, 31}
for side in (1, -1):
    for (x, y, yaw, d) in along(LANE, 11.0, side, 8.0, start=4.0 if side > 0 else 9.0):
        if random.random() < 0.12: continue
        w, dd = random.uniform(5.5, 8.0), random.uniform(4.2, 5.6)
        p = Vector((x, y, 0)) + Vector((-math.sin(yaw), math.cos(yaw), 0)) * random.uniform(0, 2.0)
        house(hi, p.x, p.y, yaw + random.uniform(-0.08, 0.08), w, dd, random.uniform(2.3, 2.8),
              "tile" if random.random() < 0.6 else "thatch", lit=hi in LIT, walls="lime" if random.random() < 0.65 else "mud"); hi += 1
for side in (1, -1):
    for (x, y, yaw, d) in along(LANE2, 12.0, side, 7.5, start=16.0):
        w, dd = random.uniform(5.5, 7.5), random.uniform(4.2, 5.4)
        house(hi, x, y, yaw + random.uniform(-0.08, 0.08), w, dd, random.uniform(2.3, 2.7), "tile" if random.random() < 0.5 else "thatch",
              lit=hi in LIT, walls="lime" if random.random() < 0.6 else "mud"); hi += 1
log("houses", hi)

# ---------------------------------------------------------------- haystacks, a well, a bullock cart, low stone walls
hay = FB.photo_mat("ACV_hay", FB.pbr_paths("ACV_thatch"), (0.8, 0.8, 1), rough=(0.7, 0.95), bump=(1.0, 0.02), coat=(0.0, 0.3), gain=0.55)
for k in range(9):
    a = random.uniform(0, 6.28); r = random.uniform(20, 46); x, y = 30 * math.cos(a) + 18, 40 * math.sin(a) - 6
    if any(math.hypot(x - hx, y - hy) < hs + 1.5 for hx, hy, hs in HOUSES): continue
    h_ = random.uniform(3.2, 4.4); r_ = random.uniform(1.6, 2.1)
    C.cyl(f"ACV_haystack_{k}_base", (x, y, 0), (x, y, h_ * 0.5), r_ * 0.9, hay, seg=14, r2=r_ * 1.1)
    C.cyl(f"ACV_haystack_{k}_top", (x, y, h_ * 0.5), (x, y, h_), r_ * 1.1, hay, seg=14, r2=0.3)
    C.cyl(f"ACV_haystack_{k}_pole", (x, y, h_ - 0.2), (x, y, h_ + 0.6), 0.04, wood, seg=6)
wx, wy = 16.0, -16.0
C.cyl("ACV_well_ring", (wx, wy, 0), (wx, wy, 0.85), 1.3, stone, seg=24)
C.cyl("ACV_well_water", (wx, wy, 0.5), (wx, wy, 0.86), 1.05, dark, seg=24)
for s_ in (-1, 1): C.cyl(f"ACV_well_post_{s_}", (wx + s_ * 1.15, wy, 0.8), (wx + s_ * 1.15, wy, 2.6), 0.08, wood, seg=8)
C.cyl("ACV_well_beam", (wx - 1.3, wy, 2.55), (wx + 1.3, wy, 2.55), 0.07, wood, seg=8)
cx, cy, cyaw = -3.5, -22.0, 1.3                              # a bullock cart parked by the lane, pole resting on a stone
Mc = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(cyaw, 4, "Z")
for s_ in (-1, 1):
    wc = Mc @ Vector((0, s_ * 0.85, 0.72))
    w_ = C.cyl(f"ACV_cart_wheel_{s_}", wc - (Mc.to_3x3() @ Vector((0, 0.06, 0))), wc + (Mc.to_3x3() @ Vector((0, 0.06, 0))), 0.72, wood, seg=20)
    w_.modifiers.new("hole", "WIREFRAME").thickness = 0.06
bed = C.box("ACV_cart_bed", Mc @ Vector((-0.4, 0, 1.0)), (2.4, 1.3, 0.12), wood, 0.02, rot_z=cyaw)
C.cyl("ACV_cart_axle", Mc @ Vector((0, -1.0, 0.72)), Mc @ Vector((0, 1.0, 0.72)), 0.05, wood, seg=8)
C.cyl("ACV_cart_pole", Mc @ Vector((0.8, 0, 0.95)), Mc @ Vector((3.6, 0, 0.25)), 0.06, wood, seg=8)
for s_ in (-1, 1): C.box(f"ACV_cart_side_{s_}", Mc @ Vector((-0.4, s_ * 0.62, 1.3)), (2.4, 0.06, 0.5), wood, 0.01, rot_z=cyaw)
log("props")

# ---------------------------------------------------------------- trees: tamarind and neem in the village, dense forest on the hills, palms
TP = C.tree_protos()
CAM = dict(loc=(-26.0, -78.0, 15.0), look=(6.0, 60.0, 12.5), lens=35.0)
TX, TY, TZ, TK, TS = [], [], [], [], []


def free(x, y, r):
    return not any(math.hypot(x - hx, y - hy) < hs * 0.6 + r for hx, hy, hs in HOUSES)


for _ in range(70):                                           # village trees between the houses (tamarind, neem)
    x, y = random.uniform(-80, 100), random.uniform(-70, 110)
    if not free(x, y, 5.0) or min(math.hypot(x - lx, y - ly) for lx, ly in LANE + LANE2) < 7: continue
    s_ = random.uniform(7.0, 11.5); TX.append(x); TY.append(y); TZ.append(0.0); TK.append(random.choice((0, 0, 2, 4, 1))); TS.append(s_)
pts = rng.uniform((-1100, -400), (1100, 1500), (60000, 2))
hz_ = C.ground_z(FIELD, pts[:, 0], pts[:, 1])
for (x, y), z in zip(pts, hz_):                                # hill forest: dense where the land rises
    if z < 3.0 and not (y < -80) and not (y > 150 and random.random() < 0.35): continue
    v = Vector((x - CAM["loc"][0], y - CAM["loc"][1], 0)); dv = Vector((CAM["look"][0] - CAM["loc"][0], CAM["look"][1] - CAM["loc"][1], 0))
    if v.length < 30 or (v.length < 190 and v.angle(dv, 0) < math.radians(34)): continue      # keep the view down to the village open
    if random.random() > min(1.0, 0.25 + z / 60): continue
    TX.append(x); TY.append(y); TZ.append(z - 0.3); TK.append(random.choice((0, 1, 2, 3, 3, 4))); TS.append(random.uniform(8.0, 15.0))
for _ in range(500):                                          # field-edge scrub
    x, y = random.uniform(-150, 180), random.uniform(-100, 140)
    if not free(x, y, 2.0): continue
    TX.append(x); TY.append(y); TZ.append(float(gz(x, y))); TK.append(5); TS.append(random.uniform(1.2, 3.0))
# foreground: a tree on the camera's hillside, its leaves framing the top-left of the frame (seen through leaves)
C.scatter("ACV_trees", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32), np.array(TS, np.float32),
          rng.uniform(0, 6.283, len(TX)).astype(np.float32), z=np.array(TZ, np.float32))
log("trees", len(TX))
frond_m = C.solid("ACV_palm_frond", "#5d6359", 0.6); trunk_m = FB.photo_mat("ACV_palm_trunk", FB.pbr_paths("ACV_bark_tamarind", VIL), (0.6, 0.6, 1.2), coords="BOX", rough=(0.6, 0.9), bump=(0.6, 0.008), coat=(0.0, 0.3))
for k in range(9):                                            # coconut palms by the houses
    x, y = random.uniform(-60, 80), random.uniform(-80, 80)
    if not free(x, y, 2.0): continue
    hgt = random.uniform(9, 14); lean = Vector((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 1)).normalized()
    base = Vector((x, y, 0)); top = base + lean * hgt
    C.cyl(f"ACV_palm_{k}_trunk", base, top, 0.2, trunk_m, seg=8, r2=0.14)
    for f in range(15):
        a = f * 2 * math.pi / 15 + random.uniform(-0.2, 0.2); Lf = random.uniform(3.6, 4.6)
        bm = bmesh.new(); prev = None
        for t in np.linspace(0, 1, 7):
            c_ = top + Vector((math.cos(a) * Lf * t, math.sin(a) * Lf * t, 0.7 * t - 2.9 * t * t))
            hw = 0.26 * math.sin(math.pi * min(1.0, t * 1.1 + 0.05))
            n = Vector((-math.sin(a), math.cos(a), 0)) * hw
            row = (bm.verts.new(c_ + n), bm.verts.new(c_ - n))
            if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]))
            prev = row
        FB.new_obj(f"ACV_palm_{k}_frond_{f}", bm, [frond_m])
log("palms")

# ---------------------------------------------------------------- light (blue hour), colours, camera
C.light("dusk", key_energy=3.6, key_rot=(70, 0, -50), world_strength=1.3, haze=((0, 500, 60), (2400, 1900, 140), 0.0019))
log("recolour", RC.recolour(subjects=["ACV_house_tile", "ACV_house_thatch", "ACV_lamp_door"], warm=["ACV_oil_lamp"], warm_emit=["ACV_lamp_door"],
                            keep=["ACV_key", "ACV_beam_haze"]))
# real camera move (user, 2026-12-21: cinematic push, aerial looks): a crane that starts low behind the hillside leaves,
# rises over them and eases in toward the lit doorways; focus stays on the village. FB1_FRAMES (default 384 = 16 s).
FRAMES = int(os.environ.get("FB1_FRAMES", "384"))
C.camera_move("camA", (-27.0, -80.0, 11.5), (-21.0, -66.0, 19.0), (6.0, 60.0, 11.0), (9.0, 45.0, 6.0), CAM["lens"],
              focus=(4.0, 0.0, 2.0), fstop=4.0, frames=FRAMES)
C.finish(OUTB, STILL, SAMPLES, exposure=1.0, log=log)
