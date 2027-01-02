"""realify_ground.py: one ground for everything near the cameras (PC, 3 Jan 2027). Run from realify.py when RF_GROUND=1, before the lamps.

Why. The user, 3 Jan, on the street stills: "Why the lane markers are hovering now and they have a shadow? Fix every issue you find."
The map's heights come from different sources and do not agree: the terrain model lies about 2 m under the road ribbons (5 to 8 m
under the Silk Board junction's own road), the ribbons float over it with their faces upside down (the long dark slab over the shops),
the junction's painted lane dashes are flat plates 6 cm over its sloping road, its poles stand up to 14 cm off it, and the walls of
the buildings start 2 to 4 m under the terrain.

What this does within RF_GROUND_R metres (default 360) of the cameras:
 1. rebuilds ACV_terrain there as a fine grid (RF_GROUND_CELL, 2 m): its height comes from the roads (the junction's road surface
    where it has one, 15 cm under it; else the road ribbons), under the lakes 1 m below the water, filled smoothly between them
    (the smoothest surface through those heights), and meets the old terrain at its edge. Everything that reads ACV_terrain later
    (the building bases in realify_plus, the facades, the lane lamps, the vehicles) stands on this ground.
 2. lays every road ribbon on it, 4 cm up, cut into pieces of 2 m or less so it follows, faces up; where the junction's road
    covers a ribbon, the ribbon stays hidden 30 cm under the ground.
 3. lays the junction's painted lane dashes on its road (6 mm up, cut into 0.75 m pieces) and stands its poles on the road.
 4. stands the trees (ACV_trees_* points and the ACV_fill_trees mesh) on the ground; lays the drains on it.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

_GR = float(os.environ.get("RF_GROUND_R", "360")); _GC = float(os.environ.get("RF_GROUND_CELL", "2.0"))
_ELEV = float(os.environ.get("RF_GROUND_ELEV", "12"))     # a road this high over the old terrain is a raised road, whatever it lies on
_scn = bpy.context.scene


def _cams_xy():
    out = []
    if os.environ.get("RF_MOVE"):
        sm = {"__name__": "silk_moves"}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "silk_moves.py"), encoding="utf-8").read(), sm)
        for mv in os.environ["RF_MOVE"].split(","):
            for t in [float(x) for x in os.environ.get("RF_TS", "0,0.5,1").split(",")]:
                p = c0 + sm["pose"](mv, t)[0]; out.append((p.x, p.y))
    else:
        p = _scn.camera.matrix_world.translation; out.append((p.x, p.y))
    return np.array(out)


def _world(o):
    me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v)
    return (np.c_[v.reshape(-1, 3).astype(np.float64), np.ones(n)] @ np.array(o.matrix_world).T)[:, :3]


def _tris(o, face_mask=None):
    """world triangles of a mesh object (fan-split polygons), optionally only some faces"""
    me = o.data; W = _world(o); out = []
    for p in me.polygons:
        if face_mask is not None and not face_mask[p.index]: continue
        vs = p.vertices
        for k in range(1, len(vs) - 1): out.append((W[vs[0]], W[vs[k]], W[vs[k + 1]]))
    return np.array(out) if out else np.zeros((0, 3, 3))


def _islands(me):
    """a label per vertex: vertices joined by edges share one"""
    n = len(me.vertices); ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    lab = np.arange(n)
    for _ in range(400):
        m = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]]); old = lab.copy()
        np.minimum.at(lab, ed[:, 0], m); np.minimum.at(lab, ed[:, 1], m); lab = lab[lab]
        if np.array_equal(lab, old): break
    return lab


def _realify_ground():
    _cxy = _cams_xy(); _ter = bpy.data.objects.get("ACV_terrain")
    if _ter is None or not len(_cxy): return
    if True:
        # ---- the patch: a square around the cameras, on the terrain's own grid lines so the two meet without a crack ----
        TW = _world(_ter); ux = np.unique(np.round(TW[:, 0], 2)); uy = np.unique(np.round(TW[:, 1], 2))
        print("realify_ground: the terrain has %d x %d grid lines" % (len(ux), len(uy)), flush=True)
        cx, cy = _cxy.mean(0); half = _GR + np.max(np.linalg.norm(_cxy - (cx, cy), axis=1))
        xa = ux[ux <= cx - half].max() if (ux <= cx - half).any() else ux.min(); xb = ux[ux >= cx + half].min() if (ux >= cx + half).any() else ux.max()
        ya = uy[uy <= cy - half].max() if (uy <= cy - half).any() else uy.min(); yb = uy[uy >= cy + half].min() if (uy >= cy + half).any() else uy.max()
        Nx = int(round((xb - xa) / _GC)) + 1; Ny = int(round((yb - ya) / _GC)) + 1; cx_ = (xb - xa) / (Nx - 1); cy_ = (yb - ya) / (Ny - 1)
        GX = xa + np.arange(Nx) * cx_; GY = ya + np.arange(Ny) * cy_

        def _rast(T, mode):
            """heights of triangles T on the grid: the lowest ('min') or highest ('max') where several cover a point"""
            out = np.full((Ny, Nx), np.nan)
            for tri in T:
                xs, ys, zs = tri[:, 0], tri[:, 1], tri[:, 2]
                i0 = max(0, int(math.ceil((xs.min() - xa) / cx_))); i1 = min(Nx - 1, int(math.floor((xs.max() - xa) / cx_)))
                j0 = max(0, int(math.ceil((ys.min() - ya) / cy_))); j1 = min(Ny - 1, int(math.floor((ys.max() - ya) / cy_)))
                if i0 > i1 or j0 > j1: continue
                X, Y = np.meshgrid(GX[i0:i1 + 1], GY[j0:j1 + 1])
                (x1, x2, x3), (y1, y2, y3) = xs, ys
                det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
                if abs(det) < 1e-9: continue
                l1 = ((y2 - y3) * (X - x3) + (x3 - x2) * (Y - y3)) / det; l2 = ((y3 - y1) * (X - x3) + (x1 - x3) * (Y - y3)) / det; l3 = 1 - l1 - l2
                ins = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
                if not ins.any(): continue
                z = l1 * zs[0] + l2 * zs[1] + l3 * zs[2]; sub = out[j0:j1 + 1, i0:i1 + 1]
                sub[ins] = (np.fmin if mode == "min" else np.fmax)(sub[ins], z[ins])
            return out

        # the old terrain under every grid point (the edge keeps it)
        _dg = bpy.context.evaluated_depsgraph_get(); tb = BVHTree.FromPolygons([tuple(v) for v in TW.tolist()], [tuple(p.vertices) for p in _ter.data.polygons])
        T0 = np.full((Ny, Nx), np.nan)
        for j in range(Ny):
            for i in range(Nx):
                h = tb.ray_cast(Vector((GX[i], GY[j], 3000.0)), Vector((0, 0, -1)))
                if h[0] is not None: T0[j, i] = h[0].z
        T0 = np.where(np.isnan(T0), np.nanmean(T0), T0)

        # junction road: only its big pieces (the road itself, not the paint and poles)
        jr = bpy.data.objects.get("ACV_junction_roads"); JZ = np.full((Ny, Nx), np.nan); _jbig = None; _jlab = None
        if jr is not None:
            _jlab = _islands(jr.data); cnt = np.bincount(_jlab, minlength=len(jr.data.vertices))
            fv0 = np.array([p.vertices[0] for p in jr.data.polygons]); _jbig = cnt[_jlab[fv0]] > 60
            JZ = _rast(_tris(jr, _jbig), "min")
        RIB = [o for o in _scn.objects if o.type == "MESH" and o.name.startswith("ACV_road_")]
        RZ = np.full((Ny, Nx), np.nan)
        for o in RIB:
            W = _world(o)
            inb = (W[:, 0] > xa - 60) & (W[:, 0] < xb + 60) & (W[:, 1] > ya - 60) & (W[:, 1] < yb + 60)
            if not inb.any(): continue
            fm = np.array([inb[list(p.vertices)].any() for p in o.data.polygons])
            RZ = np.fmax(RZ, _rast(_tris(o, fm), "max"))
        fy = bpy.data.objects.get("ACV_flyovers"); FZ = np.full((Ny, Nx), np.nan); fb = None
        if fy is not None:
            FW = _world(fy); FZ = _rast(_tris(fy), "max")
            fb = BVHTree.FromPolygons([tuple(v) for v in FW.tolist()], [tuple(p.vertices) for p in fy.data.polygons])
        LZ = np.full((Ny, Nx), np.nan)
        lk = bpy.data.objects.get("ACV_lakes")
        if lk is not None: LZ = _rast(_tris(lk), "max")

        # ---- the heights we know: junction road (15 cm under it), ribbons (not right next to the junction: it is higher), lake beds ----
        J = ~np.isnan(JZ); Jd = J.copy()
        for _ in range(int(24 / _GC)):
            Jd = Jd | np.roll(Jd, 1, 0) | np.roll(Jd, -1, 0) | np.roll(Jd, 1, 1) | np.roll(Jd, -1, 1)
        # raised: a road on a flyover deck (the deck within 2.5 m of it) or far over the old terrain. Those cells tell nothing of the ground.
        on_fly = lambda H: ~np.isnan(FZ) & (np.abs(H - FZ) < 2.5)
        RUP = ~np.isnan(RZ) & (on_fly(RZ) | (RZ - T0 > _ELEV)); JUP = J & (on_fly(JZ) | (JZ - T0 > _ELEV))
        Jg = J & ~JUP
        Jd = Jg.copy()
        for _ in range(int(24 / _GC)):
            Jd = Jd | np.roll(Jd, 1, 0) | np.roll(Jd, -1, 0) | np.roll(Jd, 1, 1) | np.roll(Jd, -1, 1)
        # what is filled in is the LIFT over the old terrain, not the height: away from the roads the ground keeps the old terrain's shape,
        # raised as much as the roads around it say. Edge: no lift.
        A = np.zeros((Ny, Nx), bool); Z = np.zeros((Ny, Nx))
        m = ~np.isnan(RZ) & ~RUP & ~Jd; A |= m; Z[m] = RZ[m] - T0[m]
        m = ~np.isnan(LZ) & ~Jg; A |= m; Z[m] = LZ[m] - 1.0 - T0[m]
        A |= Jg; Z[Jg] = JZ[Jg] - 0.15 - T0[Jg]
        # just outside the junction's road the ground meets its edge (3 cm under it): no step the light can get under
        ring = (np.roll(Jg, 1, 0) | np.roll(Jg, -1, 0) | np.roll(Jg, 1, 1) | np.roll(Jg, -1, 1)) & ~Jg
        JZn = np.where(Jg, JZ, np.nan)
        with np.errstate(all="ignore"):
            nb = np.nanmean(np.stack([np.roll(JZn, 1, 0), np.roll(JZn, -1, 0), np.roll(JZn, 1, 1), np.roll(JZn, -1, 1)]), axis=0)
        ring &= ~np.isnan(nb); A |= ring; Z[ring] = nb[ring] - 0.03 - T0[ring]
        A[0, :] = A[-1, :] = A[:, 0] = A[:, -1] = True
        for e in (np.s_[0, :], np.s_[-1, :], np.s_[:, 0], np.s_[:, -1]): Z[e] = 0.0
        J = Jg                                                               # ribbons hide only under the junction's ground-level road

        # ---- the smoothest surface through them (multigrid relaxation) ----
        def _relax(Z, A, it):
            for _ in range(it):
                P = np.pad(Z, 1, mode="edge"); N_ = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 4.0
                Z = np.where(A, Z, N_)
            return Z

        def _solve(Z, A):
            if min(Z.shape) <= 12: return _relax(np.where(A, Z, Z[A].mean()), A, 400)
            h, w = Z.shape; h2, w2 = (h + 1) // 2, (w + 1) // 2
            Zp = np.zeros((h2 * 2, w2 * 2)); Ap = np.zeros((h2 * 2, w2 * 2)); Zp[:h, :w] = np.where(A, Z, 0); Ap[:h, :w] = A
            s = Ap.reshape(h2, 2, w2, 2).sum((1, 3)); zs = Zp.reshape(h2, 2, w2, 2).sum((1, 3))
            Ac = s > 0; Zc = np.where(Ac, zs / np.maximum(s, 1), 0)
            Zc = _solve(Zc, Ac)
            Zu = np.repeat(np.repeat(Zc, 2, 0), 2, 1)[:h, :w]
            return _relax(np.where(A, Z, Zu), A, 60)
        G = T0 + _solve(Z, A)
        if os.environ.get("RF_GROUND_DUMP"):
            np.savez(os.environ["RF_GROUND_DUMP"], G=G, T0=T0, J=J, R=~np.isnan(RZ), L=~np.isnan(LZ), JZ=JZ, RZ=RZ, RUP=RUP, JUP=JUP, FZ=FZ, ext=np.array([xa, xb, ya, yb, c0.x, c0.y, c0.z]))

        # ---- the new ACV_terrain: the old one outside the square, the grid inside it ----
        tme = _ter.data; keep = []
        for p in tme.polygons:
            c = np.mean(TW[list(p.vertices)], 0)
            if not (xa + 1e-3 < c[0] < xb - 1e-3 and ya + 1e-3 < c[1] < yb - 1e-3): keep.append(tuple(p.vertices))
        used = sorted({v for f in keep for v in f}); remap = {v: k for k, v in enumerate(used)}
        verts = [tuple(TW[v]) for v in used]; faces = [tuple(remap[v] for v in f) for f in keep]; b = len(verts)
        XX, YY = np.meshgrid(GX, GY); verts += list(zip(XX.ravel(), YY.ravel(), G.ravel()))
        idx = lambda j, i: b + j * Nx + i
        for j in range(Ny - 1):
            for i in range(Nx - 1):
                a_, b_, c_, d_ = idx(j, i), idx(j, i + 1), idx(j + 1, i + 1), idx(j + 1, i)
                faces.append((a_, b_, c_)); faces.append((a_, c_, d_))       # the same split _gz() uses
        mi = np.array(_ter.matrix_world.inverted()); V = (np.c_[np.array(verts), np.ones(len(verts))] @ mi.T)[:, :3]
        nm = bpy.data.meshes.new("ACV_terrain_ground"); nm.from_pydata(V.tolist(), [], faces); nm.update()
        for mt in tme.materials: nm.materials.append(mt)
        sm = np.ones(len(nm.polygons), bool); nm.polygons.foreach_set("use_smooth", sm)
        _ter.data = nm

        def _gz(x, y):
            """the new ground's height at (x, y), on the same triangles as the mesh"""
            u = (np.asarray(x) - xa) / cx_; v = (np.asarray(y) - ya) / cy_
            i = np.clip(np.floor(u).astype(int), 0, Nx - 2); j = np.clip(np.floor(v).astype(int), 0, Ny - 2); fu = np.clip(u - i, 0, 1); fv = np.clip(v - j, 0, 1)
            za, zb, zc, zd = G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]
            return np.where(fu >= fv, za + fu * (zb - za) + fv * (zc - zb), za + fv * (zd - za) + fu * (zc - zd))

        def _inside(x, y, m=0.0):
            return (x > xa + m) & (x < xb - m) & (y > ya + m) & (y < yb - m)

        def _under_junction(x, y):
            i = np.clip(np.round((np.asarray(x) - xa) / cx_).astype(int), 0, Nx - 1); j = np.clip(np.round((np.asarray(y) - ya) / cy_).astype(int), 0, Ny - 1)
            return J[j, i]

        # ---- 2. the road ribbons on the ground ----
        nrib = 0
        for o in RIB + [x for x in (bpy.data.objects.get("ACV_drains"),) if x]:
            me = o.data; bm = bmesh.new(); bm.from_mesh(me); M = o.matrix_world; Mi = M.inverted()
            for _pass in range(6):
                long_ = []
                for e in bm.edges:
                    a, b2 = M @ e.verts[0].co, M @ e.verts[1].co
                    if (a - b2).length > 2.0 * 1.25 and _inside(a.x, a.y, 2) and _inside(b2.x, b2.y, 2): long_.append(e)
                if not long_: break
                bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1, use_grid_fill=True)
            lift = 0.02 if o.name == "ACV_drains" else 0.04
            for v in bm.verts:
                w = M @ v.co
                if not _inside(w.x, w.y, 0.5): continue
                if fb is not None:                                           # a road on a flyover stays up
                    hf = fb.ray_cast(Vector((w.x, w.y, w.z + 2.5)), Vector((0, 0, -1)), 5.0)
                    if hf[0] is not None: continue
                if w.z - float(_gz(w.x, w.y)) > _ELEV: continue
                z = float(_gz(w.x, w.y)) + (-0.3 if (o.name != "ACV_drains" and _under_junction(w.x, w.y)) else lift)
                v.co = Mi @ Vector((w.x, w.y, z)); nrib += 1
            bm.normal_update()
            for f in bm.faces:
                if (M.to_3x3() @ f.normal).z < 0: f.normal_flip()
            bm.to_mesh(me); bm.free(); me.update()

        # ---- 3. the junction's lane paint on its road, its poles on the road ----
        npaint = npole = 0
        if jr is not None and _jbig is not None:
            me = jr.data; JW = _world(jr)
            bigf = [tuple(p.vertices) for p in me.polygons if _jbig[p.index]]
            jb = BVHTree.FromPolygons([tuple(v) for v in JW.tolist()], bigf)
            cnt = np.bincount(_jlab, minlength=len(me.vertices)); small = cnt[_jlab] <= 60
            col = me.attributes.get("col"); fcol = None
            if col is not None and col.domain == "FACE":
                fcol = np.empty(len(me.polygons) * 4, np.float32); col.data.foreach_get("color", fcol); fcol = fcol.reshape(-1, 4)

            def _support(x, y, z_pref, up=1.0, down=2.5, fly=False):
                """the junction road (or a flyover deck) or the ground under (x, y), the one nearest z_pref"""
                best = None
                for bt in ((jb, fb) if (fly and fb is not None) else (jb,)):
                    z = z_pref + up
                    for _ in range(4):
                        h = bt.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), up + down)
                        if h[0] is None: break
                        if abs(h[1].z) > 0.3 and (best is None or abs(h[0].z - z_pref) < abs(best - z_pref)): best = h[0].z
                        z = h[0].z - 0.01
                g = float(_gz(x, y)) if _inside(x, y) else None                  # the ground itself
                if best is None and g is not None and abs(g - z_pref) < up + down: best = g
                return best
            # islands: paint (1 or 2 flat light faces) and poles (tall and thin), with what hangs on them
            isl = {}
            for k in np.nonzero(small)[0]: isl.setdefault(int(_jlab[k]), []).append(int(k))
            pfaces = {}
            for p in me.polygons:
                l = int(_jlab[p.vertices[0]])
                if l in isl: pfaces.setdefault(l, []).append(p.index)
            moves = {}; _pmoved = []
            poles = []
            for l, vs in isl.items():
                P = JW[vs]; lo, hi = P.min(0), P.max(0); d = hi - lo
                if not _inside(P[:, 0].mean(), P[:, 1].mean()): continue
                if d[2] > 2.0 and max(d[0], d[1]) < 0.5: poles.append((l, vs, P))
            for l, vs, P in poles:
                foot = P[:, 2].min(); x, y = P[:, 0].mean(), P[:, 1].mean()
                s = _support(x, y, foot, up=1.0, down=3.0, fly=True)
                if s is None: continue
                dz = s - 0.05 - foot; npole += 1; _pmoved.append((x, y, dz))
                for l2, vs2 in isl.items():
                    Q = JW[vs2]
                    if np.hypot(Q[:, 0].mean() - x, Q[:, 1].mean() - y) < 2.0 and Q[:, 2].min() >= foot - 0.01: moves[l2] = dz
            co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            Mi = np.array(jr.matrix_world.inverted())
            for l2, dz in moves.items():
                for v in isl[l2]:
                    w = JW[v] + (0, 0, dz); co[v] = (Mi @ np.r_[w, 1.0])[:3]
            me.vertices.foreach_set("co", co.ravel()); me.update()
            # the paint: cut long dashes into short pieces, then lay every corner on the road
            paint = set()
            for l, vs in isl.items():
                if l in moves: continue
                fs = pfaces.get(l, [])
                if not fs or len(fs) > 60: continue
                P = JW[vs]
                if np.ptp(P[:, 2]) > 0.45 or not _inside(P[:, 0].mean(), P[:, 1].mean()): continue
                if min(abs(me.polygons[f_].normal.z) for f_ in fs) < 0.9: continue       # only flat plates (paint of any colour, arrows)
                paint.update(vs)
            if paint:
                # every dash becomes a strip of 0.3 m pieces whose corners lie 3 mm over the road, in an object of its own that
                # casts no shadow and blocks no bounce light: a plate over a road, however thin, darkens the road under its edge
                # (3 Jan: a thin dark line under each dash read as "hovering")
                bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); M = jr.matrix_world; Mi_ = M.inverted()
                cl = bm.faces.layers.float_color.get("col"); old_v = set(); newf = []
                for f in list(bm.faces):
                    if not all(v.index in paint for v in f.verts): continue
                    if len(f.verts) != 4:
                        for v in f.verts:
                            w = M @ v.co; sz = _support(w.x, w.y, w.z - 0.06, up=0.6, down=1.2)
                            if sz is not None: v.co = Mi_ @ Vector((w.x, w.y, sz + 0.003)); npaint += 1
                        newf.append(f); continue
                    A_, B_, C_, D_ = [M @ v.co for v in f.verts]
                    if (B_ - A_).length < (C_ - B_).length: A_, B_, C_, D_ = B_, C_, D_, A_
                    n_ = max(1, int(math.ceil((B_ - A_).length / 0.3)))
                    rows = []
                    for k in range(n_ + 1):
                        pr = []
                        for q in (A_.lerp(B_, k / n_), D_.lerp(C_, k / n_)):
                            sz = _support(q.x, q.y, q.z - 0.06, up=0.6, down=1.2)
                            pr.append(bm.verts.new(Mi_ @ Vector((q.x, q.y, (sz + 0.003) if sz is not None else q.z)))); npaint += 1
                        rows.append(pr)
                    for k in range(n_):
                        nf = bm.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
                        nf.material_index = f.material_index; nf.smooth = f.smooth
                        if cl is not None: nf[cl] = f[cl]
                        newf.append(nf)
                    old_v.update(f.verts)
                bmesh.ops.delete(bm, geom=list(old_v), context="VERTS")
                bm.faces.index_update(); pidx = {f.index for f in newf if f.is_valid}
                bm.to_mesh(me); bm.free(); me.update()
                pm = me.copy(); pm.name = "RF_lane_paint"
                for mesh_, keep in ((pm, True), (me, False)):
                    b2 = bmesh.new(); b2.from_mesh(mesh_); b2.faces.ensure_lookup_table()
                    bmesh.ops.delete(b2, geom=[f for f in b2.faces if (f.index in pidx) != keep], context="FACES")
                    b2.to_mesh(mesh_); b2.free(); mesh_.update()
                po = bpy.data.objects.new("RF_lane_paint", pm)
                for c_ in jr.users_collection: c_.objects.link(po)
                po.matrix_world = jr.matrix_world.copy(); po.visible_shadow = False; po.visible_diffuse = False
                if jr.modifiers: print("realify_ground: NOTE ACV_junction_roads has modifiers the paint does not copy:", [m_.name for m_ in jr.modifiers], flush=True)
                print("realify_ground: lane paint, %d faces, in RF_lane_paint (no shadow)" % len(pm.polygons), flush=True)
        # the lamp heads that hang on the poles move with them
        jl = bpy.data.objects.get("ACV_junction_lamps")
        if jl is not None and jr is not None and _pmoved:
            LW = _world(jl); lab = _islands(jl.data); ul, inv = np.unique(lab, return_inverse=True)
            cxl = np.bincount(inv, LW[:, 0]) / np.bincount(inv); cyl = np.bincount(inv, LW[:, 1]) / np.bincount(inv)
            PM = np.array(_pmoved); dzl = np.zeros(len(ul))
            for k in range(len(ul)):
                d_ = np.hypot(PM[:, 0] - cxl[k], PM[:, 1] - cyl[k]); q = int(np.argmin(d_))
                if d_[q] < 2.5: dzl[k] = PM[q, 2]
            if np.any(dzl):
                LW[:, 2] += dzl[inv]; Mi = np.array(jl.matrix_world.inverted())
                jl.data.vertices.foreach_set("co", (np.c_[LW, np.ones(len(LW))] @ Mi.T)[:, :3].astype(np.float32).ravel()); jl.data.update()

        # ---- 4. trees on the ground ----
        ntree = 0
        for o in _scn.objects:
            if o.type != "MESH" or not o.name.startswith("ACV_trees_"): continue
            W = _world(o); m = _inside(W[:, 0], W[:, 1], 1)
            if not m.any(): continue
            W[m, 2] = _gz(W[m, 0], W[m, 1]) - 0.12; ntree += int(m.sum())
            Mi = np.array(o.matrix_world.inverted()); L_ = (np.c_[W, np.ones(len(W))] @ Mi.T)[:, :3].astype(np.float32)
            o.data.attributes["position"].data.foreach_set("vector", L_.ravel()); o.data.update()
        ft = bpy.data.objects.get("ACV_fill_trees")
        if ft is not None:
            from mathutils.kdtree import KDTree
            W = _world(ft); lab = _islands(ft.data); ul, inv = np.unique(lab, return_inverse=True); nI = len(ul)
            c_ = np.bincount(inv).astype(float); ix = np.bincount(inv, W[:, 0]) / c_; iy = np.bincount(inv, W[:, 1]) / c_
            iz = np.full(nI, 1e9); np.minimum.at(iz, inv, W[:, 2])
            ins = _inside(ix, iy, 1)
            if ins.any():
                kd = KDTree(nI)
                for k in range(nI): kd.insert((ix[k], iy[k], 0.0), k)
                kd.balance(); dz = np.zeros(nI)
                for k in np.nonzero(ins)[0]:
                    base = min((iz[q], q) for (_, q, _) in kd.find_range((ix[k], iy[k], 0.0), 1.5))[1]
                    dz[k] = float(_gz(ix[base], iy[base])) - 0.12 - iz[base]
                W[:, 2] += dz[inv]; ntree += int(ins.sum())
                Mi = np.array(ft.matrix_world.inverted()); L_ = (np.c_[W, np.ones(len(W))] @ Mi.T)[:, :3].astype(np.float32)
                ft.data.vertices.foreach_set("co", L_.ravel()); ft.data.update()
        # ---- 5. walls and flyover pillars that end over the ground reach down into it ----
        nreach = 0
        for nm_, tall in (("ACV_buildings", False), ("ACV_fill_houses", False), ("ACV_flyovers", True)):
            o = bpy.data.objects.get(nm_)
            if o is None: continue
            me = o.data; W = _world(o); inb = _inside(W[:, 0], W[:, 1], 2)
            if not inb.any(): continue
            ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2); ed = ed[inb[ed[:, 0]] & inb[ed[:, 1]]]
            lab = np.arange(len(W))
            for _ in range(300):
                mm = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]]); old = lab.copy()
                np.minimum.at(lab, ed[:, 0], mm); np.minimum.at(lab, ed[:, 1], mm); lab = lab[lab]
                if np.array_equal(lab, old): break
            idx = np.nonzero(inb)[0]; Lb = lab[idx]; order = np.argsort(Lb); idx = idx[order]; Lb = Lb[order]
            changed = False
            for grp in np.split(idx, np.nonzero(np.diff(Lb))[0] + 1):
                if len(grp) < 4: continue
                P = W[grp]; lo = P[:, 2].min(); d = np.ptp(P, axis=0)
                if tall and not (d[2] > 3.0 and max(d[0], d[1]) < 5.0): continue
                base = grp[P[:, 2] < lo + 0.05]; g = _gz(W[base, 0], W[base, 1])
                if np.min(W[base, 2] - g) > 4.0: continue                      # a roof tank, a deck: not standing on the ground
                up_ = W[base, 2] - g > -0.05                                     # each foot corner that is over the ground (or just in it) goes down into it
                if up_.any():
                    W[base[up_], 2] = g[up_] - 0.3; nreach += 1; changed = True
            if changed:
                Mi = np.array(o.matrix_world.inverted()); me.vertices.foreach_set("co", (np.c_[W, np.ones(len(W))] @ Mi.T)[:, :3].astype(np.float32).ravel()); me.update()
        big = np.abs(G - T0) > 6.0
        if big.any():
            jj, ii = np.nonzero(big)
            print("realify_ground: %d cells moved more than 6 m (junction %d, ribbons %d, lakes %d), around (%.0f, %.0f) from the aim" % (
                int(big.sum()), int((big & J).sum()), int((big & ~np.isnan(RZ)).sum()), int((big & ~np.isnan(LZ)).sum()), GX[ii].mean() - c0.x, GY[jj].mean() - c0.y), flush=True)
        print("realify_ground: %d buildings and pillars reach down to the ground" % nreach, flush=True)
        globals()["_GROUND"] = {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "gz": _gz, "inside": _inside}
        print("realify_ground: %dx%d grid of %.1f m over %.0fx%.0f m (ground %+.2f m over the old terrain on average, %.2f..%.2f); "
              "%d ribbon points laid, %d paint points, %d poles, %d trees" % (Nx, Ny, _GC, xb - xa, yb - ya, float(np.mean(G - T0)), float(np.min(G - T0)), float(np.max(G - T0)), nrib, npaint, npole, ntree), flush=True)


def _ground_cameras():
    """test cameras marked "ground": true in SM_EXTRA give their heights over the ground, not over the aim: written out as plain heights
    (a new JSON next to the old one, which every later stage reads)"""
    import json
    f = os.environ.get("SM_EXTRA"); g = globals().get("_GROUND")
    if not f or g is None: return
    d = json.load(open(f, encoding="utf-8")); n = 0
    for k, m in d.items():
        if not m.pop("ground", False): continue
        for key in m["keys"]:
            for j in (1, 2):
                x, y, h = key[j]; X, Y = x + c0.x, y + c0.y
                if g["inside"](X, Y): key[j] = [x, y, float(g["gz"](X, Y)) - c0.z + h]
        n += 1
    if n:
        out = os.path.splitext(f)[0] + "_abs.json"; json.dump(d, open(out, "w", encoding="utf-8"), indent=1); os.environ["SM_EXTRA"] = out
        print("realify_ground: %d test cameras set over the ground (%s)" % (n, out), flush=True)


_realify_ground()
_ground_cameras()
