"""Veerappan CH10 east stage (S11 Erode, S13 release, S14 Kaveri side): download its raw data.
Area lon 77.00-77.86, lat 11.28-11.82 (the zone's south edge to Erode, Anthiyur, Bhavani and the Kaveri to Mettur).
  terrain: AWS Terrarium z13 tiles -> data_east/terrarium/13_x_y.png (copies the ones data/terrarium already has)
  OSM:     main OSM API, 0.2 deg tiles split in four whenever a tile has too many nodes; buildings are dropped
           per tile (only roads, water, rivers and places are used) -> data_east/east.osm
Run with the ComfyUI venv python:  python -I fetch_east_data.py
"""
import math, os, shutil, sys, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data_east")
LON0, LON1, LAT0, LAT1 = 77.00, 77.86, 11.28, 11.82
OSMNAME = "east.osm"
if "--south" in sys.argv:          # 2026-12-19: the stage grew 12 km south (Erode needs room below it in the frame)
    LAT0, LAT1, OSMNAME = 11.16, 11.28, "east_south.osm"
UA = {"User-Agent": "osm-tiles-merge/1.0"}

def tile_xy(lat, lon, z):
    n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)

x0, y0 = tile_xy(LAT1, LON0, 13); x1, y1 = tile_xy(LAT0, LON1, 13)
got = 0
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        dst = os.path.join(OUT, "terrarium", f"13_{x}_{y}.png")
        if os.path.exists(dst):
            continue
        old = os.path.join(HERE, "data", "terrarium", f"13_{x}_{y}.png")
        if os.path.exists(old):
            shutil.copy(old, dst); continue
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png"
        for k in range(4):
            try:
                open(dst, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()); got += 1; break
            except Exception as e:
                print("retry", x, y, e, flush=True); time.sleep(3)
print(f"terrarium: {(x1-x0+1)*(y1-y0+1)} tiles, {got} downloaded", flush=True)

KEEP_WAY = lambda t: ("highway" in t or "waterway" in t or t.get("natural") == "water" or t.get("landuse") == "reservoir"
                      or "place" in t) and "building" not in t
nodes, ways, rels = {}, {}, {}
calls = 0

def fetch(bx0, by0, bx1, by1, depth=0):
    global calls
    url = f"https://api.openstreetmap.org/api/0.6/map?bbox={bx0:.5f},{by0:.5f},{bx1:.5f},{by1:.5f}"
    for k in range(3):
        try:
            calls += 1
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=240).read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (400, 509) and depth < 4:   # too many nodes / bandwidth: split
                mx, my = (bx0 + bx1) / 2, (by0 + by1) / 2
                print(f"  split {bx0:.3f},{by0:.3f} ({e.code})", flush=True); time.sleep(1)
                for a in ((bx0, by0, mx, my), (mx, by0, bx1, my), (bx0, my, mx, by1), (mx, my, bx1, by1)):
                    fetch(*a, depth=depth + 1)
                return
            print("  http", e.code, "retry", flush=True); time.sleep(10)
        except Exception as e:
            print("  error", e, "retry", flush=True); time.sleep(10)
    else:
        print("  GAVE UP on", url, flush=True); return
    root = ET.fromstring(data); del data
    tn = {e.get("id"): e for e in root.iter("node")}
    keep_nodes = set()
    for w in root.iter("way"):
        t = {x.get("k"): x.get("v") for x in w.findall("tag")}
        if "building" in t:
            continue
        ways[w.get("id")] = w
        keep_nodes.update(n.get("ref") for n in w.findall("nd"))
    for r in root.iter("relation"):
        rels[r.get("id")] = r
    for i, e in tn.items():
        if i in keep_nodes or any(x.get("k") == "place" for x in e.findall("tag")):
            nodes[i] = e
    print(f"tile {bx0:.2f},{by0:.2f}: {len(nodes)} nodes, {len(ways)} ways kept so far (call {calls})", flush=True)
    time.sleep(1)

S = 0.2
lon = LON0
while lon < LON1 - 1e-9:
    lat = LAT0
    while lat < LAT1 - 1e-9:
        fetch(lon, lat, min(lon + S, LON1), min(lat + S, LAT1))
        lat += S
    lon += S
osm = ET.Element("osm", version="0.6", generator="fetch_east_data")
ET.SubElement(osm, "bounds", minlat=str(LAT0), minlon=str(LON0), maxlat=str(LAT1), maxlon=str(LON1))
for d in (nodes, ways, rels):
    for e in d.values():
        osm.append(e)
ET.ElementTree(osm).write(os.path.join(OUT, OSMNAME), encoding="utf-8", xml_declaration=True)
print(f"OSM done: {len(nodes)} nodes, {len(ways)} ways, {len(rels)} relations, {calls} API calls", flush=True)
