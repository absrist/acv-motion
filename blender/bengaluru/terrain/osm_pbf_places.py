"""Places of daily life in Bengaluru district out of a Geofabrik .osm.pbf, with no extra packages: fuel pumps, bus stops, metro stations, milk booths, water tanks.
For shot 6.5 (prices changed). Mac, 2 Jan 2027.   python -I osm_pbf_places.py <file.osm.pbf> <out.json>
Out: {"fuel": [[lat, lon, name], ...], "bus": ..., "metro": ..., "milk": ..., "water": ...}. Points and the middle of small outlines. Licence: ODbL."""
import json, os, struct, sys, time, zlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from osm_pbf_roads import fields, packed
pbf, out = sys.argv[1:3]; t0 = time.time(); f = open(pbf, "rb"); size = os.path.getsize(pbf); R = np.array(json.load(open(H + "/data/blr_urban_district.json"))["rings"][0]); BB = (R[:, 0].min(), R[:, 0].max(), R[:, 1].min(), R[:, 1].max())
def kind(t):
    n = (t.get("name", "") + " " + t.get("name:en", "") + " " + t.get("brand", "") + " " + t.get("operator", "")).lower()
    if t.get("amenity") == "fuel": return "fuel"
    if t.get("highway") == "bus_stop" or t.get("amenity") == "bus_station": return "bus"
    if (t.get("railway") in ("station", "stop") and (t.get("station") == "subway" or t.get("subway") == "yes")) and t.get("railway") == "station": return "metro"
    if t.get("shop") == "dairy" or ("nandini" in n and (t.get("shop") or t.get("amenity"))): return "milk"
    if t.get("man_made") in ("water_tower", "reservoir_covered", "storage_tank", "water_works", "pumping_station") and t.get("content", "water") == "water" and "fuel" not in n: return "water"
KEYS = (b"fuel", b"bus_stop", b"bus_station", b"subway", b"dairy", b"andini", b"water_tower", b"reservoir_covered", b"storage_tank", b"water_works", b"pumping_station"); P = {k: [] for k in ("fuel", "bus", "metro", "milk", "water")}; WAY = []; NB = []
pos = 0; nb = 0
while pos < size:
    f.seek(pos); hl = struct.unpack(">I", f.read(4))[0]; h = f.read(hl); ty, ds = None, 0
    for n, w, v in fields(h):
        if n == 1: ty = h[v[0]:v[1]].decode()
        elif n == 3: ds = v
    st = pos + 4 + hl; pos = st + ds
    if ty != "OSMData": continue
    b = f.read(ds); raw = None; nb += 1
    for n, w, v in fields(b):
        if n == 1: raw = b[v[0]:v[1]]
        elif n == 3: raw = zlib.decompress(b[v[0]:v[1]])
    S, gr, gran, la, lo = None, [], 100, 0, 0
    for n, w, v in fields(raw):
        if n == 1: S = raw[v[0]:v[1]]
        elif n == 2: gr.append(raw[v[0]:v[1]])
        elif n == 17: gran = v
        elif n == 19: la = v
        elif n == 20: lo = v
    hit = any(k in S for k in KEYS); strs = None
    for g in gr:
        for n, w, v in fields(g):
            if n == 2:
                d = g[v[0]:v[1]]; q = {a: d[x[0]:x[1]] for a, ww, x in fields(d) if ww == 2}; ids = None
                if nb % 1 == 0: ids = np.cumsum(packed(q[1], True)); NB.append((int(ids[0]), st, ds))
                if not hit or 10 not in q: continue
                A, O = (la + gran * np.cumsum(packed(q[8], True))) * 1e-9, (lo + gran * np.cumsum(packed(q[9], True))) * 1e-9; inb = (A > BB[0]) & (A < BB[1]) & (O > BB[2]) & (O < BB[3])
                if not inb.any(): continue
                kv = packed(q[10]); z = []; i = 0; strs = strs or [S[x[0]:x[1]] for a, _, x in fields(S) if a == 1]; ends = []
                j = 0; kvl = kv.tolist(); m = len(kvl)
                for c in range(len(A)):
                    t = {}
                    while j < m and kvl[j]: 
                        if inb[c]: t[strs[kvl[j]].decode("utf8", "replace")] = strs[kvl[j + 1]].decode("utf8", "replace")
                        j += 2
                    j += 1
                    if t and (k := kind(t)): P[k].append([round(float(A[c]), 6), round(float(O[c]), 6), t.get("name:en") or t.get("name", "")])
            elif n == 3 and hit:
                r = g[v[0]:v[1]]; K = V = refs = None
                for a, _, q in fields(r):
                    if a == 2: K = packed(r[q[0]:q[1]])
                    elif a == 3: V = packed(r[q[0]:q[1]])
                    elif a == 8: refs = r[q[0]:q[1]]
                if K is None or refs is None: continue
                strs = strs or [S[x[0]:x[1]] for a, _, x in fields(S) if a == 1]; t = {strs[a].decode("utf8", "replace"): strs[b].decode("utf8", "replace") for a, b in zip(K, V)}
                if (k := kind(t)): WAY.append((k, int(np.cumsum(packed(refs, True))[0]), t.get("name:en") or t.get("name", "")))
