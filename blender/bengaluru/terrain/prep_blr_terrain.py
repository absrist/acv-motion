"""Bengaluru master terrain (Monsoon Concrete look, locked 2026-12-19): data prep.

One real-elevation grid from the Kaveri at TK Halli up to the north of the city
(lat 12.20-13.20, lon 77.10-77.85, about 81 x 111 km), with the water layers on top.
Same method as the Veerappan regional stage (../../veerappan/kidnap/prep_region_data.py).

Inputs
  data/terrarium/13_x_y.png   AWS Terrain Tiles (terrarium, z13, ~19 m/px here), public, no key
  data/kaveri.osm             OSM API extract around TK Halli (river, reservoir areas)
  ../../../data/lakes_overpass.json, waterways_overpass.json   city lakes, streams, drains (OSM, 2026-12-11)
  ../../../acv-remotion/public/gmap/citybase.json              city outline, ORR, NICE, radial roads, metro
Outputs (data/)
  blr_grid.npz      height (m), filled height, lakes, streams, kaveri, city mask, flow accumulation, basin id
  blr_vectors.json  outline, ORR, NICE, radials, metro, Kaveri lines, places, the water-supply stations, grid info
  preview_*.jpg     checks (height, water, drainage + divide) to compare with real maps

Run with the ComfyUI venv python (numpy, PIL, opencv):  python -I prep_blr_terrain.py
"""
import glob, heapq, json, math, os, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import cv2

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MOTION = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MDATA = os.path.join(MOTION, "data")
CITYBASE = os.path.join(MOTION, "acv-remotion", "public", "gmap", "citybase.json")

LON0, LON1, LAT0, LAT1 = 77.10, 77.85, 12.20, 13.20
CLAT, CLON = (LAT0 + LAT1) / 2, (LON0 + LON1) / 2
STEP = 30.0
MX = 111320.0 * math.cos(math.radians(CLAT))
MY = 110574.0
W = (LON1 - LON0) * MX
H = (LAT1 - LAT0) * MY
NX, NY = int(W / STEP) + 1, int(H / STEP) + 1
xs = np.linspace(-W / 2, W / 2, NX)
ys = np.linspace(-H / 2, H / 2, NY)          # row 0 = south
GX, GY = np.meshgrid(xs, ys)
GLON = CLON + GX / MX
GLAT = CLAT + GY / MY

# real points (Nominatim / OSM, checked 2026-12-19)
STATIONS = [  # the Kaveri water supply: intake + treatment, then pumping stages up to the city
    {"name": "TK Halli", "role": "intake and treatment on the Kaveri", "lat": 12.41537, "lon": 77.19726},
    {"name": "Harohalli", "role": "pumping stage", "lat": 12.68016, "lon": 77.47335},
    {"name": "Tataguni", "role": "pumping stage (Tataguni Pumping Station, OSM)", "lat": 12.84623, "lon": 77.51716},
]
PLACES = [
    {"name": "Bengaluru", "lat": 12.9757, "lon": 77.5720},      # Majestic, the old centre
    {"name": "Shivanasamudra", "lat": 12.30153, "lon": 77.15721},
    {"name": "Bellandur Lake", "lat": 12.9345, "lon": 77.6680},
    {"name": "Hebbal Lake", "lat": 13.0453, "lon": 77.5970},
]


def to_local(lat, lon):
    return (lon - CLON) * MX, (lat - CLAT) * MY


def to_grid(lat, lon):
    x, y = to_local(lat, lon)
    return (x + W / 2) / STEP, (y + H / 2) / STEP


def merc_px(lat, lon, z):
    n = 256 * (2 ** z)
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
    mos[(y - tys[0]) * 256:(y - tys[0] + 1) * 256, (x - txs[0]) * 256:(x - txs[0] + 1) * 256] = \
        a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
