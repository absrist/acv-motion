"""Men in a long dhoti or lungi, walking on 2 real legs under real cloth (PC, 25 Dec 2026). Use it instead of walk3d for these 3: elder-white-dhoti, man-dhoti, man-lungi.
    import people3d as PP, dhoti3d as DH
    f = PP.person("ACV_man", "elder-white-dhoti", height=1.68); PP.look(f, "gold"); PP.rope(f)      before walk(), as with walk3d
    DH.walk(f, start=(0, 0), frames=(1, 240), phase=.3, speed=.55, ground=gz, path=PX)                the same words as walk3d.walk
Quicker than .92 m/s he takes the longer step of <kind>_walk-fast_v1.npz (stride .64, more cloth at the hem), so his feet don't patter.
How: from the shirt's hem up it is the detailed model. Below it: cloth from dhoti_sim.py (24 poses, kept in the Library folder as <kind>_walk_v2.npz; v2 = over the human walk of gait_human.py), 2 shins, and the model's own flat foot, twice.
The hips turn and tip, the chest turns the other way, the weight goes from foot to foot, the head stays calmer."""
import bpy, bmesh, os, math
import numpy as np
import people3d as PP, walk3d as W
ease = W.ease; KINDS = ("elder-white-dhoti", "man-dhoti", "man-lungi")
CUT = {"elder-white-dhoti": .447, "man-dhoti": .436, "man-lungi": .436}      # the shirt's hem
TRIM = {"elder-white-dhoti": .012, "man-dhoti": .001, "man-lungi": -.007}      # where the model's own foot is cut flat, above the ankle joint: over it there are only scraps of the old cloth (28 Dec 2026)
_src, _P = {}, {}
_now = ["v2"]      # which simulation: "v2" (slow, up to .92 m/s) or "fast"
def file(kind, which): return os.path.join(os.environ.get("DH_SIM", PP.LIB), kind + ("_walk_v2.npz" if which == "v2" else "_walk-fast_v1.npz"))


def sim(kind): return np.load(file(kind, _now[0]))
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(np.float64)


