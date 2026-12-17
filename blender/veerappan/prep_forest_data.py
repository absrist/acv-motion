"""Prepare terrain + masks + vectors for the Veerappan clay forest model.

Inputs (in data/): terrarium/13_x_y.png (AWS elevation tiles), area.osm (OSM API),
satellite capture veer_ref_wide.png (+ .json) from gmap_capture.mjs.
Outputs (in data/): grid.npz (height, water, field masks on a regular metre grid)
and vectors.json (roads, border, places) in local metres.

Run with the ComfyUI venv python (numpy, PIL, opencv):
  python -I prep_forest_data.py
"""
import json, math, os, glob
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
GMAP = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\motion\acv-remotion\public\gmap"

# Area of the model (lon/lat) and grid step
LON0, LON1, LAT0, LAT1 = 77.60, 77.84, 11.98, 12.16
CLAT, CLON = (LAT0 + LAT1) / 2, (LON0 + LON1) / 2
STEP = 20.0  # metres per grid cell
MX = 111320.0 * math.cos(math.radians(CLAT))
MY = 110574.0


def to_local(lat, lon):
    return (lon - CLON) * MX, (lat - CLAT) * MY


W = (LON1 - LON0) * MX
H = (LAT1 - LAT0) * MY
NX, NY = int(W / STEP) + 1, int(H / STEP) + 1
xs = np.linspace(-W / 2, W / 2, NX)
ys = np.linspace(-H / 2, H / 2, NY)  # south -> north
GX, GY = np.meshgrid(xs, ys)
GLON = CLON + GX / MX
GLAT = CLAT + GY / MY


def merc_px(lat, lon, z, scale=1.0):
    n = 256 * (2 ** z) * scale
    x = (lon + 180.0) / 360.0 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def merc_px_arr(lat, lon, z, scale=1.0):
    n = 256 * (2 ** z) * scale
    x = (lon + 180.0) / 360.0 * n
    y = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n
    return x, y


# ---------- elevation ----------
tiles = {}
for p in glob.glob(os.path.join(DATA, "terrarium", "13_*.png")):
    _, x, y = os.path.basename(p)[:-4].split("_")
    tiles[(int(x), int(y))] = p
txs = sorted({k[0] for k in tiles}); tys = sorted({k[1] for k in tiles})
mos = np.zeros((len(tys) * 256, len(txs) * 256), np.float32)
for (x, y), p in tiles.items():
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    mos[(y - tys[0]) * 256:(y - tys[0] + 1) * 256, (x - txs[0]) * 256:(x - txs[0] + 1) * 256] = h
px, py = merc_px_arr(GLAT, GLON, 13)
px -= txs[0] * 256; py -= tys[0] * 256
height = cv2.remap(mos, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC)

