"""Bengaluru master terrain: buildings and roads as glTF meshes for Unreal, sitting on the exported terrain.

Buildings: Microsoft footprints (data/blr_buildings.npz) extruded to estimated heights (MS has none for India):
  floors from footprint size, a little taller toward the centre, with a seeded spread; 3.2 m a floor.
Roads: OSM (data/blr_roads.json) as flat ribbons a little above the ground, width by class.
Both are baked for relief exaggeration EX (must match the terrain actors' Z scale) and the 800 m base.
Vertex colour RGB = surface colour (sRGB values), A = per-building random (night windows) / road class code.

Out: ue_export/city/B_<cx>_<cy>.glb (5 km cells), ue_export/city/R_<group>_<ix>_<iy>.glb (terrain tiles),
     ue_export/city/city.json.
Usage: python -I build_city_meshes.py [--only buildings|roads]
"""
import json, os, sys, time
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I leaves the script folder off the path
from glb_writer import write_glb

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "ue_export", "city"); os.makedirs(OUT, exist_ok=True)
EX, BASE, STEP = 1.8, 800.0, 40.0
CELL = 5000.0
FLOOR = 3.2
t0 = time.time()

vec = json.load(open(os.path.join(DATA, "blr_vectors.json")))
G = vec["grid"]; W, H, S0 = G["w"], G["h"], G["step"]
height = np.load(os.path.join(DATA, "blr_grid.npz"))["height"]
# the same 40 m surface the terrain tiles were built from (export_ue_tiles.py)
nx = int(W // STEP) + 1; ny = int(H // STEP) + 1
xs = -W / 2 + np.arange(nx) * STEP; ys = -H / 2 + np.arange(ny) * STEP
mx_, my_ = np.meshgrid((xs + W / 2) / S0, (ys + H / 2) / S0)
hz = cv2.remap(height, mx_.astype(np.float32), my_.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - BASE


def ground(x, y):
    """Terrain surface height (m, exaggerated, relative to the base) under map points x, y."""
    fx = ((np.asarray(x) + W / 2) / STEP).astype(np.float32); fy = ((np.asarray(y) + H / 2) / STEP).astype(np.float32)
    shp = fx.shape
    v = cv2.remap(hz, fx.reshape(-1, 1), fy.reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return v.reshape(shp) * EX


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def fix_winding(pos, tri, want):
    """Flip triangles whose geometric normal points away from the wanted normal (per triangle)."""
    a, b, c = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
    n = np.cross(b - a, c - a)
    bad = (n * want).sum(1) < 0
    tri[bad] = tri[bad][:, [0, 2, 1]]
    return tri


def to_gltf(x, y, z):
    return np.stack([x, z, -y], 1).astype(np.float32)


meta = {"ex": EX, "base": BASE, "cell": CELL, "buildings": [], "roads": []}
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None

# ---------------------------------------------------------------- buildings
if only in (None, "buildings"):
    B = np.load(os.path.join(DATA, "blr_buildings.npz"))
    rxy, rs, area, cx, cy = B["ring_xy"], B["ring_start"], B["area"], B["cx"], B["cy"]
    n = len(area)
    rng = np.random.default_rng(7)
    c0 = [p for p in vec["places"] if p["name"] == "Bengaluru"][0]; cxy = (c0["x"], c0["y"])
    dist = np.hypot(cx - cxy[0], cy - cxy[1])
    # floors (v2, checked against real aerials of Majestic / central Bengaluru, 2026-12-19): a sea of G+1..G+3
    # houses, some 5-8 storey blocks, towers rare (clusters, not everywhere); merged row-house blocks stay low
    fl = np.where(area < 60, 1 + rng.integers(0, 2, n),
         np.where(area < 200, 2 + rng.integers(0, 3, n),
         np.where(area < 800, 3 + rng.integers(0, 3, n), 3 + rng.integers(0, 4, n))))
    mid = (area > 300) & (rng.random(n) < 0.10)
    fl = np.where(mid, fl + rng.integers(2, 5, n), fl)
    tall = (area > 1500) & (rng.random(n) < 0.06)
    fl = np.where(tall, 8 + rng.integers(0, 13, n), fl)
    bh = fl * FLOOR + rng.uniform(-0.5, 0.7, n)
    # walls (sRGB): whites, creams, pale greys, a few soft pastels (Bengaluru's painted concrete)
    wpal = np.array([hexc("#E8E4DA"), hexc("#DDD7C9"), hexc("#EFECE4"), hexc("#D2CEC4"), hexc("#D9CBB4"),
                     hexc("#C4CACA"), hexc("#DCC2AE"), hexc("#BFC0B8")])
    wcol = wpal[rng.choice(len(wpal), n, p=[0.26, 0.20, 0.16, 0.14, 0.08, 0.06, 0.05, 0.05])] * rng.uniform(0.9, 1.04, (n, 1))
    # roofs: grey concrete most, white-washed, some old terracotta, a few dark sheet roofs
    rpal = np.array([hexc("#A6A6A0"), hexc("#B5B3AB"), hexc("#94968F"), hexc("#CBC8BF"), hexc("#987C69"), hexc("#6E7272")])
    rcol = rpal[rng.choice(len(rpal), n, p=[0.34, 0.22, 0.16, 0.12, 0.08, 0.08])] * rng.uniform(0.9, 1.06, (n, 1))
    wcol = np.clip(wcol, 0, 255); col = np.clip(rcol, 0, 255)
    seed = rng.integers(0, 256, n)

    ci = np.floor((cx + W / 2) / CELL).astype(int); cj = np.floor((cy + H / 2) / CELL).astype(int)
    keyc = ci * 1000 + cj
    order = np.argsort(keyc, kind="stable")
    uk, first = np.unique(keyc[order], return_index=True)
    first = list(first) + [len(order)]
    tot_tris = 0
    for u, a0, a1 in zip(uk, first[:-1], first[1:]):
        bi = order[a0:a1]
        cnt = (rs[bi + 1] - rs[bi]).astype(np.int64)
        P = int(cnt.sum())
        # gather ring points of this cell
        own = np.repeat(np.arange(len(bi)), cnt)                       # building (local) of each point
        loc_start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
        k_in = np.arange(P) - loc_start[own]                           # index inside its ring
        src = rs[bi][own] + k_in
        px, py = rxy[src, 0].astype(np.float64), rxy[src, 1].astype(np.float64)
        nxt = loc_start[own] + (k_in + 1) % cnt[own]
        g = ground(cx[bi], cy[bi])                                     # one base per building (flat roof)
        top = (g + bh[bi])[own]; bot = (g - 6.0)[own]
        # walls: 4 verts per edge
        x0, y0, x1, y1 = px, py, px[nxt], py[nxt]
        wx = np.stack([x0, x1, x0, x1], 1).ravel(); wy = np.stack([y0, y1, y0, y1], 1).ravel()
        wz = np.stack([top, top, bot, bot], 1).ravel()
        ex_, ey_ = x1 - x0, y1 - y0; ln = np.hypot(ex_, ey_) + 1e-9
        onx, ony = ey_ / ln, -ex_ / ln                                 # outward for a CCW ring
        wn = np.repeat(np.stack([onx, np.zeros(P), -ony], 1), 4, 0)
        base = np.arange(P) * 4
        wt = np.stack([np.stack([base, base + 2, base + 1], 1), np.stack([base + 1, base + 2, base + 3], 1)], 1).reshape(-1, 3)
        # roofs: fan from the first point of each ring, separate verts with an up normal
        rx_, ry_, rz_ = px, py, top
        rn = np.tile(np.array([[0.0, 1.0, 0.0]]), (P, 1))
        notlast = (k_in >= 1) & (k_in <= cnt[own] - 2)
        j = np.flatnonzero(notlast)
        rt = np.stack([loc_start[own][j], j, j + 1], 1) + 4 * P
        pos = np.concatenate([to_gltf(wx, wy, wz), to_gltf(rx_, ry_, rz_)])
        nrm = np.concatenate([wn, rn]).astype(np.float32)
        tri = np.concatenate([wt, rt]).astype(np.int64)
        want = np.concatenate([wn[wt[:, 0]], rn[rt[:, 1] - 4 * P]])
        tri = fix_winding(pos, tri, want)
        c_b = np.concatenate([col[bi], seed[bi][:, None]], 1)
        w_b = np.concatenate([wcol[bi], seed[bi][:, None]], 1)
        vcol = np.concatenate([np.repeat(w_b[own], 4, 0), c_b[own]]).astype(np.uint8)
        name = f"B_{u // 1000:02d}_{u % 1000:02d}"
        write_glb(os.path.join(OUT, name + ".glb"), pos, tri, nrm=nrm, col=vcol, material="M_" + name)
        tot_tris += len(tri)
        meta["buildings"].append({"name": name, "count": int(len(bi)), "tris": int(len(tri))})
    print("buildings", n, "cells", len(uk), "tris", tot_tris, f"{time.time() - t0:.0f} s", flush=True)

# ---------------------------------------------------------------- roads
if only in (None, "roads") and os.path.exists(os.path.join(DATA, "blr_roads.json")):
    R = json.load(open(os.path.join(DATA, "blr_roads.json")))["roads"]
    # width (m), lift above ground (m, before exaggeration so junctions layer in class order), colour, group
    CLS = {"major": (26, 2.2, "#3A4042", "main", 1), "primary": (18, 2.0, "#3D4345", "main", 2),
           "secondary": (13, 1.8, "#41474A", "main", 3), "tertiary": (9, 1.6, "#464C4E", "local", 4),
           "minor": (6, 1.4, "#4C5153", "local", 5), "service": (4, 1.2, "#4E5355", "local", 6),
           "rail": (5, 1.9, "#5A534B", "rail", 7)}
    TX, TY = 4, 5
    tx_e = np.linspace(-W / 2, W / 2, TX + 1); ty_e = np.linspace(-H / 2, H / 2, TY + 1)
    acc = {}
    for cls, lines in R.items():
        if cls not in CLS:
            continue
        w, lift, c, grp, code = CLS[cls]
        X0, Y0, X1, Y1 = [], [], [], []
        for L in lines:
            a = np.array(L, np.float64).reshape(-1, 2)
            # densify to <= 30 m so the ribbon follows the ground
            seg = np.hypot(*np.diff(a, axis=0).T)
            k = np.maximum(1, np.ceil(seg / 30.0)).astype(int)
            pts = [a[:1]]
            for i in range(len(seg)):
                t = (np.arange(1, k[i] + 1) / k[i])[:, None]
                pts.append(a[i] + (a[i + 1] - a[i]) * t)
            a = np.concatenate(pts)
            X0.append(a[:-1, 0]); Y0.append(a[:-1, 1]); X1.append(a[1:, 0]); Y1.append(a[1:, 1])
        X0, Y0, X1, Y1 = map(np.concatenate, (X0, Y0, X1, Y1))
        dx, dy = X1 - X0, Y1 - Y0; ln = np.hypot(dx, dy) + 1e-9
        # extend each quad a little along the road so consecutive quads overlap at bends
        ext = 0.35 * w
        ux, uy = dx / ln, dy / ln
        X0e, Y0e, X1e, Y1e = X0 - ux * ext, Y0 - uy * ext, X1 + ux * ext, Y1 + uy * ext
        nxp, nyp = -uy * w / 2, ux * w / 2
        qx = np.stack([X0e + nxp, X0e - nxp, X1e + nxp, X1e - nxp], 1)
        qy = np.stack([Y0e + nyp, Y0e - nyp, Y1e + nyp, Y1e - nyp], 1)
        qz = ground(qx, qy) + lift * EX
        mxs, mys = (X0 + X1) / 2, (Y0 + Y1) / 2
        ix = np.clip(np.searchsorted(tx_e, mxs) - 1, 0, TX - 1); iy = np.clip(np.searchsorted(ty_e, mys) - 1, 0, TY - 1)
        for t in np.unique(ix * 10 + iy):
            m = (ix * 10 + iy) == t
            acc.setdefault((grp, t // 10, t % 10), []).append((qx[m], qy[m], qz[m], np.array([*hexc(c), code * 30], np.float32)))
    for (grp, ix, iy), parts in acc.items():
        qx = np.concatenate([p[0] for p in parts]); qy = np.concatenate([p[1] for p in parts]); qz = np.concatenate([p[2] for p in parts])
        cc = np.concatenate([np.repeat(p[3][None], len(p[0]) * 4, 0) for p in parts]).astype(np.uint8)
        Q = len(qx)
        pos = to_gltf(qx.ravel(), qy.ravel(), qz.ravel())
        b4 = np.arange(Q) * 4
        tri = np.stack([np.stack([b4, b4 + 2, b4 + 1], 1), np.stack([b4 + 1, b4 + 2, b4 + 3], 1)], 1).reshape(-1, 3)
        tri = fix_winding(pos, tri, np.array([[0.0, 1.0, 0.0]]))
        nrm = np.tile(np.array([[0.0, 1.0, 0.0]], np.float32), (len(pos), 1))
        name = f"R_{grp}_{ix}_{iy}"
        write_glb(os.path.join(OUT, name + ".glb"), pos, tri, nrm=nrm, col=cc, material="M_" + name)
        meta["roads"].append({"name": name, "quads": int(Q)})
    print("roads", {k: len(v) for k, v in R.items()}, "meshes", len(acc), f"{time.time() - t0:.0f} s", flush=True)

old = json.load(open(os.path.join(OUT, "city.json"))) if os.path.exists(os.path.join(OUT, "city.json")) else {}
for k in ("buildings", "roads"):
    if not meta[k] and k in old:
        meta[k] = old[k]
json.dump(meta, open(os.path.join(OUT, "city.json"), "w"), indent=1)
