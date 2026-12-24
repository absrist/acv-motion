"""Real land and roads round M.M. Hills (Chapter III, S06): AWS Terrarium z13 tiles + OpenStreetMap ways -> data_mmhills/land.npz, osm.json (Mac, 24 Dec 2026).
Local metres: x east, y north, centre = Google's M.M. Hills police station 12.0307, 77.5914."""
import os, json, math, shutil, urllib.request, xml.etree.ElementTree as E, concurrent.futures as cf
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_mmhills"); OLD = os.path.join(D, "..", "..", "data", "terrarium"); UA = {"User-Agent": "acvio-map-prep/1.0"}
LA0, LO0 = 12.0307, 77.5914; Z = 13; n = 2 ** Z
tx = lambda lo: (lo + 180) / 360 * n; ty = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
X0, X1, Y0, Y1 = 5859, 5864, 3817, 3823
def tile(a):
    x, y = a; f = os.path.join(D, f"13_{x}_{y}.png")
    if not os.path.exists(f):
        o = os.path.join(OLD, f"13_{x}_{y}.png")
        if os.path.exists(o): shutil.copy(o, f)
        else: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png", headers=UA), timeout=40).read())
    return a, np.asarray(Image.open(f).convert("RGB"), np.float32)
def osm():
    f = os.path.join(D, "mmhills.osm")
    if not os.path.exists(f): open(f, "wb").write(urllib.request.urlopen(urllib.request.Request("https://api.openstreetmap.org/api/0.6/map?bbox=77.555,12.000,77.630,12.060", headers=UA), timeout=90).read())
    return f
with cf.ThreadPoolExecutor(4) as ex:
    fo = ex.submit(osm); T = dict(ex.map(tile, [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]))
big = np.vstack([np.hstack([T[(x, y)] for x in range(X0, X1 + 1)]) for y in range(Y0, Y1 + 1)]); H = big[..., 0] * 256 + big[..., 1] + big[..., 2] / 256 - 32768
mpp = 40075016.7 * math.cos(math.radians(LA0)) / n / 256; cx, cy = (tx(LO0) - X0) * 256, (ty(LA0) - Y0) * 256
xs = (np.arange(H.shape[1]) + .5 - cx) * mpp; ys = -(np.arange(H.shape[0]) + .5 - cy) * mpp
np.savez_compressed(os.path.join(D, "land.npz"), xs=xs.astype(np.float32), ys=ys[::-1].astype(np.float32), H=H[::-1].astype(np.float32))
loc = lambda la, lo: (round((tx(lo) - X0) * 256 * mpp - cx * mpp, 1), round(-((ty(la) - Y0) * 256 - cy) * mpp, 1))
r = E.parse(fo.result()).getroot(); N = {k.get("id"): (float(k.get("lat")), float(k.get("lon"))) for k in r.iter("node")}; ways, named = [], []
for w in r.iter("way"):
    t = {k.get("k"): k.get("v") for k in w.iter("tag")}; p = [loc(*N[k.get("ref")]) for k in w.iter("nd") if k.get("ref") in N]
    if "highway" in t or "building" in t or t.get("natural") == "water": ways.append(dict(kind="road:" + t["highway"] if "highway" in t else "building" if "building" in t else "water", name=t.get("name", ""), pts=p))
for k in r.iter("node"):
    t = {q.get("k"): q.get("v") for q in k.iter("tag")}
    if t.get("name"): named.append((t["name"], t.get("place") or t.get("amenity") or t.get("natural") or "", loc(*N[k.get("id")])))
json.dump(dict(ways=ways, named=named, temple=loc(12.03143, 77.59378), police=loc(12.03067, 77.59136), nalroad=loc(12.01334, 77.50056)), open(os.path.join(D, "osm.json"), "w"))
import collections; print(H.shape, round(mpp, 2), "z", H.min(), H.max(), collections.Counter(w["kind"] for w in ways)); print(named[:40])
i = np.argmin(abs(ys)); j = np.argmin(abs(xs)); print("town z", H[i, j], "temple", loc(12.03143, 77.59378))
gy, gx = np.gradient(H, mpp); sh = np.clip(.55 + (-gx * .7 + gy * .7) * .9, 0, 1); from PIL import ImageDraw
im = Image.fromarray((np.dstack([sh * 255 * (.5 + .5 * (H - 200) / 1100).clip(0, 1)] * 3)).astype(np.uint8)); d = ImageDraw.Draw(im); px = lambda p: (p[0] / mpp + cx, -p[1] / mpp + cy)
for w in ways:
    c = (255, 190, 60) if w["kind"].startswith("road") else (255, 60, 60) if w["kind"] == "building" else (80, 140, 255); d.line([px(p) for p in w["pts"]], fill=c, width=2)
R = 330; im.crop((int(cx) - R, int(cy) - R, int(cx) + R, int(cy) + R)).resize((1320, 1320)).save(os.path.join(D, "preview.jpg")); im.save(os.path.join(D, "preview_all.jpg"))
