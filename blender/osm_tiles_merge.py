"""Download an area from the main OpenStreetMap API in tiles and merge them into one .osm file.

The public Overpass servers are blocked/down from the PC's connection (2026-12-14), so Blosm reads
a file instead. The OSM API returns at most 50,000 nodes per request, so big areas go in tiles.

    python -I osm_tiles_merge.py <out.osm> <minLon> <minLat> <maxLon> <maxLat> [nx] [ny]
"""
import sys, time, urllib.request, xml.etree.ElementTree as ET

out, x0, y0, x1, y1 = sys.argv[1], *map(float, sys.argv[2:6])
nx = int(sys.argv[6]) if len(sys.argv) > 6 else 2
ny = int(sys.argv[7]) if len(sys.argv) > 7 else 2
seen = {"node": {}, "way": {}, "relation": {}}
for i in range(nx):
    for j in range(ny):
        bx0 = x0 + (x1 - x0) * i / nx; bx1 = x0 + (x1 - x0) * (i + 1) / nx
        by0 = y0 + (y1 - y0) * j / ny; by1 = y0 + (y1 - y0) * (j + 1) / ny
        url = f"https://api.openstreetmap.org/api/0.6/map?bbox={bx0:.5f},{by0:.5f},{bx1:.5f},{by1:.5f}"
        req = urllib.request.Request(url, headers={"User-Agent": "osm-tiles-merge/1.0"})
        data = urllib.request.urlopen(req, timeout=180).read()
        root = ET.fromstring(data)
        n = 0
        for el in root:
            if el.tag in seen and el.get("id") not in seen[el.tag]:
                seen[el.tag][el.get("id")] = el; n += 1
        print(f"tile {i},{j}: {len(data)//1024} KB, {n} new elements", flush=True)
        time.sleep(1)
osm = ET.Element("osm", version="0.6", generator="osm_tiles_merge")
ET.SubElement(osm, "bounds", minlat=str(y0), minlon=str(x0), maxlat=str(y1), maxlon=str(x1))
for tag in ("node", "way", "relation"):
    for el in seen[tag].values():
        osm.append(el)
ET.ElementTree(osm).write(out, encoding="utf-8", xml_declaration=True)
print("nodes", len(seen["node"]), "ways", len(seen["way"]), "relations", len(seen["relation"]), "->", out)
