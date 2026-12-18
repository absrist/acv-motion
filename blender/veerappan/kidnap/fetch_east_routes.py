"""Veerappan CH10 east stage (S11, S13, S14): the roads each journey follows, from the public OSRM router
(OpenStreetMap data), through towns checked on Google Maps' directions (2026-12-19, public/gmap/*_dir.png):
  Sathyamangalam -> Erode: Google's first route is SH 15 via Gobichettipalayam (61.8 km, 1 h 14 min).
  Singampettai -> Nerunjipettai: NH 544H along the Kaveri's west bank (7.2 km).
  Dhimbam ghat (NH 948): Google gave no direct route at night (the tiger reserve's night traffic ban), so its length
  comes from OSM: Version B's road-head is put 7.5 km of road above Bannari ("7-8 km by vehicle ... past Bannari").
Writes data_east/routes_osrm.json (cached: a route already there is not fetched again). Lat/lon lists.
    python -I fetch_east_routes.py
"""
import json, os, math, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data_east", "routes_osrm.json")
P = {"sathy": (11.5011, 77.2451), "gobi": (11.4552, 77.4351), "erode": (11.3406, 77.7172), "bannari": (11.5528, 77.1389),
     "dimbam": (11.6297, 77.1190), "anthiyur": (11.5753, 77.5886), "singam": (11.5922, 77.7286), "nerunji": (11.6543, 77.7585),
     "coimbatore": (11.0168, 76.9558), "nh948_sathy": (11.540, 77.185)}
WANT = {   # name: waypoints (lat, lon)
    "gov_road": [P["nh948_sathy"], P["sathy"], P["gobi"], P["erode"]],                  # S11, Govindaraj, by road
    "ghat": [P["dimbam"], P["bannari"], P["sathy"]],                                       # S13, NH 948 down the ghat
    "c_erode": [P["dimbam"], P["bannari"], P["sathy"], P["gobi"], P["erode"]],             # S13, version C
    "c_coimbatore": [P["erode"], P["coimbatore"]],                                         # S13, version C, onwards
    "kaveri_road": [(11.4406, 77.6824), P["singam"], P["nerunji"], (11.7902, 77.7981)],    # S14, Bhavani - Mettur road
    "muzh_singam": [(11.6745, 77.7650), P["singam"]],                                      # S14, 16 Nov to the school ground
}

def osrm(wps):
    s = ";".join(f"{lo},{la}" for la, lo in wps)
    url = f"https://router.project-osrm.org/route/v1/driving/{s}?overview=full&geometries=geojson&steps=false"
    req = urllib.request.Request(url, headers={"User-Agent": "acv-map-prep/1.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=60).read())
    r = d["routes"][0]
    return {"km": round(r["distance"] / 1000, 2), "min": round(r["duration"] / 60), "ll": [[round(la, 5), round(lo, 5)] for lo, la in r["geometry"]["coordinates"]]}

have = json.load(open(OUT)) if os.path.exists(OUT) else {}
for k, wps in WANT.items():
    if k in have:
        continue
    have[k] = osrm(wps); time.sleep(1.2)
    print(k, have[k]["km"], "km", have[k]["min"], "min", len(have[k]["ll"]), "pts", flush=True)
json.dump(have, open(OUT, "w"))

def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    return 6371 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
# the ghat: road length Dimbam -> Bannari, and the point 7.5 km of road above Bannari
g = have["ghat"]["ll"]; ib = min(range(len(g)), key=lambda i: hav(g[i], P["bannari"]))
up = 0.0; i = ib
while i > 0 and up < 7.5:
    up += hav(g[i], g[i - 1]); i -= 1
print("ghat: Dimbam -> Bannari by road", round(sum(hav(g[j], g[j + 1]) for j in range(ib)), 2), "km; road-head (7.5 km above Bannari):", g[i])
have["_roadhead"] = g[i]; have["_roadhead_i"] = i; have["_bannari_i"] = ib
json.dump(have, open(OUT, "w"))
