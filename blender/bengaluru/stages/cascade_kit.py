"""Tank cascade for build_lpcity.py (Mac, 2026-12-20): shot 1.4 "three valleys, the real tank chain lighting up downhill in blue".

Called from build_lpcity.py when a shot has "cascade": cascade_kit.build(globals()).
Data, all real: the tanks = OSM lakes + the lost lakes (built over since; the 1973 satellite layer w73 holds only fragments of
  the big tanks: Bellandur 13 of ~360 ha, no Varthur) and the ground heights (GH, 100 m).
How it works:
  - the ground is filled (priority flood, a tiny slope across flats) so water always finds a way out; every cell drains to its
    lowest neighbour (D8). From each tank, the path is followed downhill until it reaches another tank or leaves the map.
  - water starts at the chain heads (tanks with no tank above them) at frame f0 (higher ones a little earlier) and runs down
    at one speed; a tank fills (pale bed -> blue) when the water reaches it, then sends it on to the next tank.
  - each chain is given its valley by where it leaves the map: Hebbal valley (north-east), Koramangala-Challaghatta (south-east),
    Vrishabhavathi (south-west / west); anything leaving north-west is the Arkavathi side.
Shot option: "cascade": {"f0": 48, "f1": 460 (last tank full), "min_area_m2": 15000, "width": 45, "hide": [...]}.
Track: valley label points and each tank's fill frame go into _track.json (G["CASCADE_TRACK"]).
"""
import heapq, math
import numpy as np


def _pip(px, py, poly):
    xa, ya = poly[:, 0], poly[:, 1]; xb, yb = np.roll(xa, -1), np.roll(ya, -1); ins = np.zeros(len(px), bool)
    for i0 in range(0, len(xa), 512):
        A = slice(i0, i0 + 512)
        cr = ((ya[A][None] > py[:, None]) != (yb[A][None] > py[:, None])) & \
             (px[:, None] < (xb[A] - xa[A])[None] * (py[:, None] - ya[A][None]) / ((yb[A] - ya[A])[None] + 1e-12) + xa[A][None])
        ins ^= (cr.sum(1) % 2).astype(bool)
    return ins


