import os
"""Silk Board's real flyovers and metro viaduct for the Living Terrain city (2026-12-20, user: "Add the flyover").

Paths: OpenStreetMap ways (terrain/silkboard_flyovers.py -> lpcity/data/silkboard_flyovers.json): the Silkboard Double
Decker Flyover (road deck, Yellow Line metro deck above it), the older Silk Board Flyover on the Outer Ring Road, the
Ragigudda-Silk Board integrated flyover, the interchange ramps, the Electronic City flyover's start, the Yellow Line and
Phase 2A viaducts. Checked against Google Maps (default + satellite, 01 Research/Images/CH04_S03_ref_google_*).

Look: low-poly, white-city concrete (light greys lift the whites), darker asphalt decks with lane dashes, parapets,
rectangular piers with caps every ~34 m (Google's map numbers the double-decker's pillars at about that spacing), solid
ramps where a deck comes down to the street, a coloured band on the metro viaduct's sides (Yellow Line yellow, Blue
Line blue), tiny bevel-free blocks (EEVEE). Heights follow the stylised scale of the vehicles (x1.9): road decks 15 m,
second-level ramps 26 m, metro 26-31 m above the street.

build(...) makes the meshes and returns moving-traffic records for the road decks (free flow, slower than the open
road, while the street below is jammed), in the same form as traffic_sim.simulate's records.
"""
import json, math
import numpy as np

H_LAYER = {1: 15.0, 2: 26.0, 3: 31.0}
CONC = "#E9E5DC"; CONC_D = "#D6D1C7"; PIER = "#DCD7CD"; CAP = "#E3DFD6"; PARA = "#F0EDE6"
MARK = os.environ.get("FK_MARK") == "1"                  # realistic pass: code the striped barriers and hatching by colour
PARA_O = "#FF00FF" if MARK else "#F0EDE6"; HATCH = "#00FF00" if MARK else "#8E8983"
ASPH = "#8E8983"; PAINT = "#F6F3EC"; MBED = "#C9C5BC"; RAIL = "#5B5D5E"
BAND = {"Yellow": "#E5B323", "Phase 2A": "#2E6FB5", "Blue": "#2E6FB5"}


def _smooth(t):
    t = np.clip(t, 0.0, 1.0); return t * t * (3 - 2 * t)


def _runs(m):
    """(first, last) index of each run of True in a boolean array."""
    out, i, n = [], 0, len(m)
    while i < n:
        if m[i]:
            j = i
            while j + 1 < n and m[j + 1]: j += 1
            out.append((i, j)); i = j + 1
        else: i += 1
    return out


