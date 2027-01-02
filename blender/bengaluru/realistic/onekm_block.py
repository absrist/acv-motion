# Shot 4.4, one kilometre of 100 Feet Road, Indiranagar, with exactly 900 vehicles (run inside build_ulsoor.py, UL_PLACE=onekm).
# The mix is the one of our first 4.4 (Project Notes): 612 two-wheelers (68 %), 177 cars, 60 autos, 25 cabs, 10 buses, 16 lorries.
import sys as _sys
NL, LOAD, KML = int(os.environ.get("UL_LANES", "3")), float(os.environ.get("UL_LOAD", "1")), os.environ.get("UL_KMLINE", "1") == "1"; BUNCH = float(os.environ.get("UL_BUNCH", "1"))      # 1 = thickest at 250 and 750 m, -1 = thickest at the ends and the middle
# 4.4 = the defaults (3 lanes a side, load 1 = exactly 900). 4.9 = UL_KMLINE=0 UL_BUNCH=.6 and: full UL_LOAD=1.8 | widened UL_LANES=4 UL_LOAD=.7 UL_BUNCH=.2 | full again UL_LANES=4 UL_LOAD=2.4
_sys.path.insert(0, ST); import vehicle_kit as VK
_d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ROADLINE, axis=0), axis=1))]; KM0 = 12.0; assert _d[-1] > 1012, _d[-1]
_s = np.arange(0, _d[-1], 4.0); _c = np.c_[np.interp(_s, _d, ROADLINE[:, 0]), np.interp(_s, _d, ROADLINE[:, 1])]; _z = land(_c[:, 0], _c[:, 1]); _z = np.convolve(np.pad(_z, 20, mode="edge"), np.ones(41) / 41, "valid") + .45
def at(s, off):
    """place on the road: s metres from the south end, off metres to the right (east)"""
    s = np.asarray(s, float); x, y, z = (np.interp(s, _s, q) for q in (_c[:, 0], _c[:, 1], _z)); tx, ty = np.interp(s + 2, _s, _c[:, 0]) - np.interp(s - 2, _s, _c[:, 0]), np.interp(s + 2, _s, _c[:, 1]) - np.interp(s - 2, _s, _c[:, 1]); n_ = np.hypot(tx, ty) + 1e-9; tx, ty = tx / n_, ty / n_; return x + ty * off, y - tx * off, z, np.arctan2(ty, tx)
def strip(name, o0, o1, dz, mat_, s0=0., s1=None):
    s = np.linspace(s0, s1 or _s[-1], max(2, int(((s1 or _s[-1]) - s0) / 4))); a, b = at(s, o0), at(s, o1); n_ = len(s); i = np.arange(n_ - 1); return mesh(name, np.concatenate([np.c_[a[0], a[1], a[2] + dz], np.c_[b[0], b[1], b[2] + dz]]), np.c_[i, i + n_, i + n_ + 1, i + 1], [mat_])
def flat(name, hexs, rough=.8, emit=0.):
    g = NT(name); nz = g.noise(.8, 6); g.set(g.p.inputs["Base Color"], g.mix(.35, lin(hexs), g.ramp(nz, [(.3, "#6A665E"), (.7, "#FFFFFF")]), "MULTIPLY")); g.p.inputs["Roughness"].default_value = rough; g.p.inputs["Emission Color"].default_value = lin(hexs); g.p.inputs["Emission Strength"].default_value = emit; return g.m