def build(G):
    bpy = G["bpy"]; D = G["D"]; SHOT = G["SHOT"]; C = SHOT["cascade"]; scn = G["scn"]
    surf, unpack, mesh_obj, mat_flat, srgb = G["surf"], G["unpack"], G["mesh_obj"], G["mat_flat"], G["srgb"]
    bx0, by0, ST = G["bx0"], G["by0"], G["ST"]; H = D["GH"].astype(np.float64); ny, nx = H.shape
    # ---- tanks: 1973 water polygons, big enough to read ----
    src = C.get("src", ["lake", "lost"]); src = [src] if isinstance(src, str) else src; tanks = []
    amax = float(C.get("max_area_m2", 4.5e6))
    for p in [q for k_ in src if k_ + "_n" in D.files for q in unpack(k_)]:
        if np.allclose(p[0], p[-1]): p = p[:-1]
        if len(p) < 3: continue
        a = 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))
        per = float(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1).sum())
        if 4 * math.pi * a / max(per, 1.0) ** 2 < float(C.get("min_compact", 0.08)): continue   # long thin channel outlines, not tanks
        if float(C.get("min_area_m2", 15000)) <= a <= amax: tanks.append(p)
    lab = np.full((ny, nx), -1, np.int32)
    for k, p in enumerate(tanks):
        j0, j1 = int(max(0, (p[:, 0].min() - bx0) // ST)), int(min(nx - 1, (p[:, 0].max() - bx0) // ST + 1))
        i0, i1 = int(max(0, (p[:, 1].min() - by0) // ST)), int(min(ny - 1, (p[:, 1].max() - by0) // ST + 1))
        J, I = np.meshgrid(np.arange(j0, j1 + 1), np.arange(i0, i1 + 1)); J = J.ravel(); I = I.ravel()
        ins = _pip(bx0 + J * ST, by0 + I * ST, p)
        if not ins.any():                                            # a small tank between cell centres: its nearest cell
            cx, cy = p.mean(0); J = np.array([int(round((cx - bx0) / ST))]); I = np.array([int(round((cy - by0) / ST))]); ins = np.array([True])
        lab[I[ins].clip(0, ny - 1), J[ins].clip(0, nx - 1)] = k
    # ---- priority flood (fill pits, tiny slope on flats), then D8 to the lowest neighbour ----
    F = np.full((ny, nx), np.inf); done = np.zeros((ny, nx), bool); pq = []
    for i in range(ny):
        for j in (0, nx - 1): F[i, j] = H[i, j]; heapq.heappush(pq, (H[i, j], i, j)); done[i, j] = True
    for j in range(1, nx - 1):
        for i in (0, ny - 1): F[i, j] = H[i, j]; heapq.heappush(pq, (H[i, j], i, j)); done[i, j] = True
    NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    down = np.full((ny, nx, 2), -1, np.int32)                       # the cell each cell drains to (towards the outlet)
    while pq:
        z, i, j = heapq.heappop(pq)
        for di, dj in NB:
            a, b = i + di, j + dj
            if 0 <= a < ny and 0 <= b < nx and not done[a, b]:
                F[a, b] = max(H[a, b], z + 1e-3); done[a, b] = True; down[a, b] = (i, j); heapq.heappush(pq, (F[a, b], a, b))
    # ---- from each tank: follow the water downhill to the next tank or off the map ----
    cen = np.array([p.mean(0) for p in tanks]); pcells = [[] for _ in tanks]; nxt = [-1] * len(tanks); paths = [None] * len(tanks); exits = [None] * len(tanks)
    for k in range(len(tanks)):
        cells = np.argwhere(lab == k)
        if not len(cells): continue
        i, j = cells[np.argmin(F[cells[:, 0], cells[:, 1]])]         # the tank's outlet: its lowest cell
        pts = [(bx0 + j * ST, by0 + i * ST)]; seen = 0; pc = [(int(i), int(j))]
        while True:
            a, b = down[i, j]
            if a < 0: exits[k] = (bx0 + j * ST, by0 + i * ST); break
            i, j = int(a), int(b); pts.append((bx0 + j * ST, by0 + i * ST)); pc.append((i, j)); seen += 1
            if lab[i, j] >= 0 and lab[i, j] != k: nxt[k] = int(lab[i, j]); break
            if seen > 4000: break
        paths[k] = np.array(pts, np.float64); pcells[k] = pc
    # valleys: where the chain finally leaves the map (relative to the city centre at the view's origin)
    def term(k):
        s = set()
        while nxt[k] >= 0 and k not in s: s.add(k); k = nxt[k]
        return k
    V_NAMES = {"NE": "Hebbal valley", "SE": "Koramangala-Challaghatta valley", "SW": "Vrishabhavathi valley", "NW": "Arkavathi side"}
    cx0, cy0 = G["ll_local"](12.9716, 77.5946)
    def valley(k):
        e = exits[term(k)]
        if e is None: return "SE"
        dx, dy = e[0] - cx0, e[1] - cy0
        if dx >= 0: return "NE" if dy > -1500 else "SE"
        return "SW" if dy < 6000 else "NW"
    # the two east valleys both leave through the east edge: tell them apart by the anchor stream a chain joins first
    # (Hebbal lake's stream = Hebbal valley; Bellandur lake's = Koramangala-Challaghatta). Anchors: SHOT cascade "anchors".
    amark = np.full((ny, nx), -1, np.int8); ANC = C.get("anchors", {"NE": [13.0453, 77.5862], "SE": [12.9352, 77.6670]})
    akeys = list(ANC)
    for ai, key in enumerate(akeys):
        x_, y_ = G["ll_local"](*ANC[key]); i = int(round((y_ - by0) / ST)); j = int(round((x_ - bx0) / ST)); n_ = 0
        while 0 <= i < ny and 0 <= j < nx and n_ < 6000:
            if amark[i, j] >= 0 and amark[i, j] != ai: break
            amark[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = np.where(amark[max(0, i - 1):i + 2, max(0, j - 1):j + 2] < 0, ai,
                                                                      amark[max(0, i - 1):i + 2, max(0, j - 1):j + 2])
            a, b = down[i, j]
            if a < 0: break
            i, j = int(a), int(b); n_ += 1
    def chain_cells(k):
        s_, out = set(), []
        while k >= 0 and k not in s_: s_.add(k); out += pcells[k]; k = nxt[k]
        return out
    val = []
    for k in range(len(tanks)):
        hit = None
        for (i, j) in [tuple(c) for c in np.argwhere(lab == k)[:1]] + chain_cells(k):
            if amark[i, j] >= 0: hit = akeys[int(amark[i, j])]; break
        val.append(hit or valley(k))
    # ---- basins of every cell (PC 2026-12-20: show the divides between the three valleys) and flow accumulation ----
    VK = {"NE": 0, "SE": 1, "SW": 2}; bas = np.full((ny, nx), -1, np.int8); acc = np.ones((ny, nx), np.float64)
    order = np.argsort(F, axis=None)
    for c_ in order:                                   # low to high: a cell's downhill neighbour is always labelled first
        i, j = divmod(int(c_), nx)
        if amark[i, j] >= 0: bas[i, j] = VK.get(akeys[int(amark[i, j])], -1); continue
        a, b = down[i, j]
        if a < 0:
            dx, dy = bx0 + j * ST - cx0, by0 + i * ST - cy0
            bas[i, j] = -1 if dx >= 0 else (VK["SW"] if dy < 6000 else -1)
        else: bas[i, j] = bas[a, b]
    for c_ in order[::-1]:                             # high to low: pass the count downhill
        i, j = divmod(int(c_), nx); a, b = down[i, j]
        if a >= 0: acc[a, b] += acc[i, j]
    # divide edges between two different valley basins, chained into lines through grid corners, then smoothed
    from collections import defaultdict
    adj = defaultdict(list)
    hz_ = (bas[:, :-1] != bas[:, 1:]) & (bas[:, :-1] >= 0) & (bas[:, 1:] >= 0)
    for i, j in np.argwhere(hz_): u, v = (2 * i - 1, 2 * j + 1), (2 * i + 1, 2 * j + 1); adj[u].append(v); adj[v].append(u)
    vt_ = (bas[:-1, :] != bas[1:, :]) & (bas[:-1, :] >= 0) & (bas[1:, :] >= 0)
    for i, j in np.argwhere(vt_): u, v = (2 * i + 1, 2 * j - 1), (2 * i + 1, 2 * j + 1); adj[u].append(v); adj[v].append(u)
    seen_e, chains = set(), []
    def walk(u, v):
        ch = [u, v]; seen_e.add(frozenset((u, v)))
        while len(adj[v]) == 2:
            w = adj[v][0] if adj[v][1] == ch[-2] else adj[v][1]
            if frozenset((v, w)) in seen_e: break
            seen_e.add(frozenset((v, w))); ch.append(w); v = w
        return ch
    for u in list(adj):
        if len(adj[u]) != 2:
            for v in adj[u]:
                if frozenset((u, v)) not in seen_e: chains.append(walk(u, v))
    for u in list(adj):
        for v in adj[u]:
            if frozenset((u, v)) not in seen_e: chains.append(walk(u, v))
    DIV = []
    for ch in chains:
        q = np.array([(bx0 + c_[1] * ST / 2, by0 + c_[0] * ST / 2) for c_ in ch], np.float64)
        if len(q) > 3:                                 # take out the 100 m grid steps: resample every 100 m, average over ~1.6 km
            sg_ = np.linalg.norm(np.diff(q, axis=0), axis=1); L_ = np.concatenate([[0], np.cumsum(sg_)])
            t_ = np.linspace(0, L_[-1], max(2, int(L_[-1] / 100) + 1)); q = np.stack([np.interp(t_, L_, q[:, 0]), np.interp(t_, L_, q[:, 1])], 1)
            w_ = int(C.get("divide_smooth", 8))
            if len(q) > 2 * w_ + 2:
                pad = np.vstack([np.repeat(q[:1], w_, 0), q, np.repeat(q[-1:], w_, 0)]); ker = np.hanning(2 * w_ + 3)[1:-1]; ker /= ker.sum()
                q = np.stack([np.convolve(pad[:, 0], ker, "valid"), np.convolve(pad[:, 1], ker, "valid")], 1)
        if len(q) > 1 and np.linalg.norm(np.diff(q, axis=0), axis=1).sum() > float(C.get("divide_min_m", 1500)): DIV.append(q)
    print("cascade: divides", len(DIV), "lines,", round(sum(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()) for q in DIV) / 1000, 1), "km", flush=True)
    import os as _os
    if _os.environ.get("BLR_CASCADE_DEBUG"):
        def toll(x, y): return round(12.95 + y / 110574.0, 4), round(77.625 + x / (111320.0 * math.cos(math.radians(12.95))), 4)
        tms = {}
        for k in range(len(tanks)):
            t_ = term(k); tms.setdefault(t_, []).append(k)
        for t_, ks in sorted(tms.items(), key=lambda kv: -len(kv[1]))[:12]:
            print("CDBG terminal", toll(*cen[t_]), "exit", toll(*exits[t_]) if exits[t_] else None, "tanks", len(ks), "valley", val[t_], flush=True)
        for nm, (x_, y_) in G["M"]["labels"].items():
            k = int(np.argmin(np.hypot(cen[:, 0] - x_, cen[:, 1] - y_)))
            print("CDBG", nm, "-> tank", toll(*cen[k]), "dist", round(float(np.hypot(cen[k, 0] - x_, cen[k, 1] - y_))), "valley", val[k], "terminal", toll(*cen[term(k)]), flush=True)
    # ---- timing: chain heads start at f0 (higher first, over 'stagger' frames), water runs at one speed ----
    up = [0] * len(tanks)
    for k in range(len(tanks)):
        if nxt[k] >= 0: up[nxt[k]] += 1
    zt = np.array([float(H[np.argwhere(lab == k)[:, 0], np.argwhere(lab == k)[:, 1]].mean()) if (lab == k).any() else 900.0 for k in range(len(tanks))])
    heads = [k for k in range(len(tanks)) if up[k] == 0]
    plen = [float(np.linalg.norm(np.diff(paths[k], axis=0), axis=1).sum()) if paths[k] is not None and len(paths[k]) > 1 else 0.0 for k in range(len(tanks))]
    FILL = float(C.get("fill_frames", 10)); STG = float(C.get("stagger", 30))
    hz = zt[heads] if heads else np.array([0.0]); zr = max(1.0, float(hz.max() - hz.min()))
    start = {k: STG * (float(zt[heads].max()) - zt[k]) / zr for k in heads}
    arr = np.full(len(tanks), np.inf)                               # arrival (0 = water starts), in metres-of-travel + fill
    for k in heads: arr[k] = 0.0
    order = sorted(range(len(tanks)), key=lambda k: -zt[k])         # downhill order (a chain only flows down)
    v = 1.0                                                         # metres per unit, scaled below
    T0 = {k: start.get(k, 0.0) for k in heads}
    tfill = np.full(len(tanks), np.inf)
    for _ in range(3):                                              # a few passes settle merges
        for k in order:
            if not np.isfinite(arr[k]) and k not in T0: continue
            t_k = min(arr[k], np.inf) if k not in T0 else T0[k]
            tfill[k] = t_k
            if nxt[k] >= 0:
                tn = t_k + FILL + plen[k] / 100.0                   # 100 m per unit before scaling
                if tn < arr[nxt[k]]: arr[nxt[k]] = tn
    fin = np.isfinite(tfill); tmax = float(tfill[fin].max()) if fin.any() else 1.0
    f0, f1 = float(C.get("f0", 48)), float(C.get("f1", 460)); sc = (f1 - f0) / max(1.0, tmax + FILL)
    fill_f = np.where(fin, f0 + tfill * sc, 1e6)
    FILL_F = FILL * sc
    print("cascade: tanks", len(tanks), "heads", len(heads), "valleys", {v_: val.count(v_) for v_ in set(val)},
          "frames/unit", round(sc, 3), flush=True)
    # ---- the shared clock: T = frame (keyed linearly), compared with each element's arrival frame ----
    def clock(nt):
        vn = nt.nodes.new("ShaderNodeValue"); vn.outputs[0].default_value = 1.0; vn.outputs[0].keyframe_insert("default_value", frame=1)
        vn.outputs[0].default_value = float(G["NF"]); vn.outputs[0].keyframe_insert("default_value", frame=int(G["NF"]))
        act = nt.animation_data.action if nt.animation_data else None
        fcs = list(getattr(act, "fcurves", None) or [])
        if not fcs and act is not None:
            try: fcs = [fc for lay in act.layers for st_ in lay.strips for cb in st_.channelbags for fc in cb.fcurves]
            except Exception: fcs = []
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        return vn
    # ---- tank meshes: pale bed until the water arrives, then blue ----
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    TV, TF, TA = [], [], []; vo = 0
    for k, p in enumerate(tanks):
        if not np.isfinite(fill_f[k]) or fill_f[k] > 1e5: continue
        tri = np.array(tessellate_polygon([[Vector((float(a_), float(b_), 0)) for a_, b_ in p]]), np.int64).reshape(-1, 3)
        tri = G["clean_tri"](p, tri) if len(tri) else tri
        if not len(tri): continue
        zz = surf(p[:, 0], p[:, 1]); lvl = float(np.percentile(zz, 60)) + 1.5
        TV.append(np.c_[p, np.full(len(p), lvl)]); TF.append(tri + vo); TA.append(np.full(len(p), fill_f[k])); vo += len(p)
    tm = mat_flat("ACV_cascade_tanks", "#D8CCB2", rough=0.35, spec=0.5)
    to_ = mesh_obj("ACV_cascade_tanks", np.concatenate(TV), np.concatenate(TF), tm)
    at = to_.data.attributes.new("lt", "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate(TA).astype(np.float32))
    nt = tm.node_tree; pb = nt.nodes["Principled BSDF"]; T = clock(nt)
    na = nt.nodes.new("ShaderNodeAttribute"); na.attribute_name = "lt"; na.attribute_type = "GEOMETRY"
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; nt.links.new(T.outputs[0], sub.inputs[0]); nt.links.new(na.outputs["Fac"], sub.inputs[1])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.use_clamp = True; dv.inputs[1].default_value = max(4.0, FILL_F)
    nt.links.new(sub.outputs[0], dv.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(dv.outputs[0], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*srgb(C.get("dry", "#D8CCB2")), 1); mx.inputs[7].default_value = (*srgb(G["P"]["lake"]), 1)
    nt.links.new(mx.outputs[2], pb.inputs["Base Color"])
    # ---- flow lines between tanks: drawn as the water runs (vertex attribute = the frame the water passes) ----
    W = float(C.get("width", 45.0)); RV, RF, RA = [], [], []; vo = 0
    for k in range(len(tanks)):
        q = paths[k]
        if q is None or len(q) < 2 or fill_f[k] > 1e5: continue
        if nxt[k] < 0 and not C.get("draw_exits", True): continue
        if len(q) > 4:                                               # smooth the 8-direction steps
            qs = q.copy()
            for _ in range(3): qs[1:-1] = 0.25 * qs[:-2] + 0.5 * qs[1:-1] + 0.25 * qs[2:]
            q = qs
        sg = np.linalg.norm(np.diff(q, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(sg)])
        if L[-1] < 50: continue
        t = np.linspace(0, L[-1], max(2, int(L[-1] / 25) + 1)); qq = np.stack([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])], 1)
        tg = np.gradient(qq, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * W / 2
        z = surf(qq[:, 0], qq[:, 1]) + 2.0
        # pass frame: leaves the tank once it is full, at the water's speed
        tf = fill_f[k] + FILL_F + (t / 100.0) * sc
        kk = len(qq); RV.append(np.concatenate([np.c_[qq + nr, z], np.c_[qq - nr, z]])); RA.append(np.concatenate([tf, tf]))
        ii = np.arange(kk - 1); RF.append(np.stack([vo + ii, vo + ii + 1, vo + kk + ii + 1, vo + kk + ii], 1)); vo += 2 * kk
    lm = mat_flat("ACV_cascade_flow", G["P"]["lake"], rough=0.4, spec=0.4)
    lo = mesh_obj("ACV_cascade_flow", np.concatenate(RV), np.concatenate(RF), lm, sizes=np.full(sum(len(f_) for f_ in RF), 4, np.int32))
    at = lo.data.attributes.new("lt", "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate(RA).astype(np.float32))
    nt = lm.node_tree; pb = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]; T = clock(nt)
    na = nt.nodes.new("ShaderNodeAttribute"); na.attribute_name = "lt"; na.attribute_type = "GEOMETRY"
    lt_ = nt.nodes.new("ShaderNodeMath"); lt_.operation = "LESS_THAN"; nt.links.new(T.outputs[0], lt_.inputs[0]); nt.links.new(na.outputs["Fac"], lt_.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt_.outputs[0], mxs.inputs[0]); nt.links.new(pb.outputs[0], mxs.inputs[1]); nt.links.new(tr.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs["Surface"])
    try: lm.surface_render_method = "DITHERED"
    except Exception: pass
    # ---- the divides: thin dashed dark lines that draw on when the network is full (PC 2026-12-20) ----
    if DIV and C.get("divides", True):
        d0, d1 = C.get("divide_draw", [470, 530]); dw = float(C.get("divide_width", 85.0)); dash = float(C.get("divide_dash", 900.0)); gap = float(C.get("divide_gap", 520.0))
        DV_, DF_, DA_ = [], [], []; vo = 0
        for q in DIV:
            sg = np.linalg.norm(np.diff(q, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(sg)])
            t = np.linspace(0, L[-1], max(2, int(L[-1] / 40) + 1)); qq = np.stack([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])], 1)
            tg = np.gradient(qq, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9; nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * dw / 2
            z = np.maximum.reduce([surf(qq[:, 0] + nr[:, 0], qq[:, 1] + nr[:, 1]), surf(qq[:, 0] - nr[:, 0], qq[:, 1] - nr[:, 1]), surf(qq[:, 0], qq[:, 1])]) + 4.0
            kk = len(qq); DV_.append(np.concatenate([np.c_[qq + nr, z], np.c_[qq - nr, z]]))
            fr_ = d0 + (d1 - d0) * t / max(1.0, L[-1]); DA_.append(np.concatenate([fr_, fr_]))
            ii = np.arange(kk - 1); ii = ii[(t[:-1] % (dash + gap)) < dash]
            DF_.append(np.stack([vo + ii, vo + ii + 1, vo + kk + ii + 1, vo + kk + ii], 1)); vo += 2 * kk
        dm = mat_flat("ACV_cascade_divides", C.get("divide_colour", "#4A4844"), rough=0.8, spec=0.2)
        FD_ = np.concatenate(DF_)
        do_ = mesh_obj("ACV_cascade_divides", np.concatenate(DV_), FD_, dm, sizes=np.full(len(FD_), 4, np.int32))
        at = do_.data.attributes.new("lt", "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate(DA_).astype(np.float32))
        nt = dm.node_tree; pb = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]; T = clock(nt)
        na = nt.nodes.new("ShaderNodeAttribute"); na.attribute_name = "lt"; na.attribute_type = "GEOMETRY"
        lt_ = nt.nodes.new("ShaderNodeMath"); lt_.operation = "LESS_THAN"; nt.links.new(T.outputs[0], lt_.inputs[0]); nt.links.new(na.outputs["Fac"], lt_.inputs[1])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lt_.outputs[0], mxs.inputs[0]); nt.links.new(pb.outputs[0], mxs.inputs[1]); nt.links.new(tr.outputs[0], mxs.inputs[2])
        nt.links.new(mxs.outputs[0], out.inputs["Surface"])
        try: dm.surface_render_method = "DITHERED"
        except Exception: pass
    # ---- each valley's label point on its main channel: the drawn channel cell with the most ground draining through it
    #      that is well inside the frame at the end of the shot ----
    MAINPT = {}
    try:
        from bpy_extras.object_utils import world_to_camera_view
        from mathutils import Vector as _V
        cam_ = G["camo"]; scn.frame_set(int(G["NF"]))
        for key, vi in VK.items():
            best = None
            for k in range(len(tanks)):
                if val[k] != key or fill_f[k] > 1e5: continue
                for (i, j) in pcells[k][1:-1]:
                    x_, y_ = bx0 + j * ST, by0 + i * ST; z_ = float(surf(np.array([x_]), np.array([y_]))[0])
                    v_ = world_to_camera_view(scn, cam_, _V((x_, y_, z_)))
                    if v_.z > 0 and 0.16 < v_.x < 0.84 and 0.18 < v_.y < 0.82 and (best is None or acc[i, j] > best[0]): best = (acc[i, j], x_, y_)
            if best: MAINPT[key] = (best[1], best[2], best[0] * ST * ST / 1e6)
        scn.frame_set(1)
    except Exception as e_:
        print("cascade: main channel points failed", repr(e_), flush=True)
    # ---- hide the view's own water layers (the cascade replaces them) ----
    for nm in C.get("hide", ["ACV_lakes", "ACV_lost_lakes", "ACV_islands", "ACV_drains"]):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True; o.hide_viewport = True
    # ---- track: valley label points (mean of the valley's tanks, weighted to the larger ones) + fill frames ----
    trk = {"valleys": {}, "tank_fill_frames": sorted(round(float(f_), 1) for f_ in fill_f if f_ < 1e5),
           "note": "1973 tanks (satellite record) linked by the downhill path on the real ground heights (filled DEM, D8); valley = where the chain leaves the map"}
    for key, nm in V_NAMES.items():
        ks = [k for k in range(len(tanks)) if val[k] == key and fill_f[k] < 1e5]
        if not ks: continue
        w = np.array([max(1.0, len(tanks[k])) for k in ks]); c = (cen[ks] * w[:, None]).sum(0) / w.sum()
        trk["valleys"][nm] = {"xy": [round(float(c[0]), 1), round(float(c[1]), 1)], "tanks": len(ks),
                              "first_fill": round(float(fill_f[ks].min()), 1), "last_fill": round(float(fill_f[ks].max()), 1)}
    import os as _os, json as _js
    if _os.environ.get("BLR_CASCADE_DEBUG"):
        o0 = np.array(G["ll_local"](12.95, 77.625)); oa = np.array(G["ll_local"](12.96, 77.625)) - o0; ob = np.array(G["ll_local"](12.95, 77.635)) - o0
        Mi = np.linalg.inv(np.c_[oa / 0.01, ob / 0.01])
        def LL(xy): d_ = (np.asarray(xy) - o0) @ Mi.T; return np.c_[12.95 + d_[:, 0], 77.625 + d_[:, 1]].round(5).tolist()
        dbg = {"tanks": [{"poly": LL(p), "valley": val[k], "next": nxt[k], "fill": float(min(fill_f[k], 1e6)),
                          "path": LL(paths[k]) if paths[k] is not None else []} for k, p in enumerate(tanks)]}
        _js.dump(dbg, open(_os.path.join(G["HERE"], "lpcity", "cascade_debug.json"), "w"))
    G["CASCADE_TRACK"] = trk
    for key, nm in V_NAMES.items():
        if key in MAINPT and nm in trk["valleys"]:
            trk["valleys"][nm]["xy"] = [round(MAINPT[key][0], 1), round(MAINPT[key][1], 1)]; trk["valleys"][nm]["label_on"] = "main channel (%.0f km2 drain here)" % MAINPT[key][2]
    for nm, (la_, lo_) in C.get("valley_labels", {}).items():   # label points at real places in each valley (in frame)
        if nm in trk["valleys"]: trk["valleys"][nm]["xy"] = [round(v_, 1) for v_ in G["ll_local"](la_, lo_)]; trk["valleys"][nm]["label_at"] = [la_, lo_]
    G["CASCADE_PINS"] = {nm: tuple(v_["xy"]) for nm, v_ in trk["valleys"].items()}
    return trk
