"""Veerappan CH10: land data for "Veerappan land v2", the one Blender formula (2026-12-19, PC).

  python -I prep_land_v2.py west|east        (the ComfyUI venv python: numpy, opencv)

Reads the stage's region_grid.npz / region_vectors.json and its OSM file(s), writes data*/land_v2.npz:
  relief   height minus its ~600 m average (m): valleys < 0, ridges > 0 (darker valleys, drier ridges, valley mist)
  slope    degrees
  built    0..1, how built-up each 35 m cell is (trees keep off it, town glow at night)
  palm     0..1, where coconut palms grow (irrigated land near villages, canals and rivers, in groves)
  houses   N x 9: x, y (m), angle (rad), width, depth, height (m), roof colour index, settlement class, r / R
and data*/land_v2_lines.json: lanes (streets inside the towns and villages), village roads, canals and rivers.

Towns come from the real street network (OSM has almost no buildings here): houses are placed along every OSM
street inside each place's year-2000 extent (radius from its 2001 size; Erode biggest by far), densest at the
centre, in the roof colours ChatGPT gave (terracotta, concrete, cream, grey, charcoal); villages without mapped
streets get a compact cluster round their centre. Brief: 03 Storyboard/CH10 redo brief v2.md, section 3.5.
"""
import json, math, os, sys
import xml.etree.ElementTree as ET
import numpy as np
import cv2

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = sys.argv[1] if len(sys.argv) > 1 else "west"
DATA = os.path.join(HERE, "data_east" if STAGE == "east" else "data")
OSM = ["east.osm", "east_south.osm"] if STAGE == "east" else ["region.osm"]
rng = np.random.default_rng(2000)

d = np.load(os.path.join(DATA, "region_grid.npz"))
vec = json.load(open(os.path.join(DATA, "region_vectors.json"), encoding="utf-8"))
g = vec["grid"]; STEP = g["step"]; W, H = g["w"], g["h"]
H0 = d["height"].astype(np.float32); ny, nx = H0.shape
water = d["water"].astype(np.float32); field = d["field"].astype(np.float32)
green = d["green"].astype(np.float32) / 255 if "green" in d.files else np.zeros_like(field)


def to_m(lat, lon):
    return (np.asarray(lon) - g["clon"]) * g["mx"], (np.asarray(lat) - g["clat"]) * g["my"]


def cell(x, y):
    return (np.clip(((np.asarray(x) + W / 2) / STEP).astype(int), 0, nx - 1),
            np.clip(((np.asarray(y) + H / 2) / STEP).astype(int), 0, ny - 1))


# ---------------- terrain shape ----------------
relief = H0 - cv2.GaussianBlur(H0, (0, 0), 600.0 / STEP)
gy_, gx_ = np.gradient(H0, STEP); slope = np.degrees(np.arctan(np.hypot(gx_, gy_))).astype(np.float32)
print("relief p5/p95 (m)", np.percentile(relief, [5, 95]).round(1), flush=True)

# ---------------- OSM streets and canals ----------------
STREET = {"residential", "living_street", "unclassified", "service", "tertiary", "secondary", "primary", "trunk",
          "tertiary_link", "secondary_link", "primary_link", "trunk_link"}
WATERLINE = {"canal", "drain", "river"}
nodes = {}; ways = []
for fn in OSM:
    path = os.path.join(DATA, fn)
    if not os.path.exists(path):
        print("missing", fn); continue
    cur = None
    for ev, el in ET.iterparse(path, events=("start", "end")):
        if ev == "start":
            if el.tag == "way":
                cur = {"nd": [], "tags": {}}
            continue
        if el.tag == "node":
            nodes[el.get("id")] = (float(el.get("lat")), float(el.get("lon"))); el.clear()
        elif el.tag == "nd" and cur is not None:
            cur["nd"].append(el.get("ref"))
        elif el.tag == "tag" and cur is not None:
            cur["tags"][el.get("k")] = el.get("v")
        elif el.tag == "way":
            t = cur["tags"]
            if t.get("highway") in STREET or t.get("waterway") in WATERLINE:
                ways.append(cur)
            cur = None; el.clear()
print("osm nodes", len(nodes), "ways kept", len(ways), flush=True)


def way_xy(w):
    ll = [nodes[r] for r in w["nd"] if r in nodes]
    if len(ll) < 2:
        return None
    a = np.array(ll); x, y = to_m(a[:, 0], a[:, 1]); return np.stack([x, y], -1)


