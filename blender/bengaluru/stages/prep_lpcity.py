"""Prep for build_lpcity.py (ComfyUI venv: numpy + OpenCV). One npz per view in stages/lpcity/.

  python -I prep_lpcity.py [view ...]        (all views in lpcity_views.json when none given)

Real data only (master box 12.2-13.2 N, 77.1-77.85 E): heights (AWS Terrain, blr_grid.npz, 30 m), land cover
(ESA WorldCover 2021, 10 m, CC BY 4.0), building footprints (Microsoft, ODbL; heights estimated by the master city
rule), roads, lakes and drains (OpenStreetMap, ODbL). Local metres: x east, y north of the view's 'at' point.
"""
import json, os, sys, time
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); TER = os.path.join(HERE, "..", "terrain", "data")
OUT = os.path.join(HERE, "lpcity"); os.makedirs(OUT, exist_ok=True)
VIEWS = json.load(open(os.path.join(HERE, "lpcity_views.json")))
names = [a for a in sys.argv[1:]] or [k for k in VIEWS if not k.startswith("_")]
LABELS = {"Lalbagh": (12.9507, 77.5848), "Cubbon Park": (12.9763, 77.5929), "Bellandur Lake": (12.9355, 77.6640),
          "Silk Board": (12.9172, 77.6229), "Ulsoor Lake": (12.9826, 77.6197), "Vidhana Soudha": (12.9794, 77.5909),
          "Hebbal Lake": (13.0450, 77.5850), "Bengaluru": (12.9757, 77.5720),
          "Yelahanka": (13.1007, 77.5963), "Whitefield": (12.9698, 77.7500), "Kengeri": (12.9081, 77.4826),
          "Marathahalli": (12.9560, 77.7010), "Varthur Lake": (12.9415, 77.7385), "Madiwala Lake": (12.9083, 77.6177),
          "Sankey Tank": (13.0094, 77.5743), "Electronic City": (12.8452, 77.6602), "Majestic": (12.9774, 77.5723)}

T0 = time.time()
G = json.load(open(os.path.join(TER, "blr_vectors.json")))["grid"]
grid = np.load(os.path.join(TER, "blr_grid.npz")); HM = grid["height"].astype(np.float32)        # row 0 = south
LC = np.load(os.path.join(TER, "landcover", "blr_wc2021_class.npy"), mmap_mode="r")              # row 0 = 13.20 N
B = np.load(os.path.join(TER, "blr_buildings.npz"))
rxy, rs, area, bcx, bcy = B["ring_xy"], B["ring_start"], B["area"], B["cx"], B["cy"]
nB = len(area)
# master city height rule (prep_stage_buildings.py), same seed, so heights match everywhere
rng0 = np.random.default_rng(7)
fl = np.where(area < 60, 1 + rng0.integers(0, 2, nB), np.where(area < 200, 2 + rng0.integers(0, 3, nB),
     np.where(area < 800, 3 + rng0.integers(0, 3, nB), 3 + rng0.integers(0, 4, nB))))
mid = (area > 300) & (rng0.random(nB) < 0.10); fl = np.where(mid, fl + rng0.integers(2, 5, nB), fl)
tall = (area > 1500) & (rng0.random(nB) < 0.06); fl = np.where(tall, 8 + rng0.integers(0, 13, nB), fl)
BH = fl * 3.2 + rng0.uniform(-0.5, 0.7, nB)
ROADS = json.load(open(os.path.join(TER, "blr_roads.json")))["roads"]
VEC = json.load(open(os.path.join(TER, "blr_vectors.json")))
WW = json.load(open(os.path.join(TER, "blr_waterworks.json")))
GSW_P = os.path.join(TER, "gsw", "blr_transitions.npy")
GSW = np.load(GSW_P) if os.path.exists(GSW_P) else None
GH_P = os.path.join(TER, "ghsl", "blr_ghsl.npz")
if os.path.exists(GH_P):
    _g = np.load(GH_P); GBYR, GLAT, GLON = _g["byr"], _g["lats"], _g["lons"]
else:
    GBYR = None
