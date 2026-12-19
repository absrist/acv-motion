"""Water bodies of 1973 and 2007, same season, from two satellite pictures: Landsat 1 MSS of 22 Jan 1973 and
Landsat 5 TM of 8 Feb 2007 (both USGS Landsat Collection 2, public domain; via Microsoft Planetary Computer).
Each 1973 water body is marked as still water in 2007 or lost by 2007. (Older notes below were for 1973 vs today.)
Water bodies of 1973 from the Landsat 1 MSS scene of 22 Jan 1973 (USGS Landsat Collection 2, public domain;
fetched from Microsoft Planetary Computer). Resampled onto the master 30 m grid (blr_grid), split into water bodies,
each marked as surviving (still water today: OSM + WorldCover master lake mask) or lost; lost ones also say whether
the 1984-2021 satellite record (JRC GSW) still saw water there (then lost after 1984) or not (lost 1973-1984).
Writes data/lakes1973.npz. Usage: python -I lakes_1973_2007.py [ndwi] [nir_max] [min_cells] [nir07_max] [--save]"""
import json, os, sys, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data")
IID = "LM01_L1TP_154051_19730122_02_T2"
NDWI_T = float(sys.argv[1]) if len(sys.argv) > 1 else 0.22
NIR_T = float(sys.argv[2]) if len(sys.argv) > 2 else 45
MINC = int(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 8   # 30 m cells (8 = 0.72 ha = two MSS pixels)
NIR07 = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else 0.105
IID07 = "LT05_L2SP_144051_20070208_02_T1"


def utm(lat, lon, zone):
    a = 6378137.0; f = 1 / 298.257223563; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    ph = np.radians(lat); dl = np.radians(lon - (zone * 6 - 183)); c = 2 * np.sqrt(n) / (1 + n)
    t = np.sinh(np.arctanh(np.sin(ph)) - c * np.arctanh(c * np.sin(ph)))
    xi = np.arctan2(t, np.cos(dl)); eta = np.arctanh(np.sin(dl) / np.sqrt(1 + t * t))
    E = eta + sum(al[j] * np.cos(2 * (j + 1) * xi) * np.sinh(2 * (j + 1) * eta) for j in range(3))
    N = xi + sum(al[j] * np.sin(2 * (j + 1) * xi) * np.cosh(2 * (j + 1) * eta) for j in range(3))
    return 500000 + 0.9996 * A * E, 0.9996 * A * N


V = json.load(open(os.path.join(D, "blr_vectors.json"))); G = V["grid"]
grid = np.load(os.path.join(D, "blr_grid.npz")); TODAY = grid["lakes"] > 0          # row 0 = south
ny, nx = G["ny"], G["nx"]
lat = G["lat0"] + np.arange(ny) / (ny - 1) * (G["lat1"] - G["lat0"])
lon = G["lon0"] + np.arange(nx) / (nx - 1) * (G["lon1"] - G["lon0"])
LON, LAT = np.meshgrid(lon, lat)
m = json.load(open(os.path.join(D, "landsat_mss", IID + "_meta.json"))); T = m["item_proj"]["proj:transform"]; zone = int(str(m["epsg"])[-2:])
E, N = utm(LAT, LON, zone); mx_ = ((E - T[2]) / T[0] - 0.5).astype(np.float32); my_ = ((N - T[5]) / T[4] - 0.5).astype(np.float32)
B = {k: cv2.imread(os.path.join(D, "landsat_mss", "%s_%s.tif" % (IID, k)), cv2.IMREAD_UNCHANGED).astype(np.float32) for k in ("green", "nir09")}
g = cv2.remap(B["green"], mx_, my_, cv2.INTER_LINEAR); n9 = cv2.remap(B["nir09"], mx_, my_, cv2.INTER_LINEAR)
ndwi = (g - n9) / np.maximum(g + n9, 1)
W = ((ndwi > NDWI_T) & (n9 < NIR_T) & (g > 20)).astype(np.uint8)
W = cv2.morphologyEx(W, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
nl, lab, st, cen = cv2.connectedComponentsWithStats(W, connectivity=8)
# 2007 (Landsat 5 TM surface reflectance): lakes then were muddy or weedy, so water = low near-infrared, not NDWI
m7 = json.load(open(os.path.join(D, "landsat_mss", IID07 + "_meta.json"))); T7 = m7["item_proj"]["proj:transform"]; z7 = int(str(m7["epsg"])[-2:])
E7, N7 = utm(LAT, LON, z7); mx7 = ((E7 - T7[2]) / T7[0] - 0.5).astype(np.float32); my7 = ((N7 - T7[5]) / T7[4] - 0.5).astype(np.float32)
B7 = {k: cv2.imread(os.path.join(D, "landsat_mss", "%s_%s.tif" % (IID07, k)), cv2.IMREAD_UNCHANGED).astype(np.float32) * 2.75e-5 - 0.2 for k in ("green", "nir08")}
g7 = cv2.blur(cv2.remap(B7["green"], mx7, my7, cv2.INTER_LINEAR), (2, 2)); n7 = cv2.blur(cv2.remap(B7["nir08"], mx7, my7, cv2.INTER_LINEAR), (2, 2))
W07 = ((n7 < NIR07) & (n7 > -0.05) & (g7 < 0.14) & ((g7 - n7) / np.maximum(g7 + n7, 1e-3) > -0.25)).astype(np.uint8)
W07 = cv2.morphologyEx(W07, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
nl7, lab7, st7, cen7 = cv2.connectedComponentsWithStats(W07, connectivity=8)
W07 = np.isin(lab7, np.where(st7[:, cv2.CC_STAT_AREA] >= MINC)[0][1:]).astype(np.uint8)
# the city outline (OSM relation 7902476, local metres of ll2m) as a grid mask
ol = np.array(V["outline"], np.float64)
olat = ol[:, 1] / G["my"] + G["clat"]; olon = ol[:, 0] / G["mx"] + G["clon"]
pc = np.stack([(olon - G["lon0"]) / (G["lon1"] - G["lon0"]) * (nx - 1), (olat - G["lat0"]) / (G["lat1"] - G["lat0"]) * (ny - 1)], 1)
CITY = np.zeros((ny, nx), np.uint8); cv2.fillPoly(CITY, [np.round(pc).astype(np.int32)], 1)
GSW = np.load(os.path.join(D, "gsw", "blr_transitions.npy"))      # 0.00025 deg, row 0 = 13.25 N, col 0 = 77.05 E
gr = np.clip(((13.25 - LAT) / 0.00025).astype(np.int64), 0, GSW.shape[0] - 1); gc = np.clip(((LON - 77.05) / 0.00025).astype(np.int64), 0, GSW.shape[1] - 1)
GS = GSW[gr, gc]; GSEEN = np.isin(GS, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10))
TOD = cv2.dilate(W07, np.ones((5, 5), np.uint8)) > 0     # still water in 2007 (was: today's master lake mask)
area = st[1:, cv2.CC_STAT_AREA]; keep = np.where(area >= MINC)[0] + 1
inc = np.array([CITY[int(round(cen[i][1])), int(round(cen[i][0]))] for i in keep], bool)
surv, kind = [], []
for i in keep:
    mm = lab == i if False else None
    ys, xs = np.nonzero(lab[st[i, 1]:st[i, 1] + st[i, 3], st[i, 0]:st[i, 0] + st[i, 2]] == i); ys = ys + st[i, 1]; xs = xs + st[i, 0]
    s = TOD[ys, xs].mean() > 0.1
    surv.append(s); kind.append(0 if s else (1 if GSEEN[ys, xs].mean() > 0.15 else 2))
surv = np.array(surv); kind = np.array(kind)
print("thresholds ndwi>%.2f nir<%d min %d cells: water bodies in the whole box %d; in the city outline %d (surviving %d, lost %d: after 1984 %d, 1973-84 %d)" % (
    NDWI_T, NIR_T, MINC, len(keep), inc.sum(), (surv & inc).sum(), (~surv & inc).sum(), ((kind == 1) & inc).sum(), ((kind == 2) & inc).sum()))
print("areas in city (ha): 1973 water %.0f; surviving bodies %.0f" % (area[keep - 1][inc].sum() * 0.09, area[keep - 1][inc & surv].sum() * 0.09))
inc7 = [CITY[int(round(cen7[i][1])), int(round(cen7[i][0]))] for i in range(1, nl7) if st7[i, cv2.CC_STAT_AREA] >= MINC]
print("2007: water bodies in the city outline %d, water %.0f ha" % (int(np.sum(inc7)), (W07.astype(bool) & (CITY > 0)).sum() * 0.09))
if "--save" in sys.argv:
    labk = np.zeros(nl, np.int32); labk[keep] = np.arange(1, len(keep) + 1)
    np.savez_compressed(os.path.join(D, "lakes1973.npz"), lab=labk[lab].astype(np.int32), surv=surv, kind=kind, incity=inc, w07=W07,
                        area_cells=area[keep - 1].astype(np.int32), cx=cen[keep][:, 0].astype(np.float32), cy=cen[keep][:, 1].astype(np.float32),
                        meta=json.dumps({"scene": IID, "scene07": IID07, "nir07": NIR07, "ndwi": NDWI_T, "nir": NIR_T, "min_cells": MINC, "grid": "blr_grid 30 m, row 0 south"}))
    print("saved data/lakes1973.npz")
    # a check picture: 1973 water (blue = surviving, red = lost before 1984, orange = lost after) over today's lakes (grey), city outline
    y0, y1, x0, x1 = int(pc[:, 1].min()) - 40, int(pc[:, 1].max()) + 40, int(pc[:, 0].min()) - 40, int(pc[:, 0].max()) + 40
    img = np.full((y1 - y0, x1 - x0, 3), 245, np.uint8)
    img[W07[y0:y1, x0:x1] > 0] = (170, 170, 170)
    colmap = {0: (217, 163, 79), 1: (40, 140, 240), 2: (50, 50, 215)}
    sub = lab[y0:y1, x0:x1]
    for j, i in enumerate(keep):
        img[sub == i] = colmap[int(kind[j])]
    cv2.polylines(img, [np.round(pc - [x0, y0]).astype(np.int32)], True, (60, 60, 60), 1)
    cv2.imwrite(os.path.join(D, "lakes1973_2007_check.png"), img[::-1])
