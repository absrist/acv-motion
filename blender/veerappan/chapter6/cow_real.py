"""A real-looking Hallikar cow on our own walking rig (PC, 2 Jan 2027; user: "Correct the cattle's faces, a bit more realistic").
The model: a drawing by ChatGPT (side + front) made into 3D with Pixal3D; Library `06 3D/Cattle (ChatGPT + Pixal3D, ours)/hallikar-cow-standing_v1.glb`.
Its joints stand where the bones of cow6.cow() are (knee .43, hock .49), so the walk of cow6 stays exactly as it is:
    from cow_real import real_cow, dress
    me = real_cow()                                   # 1 mesh, legs moved under the bones, its own thin tail taken off
    dress(bpy.data.objects["ACV_cow_0_rig"], me, "white|grey|brown")      # takes the old body, head, horns, hooves of that rig away and puts this one on"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
GLB = "S:/ACViO/Assets/_Channel Assets/Library/06 3D/Cattle (ChatGPT + Pixal3D, ours)/hallikar-cow-standing_v1.glb"; S, DX = 2.0, .222
st = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
RIG = {"f": ([0, .10, .43, .92], [.458, .440, .440, .440]), "h": ([0, .10, .30, .46, .52, .66, .82], [-.578, -.595, -.620, -.643, -.635, -.585, -.545])}      # where the bones of cow6 are: height, x
MOD = {"fL": ([.03, .06, .12, .18, .24, .30], [.095, .075, .079, .085, .085, .088]), "fR": ([.03, .06, .12, .18, .24, .30], [.160, .141, .139, .134, .128, .123]),      # where the legs of the model are (in its own size)
       "hL": ([.03, .06, .12, .18, .24, .27, .33], [-.392, -.408, -.409, -.406, -.403, -.393, -.374]), "hR": ([.03, .06, .12, .18, .24, .27, .33], [-.314, -.332, -.347, -.359, -.368, -.351, -.347])}
LEG = {"f": [(.40, .44, .070), (.55, .44, .080), (.66, .44, .092), (.80, .45, .125), (1.02, .46, .150)], "h": [(.40, -.63, .065), (.50, -.64, .088), (.66, -.585, .095), (.78, -.56, .150), (1.02, -.55, .190)]}


def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(np.float64)


def real_cow(faces=120000, log=print):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); new = [o for o in bpy.data.objects if o not in old]; ob = next(o for o in new if o.type == "MESH"); me = ob.data; M = np.array(ob.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
    a = co(me) @ M[:3, :3].T + M[:3, 3]; P = np.stack([-a[:, 1], a[:, 0], a[:, 2] - a[:, 2].min()], -1); X, Y, Z = P.T
    # its own tail is thin and torn at the end: everything between the 2 hips that stands out behind them goes, our own tail hangs there
    ck = (np.abs(Y) > .030) & (np.abs(Y) < .065) & (X < -.30); hz = np.arange(.05, .66, .01); back = np.array([X[ck & (np.abs(Z - h) < .012)].min() if (ck & (np.abs(Z - h) < .012)).any() else -.44 for h in hz]); tail = (np.abs(Y) < .034) & (X < np.interp(Z, hz, back) - .003) & (X < -.43) & (Z < .585)
    low = (X < -.425) & (Z < .40) & (np.abs(Y) < .045) & ~((np.abs(Y) > .040) & (Z < .30)); legmid = np.interp(Z, MOD["hL"][0], MOD["hL"][1]); tail |= low & (X < legmid - .050)
    P = P * S; P[:, 0] += DX; X, Y, Z = P.T
    for fr in "fh":      # every leg goes under its bones; the move fades out in the shoulder and the thigh
        for s, t in ((1, "L"), (-1, "R")):
            k = (Y * s > 0) & ((X > -.10) if fr == "f" else (X <= -.10)) & (Z < 1.02); rx = np.interp(Z, *RIG[fr]); mx = np.interp(Z / S, *MOD[fr + t]) * S + DX; w = (1 - st((Z - .56) / .42)) * st((np.abs(Y) - .01) / .05); belly = 1 - st((np.abs(X - mx) - .13) / .10) if fr == "f" else 1 - st((X - mx - .14) / .12) * (Z > .6); d = (rx - mx) * w * belly; P[:, 0] += np.where(k, d, 0); ym = {"f": .120, "h": .130}[fr]; P[:, 1] += np.where(k, s * (.137 - ym) * (1 - st((Z - .45) / .25)), 0); log("leg", fr + t, "moved %.3f m at the knee" % float(np.interp(.43, *RIG[fr]) - (np.interp(.215, *MOD[fr + t]) * S + DX)))
    # loose strands of skin (between the hind legs, behind the front legs) are drawn up into the body; the model is a double shell, so nothing can be cut by its thickness
    X, Y, Z = P.T; k = (X < -.44) & (X > -.80) & (np.abs(Y) < .062) & (Z > .34) & (Z < 1.10); g = st((.062 - np.abs(Y)) / .020) * k; P[:, 2] += g * np.maximum(0, .92 - Z) * .93; P[:, 0] += g * st((1.10 - Z) / .12) * np.maximum(0, -.50 - X) * .80; X, Y, Z = P.T
    k = (X > .12) & (X < .352) & (np.abs(Y) > .055) & (Z < .722) & (Z > .48); g = st((.352 - X) / .018) * k; P[:, 2] += g * (.722 - Z) * .92
    me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.update(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(tail)[0]], context="VERTS"); big = {}
    bm.verts.ensure_lookup_table(); seen = np.zeros(len(bm.verts), bool); comp = []      # loose strands that are left over
    for v in bm.verts:
        if seen[v.index]: continue
        q, c = [v], []; seen[v.index] = True
        while q:
            u = q.pop(); c.append(u)
            for e in u.link_edges:
                w_ = e.other_vert(u)
                if not seen[w_.index]: seen[w_.index] = True; q.append(w_)
        comp.append(c)
    comp.sort(key=len, reverse=True); bmesh.ops.delete(bm, geom=[v for c in comp[1:] for v in c], context="VERTS"); ed = [e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm, edges=ed, sides=0); bm.to_mesh(me); bm.free(); log("loose pieces", len(comp) - 1, "tail points", int(tail.sum()))
    o2 = bpy.data.objects.new("ACV_cow_src", me); bpy.context.scene.collection.objects.link(o2); dm = o2.modifiers.new("d", "DECIMATE"); dm.ratio = min(1, faces / len(me.polygons)); dg = bpy.context.evaluated_depsgraph_get(); out = bpy.data.meshes.new_from_object(o2.evaluated_get(dg), depsgraph=dg); out.name = "ACV_cow_real"; bpy.data.objects.remove(o2); [bpy.data.objects.remove(o) for o in new]; [setattr(p, "use_smooth", True) for p in out.polygons]; log("mesh", len(out.vertices), "points", len(out.polygons), "faces"); return out


COAT = {"white": ((1.0, .985, .955), 1.06, .55), "grey": ((.66, .655, .65), 1.0, .45), "brown": ((.50, .315, .205), 1.10, .30)}      # colour over the hide, brightness, how much of its own colour stays
def coat(me, kind):
    base = me.materials[0]; n = "ACV_cow_real_" + kind; m = bpy.data.materials.get(n)
    if m: return m
    m = base.copy(); m.name = n; N, L = m.node_tree.nodes, m.node_tree.links; B = next(x for x in N if x.type == "BSDF_PRINCIPLED"); s = B.inputs["Base Color"].links[0].from_socket; col, val, sat = COAT[kind]
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val; L.new(s, hs.inputs["Color"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*col, 1); L.new(hs.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], B.inputs["Base Color"])
    for i in ("Metallic", "Roughness"):
        for l in list(B.inputs[i].links): L.remove(l)
    B.inputs["Metallic"].default_value = 0; B.inputs["Roughness"].default_value = .74; B.inputs["Specular IOR Level"].default_value = .35; return m


def dress(arm, src, kind, log=print):
    n = arm.name[:-4]; tl = bpy.data.objects.get(n + "_tail"); col = arm.users_collection[0]
    for o in [o for o in bpy.data.objects if o.name.startswith(n + "_") and o.type == "MESH" and o is not tl and not o.name.endswith("_tail")]: bpy.data.objects.remove(o)
    me = src.copy(); me.name = n + "_real"; m = coat(src, kind); me.materials.clear(); me.materials.append(m); ob = bpy.data.objects.new(n + "_real", me); col.objects.link(ob); ob.parent = arm; P = co(me); X, Y, Z = P.T; G = {b.name: ob.vertex_groups.new(name=b.name) for b in arm.data.bones if not b.name.startswith("tail")}; W = {g: np.zeros(len(P)) for g in G}
    # neck and head
    front = (X > .46) & (Z > .66); a_ = np.where(front, st((X - .46) / .26) * st((Z - .66) / .14), 0); h = np.where(front, st((X - .70) / .12) * st((Z - .98) / .10), 0); ear = np.where((np.abs(Y) > .135) & (X > .66) & (X < .86) & (Z > 1.38), st((np.abs(Y) - .135) / .05), 0)
    W["neck"] = a_ * (1 - h); W["head"] = a_ * h * (1 - ear); W["earL"] = np.where(Y > 0, a_ * h * ear, 0); W["earR"] = np.where(Y < 0, a_ * h * ear, 0); rest = 1 - a_
    for fr, (fu, fl, ff, kz, tp) in {"f": ("fu", "fl", "ff", .43, .88), "h": ("hu", "hl", "hf", .49, .98)}.items():
        for s, t in ((1, "L"), (-1, "R")):
            k = (Y * s > 0) & ((X > -.06) if fr == "f" else (X <= -.06)); q = np.array(LEG[fr]); lx, lw = np.interp(Z, q[:, 0], q[:, 1]), np.interp(Z, q[:, 0], q[:, 2]); near = np.where(Z > .60, np.where(X > lx, 1 - st((X - lx - lw - .0) / .09), 1 - st((lx - lw - X - .03) / .09)), 1.0); leg = near * (1 - st((Z - (tp - .30)) / .30)) * st((np.abs(Y) - .02) / .05 + (Z < .58)) * k * rest; kn = 1 - st((Z - (kz - .05)) / .10); fo = 1 - st((Z - .075) / .06); W[fu + t] += leg * (1 - kn); W[fl + t] += leg * kn * (1 - fo); W[ff + t] += leg * kn * fo
    tot = sum(W.values()); W["body"] = np.clip(1 - tot, 0, 1)
    for g, w in W.items():
        ix = np.where(w > .002)[0]; lev = np.round(w[ix] * 100).astype(int)      # in steps of 1 %: 100 calls instead of 60,000
        for v in np.unique(lev): G[g].add(ix[lev == v].tolist(), float(v) / 100, "REPLACE")
    m_ = ob.modifiers.new("rig", "ARMATURE"); m_.object = arm; cs = ob.modifiers.new("skin", "CORRECTIVE_SMOOTH"); cs.factor, cs.iterations = .5, 14; cs.use_only_smooth = False
    # ears and tail: their bones go where the new ones are (moved, not turned: the animation stays)
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = arm; arm.hide_set(False); arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); eb = arm.data.edit_bones
    for b in eb:
        d = Vector((-.235, .060 if b.name == "earL" else -.060, .235)) if b.name.startswith("ear") else Vector((.045, 0, .055)) if b.name.startswith("tail") else None
        if d: con = b.use_connect; b.use_connect = False; b.head += d; b.tail += d
    bpy.ops.object.mode_set(mode="OBJECT")
    if tl:
        t_ = co(tl.data); t_ += (.045, 0, .055); tl.data = tl.data.copy(); tl.data.vertices.foreach_set("co", t_.astype(np.float32).ravel()); tl.data.materials[0] = tailhide(kind)
        tuft(tl, arm, n, col)
    log("dressed", n, kind, len(me.vertices)); return ob


def tuft(tl, arm, n, col, hairs=260):
    """The tail of cow6 ends in a closed dark bulb: that end is drawn thin and gets a tuft of single hairs, bound to the last 2 bones."""
    import random
    R = random.Random(hash(n) % 999 + 7); P = co(tl.data); k = len(P) // 16 if len(P) % 8 == 0 else len(P) / 16; rings = [P[i * 8:(i + 1) * 8] for i in range(len(P) // 8)]; mid = [r.mean(0) for r in rings]; Q = P.copy()
    for i, r in enumerate(rings):
        if i > 9: Q[i * 8:(i + 1) * 8] = mid[i] + (r - mid[i]) * [.62, .40, .30, .24, .18, .12][min(5, i - 10)]
    tl.data.vertices.foreach_set("co", Q.astype(np.float32).ravel()); tl.data.update(); V, F = [], []; path = np.array(mid[9:]); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; L = cum[-1]; at = lambda s: np.array([np.interp(s, cum, path[:, j]) for j in range(3)])
    d = path[-1] - path[-2]; d = d / np.linalg.norm(d)
    for _ in range(hairs):
        s0 = R.uniform(.05, .80) * L; ln = R.uniform(.13, .23); a = R.uniform(0, 2 * math.pi); out = np.array([math.cos(a), math.sin(a), 0]); w = R.uniform(.0016, .0030); sp = R.uniform(.004, .024); cur = R.uniform(-.012, .012); base = len(V); side = np.array([-math.sin(a), math.cos(a), 0]); N_ = 6
        for i in range(N_ + 1):
            u = i / N_; s = s0 + ln * u; c = at(s) if s <= L else path[-1] + d * (s - L); c = c + out * (.004 + sp * math.sin(math.pi * min(1, u * 1.15)) * (1 - .55 * u)) + side * cur * u * u; r_ = w * (1 - u) ** .6 + .0002
            for t in (0, 2.094, 4.189): V.append(tuple(c + out * math.cos(t) * r_ + side * math.sin(t) * r_))
        for i in range(N_):
            for t in range(3): F.append((base + i * 3 + t, base + i * 3 + (t + 1) % 3, base + (i + 1) * 3 + (t + 1) % 3, base + (i + 1) * 3 + t))
    me = bpy.data.meshes.new(n + "_tuft"); me.from_pydata(V, [], F); [setattr(p, "use_smooth", True) for p in me.polygons]; m = bpy.data.materials.get("ACV_cow_tuft")
    if not m: m = bpy.data.materials.new("ACV_cow_tuft"); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.022, .018, .015, 1); B.inputs["Roughness"].default_value = .55
    me.materials.append(m); o = bpy.data.objects.new(n + "_tuft", me); col.objects.link(o); o.parent = tl.parent; o.matrix_local = tl.matrix_local.copy(); g3, g4 = o.vertex_groups.new(name="tail3"), o.vertex_groups.new(name="tail4"); g4.add(list(range(len(V))), 1.0, "REPLACE"); o.modifiers.new("rig", "ARMATURE").object = arm; return o


def tailhide(kind):
    n = "ACV_cow_tailhide_" + kind; m = bpy.data.materials.get(n)
    if not m: m = bpy.data.materials.new(n); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]; c = {"white": .34, "grey": .19, "brown": .15}[kind]; k = COAT[kind][0]; B.inputs["Base Color"].default_value = (*[c * v / max(k) for v in k], 1); B.inputs["Roughness"].default_value = .8
    return m
