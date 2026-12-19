import json, numpy as np, cv2, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "landsat_mss")
def utm(lat, lon, zone):
    a = 6378137.0; f = 1 / 298.257223563; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    ph = np.radians(lat); dl = np.radians(lon - (zone * 6 - 183)); c = 2 * np.sqrt(n) / (1 + n)
    t = np.sinh(np.arctanh(np.sin(ph)) - c * np.arctanh(c * np.sin(ph)))
    xi = np.arctan2(t, np.cos(dl)); eta = np.arctanh(np.sin(dl) / np.sqrt(1 + t * t))
    E = eta + sum(al[j] * np.cos(2 * (j + 1) * xi) * np.sinh(2 * (j + 1) * eta) for j in range(3))
    N = xi + sum(al[j] * np.sin(2 * (j + 1) * xi) * np.cosh(2 * (j + 1) * eta) for j in range(3))
    return 500000 + 0.9996 * A * E, 0.9996 * A * N
for iid in sys.argv[1:]:
    m = json.load(open(os.path.join(D, iid + "_meta.json"))); T = m["item_proj"]["proj:transform"]; zone = int(str(m["epsg"])[-2:])
    B = {k: cv2.imread(os.path.join(D, "%s_%s.tif" % (iid, k)), cv2.IMREAD_UNCHANGED) for k in ("green", "red", "nir08", "nir09")}
    print(iid, "T", T[:6], {k: (v.shape, v.dtype, int(v.max())) for k, v in B.items()})
    P = {"ulsoor": (12.9830, 77.6200), "sankey": (13.0098, 77.5741), "hebbal": (13.0455, 77.5895), "bellandur": (12.9370, 77.6680),
         "madiwala": (12.9060, 77.6150), "lalbagh_lake": (12.9468, 77.5852), "varthur": (12.9440, 77.7420), "hesaraghatta": (13.1390, 77.4870),
         "cubbon": (12.9763, 77.5929), "mg_road": (12.9752, 77.6065), "majestic": (12.9767, 77.5713), "farm_east": (12.9500, 77.7800), "farm_n": (13.10, 77.62)}
    for nme, (la, lo) in P.items():
        E, N = utm(la, lo, zone); col = (E - T[2]) / T[0]; row = (N - T[5]) / T[4]
        r, c = int(round(row)), int(round(col))
        v = {k: int(B[k][r, c]) for k in B}
        print("  %-13s px(%d,%d) g%3d r%3d n8 %3d n9 %3d" % (nme, c, r, v["green"], v["red"], v["nir08"], v["nir09"]))
