# Shot 4.6, 10 km of the Outer Ring Road, Silk Board to Kadubeesanahalli (run inside build_ulsoor.py, UL_PLACE=tenkm).
# The line is the real road (orr_10km_line.npy, checked on Google Maps); the lit route, the dot and the numbers are overlays.
_rz = land(LINE[:, 0], LINE[:, 1]); _rz = np.maximum(_rz, np.convolve(np.pad(_rz, 6, mode="edge"), np.ones(13) / 13, "valid")); np.save(OUT[:-6] + "_track.npy", np.c_[LINE, _rz + 1.0])
# the ring road a little lighter and wider than the rest, with a green strip in the middle
_t = np.gradient(LINE, axis=0); _t /= np.linalg.norm(_t, axis=1)[:, None]; _n = np.c_[-_t[:, 1], _t[:, 0]]; _i = np.arange(len(LINE) - 1); _m = len(LINE)
def ribbon(name, a_, b_, dz, mat_): mesh(name, np.concatenate([np.c_[LINE + _n * a_, _rz + dz], np.c_[LINE + _n * b_, _rz + dz]]), np.c_[_i + _m, _i + _m + 1, _i + 1, _i], [mat_])
ribbon("UL_orr_road", 22, -22, .9, ROAD); ribbon("UL_orr_median", 1.6, -1.6, 1.05, GRASS)
# ---- trees: where no house, road or water is; thicker in the old and green parts is left to chance ----
CELL = 9.0; bx0, by0 = min(LINE[:, 0].min() - 6000, -12000), -11000; nx_, ny_ = int(30000 / CELL), int(26000 / CELL); OC = np.zeros((ny_, nx_), bool)
def mark(q): j = ((q - (bx0, by0)) / CELL).astype(int); k = (j >= 0).all(1) & (j[:, 0] < nx_) & (j[:, 1] < ny_); OC[j[k, 1], j[k, 0]] = True
_a = bp; _b = np.roll(bp, -1, 0); _last = o[1:] - 1; _b[_last] = bp[o[:-1]]
for f in (0, .25, .5, .75): mark(_a * (1 - f) + _b * f)
mark(cen)
for key in ("road_major", "road_primary", "road_secondary", "road_tertiary", "road_minor"):
    for p in unpack(key):
        if len(p) > 1: s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t_ = np.arange(0, s_[-1], 6.); mark(np.c_[np.interp(t_, s_, p[:, 0]), np.interp(t_, s_, p[:, 1])])
for k_ in range(-2, 3): mark(LINE + _n * 9 * k_); mark(LINE + _t * 10 + _n * 9 * k_)
for p in [q for q, _ in LAKEZ] + DRYBED:
    a_, b_ = np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), CELL), np.arange(p[:, 1].min(), p[:, 1].max(), CELL)); q_ = np.c_[a_.ravel(), b_.ravel()]; mark(q_[inside(q_[:, 0], q_[:, 1], p)])
tr = np.random.default_rng(46); q_ = np.c_[tr.uniform(bx0, bx0 + 30000, 4000000), tr.uniform(by0, by0 + 26000, 4000000)]; j_ = ((q_ - (bx0, by0)) / CELL).astype(int); fr = ~OC[np.clip(j_[:, 1], 0, ny_ - 1), np.clip(j_[:, 0], 0, nx_ - 1)]
_w = np.sin(q_[:, 0] / 410.) * np.sin(q_[:, 1] / 350. + 1.3) + .7 * np.sin(q_[:, 0] / 170. + q_[:, 1] / 210.) + .4 * np.sin(q_[:, 0] / 75. - q_[:, 1] / 90.); fr &= tr.random(len(q_)) < np.clip(.50 + .42 * _w, .08, 1.0); _k = np.where(fr)[0]; fr[_k] = wide_keep(q_[_k], dry=False); _, u_ = np.unique(j_[fr][:, 1] * nx_ + j_[fr][:, 0], return_index=True); q_ = q_[fr][u_]; z_ = land(q_[:, 0], q_[:, 1]) - .2; kd_ = tr.choice(6, len(q_), p=[.09, .08, .08, .33, .32, .10])
for k_ in pts: pts[k_] = np.array(pts[k_]).reshape(-1, 5); pts[k_] = pts[k_][np.abs(pts[k_][:, 0]) < 1e5]      # the satellite trees belong to Ulsoor only
for i_, k_ in enumerate(rain + rnd_ + tall): w_ = kd_ == i_; P_ = np.c_[q_[w_], z_[w_], tr.uniform(.6, .98, w_.sum()), tr.uniform(0, 6.28, w_.sum())]; pts[k_] = np.r_[np.array(pts[k_]).reshape(-1, 5), P_]
log("trees", len(q_))
