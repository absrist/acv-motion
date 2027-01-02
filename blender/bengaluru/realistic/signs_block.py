# Shot 5.7, 107 languages on Commercial Street (run inside render_still.py with UL_BLOCK=signs_block.py, look "night", scene UL_PLACE=market). Mac, 2 Jan 2027.
# 1 lit sign = 1 language: 107 signs. 25 carry a language's name in its own script (the 22 scheduled languages, Tulu, Kodava, English); Kannada, the largest and
# the only terracotta one, hangs across the street. The street, its houses and their heights are the map's (checked on Google Maps); shops and signs are ours, no real shop names.
# Env: MB_N how many signs are lit (107), MB_K sign light, MB_SHOP shop light, MB_ARCH where Kannada hangs (m along the street), MB_S0 where the signs begin.
import json as _j, random as _r
from mathutils import Vector as _V
_r.seed(57); mr = np.random.default_rng(57); _H = os.path.dirname(os.path.abspath(__file__)); NLIT = int(E("MB_N", "107")); SK5, SHK = float(E("MB_K", "4")), float(E("MB_SHOP", "5")); ARCH, S0 = float(E("MB_ARCH", "96")), float(E("MB_S0", "58"))
WORDS = {x["key"]: x for x in _j.load(open(os.path.join(_H, "lang_words.json")))}; assert len(WORDS) == 25; TERRA = "#FF4E1A"; LCOL = ["#FFC774", "#FFE3B8", "#8FD3DC", "#FFB04A", "#F29A8C", "#C9DDFF", "#FFD24F", "#7CC7B8", "#E9A6C8"]
_D = np.load(os.path.join(_H, "..", "stages", "lpcity", "lake_ulsoor.npz")); _q = np.r_[0, np.cumsum(_D["road_minor_n"].astype(int))]; LINE = _D["road_minor_pts"][_q[1167]:_q[1168]].astype(float); _n = _D["bn"].astype(int); _o = np.r_[0, np.cumsum(_n)]; _bp = _D["bpts"].astype(float); _bh = _D["bh"].astype(float).copy(); _bh[266] = 16; _c = np.add.reduceat(_bp, _o[:-1], 0) / _n[:, None]
SL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]; LEN = SL[-1]; U = (LINE[-1] - LINE[0]) / np.linalg.norm(LINE[-1] - LINE[0]); VN = np.array([U[1], -U[0]])           # VN = to the north side
at = lambda s, t=0.: np.array([np.interp(s, SL, LINE[:, 0]), np.interp(s, SL, LINE[:, 1])]) + VN * t
_land = [o_ for o_ in bpy.data.objects if o_.name.startswith("UL_land")]; bpy.context.view_layer.update()
def gz(x, y):
    z = [loc.z for o_ in _land for ok, loc, *_ in [o_.ray_cast(_V((x, y, 3000)), _V((0, 0, -1)))] if ok]; return max(z) if z else LVL + 2
sg = np.arange(-20, LEN + 20, 6.0); GZ = np.array([gz(*at(min(max(s, 0), LEN))) for s in sg]); GZ = np.convolve(np.pad(GZ, 2, "edge"), np.ones(5) / 5, "valid"); z_at = lambda s: float(np.interp(s, sg, GZ)) + .12
side = 1 if VN[1] > 0 else -1; rel = lambda P: ((P - LINE[0]) @ U, (P - LINE[0]) @ VN)
# ---- the house fronts on the street: straight pieces of the outlines that look at it ----
FR = []
for i in np.where((np.abs(_c[:, 0] + 1275) < 270) & (np.abs(_c[:, 1] + 85) < 140))[0]:
    P = _bp[_o[i]:_o[i + 1]]; s_, t_ = rel(P); best = None
    for k in range(len(P)):
        k2 = (k + 1) % len(P); ds = abs(s_[k2] - s_[k])
        if ds < 2.5 or ds < .7 * np.linalg.norm(P[k2] - P[k]): continue
        tm = math.copysign(min(abs(t_[k]), abs(t_[k2])), t_[k]); 
        if abs(tm) < 13.5 and abs(tm) > 1.5 and (best is None or abs(tm) < best[0]): best = (abs(tm), min(s_[k], s_[k2]), max(s_[k], s_[k2]), tm)
    if best: FR.append(dict(i=int(i), a=best[1], b=best[2], t=best[3], h=float(_bh[i])))
