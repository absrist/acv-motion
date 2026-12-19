"""India / Karnataka white model, prep (Mac, 2026-12-20) for build_india.py (shots 5.3 and 1.2).

  uv run --python 3.12 --with numpy --with opencv-python-headless --with pyshp python -I prep_india.py

Reads the AWS Terrain tiles (terrarium z7, already in terrain/data/terrarium from prep_sat_stage.py india ...) and
Natural Earth 10m (public domain; terrain/data/naturalearth): India's outline from the India point-of-view countries
file (official borders), states, rivers, railways. Writes stages/india/inputs/india.npz:
  h       heights in metres on the stage grid (sea floor kept negative), row 0 = south
  sea     1 where the sea is (height <= 0 and connected to the grid edge)
  india   1 inside India (official outline); kar 1 inside Karnataka
  grid    json: same layout as prep_sat_stage.py (equirectangular, x east / y north in metres from the centre)
and india_vectors.json: rivers (name, xy), rail routes from Bengaluru (shortest paths on the Natural Earth rail network,
NOT exact train routes: label them as routes), Karnataka + India outlines, places.
"""
import json, math, os, glob, heapq
import numpy as np
import cv2
import shapefile

HERE = os.path.dirname(os.path.abspath(__file__))
TER = os.path.join(HERE, "..", "terrain", "data"); NE = os.path.join(TER, "naturalearth"); TT = os.path.join(TER, "terrarium")
OUT = os.path.join(HERE, "india", "inputs"); os.makedirs(OUT, exist_ok=True)
lat0, lat1, lon0, lon1, STEP, Z = -2.0, 44.0, 58.0, 110.0, 3000.0, 7
clat, clon = (lat0 + lat1) / 2, (lon0 + lon1) / 2
my = 110574.0; mx = 111320.0 * math.cos(math.radians(clat))
W = (lon1 - lon0) * mx; H = (lat1 - lat0) * my; nx = int(W // STEP) + 1; ny = int(H // STEP) + 1
grid = dict(nx=nx, ny=ny, step=STEP, w=W, h=H, lat0=lat0, lat1=lat1, lon0=lon0, lon1=lon1, clat=clat, clon=clon, mx=mx, my=my)
def xy(lo, la): return [round((lo - clon) * mx, 1), round((la - clat) * my, 1)]

# heights from the terrarium tiles (keep the sea floor)
def txy(lat, lon):
    n = 2 ** Z; return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
x0, y1 = txy(lat0, lon0); x1, y0 = txy(lat1, lon1); tx0, tx1, ty0, ty1 = int(x0), int(x1), int(y0), int(y1)
mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        fp = os.path.join(TT, f"{Z}_{tx}_{ty}.png")
        if not os.path.exists(fp):    # AWS Terrain Tiles (open data), same source as prep_sat_stage.py
            import urllib.request
            rq = urllib.request.Request(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png", headers={"User-Agent": "acv-map-research/1.0"})
            open(fp, "wb").write(urllib.request.urlopen(rq, timeout=60).read())
        im = cv2.imread(fp)[:, :, ::-1].astype(np.float32)
        mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
la = np.linspace(lat0, lat1, ny); lo = np.linspace(lon0, lon1, nx)
px = ((lo + 180) / 360 * 2 ** Z * 256 - tx0 * 256).astype(np.float32)
py = ((1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / math.pi) / 2 * 2 ** Z * 256 - ty0 * 256).astype(np.float32)
PX, PY = np.meshgrid(px, py); h = cv2.remap(mos, PX, PY, cv2.INTER_AREA if False else cv2.INTER_LINEAR)

def raster(rings):
    m = np.zeros((ny, nx), np.uint8)
    pts = [np.array([[(p[0] - lon0) / (lon1 - lon0) * (nx - 1), (p[1] - lat0) / (lat1 - lat0) * (ny - 1)] for p in r], np.int32) for r in rings]
    cv2.fillPoly(m, pts, 1); return m

def shp_rings(path, pick):
    r = shapefile.Reader(path); fn = [f[0] for f in r.fields[1:]]; out = []
    for sr in r.iterShapeRecords():
        rec = dict(zip(fn, sr.record))
        if not pick(rec) or not sr.shape.points: continue
        pts = sr.shape.points; parts = list(sr.shape.parts) + [len(pts)]
        out += [[(x, y) for x, y in pts[a:b]] for a, b in zip(parts[:-1], parts[1:])]
    return out
india = shp_rings(os.path.join(NE, "ne_10m_admin_0_countries_ind", "ne_10m_admin_0_countries_ind.shp"), lambda r: r.get("ADMIN") == "India")
kar = shp_rings(os.path.join(NE, "ne_10m_admin_1_states_provinces", "ne_10m_admin_1_states_provinces.shp"), lambda r: r.get("name") == "Karnataka")
mi, mk = raster(india), raster(kar)
# sea: at or below 0 m and connected to the grid's edge (inland depressions stay land)
low = ((h <= 0.5) & (mi == 0)).astype(np.uint8)
n_, lab = cv2.connectedComponents(low, connectivity=4)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
sea = np.isin(lab, list(edge)).astype(np.uint8)
np.savez_compressed(os.path.join(OUT, "india.npz"), h=h.astype(np.float32), sea=sea, india=mi, kar=mk, grid=json.dumps(grid))
print("grid", nx, ny, "sea %", round(sea.mean() * 100, 1), "india %", round(mi.mean() * 100, 1), "karnataka cells", int(mk.sum()))

# vectors
NV = json.load(open(os.path.join(NE, "india_vectors_ne10m.json")))
V = {"grid": grid, "source": "Natural Earth 10m (public domain); India outline = India's point of view (official borders)"}
V["india"] = [[xy(*p) for p in r] for r in india]
V["karnataka"] = [[xy(*p) for p in r] for r in kar]
V["state_lines"] = [{"xy": [xy(*p) for p in r["xy"]]} for r in NV["state_lines"]]
V["rivers"] = [{"name": r["name"], "rank": r["rank"], "xy": [xy(*p) for p in r["xy"]]} for r in NV["rivers"]]

# rail network graph: nodes = rounded points, edges along the segments
key = lambda p: (round(p[0], 3), round(p[1], 3))
G = {}
for seg in NV["rail"]:
    q = [key(p) for p in seg["xy"]]
    for a, b in zip(q[:-1], q[1:]):
        d = math.hypot((a[0] - b[0]) * math.cos(math.radians(a[1])), a[1] - b[1])
        G.setdefault(a, []).append((b, d)); G.setdefault(b, []).append((a, d))
# join near-touching ends (Natural Earth pieces do not always share a vertex)
ends = [k for k, v in G.items() if len(v) == 1]; E = np.array(ends)
for i, a in enumerate(ends):
    dd = np.hypot(E[:, 0] - a[0], E[:, 1] - a[1]); dd[i] = 9
    for j in np.where(dd < 0.08)[0]:
        b = ends[j]; G[a].append((b, float(dd[j]))); G[b].append((a, float(dd[j])))
nodes = list(G.keys()); NA = np.array(nodes)
def near(lo_, la_): return nodes[int(np.argmin(np.hypot(NA[:, 0] - lo_, NA[:, 1] - la_)))]
def path(a, b):
    dist = {a: 0}; prev = {}; pq = [(0, a)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == b: break
        if d > dist.get(u, 1e18): continue
        for v, w in G[u]:
            nd = d + w
            if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if b not in prev: return None
    out = [b]
    while out[-1] != a: out.append(prev[out[-1]])
    return out[::-1]
# where the workers went (2020 Shramik trains from Karnataka went mainly north and east: UP, Bihar, Odisha, West Bengal, Jharkhand)
DEST = {"Lucknow": (80.95, 26.85), "Patna": (85.14, 25.61), "Bhubaneswar": (85.82, 20.30), "Kolkata": (88.36, 22.57),
        "Ranchi": (85.33, 23.34), "Guwahati": (91.75, 26.14), "New Delhi": (77.21, 28.61)}
# routes through the stops of the real long-distance trains (each leg = shortest path on the Natural Earth track network)
WP = {"Bengaluru": (77.59, 12.97), "Anantapur": (77.60, 14.68), "Kacheguda": (78.50, 17.39), "Nagpur": (79.09, 21.15), "Bhopal": (77.41, 23.26),
      "Jhansi": (78.57, 25.45), "Agra": (78.01, 27.18), "Kanpur": (80.33, 26.45), "Jolarpettai": (78.57, 12.57), "Katpadi": (79.14, 12.97),
      "Renigunta": (79.51, 13.64), "Vijayawada": (80.62, 16.51), "Itarsi": (77.76, 22.61), "Jabalpur": (79.94, 23.18), "Prayagraj": (81.85, 25.44),
      "DDU": (83.12, 25.28), "Visakhapatnam": (83.22, 17.69), "Vizianagaram": (83.40, 18.11), "Titlagarh": (83.15, 20.29), "Sambalpur": (83.97, 21.47),
      "Rourkela": (84.85, 22.25), "Kharagpur": (87.32, 22.34), "Malda": (88.14, 25.0), "New Jalpaiguri": (88.45, 26.68),
      "Hindupur": (77.50, 13.83), "Dharmavaram": (77.72, 14.41), "Gudur": (79.85, 14.15), "Nellore": (79.99, 14.44), "Ongole": (80.05, 15.50),
      "Jharsuguda": (84.01, 21.86), "Kazipet": (79.50, 17.98), "Ramagundam": (79.47, 18.80), "Balharshah": (79.35, 19.85),
      "Amla": (78.13, 21.93), "Betul": (77.90, 21.90), "Dhone": (77.87, 15.40), "Kurnool": (78.04, 15.83), "Mahbubnagar": (78.00, 16.74)}
WP.update(DEST)
SOUTH_EAST = ["Bengaluru", "Jolarpettai", "Katpadi", "Renigunta", "Gudur", "Nellore", "Ongole", "Vijayawada"]
ROUTES = {   # train each follows (for the notes): Rajdhani / KK Express; Sanghamitra; Howrah / Hatia / Guwahati expresses
  "New Delhi": ["Bengaluru", "Hindupur", "Dharmavaram", "Anantapur", "Dhone", "Kurnool", "Mahbubnagar", "Kacheguda", "Kazipet", "Ramagundam", "Balharshah", "Nagpur", "Bhopal", "Jhansi", "Agra", "New Delhi"],
  "Lucknow": ["Bengaluru", "Hindupur", "Dharmavaram", "Anantapur", "Dhone", "Kurnool", "Mahbubnagar", "Kacheguda", "Kazipet", "Ramagundam", "Balharshah", "Nagpur", "Bhopal", "Jhansi", "Kanpur", "Lucknow"],
  "Patna": SOUTH_EAST + ["Nagpur", "Amla", "Betul", "Itarsi", "Jabalpur", "Prayagraj", "DDU", "Patna"],
  "Bhubaneswar": SOUTH_EAST + ["Visakhapatnam", "Bhubaneswar"],
  "Kolkata": SOUTH_EAST + ["Visakhapatnam", "Bhubaneswar", "Kharagpur", "Kolkata"],
  "Ranchi": SOUTH_EAST + ["Visakhapatnam", "Vizianagaram", "Titlagarh", "Sambalpur", "Jharsuguda", "Rourkela", "Ranchi"],
  "Guwahati": SOUTH_EAST + ["Visakhapatnam", "Bhubaneswar", "Kharagpur", "Kolkata", "Malda", "New Jalpaiguri", "Guwahati"]}
def gc(a, b): return math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1]) * 111.2
V["rail_routes"] = []
for nm, stops in ROUTES.items():
    pts = []; km = 0; worst = (0, ""); gaps = []
    for a, b in zip(stops[:-1], stops[1:]):
        p_ = path(near(*WP[a]), near(*WP[b]))
        L = sum(gc(u, v) for u, v in zip(p_[:-1], p_[1:])) if p_ else 1e9; r = L / max(gc(WP[a], WP[b]), 1)
        if r > 1.35:   # gap in Natural Earth's track: straight between two real stations on the line (gaps are short now)
            gaps.append(f"{a}-{b} {round(gc(WP[a], WP[b]))} km"); p_ = [WP[a], WP[b]]; L = gc(WP[a], WP[b]) * 1.1; r = 1.0
        km += L
        if r > worst[0]: worst = (round(r, 2), f"{a}->{b}")
        pts += p_ if not pts else p_[1:]
    V["rail_routes"].append({"to": nm, "via": stops[1:-1], "km": round(km), "xy": [xy(*q) for q in pts]})
    print("route", nm, round(km), "km; worst leg", worst, "straight:", gaps)
V["places"] = [{"name": n, "lon": a, "lat": b, "xy": xy(a, b)} for n, (a, b) in
               dict(DEST, **{"Bengaluru": (77.59, 12.97), "Mumbai": (72.88, 19.08), "Chennai": (80.27, 13.08), "Hyderabad": (78.49, 17.39), "Mysuru": (76.655, 12.305)}).items()]
json.dump(V, open(os.path.join(OUT, "india_vectors.json"), "w"))
print("rivers", len(V["rivers"]), "routes", len(V["rail_routes"]))
