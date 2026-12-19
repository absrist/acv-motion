import json, numpy as np, cv2, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mss_probe import utm
D = "data/landsat_mss"; iid = "LT05_L2SP_144051_20070208_02_T1"
m = json.load(open(os.path.join(D, iid + "_meta.json"))); T = m["item_proj"]["proj:transform"]; zone = int(str(m["epsg"])[-2:])
B = {k: cv2.imread(os.path.join(D, "%s_%s.tif" % (iid, k)), cv2.IMREAD_UNCHANGED).astype(np.float32) * 2.75e-5 - 0.2 for k in ("green", "red", "nir08")}
P = {"ulsoor": (12.9830, 77.6200), "sankey": (13.0098, 77.5741), "hebbal": (13.0455, 77.5895), "bellandur": (12.9370, 77.6680),
     "madiwala": (12.9060, 77.6150), "lalbagh_lake": (12.9468, 77.5852), "agara": (12.9230, 77.6420), "kaikondrahalli": (12.9130, 77.6980),
     "puttenahalli_jp": (12.8900, 77.5830), "cubbon": (12.9763, 77.5929), "mg_road": (12.9752, 77.6065), "majestic": (12.9767, 77.5713), "farm_east": (12.9500, 77.7800)}
for nme, (la, lo) in P.items():
    E, N = utm(la, lo, zone); c = int(round((E - T[2]) / T[0] - 0.5)); r = int(round((N - T[5]) / T[4] - 0.5))
    w = {k: float(B[k][r - 1:r + 2, c - 1:c + 2].mean()) for k in B}
    print("  %-16s g %.3f r %.3f n %.3f ndwi %+.2f" % (nme, w["green"], w["red"], w["nir08"], (w["green"] - w["nir08"]) / (w["green"] + w["nir08"] + 1e-6)))