# ---- side streets stay open; the other holes in the map data get plain houses of our own, because Google's satellite picture shows closed rows ----
CROSS = []
for kn in ("minor", "tertiary", "secondary"):
    R_, n_ = _D[f"road_{kn}_pts"].astype(float), np.r_[0, np.cumsum(_D[f"road_{kn}_n"].astype(int))]
    for k in range(len(n_) - 1):
        if kn == "minor" and k == 1167: continue
        r_ = R_[n_[k]:n_[k + 1]]; s_, t_ = rel(r_)
        if np.abs(s_ - LEN / 2).min() > LEN or np.abs(t_).min() > 60: continue
        for j in range(len(r_) - 1):
            w_ = np.linspace(0, 1, 40); S_, T_ = s_[j] + (s_[j + 1] - s_[j]) * w_, t_[j] + (t_[j + 1] - t_[j]) * w_
            for sd in (1, -1):
                m_ = (T_ * sd > 3) & (T_ * sd < 14) & (S_ > 0) & (S_ < LEN)
                if m_.any() and abs(s_[j + 1] - s_[j]) < 1.5 * abs(t_[j + 1] - t_[j]): CROSS.append((sd, float(S_[m_].mean())))
FILL = []
for sd in (1, -1):
    tt = float(np.median([f["t"] for f in FR if f["t"] * sd > 0 and abs(f["t"]) < 9])); busy = np.zeros(int(LEN) + 1, bool)
    for f in FR:
        if f["t"] * sd > 0 and f["b"] > 0: busy[max(0, int(f["a"])):int(f["b"]) + 1] = True
    for d_, s_ in CROSS:
        if d_ == sd: busy[max(0, int(s_ - 3.5)):int(s_ + 3.5)] = True
    x = 6
    while x < LEN - 3:
        if busy[x]: x += 1; continue
        e_ = x
        while e_ < LEN - 3 and not busy[e_] and e_ - x < 11: e_ += 1
        if e_ - x >= 3: h_ = 3.15 * _r.choice([2, 3, 3, 3, 4, 4]) + .6; f = dict(i=-1, a=x + .1, b=e_ - .1, t=tt + _r.uniform(-.3, .3), h=h_); FR.append(f); FILL.append(f)
        x = e_
print("market: side streets kept open", sorted({(d_, round(s_ / 6) * 6) for d_, s_ in CROSS}), "our own houses in the holes", len(FILL), flush=True)
for sd in (1, -1): print("market: fronts on the", "north" if sd > 0 else "south", sum(f["t"] * sd > 0 for f in FR), "covering", round(sum(f["b"] - f["a"] for f in FR if f["t"] * sd > 0)), "m of", round(LEN), flush=True)
def M5(name, hexs, rough=.6, metal=0.):
    m = bpy.data.materials.new(name); p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = nlin(hexs); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; return m
PAL = ["#8C3B2E", "#2F5D63", "#C58B3A", "#D9CDB8", "#5B4A6E", "#A85A6A", "#3F6B4A", "#E0B15A", "#274060", "#B9472F"]; MATS = [M5(f"MB_cloth{k}", h, .8) for k, h in enumerate(PAL)] + [M5("MB_wall", "#B9AE9A", .75), M5("MB_shut", "#6C7278", .5, .3), M5("MB_board", "#15181B", .4), M5("MB_steel", "#2B2E31", .45, .8)]; WALLm, SHUTm, BOARDm, STEELm = 10, 11, 12, 13
Q, QM = [], []                                 # quads in street measure: (s, t, z) corners
def quad(pts, m): Q.append([(*at(s, t), z) for s, t, z in pts]); QM.append(m)
def slab(s0, s1, t0, t1, z0, z1, m):
    c8 = [(s0, t0, z0), (s1, t0, z0), (s1, t1, z0), (s0, t1, z0), (s0, t0, z1), (s1, t0, z1), (s1, t1, z1), (s0, t1, z1)]
    for f in cf_: quad([c8[j] for j in f], m)
