"""Namma Metro track (2026-12-20) from the Geofabrik .osm.pbf, built on osm_pbf_water.py. Was: Water supply works for the Bengaluru stages from the Geofabrik .osm.pbf (same hand-made reader as osm_pbf_roads.py):
pipelines (the Cauvery Water Pipeline), pumping stations, water works, reservoirs, canals, dams, weirs, rivers.

Usage: python -I osm_pbf_water.py <file.osm.pbf> [out.json]
Out: data/blr_waterworks.json  {"lines": [{kind, name, tags, xy}], "points": [{kind, name, tags, x, y, lat, lon}]}
     metres east / north of the grid centre. Licence: ODbL, "(c) OpenStreetMap contributors" in the description.
"""
import json, os, struct, sys, time, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm_pbf_roads import fields, packed, G, LAT0, LAT1, LON0, LON1, HERE

WANT = {("railway", "subway"), ("railway", "light_rail"), ("railway", "construction"), ("man_made", "pipeline"), ("man_made", "pumping_station"), ("man_made", "water_works"),
        ("man_made", "reservoir_covered"), ("man_made", "water_tower"), ("man_made", "storage_tank"),
        ("waterway", "canal"), ("waterway", "dam"), ("waterway", "weir"), ("waterway", "river"),
        ("landuse", "reservoir"), ("water", "reservoir"), ("natural", "water")}
EXTRA = ("name", "colour", "construction", "layer", "bridge", "tunnel", "service", "usage", "voltage", "operator")


def kv_match(tags):
    """metro track only: railway=subway / light_rail, or railway=construction with construction=subway|light_rail"""
    r = tags.get("railway")
    if r in ("subway", "light_rail"): return "railway=" + r
    if r == "construction" and tags.get("construction") in ("subway", "light_rail"): return "railway=construction"
    if tags.get("power") in ("line", "minor_line", "cable"): return "power=" + tags["power"]
    if tags.get("power") == "substation": return "power=substation"
    return None


def main(pbf, out):
    t0 = time.time()
    node_ids, node_lat, node_lon, tagged_nodes, ways = [], [], [], [], []
    f = open(pbf, "rb"); nblk = 0
    while True:
        h = f.read(4)
        if len(h) < 4:
            break
        hdr = f.read(struct.unpack(">I", h)[0]); btype, dsize = None, 0
        for fn, w, v in fields(hdr):
            if fn == 1: btype = hdr[v[0]:v[1]].decode()
            elif fn == 3: dsize = v
        blob = f.read(dsize)
        if btype != "OSMData":
            continue
        raw = None
        for fn, w, v in fields(blob):
            if fn == 1: raw = blob[v[0]:v[1]]
            elif fn == 3: raw = zlib.decompress(blob[v[0]:v[1]])
        nblk += 1
        strings, groups, gran, lato, lono = [], [], 100, 0, 0
        for fn, w, v in fields(raw):
            if fn == 1:
                st = raw[v[0]:v[1]]; strings = [st[a:b].decode("utf-8", "replace") for _, _, (a, b) in fields(st)]
            elif fn == 2: groups.append(raw[v[0]:v[1]])
            elif fn == 17: gran = v
            elif fn == 19: lato = v
            elif fn == 20: lono = v
        want_any = any(s in strings for s in ("railway", "power"))
        for g in groups:
            for fn, w, v in fields(g):
                if fn == 2:
                    d = g[v[0]:v[1]]; ids = lat = lon = kvs = None
                    for fn2, w2, v2 in fields(d):
                        if fn2 == 1: ids = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 8: lat = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 9: lon = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 10: kvs = packed(d[v2[0]:v2[1]])
                    la = (lato + gran * lat) * 1e-9; lo = (lono + gran * lon) * 1e-9
                    m = (la >= LAT0) & (la <= LAT1) & (lo >= LON0) & (lo <= LON1)
                    if m.any():
                        node_ids.append(ids[m]); node_lat.append(la[m]); node_lon.append(lo[m])
                        if want_any and kvs is not None and kvs.size:
                            # keys_vals: k v k v ... 0 per node
                            kl = kvs.tolist(); i = 0
                            for n in range(len(ids)):
                                tags = {}
                                while i < len(kl) and kl[i] != 0:
                                    tags[strings[kl[i]]] = strings[kl[i + 1]]; i += 2
                                i += 1
                                if tags and m[n]:
                                    kind = kv_match(tags)
                                    if kind:
                                        tagged_nodes.append((kind, tags, float(la[n]), float(lo[n])))
                elif fn == 3 and want_any:
                    wb = g[v[0]:v[1]]; keys = vals = refs = None
                    for fn2, w2, v2 in fields(wb):
                        if fn2 == 2: keys = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 3: vals = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 8: refs = (v2[0], v2[1])
                    if keys is None or refs is None:
                        continue
                    tags = {strings[k]: strings[vv] for k, vv in zip(keys.tolist(), vals.tolist())}
                    kind = kv_match(tags)
                    if kind:
                        ways.append((kind, tags, np.cumsum(packed(wb[refs[0]:refs[1]], True))))
        if nblk % 2000 == 0:
            print(f"{nblk} blocks, {len(ways)} ways, {len(tagged_nodes)} points, {time.time() - t0:.0f} s", flush=True)
    ids = np.concatenate(node_ids); la = np.concatenate(node_lat); lo = np.concatenate(node_lon)
    o = np.argsort(ids); ids, la, lo = ids[o], la[o], lo[o]
    X = (lo - G["clon"]) * G["mx"]; Y = (la - G["clat"]) * G["my"]
    lines, points = [], []
    for kind, tags, refs in ways:
        p = np.clip(np.searchsorted(ids, refs), 0, len(ids) - 1); ok = ids[p] == refs
        if ok.sum() < 2:
            continue
        keep = {k: tags[k] for k in EXTRA if k in tags}
        closed = refs[0] == refs[-1]
        runs = np.split(np.arange(len(refs)), np.flatnonzero(np.diff(ok.astype(int)) != 0) + 1)
        for r in runs:
            if len(r) < 2 or not ok[r[0]]:
                continue
            lines.append({"kind": kind, "closed": bool(closed), **keep,
                          "xy": np.stack([X[p[r]], Y[p[r]]], 1).round(1).ravel().tolist()})
        if kind.startswith("man_made") and kind != "man_made=pipeline":   # areas: also a centre point
            q = p[ok]; points.append({"kind": kind, **keep, "x": round(float(X[q].mean()), 1), "y": round(float(Y[q].mean()), 1),
                                      "lat": round(float(la[q].mean()), 5), "lon": round(float(lo[q].mean()), 5)})
    for kind, tags, a, b in tagged_nodes:
        keep = {k: tags[k] for k in EXTRA if k in tags}
        points.append({"kind": kind, **keep, "x": round((b - G["clon"]) * G["mx"], 1), "y": round((a - G["clat"]) * G["my"], 1),
                       "lat": round(a, 5), "lon": round(b, 5)})
    json.dump({"grid": G, "lines": lines, "points": points, "source": "OpenStreetMap (Geofabrik), ODbL"}, open(out, "w"))
    from collections import Counter
    print("done lines", Counter(l["kind"] for l in lines), "points", Counter(p["kind"] for p in points), f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data", "blr_metro.json"))