streets, waterlines = [], []
for w in ways:
    xy = way_xy(w)
    if xy is None:
        continue
    if w["tags"].get("highway") in STREET:
        streets.append((w["tags"]["highway"].replace("_link", ""), xy))
    else:
        waterlines.append((w["tags"]["waterway"], w["tags"].get("name", ""), xy))
print("streets", len(streets), "canals/rivers", len(waterlines), flush=True)

# ---------------- settlements in 2000 ----------------
# radius of the built-up area in 2000 (m), from 2001 sizes (core about 12,000 people a km2): Erode's urban area was
# ~3.9 lakh people, the big towns 40-70 thousand, small towns 10-25 thousand
TOWN_R = {"Erode": 3200, "Komarapalayam": 1300, "Gobichettipalayam": 1200, "Chamarajanagara": 1150, "Mettur": 1100,
          "Bhavani": 1000, "Edappadi": 1000, "Satyamangalam": 950, "Pallipalayam": 900, "Anthiyur": 800,
          "Avinashi": 800, "Perundurai": 750, "Chennimalai": 750, "Periyasemur": 700, "Punjai Puliampatti": 700,
          "Annur": 700, "Chithode": 650, "Nasiyanur": 600, "Nambiyur": 600, "Kolappalur": 550, "Veppadai": 550,
          "Vijayamangalam": 500, "Talavadi": 550}
KIND_R = {"city": 3200, "town": 700, "suburb": 450, "village": 300, "hamlet": 150}
CLASS = {"city": 0, "town": 1, "suburb": 2, "village": 2, "hamlet": 3}
pl = []
city = [p for p in vec["places"] if p["kind"] == "city"]
for p in vec["places"]:
    if p["kind"] not in KIND_R:
        continue
    if p["kind"] == "suburb" and any(math.hypot(p["x"] - c["x"], p["y"] - c["y"]) < TOWN_R.get(c["name"], 3200) for c in city):
        continue                                    # a part of the city already
    R = TOWN_R.get(p["name"], KIND_R[p["kind"]])
    pl.append((p["x"], p["y"], R, CLASS[p["kind"]], p["name"]))
PX = np.array([q[0] for q in pl]); PY = np.array([q[1] for q in pl]); PR = np.array([q[2] for q in pl], float)
PC = np.array([q[3] for q in pl])
print("settlements", len(pl), flush=True)


def nearest_place(x, y):
    """index of the settlement each point belongs to (smallest r/R) and that r/R."""
    best = np.full(len(x), 9.0); idx = np.zeros(len(x), int)
    for i in range(len(PX)):
        rr = np.hypot(x - PX[i], y - PY[i]) / PR[i]
        b = rr < best; best[b] = rr[b]; idx[b] = i
    return idx, best


# ---------------- houses along the streets ----------------
HALF = {"trunk": 9, "primary": 8, "secondary": 7, "tertiary": 6, "unclassified": 4.5, "residential": 4,
        "living_street": 3.5, "service": 3.5}
ROOFS_TOWN = [0.22, 0.18, 0.30, 0.15, 0.10, 0.05]     # terracotta, dark terracotta, concrete, cream, grey, charcoal
ROOFS_VILL = [0.34, 0.22, 0.20, 0.12, 0.08, 0.04]     # villages in 2000: more tiled roofs
CODE = {c: i for i, c in enumerate(sorted(HALF))}
ALLQ, ALLD, ALLC, ALLW = [], [], [], []
for wi, (cls, xy) in enumerate(streets):
    seg = np.diff(xy, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(L)])
    if cum[-1] < 8:
        continue
    s_ = np.arange(rng.uniform(0, 6), cum[-1], 6.5)          # a house plot every ~6.5 m along the street
    i_ = np.clip(np.searchsorted(cum, s_, side="right") - 1, 0, len(L) - 1)
    t = (s_ - cum[i_]) / np.maximum(L[i_], 1e-6)
    ALLQ.append(xy[i_] + seg[i_] * t[:, None]); ALLD.append(seg[i_] / np.maximum(L[i_], 1e-6)[:, None])
    ALLC.append(np.full(len(s_), CODE.get(cls, CODE["residential"]))); ALLW.append(np.full(len(s_), wi))
