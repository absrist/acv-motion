# Build part of UL_PLACE=market (Commercial Street, shot 5.7), run inside build_ulsoor.py. No trees stand in the street: Google's satellite picture shows none.
# Shops, signs and the wet street come at render time: UL_BLOCK=signs_block.py.
_q = np.r_[0, np.cumsum(D["road_minor_n"].astype(int))]; _L = D["road_minor_pts"][_q[1167]:_q[1168]].astype(float); _a, _b = _L[0], _L[-1]; _u = (_b - _a) / np.linalg.norm(_b - _a); cut = 0
for k_, A_ in list(pts.items()):
    A_ = np.asarray(A_, float)
    if not len(A_): continue
    s_, t_ = (A_[:, :2] - _a) @ _u, np.abs((A_[:, :2] - _a) @ np.array([_u[1], -_u[0]])); m_ = (s_ > -45) & (s_ < np.linalg.norm(_b - _a) + 15) & (t_ < 16); cut += int(m_.sum()); pts[k_] = A_[~m_]
log("market: trees taken out of the street", cut)