# ---------- satellite masks ----------
meta = json.load(open(os.path.join(GMAP, "veer_ref_wide.json")))
sat = np.asarray(Image.open(os.path.join(GMAP, "veer_ref_wide.png")).convert("RGB")).astype(np.float32) / 255
sh, sw = sat.shape[:2]
cx, cy = merc_px(meta["lat"], meta["lon"], meta["zoom"], meta["dsf"])
spx, spy = merc_px_arr(GLAT, GLON, meta["zoom"], meta["dsf"])
spx = spx - cx + sw / 2; spy = spy - cy + sh / 2
samp = cv2.remap(sat, spx.astype(np.float32), spy.astype(np.float32), cv2.INTER_LINEAR)
r, g, b = samp[..., 0], samp[..., 1], samp[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
# open land (fields, villages, bare): warm and bright
field = (r - g > 0.035) & (lum > 0.36)


# water: OSM multipolygons (Kaveri river area, Mettur reservoir) + closed water ways
def osm_water_rings():
    rings = []
    files = glob.glob(os.path.join(DATA, "rel_*.osm")) + [os.path.join(DATA, "area.osm")]
    for f in files:
        rt = ET.parse(f).getroot()
        nd = {e.get("id"): (float(e.get("lat")), float(e.get("lon"))) for e in rt.iter("node")}
        wy = {e.get("id"): [n.get("ref") for n in e.findall("nd")] for e in rt.iter("way")}
        if os.path.basename(f) == "area.osm":
            for e in rt.iter("way"):
                t = {x.get("k"): x.get("v") for x in e.findall("tag")}
                refs = wy[e.get("id")]
                if t.get("natural") == "water" and refs[0] == refs[-1] and all(r_ in nd for r_ in refs):
                    rings.append(("outer", [nd[r_] for r_ in refs]))
            continue
        for rel in rt.iter("relation"):
            t = {x.get("k"): x.get("v") for x in rel.findall("tag")}
            if t.get("natural") != "water":
                continue
            for role in ("outer", "inner"):
                segs = [wy[m.get("ref")] for m in rel.findall("member")
                        if m.get("type") == "way" and m.get("role") == role and m.get("ref") in wy]
                segs = [s for s in segs if all(r_ in nd for r_ in s)]
                while segs:  # join ways end to end into closed rings
                    ring = list(segs.pop(0))
                    grown = True
                    while ring[0] != ring[-1] and grown:
                        grown = False
                        for i, s in enumerate(segs):
                            if s[0] == ring[-1]:
                                ring += s[1:]
                            elif s[-1] == ring[-1]:
                                ring += s[::-1][1:]
                            elif s[-1] == ring[0]:
                                ring = s[:-1] + ring
                            elif s[0] == ring[0]:
                                ring = s[::-1][:-1] + ring
                            else:
                                continue
                            segs.pop(i); grown = True; break
                    rings.append((role, [nd[r_] for r_ in ring]))
    return rings


water = np.zeros((NY, NX), np.uint8)
inner = np.zeros((NY, NX), np.uint8)
for role, pts in osm_water_rings():
    poly = np.array([[((lon - CLON) * MX + W / 2) / STEP, ((lat - CLAT) * MY + H / 2) / STEP] for lat, lon in pts],
                    np.float32)
    cv2.fillPoly(water if role == "outer" else inner, [np.round(poly * 4).astype(np.int32)], 1, shift=2)
water = (water & (1 - inner)).astype(np.uint8)
field = cv2.morphologyEx(field.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
field = cv2.GaussianBlur(field.astype(np.float32), (0, 0), 2.0) > 0.45
field &= water == 0

# ---------- OSM vectors ----------
root = ET.parse(os.path.join(DATA, "area.osm")).getroot()
nodes = {e.get("id"): (float(e.get("lat")), float(e.get("lon"))) for e in root.iter("node")}
ways = {}
for e in root.iter("way"):
    ways[e.get("id")] = (e, [nd.get("ref") for nd in e.findall("nd")])
vec = {"roads": [], "border": [], "places": [], "rivers": []}


def line(refs):
    pts = [to_local(*nodes[r]) for r in refs if r in nodes]
    return [[round(x, 1), round(y, 1)] for x, y in pts]


for wid, (e, refs) in ways.items():
    tags = {t.get("k"): t.get("v") for t in e.findall("tag")}
    hw = tags.get("highway")
    if hw in ("secondary", "tertiary", "unclassified", "primary", "trunk"):
        vec["roads"].append({"cls": hw, "pts": line(refs)})
    if tags.get("waterway") == "river":
        vec["rivers"].append(line(refs))
border_ways = set()
for rel in root.iter("relation"):
    tags = {t.get("k"): t.get("v") for t in rel.findall("tag")}
    if tags.get("boundary") == "administrative" and tags.get("admin_level") == "4":
        for m in rel.findall("member"):
            if m.get("type") == "way":
                border_ways.add(m.get("ref"))
for wid, (e, refs) in ways.items():
    tags = {t.get("k"): t.get("v") for t in e.findall("tag")}
    if tags.get("admin_level") == "4" and tags.get("boundary") == "administrative":
        border_ways.add(wid)
for wid in border_ways:
    if wid in ways:
        pts = line(ways[wid][1])
        if len(pts) > 1:
            vec["border"].append(pts)
for e in root.iter("node"):
    tags = {t.get("k"): t.get("v") for t in e.findall("tag")}
    if tags.get("place") in ("village", "hamlet", "town") and tags.get("name"):
        x, y = to_local(float(e.get("lat")), float(e.get("lon")))
        vec["places"].append({"name": tags["name"], "x": round(x, 1), "y": round(y, 1), "kind": tags["place"]})
vec["grid"] = {"nx": NX, "ny": NY, "step": STEP, "w": W, "h": H,
               "lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1, "clat": CLAT, "clon": CLON}

np.savez_compressed(os.path.join(DATA, "grid.npz"), height=height.astype(np.float32),
                    water=water.astype(np.uint8), field=field.astype(np.uint8))
json.dump(vec, open(os.path.join(DATA, "vectors.json"), "w"))

# preview for checking against the satellite
hn = (height - height.min()) / (np.ptp(height) + 1e-6)
hill = cv2.cvtColor((hn * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
prev = hill.copy()
prev[field.astype(bool)] = (90, 160, 220)
prev[water.astype(bool)] = (200, 120, 40)
prev = np.flipud(prev)
cv2.imwrite(os.path.join(DATA, "preview_masks.jpg"), prev)
cv2.imwrite(os.path.join(DATA, "preview_sat.jpg"), np.flipud((samp[..., ::-1] * 255).astype(np.uint8)))
print("grid", NX, NY, "height", float(height.min()), float(height.max()),
      "water%", round(float(water.mean() * 100), 1), "field%", round(float(field.mean() * 100), 1),
      "roads", len(vec["roads"]), "border parts", len(vec["border"]), "places", len(vec["places"]))