q = np.concatenate(ALLQ); dirv = np.concatenate(ALLD); ccode = np.concatenate(ALLC); wid_ = np.concatenate(ALLW)
nrm = np.stack([-dirv[:, 1], dirv[:, 0]], -1)
idx, rr = nearest_place(q[:, 0], q[:, 1])
print("street samples", len(q), flush=True)
inside = rr < 1.3
share = np.bincount(wid_, inside, minlength=len(streets)) / np.maximum(np.bincount(wid_, minlength=len(streets)), 1)
lanes, vroads = [], []
for wi, (cls, xy) in enumerate(streets):
    if share[wi] > 0.3 and cls in ("residential", "living_street", "service", "unclassified"):
        lanes.append(xy.round(1).tolist())            # streets inside the towns and villages
    elif cls == "unclassified":
        vroads.append(xy.round(1).tolist())           # village roads between them
q, dirv, nrm, ccode, idx, rr = q[inside], dirv[inside], nrm[inside], ccode[inside], idx[inside], rr[inside]
half = np.array([HALF[c] for c in sorted(HALF)])[ccode]
mainr = np.isin(ccode, [CODE[c] for c in ("primary", "secondary", "tertiary", "trunk")])
cc_all = PC[idx]; core = cc_all <= 1
dens = np.where(rr < 1.0, np.clip(1 - rr ** 2, 0, 1) ** 0.6, 0.07)
dens *= np.where(core, 1.0, np.where(cc_all == 2, 0.85, 0.7))
sparse = ~(core & (rr < 0.9)) & (np.arange(len(q)) % 2 == 1)            # every other plot away from a town core
hs = []
for side in (-1.0, 1.0):
    acc = (rng.random(len(q)) < dens) & ~sparse
    n = int(acc.sum()); qq = q[acc]; nn = nrm[acc]; dv = dirv[acc]; ri = rr[acc]; cc = cc_all[acc]
    town = cc <= 1
    wid = np.where(town, rng.uniform(5.5, 7.5, n), rng.uniform(6.5, 10.0, n))
    dep = np.where(town, rng.uniform(9, 15, n), rng.uniform(6, 10, n))
    off = half[acc] + dep / 2 + rng.uniform(0.3, 2.0, n)
    pos = qq + nn * (side * off)[:, None] + dv * rng.uniform(-0.8, 0.8, n)[:, None]
    big = town & (ri < 0.35) & mainr[acc]
    hgt = np.where(town, np.where(rng.random(n) < 0.45, rng.uniform(6, 8, n), rng.uniform(4, 6, n)), rng.uniform(3, 4, n))
    hgt = np.where(big & (rng.random(n) < 0.5), rng.uniform(7, 12, n), hgt)
    roof = np.where(town, rng.choice(6, n, p=ROOFS_TOWN), rng.choice(6, n, p=ROOFS_VILL))
    ang = np.arctan2(dv[:, 1], dv[:, 0]) + rng.normal(0, 0.03, n)
    hs.append(np.stack([pos[:, 0], pos[:, 1], ang, wid, dep, hgt, roof, cc, ri], -1))
hs = np.concatenate(hs) if hs else np.zeros((0, 9))
cx_, cy_ = cell(hs[:, 0], hs[:, 1]); hs = hs[water[cy_, cx_] < 0.5]
print("houses along streets", len(hs), flush=True)

# villages and hamlets with no mapped streets: a compact cluster round the centre, along one main direction
extra = []
for i in range(len(PX)):
    have = np.count_nonzero(np.hypot(hs[:, 0] - PX[i], hs[:, 1] - PY[i]) < PR[i]) if len(hs) else 0
    want = {0: 0, 1: 300, 2: 70, 3: 22}[int(PC[i])]
    need = want - have
    if need <= 0:
        continue
    a0 = rng.uniform(0, math.pi)
    r = np.abs(rng.normal(0, PR[i] * 0.45, need)); th = rng.uniform(0, 2 * math.pi, need)
    x = PX[i] + r * np.cos(th); y = PY[i] + r * np.sin(th)
    n = need
    extra.append(np.stack([x, y, a0 + rng.choice([0, math.pi / 2], n) + rng.normal(0, 0.06, n), rng.uniform(6.5, 10, n),
                           rng.uniform(6, 10, n), rng.uniform(3, 4.2, n), rng.choice(6, n, p=ROOFS_VILL),
                           np.full(n, PC[i]), r / PR[i]], -1))
