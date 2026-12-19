"""Traffic on a real junction (Living Terrain, 2026-12-19).

User: "show a certain area in a map, like vehicles reaching the traffic signal and the vehicles growing in number
from all the sides of the roads." So: the real OSM roads around a junction are traced outward into approach arms;
vehicles drive in along every arm and queue at the stop line; the queues grow as the shot's fill keys say; the signal
lets a few through now and then (the queue creeps forward); the other carriageway / the other half of a two-way road
carries traffic away. Driving on the left. Everything is a function of the frame (seeded), so renders repeat exactly.

Used by build_lpcity.py (shot option "junction"). Pure numpy, no Blender, so it can be tested on its own:
    python -I traffic_sim.py <view npz> [out.png]      draws the arms and three frames of traffic
"""
import math
import numpy as np

RANK = {"major": 3, "primary": 2, "secondary": 1, "tertiary": 0}
LANES = {"major": 3, "primary": 2, "secondary": 1, "tertiary": 1}
LANE_W = 3.3
# vehicle kinds: two-wheeler, auto-rickshaw, car, bus/truck (sizes a touch larger than life so they read from above)
VT_P = [0.62, 0.08, 0.24, 0.03, 0.03]                       # two-wheeler, auto, car, bus, truck (7 in 10 two-wheelers)
VT_LEN = np.array([2.0, 2.65, 4.4, 12.0, 5.4]); VT_W = np.array([0.75, 1.3, 1.75, 2.6, 2.0])


def _resample(p, step):
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < step: return p.copy()
    t = np.linspace(0, L[-1], int(L[-1] / step) + 1)
    return np.stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])], 1)


def _cum(p):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])


