"""Roads with a natural edge (PC, 28 Dec 2026). On the farm the tar, the lane and the mud beside it are flat 4-cornered plates. From above that's fine; from 1 m over the ground every plate ends like a cut tile.
Here the plates near the camera are replaced by layers whose edge crumbles: each layer knows how far a point is from its edge (attribute "edge", metres, + = inside), 3 sizes of noise move that edge, outside it is see-through.
  import soft_road_v1 as SR; floor += SR.soften((x0, x1, y0, y1))      before people are put on the ground; the same place always gets the same edge (the noise lies in the world, not in the picture)"""
import bpy, bmesh, numpy as np
AMP = {"ACV_tar": (.16, .045, .014, .010), "ACV_gravel_road": (.20, .06, .02, .014), "ACV_lane_dirt": (.24, .07, .02, .016), "ACV_mud_shoulder": (.42, .10, .03, .030)}      # metres: big waves (1.4 m), lumps (25 cm), crumbs (5 cm), and how soft the edge itself is
ORDER = ["ACV_mud_shoulder", "ACV_lane_dirt", "ACV_gravel_road", "ACV_tar"]; Z = {"ACV_mud_shoulder": .0222, "ACV_lane_dirt": .0228, "ACV_gravel_road": .0232, "ACV_tar": .0238}      # as thin as before: a thick edge shows a dark rim
def _inside(P, q):
    """which points lie in the 4-cornered plate q"""
    s = None
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]; c = (b[0] - a[0]) * (P[:, 1] - a[1]) - (b[1] - a[1]) * (P[:, 0] - a[0])
        s = [c >= -1e-6, c <= 1e-6] if s is None else [s[0] & (c >= -1e-6), s[1] & (c <= 1e-6)]
    return s[0] | s[1]
