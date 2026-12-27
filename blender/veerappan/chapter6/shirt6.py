"""A real shirt on a wooden hanger (PC, 27 Dec 2026): 2 panels and 2 half sleeves, cut and sewn like a shirt, hung up by a cloth simulation (5 times bigger, then scaled down).
On top: placket, buttons, 2 chest pockets with flaps, shoulder straps, collar. They follow the folds. A plain khaki uniform shirt: no badge, no name, no number.
  import shirt6 as SH;  e = SH.uniform("ACV_uni", (x, y, z of the hanger's middle), turn, cloth material, button material, wood, iron)
The front looks to -y, the wall is behind it at y + WALL. The settled shape is kept in data/shirt_v1.npz (env SHIRT=1 simulates again)."""
import os, math, time
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); NPZ = os.path.join(HERE, "data", "shirt_v1.npz"); BIG = 5.0; WALL = .058
HW, SHW, LEN, DROP, NECK, NF, NB = .268, .222, .735, .045, .078, .072, .016      # half width, half shoulder, length, how far the shoulders slope, half neck, neck cut in front and behind
ARM, SL, CUFF, ANG = .235, .235, .172, 52      # armhole, sleeve length, its width at the end, how steep it hangs in the pattern
NI, NJ, NK = 52, 70, 22
JA = int(round(NJ * (1 - ARM / (LEN - DROP))))      # the row of the armpit
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def pattern():
    """points, faces, and the index grids: B[side][j, i] body, S[side][(-1, 1)][r, k] sleeves (r from the armpit to the shoulder, k outwards)"""
    P, F = [], []; add = lambda p: (P.append(tuple(float(q) for q in p)), len(P) - 1)[1]; u = np.linspace(-1, 1, NI + 1); v = np.linspace(0, 1, NJ + 1); B = {}
    side = lambda j: HW if j <= JA else HW + (SHW - HW) * ((j - JA) / (NJ - JA)) ** .7 - .020 * math.sin(math.pi * (j - JA) / (NJ - JA))      # the armhole is cut in a little
    def place(s, i, j):
        w = side(j); x = u[i] * w; ax = abs(x) / SHW; top = -DROP * min(1.0, ax); nk = float(ss((NECK - abs(x)) / .022 + .5)); cut = (NF if s < 0 else NB) * math.sqrt(max(0.0, 1 - (x / NECK) ** 2)) if abs(x) < NECK else 0.0; z = -LEN + v[j] * (LEN + top - cut); t = max(0.0, (j - JA) / (NJ - JA))
        body = math.sqrt(max(0.0, 1 - u[i] ** 2)) * max(math.sqrt(min(1.0, (1 - v[j]) / .10)), nk * .9); arm = math.sin(math.pi * t) if j > JA else 0.0
        return x, s * (.034 * body + .024 * arm * abs(u[i]) ** 6), z
    for s in (-1, 1):
        G = np.zeros((NJ + 1, NI + 1), int)
        for j in range(NJ + 1):
            for i in range(NI + 1):
                x = u[i] * side(j); sewn = (i in (0, NI) and j <= JA) or (j == NJ and abs(x) >= NECK - .002)
                G[j, i] = B[-1][j, i] if s == 1 and sewn else add(place(s, i, j))
        B[s] = G
        for j in range(NJ):
            for i in range(NI): q = (G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]); F.append(q if s < 0 else q[::-1])
    S = {-1: {}, 1: {}}; R = NJ - JA
    for a in (-1, 1):
        for s in (-1, 1):
            col = B[s][JA:, 0 if a < 0 else NI]; G = np.zeros((R + 1, NK + 1), int); G[:, 0] = col; d = Vector((a * math.cos(math.radians(ANG)), 0, -math.sin(math.radians(ANG)))); tip = Vector((a * SHW, 0, -DROP)) + d * SL; n = Vector((-a * math.sin(math.radians(ANG)), 0, -math.cos(math.radians(ANG)))); low = tip + n * CUFF
            for r in range(R + 1):
                t = r / R; p0 = Vector(P[col[r]]); end = low.lerp(tip, t)
                for k in range(1, NK + 1):
                    if s == 1 and r in (0, R): G[r, k] = S[a][-1][r, k]; continue
                    q = p0.lerp(end, k / NK); G[r, k] = add((q.x, s * .024 * math.sin(math.pi * t), q.z))
            S[a][s] = G
            for r in range(R):
                for k in range(NK): q = (G[r, k], G[r, k + 1], G[r + 1, k + 1], G[r + 1, k]); F.append(q if (s < 0) == (a > 0) else q[::-1])
    return np.array(P), [tuple(int(i) for i in f) for f in F], B, S