EM = [emat("MB_shopwarm", "#FFC98A", SHK, True), emat("MB_shopwhite", "#F3EFE2", SHK * .9, True), emat("MB_shopcool", "#D6E6FF", SHK * .7, True)]; MATS += EM + [emat("MB_room", "#FFC079", SHK * .28)]; E0 = 14
for f in FILL:                                 # a filled house: body, window openings with a few lit rooms, roof edge
    sd = 1 if f["t"] > 0 else -1; z = z_at((f["a"] + f["b"]) / 2); tn = f["t"] + sd * .12; slab(f["a"], f["b"], tn, f["t"] + sd * 9, z + 2.95, z + f["h"], WALLm); slab(f["a"], f["b"], f["t"] + sd * .2, f["t"] + sd * 9, z - .5, z + 2.95, WALLm); nw = max(1, int((f["b"] - f["a"]) / 2.6))
    for fl in range(1, int(f["h"] / 3.15)):
        for k in range(nw):
            c_ = f["a"] + (k + .5) * (f["b"] - f["a"]) / nw; quad([(c_ - .65, tn - sd * .03, z + fl * 3.15 + .95), (c_ + .65, tn - sd * .03, z + fl * 3.15 + .95), (c_ + .65, tn - sd * .03, z + fl * 3.15 + 2.25), (c_ - .65, tn - sd * .03, z + fl * 3.15 + 2.25)], 17 if _r.random() < .3 else BOARDm); slab(c_ - .8, c_ + .8, tn - sd * .45, tn, z + fl * 3.15 + 2.35, z + fl * 3.15 + 2.43, WALLm)
# ---- shops: on the front of each house a row of open, lit rooms with cloth on rails, some shutters down, a board over each ----
nshop = 0
for f in FR:
    sd = 1 if f["t"] > 0 else -1; t0 = f["t"] - sd * .55; a, b = f["a"] + .15, f["b"] - .15; nb = max(1, round((b - a) / 3.4)); w = (b - a) / nb; tone = _r.choice([0, 0, 0, 1, 1, 2])
    slab(a - .15, b + .15, t0 + sd * .05, f["t"] + sd * .1, z_at((a + b) / 2) + 2.95, z_at((a + b) / 2) + 3.15, WALLm)      # the slab that carries the boards
    for k in range(nb):
        s0, s1 = a + k * w + .12, a + (k + 1) * w - .12; z = z_at((s0 + s1) / 2); closed = _r.random() < .16; slab(s1, s1 + .24, t0, f["t"] + sd * .1, z - .3, z + 3, WALLm); nshop += not closed; tb = f["t"] - sd * .06      # back of the shallow room
        if closed: [quad([(s0, t0 + sd * .12, z + q_ * .28), (s1, t0 + sd * .12, z + q_ * .28), (s1, t0 + sd * .16, z + q_ * .28 + .27), (s0, t0 + sd * .16, z + q_ * .28 + .27)], SHUTm) for q_ in range(10)]; continue
        quad([(s0, tb, z), (s1, tb, z), (s1, tb, z + 2.9), (s0, tb, z + 2.9)], WALLm); quad([(s0 + .2, t0 + sd * .08, z + 2.88), (s1 - .2, t0 + sd * .08, z + 2.88), (s1 - .2, tb, z + 2.88), (s0 + .2, tb, z + 2.88)], E0 + tone)      # light in the ceiling
        for row, (zr, hr) in enumerate(((z + .25, .95), (z + 1.45, 1.15))):
            x = s0 + .1
            while x < s1 - .2: wd = _r.uniform(.09, .24); quad([(x, tb - sd * _r.uniform(.04, .2), zr + _r.uniform(0, .15)), (x + wd, tb - sd * _r.uniform(.04, .2), zr + _r.uniform(0, .15)), (x + wd, tb - sd * .1, zr + hr), (x, tb - sd * .1, zr + hr)], _r.randrange(10)); x += wd + _r.uniform(.01, .05)
        slab(s0 - .05, s1 + .05, t0 - sd * .08, t0 + sd * .06, z + 3.15, z + 3.95, _r.choice([BOARDm, 0, 1, 2, 4, 6, 8]))