if extra:
    ex = np.concatenate(extra); cx_, cy_ = cell(ex[:, 0], ex[:, 1]); ex = ex[water[cy_, cx_] < 0.5]
    hs = np.concatenate([hs, ex]); print("plus cluster houses", len(ex), flush=True)
hs = hs.astype(np.float32)

# ---------------- built-up raster, palms ----------------
cnt = np.zeros((ny, nx), np.float32)
cx_, cy_ = cell(hs[:, 0], hs[:, 1]); np.add.at(cnt, (cy_, cx_), 1.0)
built = np.clip(cv2.GaussianBlur(cnt, (0, 0), 1.2) / 0.6, 0, 1)
# near a place: the ring round each settlement (gardens, groves); near water: canals and rivers
near_pl = np.zeros((ny, nx), np.float32)
YY, XX = np.mgrid[0:ny, 0:nx]; gxm = XX * STEP - W / 2; gym = YY * STEP - H / 2
for i in range(len(PX)):
    r0 = PR[i] * 2.2
    c0, r0_ = cell(PX[i] - r0, PY[i] - r0); c1, r1_ = cell(PX[i] + r0, PY[i] + r0)
    sl = (slice(r0_, r1_ + 1), slice(c0, c1 + 1))
    rr_ = np.hypot(gxm[sl] - PX[i], gym[sl] - PY[i]) / PR[i]
    v = np.clip(1.0 - np.abs(rr_ - 1.15) / 1.0, 0, 1)
    near_pl[sl] = np.maximum(near_pl[sl], v)
wl = np.zeros((ny, nx), np.uint8)
for kind, nm, xy in waterlines:
    pts = np.stack(cell(xy[:, 0], xy[:, 1]), -1).astype(np.int32)
    cv2.polylines(wl, [pts], False, 1, 1)
near_w = np.clip(cv2.GaussianBlur(wl.astype(np.float32), (0, 0), 160.0 / STEP) * 9, 0, 1)
noise = cv2.resize(rng.random((max(2, ny // 14), max(2, nx // 14))).astype(np.float32), (nx, ny), interpolation=cv2.INTER_CUBIC)
groves = np.clip((noise - 0.55) / 0.2, 0, 1)
land = np.clip(np.maximum(field, green), 0, 1) * (1 - water)
palm = land * np.clip(0.08 + 0.55 * near_pl + 0.40 * near_w + 0.55 * groves * (0.4 + green), 0, 1)
palm *= (1 - built * 0.7)
if STAGE == "west":
    palm *= 0.35                                    # the plateau is dry land: a few palms by the villages only
print("palm mean on land", round(float(palm[land > 0.5].mean()), 3) if (land > 0.5).any() else 0, flush=True)

np.savez_compressed(os.path.join(DATA, "land_v2.npz"), relief=relief.astype(np.float16), slope=slope.astype(np.float16),
                    built=(built * 255).astype(np.uint8), palm=(palm * 255).astype(np.uint8), houses=hs)
json.dump({"lanes": lanes, "village_roads": vroads,
           "water": [{"kind": k, "name": n, "pts": xy.round(1).tolist()} for k, n, xy in waterlines],
           "places": [{"x": float(a), "y": float(b), "R": float(c), "cls": int(e), "name": f} for a, b, c, e, f in pl]},
          open(os.path.join(DATA, "land_v2_lines.json"), "w", encoding="utf-8"))
print("saved", os.path.join(DATA, "land_v2.npz"), "houses", len(hs), "lanes", len(lanes), "village roads", len(vroads), flush=True)

# preview: satellite-free check image (built red, palms green, relief grey)
prev = np.clip(128 + relief * 1.2, 0, 255).astype(np.uint8)
prev = cv2.cvtColor(prev, cv2.COLOR_GRAY2BGR)
prev[..., 1] = np.maximum(prev[..., 1], (palm * 255).astype(np.uint8))
prev[..., 2] = np.maximum(prev[..., 2], (built * 255).astype(np.uint8))
prev[water > 0.5] = (120, 60, 20)
cv2.imwrite(os.path.join(HERE, "renders", f"land_v2_check_{STAGE}.jpg"), cv2.resize(prev[::-1], (nx // 2, ny // 2)), [cv2.IMWRITE_JPEG_QUALITY, 85])