px, py = merc_px(GLAT, GLON, 13)
height = cv2.remap(mos, (px - txs[0] * 256).astype(np.float32), (py - tys[0] * 256).astype(np.float32), cv2.INTER_CUBIC)
print("height", round(float(height.min())), round(float(height.max())), "grid", NX, NY)


def fill_poly(mask, pts):
    poly = np.array([to_grid(la, lo) for la, lo in pts], np.float32)
    if len(poly) > 2:
        cv2.fillPoly(mask, [np.round(poly * 4).astype(np.int32)], 1, shift=2)


def draw_line(mask, pts, th):
    poly = np.array([to_grid(la, lo) for la, lo in pts], np.float32)
    if len(poly) > 1:
        cv2.polylines(mask, [np.round(poly * 4).astype(np.int32)], False, 1, thickness=th, shift=2)


# ---------- city lakes + streams (Overpass JSON with geometry) ----------
lakes = np.zeros((NY, NX), np.uint8); holes = np.zeros((NY, NX), np.uint8)
lk = json.load(open(os.path.join(MDATA, "lakes_overpass.json"), encoding="utf-8"))["elements"]
for e in lk:
    t = e.get("tags", {})
    if t.get("natural") != "water":
        continue
    if e["type"] == "way" and e.get("geometry"):
        fill_poly(lakes, [(g["lat"], g["lon"]) for g in e["geometry"]])
    elif e["type"] == "relation":
        for m in e.get("members", []):
            if m.get("geometry"):
                fill_poly(lakes if m.get("role") != "inner" else holes, [(g["lat"], g["lon"]) for g in m["geometry"]])
lakes = lakes & (1 - holes)

streams = np.zeros((NY, NX), np.uint8)
vec = {"streams": [], "rivers": [], "kaveri": []}
ww = json.load(open(os.path.join(MDATA, "waterways_overpass.json"), encoding="utf-8"))["elements"]
for e in ww:
    t = e.get("tags", {}); kind = t.get("waterway")
    if not e.get("geometry") or kind not in ("river", "stream", "drain", "canal"):
        continue
    pts = [(g["lat"], g["lon"]) for g in e["geometry"]]
    draw_line(streams, pts, 2 if kind == "river" else 1)
    loc = [[round(v, 1) for v in to_local(la, lo)] for la, lo in pts]
    (vec["rivers"] if kind == "river" else vec["streams"]).append({"kind": kind, "name": t.get("name", ""), "pts": loc})

# ---------- the Kaveri around TK Halli (OSM API extract) ----------
kav = np.zeros((NY, NX), np.uint8)
root = ET.parse(os.path.join(DATA, "kaveri.osm")).getroot()
nodes = {e.get("id"): (float(e.get("lat")), float(e.get("lon"))) for e in root.iter("node")}
ways = {e.get("id"): e for e in root.iter("way")}
wrefs = {k: [n.get("ref") for n in e.findall("nd")] for k, e in ways.items()}
tags_of = lambda e: {t.get("k"): t.get("v") for t in e.findall("tag")}
is_w = lambda t: t.get("natural") == "water" or t.get("waterway") == "riverbank" or t.get("landuse") == "reservoir"
for k, e in ways.items():
    t = tags_of(e); rf = wrefs[k]
    if not all(x in nodes for x in rf):
        continue
    pts = [nodes[x] for x in rf]
    if is_w(t) and rf[0] == rf[-1]:
        fill_poly(kav, pts)
    if t.get("waterway") == "river":
        draw_line(kav, pts, 3)
        vec["kaveri"].append({"name": t.get("name:en") or t.get("name", ""), "pts": [[round(v, 1) for v in to_local(*p)] for p in pts]})
for rel in root.iter("relation"):
    t = tags_of(rel)
    if not is_w(t):
        continue
    for m in rel.findall("member"):
        if m.get("type") == "way" and m.get("role") == "outer" and m.get("ref") in wrefs:
            rf = wrefs[m.get("ref")]
            if all(x in nodes for x in rf) and rf[0] == rf[-1]:
                fill_poly(kav, [nodes[x] for x in rf])

