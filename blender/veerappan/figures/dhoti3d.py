"""Men in a long dhoti or lungi, walking on 2 real legs under real cloth (PC, 25 Dec 2026). Use it instead of walk3d for these 3: elder-white-dhoti, man-dhoti, man-lungi.
    import people3d as PP, dhoti3d as DH
    f = PP.person("ACV_man", "elder-white-dhoti", height=1.68); PP.look(f, "gold"); PP.rope(f)      before walk(), as with walk3d
    DH.walk(f, start=(0, 0), frames=(1, 240), phase=.3, speed=.55, ground=gz, path=PX)                the same words as walk3d.walk
How: from the shirt's hem up it is the detailed model. Below it: cloth from dhoti_sim.py (24 poses, kept in the Library folder as <kind>_walk_v2.npz; v2 = over the human walk of gait_human.py), 2 shins, and the model's own flat foot, twice.
The hips turn and tip, the chest turns the other way, the weight goes from foot to foot, the head stays calmer."""
import bpy, bmesh, os, math
import numpy as np
import people3d as PP, walk3d as W
ease = W.ease; KINDS = ("elder-white-dhoti", "man-dhoti", "man-lungi")
CUT = {"elder-white-dhoti": .447, "man-dhoti": .436, "man-lungi": .436}      # the shirt's hem
_src, _P = {}, {}


def sim(kind): return np.load(os.path.join(os.environ.get("DH_SIM", PP.LIB), kind + "_walk_v2.npz"))
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(np.float64)