ASPH = ROAD; PAVE = flat("UL_pave", "#B9B1A3"); KERB = flat("UL_kerb", "#D9D4C8"); PAINT = flat("UL_paint", "#F3F0E6", .6); MARK = flat("UL_mark", "#C8613A", .5, 1.6); POLE = flat("UL_pole", "#6B6E70", .45)
W0, W1 = .9, .9 + 3.5 * NL                          # one carriageway: from the median to the kerb, 3 lanes of 3.5 m
for sg in (-1, 1):
    strip(f"UL_lane_{sg}", *sorted((sg * W0, sg * W1)), .0, ASPH); strip(f"UL_foot_{sg}", *sorted((sg * (W1 + .2), sg * (15.2 if NL == 3 else 15.5))), .17, PAVE); strip(f"UL_kerb_{sg}", *sorted((sg * (W1 - .02), sg * (W1 + .25))), .175, KERB)
    for e_ in (W0 + .25, W1 - .3): strip(f"UL_edge_{sg}_{e_}", sg * e_ - .07, sg * e_ + .07, .0012, PAINT)
strip("UL_median", -W0, W0, .24, KERB); strip("UL_median_soil", -W0 + .25, W0 - .25, .2425, GRASS)
def skirt(name, off, z0, z1, mats, step=.75):      # the upright face of a kerb, in painted stones (3 Jan 2027: before, one looked under the pavement into a black gap)
    s = np.arange(0, _s[-1], step); p = at(s, off); n_ = len(s); i = np.arange(n_ - 1); o = mesh(name, np.concatenate([np.c_[p[0], p[1], p[2] + z0], np.c_[p[0], p[1], p[2] + z1]]), np.c_[i, i + 1, i + n_ + 1, i + n_], mats); o = o or bpy.data.objects[name]; o.data.polygons.foreach_set("material_index", (i % len(mats)).astype(np.int32)); return o
KBLK, KWHT, KYEL = flat("UL_kerb_black", "#26282A", .7), flat("UL_kerb_white", "#E4E0D4", .7), flat("UL_kerb_yellow", "#D9A92B", .7)
for sg in (-1, 1): skirt(f"UL_medianface_{sg}", sg * W0, -.06, .24, [KBLK, KYEL]); skirt(f"UL_kerbface_{sg}", sg * (W1 - .02), -.06, .175, [KBLK, KWHT]); skirt(f"UL_footface_{sg}", sg * (15.2 if NL == 3 else 15.5), -1.2, .17, [PAVE], 4.)
V, Fq = [], []
for sg in (-1, 1):
    for ln in range(1, NL):
        for s0 in np.arange(2, _s[-1] - 4, 9.0):
            o_ = sg * (W0 + 3.5 * ln); k = len(V); a, b, c, d_ = (at(s0 + q, o_ + w) for q, w in ((0, -.07), (0, .07), (3, .07), (3, -.07))); V += [(float(q[0]), float(q[1]), float(q[2]) + .0012) for q in (a, b, c, d_)]; Fq.append((k, k + 1, k + 2, k + 3))
