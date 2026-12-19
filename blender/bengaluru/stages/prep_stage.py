"""Bengaluru Blender stages, step 1 (PC): cut one stage's inputs out of the master terrain data.

  python -I prep_stage.py kaveri

Writes stages/<stage>/inputs/ (synced to the Mac through the motion repo, each file well under 50 MB):
  height.npz      ground height in decimetres (uint16) on the stage grid, + grid info
  land_col.jpg    land-cover colour in Monsoon Concrete tones (ESA WorldCover 2021, 10 m, CC BY 4.0)
  land_mask.png   R water, G built-up, B trees, A crops (fractions, for the shader)
  vectors.json    route, stations, rivers, places in stage metres (x east, y north of the stage centre)
Sources: AWS Terrain Tiles (z13), ESA WorldCover 2021, OpenStreetMap (ODbL), Microsoft building footprints (ODbL).
"""
import json, os, sys
import numpy as np
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = str(2 ** 31)
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
TER = os.path.join(HERE, "..", "terrain", "data")
STAGE = sys.argv[1] if len(sys.argv) > 1 else "kaveri"

STAGES = {
    # Ch 7.2: the Kaveri at Shiva Anicut -> TK Halli -> Harohalli -> Tataguni -> the city. Whole master grid, 45 m.
    "kaveri": dict(lat=(12.20, 13.20), lon=(77.10, 77.85), step=45.0, tex_px=9.0 * 2),
}
P = STAGES[STAGE]
OUT = os.path.join(HERE, STAGE, "inputs"); os.makedirs(OUT, exist_ok=True)