# ---------- city outline, roads (citybase.json, [lon, lat, lon, lat ...]) ----------
cb = json.load(open(CITYBASE, encoding="utf-8"))
pairs = lambda flat: [(flat[i + 1], flat[i]) for i in range(0, len(flat) - 1, 2)]
loc_line = lambda flat: [[round(v, 1) for v in to_local(la, lo)] for la, lo in pairs(flat)]
city = np.zeros((NY, NX), np.uint8); fill_poly(city, pairs(cb["outline"]))
vec["outline"] = loc_line(cb["outline"])
vec["orr"] = [loc_line(s) for s in cb["orr"]]
vec["nice"] = [loc_line(s) for s in cb["nice"]]
vec["radials"] = [{"name": r["name"], "pts": loc_line(r["pts"])} for r in cb["radials"]]
vec["metro"] = [{"name": m["name"], "pts": loc_line(m["pts"])} for m in cb["metro"]]
vec["stations"] = [dict(s, x=round(to_local(s["lat"], s["lon"])[0], 1), y=round(to_local(s["lat"], s["lon"])[1], 1),
                        h=round(float(height[int(round(to_grid(s["lat"], s["lon"])[1])), int(round(to_grid(s["lat"], s["lon"])[0]))]), 1))
                   for s in STATIONS]
vec["places"] = [dict(p, x=round(to_local(p["lat"], p["lon"])[0], 1), y=round(to_local(p["lat"], p["lon"])[1], 1)) for p in PLACES]