qo = qmesh("MB_shops", np.array(Q).reshape(-1, 3), np.arange(len(Q) * 4).reshape(-1, 4), MATS, QM)
# ---- the street itself, wet from front to front ----
wet = bpy.data.materials.new("MB_wet"); t_ = wet.node_tree; p_ = next(n for n in t_.nodes if n.type == "BSDF_PRINCIPLED"); geo, n1, r1, n2, bu = (t_.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "TexNoise", "MapRange", "TexNoise", "Bump")); n1.inputs["Scale"].default_value = .55; n1.inputs["Detail"].default_value = 5; n2.inputs["Scale"].default_value = 38
t_.links.new(geo.outputs["Position"], n1.inputs[0]); t_.links.new(geo.outputs["Position"], n2.inputs[0]); t_.links.new(n1.outputs[0], r1.inputs[0]); [setattr(r1.inputs[k], "default_value", v) for k, v in ((1, .44), (2, .6), (3, .035), (4, .30))]; t_.links.new(r1.outputs[0], p_.inputs["Roughness"]); t_.links.new(n2.outputs[0], bu.inputs["Height"]); bu.inputs["Strength"].default_value = .07; bu.inputs["Distance"].default_value = .02; t_.links.new(bu.outputs[0], p_.inputs["Normal"]); p_.inputs["Base Color"].default_value = nlin("#24272B"); p_.inputs["Specular IOR Level"].default_value = .7
ss = np.arange(-8, LEN + 8, 3.0); V_ = []; [V_.extend([(*at(s, 6.5), z_at(s) + .02), (*at(s, 0), z_at(s) + .05), (*at(s, -11), z_at(s) + .02)]) for s in ss]; F_ = [(3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3) for k in range(len(ss) - 1) for j in (0, 1)]; qmesh("MB_street", V_, F_, [wet])
# ---- 107 places for signs, near to far, left and right ----
front = lambda s, sd: max([f for f in FR if f["a"] - .2 <= s <= f["b"] + .2 and f["t"] * sd > 0], key=lambda f: -abs(f["t"]), default=None); SLOT = []; lev = 0
for s in np.arange(S0, LEN - 4, .5):
    for sd in (1, -1):
        if SLOT and any(q["sd"] == sd and s - q["s"] < (LEN - 4 - S0) / 62 for q in SLOT[-4:]): continue
        f = front(s, sd)
        if f is None: continue
        top = max(5.2, min(f["h"] - 1.2, 11.5)); lev = (lev + 1) % 3; SLOT.append(dict(s=float(s), sd=sd, t=f["t"] - sd * .6, z=4.9 + (0 if ARCH - 26 < s < ARCH + 14 else (top - 4.9) * lev / 2 * _r.uniform(.8, 1))))      # low near Kannada, so nothing covers it