def build(kind, me):
    """the new mesh in 1 piece: points marked 0 upper body, 1 cloth, 2/3 shin left/right, 4/5 foot left/right"""
    if kind in _src: return _src[kind]
    Z = sim(kind); C0 = Z["cloth"][0]; R, S = int(Z["rings"]), int(Z["seg"]); M = W.MEN[kind]; fk = str(Z["foot"]); src = W.ready(kind, me, True); src = src.copy(); b = bmesh.new(); b.from_mesh(src); cut = CUT[kind]; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), dist=1e-6); b.to_mesh(src); b.free(); a = co(src); n = len(a); cl, lg = np.empty(n, np.float32), np.empty(n, np.float32); src.attributes["cloth"].data.foreach_get("value", cl); src.attributes["leg"].data.foreach_get("value", lg)
    zone = (a[:, 2] > cut) & (a[:, 2] < cut + .035) & (np.abs(a[:, 0]) < .10); y = a[zone, 1]; mid = (np.percentile(y, 4) + np.percentile(y, 96)) / 2 if zone.sum() > 50 else M["L"]["hip"][1]; xm = float(np.median([np.percentile(a[zone, 0], 2), np.percentile(a[zone, 0], 98)]))
    c = W.colour(src); e2 = np.empty(len(src.edges) * 2, np.int32); src.edges.foreach_get("vertices", e2); skin = W.spread(((1 - c.min(1) / (c.max(1) + 1e-4) > .30) & (c.mean(1) > .07)).astype(float), e2.reshape(-1, 2), 6) > .30; arm = skin & (np.abs(a[:, 0] - xm) > .088) & (a[:, 2] > .33); keep = (a[:, 2] > cut - 1e-5) | arm; F = M[fk]; A = np.array(F["ankle"]); foot = (cl < .5) & (lg == (0 if fk == "L" else 1)) & (a[:, 2] < A[2] + .055) & (np.abs(a[:, 1] - A[1]) < .14)
    b = bmesh.new(); b.from_mesh(src); b.verts.ensure_lookup_table(); part = b.verts.layers.int.new("part"); shirt = b.verts.layers.float.new("shirt"); uv = b.loops.layers.uv.active; own = 4 if fk == "L" else 5
    for v in b.verts: v[shirt] = float(keep[v.index] and not skin[v.index] and cut - 1e-4 < a[v.index, 2] < cut + .055)
    for v in b.verts: v[part] = 0 if keep[v.index] else own      # before anything is deleted: the numbers change then
    bmesh.ops.delete(b, geom=[f for f in b.faces if not (all(keep[v.index] for v in f.verts) or all(foot[v.index] for v in f.verts))], context="FACES")
    b.verts.ensure_lookup_table(); ff = [f for f in b.faces if all(v[part] >= 4 for v in f.verts)]; d = bmesh.ops.duplicate(b, geom=ff + list({v for f in ff for v in f.verts}) + list({e for f in ff for e in f.edges})); other = 5 if fk == "L" else 4; dv = [g for g in d["geom"] if isinstance(g, bmesh.types.BMVert)]; df = [g for g in d["geom"] if isinstance(g, bmesh.types.BMFace)]
    for v in dv: v[part] = other; v.co.x = 2 * A[0] - v.co.x      # the other foot is this one in the mirror
    bmesh.ops.reverse_faces(b, faces=df); im = next(q.image for q in me.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); us = np.array([l[uv].uv[:] for f in ff for l in f.loops if .03 < l.vert.co.z < .10]); cs = px[np.clip((us[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((us[:, 0] % 1 * w).astype(int), 0, w - 1), :3]; sat = 1 - cs.min(1) / (cs.max(1) + 1e-4); lu = cs.mean(1); ok = np.where((sat > .30) & (lu > .10) & (lu < .5))[0]; ok = ok if len(ok) else np.arange(len(us)); skin = us[ok[np.argsort(lu[ok])[len(ok) // 2]]]; print("DHOTI skin", px[int(skin[1] % 1 * h) % h, int(skin[0] % 1 * w) % w, :3], "from", len(ok), "cloth", np.median(W.colour(src)[(cl > .5) & (a[:, 2] < cut - .05) & (a[:, 2] > .15)], 0))
    g = [b.verts.new(c) for c in C0]
    for v in g: v[part] = 1
    for j in range(R - 1):
        for i in range(S): f = b.faces.new((g[j * S + i], g[j * S + (i + 1) % S], g[(j + 1) * S + (i + 1) % S], g[(j + 1) * S + i])); f.material_index = 1; f.smooth = True
    for sd, pt in (("L", 2), ("R", 3)):
        rg = []
        for z, r in Z["sh"][2:]: q = [b.verts.new((r * .93 * math.cos(6.2832 * i / 20), r * 1.02 * math.sin(6.2832 * i / 20), z)) for i in range(20)]; rg.append(q)
        for q in rg:
            for v in q: v[part] = pt
        for j in range(len(rg) - 1):
            for i in range(20):
                f = b.faces.new((rg[j][i], rg[j][(i + 1) % 20], rg[j + 1][(i + 1) % 20], rg[j + 1][i])); f.material_index = 2; f.smooth = True
                for l in f.loops: l[uv].uv = skin
    for nf in (b.verts.layers.float.get("noface"),):
        for v in b.verts:
            if nf is not None and v[part] > 0: v[nf] = 0      # new points must not take over old marks: this one paints them dark
    b.normal_update(); out = bpy.data.meshes.new(f"DH_{kind}"); ix = [f.material_index for f in b.faces]; b.to_mesh(out); b.free(); out.materials.clear()
    for m in (me.materials[0],) * 3: out.materials.append(m)
    out.polygons.foreach_set("material_index", ix); out.update()      # after the list: clear() sets them all to 0
    out["mid"] = float(mid); out["xm"] = xm; _src[kind] = out; print("DHOTI", kind, "hem y %.3f x %.3f" % (mid, xm), "points", len(out.vertices), "foot faces", len(ff)); return out


def upper(P, g, mid, xm, M, arms):
    """hips, belly, chest, head: each turns a little in its own way"""
    z = P[:, 2]; c = ease(.50, .74, z); h = ease(.835, .90, z); yaw = g["yaw"] * (1 - c) + g["chest"] * c * (1 - .75 * h); tip = g["tip"] * (1 - ease(.46, .60, z)) + g["lean"] * c * (1 - .5 * h); T = P.copy(); x, y, w = P[:, 0] - xm, P[:, 1] - mid, z - .50
    x, w = x * np.cos(tip) + w * np.sin(tip), w * np.cos(tip) - x * np.sin(tip); y, w = y * math.cos(g["nod"]) - w * math.sin(-g["nod"]) * -1, w; T[:, 0] = x * np.cos(yaw) - y * np.sin(yaw) + g["sway"] * (1 - .35 * h) + xm; T[:, 1] = x * np.sin(yaw) + y * np.cos(yaw) + mid + g.get("surge", 0); T[:, 2] = w + .50 + g["bob"]
    for wa, (top, sd, _, sw, frozen) in zip(arms, M["arms"]): t = np.array(top); T[:, 1:] = t[1:] + W.turn(T[:, 1:] - t[1:], math.radians(sw) * (sd * g["arm"] - frozen) * wa)
    return T


def poses(kind, src):
    if kind in _P: return _P[kind]
    Z = sim(kind); C, J, pitch, body = Z["cloth"], Z["joints"], Z["pitch"], Z["body"]; M = W.MEN[kind]; mid, xm = src["mid"], src["xm"]; a = co(src); n = len(a); part = np.empty(n, np.int32); src.attributes["part"].data.foreach_get("value", part); fk = str(Z["foot"]); F = M[fk]; A = np.array(F["ankle"]); off = np.array([xm, mid, 0]); up = a[part == 0]; E = np.empty(len(src.edges) * 2, np.int32); src.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); arms = []
    for _, sd, at, _, _ in M["arms"]: w = ease(at, at + .018, a[:, 0] * sd) * ease(.74, .60, a[:, 2]) * (part == 0); arms.append(W.spread(w, E, 4)[part == 0])
    out = []; G = []
    for i in range(W.POSES):
        g = dict(zip(("sway", "bob", "yaw", "tip", "chest", "lean", "nod", "surge"), (float(v) for v in body[i]))); g["arm"] = math.cos(2 * math.pi * (i / W.POSES - .02)); G.append(g); Q = a.copy(); Q[part == 0] = upper(up, g, mid, xm, M, arms); Q[part == 1] = C[i] + off
        for k, (sh, ft, nm) in enumerate(((2, 4, "L"), (3, 5, "R"))):
            h, kn, an = J[i, k]; s = a[part == sh]; d = (kn - an) / np.linalg.norm(kn - an); f = np.array([0, 1, 0]) - d * d[1]; f /= np.linalg.norm(f); r = np.cross(f, d); Q[part == sh] = kn + off + s[:, :1] * r + s[:, 1:2] * f + s[:, 2:] * d
            q = a[part == ft]; yz = W.turn(q[:, 1:] - A[1:], -math.radians(pitch[i, k] - F["pitch"])); t = np.clip((q[:, 2] - A[2] - .005) / .05, 0, 1)[:, None]; sq = np.column_stack([q[:, 0] - A[0] + an[0], yz + an[1:]]); on = an + (q[:, 0] - A[0])[:, None] * r + (q[:, 1] - A[1])[:, None] * f + (q[:, 2] - A[2])[:, None] * d; Q[part == ft] = sq * (1 - t) + on * t + off      # the ankle: from the foot into the shin
        Q[:, 2] = np.where((Q[:, 2] < 0) & (part >= 4), Q[:, 2] * .1, Q[:, 2]); out.append(Q)
    sv = np.empty(n, np.float32); src.attributes["shirt"].data.foreach_get("value", sv); sh_ = np.where((sv > .5) & (part == 0))[0]; ci = np.where(part == 1)[0]; R, S = int(Z["rings"]), int(Z["seg"])
    for i, Q in enumerate(out):      # the cloth stays outside the heels and the calves
        c = Q[ci]
        for rnd in range(2):
            for k in range(2):
                kn, an = J[i, k, 1] + off, J[i, k, 2] + off; d = (kn - an) / np.linalg.norm(kn - an); f = np.array([0, 1, 0]) - d * d[1]; f /= np.linalg.norm(f); o = an - d * .045 - f * .010; ln = .20; t = np.clip((c - o) @ d, 0, ln); v = c - o - t[:, None] * d; dist = np.linalg.norm(v, axis=1); rad = .042 - .008 * t / ln; near = dist < rad; c[near] += v[near] / np.maximum(dist[near], 1e-5)[:, None] * (rad[near] - dist[near])[:, None]
            g = c.reshape(R, S, 3); a1 = (np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 2; b1 = a1.copy(); b1[1:-1] = (g[:-2] + g[2:]) / 2; c = (.5 * g + .25 * a1 + .25 * b1).reshape(-1, 3) if rnd == 0 else c
        s = Q[sh_]; m0 = (s[:, :2].min(0) + s[:, :2].max(0)) / 2; an_ = np.arctan2(s[:, 1] - m0[1], s[:, 0] - m0[0]); rr = np.hypot(*(s[:, :2] - m0).T); bn = ((an_ + math.pi) / (2 * math.pi) * 40).astype(int) % 40; Rr = np.array([np.percentile(rr[bn == q], 60) if (bn == q).sum() > 8 else np.nan for q in range(40)]); ok_ = ~np.isnan(Rr); x_ = np.arange(40); Rr = np.interp(x_, np.r_[x_[ok_] - 40, x_[ok_], x_[ok_] + 40], np.tile(Rr[ok_], 3)); Rr = (Rr + np.roll(Rr, 1) + np.roll(Rr, -1)) / 3
        v = c[:, :2] - m0; r_ = np.hypot(*v.T); at_ = (np.arctan2(v[:, 1], v[:, 0]) + math.pi) / (2 * math.pi) * 40 - .5; lim = .90 * np.interp(at_ % 40, np.r_[x_, 40], np.r_[Rr, Rr[0]]); zc = CUT[kind] + G[i]["bob"]; w_ = ease(zc - .040, zc + .002, c[:, 2]); new_ = r_ - w_ * np.clip(r_ - lim, 0, None); c[:, :2] = m0 + v * (new_ / np.maximum(r_, 1e-6))[:, None]      # under the shirt the cloth stays inside the shirt
        Q[ci] = c
    _P[kind] = (np.array(out, np.float32), G); return _P[kind]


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


def walk(root, start=None, frames=(1, 48), phase=0.0, speed=.55, ground=None, sink=.012, path=None):
    """as walk3d.walk; the step's length is fixed by the cloth, so a slower man simply takes slower steps"""
    kind, H = root["kind"], root["height"]; assert kind in KINDS, kind; Z = sim(kind); D = float(Z["stride"]); o = next(c for c in root.children if c.name.endswith("_body")); twins = [c for c in root.children if c.name.endswith("_mirror")]; look = o.material_slots[0].material; tm = [c.material_slots[0].material for c in twins]; src = build(kind, o.data); P, G = poses(kind, src); mid, xm = src["mid"], src["xm"]; old = W.MEN[kind], W.ready, W.bake, W.bones, W.body_move; lane = float(abs(Z["joints"][0, 0, 2, 0]))
    W.MEN[kind] = dict(old[0], stride=D, L=dict(old[0]["L"], hip=(-.05 + xm, mid, .5), ankle=(-lane + xm, mid, .046)), R=dict(old[0]["R"], hip=(.05 + xm, mid, .5), ankle=(lane + xm, mid, .046))); W.ready = lambda k, m, c: src; W.bake = lambda *a: P; W.bones = lambda *a: [dict(g, low=0) for g in G]; W.body_move = lambda q, b, M: upper(np.asarray(q, float), b, mid, xm, dict(arms=()), [])
    try: v = W.walk(root, start=start, frames=frames, phase=phase, cycle=D * H * 24 / speed, way="dhoti", stride=D, ground=ground, sink=sink, path=path)
    finally: W.MEN[kind], W.ready, W.bake, W.bones, W.body_move = old
    ms = [look, cloth_material(look, tuple(float(x) for x in Z["colour"])), look]
    for ob, mats in [(o, ms)] + [(c, [t] * 3) for c, t in zip(twins, tm)]:
        for sl, m in zip(ob.material_slots, mats): sl.link = "OBJECT"; sl.material = m
    return v


def stand(root, pose=8):
    """the same body standing: 1 pose of the walk in which both feet are nearly side by side"""
    kind = root["kind"]; o = next(c for c in root.children if c.name.endswith("_body")); look = o.material_slots[0].material; src = build(kind, o.data); P, _ = poses(kind, src); me = src.copy(); me.vertices.foreach_set("co", P[pose].ravel()); me.update(); o.data = me; Z = sim(kind)
    for sl, m in zip(o.material_slots, [look, cloth_material(look, tuple(float(x) for x in Z["colour"])), look]): sl.link = "OBJECT"; sl.material = m
    return o
