"""Buildings with a floor count or height (building:levels / height tags) for the Bengaluru master box, from the
Geofabrik .osm.pbf, with no extra packages (reuses the hand protobuf reader of osm_pbf_roads.py). 2026-12-19.

Usage: python -I osm_pbf_towers.py <file.osm.pbf> [out.npz]
Out: data/osm_towers.npz
     ring_xy (float32, metres east / north of the grid centre, closing point dropped), ring_start (int64, n+1),
     levels (float32, -1 unknown), height (float32 m, -1 unknown), start (float32 year from start_date, -1 unknown),
     part (bool: building:part), meta (json: names, building values). Licence: ODbL, "(c) OpenStreetMap contributors".
"""
import json, os, re, struct, sys, time, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from osm_pbf_roads import fields, packed, G, LAT0, LAT1, LON0, LON1   # noqa: E402


def num(s):
    m = re.match(r"\s*([0-9]+(?:\.[0-9]+)?)", s or "")
    return float(m.group(1)) if m else -1.0


def year(s):
    m = re.search(r"(1[89][0-9]{2}|20[0-9]{2})", s or "")
    return float(m.group(1)) if m else -1.0


def main(pbf, out):
    t0 = time.time()
    node_ids, node_lat, node_lon = [], [], []
    ways = []          # (levels, height, start, name, building value, is part, refs)
    f = open(pbf, "rb"); nblk = 0
    while True:
        h = f.read(4)
        if len(h) < 4: break
        hl = struct.unpack(">I", h)[0]; hdr = f.read(hl); btype, dsize = None, 0
        for fn, w, v in fields(hdr):
            if fn == 1: btype = hdr[v[0]:v[1]].decode()
            elif fn == 3: dsize = v
        blob = f.read(dsize)
        if btype != "OSMData": continue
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
        ix = {k: (strings.index(k) if k in strings else -1) for k in
              ("building", "building:part", "building:levels", "height", "start_date", "name")}
        tagged = ix["building:levels"] >= 0 or ix["height"] >= 0
        for g in groups:
            for fn, w, v in fields(g):
                if fn == 2:   # dense nodes
                    d = g[v[0]:v[1]]; ids = lat = lon = None
                    for fn2, w2, v2 in fields(d):
                        if fn2 == 1: ids = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 8: lat = np.cumsum(packed(d[v2[0]:v2[1]], True))
                        elif fn2 == 9: lon = np.cumsum(packed(d[v2[0]:v2[1]], True))
                    la = (lato + gran * lat) * 1e-9; lo = (lono + gran * lon) * 1e-9
                    m = (la >= LAT0) & (la <= LAT1) & (lo >= LON0) & (lo <= LON1)
                    if m.any():
                        node_ids.append(ids[m]); node_lat.append(la[m]); node_lon.append(lo[m])
                elif fn == 3 and tagged:   # way
                    wb = g[v[0]:v[1]]; keys = vals = refs = None
                    for fn2, w2, v2 in fields(wb):
                        if fn2 == 2: keys = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 3: vals = packed(wb[v2[0]:v2[1]])
                        elif fn2 == 8: refs = (v2[0], v2[1])
                    if keys is None or refs is None: continue
                    if not ((keys == ix["building:levels"]).any() or (keys == ix["height"]).any()): continue
                    if not ((keys == ix["building"]).any() or (keys == ix["building:part"]).any()): continue
                    lv = ht = st = -1.0; name = bval = ""; part = False
                    for k, vv in zip(keys.tolist(), vals.tolist()):
                        if k == ix["building:levels"]: lv = num(strings[vv])
                        elif k == ix["height"]: ht = num(strings[vv])
                        elif k == ix["start_date"]: st = year(strings[vv])
                        elif k == ix["name"]: name = strings[vv]
                        elif k == ix["building"]: bval = strings[vv]
                        elif k == ix["building:part"]: part = True; bval = bval or "part"
                    if lv < 0 and ht < 0: continue
                    ways.append((lv, ht, st, name, bval, part, np.cumsum(packed(wb[refs[0]:refs[1]], True))))
        if nblk % 2000 == 0:
            print(f"{nblk} blocks, {sum(len(a) for a in node_ids)} nodes in area, {len(ways)} tagged buildings, {time.time() - t0:.0f} s", flush=True)
    ids = np.concatenate(node_ids); la = np.concatenate(node_lat); lo = np.concatenate(node_lon)
    o = np.argsort(ids); ids, la, lo = ids[o], la[o], lo[o]
    X = (lo - G["clon"]) * G["mx"]; Y = (la - G["clat"]) * G["my"]
    rings, starts, L, H, S, P, names, bvals = [], [0], [], [], [], [], [], []
    for lv, ht, st, name, bval, part, refs in ways:
        if len(refs) < 4 or refs[0] != refs[-1]: continue          # closed outlines only
        p = np.clip(np.searchsorted(ids, refs), 0, len(ids) - 1)
        if not (ids[p] == refs).all(): continue                     # wholly inside the box
        xy = np.stack([X[p[:-1]], Y[p[:-1]]], 1).astype(np.float32)
        rings.append(xy); starts.append(starts[-1] + len(xy))
        L.append(lv); H.append(ht); S.append(st); P.append(part); names.append(name); bvals.append(bval)
    np.savez_compressed(out, ring_xy=np.concatenate(rings), ring_start=np.array(starts, np.int64),
                        levels=np.array(L, np.float32), height=np.array(H, np.float32), start=np.array(S, np.float32),
                        part=np.array(P, bool), meta=json.dumps({"names": names, "building": bvals,
                        "source": "OpenStreetMap (Geofabrik southern-zone extract 2026-12-17), ODbL"}))
    Lh = np.where(np.array(H) > 0, np.array(H), np.array(L) * 3.2)
    print("done", len(L), "outlines;", "levels known", int((np.array(L) > 0).sum()), "height known", int((np.array(H) > 0).sum()),
          "start_date", int((np.array(S) > 0).sum()), "| >=30 m", int((Lh >= 30).sum()), ">=60 m", int((Lh >= 60).sum()),
          ">=100 m", int((Lh >= 100).sum()), f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data", "osm_towers.npz"))
