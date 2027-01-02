# A wide piece of the city from several map pieces (run inside build_ulsoor.py when a place has wide=True; made for shot 4.6).
# The base piece gives roads, lakes and heights. Denser pieces ("fill") add the houses the base leaves out, thinning over their last
# 2 km so no edge shows; a house found in two pieces is used once.
def _pieces():
    B = {k: D[k] for k in D.files}; at0 = np.array(M["at_m"]); P_, N_, H_, W_ = [D["bpts"].astype(float)], [D["bn"].astype(int)], [D["bh"].astype(float)], [D["btw"].astype(int)]; r_ = np.random.default_rng(3)
    def centres(p, n): o_ = np.concatenate([[0], np.cumsum(n)]); return np.add.reduceat(p, o_[:-1], 0) / n[:, None]
    key = lambda c, dx=0, dy=0: (np.floor(c[:, 0] / 5).astype(np.int64) + dx + 100000) * 1000000 + np.floor(c[:, 1] / 5).astype(np.int64) + dy + 100000
    have = key(centres(P_[0], N_[0]))
    for nm in PC["fill"]:
        d_ = np.load(os.path.join(ST, "lpcity", nm + ".npz")); m_ = json.loads(str(d_["meta"])); off_ = np.array(m_["at_m"]) - at0; p_ = d_["bpts"].astype(float) + off_; n_ = d_["bn"].astype(int); c_ = centres(p_, n_); b_ = np.array(m_["box"], float) + np.r_[off_, off_]
        edge = np.minimum.reduce([c_[:, 0] - b_[0], b_[2] - c_[:, 0], c_[:, 1] - b_[1], b_[3] - c_[:, 1]]); new = r_.random(len(c_)) < np.clip(edge / 2000, 0, 1) ** .7
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): new &= ~np.isin(key(c_, dx, dy), have)
        P_.append(p_[np.repeat(new, n_)]); N_.append(n_[new]); H_.append(d_["bh"].astype(float)[new]); W_.append(d_["btw"].astype(int)[new]); have = np.r_[have, key(c_[new])]; print("  piece", nm, "adds", int(new.sum()), "of", len(new), flush=True)
    B["bpts"], B["bn"], B["bh"], B["btw"] = np.concatenate(P_), np.concatenate(N_), np.concatenate(H_), np.concatenate(W_); return B
D = _pieces(); LINE = np.load(os.path.join(HERE, "orr_10km_line.npy")) - np.array(M["at_m"]); _gs = (M["box"][2] - M["box"][0]) / max(1, D["GH"].shape[1] - 1); print("  height grid step", round(_gs, 1), "m; houses in all", len(D["bn"]), flush=True); assert abs(_gs - 100) < 1.5, _gs
VX, VY, VH, VA, VR = PC["view"]
def to_line(c): return np.minimum.reduce([np.hypot(c[:, 0] - q[0], c[:, 1] - q[1]) for q in LINE[::20]])
def wide_keep(c, dry=True):
    """what the two cameras can see: 5.5 km round the drive, and the fan of the high view"""
    a_ = np.abs((np.degrees(np.arctan2(c[:, 0] - VX, c[:, 1] - VY)) - VH + 180) % 360 - 180); k = (to_line(c) < 5500) | ((a_ < VA) & (np.hypot(c[:, 0] - VX, c[:, 1] - VY) < VR))
    for p in [q for q, _ in LAKEZ] + DRYBED if dry else (): k &= ~inside(c[:, 0], c[:, 1], p)
    log("houses kept", int(k.sum()), "of", len(k)); return k
def wide_ground(x, y):
    """open land: green scrub, grass and dry earth in big soft patches; grey-brown between the houses"""
    x, y = np.asarray(x, float), np.asarray(y, float); o_ = np.concatenate([[0], np.cumsum(D["bn"])]); c_ = D["bpts"][o_[:-1]]; h_, _, _ = np.histogram2d(c_[:, 1], c_[:, 0], bins=[np.arange(M["box"][1], M["box"][3] + 1, 100.), np.arange(M["box"][0], M["box"][2] + 1, 100.)]); h_ = blur(h_, 1)
    i = np.clip(((y - M["box"][1]) / 100).astype(int), 0, h_.shape[0] - 1); j = np.clip(((x - M["box"][0]) / 100).astype(int), 0, h_.shape[1] - 1); t = np.clip(h_[i, j] / 5, 0, 1)[:, None]
    w = np.sin(x / 410.) * np.sin(y / 350. + 1.3) + .7 * np.sin(x / 170. + y / 210.) + .4 * np.sin(x / 75. - y / 90.); a = np.clip(.45 + .4 * w, 0, 1)[:, None]; dry, green, built = (np.array(lin(c)[:3]) for c in ("#5C5334", "#2B3A1A", "#706A5E"))
    return (dry * (1 - a) + green * a) * (1 - t) + built * t
DRYBED = []
def sink_lakes(G_, lakes_, x0_, y0_):
    """lake level = a little over the lower part of its bank; the ground under it goes 5 m down"""
    f_ = os.path.join(HERE, "lakes_dry_" + PC["npz"] + ".json"); dry_ = set(json.load(open(f_))) if os.path.exists(f_) else set()      # from google_water.py
    out = []; X_, Y_ = np.meshgrid(x0_ + np.arange(G_.shape[1]) * 100., y0_ + np.arange(G_.shape[0]) * 100.); G0 = G_.copy()
    for li, p in enumerate(lakes_):
        ar = .5 * abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
        if ar < 9000: continue
        if li in dry_: DRYBED.append(p); continue      # Google shows no water there today
        j = np.clip(((p[:, 0] - x0_) / 100).round().astype(int), 0, G_.shape[1] - 1); i = np.clip(((p[:, 1] - y0_) / 100).round().astype(int), 0, G_.shape[0] - 1); z = float(np.percentile(G0[i, j], 45)) + .6; out.append((p, z)); m_ = inside(X_, Y_, p); G_[m_] = np.minimum(G_[m_], z - 5)
    return G_, out
def wide_lakes():
    V_, F_, v0 = [], [], 0
    for p, z in LAKEZ: t_ = np.array(tessellate_polygon([[Vector((*q, 0)) for q in p]])).reshape(-1, 3); V_.append(np.c_[p, np.full(len(p), z)]); F_.append(t_ + v0); v0 += len(p)
    mesh("UL_water", np.concatenate(V_), np.concatenate(F_), [WATER]); log("lakes with water", len(V_), "dry beds", len(DRYBED))