print("market: places for signs", len(SLOT), "shops open", nshop, flush=True); assert len(SLOT) >= 106, "not enough fronts for 107 signs"
idx = np.unique(np.round(np.linspace(0, len(SLOT) - 1, 106)).astype(int)); SLOT = [SLOT[k] for k in idx]; assert len(SLOT) == 106
NAMES = ["Tamil", "Telugu", "Urdu", "Hindi", "Malayalam"] + [k for k in WORDS if k not in ("Kannada", "Tamil", "Telugu", "Urdu", "Hindi", "Malayalam")]; hang = lambda s: next(k for k, v in enumerate(SLOT) if v["s"] >= s)
def word(name, org, W, mat, thick=.03):
    a = WORDS[name]; P = np.array([q for l in a["loops"] for q in l]); lo, hi = P.min(0), P.max(0); k_ = W / (hi[0] - lo[0]); m_ = (lo + hi) / 2
    for gid in sorted(set(a["gi"])):           # one curve for each letter shape: where joined letters overlap they must not cut holes in each other
        cu = bpy.data.curves.new(f"MB_{name}_{gid}", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = thick; cu.materials.append(mat)
        for l, g_ in zip(a["loops"], a["gi"]):
            if g_ != gid: continue
            l = l[:-1] if l[0] == l[-1] else l; sp_ = cu.splines.new("POLY"); sp_.points.add(len(l) - 1); sp_.use_cyclic_u = True
            for t2, (x_, y_) in zip(sp_.points, l): t2.co = ((x_ - m_[0]) * k_, (y_ - m_[1]) * k_, 0, 1)
        o_ = bpy.data.objects.new(cu.name, cu); o_.location = org; o_.rotation_euler = (math.pi / 2, 0, math.atan2(VN[1], VN[0])); sc.collection.objects.link(o_)
asp = lambda name: (lambda P: np.ptp(P[:, 0]) / np.ptp(P[:, 1]))(np.array([q for l in WORDS[name]["loops"] for q in l]))
SM = [emat(f"MB_sign{k}", h, SK5, True) for k, h in enumerate(LCOL)]; PM = [emat(f"MB_plain{k}", h, SK5 * .42, True) for k, h in enumerate(LCOL)]; OFF = M5("MB_off", "#3A3D40", .5); KM = emat("MB_kannada", TERRA, SK5 * 1.5, True) if NLIT > 0 else OFF
Q2, M2 = [], []; S2 = [BOARDm0 := MATS[BOARDm], MATS[STEELm]] + SM + PM + [OFF]
def slab2(s0, s1, t0, t1, z0, z1, m):
    c8 = [(*at(s, t), z) for s, t, z in ((s0, t0, z0), (s1, t0, z0), (s1, t1, z0), (s0, t1, z0), (s0, t0, z1), (s1, t0, z1), (s1, t1, z1), (s0, t1, z1))]; [(Q2.append([c8[j] for j in f]), M2.append(m)) for f in cf_]
lit = 1 if NLIT > 0 else 0; named = 0
for n_, q in enumerate(SLOT):
    on = n_ + 2 <= NLIT; lit += on; c_i = n_ % len(LCOL); name = NAMES[n_] if n_ < 24 else None; z = z_at(q["s"]) + q["z"]
    if name: W = min(2.7, max(1.5, asp(name) * .95)); H_ = W / asp(name) + .34; W += .34; named += on
    else: W, H_ = _r.uniform(1.1, 2.0), _r.uniform(.55, 1.05)
    ta = q["t"]; tb = ta - q["sd"] * W; t0, t1 = min(ta, tb), max(ta, tb); s = q["s"]; slab2(s, s + .14, t0, t1, z - H_ / 2, z + H_ / 2, 0); slab2(s + .05, s + .1, min(ta, ta + q["sd"] * .7), max(ta, ta + q["sd"] * .7), z + H_ * .3, z + H_ * .3 + .05, 1); slab2(s + .05, s + .1, min(ta, ta + q["sd"] * .7), max(ta, ta + q["sd"] * .7), z - H_ * .3, z - H_ * .3 + .05, 1)
    em = 2 + c_i if on else 2 + 2 * len(LCOL)
    if name:
        o_ = at(s - .05, (t0 + t1) / 2); word(name, (o_[0], o_[1], z), W - .34, SM[c_i] if on else OFF)
        for a_ in ((t0, t1, z + H_ / 2 - .05, z + H_ / 2), (t0, t1, z - H_ / 2, z - H_ / 2 + .05), (t0, t0 + .05, z - H_ / 2, z + H_ / 2), (t1 - .05, t1, z - H_ / 2, z + H_ / 2)): slab2(s - .05, s, *a_, em)      # a thin tube of light round the board
    else: slab2(s - .03, s, t0 + .06, t1 - .06, z - H_ / 2 + .06, z + H_ / 2 - .06, em + len(LCOL) if on else em)
za = z_at(ARCH) + 9.6; tc = -2.0; WK_ = float(E("MB_KW", "8.4")); oa = at(ARCH, tc); word("Kannada", (oa[0], oa[1], za), WK_, KM, .1); HK = WK_ / asp("Kannada")
for z_ in (za - HK * .33, za + HK * .33): slab2(ARCH + .2, ARCH + .26, tc - 6.5, tc + 6.5, z_, z_ + .05, 1)      # two steel ropes from house to house carry it
qmesh("MB_signs", np.array(Q2).reshape(-1, 3), np.arange(len(Q2) * 4).reshape(-1, 4), S2, M2)
print(f"market: signs lit {lit} of 107, with a name {named + (NLIT > 0)} of 25", flush=True); assert lit == min(NLIT, 107)
for nm, s, t, h in (("low", 42, -2.2, 1.9), ("mid", 30, -2, 14), ("high", -30, -2, 52)): p = at(max(s, 0), t) + U * min(s, 0); print(f"market: camera {nm}: {p[0]:.1f},{p[1]:.1f},{z_at(s) + h - LVL:.2f}", flush=True)