L73_P = os.path.join(TER, "lakes1973.npz")     # satellite water 22 Jan 1973 (Landsat 1 MSS) vs 8 Feb 2007 (Landsat 5 TM): terrain/lakes_1973_2007.py
L73 = np.load(L73_P) if os.path.exists(L73_P) else None
print("loaded", round(time.time() - T0), "s", "GHSL" if GBYR is not None else "no GHSL", flush=True)


def byr_at(x, y):
    """year a spot was first built (GHSL R2023A, see terrain/prep_ghsl.py); 1960 where no GHSL data."""
    if GBYR is None: return np.full(np.shape(x), 1960.0, np.float32)
    lat, lon = m2ll(x, y); res = GLAT[0] - GLAT[1]
    r = np.clip(((GLAT[0] - lat) / res).astype(int), 0, len(GLAT) - 1); c = np.clip(((lon - GLON[0]) / res).astype(int), 0, len(GLON) - 1)
    return GBYR[r, c].astype(np.float32)


def ll2m(lat, lon): return (np.asarray(lon) - G["clon"]) * G["mx"], (np.asarray(lat) - G["clat"]) * G["my"]


def m2ll(x, y): return np.asarray(y) / G["my"] + G["clat"], np.asarray(x) / G["mx"] + G["clon"]


def pip(px, py, ring):
    """points inside a polygon (ray casting), vectorised"""
    x1, y1 = ring[:, 0], ring[:, 1]; x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    dy = np.where(y2 - y1 == 0, 1e-9, y2 - y1)
    c = (y1[None] > py[:, None]) != (y2[None] > py[:, None])
    xi = (x2 - x1)[None] * (py[:, None] - y1[None]) / dy[None] + x1[None]
    return ((c & (px[:, None] < xi)).sum(1) % 2) == 1