mesh("UL_lane_marks", np.array(V), np.array(Fq), [PAINT])
for s0 in (KM0, KM0 + 1000) if KML else (): strip(f"UL_km_line_{int(s0)}", -W1, W1, .03, MARK, s0 - .9, s0 + .9)
# ---- the 900 ----
KINDS = {"scooter": 337, "motorbike": 275, "hatchback": 92, "sedan": 62, "suv": 48, "auto": 60, "bus": 10, "truck": 16}; assert sum(KINDS.values()) == 900 and KINDS["scooter"] + KINDS["motorbike"] == 612
KINDS = {k: round(v * LOAD) for k, v in KINDS.items()}
LEN = {"scooter": 1.6, "motorbike": 1.9, "hatchback": 3.7, "sedan": 4.5, "suv": 4.8, "auto": 2.65, "bus": 10.4, "truck": 6.0}; vr = np.random.default_rng(44); P = {k: [] for k in KINDS}
big = [k for k in KINDS for _ in range(KINDS[k]) if k not in ("scooter", "motorbike")]; two = [k for k in KINDS for _ in range(KINDS[k]) if k in ("scooter", "motorbike")]; vr.shuffle(big); vr.shuffle(two); big.sort(key=lambda k: 0)
def lay(rows, sg, off):
    """rows of [(kind, side shift)], spread over the kilometre: bunched towards the 2 signals, never touching"""
    L_ = np.array([max(LEN[k] for k, _ in r_) for r_ in rows]); g_ = vr.gamma(1.5, 1.0, len(rows) + 1); room = 1000 - 1.5 - L_.sum() - 1.0 * len(rows); assert room > 0; g_ = g_ / g_.sum() * room; pos = np.cumsum(np.r_[0, L_[:-1] + 1.0]) + np.cumsum(g_[:-1]) + L_ / 2 + .5
    u = pos / 1000; pos2 = 1000 * (u + .035 * BUNCH * np.sin(4 * math.pi * u)); order = np.argsort(pos2); pos2 = pos2[order]; L2 = L_[order]; rw = [rows[i] for i in order]; pos2[0] = max(pos2[0], L2[0] / 2 + .5)
    for i in range(1, len(pos2)): pos2[i] = max(pos2[i], pos2[i - 1] + (L2[i] + L2[i - 1]) / 2 + .7)
    ov = pos2[-1] + L2[-1] / 2 - 999.5
    if ov > 0: pos2[-1] -= ov; [pos2.__setitem__(i, min(pos2[i], pos2[i + 1] - (L2[i] + L2[i + 1]) / 2 - .7)) for i in range(len(pos2) - 2, -1, -1)]
    assert pos2[0] - L2[0] / 2 > 0, pos2[0]
    for s_, r_ in zip(pos2, rw):
        for k, sh in r_:
            s1 = KM0 + s_ if sg < 0 else KM0 + 1000 - s_; x, y, z, a = at(s1 + (0 if k in ("bus", "truck") else 0), sg * (off + sh)); P[k].append((float(x), float(y), float(z) + .01, 1.0, float(a) + (0 if sg < 0 else math.pi) + vr.normal(0, .015)))
lanes = [(sg, ln) for sg in (-1, 1) for ln in range(NL)]; n6 = 2 * NL; nb_ = [len(big) // n6 + (i < len(big) % n6) for i in range(n6)]; q52 = round(52 * LOAD * 6 / n6); split = (2 * NL - 2) * q52; twl = two[:split]; twr = two[split:]; i0 = j0 = 0
for (sg, ln), n_ in zip(lanes, nb_):
    rows = [[(k, vr.normal(0, .12))] for k in big[i0:i0 + n_]]; i0 += n_; m_ = len(twr) // n6 + (lanes.index((sg, ln)) < len(twr) % n6); mine = twr[j0:j0 + m_]; j0 += m_
    while mine:
        q = min(len(mine), int(vr.choice([1, 2, 3], p=[.35, .4, .25]))); sh = {1: [vr.uniform(-.9, .9)], 2: [-.62, .62], 3: [-1.08, 0, 1.08]}[q]; rows.append([(k, s_ + vr.normal(0, .06)) for k, s_ in zip(mine[:q], sh)]); mine = mine[q:]
    vr.shuffle(rows); lay(rows, sg, W0 + 1.75 + 3.5 * ln)
for i, (sg, ln) in enumerate([(sg, ln) for sg in (-1, 1) for ln in range(1, NL)]): lay([[(k, 0.0)] for k in twl[i * q52:(i + 1) * q52]], sg, W0 + 3.5 * ln)      # riders who slip between the lanes
n_all = {k: len(v) for k, v in P.items()}; assert n_all == KINDS, n_all; log("VEHICLES", sum(n_all.values()), n_all)
def body(name, stops, rough):
    g = NT(name); g.set(g.p.inputs["Base Color"], g.ramp(g.n("ObjectInfo").outputs["Random"], stops)); g.p.inputs["Roughness"].default_value = rough; g.p.inputs["Coat Weight"].default_value = .5; g.p.inputs["Coat Roughness"].default_value = .08; return g.m
RED = body("UL_two_wheeler", [(0, "#C9281E"), (1, "#E23D2C")], .38); CAR = body("UL_car", [(0, "#F4F2EC"), (.45, "#DEDCD6"), (.7, "#B9BBBC"), (.9, "#8A8D90"), (1, "#54585B")], .32); AUTO = body("UL_auto", [(0, "#EBD9A4"), (1, "#F2E6C2")], .5); BUSM = body("UL_bus", [(0, "#DDE3E6"), (1, "#F2F2EE")], .4)
HEAD = flat("UL_headlight", "#FFF3D6", .3, .5); TAIL = flat("UL_taillight", "#C2170F", .35, .9)
def lamps_(o, k):
    """the kit's front strip is terracotta and reads as a tail light: make it pale, and put red lamps on the back"""
    import bmesh
    m = o.data; m.materials[4] = HEAD; m.materials.append(TAIL); c = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3); x0 = c[:, 0].min(); b_ = c[c[:, 0] < x0 + .08]; w = np.abs(c[:, 1]).max(); two_ = k in ("scooter", "motorbike"); zc = max(.3, b_[:, 2].max() - .12) if not two_ else max(.45, b_[:, 2].max() - .05); hw, hh = (.09, .05) if two_ else (w * .17, .085 if k not in ("bus", "truck") else .13); bm = bmesh.new(); bm.from_mesh(m)
    for yc in ((0,) if two_ else (-w * .68, w * .68)): f = bm.faces.new([bm.verts.new((x0 - .012, yc + y_, zc + z_)) for y_, z_ in ((hw, -hh), (-hw, -hh), (-hw, hh), (hw, hh))]); f.material_index = len(m.materials) - 1
    bm.to_mesh(m); bm.free()