def trace_arms(roads, r0=70.0, arm_len=1100.0, max_turn=48.0, snap=7.0):
    """roads: {class: [N x 2 polylines]} in metres around the junction (0, 0). Returns arms traced outward from the
    circle of radius r0: dict(path=far->centre points, cls, len)."""
    E = []
    for c, lines in roads.items():
        if c not in RANK: continue
        for p in lines:
            p = np.asarray(p, np.float64)
            if len(p) >= 2 and _cum(p)[-1] > 3: E.append((c, _resample(p, 2.0)))
    # nodes: snapped end points
    ends = np.array([[e[1][0], e[1][-1]] for e in E]).reshape(-1, 2)
    node = -np.ones(len(ends), int); nid = 0
    for i in range(len(ends)):
        if node[i] >= 0: continue
        near = np.flatnonzero(np.hypot(*(ends - ends[i]).T) < snap); node[near[node[near] < 0]] = nid; nid += 1
    adj = {}
    for k in range(len(E)):
        a, b = node[2 * k], node[2 * k + 1]
        adj.setdefault(a, []).append((k, 0)); adj.setdefault(b, []).append((k, 1))

    def oriented(k, from_end):          # the polyline of edge k leaving its end 'from_end' (0 = start, 1 = end)
        p = E[k][1]; return p if from_end == 0 else p[::-1]

    def heading(p, back=False):
        if back: q = p[-1] - p[max(0, len(p) - 6)]
        else: q = p[min(len(p) - 1, 5)] - p[0]
        n = np.linalg.norm(q); return q / n if n > 1e-6 else np.array([1.0, 0.0])

    arms = []
    for k, (c, p) in enumerate(E):
        d = np.hypot(p[:, 0], p[:, 1])
        for direc in (0, 1):
            q = p if direc == 0 else p[::-1]; dq = d if direc == 0 else d[::-1]
            idx = np.flatnonzero((dq[:-1] < r0) & (dq[1:] >= r0))
            if not len(idx): continue
            i0 = int(idx[0]) + 1
            path = [q[i0:]]; length = _cum(q[i0:])[-1]; cur_k, cur_end_node = k, node[2 * k + (1 if direc == 0 else 0)]
            h = heading(q[i0:], back=True); cls = c; seen = {k}
            while length < arm_len:
                best = None
                for (k2, e2) in adj.get(cur_end_node, []):
                    if k2 in seen: continue
                    p2 = oriented(k2, e2); h2 = heading(p2)
                    ang = math.degrees(math.acos(max(-1.0, min(1.0, float(h @ h2)))))
                    ang += 15.0 * max(0, RANK[cls] - RANK[E[k2][0]])
                    if np.hypot(*p2[-1]) < np.hypot(*p2[0]) - 5: ang += 90          # turning back toward the junction
                    if ang < max_turn and (best is None or ang < best[0]): best = (ang, k2, e2, p2)
                if best is None: break
                _, k2, e2, p2 = best; seen.add(k2)
                path.append(p2[1:]); length += _cum(p2)[-1]
                h = heading(p2, back=True); cur_end_node = node[2 * k2 + (1 - e2)]
                cls = E[k2][0] if RANK[E[k2][0]] > RANK[cls] else cls
            P = np.concatenate(path)
            if length < 180: continue
            if np.linalg.norm(P[-1] - P[0]) < 0.7 * _cum(P)[-1]: continue        # a curled flyover ramp, not an approach road
            L = _cum(P); P = P[L <= arm_len + 2]
            arms.append(dict(path=_resample(P[::-1], 3.0), cls=c, len=float(min(length, arm_len))))
    # de-duplicate: the same road traced twice (keep the longer one)
    keep = []
    for a in sorted(arms, key=lambda a: -a["len"]):
        pa = a["path"]                          # the whole arm: mostly on top of one already kept -> the same road
        dup = False
        for b in keep:
            pb = b["path"]
            dd = np.min(np.hypot(pa[:, None, 0] - pb[None, :, 0], pa[:, None, 1] - pb[None, :, 1]), axis=1)
            if np.mean(dd < 7.5) > 0.45: dup = True; break
        if not dup: keep.append(a)
    # dual carriageways: a parallel arm 8-40 m to one side. Driving on the left: inbound is the one on the left
    for a in keep:
        a["partner"] = None
    for i, a in enumerate(keep):
        pa = a["path"]; ca = _cum(pa); s = ca[-1] - min(300.0, ca[-1] * 0.6)
        j = int(np.searchsorted(ca, s)); j = min(max(j, 1), len(pa) - 2)
        pt, tg = pa[j], pa[j + 1] - pa[j - 1]; tg = tg / (np.linalg.norm(tg) + 1e-9)        # inbound direction
        nl = np.array([-tg[1], tg[0]])
        for k2, b in enumerate(keep):
            if k2 == i: continue
            pb = b["path"]; dd = np.hypot(pb[:, 0] - pt[0], pb[:, 1] - pt[1]); m = int(np.argmin(dd))
            if not (8.0 < dd[m] < 40.0): continue
            tb = pb[min(m + 1, len(pb) - 1)] - pb[max(m - 1, 0)]; tb = tb / (np.linalg.norm(tb) + 1e-9)
            if tb @ tg < 0.85: continue
            a["partner"] = k2; a["side"] = float((pb[m] - pt) @ nl)          # > 0: partner on the left
    for a in keep:
        if a["partner"] is None: a["kind"] = "two-way"
        else: a["kind"] = "in" if a["side"] < 0 else "out"         # partner on my right -> I am the left one -> inbound
    return keep


def _interp_path(P, C, s):
    s = np.clip(s, 0, C[-1]); x = np.interp(s, C, P[:, 0]); y = np.interp(s, C, P[:, 1])
    s2 = np.clip(s + 2.0, 0, C[-1]); s1 = np.clip(s - 2.0, 0, C[-1])
    dx = np.interp(s2, C, P[:, 0]) - np.interp(s1, C, P[:, 0]); dy = np.interp(s2, C, P[:, 1]) - np.interp(s1, C, P[:, 1])
    return x, y, np.arctan2(dy, dx)