# ---- real high-rises (user, 2026-12-19 22:00: "Show some high risers as well"): OpenStreetMap buildings with a floor count
# or height (terrain/osm_pbf_towers.py, ODbL). A footprint whose centre sits inside a tall OSM outline takes its height; tall
# outlines with no footprint are added. Years: OSM start_date where tagged; the Public Utility Building 1973 (the city's first
# high-rise, MG Road); the rest estimated: 20+ floors from 2008 (HAL airport stopped civil flights in May 2008 and height
# limits eased), 12-19 floors from 2002, lower ones from 1988; never before GHSL says the land was built.
BTW = np.zeros(nB, bool); BTY = np.zeros(nB, np.float32)
TW_P = os.path.join(TER, "osm_towers.npz")
if os.path.exists(TW_P) and os.environ.get("BLR_TOWERS", "1") == "1":
    _t = np.load(TW_P); trx = _t["ring_xy"].astype(np.float64); trs = _t["ring_start"]
    lv_, ht_ = _t["levels"], _t["height"]
    pf_ = np.where((lv_ > 0) & (ht_ > 0), ht_ / np.maximum(lv_, 1), 3.2)          # a height tag that fits its floor count wins
    tH = np.where((ht_ > 0) & ((lv_ <= 0) | ((pf_ >= 2.6) & (pf_ <= 4.2))), ht_, lv_ * 3.2 + 1.5).astype(np.float32)
    tlv = np.where(lv_ > 0, lv_, tH / 3.2)
    _tm = json.loads(str(_t["meta"])); tnm = _tm["names"]; tcons = np.array(_tm["building"]) == "construction"
    tcnt = (trs[1:] - trs[:-1]).astype(np.int64)
    tcx = np.add.reduceat(trx[:, 0], trs[:-1]) / tcnt; tcy = np.add.reduceat(trx[:, 1], trs[:-1]) / tcnt
    tok = (tH >= float(os.environ.get("BLR_TOWER_MIN", "22"))) & (tH <= 190) & (tlv <= 60) & (tcnt >= 3)
    rT = np.random.default_rng(11); uT = rT.random(len(tH))
    est = np.where(tlv >= 20, 2008 + 17 * uT ** 0.85, np.where(tlv >= 12, 2002 + 22 * uT, 1988 + 34 * uT))
    tst = _t["start"]; tyr = np.where((tst >= 1960) & (tst <= 2026), tst, est).astype(np.float32)
    # still being built in 2026 (OSM building=construction): part-built, rising in the last years
    tyr = np.where(tcons, 2023.0 + 2.5 * rT.random(len(tH)), tyr).astype(np.float32)
    tH = np.where(tcons, tH * (0.35 + 0.25 * rT.random(len(tH))), tH).astype(np.float32)
    # known landmarks: the Public Utility Building, MG Road, 25 floors, 1973 (OSM keeps its tower as an unnamed part)
    for la_, lo_, y_ in ((12.9743, 77.6099, 1971.2),):     # fully up by 1973
        kx, ky = ll2m(la_, lo_); tyr[(np.hypot(tcx - kx, tcy - ky) < 80) & (tH >= 60)] = y_
    tyr = np.maximum(tyr, byr_at(tcx, tcy) + 1.0)
    o_ = np.argsort(bcx); sx_ = bcx[o_]; hit = np.zeros(len(tH), bool); BHn = BH.astype(np.float32).copy()
    for k in np.flatnonzero(tok):
        ring = trx[trs[k]:trs[k + 1]]
        a0, a1 = np.searchsorted(sx_, [ring[:, 0].min(), ring[:, 0].max()])
        if a1 <= a0: continue
        cand = o_[a0:a1]; cy_ = bcy[cand]; cand = cand[(cy_ >= ring[:, 1].min()) & (cy_ <= ring[:, 1].max())]
        if not len(cand): continue
        cand = cand[pip(bcx[cand], bcy[cand], ring)]
        if not len(cand): continue
        hit[k] = True
        BHn[cand] = np.where(BTW[cand], np.maximum(BHn[cand], tH[k]), tH[k])
        BTY[cand] = np.where(BTW[cand], np.minimum(BTY[cand], tyr[k]), tyr[k]); BTW[cand] = True
    BH = BHn
    # tall outlines with no footprint: add them (taller first; skip one nested in or holding an added one: building:part)
    add, cells = [], {}
    for k in sorted(np.flatnonzero(tok & ~hit), key=lambda k_: -tH[k_]):
        ring = trx[trs[k]:trs[k + 1]]
        if len(ring) > 64:
            ring = cv2.approxPolyDP(ring.astype(np.float32).reshape(-1, 1, 2), 1.0, True)[:, 0, :].astype(np.float64)
            if len(ring) > 64 or len(ring) < 3: continue
        key = (int(tcx[k] // 200), int(tcy[k] // 200)); near = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in cells.get((key[0] + dx, key[1] + dy), [])]
        if any(pip(np.array([tcx[k]]), np.array([tcy[k]]), add[j][0])[0] or pip(np.array([add[j][1]]), np.array([add[j][2]]), ring)[0] for j in near):
            continue
        cells.setdefault(key, []).append(len(add)); add.append((ring, tcx[k], tcy[k], k))
    if add:
        nr = np.array([len(a[0]) for a in add], np.int64)
        ar = np.array([0.5 * abs(np.dot(a[0][:, 0], np.roll(a[0][:, 1], -1)) - np.dot(a[0][:, 1], np.roll(a[0][:, 0], -1))) for a in add])
        ks = np.array([a[3] for a in add])
        rxy = np.concatenate([rxy, np.concatenate([a[0] for a in add]).astype(rxy.dtype)])
        rs = np.concatenate([rs, rs[-1] + np.cumsum(nr)]).astype(rs.dtype)
        area = np.concatenate([area, ar.astype(area.dtype)]); bcx = np.concatenate([bcx, tcx[ks].astype(bcx.dtype)])
        bcy = np.concatenate([bcy, tcy[ks].astype(bcy.dtype)]); BH = np.concatenate([BH, tH[ks]])
        BTW = np.concatenate([BTW, np.ones(len(add), bool)]); BTY = np.concatenate([BTY, tyr[ks]]); nB = len(area)
    print("towers: OSM tall outlines", int(tok.sum()), "matched to footprints", int(hit.sum()), "added", len(add),
          "| footprints now tower", int(BTW.sum()), ">=60 m", int((BTW & (BH >= 60)).sum()), ">=100 m", int((BTW & (BH >= 100)).sum()), flush=True)


def hgt_master(x, y):
    lat, lon = m2ll(x, y)
    c = (lon - G["lon0"]) / (G["lon1"] - G["lon0"]) * (G["nx"] - 1); r = (lat - G["lat0"]) / (G["lat1"] - G["lat0"]) * (G["ny"] - 1)
    return cv2.remap(HM, np.asarray(c, np.float32), np.asarray(r, np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def lc_fracs(x0, y0, x1, y1, cell):
    """WorldCover class fractions on a regular grid of 'cell' metres over [x0,x1]x[y0,y1] (row 0 = south)."""
    la0, lo0 = m2ll(x0, y0); la1, lo1 = m2ll(x1, y1)
    R0, R1 = int((13.2 - la1) * 12000), int((13.2 - la0) * 12000); C0, C1 = int((lo0 - 77.1) * 12000), int((lo1 - 77.1) * 12000)
    R0, C0 = max(R0, 0), max(C0, 0); sub = np.asarray(LC[R0:R1, C0:C1])[::-1]                    # flip: row 0 = south
    nx, ny = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
    out = {}
    for k in (10, 20, 30, 40, 50, 60, 80):
        out[k] = cv2.resize((sub == k).astype(np.float32), (nx, ny), interpolation=cv2.INTER_AREA)
    return out


def clip_lines(lines, x0, y0, x1, y1, key=None):
    res = []
    for l in lines:
        a = np.asarray(l[key] if key else l, np.float64).reshape(-1, 2)
        if len(a) < 2: continue
        if a[:, 0].max() < x0 or a[:, 0].min() > x1 or a[:, 1].max() < y0 or a[:, 1].min() > y1: continue
        res.append(a)
    return res


for name in names:
    V = VIEWS[name]; t1 = time.time(); rng = np.random.default_rng(abs(hash(name)) % 2**32)
    ax, ay = [float(v) for v in ll2m(V["at"][0], V["at"][1])]; cxm, cym = [float(v) for v in ll2m(V["cam"][0], V["cam"][1])]
    half = V["box_km"] * 500.0
    fwd = np.array([ax - cxm, ay - cym]); fwd /= np.linalg.norm(fwd)
    ox, oy = ax + fwd[0] * half * 0.25, ay + fwd[1] * half * 0.25            # box centre a little beyond 'at'
    x0, y0, x1, y1 = ox - half, oy - half, ox + half, oy + half
    # ---- fine terrain grid (100 m) with land cover per facet ----
    STEP = 100.0
    nx, ny = int(2 * half / STEP) + 1, int(2 * half / STEP) + 1
    gx = np.linspace(x0, x1, nx); gy = np.linspace(y0, y1, ny)
    GX, GY = np.meshgrid(gx, gy)
    GH = hgt_master(GX, GY)
    FR = lc_fracs(x0, y0, x1, y1, STEP)                                        # (ny-1, nx-1) per cell
    for k in FR: FR[k] = FR[k][:ny - 1, :nx - 1]
    # class per cell: 0 land/built, 1 trees, 2 shrub/grass-green, 3 brown (crop/bare), 4 water
    cls = np.zeros((ny - 1, nx - 1), np.uint8)
    cls[(FR[20] + FR[30]) > 0.45] = 2
    cls[(FR[40] + FR[60]) > 0.45] = 3
    cls[FR[10] > 0.32] = 1
    cls[FR[80] > 0.5] = 4
    cls[FR[50] > 0.5] = 0
    flip = (rng.random((ny - 1, nx - 1)) < 0.5).astype(np.uint8)
    # ---- coarse ring terrain (500 m) out to 60 km for the far land ----
    CST = 500.0; ch = 60000.0
    cgx = np.arange(ox - ch, ox + ch + 1, CST); cgy = np.arange(oy - ch, oy + ch + 1, CST)
    CGX, CGY = np.meshgrid(cgx, cgy); CGH = hgt_master(np.clip(CGX, -40500, 40500), np.clip(CGY, -55000, 55000))
    # ---- buildings ----
    d = np.hypot(bcx - cxm, bcy - cym) / 1000.0
    inb = (bcx > x0) & (bcx < x1) & (bcy > y0) & (bcy < y1)
    amin = np.where(d < 4, 25, np.where(d < 8, 60, np.where(d < 14, 160, 400)))
    cnt = (rs[1:] - rs[:-1]).astype(np.int64)
    sel = np.flatnonzero(inb & (area > amin) & (cnt >= 3) & (cnt <= 64))
    kc = cnt[sel]; own = np.repeat(np.arange(len(sel)), kc); starts = np.concatenate([[0], np.cumsum(kc)[:-1]])
    src = rs[sel][own] + (np.arange(int(kc.sum())) - starts[own])
    bpts = rxy[src].astype(np.float64) - [ax, ay]
    acc = np.zeros(len(sel), bool)
    if "accent" in V:
        acx, acy = ll2m(V["accent"][0], V["accent"][1])
        acc = (np.hypot(bcx[sel] - acx, bcy[sel] - acy) < V["accent"][2]) & (area[sel] > 1500)
    bbyr = byr_at(bcx[sel], bcy[sel]) + rng.random(len(sel)).astype(np.float32) * 1.5
    btw = BTW[sel]; btyr = np.where(btw, BTY[sel], 0).astype(np.float32)
    # a tower on land built well before it first stands as a two-floor block, then grows (redevelopment); else it rises once
    bflo = np.where(btw, np.where(btyr - bbyr > 3, np.minimum(1.0, 7.0 / np.maximum(BH[sel], 7.0)), 0.0), 1.0).astype(np.float32)
    if "accent" in V and btw.any():                              # the shot's one tower: the nearest real tower to the spot
        acx, acy = ll2m(V["accent"][0], V["accent"][1]); dd_ = np.where(btw, np.hypot(bcx[sel] - acx, bcy[sel] - acy), 1e9)
        if dd_.min() < V["accent"][2]: acc = np.zeros(len(sel), bool); acc[int(np.argmin(dd_))] = True
    fcx = (GX[:-1, :-1] + GX[1:, 1:]) / 2; fcy = (GY[:-1, :-1] + GY[1:, 1:]) / 2
    fyr = np.where(cls == 0, byr_at(fcx, fcy), 0).astype(np.float32)
    # ---- trees: WorldCover tree cover at 25 m cells ----
    TC = 25.0
    ft = lc_fracs(x0, y0, x1, y1, TC)
    pt = ft[10] * 0.95 + (ft[20] + ft[30]) * (0.16 if V["look"] == "green" else 0.07) + ft[40] * (0.05 if V["look"] == "green" else 0.0)
    ty, tx = np.mgrid[0:pt.shape[0], 0:pt.shape[1]]
    wx = x0 + (tx + rng.random(tx.shape)) * TC; wy = y0 + (ty + rng.random(ty.shape)) * TC
    dd = np.hypot(wx - cxm, wy - cym) / 1000.0
    keep_p = pt * np.clip(1.4 - dd / 9.0, 0.12, 1.0)
    tk = rng.random(pt.shape) < keep_p
    trees = np.stack([wx[tk] - ax, wy[tk] - ay, 0.75 + 0.6 * rng.random(int(tk.sum())), np.full(int(tk.sum()), 9999.0)], 1).astype(np.float32)
    # old trees: where the land is built today but was not before (GHSL), trees that go when the city arrives
    oyr = byr_at(wx, wy)
    po = (ft[50] > 0.4) & (oyr > 1976) & (rng.random(pt.shape) < 0.22 * np.clip(1.4 - dd / 9.0, 0.12, 1.0))
    old_t = np.stack([wx[po] - ax, wy[po] - ay, 0.75 + 0.6 * rng.random(int(po.sum())), oyr[po]], 1).astype(np.float32)
    trees = np.concatenate([trees, old_t])
    if len(trees) > 520000: trees = trees[rng.choice(len(trees), 520000, replace=False)]
    # ---- roads, lakes, drains ----
    rd = {}
    for k in ("major", "primary", "secondary", "tertiary"):
        rd[k] = clip_lines(ROADS.get(k, []), x0, y0, x1, y1)
    near = 3500.0
    rd["minor"] = clip_lines(ROADS.get("minor", []), ax - near, ay - near, ax + near, ay + near)
    rd["rail"] = clip_lines(ROADS.get("rail", []), x0, y0, x1, y1)
    lakes = [a for a in clip_lines([l["xy"] for l in WW["lines"] if l["kind"] in ("natural=water", "landuse=reservoir")], x0, y0, x1, y1) if len(a) >= 4]
    # plus the master lake mask (blr_grid 'lakes', 30 m): catches lakes OSM maps as relations or WorldCover calls wetland (Bellandur)
    LM = grid["lakes"]; la0_, lo0_ = m2ll(x0, y0); la1_, lo1_ = m2ll(x1, y1)
    r0_ = int((la0_ - G["lat0"]) / (G["lat1"] - G["lat0"]) * (G["ny"] - 1)); r1_ = int((la1_ - G["lat0"]) / (G["lat1"] - G["lat0"]) * (G["ny"] - 1)) + 1
    c0_ = int((lo0_ - G["lon0"]) / (G["lon1"] - G["lon0"]) * (G["nx"] - 1)); c1_ = int((lo1_ - G["lon0"]) / (G["lon1"] - G["lon0"]) * (G["nx"] - 1)) + 1
    sub = (LM[max(r0_, 0):r1_, max(c0_, 0):c1_] > 0).astype(np.uint8)
    cn_, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cn in cn_:
        if cv2.contourArea(cn) < 6: continue
        ap = cv2.approxPolyDP(cn, 0.6, True)[:, 0, :].astype(np.float64)
        if len(ap) < 4: continue
        lat_ = G["lat0"] + (ap[:, 1] + max(r0_, 0)) / (G["ny"] - 1) * (G["lat1"] - G["lat0"])
        lon_ = G["lon0"] + (ap[:, 0] + max(c0_, 0)) / (G["nx"] - 1) * (G["lon1"] - G["lon0"])
        lakes.append(np.stack(ll2m(lat_, lon_), 1))
    # ---- clean lake outlines (PC 2026-12-20): every source drawn into one fine mask, then traced back as outer rings + island
    #      holes. Fixes self-crossing / self-touching rings (Ulsoor's 30 m mask outline crossed itself 13 times and half its fill
    #      was missing). The main lakes use their exact OSM multipolygon (Nominatim, with islands), checked against Google Maps.
    res_ = max(3.0, (x1 - x0) / 8000.0); Wl_, Hl_ = int((x1 - x0) / res_) + 1, int((y1 - y0) / res_) + 1
    topx = lambda a: np.c_[(a[:, 0] - x0) / res_, (y1 - a[:, 1]) / res_].round().astype(np.int32)
    can_ = np.zeros((Hl_, Wl_), np.uint8)
    for a_ in lakes:
        if len(a_) >= 3: cv2.fillPoly(can_, [topx(np.asarray(a_))], 255)
    import glob as _g
    for f_ in sorted(_g.glob(os.path.join(TER, "lakes_nominatim", "*.json"))):
        try: r_ = [r for r in json.load(open(f_, encoding="utf-8")) if r.get("category") in ("water", "natural") and r["geojson"]["type"] in ("Polygon", "MultiPolygon")][0]
        except (IndexError, ValueError): continue
        g_ = r_["geojson"]; polys_ = [g_["coordinates"]] if g_["type"] == "Polygon" else g_["coordinates"]
        for poly_ in polys_:
            rings_ = [np.stack(ll2m(np.array(rg)[:, 1], np.array(rg)[:, 0]), 1) for rg in poly_]
            o_ = rings_[0]
            if o_[:, 0].max() < x0 or o_[:, 0].min() > x1 or o_[:, 1].max() < y0 or o_[:, 1].min() > y1: continue
            tmp_ = np.zeros_like(can_); cv2.fillPoly(tmp_, [topx(o_)], 255)
            k_ = max(1, int(round(40.0 / res_))); tmp_ = cv2.dilate(tmp_, np.ones((2 * k_ + 1, 2 * k_ + 1), np.uint8))
            can_[tmp_ > 0] = 0; cv2.fillPoly(can_, [topx(o_)], 255)
            for h_ in rings_[1:]: cv2.fillPoly(can_, [topx(h_)], 0)
    cs_, hi_ = cv2.findContours(can_, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    eps_ = max(0.8, 1.5 / res_); back = lambda c: np.c_[x0 + c[:, 0] * res_, y1 - c[:, 1] * res_].astype(np.float64)
    lakes, lakeh, lakeh_of = [], [], []; idx_ = {}
    if hi_ is not None:
        for i_, c_ in enumerate(cs_):
            if hi_[0][i_][3] == -1 and cv2.contourArea(c_) * res_ * res_ >= 300:
                ap_ = cv2.approxPolyDP(c_, eps_, True)[:, 0, :]
                if len(ap_) >= 3: idx_[i_] = len(lakes); lakes.append(back(ap_))
        for i_, c_ in enumerate(cs_):
            par_ = hi_[0][i_][3]
            if par_ != -1 and par_ in idx_ and cv2.contourArea(c_) * res_ * res_ >= 150:
                ap_ = cv2.approxPolyDP(c_, eps_, True)[:, 0, :]
                if len(ap_) >= 3: lakeh.append(back(ap_)); lakeh_of.append(idx_[par_])
    drains = clip_lines([s["pts"] for s in VEC["streams"]], x0, y0, x1, y1)
    # lost water (JRC Global Surface Water 1984-2021 transitions, CC BY 4.0: 3 lost permanent, 6 lost seasonal):
    # shown in the past, they drain away in the year the city reached them (GHSL-timed, never before 1985)
    lost, lyr = [], []
    if GSW is not None:
        la0g, lo0g = m2ll(x0, y0); la1g, lo1g = m2ll(x1, y1); R = 0.00025
        rr0, rr1 = int((13.25 - la1g) / R), int((13.25 - la0g) / R) + 1; cc0, cc1 = int((lo0g - 77.05) / R), int((lo1g - 77.05) / R) + 1
        sub = GSW[max(rr0, 0):rr1, max(cc0, 0):cc1]
        m = np.isin(sub, (3, 6)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        cn_, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cn in cn_:
            if cv2.contourArea(cn) < 25: continue                                    # ~2 ha
            ap = cv2.approxPolyDP(cn, 0.8, True)[:, 0, :].astype(np.float64)
            if len(ap) < 4: continue
            lat_ = 13.25 - (ap[:, 1] + max(rr0, 0) + 0.5) * R; lon_ = 77.05 + (ap[:, 0] + max(cc0, 0) + 0.5) * R
            xy = np.stack(ll2m(lat_, lon_), 1); lost.append(xy)
            yb = float(byr_at(np.array([xy[:, 0].mean()]), np.array([xy[:, 1].mean()]))[0])
            lyr.append(max(1985.0 + rng.random() * 8, yb))
    # satellite water, same season 1973 and 2007 (for shots with "water": "sat"): 1973 water that is not water in 2007
    # (whole lost water bodies and the lost edges of the ones that stayed) gets the year it went; 2007 water that was
    # 1973 water stays. The year: when GHSL says the spot was built (inside the right span), else spread over the span.
    w73, w73y, w07 = [], [], []
    if L73 is not None:
        sw = slice(max(r0_, 0), r1_), slice(max(c0_, 0), c1_)
        lab73 = L73["lab"][sw]; W73 = lab73 > 0; W07 = L73["w07"][sw] > 0
        k8 = np.ones((3, 3), np.uint8)
        A = (W73 & ~(cv2.dilate(W07.astype(np.uint8), k8) > 0)).astype(np.float32)
        S = (W07 & (cv2.dilate(W73.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)).astype(np.float32)
        def polys(Mk, minc):
            Mk = (cv2.GaussianBlur(Mk, (0, 0), 0.8) > 0.5).astype(np.uint8)
            out_ = []
            for cn in cv2.findContours(Mk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                if cv2.contourArea(cn) < minc: continue
                ap = cv2.approxPolyDP(cn, 0.45, True)[:, 0, :].astype(np.float64)
                if len(ap) < 4: continue
                lat_ = G["lat0"] + (ap[:, 1] + max(r0_, 0)) / (G["ny"] - 1) * (G["lat1"] - G["lat0"])
                lon_ = G["lon0"] + (ap[:, 0] + max(c0_, 0)) / (G["nx"] - 1) * (G["lon1"] - G["lon0"])
                out_.append((np.stack(ll2m(lat_, lon_), 1), ap))
            return out_
        for xy, ap in polys(A, 3):
            cx_, cy_ = int(np.clip(ap[:, 0].mean(), 0, lab73.shape[1] - 1)), int(np.clip(ap[:, 1].mean(), 0, lab73.shape[0] - 1))
            li = int(lab73[cy_, cx_]); kd = int(L73["kind"][li - 1]) if li > 0 else 0
            lo_, hi_ = (1974.0, 1984.0) if kd == 2 else ((1985.0, 2006.0) if kd == 1 else (1976.0, 2006.0))
            yb = float(byr_at(np.array([xy[:, 0].mean()]), np.array([xy[:, 1].mean()]))[0])
            w73.append(xy); w73y.append(yb if lo_ <= yb <= hi_ else lo_ + rng.random() * (hi_ - lo_))
        w07 = [xy for xy, _ in polys(S, 4)]
    pack = lambda L: (np.concatenate(L).astype(np.float32) - np.array([ax, ay], np.float32)) if L else np.zeros((0, 2), np.float32)
    lens = lambda L: np.array([len(a) for a in L], np.int32)
    labels = {n: [float(v) - o for v, o in zip(ll2m(*LABELS[n]), (ax, ay))] for n in V.get("labels", [])}
    meta = dict(view=name, look=V["look"], at=[0.0, 0.0], cam=[cxm - ax, cym - ay, V["cam"][2]], lens=V["lens"],
                box=[x0 - ax, y0 - ay, x1 - ax, y1 - ay], step=STEP, cstep=CST, labels=labels,
                traffic=bool(V.get("traffic")), dawn=bool(V.get("dawn")), at_m=[ax, ay], grid=G, at_h=float(np.ravel(hgt_master(np.array([[ax]]), np.array([[ay]])))[0]))
    arrs = dict(GH=GH.astype(np.float32), cls=cls, flip=flip, CGH=CGH.astype(np.float32),
                cgx0=np.float32(cgx[0] - ax), cgy0=np.float32(cgy[0] - ay),
                bpts=bpts.astype(np.float32), bn=kc.astype(np.int32), bh=BH[sel].astype(np.float32), bacc=acc, bbyr=bbyr, btw=btw, btyr=btyr, bflo=bflo, fyr=fyr,
                trees=trees, lake_pts=pack(lakes), lake_n=lens(lakes), lakeh_pts=pack(lakeh) if lakeh else np.zeros((0, 2), np.float32), lakeh_n=lens(lakeh) if lakeh else np.zeros(0, np.int32), lakeh_of=np.array(lakeh_of, np.int32), drain_pts=pack(drains), drain_n=lens(drains),
                lost_pts=pack(lost), lost_n=lens(lost), lost_yr=np.array(lyr, np.float32),
                w73_pts=pack(w73), w73_n=lens(w73), w73_yr=np.array(w73y, np.float32), w07_pts=pack(w07), w07_n=lens(w07))
    for k, L in rd.items(): arrs["road_%s_pts" % k] = pack(L); arrs["road_%s_n" % k] = lens(L)
    np.savez_compressed(os.path.join(OUT, name + ".tmp.npz"), meta=json.dumps(meta), **arrs)
    os.replace(os.path.join(OUT, name + ".tmp.npz"), os.path.join(OUT, name + ".npz"))   # a lane may be reading the old one
    print(name, "buildings", len(sel), "trees", len(trees), "lakes", len(lakes), "lost", len(lost), "w73", len(w73), "w07", len(w07), "drains", len(drains),
          {k: len(v) for k, v in rd.items()}, "cls%", [round(float((cls == i).mean()) * 100) for i in range(5)],
          round(time.time() - t1), "s", flush=True)
