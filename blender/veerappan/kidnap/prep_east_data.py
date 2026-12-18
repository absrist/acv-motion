"""Veerappan CH10 (kidnap route): terrain, masks and vectors for the EAST clay stage (2026-12-19, overnight).

Copy of prep_region_data.py for the second stage: the zone's south edge to Erode, Anthiyur, Bhavani and the Kaveri
up to Mettur (S11 Govindaraj to Erode, S13 the release night, S14 the Kaveri side). Raw data: fetch_east_data.py.
Outputs go to data_east/ with the same file names, so build_plate.py / render_plate.py read them for plates K06+.

Same method as the CH01 model (../prep_forest_data.py), for the kidnap area: the Talavadi plateau, the
Thalavadi - Thalamalai forests, Hasanur, Dimbam and Bannari (lon 76.86-77.41, lat 11.46-12.00).

Inputs (data/): terrarium/13_x_y.png (AWS Terrarium elevation tiles), region.osm (OSM API tiles, merged by
../../osm_tiles_merge.py), and the satellite capture kidnap_region_sat.png (+ .json) from gmap_capture.mjs
(used only to tell open land from forest; never shown on screen).
Outputs (data/): region_grid.npz (height, water, field, zone masks on a metre grid), region_vectors.json
(roads, rivers, places, the zone outline, grid info) and preview_region_*.jpg for checking against the satellite.

Run with the ComfyUI venv python (numpy, PIL, opencv):  python -I prep_region_data.py
"""
import json, math, os, glob, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import cv2

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_east")
GMAP = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\motion\acv-remotion\public\gmap"

LON0, LON1, LAT0, LAT1 = 77.00, 77.86, 11.16, 11.82     # 11.16: grown south (2026-12-19)
CLAT, CLON = (LAT0 + LAT1) / 2, (LON0 + LON1) / 2
STEP = 35.0
MX = 111320.0 * math.cos(math.radians(CLAT))
MY = 110574.0
W = (LON1 - LON0) * MX
H = (LAT1 - LAT0) * MY
NX, NY = int(W / STEP) + 1, int(H / STEP) + 1
xs = np.linspace(-W / 2, W / 2, NX)
ys = np.linspace(-H / 2, H / 2, NY)      # south -> north
GX, GY = np.meshgrid(xs, ys)
GLON = CLON + GX / MX
GLAT = CLAT + GY / MY

# the forests named in the reports (hand outline from the plan sheet); the zone itself = forest inside it
ZONE = [(11.738, 76.990), (11.732, 77.045), (11.700, 77.100), (11.655, 77.118), (11.600, 77.122),
        (11.572, 77.112), (11.566, 77.060), (11.585, 77.005), (11.630, 76.975), (11.690, 76.972)]


def to_local(lat, lon):
    return (lon - CLON) * MX, (lat - CLAT) * MY


def to_grid(lat, lon):
    x, y = to_local(lat, lon)
    return (x + W / 2) / STEP, (y + H / 2) / STEP


def merc_px_arr(lat, lon, z, scale=1.0):
    n = 256 * (2 ** z) * scale
    return (lon + 180.0) / 360.0 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n


# ---------- elevation ----------
tiles = {}
for p in glob.glob(os.path.join(DATA, "terrarium", "13_*.png")):
    _, x, y = os.path.basename(p)[:-4].split("_")
    tiles[(int(x), int(y))] = p