def simulate(P, F, log=print):
    sc = bpy.context.scene; f0 = sc.frame_current; tmp = []
    def ob(n, V, Fc): me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in V], [], Fc); me.update(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); tmp.append(o); return o
    rg = np.random.default_rng(5); Q_ = P * BIG; w = np.sin(P[:, 0] * 23 + 1.3) * np.sin(P[:, 2] * 11 + .4); Q_[:, 1] += .018 * w + .002 * rg.standard_normal(len(P)); o = ob("sim_shirt", Q_, F); END = int(os.environ.get("SHEND", "110"))
    # the hanger's bar as a collider: a bent rod just under the shoulder seams; the wall behind
    xs = np.linspace(-.200, .200, 33); path = [(x * BIG, 0.0, (-.016 - DROP * abs(x) / SHW - .004 * (abs(x) / .2) ** 3) * BIG) for x in xs]; V = []; Fc = []; nr = 10; r = .0085 * BIG
    for x, y, z in path: V += [(x, y + r * 1.2 * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, nr, endpoint=False)]
    Fc = [(i * nr + k, i * nr + (k + 1) % nr, (i + 1) * nr + (k + 1) % nr, (i + 1) * nr + k) for i in range(len(path) - 1) for k in range(nr)] + [tuple(range(nr))[::-1], tuple(range((len(path) - 1) * nr, len(path) * nr))]
    h = ob("sim_bar", V, Fc); wl = ob("sim_wall", [(-3, WALL * BIG, -6), (3, WALL * BIG, -6), (3, WALL * BIG, 2), (-3, WALL * BIG, 2)], [(0, 1, 2, 3)])
    for c, th in ((h, .010), (wl, .012)): c.modifiers.new("c", "COLLISION"); c.collision.thickness_outer = th; c.collision.cloth_friction = 22; c.collision.damping = .4
    vg = o.vertex_groups.new(name="pin"); pin = [i for i, p in enumerate(P) if NECK - .004 < abs(p[0]) < NECK + .040 and p[2] > -DROP * abs(p[0]) / SHW - .002 and p[2] > -.03]; vg.add(pin, .55, "REPLACE")      # beside the collar it sits on the hanger and doesn't slide off to 1 side
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.vertex_group_mass = "pin"; s.pin_stiffness = .8; s.quality = int(os.environ.get("SHQ", "7")); s.mass = .28; s.tension_stiffness = s.compression_stiffness = 30; s.shear_stiffness = 14; s.bending_stiffness = float(os.environ.get("SHBEND", "1.4")); s.bending_damping = .9; s.tension_damping = s.compression_damping = 8; s.air_damping = 1.8; q = c.collision_settings; q.use_self_collision = True; q.self_distance_min = .010; q.distance_min = .008; q.collision_quality = 3; c.point_cache.frame_start = 1; c.point_cache.frame_end = END; t_ = time.time()
    for f in range(1, END + 1):
        sc.frame_set(f)
        if f in (3, 10) or f % 20 == 0: log("shirt frame", f, "of", END, round(time.time() - t_, 1), "s")
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float) / BIG
    for t in tmp: bpy.data.objects.remove(t)
    sc.frame_set(f0); return co


def smooth(co, F, n):      # the simulation buckles 1 cell wide: smoothing takes only that out (Taubin: forth and back, it doesn't shrink)
    E_ = np.array(list({tuple(sorted((f[i], f[(i + 1) % 4]))) for f in F for i in range(4)})); deg = np.bincount(E_.ravel(), minlength=len(co)).astype(float)[:, None]
    for i in range(2 * n): a = np.zeros_like(co); np.add.at(a, E_[:, 0], co[E_[:, 1]]); np.add.at(a, E_[:, 1], co[E_[:, 0]]); co = co + (.50 if i % 2 == 0 else -.44) * (a / deg - co)
    return co