def build(kind, me):
    """the new mesh in 1 piece: points marked 0 upper body, 1 cloth, 2/3 shin left/right, 4/5 foot left/right, 6/7 ankle left/right"""
    if (kind, _now[0]) in _src: return _src[kind, _now[0]]
    Z = sim(kind); C0 = Z["cloth"][0]; R, S = int(Z["rings"]), int(Z["seg"]); M = W.MEN[kind]; fk = str(Z["foot"]); src = W.ready(kind, me, True); src = src.copy(); b = bmesh.new(); b.from_mesh(src); cut = CUT[kind]; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), dist=1e-6); b.to_mesh(src); b.free(); a = co(src); n = len(a); cl, lg = np.empty(n, np.float32), np.empty(n, np.float32); src.attributes["cloth"].data.foreach_get("value", cl); src.attributes["leg"].data.foreach_get("value", lg)
    zone = (a[:, 2] > cut) & (a[:, 2] < cut + .035) & (np.abs(a[:, 0]) < .10); y = a[zone, 1]; mid = (np.percentile(y, 4) + np.percentile(y, 96)) / 2 if zone.sum() > 50 else M["L"]["hip"][1]; xm = float(np.median([np.percentile(a[zone, 0], 2), np.percentile(a[zone, 0], 98)]))
    c = W.colour(src); e2 = np.empty(len(src.edges) * 2, np.int32); src.edges.foreach_get("vertices", e2); skin = W.spread(((1 - c.min(1) / (c.max(1) + 1e-4) > .30) & (c.mean(1) > .07)).astype(float), e2.reshape(-1, 2), 6) > .30; arm = skin & (np.abs(a[:, 0] - xm) > .088) & (a[:, 2] > .33); keep = (a[:, 2] > cut - 1e-5) | arm; F = M[fk]; A = np.array(F["ankle"]); foot = (cl < .5) & (lg == (0 if fk == "L" else 1)) & (a[:, 2] < A[2] + .055) & (np.abs(a[:, 1] - A[1]) < .14)
    b = bmesh.new(); b.from_mesh(src); [b.verts.layers.float_vector.new(k) for k in ("skincol", "colA", "colB")]; b.verts.layers.int.new("part"); b.verts.layers.float.new("shirt"); b.verts.ensure_lookup_table(); sk, cA, cB = (b.verts.layers.float_vector[k] for k in ("skincol", "colA", "colB")); part = b.verts.layers.int["part"]; shirt = b.verts.layers.float["shirt"];      # all layers first: a new layer makes old points invalid
    uv = b.loops.layers.uv.active; own = 4 if fk == "L" else 5
    for v in b.verts: v[shirt] = float(keep[v.index] and not skin[v.index] and cut - 1e-4 < a[v.index, 2] < cut + .055)
    for v in b.verts: v[part] = 0 if keep[v.index] else own      # before anything is deleted: the numbers change then
    bmesh.ops.delete(b, geom=[f for f in b.faces if not (all(keep[v.index] for v in f.verts) or all(foot[v.index] for v in f.verts))], context="FACES")
    b.verts.ensure_lookup_table(); zc = A[2] + TRIM[kind]; c0, RA, main, medge = clean_foot(b, uv, part, own, zc); ff = [f for f in b.faces if all(v[part] >= 4 for v in f.verts)]; im = next(q.image for q in me.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4);
    for v in main: v[sk] = lin(np.median([px[int(l[uv].uv[1] % 1 * h) % h, int(l[uv].uv[0] % 1 * w) % w, :3] for l in v.link_loops], 0)).tolist()
    ec = np.array([v[sk][:] for v in main]); ea = np.array([math.atan2(v.co.y - c0[1], v.co.x - c0[0]) for v in main]); d = bmesh.ops.duplicate(b, geom=ff + list({v for f in ff for v in f.verts}) + list({e for f in ff for e in f.edges})); other = 5 if fk == "L" else 4; dv = [g for g in d["geom"] if isinstance(g, bmesh.types.BMVert)]; df = [g for g in d["geom"] if isinstance(g, bmesh.types.BMFace)]
    for v in dv: v[part] = other; v.co.x = 2 * A[0] - v.co.x      # the other foot is this one in the mirror
    bmesh.ops.reverse_faces(b, faces=df); us = np.array([l[uv].uv[:] for f in ff for l in f.loops if .03 < l.vert.co.z < .10]); cs = px[np.clip((us[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((us[:, 0] % 1 * w).astype(int), 0, w - 1), :3]; sat = 1 - cs.min(1) / (cs.max(1) + 1e-4); lu = cs.mean(1); ok = np.where((sat > .30) & (lu > .10) & (lu < .5))[0]; ok = ok if len(ok) else np.arange(len(us)); skin = us[ok[np.argsort(lu[ok])[len(ok) // 2]]]; print("DHOTI skin", px[int(skin[1] % 1 * h) % h, int(skin[0] % 1 * w) % w, :3], "from", len(ok), "cloth", np.median(W.colour(src)[(cl > .5) & (a[:, 2] < cut - .05) & (a[:, 2] > .15)], 0))
    tone = lin(px[int(skin[1] % 1 * h) % h, int(skin[0] % 1 * w) % w, :3].astype(float))
    g = [b.verts.new(c) for c in C0]
    for v in g: v[part] = 1
    for j in range(R - 1):
        for i in range(S): f = b.faces.new((g[j * S + i], g[j * S + (i + 1) % S], g[(j + 1) * S + (i + 1) % S], g[(j + 1) * S + i])); f.material_index = 1; f.smooth = True
    for sd, pt in (("L", 2), ("R", 3)):
        rg = []
        for z, r in Z["sh"][2:6]: q = [b.verts.new((r * .93 * math.cos(6.2832 * i / 20), r * 1.02 * math.sin(6.2832 * i / 20), z)) for i in range(20)]; rg.append(q)
        for q in rg:
            for v in q: v[part] = pt; v[sk] = tone.tolist()
        for j in range(len(rg) - 1):
            for i in range(20):
                f = b.faces.new((rg[j][i], rg[j][(i + 1) % 20], rg[j + 1][(i + 1) % 20], rg[j + 1][i])); f.material_index = 2; f.smooth = True
                for l in f.loops: l[uv].uv = skin
    for sd, pt in (("L", 6), ("R", 7)):      # the ankle: from the foot's own outline over 6 rings into the shin, 1 closed skin, and the colour runs over from one to the other
        mine = sd == fk; rg = []; fxc = c0[0] if mine else 2 * A[0] - c0[0]; edge = medge if mine else [d["edge_map"][e] for e in medge]
        for j in range(1, 7):
            q = []
            for i in range(20):
                t = 6.2832 * i / 20; m = i if mine else (10 - i) % 20; near = np.abs((ea - 6.2832 * m / 20 + math.pi) % (2 * math.pi) - math.pi) < .35; x = fxc + RA[m] * math.cos(t); y = c0[1] + RA[m] * math.sin(t); v = b.verts.new((x, y, zc + j * .008)); v[part] = pt; v[cA] = (x, y, zc); v[cB] = (math.cos(t), math.sin(t), j / 6); k = j / 6 * j / 6 * (3 - 2 * j / 6); v[sk] = ((np.median(ec[near], 0) if near.any() else tone) * (1 - k) + tone * k).tolist(); q.append(v)
            rg.append(q)
        for j in range(5):
            for i in range(20): b.faces.new((rg[j][i], rg[j][(i + 1) % 20], rg[j + 1][(i + 1) % 20], rg[j + 1][i]))
        b.edges.ensure_lookup_table(); low = [b.edges.get((rg[0][i], rg[0][(i + 1) % 20])) for i in range(20)]; nf_ = bmesh.ops.bridge_loops(b, edges=list(edge) + low)["faces"]; b.normal_update()
        for f in nf_:
            m = f.calc_center_median(); n_ = f.normal
            if n_.x * (m.x - fxc) + n_.y * (m.y - c0[1]) < 0: f.normal_flip()
        for f in list(nf_) + [f for q in rg for v in q for f in v.link_faces]:
            f.material_index = 2; f.smooth = True
            for l in f.loops: l[uv].uv = skin
    for nf in (b.verts.layers.float.get("noface"),):
        for v in b.verts:
            if nf is not None and v[part] > 0: v[nf] = 0      # new points must not take over old marks: this one paints them dark
    b.normal_update(); out = bpy.data.meshes.new(f"DH_{kind}"); ix = [f.material_index for f in b.faces]; b.to_mesh(out); b.free(); out.materials.clear()
    for m in (me.materials[0],) * 3: out.materials.append(m)
    out.polygons.foreach_set("material_index", ix); out.update()      # after the list: clear() sets them all to 0
    out["mid"] = float(mid); out["xm"] = xm; out["footx"] = float(c0[0]); _src[kind, _now[0]] = out; print("DHOTI", kind, "hem y %.3f x %.3f" % (mid, xm), "points", len(out.vertices), "foot faces", len(ff)); return out


def clean_foot(b, uv, part, own, zc):
    """the model's own foot: cut flat at zc, small holes closed. Gives back the outline of the ankle there: centre and 20 radii"""
    ff = [f for f in b.faces if all(v[part] >= 4 for v in f.verts)]; r = bmesh.ops.bisect_plane(b, geom=ff + list({v for f in ff for v in f.verts}) + list({e for f in ff for e in f.edges}), plane_co=(0, 0, zc), plane_no=(0, 0, 1), dist=1e-6, clear_outer=True); ring = {e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)}
    for e in ring:
        for v in e.verts: v[part] = own
    left, best = set(ring), []
    while left:      # the longest closed line is the ankle; the rest are bits
        q = [left.pop()]; part_ = [q[0]]
        while q:
            e = q.pop()
            for v in e.verts:
                for n in v.link_edges:
                    if n in left: left.discard(n); q.append(n); part_.append(n)
        best = max(best, part_, key=lambda es: sum(x.calc_length() for x in es))
    main = {v for e in best for v in e.verts}; seen, q = set(main), list(main)
    while q:      # what doesn't hang on the ankle goes
        for e in q.pop().link_edges:
            for v in e.verts:
                if v not in seen: seen.add(v); q.append(v)
    bmesh.ops.delete(b, geom=[v for v in b.verts if v[part] >= 4 and v not in seen], context="VERTS"); hole = [e for e in {e for v in seen for e in v.link_edges} if e.is_boundary and e not in ring]; new = bmesh.ops.holes_fill(b, edges=hole, sides=0)["faces"] if hole else []
    for f in new:
        f.smooth = True
        for l in f.loops: o = next((x for x in l.vert.link_loops if x.face not in new), None); l[uv].uv = o[uv].uv if o else l[uv].uv
    P = np.array([v.co for v in main]); c0 = (P.min(0) + P.max(0)) / 2; d = P[:, :2] - c0[:2]; an, ra = np.arctan2(d[:, 1], d[:, 0]), np.hypot(*d.T); R = []
    for i in range(20): w = np.abs((an - i * math.pi / 10 + math.pi) % (2 * math.pi) - math.pi); R.append(ra[w < .16].max() if (w < .16).any() else ra[w.argmin()])
    R = np.array(R); R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4; print("DHOTI ankle at %.3f: %d points, %s, holes closed %d, wide %.3f long %.3f" % (zc, len(main), "a closed line" if all(sum(e in best for e in v.link_edges) == 2 for v in main) else "OPEN LINE: choose another height in TRIM", len(new), R[0] + R[10], R[5] + R[15])); return c0, R, main, best


def upper(P, g, mid, xm, M, arms):
    """hips, belly, chest, head: each turns a little in its own way"""
    z = P[:, 2]; c = ease(.50, .74, z); h = ease(.835, .90, z); yaw = g["yaw"] * (1 - c) + g["chest"] * c * (1 - .75 * h); tip = g["tip"] * (1 - ease(.46, .60, z)) + g["lean"] * c * (1 - .5 * h); T = P.copy(); x, y, w = P[:, 0] - xm, P[:, 1] - mid, z - .50
    x, w = x * np.cos(tip) + w * np.sin(tip), w * np.cos(tip) - x * np.sin(tip); y, w = y * math.cos(g["nod"]) - w * math.sin(-g["nod"]) * -1, w; T[:, 0] = x * np.cos(yaw) - y * np.sin(yaw) + g["sway"] * (1 - .35 * h) + xm; T[:, 1] = x * np.sin(yaw) + y * np.cos(yaw) + mid + g.get("surge", 0); T[:, 2] = w + .50 + g["bob"]
    for wa, (top, sd, _, sw, frozen) in zip(arms, M["arms"]): t = np.array(top); T[:, 1:] = t[1:] + W.turn(T[:, 1:] - t[1:], math.radians(sw) * (sd * g["arm"] - frozen) * wa)
    return T


def poses(kind, src):
    if (kind, _now[0]) in _P: return _P[kind, _now[0]]
    Z = sim(kind); C, J, pitch, body = Z["cloth"], Z["joints"], Z["pitch"], Z["body"]; M = W.MEN[kind]; mid, xm = src["mid"], src["xm"]; a = co(src); n = len(a); part = np.empty(n, np.int32); src.attributes["part"].data.foreach_get("value", part); fk = str(Z["foot"]); F = M[fk]; A = np.array(F["ankle"]); off = np.array([xm, mid, 0]); up = a[part == 0]; E = np.empty(len(src.edges) * 2, np.int32); src.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); arms = []
    for _, sd, at, _, _ in M["arms"]: w = ease(at, at + .018, a[:, 0] * sd) * ease(.74, .60, a[:, 2]) * (part == 0); arms.append(W.spread(w, E, 4)[part == 0])
    out = []; G = []; vec = lambda nm: (lambda q: (src.attributes[nm].data.foreach_get("vector", q), q.reshape(-1, 3))[1])(np.empty(n * 3, np.float32)).astype(np.float64); cA, cB = vec("colA"), vec("colB")
    for i in range(W.POSES):
        g = dict(zip(("sway", "bob", "yaw", "tip", "chest", "lean", "nod", "surge"), (float(v) for v in body[i]))); g["arm"] = math.cos(2 * math.pi * (i / W.POSES - .02)) * max(1, float(Z["stride"]) / .50); G.append(g); Q = a.copy(); Q[part == 0] = upper(up, g, mid, xm, M, arms); Q[part == 1] = C[i] + off
        for k, (sh, ft, nm) in enumerate(((2, 4, "L"), (3, 5, "R"))):
            h, kn, an = J[i, k]; s = a[part == sh]; d = (kn - an) / np.linalg.norm(kn - an); f = np.array([0, 1, 0]) - d * d[1]; f /= np.linalg.norm(f); r = np.cross(f, d); Q[part == sh] = kn + off + s[:, :1] * r + s[:, 1:2] * f + s[:, 2:] * d
            fx_ = src["footx"] if nm == fk else 2 * A[0] - src["footx"]; q = a[part == ft]; yz = W.turn(q[:, 1:] - A[1:], -math.radians(pitch[i, k] - F["pitch"])); t = np.clip((q[:, 2] - A[2] - .005) / .05, 0, 1)[:, None]; sq = np.column_stack([q[:, 0] - fx_ + an[0], yz + an[1:]]); on = an + (q[:, 0] - fx_)[:, None] * r + (q[:, 1] - A[1])[:, None] * f + (q[:, 2] - A[2])[:, None] * d; Q[part == ft] = sq * (1 - t) + on * t + off      # the ankle: from the foot into the shin
            m_ = part == ft + 2; q = cA[m_]; yz = W.turn(q[:, 1:] - A[1:], -math.radians(pitch[i, k] - F["pitch"])); p0 = np.column_stack([q[:, 0] - fx_ + an[0], yz + an[1:]]); u = cB[m_, 2:]; rg = lambda z, rr: kn + cB[m_, :1] * rr * .93 * r + cB[m_, 1:2] * rr * 1.02 * f + z * d; Q[m_] = p0 * (1 - u) ** 2 + 2 * u * (1 - u) * rg(-.220, .0200) + u ** 2 * rg(-.190, .0205) + off
        Q[:, 2] = np.where((Q[:, 2] < 0) & (part >= 4), Q[:, 2] * .1, Q[:, 2]); out.append(Q)
    sv = np.empty(n, np.float32); src.attributes["shirt"].data.foreach_get("value", sv); hand = np.zeros(n, bool)
    for _, sd, at, _, _ in M["arms"]: hand |= a[:, 0] * sd > at + .004      # shaded skin of the hand counted as shirt: then the cloth's top edge stood out beside it like a square flap (28 Dec 2026)
    sh_ = np.where((sv > .5) & (part == 0) & ~hand)[0]; ci = np.where(part == 1)[0]; R, S = int(Z["rings"]), int(Z["seg"])
    for i, Q in enumerate(out):      # the cloth stays outside the heels and the calves
        c = Q[ci]
        for rnd in range(2):
            for k in range(2):
                kn, an = J[i, k, 1] + off, J[i, k, 2] + off; d = (kn - an) / np.linalg.norm(kn - an); f = np.array([0, 1, 0]) - d * d[1]; f /= np.linalg.norm(f); o = an - d * .045 - f * .010; ln = .20; t = np.clip((c - o) @ d, 0, ln); v = c - o - t[:, None] * d; dist = np.linalg.norm(v, axis=1); rad = .042 - .008 * t / ln; near = dist < rad; c[near] += v[near] / np.maximum(dist[near], 1e-5)[:, None] * (rad[near] - dist[near])[:, None]
            g = c.reshape(R, S, 3); a1 = (np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 2; b1 = a1.copy(); b1[1:-1] = (g[:-2] + g[2:]) / 2; c = (.5 * g + .25 * a1 + .25 * b1).reshape(-1, 3) if rnd == 0 else c
        s = Q[sh_]; m0 = (s[:, :2].min(0) + s[:, :2].max(0)) / 2; an_ = np.arctan2(s[:, 1] - m0[1], s[:, 0] - m0[0]); rr = np.hypot(*(s[:, :2] - m0).T); bn = ((an_ + math.pi) / (2 * math.pi) * 40).astype(int) % 40; Rr = np.array([np.percentile(rr[bn == q], 60) if (bn == q).sum() > 8 else np.nan for q in range(40)]); ok_ = ~np.isnan(Rr); x_ = np.arange(40); Rr = np.interp(x_, np.r_[x_[ok_] - 40, x_[ok_], x_[ok_] + 40], np.tile(Rr[ok_], 3)); Rr = (Rr + np.roll(Rr, 1) + np.roll(Rr, -1)) / 3
        v = c[:, :2] - m0; r_ = np.hypot(*v.T); at_ = (np.arctan2(v[:, 1], v[:, 0]) + math.pi) / (2 * math.pi) * 40 - .5; lim = .90 * np.interp(at_ % 40, np.r_[x_, 40], np.r_[Rr, Rr[0]]); zc = CUT[kind] + G[i]["bob"]; w_ = ease(zc - .040, zc + .002, c[:, 2]); new_ = r_ - w_ * np.clip(r_ - lim, 0, None); c[:, :2] = m0 + v * (new_ / np.maximum(r_, 1e-6))[:, None]      # under the shirt the cloth stays inside the shirt
        lo = np.array([s[bn == q, 2].min() if (bn == q).sum() > 3 else np.nan for q in range(40)]); k_ = ~np.isnan(lo); lo = np.interp(x_, np.r_[x_[k_] - 40, x_[k_], x_[k_] + 40], np.tile(lo[k_], 3)); lo = np.maximum.reduce([lo, np.roll(lo, 1), np.roll(lo, -1), np.full(40, zc)]) + .014; c[:, 2] = np.minimum(c[:, 2], np.interp(at_ % 40, np.r_[x_, 40], np.r_[lo, lo[0]]))      # and it ends just inside the hem, so its top edge can't come through the shirt
        Q[ci] = c
    _P[kind, _now[0]] = (np.array(out, np.float32), G); return _P[kind, _now[0]]


def cloth_material(m, colour):
    """the look's own material, but the picture's colour is replaced by plain cotton: fine weave, a little mud at the hem"""
    q = m.copy(); q.name = m.name + "_cloth"; N, L = q.node_tree.nodes, q.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; L.new(nz.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = -.14; L.new(sp.outputs[2], mu.inputs[2]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.01; mr.inputs[2].default_value = .16; mr.inputs[3].default_value = .62; mr.inputs[4].default_value = 1.0; L.new(mu.outputs[0], mr.inputs[0]); v = N.new("ShaderNodeMix"); v.data_type = "RGBA"; L.new(mr.outputs[0], v.inputs[0]); v.inputs[6].default_value = (.20, .165, .12, 1); v.inputs[7].default_value = (*colour, 1)
    for t in [n for n in N if n.type == "TEX_IMAGE"]:
        for l in list(t.outputs[0].links):
            if l.to_node.type in ("NORMAL_MAP", "SEPARATE_COLOR", "SEPRGB") and l.to_node.type != "SEPARATE_COLOR": L.remove(l); continue
            L.new(v.outputs[2], l.to_socket)
    for l in list(B.inputs["Normal"].links): L.remove(l)
    wv = N.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 160; L.new(tc.outputs["Object"], wv.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .18; bp.inputs["Distance"].default_value = .002; L.new(wv.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); return q


def skin_material(m):
    """the look's own material for shins and ankles: the colour comes from the points (skincol), not from the picture"""
    q = m.copy(); q.name = m.name + "_shin"; N, L = q.node_tree.nodes, q.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); at = N.new("ShaderNodeAttribute"); at.attribute_name = "skincol"
    for t in [n for n in N if n.type == "TEX_IMAGE"]:
        for l in list(t.outputs[0].links):
            if l.to_node.type == "NORMAL_MAP": L.remove(l); continue
            L.new(at.outputs["Color"], l.to_socket)
    for l in list(B.inputs["Normal"].links): L.remove(l)
    return q


def walk(root, start=None, frames=(1, 48), phase=0.0, speed=.55, ground=None, sink=.012, path=None):
    """as walk3d.walk; the step's length is fixed by the cloth, so a slower man simply takes slower steps"""
    kind, H = root["kind"], root["height"]; assert kind in KINDS, kind; _now[0] = "fast" if speed > .92 and os.path.exists(file(kind, "fast")) else "v2"; Z = sim(kind); D = float(Z["stride"]); o = next(c for c in root.children if c.name.endswith("_body")); twins = [c for c in root.children if c.name.endswith("_mirror")]; look = o.material_slots[0].material; tm = [c.material_slots[0].material for c in twins]; src = build(kind, o.data); P, G = poses(kind, src); mid, xm = src["mid"], src["xm"]; old = W.MEN[kind], W.ready, W.bake, W.bones, W.body_move; lane = float(abs(Z["joints"][0, 0, 2, 0]))
    W.MEN[kind] = dict(old[0], stride=D, L=dict(old[0]["L"], hip=(-.05 + xm, mid, .5), ankle=(-lane + xm, mid, .046)), R=dict(old[0]["R"], hip=(.05 + xm, mid, .5), ankle=(lane + xm, mid, .046))); W.ready = lambda k, m, c: src; W.bake = lambda *a: P; W.bones = lambda *a: [dict(g, low=0) for g in G]; W.body_move = lambda q, b, M: upper(np.asarray(q, float), b, mid, xm, dict(arms=()), [])
    try: v = W.walk(root, start=start, frames=frames, phase=phase, cycle=D * H * 24 / speed, way="dhoti", stride=D, ground=ground, sink=sink, path=path)
    finally: W.MEN[kind], W.ready, W.bake, W.bones, W.body_move = old
    ms = [look, cloth_material(look, tuple(float(x) for x in Z["colour"])), skin_material(look)]
    for ob, mats in [(o, ms)] + [(c, [t] * 3) for c, t in zip(twins, tm)]:
        for sl, m in zip(ob.material_slots, mats): sl.link = "OBJECT"; sl.material = m
    return v


def stand(root, pose=8):
    """the same body standing: 1 pose of the walk in which both feet are nearly side by side"""
    _now[0] = "v2"; kind = root["kind"]; o = next(c for c in root.children if c.name.endswith("_body")); look = o.material_slots[0].material; src = build(kind, o.data); P, _ = poses(kind, src); me = src.copy(); me.vertices.foreach_set("co", P[pose].ravel()); me.update(); o.data = me; Z = sim(kind)
    for sl, m in zip(o.material_slots, [look, cloth_material(look, tuple(float(x) for x in Z["colour"])), skin_material(look)]): sl.link = "OBJECT"; sl.material = m
    return o