def _material(m, amp):
    m = m.copy(); m.name = "SOFT_" + m.name[4:]; N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"; tc = N.new("ShaderNodeTexCoord"); last = at.outputs[2]
    for i, (sc, a) in enumerate(zip((.7, 4.0, 21.0), amp)):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 2; n.location = (0, -300 * i); L.new(tc.outputs["Object"], n.inputs["Vector"]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = 3.2 * a; q.inputs[2].default_value = -1.6 * a; L.new(n.outputs[0], q.inputs[0])
        s = N.new("ShaderNodeMath"); s.operation = "ADD"; L.new(last, s.inputs[0]); L.new(q.outputs[0], s.inputs[1]); last = s.outputs[0]
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = -amp[3]; mr.inputs[2].default_value = amp[3]; L.new(last, mr.inputs[0]); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); L.new(mr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); return m
def soften(box, cell=.06, fine=.02, margin=.75, coll=None, amp=None):
    ob = bpy.data.objects["ACV_roads"]; me = ob.data; n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lv = np.empty(n * 4, np.int32); me.loops.foreach_get("vertex_index", lv); Q = co[lv.reshape(n, 4)][:, :, :2]; uv = np.empty(n * 8, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(n, 4, 2)
    x0, x1, y0, y1 = box; lo, hi = Q.min(1), Q.max(1); hit = (hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 1] > y0) & (lo[:, 1] < y1); new = []; gone = []
    for k in ORDER:
        s = next((i for i, m in enumerate(me.materials) if m.name == k), None); sel = np.where(hit & (mi == s))[0] if s is not None else []
        if not len(sel): continue
        a, b = lo[sel].min(0) - margin, hi[sel].max(0) + margin; near = np.where((mi == s) & (hi[:, 0] > a[0] - 1) & (lo[:, 0] < b[0] + 1) & (hi[:, 1] > a[1] - 1) & (lo[:, 1] < b[1] + 1))[0]      # all plates of this kind around here: where the strip goes on, there is no edge
        gx, gy = np.arange(a[0], b[0], fine), np.arange(a[1], b[1], fine); G = np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2); M = np.zeros(len(G), bool)
        for f in near: w = np.where((G[:, 0] >= lo[f, 0] - .01) & (G[:, 0] <= hi[f, 0] + .01) & (G[:, 1] >= lo[f, 1] - .01) & (G[:, 1] <= hi[f, 1] + .01))[0]; M[w] |= _inside(G[w], Q[f])
        M = M.reshape(len(gx), len(gy)); E = np.zeros_like(M); E[1:] |= M[1:] != M[:-1]; E[:, 1:] |= M[:, 1:] != M[:, :-1]; e = np.argwhere(E) * fine + a - fine / 2; e = e[::2] if len(e) > 9000 else e
        cx, cy = np.arange(a[0], b[0], cell), np.arange(a[1], b[1], cell); P = np.stack(np.meshgrid(cx, cy, indexing="ij"), -1).reshape(-1, 2); sg = M[np.clip(((P[:, 0] - a[0]) / fine).round().astype(int), 0, len(gx) - 1), np.clip(((P[:, 1] - a[1]) / fine).round().astype(int), 0, len(gy) - 1)]; d = np.full(len(P), 9., np.float32)
        for i in range(0, len(P), 3000):
            if len(e): d[i:i + 3000] = np.sqrt(((P[i:i + 3000, None] - e[None]) ** 2).sum(2).min(1))
        d = np.where(sg, d, -d)
        # which plate gives a point its picture coordinates: the nearest of the chosen ones; the flat map corner 0, 1, 3 -> u, v
        C = Q[sel].mean(1); own = np.empty(len(P), np.int32)
        for i in range(0, len(P), 20000):
            p = P[i:i + 20000]; w = ((p[:, None] - C[None]) ** 2).sum(2) + 100
            for j, f in enumerate(sel): w[_inside(p, Q[f]), j] -= 1000
            own[i:i + 20000] = w.argmin(1)
        nx, ny = len(cx), len(cy); I = np.arange(nx * ny).reshape(nx, ny); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
        S = np.zeros(len(P), bool)      # a square stays if it lies in a chosen plate or in the crumbling edge around it
        for f in sel: g = Q[f].mean(0); S |= _inside(P, g + (Q[f] - g) * 1.0)
        rim = np.zeros(len(P), bool)
        for f in sel: g = Q[f].mean(0); r = Q[f] - g; q = g + r * (1 + margin / np.linalg.norm(r, axis=1, keepdims=True)); rim |= _inside(P, q)
        other = np.zeros(len(P), bool)
        for f in near:
            if f not in set(sel.tolist()): other |= _inside(P, Q[f])
        keep = S | (rim & ~other); F = F[keep[F].any(1) & ~(other[F] & ~S[F]).all(1)]
        m2 = bpy.data.meshes.new("ACV_soft_" + k[4:]); used = np.unique(F); back = np.full(len(P), -1); back[used] = np.arange(len(used)); m2.from_pydata(np.column_stack([P[used], np.full(len(used), Z[k])]).tolist(), [], back[F].tolist()); at = m2.attributes.new("edge", "FLOAT", "POINT"); at.data.foreach_set("value", np.clip(d[used], -2, 2).astype(np.float32)); ul = m2.uv_layers.new(name="UVMap"); li = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get("vertex_index", li); W = np.empty((len(li), 2), np.float32); of = np.repeat(own[F[:, 0]], 4); X = P[used][li]      # one plate's map for all 4 corners of a square
        for j, f in enumerate(sel):
            w = of == j; A = np.array([Q[f, 1] - Q[f, 0], Q[f, 3] - Q[f, 0]]).T; q = np.linalg.solve(A, (X[w] - Q[f, 0]).T).T; W[w] = uv[f, 0] + q[:, :1] * (uv[f, 1] - uv[f, 0]) + q[:, 1:] * (uv[f, 3] - uv[f, 0])
        ul.data.foreach_set("uv", W.ravel()); m2.update()
        m2.materials.append(_material(me.materials[s], (amp or AMP)[k])); o = bpy.data.objects.new(m2.name, m2); (coll or bpy.context.scene.collection).objects.link(o); new.append(o); gone += sel.tolist(); print("[soft road]", k, "plates", len(sel), "points", len(used), "edge", len(e), flush=True)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES"); bm.to_mesh(me); bm.free(); me.update(); bpy.context.view_layer.update(); return new