print("blocks", nb, {k: len(v) for k, v in P.items()}, "outlines", len(WAY), round(time.time() - t0), "s", flush=True)
NB.sort(); first = np.array([x[0] for x in NB]); want = {}
for w in WAY: want.setdefault(int(np.searchsorted(first, w[1], "right") - 1), []).append(w)
for bi, ws in want.items():                                     # outlines: the place of their first corner is exact enough
    _, st, ds = NB[bi]; f.seek(st); b = f.read(ds); raw = None
    for n, w, v in fields(b):
        if n == 1: raw = b[v[0]:v[1]]
        elif n == 3: raw = zlib.decompress(b[v[0]:v[1]])
    gr, gran, la, lo = [], 100, 0, 0
    for n, w, v in fields(raw):
        if n == 2: gr.append(raw[v[0]:v[1]])
        elif n == 17: gran = v
        elif n == 19: la = v
        elif n == 20: lo = v
    for g in gr:
        for n, w, v in fields(g):
            if n != 2: continue
            d = g[v[0]:v[1]]; q = {a: d[x[0]:x[1]] for a, ww, x in fields(d) if ww == 2 and a in (1, 8, 9)}; ids = np.cumsum(packed(q[1], True)); A, O = np.cumsum(packed(q[8], True)), np.cumsum(packed(q[9], True))
            for k, r, nm in ws:
                i = np.searchsorted(ids, r)
                if i < len(ids) and ids[i] == r:
                    a_, o_ = (la + gran * int(A[i])) * 1e-9, (lo + gran * int(O[i])) * 1e-9
                    if BB[0] < a_ < BB[1] and BB[2] < o_ < BB[3]: P[k].append([round(a_, 6), round(o_, 6), nm])
def inside(y, x): a, b = R, np.roll(R, -1, 0); dy = np.where(b[:, 0] == a[:, 0], 1e-12, b[:, 0] - a[:, 0]); return np.count_nonzero(((a[:, 0] > y) != (b[:, 0] > y)) & (x < a[:, 1] + (b[:, 1] - a[:, 1]) * (y - a[:, 0]) / dy)) % 2 == 1
for k in P:                                                     # inside the district only; the same place twice within 60 m counts once
    keep = []; grid = set(); r_ = {"bus": 25, "metro": 250}.get(k, 60) / 111000
    for p in P[k]:
        if not inside(p[0], p[1]): continue
        c = (round(p[0] / r_), round(p[1] / r_))
        if any((c[0] + i, c[1] + j) in grid for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
        grid.add(c); keep.append(p)
    P[k] = keep
json.dump(P, open(out, "w"), ensure_ascii=False); print("inside the district:", {k: len(v) for k, v in P.items()}, round(time.time() - t0), "s", flush=True)