for k in KINDS:
    ob_, _ = VK.build_gpt(k, 1.0, RED if k in ("scooter", "motorbike") else AUTO if k == "auto" else BUSM if k in ("bus", "truck") else CAR); lamps_(ob_, k); KIND["V_" + k] = ob_; pts["V_" + k] = P[k]
# ---- lamps on the median, trees on the footpaths ----
V, Fq = [], []
def bar(p, q, r_):
    p, q = np.array(p, float), np.array(q, float); d_ = (q - p) / np.linalg.norm(q - p); u_ = np.cross(d_, [0, 0, 1.0]) if abs(d_[2]) < .9 else np.array([1.0, 0, 0]); u_ /= np.linalg.norm(u_); w_ = np.cross(d_, u_); k = len(V)
    for e_ in (p, q): V.extend([e_ + (a * u_ + b * w_) * r_ for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    Fq.extend([(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)] + [(k + 4, k + 5, k + 6, k + 7)])
for s0 in np.arange(6, _s[-1], 32.0):
    x, y, z, a = (float(q) for q in at(s0, 0)); ex, ey = math.sin(a), -math.cos(a); bar((x, y, z), (x, y, z + 9.2), .09)
    for sg in (-1, 1): bar((x, y, z + 9.1), (x + sg * ex * 2.3, y + sg * ey * 2.3, z + 9.6), .05); bar((x + sg * ex * 2.1, y + sg * ey * 2.1, z + 9.58), (x + sg * ex * 2.9, y + sg * ey * 2.9, z + 9.66), .13)
mesh("UL_lamps", np.array(V), np.array(Fq), [POLE]); TK = []
for sg in (-1, 1):
    for s0 in np.arange(8, _s[-1] - 5, 17.0):
        if vr.random() < .22 or NL > 3: continue      # a wider road takes the trees and the footpath
        x, y, z, _ = at(s0 + vr.uniform(-4, 4), sg * vr.uniform(13.6, 14.9)); TK.append((float(x), float(y), float(z), vr.uniform(.5, .74), vr.random() * 6.28))
pts["T_round_b"] = np.r_[np.array(pts["T_round_b"]).reshape(-1, 5), np.array(TK).reshape(-1, 5)]; log("street trees", len(TK))