txs = sorted({k[0] for k in tiles}); tys = sorted({k[1] for k in tiles})
mos = np.zeros((len(tys) * 256, len(txs) * 256), np.float32)
for (x, y), p in tiles.items():
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    mos[(y - tys[0]) * 256:(y - tys[0] + 1) * 256, (x - txs[0]) * 256:(x - txs[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
px, py = merc_px_arr(GLAT, GLON, 13)
height = cv2.remap(mos, (px - txs[0] * 256).astype(np.float32), (py - tys[0] * 256).astype(np.float32), cv2.INTER_CUBIC)

# ---------- satellite: open land (fields, villages) vs forest ----------
meta = json.load(open(os.path.join(GMAP, "kidnap_east2_sat.json")))
sat = np.asarray(Image.open(os.path.join(GMAP, "kidnap_east2_sat.png")).convert("RGB")).astype(np.float32) / 255
sh, sw = sat.shape[:2]
cx, cy = merc_px_arr(np.array(meta["lat"]), np.array(meta["lon"]), meta["zoom"], meta["dsf"])
spx, spy = merc_px_arr(GLAT, GLON, meta["zoom"], meta["dsf"])
samp = cv2.remap(sat, (spx - cx + sw / 2).astype(np.float32), (spy - cy + sh / 2).astype(np.float32), cv2.INTER_AREA)
r, g, b = samp[..., 0], samp[..., 1], samp[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
# fields read as a fine patchwork: measure local contrast (the dry scrub in the gorges is smooth)
lstd = cv2.GaussianBlur(lum * lum, (0, 0), 2.0) - cv2.GaussianBlur(lum, (0, 0), 2.0) ** 2
lstd = np.sqrt(np.maximum(lstd, 0))
warm = (r - g > 0.02) & (lum > 0.30)
field = warm & ((lstd > 0.022) | (lum > 0.40))

# ---------- water: OSM areas (closed ways, multipolygons) + rivers as lines ----------
root = ET.parse(os.path.join(DATA, "east.osm")).getroot()
_seen = {(e.tag, e.get("id")) for e in root}
for extra in ("east_south.osm",):                     # the southern strip, fetched separately
    if os.path.exists(os.path.join(DATA, extra)):
        for e in ET.parse(os.path.join(DATA, extra)).getroot():
            if e.tag in ("node", "way", "relation") and (e.tag, e.get("id")) not in _seen:
                root.append(e); _seen.add((e.tag, e.get("id")))
nodes = {e.get("id"): (float(e.get("lat")), float(e.get("lon"))) for e in root.iter("node")}
ways = {e.get("id"): e for e in root.iter("way")}
wrefs = {k: [n.get("ref") for n in e.findall("nd")] for k, e in ways.items()}
tags_of = lambda e: {t.get("k"): t.get("v") for t in e.findall("tag")}


def is_water(t):
    return t.get("natural") == "water" or t.get("waterway") == "riverbank" or t.get("landuse") == "reservoir"


water = np.zeros((NY, NX), np.uint8); inner = np.zeros((NY, NX), np.uint8)


def fill(mask, pts):
    poly = np.array([to_grid(la, lo) for la, lo in pts], np.float32)
    cv2.fillPoly(mask, [np.round(poly * 4).astype(np.int32)], 1, shift=2)


for k, e in ways.items():
    rf = wrefs[k]
    if is_water(tags_of(e)) and rf[0] == rf[-1] and all(x in nodes for x in rf):
        fill(water, [nodes[x] for x in rf])
n_rel = 0
for rel in root.iter("relation"):
    t = tags_of(rel)
    if not is_water(t):
        continue
    n_rel += 1
    for role in ("outer", "inner"):
        segs = [wrefs[m.get("ref")] for m in rel.findall("member")
                if m.get("type") == "way" and m.get("role") == role and m.get("ref") in wrefs]
        segs = [s for s in segs if all(x in nodes for x in s)]
        while segs:
            ring = list(segs.pop(0)); grown = True
            while ring[0] != ring[-1] and grown:
                grown = False
                for i, s in enumerate(segs):
                    if s[0] == ring[-1]: ring += s[1:]
                    elif s[-1] == ring[-1]: ring += s[::-1][1:]
                    elif s[-1] == ring[0]: ring = s[:-1] + ring
                    elif s[0] == ring[0]: ring = s[::-1][:-1] + ring
                    else: continue
                    segs.pop(i); grown = True; break
            if len(ring) > 3:
                fill(water if role == "outer" else inner, [nodes[x] for x in ring])
water = water & (1 - inner)
vec = {"roads": [], "rivers": [], "places": []}


def line(refs):
    return [[round(v, 1) for v in to_local(*nodes[x])] for x in refs if x in nodes]


for k, e in ways.items():
    t = tags_of(e); hw = t.get("highway")
    if hw in ("trunk", "primary", "secondary", "tertiary", "trunk_link", "primary_link"):
        vec["roads"].append({"cls": hw.replace("_link", ""), "name": t.get("name", ""), "ref": t.get("ref", ""), "pts": line(wrefs[k])})
    if t.get("waterway") == "river":
        pts = line(wrefs[k])
        if len(pts) > 1:
            vec["rivers"].append({"name": t.get("name", ""), "pts": pts})
            poly = np.array([[(x + W / 2) / STEP, (y + H / 2) / STEP] for x, y in pts], np.float32)
            cv2.polylines(water, [np.round(poly * 4).astype(np.int32)], False, 1, thickness=2, shift=2)
for e in root.iter("node"):
    t = tags_of(e)
    if t.get("place") in ("village", "hamlet", "town", "suburb", "city") and t.get("name"):
        x, y = to_local(float(e.get("lat")), float(e.get("lon")))
        if abs(x) < W / 2 and abs(y) < H / 2:
            vec["places"].append({"name": t.get("name:en") or t["name"], "x": round(x, 1), "y": round(y, 1), "kind": t["place"]})

water = water.astype(np.uint8)
# road corridors: no trees on them (the regional stage uses big tree blobs, so the strip is wider than the road)
road = np.zeros((NY, NX), np.uint8)
for r_ in vec["roads"]:
    poly = np.array([[(x + W / 2) / STEP, (y + H / 2) / STEP] for x, y in r_["pts"]], np.float32)
    if len(poly) > 1:
        cv2.polylines(road, [np.round(poly * 4).astype(np.int32)], False, 1, thickness=4 if r_["cls"] != "tertiary" else 3, shift=2)
field = cv2.morphologyEx(field.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
field = (cv2.GaussianBlur(field.astype(np.float32), (0, 0), 1.6) > 0.5) & (water == 0)
# east stage: the Bhavani and Kaveri plains are irrigated farmland (dark green on the satellite, so the test above calls
# it forest). Forest only on the hills: above ~340 m (Bannari, the foot of the ghat, is ~330 m; Gobichettipalayam 213 m)
# south of 11.42 N (Avinashi, Tiruppur side) the farmland rises to ~420 m with no forest on the satellite
plain = cv2.GaussianBlur(((height < 340) | ((GLAT < 11.42) & (height < 450))).astype(np.float32), (0, 0), 3.0) > 0.5
field = (field | plain) & (water == 0)
forest = (~field) & (water == 0)
# green, irrigated farmland (user, 2026-12-19: check Google Maps; its satellite shows a green belt along the Bhavani,
# Sathyamangalam - Gobichettipalayam - Bhavani, and along the Kaveri: paddy, sugarcane, banana, coconut; red-brown dry
# land further south). Share of green pixels in a ~700 m window of the satellite, on the plains only, as 0..1.
gpx = ((g > r + 0.005) & (g > b)).astype(np.float32)
green = cv2.GaussianBlur(gpx, (0, 0), 350.0 / STEP)
green = np.clip((green - 0.30) / 0.35, 0, 1) * field
green = cv2.GaussianBlur(green, (0, 0), 120.0 / STEP)

# ---------- the zone: forest inside the named-forests outline, smoothed, as one or more outlines ----------
zpoly = np.zeros((NY, NX), np.uint8); fill(zpoly, ZONE)
zone = (zpoly > 0) & cv2.GaussianBlur(forest.astype(np.float32), (0, 0), 4.0).__gt__(0.55)
zone = cv2.morphologyEx(zone.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
zone = cv2.morphologyEx(zone, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(zone, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cnts = [c for c in cnts if cv2.contourArea(c) > 0.02 * zone.sum()]
vec["zone"] = []
for c in cnts:
    c = cv2.approxPolyDP(c, 2.0, True)[:, 0, :].astype(float)
    vec["zone"].append([[round(gx * STEP - W / 2, 1), round(gy * STEP - H / 2, 1)] for gx, gy in c])
vec["grid"] = {"nx": NX, "ny": NY, "step": STEP, "w": W, "h": H, "lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1,
               "clat": CLAT, "clon": CLON, "mx": MX, "my": MY}

np.savez_compressed(os.path.join(DATA, "region_grid.npz"), height=height.astype(np.float32),
                    water=water, field=field.astype(np.uint8), zone=zone.astype(np.uint8), road=road,
                    green=(green * 255).astype(np.uint8))
json.dump(vec, open(os.path.join(DATA, "region_vectors.json"), "w"))

# previews (north up) to check against the satellite
hn = (height - height.min()) / (np.ptp(height) + 1e-6)
prev = cv2.cvtColor((hn * 200 + 30).astype(np.uint8), cv2.COLOR_GRAY2BGR)
prev[forest] = (prev[forest] * np.array([0.45, 0.75, 0.45])).astype(np.uint8)
prev[field] = (90, 150, 210)
prev[field & (green > 0.5)] = (70, 170, 90)
prev[water.astype(bool)] = (200, 110, 40)
edge = cv2.morphologyEx(zone, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
prev[edge] = (40, 40, 255)
cv2.imwrite(os.path.join(DATA, "preview_region_masks.jpg"), np.flipud(prev))
cv2.imwrite(os.path.join(DATA, "preview_region_sat.jpg"), np.flipud((samp[..., ::-1] * 255).astype(np.uint8)))
print("grid", NX, NY, "height", round(float(height.min())), round(float(height.max())),
      "water%", round(float(water.mean() * 100), 2), "field%", round(float(field.mean() * 100), 1), "green% of fields", round(float(green.sum() / max(1, field.sum()) * 100), 1),
      "zone km2", round(float(zone.sum()) * STEP * STEP / 1e6), "zone parts", len(vec["zone"]),
      "roads", len(vec["roads"]), "rivers", len(vec["rivers"]), "places", len(vec["places"]), "water relations", n_rel)
