"""Bengaluru stages, satellite version (PC): a stage of any box, ground = real heights + a Google satellite mosaic.

  python -I prep_sat_stage.py <stage> <lat0> <lat1> <lon0> <lon1> [step m] [from_stage]

Made 2026-12-19 for the "Ridge & Flow" look (user: Google Maps aerial stills with our own glowing flow lines on top,
less Blender). Unlike prep_stage.py it does not need the master grid, so the box can reach past it (the Kaveri south
and west of Shivanasamudra). Heights: AWS Terrain Tiles (terrarium z13, public, no key), downloaded into
terrain/data/terrarium as needed. Vectors (rivers, pipeline, works, places) are re-projected from an existing stage
(default kaveri). The ground picture is gmap_mosaic.py's land_sat.jpg; land_mask.png is written empty (no WorldCover
outside the master box; the satellite shows water and the city itself).
Writes stages/<stage>/inputs/: height.npz, vectors.json, land_mask.png (small, blank).
"""
import glob, json, math, os, sys, time, urllib.request
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "..", "terrain", "data", "terrarium")
STAGE = sys.argv[1]; lat0, lat1, lon0, lon1 = (float(v) for v in sys.argv[2:6])
STEP = float(sys.argv[6]) if len(sys.argv) > 6 else 45.0
SRC = sys.argv[7] if len(sys.argv) > 7 else "kaveri"
OUT = os.path.join(HERE, STAGE, "inputs"); os.makedirs(OUT, exist_ok=True)
Z = int(os.environ.get("BLR_TZ", "13"))


def tile_xy(lat, lon):
    n = 2 ** Z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


x0, y1 = tile_xy(lat0, lon0); x1, y0 = tile_xy(lat1, lon1)
tx0, tx1, ty0, ty1 = int(x0), int(x1), int(y0), int(y1)
got = 0
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        f = os.path.join(TT, f"{Z}_{tx}_{ty}.png")
        if os.path.exists(f):
            continue
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png"
        req = urllib.request.Request(url, headers={"User-Agent": "acv-map-research/1.0"})
        for attempt in range(3):
            try:
                open(f, "wb").write(urllib.request.urlopen(req, timeout=60).read()); got += 1; break
            except Exception as e:
                time.sleep(2); print("retry", tx, ty, e)
print("tiles", (tx1 - tx0 + 1) * (ty1 - ty0 + 1), "downloaded", got)

# mosaic the tiles into one height image (terrarium: h = R*256 + G + B/256 - 32768)
NT = 256
mos = np.zeros(((ty1 - ty0 + 1) * NT, (tx1 - tx0 + 1) * NT), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        im = cv2.imread(os.path.join(TT, f"{Z}_{tx}_{ty}.png"), cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)
        mos[(ty - ty0) * NT:(ty - ty0 + 1) * NT, (tx - tx0) * NT:(tx - tx0 + 1) * NT] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768

clat, clon = (lat0 + lat1) / 2, (lon0 + lon1) / 2
my = 110574.0 * 1.0; mx = 111320.0 * math.cos(math.radians(clat))
W = (lon1 - lon0) * mx; Hh = (lat1 - lat0) * my
nx = int(W // STEP) + 1; ny = int(Hh // STEP) + 1
la = np.linspace(lat0, lat1, ny); lo = np.linspace(lon0, lon1, nx)          # row 0 = south (like prep_stage.py)
px = (lo + 180) / 360 * 2 ** Z * NT - tx0 * NT
py = (1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / math.pi) / 2 * 2 ** Z * NT - ty0 * NT
PX, PY = np.meshgrid(px.astype(np.float32), py.astype(np.float32))
hs = cv2.remap(mos, PX, PY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
hs = cv2.GaussianBlur(hs, (0, 0), 0.6)
grid = dict(nx=nx, ny=ny, step=STEP, w=W, h=Hh, lat0=lat0, lat1=lat1, lon0=lon0, lon1=lon1, clat=clat, clon=clon, mx=mx, my=my)
np.savez_compressed(os.path.join(OUT, "height.npz"), dm=np.clip(hs * 10, 0, 65535).astype(np.uint16),
                    lakes=np.zeros((ny, nx), np.uint8), grid=json.dumps(grid))
print("height", hs.shape, round(float(hs.min())), round(float(hs.max())), "m")
cv2.imwrite(os.path.join(OUT, "land_mask.png"), np.zeros((64, 64, 4), np.uint8))

# vectors from the source stage, re-projected
S = json.load(open(os.path.join(HERE, SRC, "inputs", "vectors.json"))); gs = S["grid"]


def rep(xy):
    a = np.array(xy, np.float64).reshape(-1, 2)
    lon_ = a[:, 0] / gs["mx"] + gs["clon"]; lat_ = a[:, 1] / gs["my"] + gs["clat"]
    return np.stack([(lon_ - clon) * mx, (lat_ - clat) * my], 1).round(1).tolist()


V = {"grid": grid}
for k in ("rivers", "pipeline", "canals"):
    V[k] = [{**r, "xy": rep(r["xy"])} for r in S[k]]
V["works"] = S.get("works", [])
V["places"] = [{**p, "xy": [round((p["lon"] - clon) * mx, 1), round((p["lat"] - clat) * my, 1)]} for p in S["places"]]
V["roads"] = {k: ([{**r, "xy": rep(r["xy"])} for r in v] if v and isinstance(v[0], dict) else [rep(l) for l in v])
              for k, v in S["roads"].items()}
json.dump(V, open(os.path.join(OUT, "vectors.json"), "w"))
print("vectors", {k: len(v) for k, v in V.items() if isinstance(v, list)})
