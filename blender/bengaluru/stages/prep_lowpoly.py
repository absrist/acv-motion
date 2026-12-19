"""Prep for build_lowpoly.py (runs in the ComfyUI venv: numpy + OpenCV; Blender's Python has no cv2).

  python -I prep_lowpoly.py <stage>

Writes stages/<stage>/inputs/lowpoly.npz:
  dem_s   smoothed real heights (m), row 0 = south
  cls     facet colour class per 200 m from the Google satellite mosaic: 0 land, 1 green, 2 forest, 3 built
  wmask   lakes + reservoirs (OSM polygons) per 60 m
  lake_xy, lake_n   simplified lake outlines (stage metres), flat lists + sizes
"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); STAGE = sys.argv[1]
IN = os.path.join(HERE, STAGE, "inputs"); TER = os.path.join(HERE, "..", "terrain", "data")
z = np.load(os.path.join(IN, "height.npz")); g = json.loads(str(z["grid"]))
dem = z["dm"].astype(np.float32) / 10.0
dem_s = cv2.GaussianBlur(dem, (0, 0), 1.2)
x0, y0 = -g["w"] / 2, -g["h"] / 2

sat = cv2.imread(os.path.join(IN, "land_sat.jpg")).astype(np.float32)[::-1] / 255.0      # row 0 = south
cell = 200.0; cw, ch = int(g["w"] / cell), int(g["h"] / cell)
sc = cv2.resize(cv2.GaussianBlur(sat, (0, 0), 3), (cw, ch), interpolation=cv2.INTER_AREA)
B, G_, R = sc[..., 0], sc[..., 1], sc[..., 2]; sm = B + G_ + R + 1e-4
exg = (2 * G_ - R - B) / sm; bri = sm / 3; sv = (sc.max(-1) - sc.min(-1)) / (sc.max(-1) + 1e-4)
T1, T2 = float(os.environ.get("BLR_T1", "0.035")), float(os.environ.get("BLR_T2", "0.075"))
cls = np.zeros((ch, cw), np.uint8)
cls[exg > T1] = 1
cls[(exg > T2) | ((exg > T1 + 0.005) & (bri < 0.27))] = 2
cls[(sv < 0.20) & (bri > 0.40) & (exg < 0.03)] = 3
cls = cv2.medianBlur(cv2.medianBlur(cls, 5), 5)          # big calm patches, like Google terrain
print("classes %", [round(float((cls == i).mean()) * 100, 1) for i in range(4)])

M = json.load(open(os.path.join(TER, "blr_vectors.json")))["grid"]
WW = json.load(open(os.path.join(TER, "blr_waterworks_wide.json")))
res = 60.0; ww, wh = int(g["w"] / res), int(g["h"] / res)
wmask = np.zeros((wh, ww), np.uint8)
for l in WW["lines"]:
    if l["kind"] in ("natural=water", "landuse=reservoir"):
        a = np.asarray(l["xy"], np.float64).reshape(-1, 2)
        lon = a[:, 0] / M["mx"] + M["clon"]; lat = a[:, 1] / M["my"] + M["clat"]
        px = ((lon - g["clon"]) * g["mx"] - x0) / res; py = ((lat - g["clat"]) * g["my"] - y0) / res
        pp = np.round(np.stack([px, py], 1)).astype(np.int32)
        if len(pp) >= 3: cv2.fillPoly(wmask, [pp], 255)
cnts, _ = cv2.findContours(wmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
LX, LN = [], []
for cn in cnts:
    if cv2.contourArea(cn) < 4: continue
    ap = cv2.approxPolyDP(cn, 1.2, True)[:, 0, :].astype(np.float64)
    if len(ap) < 3: continue
    LX.append(np.stack([ap[:, 0] * res + x0, ap[:, 1] * res + y0], 1)); LN.append(len(ap))
print("water %", round(float((wmask > 0).mean()) * 100, 2), "lakes", len(LN))
np.savez_compressed(os.path.join(IN, "lowpoly.npz"), dem_s=dem_s, cls=cls, wmask=wmask,
                    lake_xy=np.concatenate(LX).astype(np.float32) if LX else np.zeros((0, 2), np.float32),
                    lake_n=np.array(LN, np.int32), cell=cell, wres=res)
print("wrote lowpoly.npz")
