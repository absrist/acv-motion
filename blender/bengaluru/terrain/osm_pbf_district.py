"""The outline of a district (boundary=administrative) out of a Geofabrik .osm.pbf, with no extra packages. Mac, 2 Jan 2027.
Reads the file from its end (relations, then ways), then only the node blocks it needs, so it takes seconds and little memory.

  python -I osm_pbf_district.py <file.osm.pbf> <out.json> "<name to look for>" [admin level, default 5]
Out: {"name", "relation", "rings": [[[lat, lon], ...], ...]}   Licence: ODbL, credit "(c) OpenStreetMap contributors" in the description.
"""
import json, os, struct, sys, time, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm_pbf_roads import fields, packed
pbf, out, want = sys.argv[1:4]; LEVEL = sys.argv[4] if len(sys.argv) > 4 else "5"; t0 = time.time(); f = open(pbf, "rb"); size = os.path.getsize(pbf); BL = []; pos = 0
while pos < size:
    f.seek(pos); hl = struct.unpack(">I", f.read(4))[0]; h = f.read(hl); ty, ds = None, 0
    for n, w, v in fields(h):
        if n == 1: ty = h[v[0]:v[1]].decode()
        elif n == 3: ds = v
    if ty == "OSMData": BL.append((pos + 4 + hl, ds))
    pos += 4 + hl + ds
print("blocks", len(BL), round(time.time() - t0, 1), "s", flush=True)
def load(i):
    f.seek(BL[i][0]); b = f.read(BL[i][1]); raw = None
    for n, w, v in fields(b):
        if n == 1: raw = b[v[0]:v[1]]
        elif n == 3: raw = zlib.decompress(b[v[0]:v[1]])
    st, gr, gran, la, lo = [], [], 100, 0, 0
    for n, w, v in fields(raw):
        if n == 1: st = [raw[v[0]:v[1]][q[0]:q[1]] for k, _, q in fields(raw[v[0]:v[1]]) if k == 1]
        elif n == 2: gr.append(raw[v[0]:v[1]])
        elif n == 17: gran = v
        elif n == 19: la = v
        elif n == 20: lo = v
    return st, gr, gran, la, lo
def kinds(gr): return {n for g in gr for n, _, _ in fields(g)}
found, ways, cand = None, [], []; i = len(BL) - 1
while i >= 0:
    st, gr, *_ = load(i); k = kinds(gr)
    if 4 not in k: break
    for g in gr:
        for n, w, v in fields(g):
            if n != 4: continue
            r = g[v[0]:v[1]]; rid, K, V, mem, ty = 0, [], [], [], []
            for a, _, q in fields(r):
                if a == 1: rid = q
                elif a == 2: K = packed(r[q[0]:q[1]])
                elif a == 3: V = packed(r[q[0]:q[1]])
                elif a == 9: mem = np.cumsum(packed(r[q[0]:q[1]], True))
                elif a == 10: ty = packed(r[q[0]:q[1]])
            tg = {st[a].decode("utf8", "replace"): st[b].decode("utf8", "replace") for a, b in zip(K, V)}
            if tg.get("boundary") == "administrative" and tg.get("admin_level") == LEVEL:
                nm = tg.get("name:en") or tg.get("name", ""); cand.append(nm)
                if want.lower() in (nm + "|" + tg.get("name", "")).lower(): found = (rid, nm, [int(m) for m, t in zip(mem, ty) if t == 1])
    i -= 1
print("level", LEVEL, "areas:", sorted(cand), flush=True); assert found, "not found"; print("found", found[0], found[1], "ways", len(found[2]), round(time.time() - t0, 1), "s", flush=True)
need = set(found[2]); W = {}
while i >= 0 and need - set(W):
    st, gr, *_ = load(i)
    if 3 not in kinds(gr): break
    for g in gr:
        for n, w, v in fields(g):
            if n != 3: continue
            r = g[v[0]:v[1]]; wid = None
            for a, _, q in fields(r):
                if a == 1:
                    wid = q
                    if wid not in need: break
                elif a == 8: W[wid] = np.cumsum(packed(r[q[0]:q[1]], True))
    i -= 1
print("ways read", len(W), "of", len(need), round(time.time() - t0, 1), "s", flush=True)
nid = np.unique(np.concatenate(list(W.values()))); NL = {}
def dense(g):
    for n, w, v in fields(g):
        if n == 2:
            d = g[v[0]:v[1]]; q = {a: d[x[0]:x[1]] for a, ww, x in fields(d) if ww == 2 and a in (1, 8, 9)}; return np.cumsum(packed(q[1], True)), q
    return None, None
lo_, hi_ = 0, i      # node blocks are sorted by id: find the ones we need by halving
def first(j):
    for g in load(j)[1]:
        a, _ = dense(g)
        if a is not None: return int(a[0])
    return 1 << 62
memo = {}; F = lambda j: memo.setdefault(j, first(j)); blocks = set()
for x in nid:
    a, b = 0, i
    while a < b:
        m = (a + b + 1) // 2
        if F(m) <= x: a = m
        else: b = m - 1
    blocks.add(a)
for j in sorted(blocks):
    st, gr, gran, la, lo = load(j)
    for g in gr:
        ids, q = dense(g)
        if ids is None: continue
        ok = np.isin(ids, nid)
        if ok.any():
            A, O = np.cumsum(packed(q[8], True)), np.cumsum(packed(q[9], True))
            for k in np.flatnonzero(ok): NL[int(ids[k])] = ((la + gran * int(A[k])) * 1e-9, (lo + gran * int(O[k])) * 1e-9)
print("points", len(NL), "of", len(nid), round(time.time() - t0, 1), "s", flush=True)
seg = [list(map(int, w)) for w in W.values()]; rings = []
while seg:
    r = seg.pop(0); go = True
    while r[0] != r[-1] and go:
        go = False
        for k, s in enumerate(seg):
            if s[0] == r[-1]: r += s[1:]; seg.pop(k); go = True; break
            if s[-1] == r[-1]: r += s[::-1][1:]; seg.pop(k); go = True; break
    rings.append([[round(c, 6) for c in NL[n]] for n in r if n in NL]); print("ring", len(rings[-1]), "closed" if r[0] == r[-1] else "OPEN")
json.dump({"name": found[1], "relation": found[0], "rings": rings}, open(out, "w")); print("saved", out, flush=True)
