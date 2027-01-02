# A wide piece of the city from several map pieces (run inside build_ulsoor.py when a place has wide=True; made for shot 4.6).
# The base piece gives roads, lakes and heights. Denser pieces ("fill") add the houses the base leaves out, thinning over their last
# 2 km so no edge shows; a house found in two pieces is used once.
def _pieces():
    B = {k: D[k] for k in D.files}; at0 = np.array(M["at_m"]); P_, N_, H_, W_ = [D["bpts"].astype(float)], [D["bn"].astype(int)], [D["bh"].astype(float)], [D["btw"].astype(int)]; r_ = np.random.default_rng(3); Y_ = {k: [D[k].astype(float)] for k in ("bbyr", "btyr", "bflo") if k in D.files}
    def centres(p, n): o_ = np.concatenate([[0], np.cumsum(n)]); return np.add.reduceat(p, o_[:-1], 0) / n[:, None]
    key = lambda c, dx=0, dy=0: (np.floor(c[:, 0] / 5).astype(np.int64) + dx + 100000) * 1000000 + np.floor(c[:, 1] / 5).astype(np.int64) + dy + 100000
    have = key(centres(P_[0], N_[0]))
    for nm in PC["fill"]:
        d_ = np.load(os.path.join(ST, "lpcity", nm + ".npz")); m_ = json.loads(str(d_["meta"])); off_ = np.array(m_["at_m"]) - at0; p_ = d_["bpts"].astype(float) + off_; n_ = d_["bn"].astype(int); c_ = centres(p_, n_); b_ = np.array(m_["box"], float) + np.r_[off_, off_]
        edge = np.minimum.reduce([c_[:, 0] - b_[0], b_[2] - c_[:, 0], c_[:, 1] - b_[1], b_[3] - c_[:, 1]]); new = r_.random(len(c_)) < np.clip(edge / 2000, 0, 1) ** .7
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): new &= ~np.isin(key(c_, dx, dy), have)
        P_.append(p_[np.repeat(new, n_)]); N_.append(n_[new]); H_.append(d_["bh"].astype(float)[new]); W_.append(d_["btw"].astype(int)[new]); [Y_[k].append(d_[k].astype(float)[new]) for k in Y_]; have = np.r_[have, key(c_[new])]; print("  piece", nm, "adds", int(new.sum()), "of", len(new), flush=True)
    B["bpts"], B["bn"], B["bh"], B["btw"] = np.concatenate(P_), np.concatenate(N_), np.concatenate(H_), np.concatenate(W_); B.update({k: np.concatenate(v) for k, v in Y_.items()}); return B
YEAR = float(os.environ.get("UL_YEAR", "2026"))      # the city as it stood in that year: houses, towers, lakes and roads (house years: GHSL satellite map)
class _Bag(dict):
    files = property(lambda s: list(s.keys()))
D = _Bag(_pieces()); LINE = None if PC.get("noline") else np.load(os.path.join(HERE, "orr_10km_line.npy")) - np.array(M["at_m"]); _gs = (M["box"][2] - M["box"][0]) / max(1, D["GH"].shape[1] - 1); print("  height grid step", round(_gs, 1), "m; houses in all", len(D["bn"]), flush=True); assert abs(_gs - 100) < 1.5, _gs
VX, VY, VH, VA, VR = PC["view"]
def to_line(c):
    if LINE is None: return np.full(len(c), 1e9)
    return np.minimum.reduce([np.hypot(c[:, 0] - q[0], c[:, 1] - q[1]) for q in LINE[::20]])
def wide_keep(c, dry=True):
    """what the two cameras can see: 5.5 km round the drive, and the fan of the high view"""
    a_ = np.abs((np.degrees(np.arctan2(c[:, 0] - VX, c[:, 1] - VY)) - VH + 180) % 360 - 180); k = (to_line(c) < 5500) | ((a_ < VA) & (np.hypot(c[:, 0] - VX, c[:, 1] - VY) < VR))
    if YEAR < 2026 and len(c) == len(D["bn"]): k &= D["bbyr"] <= YEAR
    for p in [q for q, _ in LAKEZ] + DRYBED if dry else ():
        b_ = np.where(k & (c[:, 0] > p[:, 0].min()) & (c[:, 0] < p[:, 0].max()) & (c[:, 1] > p[:, 1].min()) & (c[:, 1] < p[:, 1].max()))[0]; k[b_] = ~inside(c[b_, 0], c[b_, 1], p) if len(b_) else k[b_]
    log("houses kept", int(k.sum()), "of", len(k)); return k
def wide_ground(x, y):
    """open land: green scrub, grass and dry earth in big soft patches; grey-brown between the houses"""
    x, y = np.asarray(x, float), np.asarray(y, float); o_ = np.concatenate([[0], np.cumsum(D["bn"])]); c_ = D["bpts"][o_[:-1]]; c_ = c_[D["bbyr"] <= YEAR] if YEAR < 2026 else c_; h_, _, _ = np.histogram2d(c_[:, 1], c_[:, 0], bins=[np.arange(M["box"][1], M["box"][3] + 1, 100.), np.arange(M["box"][0], M["box"][2] + 1, 100.)]); h_ = blur(h_, 1)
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
def year_heights(h):
    """nobody built high early on: a cap that rises with the years; a tower only counts from its own year"""
    if YEAR >= 2026: return h
    h = np.asarray(h, float).copy(); r_ = np.random.default_rng(5); cap = np.interp(YEAR, [1973, 1985, 1999, 2010, 2022], [7.5, 10, 14, 24, 200]) * r_.uniform(.55, 1.25, len(h)); late = D["btyr"] > YEAR if "btyr" in D.files else np.zeros(len(h), bool)
    return np.maximum(np.where(late | (h > cap), np.minimum(h, cap), h), 3.2)
_DEN = [None]
def density(c):
    """houses of that year per 100 m square, soft"""
    if _DEN[0] is None:
        o_ = np.concatenate([[0], np.cumsum(D["bn"])]); c_ = D["bpts"][o_[:-1]]; k = D["bbyr"] <= YEAR if YEAR < 2026 else np.ones(len(c_), bool); h_, _, _ = np.histogram2d(c_[k, 1], c_[k, 0], bins=[np.arange(M["box"][1], M["box"][3] + 1, 100.), np.arange(M["box"][0], M["box"][2] + 1, 100.)]); _DEN[0] = blur(h_, 2)
    h_ = _DEN[0]; c = np.asarray(c, float); return h_[np.clip(((c[:, 1] - M["box"][1]) / 100).astype(int), 0, h_.shape[0] - 1), np.clip(((c[:, 0] - M["box"][0]) / 100).astype(int), 0, h_.shape[1] - 1)]
def road_then(key, p):
    """old main roads run out of the city like spokes; ring roads came after 1995, streets came with the houses"""
    if YEAR >= 2020: return True
    if key == "road_minor" or key == "road_tertiary": return density(p).mean() > .55
    if key == "road_secondary": return density(p).mean() > .25
    v = p[-1] - p[0]; m_ = p.mean(0); a = abs(v @ m_) / (np.linalg.norm(v) * np.linalg.norm(m_) + 1e-6); return density(p).mean() > .5 or a > (.72 if YEAR < 1997 else .35)