def uniform(name, at, turn, cloth, button, wood, iron, coll=None, log=print, straps=True):
    P, F, B, S = pattern(); os.makedirs(os.path.dirname(NPZ), exist_ok=True)
    if os.path.exists(NPZ) and not os.environ.get("SHIRT") and len(np.load(NPZ)["co"]) == len(P): co = np.load(NPZ)["co"]
    else: co = simulate(P, F, log); np.savez_compressed(NPZ, co=co.astype(np.float32))
    co = smooth(np.asarray(co, float), F, int(os.environ.get("SHSM", "2"))); coll = coll or bpy.context.scene.collection; root = bpy.data.objects.new(name, None); coll.objects.link(root); root.location = at; root.rotation_euler = (0, 0, turn); log("shirt", len(P), "points, spread", np.round(co.min(0), 3), np.round(co.max(0), 3))
    def ob(n, V, Fc, m, thick=0.0, sub=0, bev=0.0):
        me = bpy.data.meshes.new(name + n); me.from_pydata([tuple(float(q) for q in p) for p in V], [], Fc); me.materials.append(m); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update(); o = bpy.data.objects.new(name + n, me); coll.objects.link(o); o.parent = root
        if thick: q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = thick; q.offset = 0
        if sub: q = o.modifiers.new("s", "SUBSURF"); q.levels = 1; q.render_levels = sub
        return o
    ob("_shirt", co, F, cloth, .0011, 2)
    # what lies on the front: a piece of the front panel, looked up between its points and lifted off it
    G = co[B[-1]]; gx, gz = np.gradient(G, axis=1), np.gradient(G, axis=0); NN = np.cross(gx, gz); NN /= np.linalg.norm(NN, axis=2, keepdims=True) + 1e-9; NN *= np.sign(-(NN[..., 1].mean())) or 1
    def look(A, i, j): i, j = min(max(i, 0), NI - 1e-4), min(max(j, 0), NJ - 1e-4); a, b = int(j), int(i); f, g = j - a, i - b; return A[a, b] * (1 - f) * (1 - g) + A[a, b + 1] * (1 - f) * g + A[a + 1, b] * f * (1 - g) + A[a + 1, b + 1] * f * g
    def patch(n, i0, i1, j0, j1, lift, thick=.0012, nx=16, ny=16, cut=0.0):
        V = []
        for b in range(ny + 1):
            for a in range(nx + 1): fx, fy = a / nx, b / ny; jj = j0 + (j1 - j0) * fy - cut * (1 - abs(2 * fx - 1)) * (1 - fy); V.append(look(G, i0 + (i1 - i0) * fx, jj) + look(NN, i0 + (i1 - i0) * fx, jj) * lift)
        return ob(n, V, [(b * (nx + 1) + a, b * (nx + 1) + a + 1, (b + 1) * (nx + 1) + a + 1, (b + 1) * (nx + 1) + a) for b in range(ny) for a in range(nx)], cloth, thick, 1)
    ci, cj = NI / (2 * HW), NJ / LEN; mid = NI / 2; patch("_placket", mid - .016 * ci, mid + .016 * ci, .2, NJ - .3, .0016, nx=4, ny=60)
    def knob(n, i, j, r=.0058, lift=.0030): p = look(G, i, j); w = look(NN, i, j); bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=.0022, location=(0, 0, 0)); o = bpy.context.object; o.name = name + n; o.data.materials.append(button); [c.objects.unlink(o) for c in list(o.users_collection)]; coll.objects.link(o); o.parent = root; o.matrix_local = Matrix.Translation(Vector(p + w * lift)) @ Vector(w).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for q in (.10, .27, .43, .58, .73, .87): knob("_btn", mid, q * NJ)
    for a in (-1, 1): c_ = mid + a * .125 * ci; patch("_pocket", c_ - .056 * ci, c_ + .056 * ci, NJ * .57, NJ * .57 + .130 * cj, .0016, cut=0); patch("_flap", c_ - .058 * ci, c_ + .058 * ci, NJ * .57 + .098 * cj, NJ * .57 + .136 * cj, .0036, ny=6, cut=.8); knob("_pbtn", c_, NJ * .57 + .106 * cj, .0052, .0052)
    # the straps on the shoulders: across the seam, from the collar to the sleeve
    Gb = co[B[1]]
    if straps:
        for a in (-1, 1):
            V = []; nx, ny = 16, 6
            for k in range(nx + 1):
                x = NECK + .010 + (SHW - NECK - .016) * k / nx; i = mid + a * x / SHW * mid; hw = 2.0 * (1 - .22 * (1 - k / nx)) * (1.0 if k > 0 else .55)
                for b in range(ny + 1): e = (b / ny * 2 - 1) * hw; p = look(G, i, NJ + e) if e < 0 else look(Gb, i, NJ - e); V.append(p + np.array([0, -.0016 if e < 0 else .0016, .0030]))
            ob("_strap", V, [(k * (ny + 1) + b, k * (ny + 1) + b + 1, (k + 1) * (ny + 1) + b + 1, (k + 1) * (ny + 1) + b) for k in range(nx) for b in range(ny)], cloth, .0016, 1)
    # the collar: a band that stands up from the neck, then folds over, with 2 points in front
    ni = [i for i in range(NI + 1) if abs(np.linspace(-1, 1, NI + 1)[i] * SHW) <= NECK + .001]; fr = [co[B[-1][NJ, i]] for i in ni]; bk = [co[B[1][NJ, i]] for i in ni]; half = len(ni) // 2; ring = fr[half:] + bk[::-1][0 if np.linalg.norm(fr[-1] - bk[-1]) > 1e-4 else 1:] ; ring = ring + fr[:half + 1][(0 if np.linalg.norm(fr[0] - bk[0]) > 1e-4 else 1):]; ring = np.array(ring); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]; tt = np.linspace(0, d[-1], 49); ring = np.stack([np.interp(tt, d, ring[:, k]) for k in range(3)], 1)
    for _ in range(4): ring[1:-1] = ring[1:-1] * .5 + (ring[:-2] + ring[2:]) * .25
    c0 = ring.mean(0); V = []; prof = 7
    for k, p in enumerate(ring):
        t = k / 48; f = abs(2 * t - 1); out = p - c0; out[2] = 0; out /= np.linalg.norm(out) + 1e-9; stand = .030 - .006 * f; fall = .040 + .026 * float(ss((f - .72) / .28)); side_ = np.array([(1 if t < .5 else -1) * .022 * float(ss((f - .80) / .20)), 0, 0])
        V += [p + out * .000 + np.array([0, 0, 0]), p + out * -.002 + np.array([0, 0, stand * .6]), p + out * .000 + np.array([0, 0, stand]), p + out * .006 + np.array([0, 0, stand + .001]), p + out * .011 + np.array([0, 0, stand - .006]) + side_ * .2, p + out * .016 + np.array([0, 0, stand - fall * .55]) + side_ * .6, p + out * .021 + np.array([0, 0, stand - fall]) + side_]
    ob("_collar", V, [(k * prof + b, k * prof + b + 1, (k + 1) * prof + b + 1, (k + 1) * prof + b) for k in range(48) for b in range(prof - 1)], cloth, .0014, 1)
    # the hanger: what one sees of it is its hook
    def tube(n, pts, r, m): cu = bpy.data.curves.new(name + n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); [setattr(sp.points[i], "co", (*p, 1)) for i, p in enumerate(pts)]; sp.use_endpoint_u = True; sp.order_u = 4; cu.materials.append(m); o = bpy.data.objects.new(name + n, cu); coll.objects.link(o); o.parent = root; return o
    tube("_bar", [(x, 0, -.016 - DROP * abs(x) / SHW) for x in np.linspace(-.2, .2, 13)], .0080, wood); tube("_hook", [(0, 0, -.018), (0, 0, .030), (0, .001, .060), (.002, .004, .078), (.016, .010, .090), (.028, .014, .104), (.016, .018, .120), (0, .022, .116), (-.006, .024, .108)], .0021, iron)
    return root