def build(json_path, M, surf, scale, mesh_obj, mat_flat, srgb, NF, lane_w=3.3, vt_p=None, vt_len=None, seed=11,
          rclip=2300.0, pier_step=34.0, speed=(8.0, 12.0), gap=(28.0, 75.0)):
    D = json.load(open(json_path, encoding="utf-8"))
    G = M["grid"]; ax, ay = M["at_m"]
    k = scale / 1.9; LW = lane_w * scale
    V, F, C = [], [], []                     # one mesh, face colours

    def quad(a, b, c, d, col):
        o = len(V); V.extend((a, b, c, d)); F.append((o, o + 1, o + 2, o + 3)); C.append(srgb(col))

    def boxc(cx, cy, z0, z1, du, dv, ux, uy, col, coltop=None):
        vx, vy = -uy, ux; P = []
        for zz in (z0, z1):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P.append((cx + ux * su * du / 2 + vx * sv * dv / 2, cy + uy * su * du / 2 + vy * sv * dv / 2, zz))
        o = len(V); V.extend(P)
        for f_, cc in (((4, 5, 6, 7), coltop or col), ((0, 1, 5, 4), col), ((1, 2, 6, 5), col), ((2, 3, 7, 6), col), ((3, 0, 4, 7), col)):
            F.append(tuple(o + i for i in f_)); C.append(srgb(cc))

    def strip(Lp, Rp, zL, zR, col):          # a ribbon of quads between two edge polylines (top faces)
        for i in range(len(Lp) - 1):
            quad((Lp[i][0], Lp[i][1], zL[i]), (Lp[i + 1][0], Lp[i + 1][1], zL[i + 1]),
                 (Rp[i + 1][0], Rp[i + 1][1], zR[i + 1]), (Rp[i][0], Rp[i][1], zR[i]), col)

    def wall(Ap, zA0, zA1, col):              # a vertical ribbon along a polyline, from zA0 to zA1 (faces outward on the left)
        for i in range(len(Ap) - 1):
            quad((Ap[i][0], Ap[i][1], zA0[i]), (Ap[i + 1][0], Ap[i + 1][1], zA0[i + 1]),
                 (Ap[i + 1][0], Ap[i + 1][1], zA1[i + 1]), (Ap[i][0], Ap[i][1], zA1[i]), col)

    ways = []
    for w in D["ways"]:
        P = np.array([((lo - G["clon"]) * G["mx"] - ax, (la - G["clat"]) * G["my"] - ay) for la, lo in w["nodes"]])
        seg = np.hypot(*np.diff(P, axis=0).T); L0 = seg.sum()
        if w["kind"] == "road" and w["hw"].startswith("secondary") and L0 < 120: continue   # small bridges over drains
        Wj = (w["lanes"] * LW + 2.6 * k) if w["kind"] == "road" else 14.0 * k
        x0 = 0.9 * Wj if w["end0"] == "join" else 0.0; x1 = 0.9 * Wj if w["end1"] == "join" else 0.0   # overlap at a split or merge
        if x0 or x1:
            t0 = (P[0] - P[1]) / (np.hypot(*(P[0] - P[1])) + 1e-9); t1 = (P[-1] - P[-2]) / (np.hypot(*(P[-1] - P[-2])) + 1e-9)
            P = np.vstack([P[:1] + t0 * x0, P, P[-1:] + t1 * x1]); seg = np.hypot(*np.diff(P, axis=0).T)
        Lorig = L0; L0 = seg.sum()
        s0 = np.r_[0, np.cumsum(seg)]
        ss = np.linspace(0, L0, max(2, int(L0 / 4.0) + 1))
        X = np.interp(ss, s0, P[:, 0]); Y = np.interp(ss, s0, P[:, 1])
        inside = np.hypot(X, Y) < rclip
        if inside.sum() < 3: continue
        i0, i1 = np.nonzero(inside)[0][[0, -1]]
        cut0, cut1 = i0 > 0, i1 < len(ss) - 1
        sabs = ss[i0:i1 + 1]
        ext = ((sabs < x0 - 0.01) | (sabs > Lorig + x0 + 0.01)) if (x0 or x1) else np.zeros(len(sabs), bool)
        X, Y, ss = X[i0:i1 + 1], Y[i0:i1 + 1], ss[i0:i1 + 1] - ss[i0]; L = ss[-1]
        H = H_LAYER.get(w["layer"], 15.0) * k
        def endh(kind, joins):
            if kind == "ground": return 0.0
            if kind == "join" and joins: return float(np.mean([H] + [H_LAYER.get(j, 15.0) * k for j in joins]))
            return H
        e0 = H if cut0 else endh(w["end0"], w["join0"]); e1 = H if cut1 else endh(w["end1"], w["join1"])
        R = min(190.0 * k, 0.45 * L)
        h = H + (e0 - H) * (1 - _smooth(ss / R)) + (e1 - H) * (1 - _smooth((L - ss) / R))
        tx = np.gradient(X); ty = np.gradient(Y); tn = np.hypot(tx, ty) + 1e-9; tx /= tn; ty /= tn
        nx, ny = -ty, tx
        if w["kind"] == "road":
            W = w["lanes"] * LW + 2.6 * k; T = 2.2 * k
        else:
            W = 14.0 * k; T = 2.6 * k
        # the street under the deck: terrain + the road ribbons' lift, sampled across the width
        base = np.maximum.reduce([surf(X + nx * o, Y + ny * o) for o in (-W / 2, 0.0, W / 2)]) + 2.6
        top = base + h - np.where(ext, 0.03 if w["lanes"] >= 3 else 0.06, 0.0)   # the overlap sits just under the other deck
        ways.append(dict(w=w, X=X, Y=Y, ss=ss, L=L, h=h, top=top, base=base, ext=ext, nx=nx, ny=ny, tx=tx, ty=ty, W=W, T=T,
                         open0=(w["end0"] == "open" and not cut0), open1=(w["end1"] == "open" and not cut1)))
    # decks that meet at a split or merge: one height at the meeting point, eased in over 60 m
    ends = []
    for wi, d in enumerate(ways):
        body = np.nonzero(~d["ext"])[0]
        if not len(body) or not d["ext"].any(): continue
        for side, idx in (("s", body[0]), ("e", body[-1])):
            if (side == "s" and body[0] > 0) or (side == "e" and body[-1] < len(d["ext"]) - 1):
                ends.append((wi, side, idx, d["X"][idx], d["Y"][idx], d["top"][idx] + (0.03 if d["w"]["lanes"] >= 3 else 0.06) * 0))
    used = set()
    for a_ in range(len(ends)):
        if a_ in used: continue
        grp = [b_ for b_ in range(len(ends)) if b_ not in used and math.hypot(ends[a_][3] - ends[b_][3], ends[a_][4] - ends[b_][4]) < 6.0]
        used.update(grp)
        if len(grp) < 2: continue
        target = max(ends[g][5] for g in grp)
        for g in grp:
            wi, side, idx, _, _, t0_ = ends[g]; d = ways[wi]
            dist = np.abs(d["ss"] - d["ss"][idx])
            ease = 1.0 - _smooth(np.clip(dist / 60.0, 0, 1))
            d["top"] = d["top"] + (target - t0_) * ease
    if os.environ.get("FK_DEBUG"):
        for d in ways:
            if d["w"]["id"] in (519734960, 1299917512, 1299917517, 40696221, 40696222):
                print("FKDBG", d["w"]["id"], "start %.1f %.1f top %.2f" % (d["X"][0], d["Y"][0], d["top"][0]), "end %.1f %.1f top %.2f" % (d["X"][-1], d["Y"][-1], d["top"][-1]), "ext", int(d["ext"].sum()), "W %.1f" % d["W"], flush=True)
    ways.sort(key=lambda d: -max(d["h"]))   # metro first: its piers carry the road deck where they share a line

    piers = []
    for d in ways:
        w = d["w"]; X, Y, nx, ny, W, T, top, base = d["X"], d["Y"], d["nx"], d["ny"], d["W"], d["T"], d["top"], d["base"]
        solid = (top - base) < T + 4.0 * k
        bot = np.where(solid, base - 1.0, top - T)
        Lp = np.c_[X + nx * W / 2, Y + ny * W / 2]; Rp = np.c_[X - nx * W / 2, Y - ny * W / 2]
        topcol = ASPH if w["kind"] == "road" else MBED
        strip(Lp, Rp, top, top, topcol)
        if MARK and w["kind"] == "road":                                     # yellow hatching where decks split or merge
            for a_, b_ in _runs(d["ext"]):
                sl = slice(max(a_ - 1, 0), b_ + 2)
                if len(top[sl]) >= 2: strip(Lp[sl], Rp[sl], top[sl] + 0.015, top[sl] + 0.015, HATCH)
        wall(Rp, bot, top, CONC); wall(Lp[::-1], bot[::-1], top[::-1], CONC)
        strip(Rp, Lp, bot, bot, CONC_D)                                     # underside
        for i, open_ in ((0, d["open0"]), (-1, d["open1"])):                 # end faces where a deck stops in the air
            if open_ or solid[i]:
                a, b = Lp[i], Rp[i]
                quad((a[0], a[1], bot[i]), (b[0], b[1], bot[i]), (b[0], b[1], top[i]), (a[0], a[1], top[i]), CONC)
        # parapets
        pw, ph = 0.55 * k, 1.25 * k
        for sgn in (1, -1):
            off_o, off_i = sgn * W / 2, sgn * (W / 2 - pw)
            Po = np.c_[X + nx * off_o, Y + ny * off_o]; Pi = np.c_[X + nx * off_i, Y + ny * off_i]
            zt = top + ph; keep = ~d["ext"]
            for a_, b_ in _runs(keep):
                sl = slice(a_, b_ + 1); Po_, Pi_, t_, z_ = Po[sl], Pi[sl], top[sl], zt[sl]
                if len(t_) < 2: continue
                strip(Po_, Pi_, z_, z_, PARA) if sgn == 1 else strip(Pi_, Po_, z_, z_, PARA)
                (wall(Pi_[::-1], t_[::-1], z_[::-1], PARA) if sgn == 1 else wall(Pi_, t_, z_, PARA))
                (wall(Po_, t_, z_, PARA_O) if sgn == 1 else wall(Po_[::-1], t_[::-1], z_[::-1], PARA_O))
        if w["kind"] == "road":   # lane dashes, and a solid double line between directions on two-way decks
            n = w["lanes"]; ss = d["ss"]
            offs = [(j - n / 2) * LW for j in range(1, n)]
            for o in offs:
                solid_line = (w["oneway"] == 0 and abs(o) < 0.1)
                for i in range(len(ss) - 1):
                    if d["ext"][i] or d["ext"][i + 1]: continue
                    if not solid_line and (ss[i] % (12.0 * k)) > 6.0 * k: continue
                    for dd in ((-0.25, 0.25),) if not solid_line else ((-0.6, -0.2), (0.2, 0.6)):
                        a0, a1 = o + dd[0] * k, o + dd[1] * k
                        quad((X[i] + nx[i] * a0, Y[i] + ny[i] * a0, top[i] + 0.04), (X[i] + nx[i] * a1, Y[i] + ny[i] * a1, top[i] + 0.04),
                             (X[i + 1] + nx[i + 1] * a1, Y[i + 1] + ny[i + 1] * a1, top[i + 1] + 0.04), (X[i + 1] + nx[i + 1] * a0, Y[i + 1] + ny[i + 1] * a0, top[i + 1] + 0.04), PAINT)
        else:                      # metro: two track beds, rails, and the line's colour band on both sides
            for o in (-2.6 * k, 2.6 * k):
                for (r0, r1, col, dz) in ((-1.4, 1.4, "#B8B4AA", 0.05), (-0.85, -0.7, RAIL, 0.12), (0.7, 0.85, RAIL, 0.12)):
                    a0, a1 = o + r0 * k, o + r1 * k
                    strip(np.c_[X + nx * a1, Y + ny * a1], np.c_[X + nx * a0, Y + ny * a0], top + dz, top + dz, col)
            bc = next((v for kk_, v in BAND.items() if kk_ in w["name"]), None)
            if bc:
                for sgn in (1, -1):
                    oo = sgn * (W / 2 + 0.06)
                    Pb = np.c_[X + nx * oo, Y + ny * oo]
                    z0b, z1b = top - 1.1 * k, top - 0.35 * k
                    wall(Pb[::-1], z0b[::-1], z1b[::-1], bc) if sgn == 1 else wall(Pb, z0b, z1b, bc)
        # piers: every pier_step where the deck is high enough; one pier carries decks that share a line
        ss = d["ss"]; nxt = pier_step * 0.5
        for i in range(len(ss)):
            if ss[i] < nxt or solid[i] or d["ext"][i]: continue
            nxt = ss[i] + pier_step
            if any(math.hypot(X[i] - px, Y[i] - py) < 10.0 * k for px, py in piers): continue
            piers.append((X[i], Y[i]))
            ux, uy = d["tx"][i], d["ty"][i]
            boxc(X[i], Y[i], base[i] - 1.0, bot[i] - 1.5 * k, 2.8 * k, 3.6 * k if W < 20 else 5.0 * k, ux, uy, PIER)
            boxc(X[i], Y[i], bot[i] - 1.6 * k, bot[i] + 0.02, 3.2 * k, W * 0.82, ux, uy, CAP)
    sizes = np.full(len(F), 4, np.int32)
    o = mesh_obj("ACV_flyovers", np.array(V, np.float32), np.array(F, np.int32).ravel(),
                 mat_flat("ACV_flyovers", attr=("col", "GEOMETRY"), rough=0.8), np.array(C, np.float32), sizes)

    # ---- traffic on the road decks: free flow at a crawl-to-moderate pace ----
    rng = np.random.default_rng(seed)
    vt_p = vt_p or [0.62, 0.08, 0.24, 0.03, 0.03]
    fr_l, x_l, y_l, z_l, a_l, k_l, v_l = [], [], [], [], [], [], []
    vid = 50_000_000; t = np.arange(1, NF + 1) / 24.0
    for d in ways:
        w = d["w"]
        if w["kind"] != "road": continue
        n = w["lanes"]; L = d["L"]
        lanes = []
        if w["oneway"] != 0:
            for j in range(n): lanes.append(((j - (n - 1) / 2) * LW, w["oneway"]))
        else:
            for j in range(max(1, n // 2)): lanes += [((0.5 + j) * LW, 1), ((0.5 + j) * LW, -1)]
        for off, dirn in lanes:
            v = rng.uniform(*speed) * k
            pos = rng.uniform(0, gap[1] * k); P0 = []
            while pos < L:
                P0.append(pos); pos += rng.uniform(*gap) * k
            for p0 in P0:
                kd = int(rng.choice(5, p=vt_p)); jit = rng.normal(0, 0.3 * k) if kd == 0 else 0.0
                s = (p0 + v * t) % L
                if dirn < 0: s = L - s
                X = np.interp(s, d["ss"], d["X"]); Y = np.interp(s, d["ss"], d["Y"]); Z = np.interp(s, d["ss"], d["top"]) + 0.08
                tx = np.interp(s, d["ss"], d["tx"]); ty = np.interp(s, d["ss"], d["ty"])
                ang = np.arctan2(ty, tx) + (math.pi if dirn < 0 else 0.0)
                nxv, nyv = -np.sin(ang), np.cos(ang)
                keep = (s > 3.0) & (s < L - 3.0)
                fr_l.append(np.arange(1, NF + 1)[keep]); x_l.append((X + nxv * (off + jit))[keep]); y_l.append((Y + nyv * (off + jit))[keep])
                z_l.append(Z[keep]); a_l.append(ang[keep]); k_l.append(np.full(keep.sum(), kd, np.int8)); v_l.append(np.full(keep.sum(), vid, np.int64)); vid += 1
    cat = lambda L_, dt: np.concatenate(L_).astype(dt) if L_ else np.zeros(0, dt)
    rec = dict(frame=cat(fr_l, np.int32), x=cat(x_l, np.float32), y=cat(y_l, np.float32), z=cat(z_l, np.float32),
               ang=cat(a_l, np.float32), kind=cat(k_l, np.int8), vid=cat(v_l, np.int64))
    # centre lines + half widths, for clearing trees under the decks
    clear = [(d["X"], d["Y"], d["W"] / 2 + 5.0 * k) for d in ways]
    print("flyovers:", len(ways), "decks,", len(piers), "piers,", len(F), "faces, deck vehicles", vid - 50_000_000, flush=True)
    return o, rec, clear


def clear_trees(bpy, bmesh, clear):
    """remove tree instances standing under the decks (clear = [(X, Y, half width), ...])"""
    from mathutils.kdtree import KDTree
    cx = np.concatenate([c[0] for c in clear]); cy = np.concatenate([c[1] for c in clear])
    hw = np.concatenate([np.full(len(c[0]), c[2]) for c in clear])
    kd = KDTree(len(cx))
    for i in range(len(cx)): kd.insert((float(cx[i]), float(cy[i]), 0.0), i)
    kd.balance(); nk = 0
    for to in [o for o in bpy.data.objects if o.name.startswith("ACV_trees") and o.type == "MESH"]:
        co = np.empty(len(to.data.vertices) * 3, np.float32); to.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        near = (co[:, 0] > cx.min() - 60) & (co[:, 0] < cx.max() + 60) & (co[:, 1] > cy.min() - 60) & (co[:, 1] < cy.max() + 60)
        kill = np.zeros(len(co), bool)
        for vi in np.nonzero(near)[0]:
            _, ii, dd = kd.find((float(co[vi, 0]), float(co[vi, 1]), 0.0))
            if ii is not None and dd < hw[ii]: kill[vi] = True
        if kill.any():
            bm = bmesh.new(); bm.from_mesh(to.data); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(kill)[0]], context="VERTS"); bm.to_mesh(to.data); bm.free()
        nk += int(kill.sum())
    print("flyovers: trees removed", nk, flush=True)
    return nk
