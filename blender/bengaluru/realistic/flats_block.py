# Shot 5.6, the open field in front of a real block of flats near Whitefield (run inside build_ulsoor.py, UL_PLACE=flats). Checked on Google's
# satellite picture: an overgrown field with a winding dirt path, trees along the compound wall, a double row of trees on the road to the south.
# Ours: each tree's exact place, and the trees right in front of the block are kept low so that its windows can be read.
PATH5 = np.array([(2448, 2996), (2470, 2992), (2486, 2997), (2500, 3004), (2516, 3008.5), (2532, 3011), (2546, 3017), (2555, 3030), (2560, 3050)], float); _u = np.linspace(0, 1, 400); _c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH5, axis=0), axis=1))]; PATH5 = np.c_[np.interp(_u * _c[-1], _c, PATH5[:, 0]), np.interp(_u * _c[-1], _c, PATH5[:, 1])]
for _ in range(30): PATH5[1:-1] = (PATH5[:-2] + PATH5[2:] + 2 * PATH5[1:-1]) / 4
ZF = float(land(2572, 3006)) - .35; sc["rb_zf"] = ZF; sc["rb_zh"] = ZF + .45; tr_ = np.random.default_rng(56)
for k_ in pts:
    A_ = np.array(pts[k_]).reshape(-1, 5); pts[k_] = A_[~((A_[:, 0] > 2436) & (A_[:, 0] < 2668) & (A_[:, 1] > 2962) & (A_[:, 1] < 3096))] if len(A_) else A_
new_ = {k_: [] for k_ in pts}; add_ = lambda k_, x, y, s_: new_[k_].append((x, y, ZF - .1, s_, tr_.random() * 6.283))
R_, N_ = ["T_rain_a", "T_rain_b", "T_rain_c"], ["T_round_a", "T_round_b"]
for y in np.arange(3024, 3084, 5.5): add_(tr_.choice(N_), 2566 + tr_.uniform(-2, 2), y + tr_.uniform(-1, 1), tr_.uniform(.45, .7))         # along the wall, north of the block
for y in np.arange(2990, 3022, 4.6): add_(tr_.choice(N_), 2570.5 + tr_.uniform(-.8, .8), y + tr_.uniform(-.8, .8), tr_.uniform(.22, .3))   # right in front: young trees
for x in np.arange(2446, 2572, 7.5): add_(tr_.choice(R_ + N_), x + tr_.uniform(-2, 2), 2978 + tr_.uniform(-1.5, 1.5), tr_.uniform(.5, .75)); add_(tr_.choice(N_), x + 3, 2970 + tr_.uniform(-1, 1), tr_.uniform(.6, .9))
for _ in range(26): add_(tr_.choice(R_ + N_), tr_.uniform(2446, 2556), tr_.uniform(3062, 3090), tr_.uniform(.4, .75))                      # the green corner to the north
for _ in range(900):                                                                                                                # weeds and bushes, never on the path
    x, y = tr_.uniform(2452, 2558), tr_.uniform(2986, 3060); d_ = np.hypot(PATH5[:, 0] - x, PATH5[:, 1] - y).min()
    if d_ > 5.5 and not (2504 < x < 2562 and 2988 < y < 3022) and len(new_["T_round_a"]) < 190: add_(tr_.choice(N_), x, y, tr_.uniform(.06, .15))
pts = {k_: np.concatenate([pts[k_], np.array(new_[k_]).reshape(-1, 5)]) for k_ in pts}
print("flats: field", round(ZF - LVL, 2), "over LVL; tree sizes", {k_: [round(v, 1) for v in KIND[k_].dimensions] for k_ in KIND}, flush=True)
