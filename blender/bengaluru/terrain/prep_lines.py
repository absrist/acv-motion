"""Line layers for build_lpcity's "lines" shot option (2026-12-20): real outlines and routes as {"lines": [[[lat, lon], ...]]}.
Out (stages/lpcity/data/):
  bbmp_2007.json       Bengaluru city limit as OSM has it (relation 7902476, ~713 km2 BBMP area, 2007 onward)
  gba_corporations.json  the five City Corporations of the Greater Bengaluru Authority (Sept 2025), OSM relations 19369533-37
  gba_outer.json       the outer edge of the five together (raster union, 25 m)
  metro_<line>.json    Namma Metro track by line (from blr_metro.json, OSM): purple, green, yellow, pink, blue (+ _uc for construction)
  power_lines.json     power lines (OSM power=line)
Sources: OpenStreetMap contributors (ODbL), via Nominatim and Geofabrik. Credit in the YouTube description.
"""
import json, os, glob, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data"); OUT = os.path.join(HERE, "..", "stages", "lpcity", "data")
os.makedirs(OUT, exist_ok=True)

def rings(geo):
    t = geo["type"]; c = geo["coordinates"]
    polys = [c] if t == "Polygon" else (c if t == "MultiPolygon" else [])
    return [[[la, lo] for lo, la in poly[0]] for poly in polys]

def dump(name, lines):
    json.dump({"lines": [[[round(a, 6), round(b, 6)] for a, b in l] for l in lines]}, open(os.path.join(OUT, name), "w"))
    print(name, len(lines), "lines", sum(len(l) for l in lines), "points")

b = json.load(open(os.path.join(HERE, "..", "..", "..", "data", "bengaluru_outline_nominatim.json"), encoding="utf-8"))
b = b if isinstance(b, list) else [b]
dump("bbmp_2007.json", rings(b[0]["geojson"]))
corp = []
for f in sorted(glob.glob(os.path.join(D, "gba", "*City_Corporation.json"))):
    r = json.load(open(f, encoding="utf-8"))[0]; corp += rings(r["geojson"])
dump("gba_corporations.json", corp)
# outer edge of the five: rasterise and trace
import cv2
allp = np.array([p for r in corp for p in r]); la0, lo0 = allp.min(0) - 0.01; la1, lo1 = allp.max(0) + 0.01
res = 25.0; my = 110574.0; mx = 111320.0 * np.cos(np.radians((la0 + la1) / 2))
W = int((lo1 - lo0) * mx / res) + 1; H = int((la1 - la0) * my / res) + 1
img = np.zeros((H, W), np.uint8)
for r in corp:
    pts = np.array([[(lo - lo0) * mx / res, (la1 - la) * my / res] for la, lo in r], np.int32)
    cv2.fillPoly(img, [pts], 255)
img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
cs, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
outer = [[la1 - y * res / my, lo0 + x * res / mx] for x, y in c]; outer.append(outer[0])
print("gba outer area km2", round(cv2.contourArea(max(cs, key=cv2.contourArea)) * res * res / 1e6, 1))
dump("gba_outer.json", [outer])
# metro + power (after osm_pbf_metro.py)
mp = os.path.join(D, "blr_metro.json")
if os.path.exists(mp):
    M = json.load(open(mp)); G = M["grid"]
    toll = lambda xy: [[G["clat"] + y / G["my"], G["clon"] + x / G["mx"]] for x, y in zip(xy[0::2], xy[1::2])]
    by = {}
    from collections import Counter
    names = Counter()
    for l in M["lines"]:
        k = l["kind"]; nm = (l.get("name") or "") + " " + (l.get("colour") or "")
        if k.startswith("power="):
            if k in ("power=line",): by.setdefault("power_lines", []).append(toll(l["xy"]))
            continue
        if l.get("service") in ("yard", "siding", "spur", "crossover") or l.get("usage") == "industrial": continue
        names[nm.strip()] += 1
        low = nm.lower(); line = next((c for c in ("purple", "green", "yellow", "pink", "blue") if c in low), None)
        if line is None:   # Namma Metro build "reaches": Purple = east-west (Reach 1, 1A, 1B, 2, 2A, 2B, UG1), Green = north-south (3, 3A-C, 4, 4A, 4B, UG2)
            import re
            m_ = re.search(r"reach[- ]?(\d)([abc]?)", low) or re.search(r"underground ug(\d)", low)
            if m_ and ("reach" in m_.group(0)):
                line = "purple" if m_.group(1) in ("1", "2") else ("green" if m_.group(1) in ("3", "4") else None)
            elif m_:
                line = "purple" if m_.group(1) == "1" else "green"
        if "depot" in low or not low.strip(): continue
        if line is None: line = "other"
        if k == "railway=construction": line += "_uc"
        by.setdefault("metro_" + line, []).append(toll(l["xy"]))
    print("metro names", names.most_common(25))
    for k, v in by.items(): dump(k + ".json", v)