# ---------- drainage: priority-flood fill + D8 flow on a 90 m grid ----------
F = 3
hs = cv2.resize(height, (NX // F, NY // F), interpolation=cv2.INTER_AREA).astype(np.float64)
ny, nx = hs.shape
filled = hs.copy(); done = np.zeros(hs.shape, bool); pq = []
for i in range(ny):
    for j in (0, nx - 1):
        heapq.heappush(pq, (filled[i, j], i, j)); done[i, j] = True
for j in range(1, nx - 1):
    for i in (0, ny - 1):
        heapq.heappush(pq, (filled[i, j], i, j)); done[i, j] = True
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
while pq:
    z, i, j = heapq.heappop(pq)
    for di, dj in NB:
        a, b = i + di, j + dj
        if 0 <= a < ny and 0 <= b < nx and not done[a, b]:
            done[a, b] = True
            filled[a, b] = max(filled[a, b], z + 1e-3)
            heapq.heappush(pq, (filled[a, b], a, b))
# D8 receiver: steepest drop (distance-weighted)
pad = np.pad(filled, 1, constant_values=-1e9)
best = np.zeros(hs.shape); rec = -np.ones(hs.shape, np.int64)
idx = np.arange(ny * nx).reshape(ny, nx)
pidx = np.pad(idx, 1, constant_values=-1)
for di, dj in NB:
    nb = pad[1 + di:1 + di + ny, 1 + dj:1 + dj + nx]
    drop = (filled - nb) / math.hypot(di, dj)
    better = drop > best
    best[better] = drop[better]
    rec[better] = pidx[1 + di:1 + di + ny, 1 + dj:1 + dj + nx][better]
order = np.argsort(-filled.ravel(), kind="stable")
acc = np.ones(ny * nx); recf = rec.ravel(); basin = np.full(ny * nx, -1, np.int64)
for c in order:
    r = recf[c]
    if r >= 0:
        acc[r] += acc[c]
# basin = the edge cell each cell finally drains to (walk receivers from low to high)
for c in order[::-1]:
    r = recf[c]
    basin[c] = c if (r < 0 or r == -1) else basin[r] if basin[r] >= 0 else r
acc = acc.reshape(ny, nx); basin = basin.reshape(ny, nx)
# the biggest outlets (by area) get ids 1..n, the rest 0
ids, counts = np.unique(basin, return_counts=True)
top = ids[np.argsort(-counts)][:8]
bid = np.zeros(basin.shape, np.int32)
for k, o in enumerate(top, 1):
    bid[basin == o] = k
outlets = []
for k, o in enumerate(top, 1):
    oi, oj = divmod(int(o), nx)
    lat = LAT0 + (oi * F * STEP) / MY; lon = LON0 + (oj * F * STEP) / MX
    outlets.append({"id": k, "cells_km2": round(float((bid == k).sum()) * (F * STEP) ** 2 / 1e6), "lat": round(lat, 4), "lon": round(lon, 4)})
vec["basins"] = outlets
vec["grid"] = {"nx": NX, "ny": NY, "step": STEP, "w": W, "h": H, "lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1,
               "clat": CLAT, "clon": CLON, "mx": MX, "my": MY, "flow_factor": F}

np.savez_compressed(os.path.join(DATA, "blr_grid.npz"), height=height.astype(np.float32), lakes=lakes, streams=streams,
                    kaveri=kav, city=city, flow_filled=filled.astype(np.float32), flow_acc=acc.astype(np.float32), basin=bid)
json.dump(vec, open(os.path.join(DATA, "blr_vectors.json"), "w"))

# ---------- previews (north up) ----------
def hillshade(h, step, az=315, alt=40, ex=3.0):
    gy, gx = np.gradient(h * ex, step)
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
    a, e = math.radians(az), math.radians(alt)
    return np.clip(np.sin(e) * np.cos(slope) + np.cos(e) * np.sin(slope) * np.cos(a - aspect), 0, 1)


hn = (height - np.percentile(height, 1)) / (np.percentile(height, 99) - np.percentile(height, 1))
shade = hillshade(height, STEP)
prev = (np.dstack([hn * 0.6 + shade * 0.4] * 3) * 220).clip(0, 255).astype(np.uint8)
prev[lakes > 0] = (154, 156, 60)          # BGR of #3C9C9A
prev[streams > 0] = (180, 170, 90)
prev[kav > 0] = (154, 156, 60)
edge = cv2.morphologyEx(city, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
prev[edge] = (74, 148, 217)               # #D9944A
for s in STATIONS:
    gx_, gy_ = to_grid(s["lat"], s["lon"])
    cv2.circle(prev, (int(gx_), int(gy_)), 14, (74, 148, 217), -1)
cv2.imwrite(os.path.join(DATA, "preview_height_water.jpg"), np.flipud(prev), [cv2.IMWRITE_JPEG_QUALITY, 88])

# drainage + basins (90 m grid)
pal = np.array([(40, 40, 40), (120, 90, 60), (60, 110, 140), (90, 130, 80), (130, 80, 120), (70, 70, 140), (140, 130, 60), (80, 140, 140), (110, 110, 110)], np.uint8)
dp = pal[np.clip(bid, 0, 8)].copy()
sh = cv2.resize(shade, (nx, ny), interpolation=cv2.INTER_AREA)
dp = (dp * (0.55 + 0.45 * sh[..., None])).astype(np.uint8)
dp[acc > 400] = (230, 220, 160)       # > ~3.2 km2 upstream
dp[acc > 4000] = (255, 240, 180)
cs = cv2.resize(city, (nx, ny), interpolation=cv2.INTER_NEAREST)
dp[cv2.morphologyEx(cs, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)] = (74, 148, 217)
cv2.imwrite(os.path.join(DATA, "preview_drainage_basins.jpg"), np.flipud(dp), [cv2.IMWRITE_JPEG_QUALITY, 90])
print("lakes km2", round(float(lakes.sum()) * STEP * STEP / 1e6, 1), "city km2", round(float(city.sum()) * STEP * STEP / 1e6),
      "kaveri lines", len(vec["kaveri"]), "streams", len(vec["streams"]), "rivers", len(vec["rivers"]))
print("stations", [(s["name"], s["h"]) for s in vec["stations"]])
print("basins", outlets)