def keyed(keys, f):
    ks = sorted(keys)
    if f <= ks[0][0]: return ks[0][1]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f <= f1:
            u = (f - f0) / max(1e-9, f1 - f0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return ks[-1][1]


def free_roads(roads, arms, min_len=80.0, clear=22.0):
    """the other main roads in view (not part of an arm): light two-way traffic so the city around is alive"""
    ap = np.concatenate([a["path"] for a in arms]) if arms else np.zeros((0, 2))
    out = []
    for c, lines in roads.items():
        if c not in RANK or c == "tertiary": continue
        for p in lines:
            p = _resample(np.asarray(p, np.float64), 3.0)
            if len(p) < 2 or _cum(p)[-1] < min_len: continue
            if len(ap):
                dd = np.min(np.hypot(p[:, None, 0] - ap[None, ::3, 0], p[:, None, 1] - ap[None, ::3, 1]), axis=1)
                if np.mean(dd < clear) > 0.3: continue
            out.append(dict(path=p, cls=c))
    return out


def simulate(arms, NF, fps=24, fill=((1, 0.2), (100, 0.2), (330, 1.0)), out_rate=((1, 0.5), (330, 1.1)),
             seed=3, v_arr=26.0, v_out=11.0, cycle=7.0, release=3, warm=120, stop_gap=4.0, gap=1.1, free=(), free_rate=((1, 0.25),), scale=1.0):
    """Returns per-record arrays (frame, x, y, ang, kind) for every vehicle on every frame, plus per-frame counts.
    fill: [[frame, share of each inbound lane taken by the queue]]; out_rate: [[frame, vehicles a second per lane]]."""
    rng = np.random.default_rng(seed); dt = 1.0 / fps
    VTL = VT_LEN * scale; LW = LANE_W * scale; gap = gap * scale; stop_gap = stop_gap * scale   # stylised size (trees are big too)
    REC = []; counts = np.zeros(NF, int)
    lanes = []
    for ai, a in enumerate(arms):
        P = a["path"]; C = _cum(P); n = LANES[a["cls"]]
        if a["kind"] in ("in", "two-way"):
            for j in range(n):
                off = (j - (n - 1) / 2) * LW if a["kind"] == "in" else (0.5 + j) * LW      # left of travel
                lanes.append(dict(arm=ai, P=P, C=C, off=off, dir="in", phase=ai % 2))
        if a["kind"] in ("out", "two-way"):
            Pr = P[::-1]; Cr = _cum(Pr)
            for j in range(n):
                off = (j - (n - 1) / 2) * LW if a["kind"] == "out" else (0.5 + j) * LW
                lanes.append(dict(arm=ai, P=Pr, C=Cr, off=off, dir="out", phase=0))
    for fr_ in free:                          # free-flowing roads around: one lane each way
        P = fr_["path"]
        for Pd in (P, P[::-1]):
            lanes.append(dict(arm=-1, P=Pd, C=_cum(Pd), off=0.5 * LW * (2 if fr_["cls"] == "major" else 1), dir="out", phase=0, free=True))
    for ln in lanes:
        ln.update(q=[], dep=[], arr=[], next_out=0.0)
    vid = 0
    for f in range(1 - warm, NF + 1):
        t = f / fps
        for ln in lanes:
            P, C, L = ln["P"], ln["C"], ln["C"][-1]
            if ln["dir"] == "out":
                # free-flowing traffic leaving the junction
                if t >= ln["next_out"]:
                    k = rng.choice(5, p=VT_P); ln["arr"].append([vid, k, 0.0, rng.normal(0, 0.35 * scale) if k == 0 else 0.0]); vid += 1
                    ln["next_out"] = t + rng.exponential(1.0 / max(0.05, keyed(free_rate if ln.get("free") else out_rate, f)))
                for v in ln["arr"]: v[2] += v_out * dt
                ln["arr"] = [v for v in ln["arr"] if v[2] < L - 2]
                for v in ln["arr"]:
                    if f >= 1: REC.append((f, ln, v[2], v[1], v[3], v[0]))
                continue
            # inbound: the queue (front first), arrivals heading for the tail, departures through the stop line
            tail_target = L - stop_gap - keyed(fill, max(f, 1)) * (L - stop_gap)
            # signal: every 'cycle' seconds this lane's phase lets 'release' vehicles go
            ph = (t / cycle) % 2.0
            if int(ph) == ln["phase"] and (t % cycle) < dt and ln["q"]:
                for _ in range(min(release, len(ln["q"]))):
                    v = ln["q"].pop(0); ln["dep"].append(v)
            # slots: packed from the stop line back, in queue order (queue + arrivals)
            pos = L - stop_gap
            for v in ln["q"] + ln["arr"]:
                ln_ = VTL[v[1]]; v[4] = pos - ln_ / 2; pos -= ln_ + gap
            tail = pos
            # new arrivals while the queue (with what is on its way) has not reached the target tail
            while tail > tail_target and tail > 8:
                k = rng.choice(5, p=VT_P); ln_ = VTL[k]
                slot = tail - ln_ / 2
                start = max(0.0, slot - rng.uniform(80, 200))
                ln["arr"].append([vid, k, start, rng.normal(0, 0.35 * scale) if k == 0 else 0.0, slot]); vid += 1
                tail -= ln_ + gap
            # move: arrivals run in fast and settle into their slot; queued vehicles creep up to theirs
            for v in ln["arr"]:
                v[2] = min(v[4], v[2] + v_arr * dt) if v[4] - v[2] > 25 else v[2] + (v[4] - v[2]) * 0.16
            arrived = [v for v in ln["arr"] if v[4] - v[2] < 0.6]
            for v in arrived: ln["arr"].remove(v); ln["q"].append(v)
            for i_, v in enumerate(ln["q"]):
                # the creep reaches vehicles further back a little later
                if v[4] > v[2]: v[2] += min(v[4] - v[2], (v[4] - v[2]) * 0.10 + 0.25) if (t * 4 + i_ * 0.07) % 1 > 0.0 else 0
            for v in ln["dep"]: v[2] += 7.5 * dt
            ln["dep"] = [v for v in ln["dep"] if v[2] < L + 40]
            if f >= 1:
                for v in ln["q"] + ln["arr"] + ln["dep"]: REC.append((f, ln, v[2], v[1], v[3], v[0]))
    # positions
    fr = np.array([r[0] for r in REC], np.int32); kind = np.array([r[3] for r in REC], np.int8); vids = np.array([r[5] for r in REC], np.int64)
    x = np.zeros(len(REC)); y = np.zeros(len(REC)); ang = np.zeros(len(REC))
    by_lane = {}
    for i, r in enumerate(REC): by_lane.setdefault(id(r[1]), (r[1], []))[1].append(i)
    for ln, idx in by_lane.values():
        idx = np.array(idx); s = np.array([REC[i][2] for i in idx]); jit = np.array([REC[i][4] for i in idx])
        L = ln["C"][-1]
        xx, yy, aa = _interp_path(ln["P"], ln["C"], np.minimum(s, L))
        over = np.maximum(s - L, 0)                    # departures run on straight through the junction box
        xx += np.cos(aa) * over; yy += np.sin(aa) * over
        nx, ny = -np.sin(aa), np.cos(aa)
        x[idx] = xx + nx * (ln["off"] + jit); y[idx] = yy + ny * (ln["off"] + jit); ang[idx] = aa
    np.add.at(counts, fr - 1, 1)
    return dict(frame=fr, x=x.astype(np.float32), y=y.astype(np.float32), ang=ang.astype(np.float32), kind=kind, vid=vids, counts=counts)


if __name__ == "__main__":
    import sys, json, cv2
    D = np.load(sys.argv[1])
    def unpack(k):
        P_, N_ = D[k + "_pts"], D[k + "_n"]; o = np.concatenate([[0], np.cumsum(N_)]); return [P_[o[i]:o[i + 1]].astype(np.float64) for i in range(len(N_))]
    roads = {c: unpack("road_" + c) for c in ("major", "primary", "secondary")}
    arms = trace_arms(roads)
    for a in arms: print(a["cls"], a["kind"], "len %.0f" % a["len"], "partner", a["partner"])
    sim = simulate(arms, 360)
    print("records", len(sim["frame"]), "vehicles on frame 1/180/360:", sim["counts"][0], sim["counts"][179], sim["counts"][359])
    S = 0.55; W = 1600; img = np.full((W, W, 3), 245, np.uint8); cxy = lambda x, y: (int(W / 2 + x * S), int(W / 2 - y * S))
    for c, lines in roads.items():
        for p in lines:
            cv2.polylines(img, [np.array([cxy(*q) for q in p], np.int32)], False, (200, 200, 200), 3)
    for a in arms:
        col = {"in": (60, 160, 60), "out": (160, 120, 60), "two-way": (60, 120, 200)}[a["kind"]]
        cv2.polylines(img, [np.array([cxy(*q) for q in a["path"]], np.int32)], False, col, 2)
    for fsel, col in ((360, (40, 40, 210)),):
        m = sim["frame"] == fsel
        for x_, y_ in zip(sim["x"][m], sim["y"][m]): cv2.circle(img, cxy(x_, y_), 1, col, -1)
    cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else "traffic_check.png", img)