g = np.load(os.path.join(TER, "blr_grid.npz")); vec = json.load(open(os.path.join(TER, "blr_vectors.json")))
G = vec["grid"]
H = g["height"].astype(np.float32)                  # master grid: row 0 = south (prep_blr_terrain.py)
lat0, lat1 = P["lat"]; lon0, lon1 = P["lon"]
clat, clon = (lat0 + lat1) / 2, (lon0 + lon1) / 2
mx = G["mx"] * np.cos(np.radians(clat)) / np.cos(np.radians(G["clat"])); my = G["my"]
W = (lon1 - lon0) * mx; Hh = (lat1 - lat0) * my
nx = int(W // P["step"]) + 1; ny = int(Hh // P["step"]) + 1
# sample the master height grid (bilinear) at the stage grid points
r0 = (np.linspace(lat0, lat1, ny) - G["lat0"]) / (G["lat1"] - G["lat0"]) * (G["ny"] - 1)
c0 = (np.linspace(lon0, lon1, nx) - G["lon0"]) / (G["lon1"] - G["lon0"]) * (G["nx"] - 1)
mapx, mapy = np.meshgrid(c0.astype(np.float32), r0.astype(np.float32))
hs = cv2.remap(H, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
lakes = cv2.remap(g["lakes"].astype(np.float32), mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
grid = dict(nx=nx, ny=ny, step=P["step"], w=W, h=Hh, lat0=lat0, lat1=lat1, lon0=lon0, lon1=lon1, clat=clat, clon=clon, mx=mx, my=my)
np.savez_compressed(os.path.join(OUT, "height.npz"), dm=np.clip(hs * 10, 0, 65535).astype(np.uint16),
                    lakes=(lakes > 0.5).astype(np.uint8), grid=json.dumps(grid))
print("height", hs.shape, round(float(hs.min())), round(float(hs.max())), "m")

# ---- land cover textures (WorldCover rows run from lat 13.20 down, columns from lon 77.10, 1/12000 deg) ----
lc = np.load(os.path.join(TER, "landcover", "blr_wc2021_class.npy"))
R0, C0 = int(round((13.20 - lat1) * 12000)), int(round((lon0 - 77.10) * 12000))
R1, C1 = int(round((13.20 - lat0) * 12000)), int(round((lon1 - 77.10) * 12000))
lc = lc[R0:R1, C0:C1]
tw = int(round(W / P["tex_px"])); th = int(round(Hh / P["tex_px"]))


def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


# Monsoon Concrete land: slate greens, never bright; built-up = cool concrete; water = deep reservoir teal
COL = {10: "#2B3E33", 20: "#3F4C40", 30: "#4B5749", 40: "#57614D", 50: "#6C7271", 60: "#78756A",
       80: "#1F5254", 90: "#34554C", 0: "#4B5749", 95: "#2B3E33", 100: "#57614D"}
lut = np.zeros((256, 3), np.float32)
for k, c in COL.items(): lut[k] = hexc(c)
img = lut[lc]                                             # full 10 m colour
rng = np.random.default_rng(3)
for sc, amp in ((40, 0.10), (9, 0.06)):                   # soft mottling so fields and forest are not flat paint
    n = rng.random((lc.shape[0] // sc + 2, lc.shape[1] // sc + 2)).astype(np.float32)
    n = cv2.resize(n, (lc.shape[1], lc.shape[0]), interpolation=cv2.INTER_CUBIC)
    img *= (1 - amp / 2 + amp * n)[..., None]
col = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(OUT, "land_col.jpg"), np.clip(col[:, :, ::-1], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
m = np.stack([(lc == 80) | (lc == 90), lc == 50, lc == 10, lc == 40], -1).astype(np.float32) * 255
mask = cv2.resize(m, (tw, th), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(OUT, "land_mask.png"), mask[:, :, [2, 1, 0, 3]].astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
print("textures", tw, th, {f: round(os.path.getsize(os.path.join(OUT, f)) / 1e6, 1) for f in ("land_col.jpg", "land_mask.png")}, "MB")

# ---- vectors in stage metres ----
def to_xy(lat, lon): return [round((lon - clon) * mx, 1), round((lat - clat) * my, 1)]


def master_to_stage(flat):
    a = np.array(flat, np.float64).reshape(-1, 2)
    lon = a[:, 0] / G["mx"] + G["clon"]; lat = a[:, 1] / G["my"] + G["clat"]
    return np.stack([(lon - clon) * mx, (lat - clat) * my], 1).round(1).tolist()


V = {"grid": grid, "rivers": [], "pipeline": [], "canals": [], "works": [], "places": [], "roads": {}}
def flat_of(pts): return [c for p in pts for c in p]


for r in vec["kaveri"] + vec["rivers"]:
    if r.get("name") in ("Kaveri", "Kaveri river", "Shimsha", "Arkavathi", "Arkavati", "Kanva"):
        V["rivers"].append({"name": r["name"], "xy": master_to_stage(flat_of(r["pts"]))})
ww = os.path.join(TER, "blr_waterworks.json")
if os.path.exists(ww):
    W_ = json.load(open(ww))
    for l in W_["lines"]:
        nm = (l.get("name") or "").lower()
        a = np.array(l["xy"]).reshape(-1, 2); la_ = a[:, 1] / G["my"] + G["clat"]; lo_ = a[:, 0] / G["mx"] + G["clon"]
        source = (la_.max() < 12.36) and (lo_.min() > 77.13) and (lo_.max() < 77.21) and (la_.min() > 12.255)
        if l["kind"] == "man_made=pipeline" and ("cauvery" in nm or (source and l.get("substance") in ("water", None))):
            V["pipeline"].append({"name": l.get("name", "") or "source works", "xy": master_to_stage(l["xy"])})
        elif l["kind"] == "waterway=canal" and source:
            V["pipeline"].append({"name": "canal (source works)", "xy": master_to_stage(l["xy"])})
        elif l["kind"] in ("waterway=dam", "waterway=weir") and source:
            V["canals"].append({"kind": l["kind"], "name": l.get("name", ""), "xy": master_to_stage(l["xy"])})
        elif l["kind"] == "waterway=river" and any(k in nm for k in ("kaveri", "cauvery", "shimsha", "arkavat")):
            V["rivers"].append({"name": l.get("name", ""), "xy": master_to_stage(l["xy"])})
    for p in W_["points"]:
        if p["kind"] in ("man_made=pumping_station", "man_made=water_works", "man_made=reservoir_covered"):
            V["works"].append({**p, "x": to_xy(p["lat"], p["lon"])[0], "y": to_xy(p["lat"], p["lon"])[1]})
# the works, checked on Google Maps + OSM (2026-12-19): the stations sit on the pipeline, not in the town centres
WORKS = [("Shiva Anicut", "intake: weir on the Kaveri (OSM weir; our reading of the anicut)", 12.2705, 77.1665),
         ("Shiva Balancing Reservoir", "source works", 12.2985, 77.1545),
         ("Netkal Balancing Reservoir", "start of the Cauvery Water Pipeline (OSM)", 12.3385, 77.1603),
         ("TK Halli", "treatment + pumping stage 1 (Torekadanahalli WTP, OSM)", 12.40826, 77.20161),
         ("Harohalli", "pumping stage 2 (BWSSB, Google Maps, on the OSM pipeline)", 12.6725, 77.4574),
         ("Tataguni", "pumping stage 3 (Tataguni Pumping Station 500 MLD, OSM)", 12.84629, 77.51671)]
for nm_, role, la, lo in WORKS:
    V["places"].append({"name": nm_, "kind": "station", "role": role, "lat": la, "lon": lo, "xy": to_xy(la, lo)})
for s in vec["places"]:
    V["places"].append({"name": s["name"], "kind": "place", "lat": s["lat"], "lon": s["lon"], "xy": to_xy(s["lat"], s["lon"])})
for r in vec["radials"]:
    V["roads"].setdefault("radial", []).append({"name": r["name"], "xy": master_to_stage(flat_of(r["pts"]))})
for k in ("orr", "nice"):
    V["roads"][k] = [master_to_stage(flat_of(line)) for line in vec[k]]
V["roads"]["outline"] = [master_to_stage(flat_of(vec["outline"]))]
json.dump(V, open(os.path.join(OUT, "vectors.json"), "w"))
print("vectors", {k: len(v) for k, v in V.items() if isinstance(v, list)})
