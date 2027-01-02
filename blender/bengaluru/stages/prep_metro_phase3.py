"""Namma Metro phase 3 (approved Aug 2024, not built yet) as lines along the real roads it follows, for shot 6.4. Mac, 2 Jan 2027.
Corridor 1: JP Nagar 4th Phase to Kempapura along the western Outer Ring Road (official 32.15 km); corridor 2: Hosahalli to Kadabagere along Magadi Road (12.5 km).
The shortest way over OpenStreetMap's larger roads between published stops; the track itself may run a little beside it.   python3 prep_metro_phase3.py"""
import json, os, heapq, math
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(H + "/../terrain/data/blr_roads_wide.json"))["roads"]; G = json.load(open(H + "/../terrain/data/blr_vectors.json"))["grid"]
xy = lambda la, lo: ((lo - G["clon"]) * G["mx"], (la - G["clat"]) * G["my"]); ll = lambda p: [round(G["clat"] + p[1] / G["my"], 6), round(G["clon"] + p[0] / G["mx"], 6)]
adj = {}
for k, f in (("major", 1.0), ("primary", 1.03), ("secondary", 1.15)):
    for w in R[k]:
        P = [(round(w[i], 1), round(w[i + 1], 1)) for i in range(0, len(w), 2)]
        for a, b in zip(P[:-1], P[1:]): d = math.dist(a, b) * f; adj.setdefault(a, []).append((b, d)); adj.setdefault(b, []).append((a, d))
near = lambda q: min(adj, key=lambda p: math.dist(p, q))
def way(a, b):
    D, prev, Q = {a: 0}, {}, [(0, a)]
    while Q:
        d, u = heapq.heappop(Q)
        if u == b: break
        if d > D[u]: continue
        for v, w in adj[u]:
            if d + w < D.get(v, 1e18): D[v] = d + w; prev[v] = u; heapq.heappush(Q, (d + w, v))
    assert b in D, "no way"; r = [b]
    while r[-1] != a: r.append(prev[r[-1]])
    return r[::-1]
C = {"corridor 1": [(12.9062, 77.6010), (12.9068, 77.5735), (12.9262, 77.5490), (12.9420, 77.5290), (12.9760, 77.5130), (13.0100, 77.5240), (13.0285, 77.5405), (13.0440, 77.5560), (13.0358, 77.5900), (13.0480, 77.6010)],
     "corridor 2": [(12.9745, 77.5455), (12.98915, 77.44946)]}
out = []
for n, W in C.items():
    N = [near(xy(*p)) for p in W]; r = [N[0]]
    for a, b in zip(N[:-1], N[1:]): r += way(a, b)[1:]
    L = sum(math.dist(a, b) for a, b in zip(r[:-1], r[1:])); print("P3", n, round(L / 1000, 2), "km, points", len(r), "stops off the road by", [round(math.dist(xy(*p), q)) for p, q in zip(W, N)], "ends", ll(r[0]), ll(r[-1])); out.append([ll(p) for p in r])
json.dump({"lines": out, "_note": "Namma Metro phase 3, traced along OSM roads between its published stops; not built yet"}, open(H + "/lpcity/data/metro_phase3.json", "w"))
