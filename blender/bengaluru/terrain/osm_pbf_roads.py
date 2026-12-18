"""Read roads (and the Kaveri / named rivers as lines) for the Bengaluru master terrain from a Geofabrik .osm.pbf,
with no extra packages (protobuf decoded by hand, packed varints with numpy).

Usage: python -I osm_pbf_roads.py <file.osm.pbf> [out.json]
Out: data/blr_roads.json  {"grid": {...}, "roads": {class: [[x0, y0, x1, y1, ...], ...]}, "names": {...}}
     metres east / north of the grid centre (same frame as blr_vectors.json). Licence: ODbL,
     credit "(c) OpenStreetMap contributors" in the YouTube description.
"""
import json, os, struct, sys, time, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "data", "blr_vectors.json")))["grid"]
LAT0, LAT1, LON0, LON1 = G["lat0"], G["lat1"], G["lon0"], G["lon1"]
KEEP = {"motorway": "major", "motorway_link": "major", "trunk": "major", "trunk_link": "major",
        "primary": "primary", "primary_link": "primary", "secondary": "secondary", "secondary_link": "secondary",
        "tertiary": "tertiary", "tertiary_link": "tertiary", "residential": "minor", "unclassified": "minor",
        "living_street": "minor", "service": "service"}
RAIL = {"rail", "subway", "light_rail"}


def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7F) << s
        if c < 0x80:
            return r, i
        s += 7


def fields(b):
    """Yield (field number, wire type, value or (start, end)) for one protobuf message."""
    i, n = 0, len(b)
    while i < n:
        k, i = varint(b, i)
        f, w = k >> 3, k & 7
        if w == 0:
            v, i = varint(b, i); yield f, w, v
        elif w == 2:
            ln, i = varint(b, i); yield f, w, (i, i + ln); i += ln
        elif w == 1:
            yield f, w, b[i:i + 8]; i += 8
        elif w == 5:
            yield f, w, b[i:i + 4]; i += 4
        else:
            raise ValueError("wire type %d" % w)


def packed(b, signed=False):
    """Decode a packed varint run with numpy."""
    a = np.frombuffer(b, np.uint8)
    if a.size == 0:
        return np.zeros(0, np.int64)
    end = (a & 0x80) == 0
    gid = np.concatenate([[0], np.cumsum(end)[:-1]])
    starts = np.flatnonzero(np.concatenate([[True], end[:-1]]))
    pos = np.arange(a.size) - starts[gid]
    vals = np.zeros(int(end.sum()), np.uint64)
    np.add.at(vals, gid, (a & 0x7F).astype(np.uint64) << (7 * pos).astype(np.uint64))
    if signed:
        v = vals.astype(np.int64)
        return (v >> 1) ^ -(v & 1)
    return vals.astype(np.int64)


def main(pbf, out):
    t0 = time.time()
    node_ids, node_lat, node_lon = [], [], []
    ways = []          # (class, name, refs)
    names_seen = {}
    f = open(pbf, "rb")
    nblk = 0
    ids_sorted = None
    while True:
        h = f.read(4)
        if len(h) < 4:
            break
        hl = struct.unpack(">I", h)[0]
        hdr = f.read(hl)
        btype, dsize = None, 0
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
                st = raw[v[0]:v[1]]
                strings = [st[a:b].decode("utf-8", "replace") for _, _, (a, b) in fields(st)]
            elif fn == 2: groups.append(raw[v[0]:v[1]])
            elif fn == 17: gran = v
            elif fn == 19: lato = v
            elif fn == 20: lono = v
        try:
            hw_i = strings.index("highway")
        except ValueError:
            hw_i = -1
        name_i = strings.index("name") if "name" in strings else -1
        rw_i = strings.index("railway") if "railway" in strings else -1
        for g in groups:
            for fn, w, v in fields(g):
                if fn == 2:   # dense nodes
                    d = g[v[0]:v[1]]
                    ids = lat = lon = None
                    for fn2, w2, v2 in fields(d):
                        if fn2 == 1: ids = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 8: lat = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 9: lon = np.cumsum(packed(d[v2[0]:v2[1]], True))
                    la = (lato + gran * lat) * 1e-9; lo = (lono + gran * lon) * 1e-9
                    m = (la >= LAT0) & (la <= LAT1) & (lo >= LON0) & (lo <= LON1)
                    if m.any():
                        node_ids.append(ids[m]); node_lat.append(la[m]); node_lon.append(lo[m])
                elif fn == 3 and (hw_i >= 0 or rw_i >= 0):   # way
                    wb = g[v[0]:v[1]]
                    keys = vals = refs = None
                    for fn2, w2, v2 in fields(wb):
                        if fn2 == 2: keys = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 3: vals = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 8: refs = (v2[0], v2[1])
                    if keys is None:
                        continue
                    cls, name = None, ""
                    for k, vv in zip(keys.tolist(), vals.tolist()):
                        if k == hw_i and strings[vv] in KEEP:
                            cls = KEEP[strings[vv]]
                        elif k == rw_i and strings[vv] in RAIL:
                            cls = "rail"
                        elif k == name_i:
                            name = strings[vv]
                    if cls and refs:
                        ways.append((cls, name, np.cumsum(packed(wb[refs[0]:refs[1]], True))))
        if nblk % 2000 == 0:
            print(f"{nblk} blocks, {sum(len(a) for a in node_ids)} nodes in area, {len(ways)} ways, {time.time() - t0:.0f} s", flush=True)
    ids = np.concatenate(node_ids); la = np.concatenate(node_lat); lo = np.concatenate(node_lon)
    o = np.argsort(ids); ids, la, lo = ids[o], la[o], lo[o]
    x_all = (lo - G["clon"]) * G["mx"]; y_all = (la - G["clat"]) * G["my"]
    roads, names = {}, {}
    for cls, name, refs in ways:
        p = np.searchsorted(ids, refs)
        p = np.clip(p, 0, len(ids) - 1)
        ok = ids[p] == refs
        if ok.sum() < 2:
            continue
        # split at nodes outside the area
        runs = np.split(np.arange(len(refs)), np.flatnonzero(np.diff(ok.astype(int)) != 0) + 1)
        for r in runs:
            if len(r) < 2 or not ok[r[0]]:
                continue
            xy = np.stack([x_all[p[r]], y_all[p[r]]], 1).round(1).ravel().tolist()
            roads.setdefault(cls, []).append(xy)
            if name and cls in ("major", "primary", "secondary"):
                names.setdefault(name, 0); names[name] += 1
    json.dump({"grid": G, "roads": roads, "names": dict(sorted(names.items(), key=lambda kv: -kv[1])[:300]),
               "source": "OpenStreetMap (Geofabrik southern-zone extract), ODbL"}, open(out, "w"))
    print("done", {k: len(v) for k, v in roads.items()}, f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data", "blr_roads.json"))
