"""Silk Board's real elevated roads and metro from OpenStreetMap (2026-12-20, user: "Add the flyover").
In:  data/silkboard_osm/silkboard.osm  (OSM API map call, bbox 77.612,12.908,77.634,12.927; ODbL)
Out: ../stages/lpcity/data/silkboard_flyovers.json  {"ways": [{id, name, kind: road|metro, layer, lanes, oneway, nodes: [[lat, lon], ...],
     end0/end1: "ground" | "join" | "open", join0/join1: [layers of the elevated ways met there]}]}
Elevated = highway motorway/trunk/primary/secondary (+ links) with bridge=yes|viaduct or layer >= 1, and railway=subway|light_rail
with bridge=viaduct. Construction and proposed ways are left out."""
import json, os, sys
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "silkboard_osm", "silkboard.osm")
OUT = os.path.join(HERE, "..", "stages", "lpcity", "data", "silkboard_flyovers.json")
MAJOR = {"motorway", "trunk", "primary", "secondary", "motorway_link", "trunk_link", "primary_link", "secondary_link"}
r = ET.parse(SRC).getroot()
nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in r.iter("node")}
elev, ground_nodes = [], {}
for w in r.iter("way"):
    t = {k.get("k"): k.get("v") for k in w.iter("tag")}
    nd = [x.get("ref") for x in w.iter("nd") if x.get("ref") in nodes]
    if len(nd) < 2: continue
    hw, rw = t.get("highway"), t.get("railway")
    try: layer = int(t.get("layer", "0"))
    except ValueError: layer = 0
    is_road = hw in MAJOR and (t.get("bridge") in ("yes", "viaduct") or layer >= 1)
    is_metro = rw in ("subway", "light_rail") and t.get("bridge") == "viaduct"
    if is_road or is_metro:
        ow = t.get("oneway", "no")
        lanes = t.get("lanes")
        try: lanes = int(lanes)
        except (TypeError, ValueError): lanes = 1 if hw and hw.endswith("_link") else 2
        elev.append(dict(id=int(w.get("id")), name=t.get("name", ""), kind="road" if is_road else "metro", hw=hw or rw,
                         layer=max(1, layer), lanes=lanes, oneway=1 if ow == "yes" else (-1 if ow == "-1" else 0), nd=nd))
    elif hw and hw not in ("footway", "steps", "path", "cycleway", "construction", "proposed", "pedestrian", "corridor"):
        for n_ in nd: ground_nodes[n_] = True
use = {}
for e in elev:
    for n_ in (e["nd"][0], e["nd"][-1]): use.setdefault(n_, []).append(e)
for e in elev:
    for end, n_ in (("0", e["nd"][0]), ("1", e["nd"][-1])):
        others = [o for o in use.get(n_, []) if o is not e and o["kind"] == e["kind"]]
        mids = [o for o in elev if o is not e and o["kind"] == e["kind"] and n_ in o["nd"][1:-1]]
        if others or mids:
            e["end" + end] = "join"; e["join" + end] = [o["layer"] for o in others + mids]
        elif n_ in ground_nodes and e["kind"] == "road":
            e["end" + end] = "ground"; e["join" + end] = []
        else:
            e["end" + end] = "open"; e["join" + end] = []
for e in elev:
    e["nodes"] = [list(nodes[n_]) for n_ in e.pop("nd")]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({"source": "OpenStreetMap (ODbL), API map call 2026-12-20", "ways": elev}, open(OUT, "w"), indent=0)
from collections import Counter
print(len(elev), "elevated ways", Counter((e["kind"], e["layer"]) for e in elev), Counter(e["end0"] + "/" + e["end1"] for e in elev))
for e in elev: print(e["id"], e["kind"], e["layer"], e["lanes"], e["oneway"], e["end0"], e["end1"], e["name"].encode("ascii", "replace").decode()[:40])
