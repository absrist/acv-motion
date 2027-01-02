# The whole old city in any year (run inside build_ulsoor.py, UL_PLACE=core UL_YEAR=1973|1999|2022; shots 0.2, 0.3, 1.9, 2.7). Mac, 3 Jan 2027.
# Trees: where no house, road or water of that year is. 1973: groves and field trees outside, avenue trees inside (the Garden City); later they thin out as the houses come.
CELL = 9.0; R_ = 15500.; bx0, by0 = VX - R_ * .78, VY - 300.; nx_, ny_ = int(R_ * 1.75 / CELL), int(R_ / CELL); OC = np.zeros((ny_, nx_), bool)
def mark(q): j = ((q - (bx0, by0)) / CELL).astype(int); k = (j >= 0).all(1) & (j[:, 0] < nx_) & (j[:, 1] < ny_); OC[j[k, 1], j[k, 0]] = True
_kp = np.repeat(keep, bn); _a = bp; _b = np.roll(bp, -1, 0); _last = o[1:] - 1; _b[_last] = bp[o[:-1]]
for f in (0, .25, .5, .75): mark((_a * (1 - f) + _b * f)[_kp])
mark(cen[keep])
for key in ("road_major", "road_primary", "road_secondary", "road_tertiary", "road_minor"):
    for p in unpack(key):
        if len(p) > 1 and road_then(key, p): s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t_ = np.arange(0, s_[-1], 6.); mark(np.c_[np.interp(t_, s_, p[:, 0]), np.interp(t_, s_, p[:, 1])])
for p in [q for q, _ in LAKEZ] + DRYBED:
    a_, b_ = np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), CELL), np.arange(p[:, 1].min(), p[:, 1].max(), CELL)); q_ = np.c_[a_.ravel(), b_.ravel()]
    if len(q_): mark(q_[inside(q_[:, 0], q_[:, 1], p)])
tr = np.random.default_rng(47); N_ = 3600000; q_ = np.c_[tr.uniform(bx0, bx0 + nx_ * CELL, N_), tr.uniform(by0, by0 + ny_ * CELL, N_)]; j_ = ((q_ - (bx0, by0)) / CELL).astype(int); fr = ~OC[np.clip(j_[:, 1], 0, ny_ - 1), np.clip(j_[:, 0], 0, nx_ - 1)]
x_, y_ = q_[:, 0], q_[:, 1]; w_ = np.sin(x_ / 410.) * np.sin(y_ / 350. + 1.3) + .7 * np.sin(x_ / 170. + y_ / 210.) + .4 * np.sin(x_ / 75. - y_ / 90.); town = np.clip(density(q_) / 4, 0, 1)
green = float(np.interp(YEAR, [1973, 1999, 2022], [1.0, .62, .34])); out_ = np.clip(.34 + .36 * w_, .04, .95); in_ = .62; dens = (out_ * (1 - town) + in_ * town) * green; far = np.hypot(x_ - VX, y_ - VY); dens *= np.interp(far, [0, 3500, 8000, 15000], [1, .95, .6, .4])
fr &= tr.random(N_) < dens; _k = np.where(fr)[0]; fr[_k] = wide_keep(q_[_k], dry=False); _, u_ = np.unique(j_[fr][:, 1] * nx_ + j_[fr][:, 0], return_index=True); far = far[fr][u_]; q_ = q_[fr][u_]; z_ = land(q_[:, 0], q_[:, 1]) - .2; kd_ = tr.choice(6, len(q_), p=[.10, .09, .09, .32, .31, .09])
for k_ in pts: pts[k_] = np.array(pts[k_]).reshape(-1, 5); pts[k_] = pts[k_][np.abs(pts[k_][:, 0]) < 1e5]
for i_, k_ in enumerate(rain + rnd_ + tall): w_ = kd_ == i_; P_ = np.c_[q_[w_], z_[w_], tr.uniform(.6, 1.0, w_.sum()) * np.interp(far[w_], [0, 6000, 15000], [1, 1.1, 1.3]), tr.uniform(0, 6.28, w_.sum())]; pts[k_] = np.r_[np.array(pts[k_]).reshape(-1, 5), P_]
log("year", YEAR, "trees", len(q_), "houses", int(keep.sum()), "lakes", len(LAKEZ))
