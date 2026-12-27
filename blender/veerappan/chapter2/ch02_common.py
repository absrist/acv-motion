"""Shared pieces for Chapter II, "The Hut" (PC, 2026-12-23): woven-wall hut, wet clearing with puddles, rain, small props.
Everything follows the film's one look (bible 02 to 05). Built on flashback/fb1_common.py.
    import ch02_common as K; C = K.C"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(VEER, "flashback"))
import fb1_common as C
FB, ms, RC = C.FB, C.ms, C.RC
R = random.Random(230)
FOL = FB.ACV + "/Assets/_Channel Assets/Library/03 Textures/Foliage cards (ChatGPT, ours)"


# ---------------------------------------------------------------- materials
def materials():
    M = {}
    M["withy"] = FB.photo_mat("ACV_withy", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (0.5, 0.5, 1), rough=(0.55, 0.85), bump=(0.7, 0.004), coat=(0, .3), gain=1.5)
    M["pole"] = FB.photo_mat("ACV_pole", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (1.0, 1.0, 2.0), coords="BOX", rough=(0.6, 0.9), bump=(0.7, 0.008), coat=(0, .3), gain=1.2)
    M["thatch"] = FB.photo_mat("ACV_thatch", FB.pbr_paths("ACV_thatch"), (1.2, 1.2, 1), rough=(0.6, 0.92), bump=(0.9, 0.02), coat=(0, .3))
    M["tarp"] = FB.photo_mat("ACV_tarp", FB.pbr_paths("ACV_tarpaulin_canvas", FB.VIL), (1.5, 1.5, 1), rough=(0.35, 0.6), bump=(0.6, 0.006), coat=(0, .3))
    M["jute"] = FB.photo_mat("ACV_jute", FB.pbr_paths("ACV_jute"), (0.5, 0.5, 1), rough=(0.7, 0.95), bump=(0.7, 0.004), coat=(0, .3))
    M["mat"] = FB.photo_mat("ACV_reed_mat", FB.pbr_paths("ACV_jute"), (0.8, 0.8, 1), rough=(0.6, 0.9), bump=(0.8, 0.005), coat=(0, .3), gain=1.25)
    M["mud"] = FB.photo_mat("ACV_wet_mud", FB.pbr_paths("ACV_mud_lane_wet", FB.VIL), (2.6, 2.6, 1), rough=(0.38, 0.85), bump=(0.9, 0.03), coat=(0, .3))
    M["steel"] = FB.flat("ACV_tumbler_steel", FB.srgb("#a9aeae"), rough=0.22, metal=1.0, coat=(0, .3))
    M["clay"] = FB.flat("ACV_clay_pot", FB.srgb("#6d665f"), rough=0.75, coat=(0, .3))
    M["black"] = FB.flat("ACV_black_plastic", FB.srgb("#1b1f20"), rough=0.42, coat=(0, .3))
    M["grey"] = FB.flat("ACV_grey_plastic", FB.srgb("#7c8283"), rough=0.38, coat=(0, .3))
    M["glass"] = FB.flat("ACV_lens_glass", FB.srgb("#0a1012"), rough=0.06, coat=(0.5, .05))
    M["rubber"] = FB.flat("ACV_rubber_sole", FB.srgb("#4c4f4f"), rough=0.8, coat=(0, .3))
    M["strap"] = FB.flat("ACV_canvas_bag", FB.srgb("#565b59"), rough=0.85, coat=(0, .3))
    tmp = bpy.data.materials.new("tmp")
    def scan(name, metres):
        pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres); bpy.data.objects.remove(pl); return m_
    M["daub"] = scan("Dry Mud Ground", (1.1, 1.1)); M["leaves"] = scan("Dry Fallen Leaves", (2.0, 2.0))
    FB.desat(M["leaves"], 0.35, 0.30); FB.desat(M["jute"], 0.5, 0.5); FB.desat(M["mat"], 0.5, 0.75); FB.desat(M["daub"], 0.4, 0.75)
    M["water"] = water()
    return M


def water():
    """a puddle: dark, still, mirrors the lamp and the sky; the rain only trembles it"""
    m = bpy.data.materials.new("ACV_puddle"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]
    B.inputs["Base Color"].default_value = (0.010, 0.016, 0.017, 1); B.inputs["Roughness"].default_value = 0.05
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 16.0; nz.inputs["Detail"].default_value = 2.0
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.01
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"]); return m


# ---------------------------------------------------------------- woven wall (real geometry: light comes through the gaps)
def _tube(pts, r, n, V, F, U):
    """append an n-sided tube along pts to the vertex/face/uv lists"""
    b = len(V); pts = np.asarray(pts, float); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    up = np.array([0, 0, 1.0]) if abs(d[0][2]) < 0.8 else np.array([1.0, 0, 0])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    A = np.cross(d, up); L = np.linalg.norm(A, axis=1); carry = L.min() < .25      # the curve runs along `up` somewhere (top and bottom of a wheel): there the ring would flip over and pinch the tube, so it carries its own axis along (27 Dec 2026)
    if carry: q = A[0] if L[0] > .25 else np.cross(d[0], (0, 1.0, 0) if abs(d[0][1]) < .8 else (0, 0, 1.0)); q = q / np.linalg.norm(q)
    for i, p in enumerate(pts):
        if carry: q = q - d[i] * np.dot(q, d[i]); q = q / (np.linalg.norm(q) + 1e-9); a = q; c = np.cross(a, d[i])
        else: a = np.cross(d[i], up); a /= np.linalg.norm(a) + 1e-9; c = np.cross(a, d[i])
        for k in range(n):
            t = 2 * math.pi * k / n; V.append(tuple(p + r * (math.cos(t) * a + math.sin(t) * c)))
    for i in range(len(pts) - 1):
        for k in range(n):
            k2 = (k + 1) % n; F.append((b + i * n + k, b + i * n + k2, b + (i + 1) * n + k2, b + (i + 1) * n + k))
            u0, u1 = k / n * 6.28 * r, (k + 1) / n * 6.28 * r; U.append(((u0, s[i]), (u1, s[i]), (u1, s[i + 1]), (u0, s[i + 1])))


def _mesh(name, V, F, U, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat)
    uv = me.uv_layers.new(name="UVMap").data; off = R.uniform(0, 3); uv.foreach_set("uv", np.asarray([c for q in U for c in q], np.float32).ravel() + off)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); C.col().objects.link(ob); return ob


def wattle(name, p0, p1, top, mat, holes=(), step=0.036, post=0.17, z0=0.03):
    """a wall of sticks woven round upright stakes, from p0 to p1 (x, y). top(s) = the height at s metres along the wall.
    holes = [(s0, s1, z1)]: door openings from the ground up to z1"""
    a, b = np.array([*p0, 0.0]), np.array([*p1, 0.0]); L = np.linalg.norm(b - a); d = (b - a) / L; nrm = np.array([-d[1], d[0], 0.0])
    V, F, U = [], [], []; inh = lambda s, z: any(h0 < s < h1 and z < hz for h0, h1, hz in holes)
    ss = np.arange(0.0, L + 0.01, L / round(L / post))
    for s in ss:                                                 # the stakes
        h = top(s) + R.uniform(-0.02, 0.07); z1 = [hz for h0, h1, hz in holes if h0 < s < h1]; lo = z1[0] if z1 else -0.05
        P = a + d * s; _tube([P + d * R.uniform(-.012, .012) + np.array([0, 0, z]) for z in np.linspace(lo, h, 6)], R.uniform(0.013, 0.019), 6, V, F, U)
    hmax = max(top(s) for s in np.linspace(0, L, 40)); row = 0; z = z0
    while z < hmax:
        r = R.uniform(0.0085, 0.0145); sm = np.arange(0.0, L + 0.001, post / 3); run = []; ph = row % 2; sag = R.uniform(-0.012, 0.012); fr = R.uniform(0, 6)
        lo_gap = R.uniform(0.3, L - 0.3) if R.random() < 0.14 else -1; gw = R.uniform(0.1, 0.5)      # a broken stick here and there
        def flush():
            if len(run) > 3: _tube(run, r, 5, V, F, U)
        for s in sm:
            zz = z + sag * math.sin(s * 1.7 + fr) + R.uniform(-0.003, 0.003)
            if zz > top(s) - 0.01 or inh(s, zz) or (lo_gap > 0 and abs(s - lo_gap) < gw / 2): flush(); run = []; continue
            run.append(a + d * s + nrm * 0.020 * math.cos(math.pi * s / (L / round(L / post)) + math.pi * ph) + np.array([0, 0, zz]))
        flush(); z += step * R.uniform(0.86, 1.18); row += 1
    return _mesh(name, V, F, U, mat)


def daub(name, p0, p1, h, mat, out, holes=()):
    """mud plaster over the lower part of a wall, broken off along its top edge"""
    a, b = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]) * out
    nx, nz = int(L / 0.05), 26; bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); f1, f2 = R.uniform(0, 9), R.uniform(0, 9)
    edge = lambda s: h * (0.80 + 0.20 * math.sin(s * 2.3 + f1) + 0.13 * math.sin(s * 7.1 + f2) + R.uniform(-0.04, 0.04)); E = [edge(i * L / nx) for i in range(nx + 1)]
    G = {}
    for i in range(nx + 1):
        for k in range(nz + 1):
            s, z = i * L / nx, E[i] * k / nz; off = 0.030 + 0.012 * math.sin(s * 5 + z * 9 + f1) + R.uniform(-0.003, 0.003) - 0.026 * (k / nz) ** 5
            p = a + d * s + n * off; G[i, k] = bm.verts.new((p[0], p[1], z - 0.03))
    for i in range(nx):
        s = (i + .5) * L / nx
        if any(h0 - .03 < s < h1 + .03 for h0, h1, _ in holes): continue
        for k in range(nz):
            f = bm.faces.new((G[i, k], G[i + 1, k], G[i + 1, k + 1], G[i, k + 1]))
            for lp in f.loops: lp[uvl].uv = (np.dot(np.array(lp.vert.co[:2]) - a, d), lp.vert.co.z)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    ob = FB.new_obj(name, bm, [mat], smooth=True); so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.02; so.offset = -out; return ob


# ---------------------------------------------------------------- the hut: 4.4 x 3.2 m, ridge along x, door in the front (-y)
HW, HD, EAVE, RIDGE, OVER = 4.4, 3.2, 1.72, 3.05, 0.55
DOOR = (2.55, 3.45, 1.58)                                         # metres along the front wall from its left end, height


def hut(M, tarp=True):
    x0, x1, y0, y1 = -HW / 2, HW / 2, -HD / 2, HD / 2; gable = lambda s: EAVE + (RIDGE - EAVE) * (1 - abs(s - HD / 2) / (HD / 2)) - 0.05
    wattle("ACV_wall_front", (x0, y0), (x1, y0), lambda s: EAVE, M["withy"], holes=[DOOR])
    wattle("ACV_wall_back", (x1, y1), (x0, y1), lambda s: EAVE, M["withy"])
    wattle("ACV_wall_left", (x0, y1), (x0, y0), gable, M["withy"]); wattle("ACV_wall_right", (x1, y0), (x1, y1), gable, M["withy"])
    daub("ACV_daub_front", (x0, y0), (x1, y0), 0.52, M["daub"], -1, holes=[DOOR]); daub("ACV_daub_left", (x0, y1), (x0, y0), 0.60, M["daub"], -1)
    daub("ACV_daub_right", (x1, y0), (x1, y1), 0.55, M["daub"], -1); daub("ACV_daub_back", (x1, y1), (x0, y1), 0.5, M["daub"], -1)
    def post(n, p, q, r): 
        p, q = Vector(p), Vector(q); d = q - p; Mx = Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        FB.bevel(FB.prism_obj("ACV_post_" + n, Mx, d.length, r, [M["pole"]] * 2, n=9, jit=0.08, cap_mi=0, rng=R), 0.008)
    for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))): post(f"c{i}", (x, y, -.1), (x + R.uniform(-.03, .03), y, EAVE + .06), 0.055)
    for i, x in enumerate((x0, x1)): post(f"r{i}", (x, 0, -.1), (x, 0, RIDGE), 0.055)
    dx0, dx1 = x0 + DOOR[0], x0 + DOOR[1]
    for i, x in enumerate((dx0, dx1)): post(f"d{i}", (x, y0 - .02, -.1), (x, y0 - .02, EAVE), 0.042)
    post("dl", (dx0 - .12, y0 - .03, DOOR[2] + .02), (dx1 + .14, y0 - .03, DOOR[2] + .03), 0.036)
    post("ridge", (x0 - .45, 0, RIDGE), (x1 + .45, 0, RIDGE + .02), 0.05)
    for i, y in enumerate((y0, y1)): post(f"e{i}", (x0 - .4, y, EAVE + .03), (x1 + .4, y, EAVE + .02), 0.045)
    ang = math.atan2(RIDGE - EAVE, HD / 2); ca, sa = math.cos(ang), math.sin(ang); LS = (HD / 2 + OVER) / ca; Wt = HW + 0.9
    S = lambda s, x, t, n: Vector((x, s * (t * ca + n * sa), RIDGE + 0.06 - t * sa + n * ca))      # s side, x along the ridge, t down the slope, n off it
    for s in (-1, 1):
        for i in range(9): x = x0 - .3 + (HW + .6) * i / 8; post(f"rf{s}{i}", S(s, x, -.05, -.02), S(s, x + R.uniform(-.05, .05), LS - .12, -.02), 0.028)
        for i in range(6): t = .25 + (LS - .5) * i / 5; post(f"bt{s}{i}", S(s, x0 - .38, t, .02), S(s, x1 + .38, t, .02), 0.017)
        rows, depth = 8, 0.72
        for k in range(rows):                                    # thatch, laid from the eave up: each row covers the one below
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx = 90; t0 = (LS - depth + .10) * (rows - 1 - k) / (rows - 1); n0 = .05 + k * .013
            ph = [R.uniform(0, 6.28) for _ in range(4)]; rag = [R.uniform(-.07, .07) + .025 * math.sin(i * .11 + ph[0]) + .02 * math.sin(i * .83 + ph[1]) for i in range(nx + 1)]; hump = [.010 * math.sin(i * .13 + ph[2]) + .005 * math.sin(i * .71 + ph[3]) + R.uniform(-.005, .005) for i in range(nx + 1)]
            grid = [[bm.verts.new(S(s, -Wt / 2 + Wt * i / nx, t0 + (depth + rag[i]) * q / 4, n0 + .030 * (q / 4) + hump[i])) for i in range(nx + 1)] for q in range(5)]
            for q in range(4):
                for i in range(nx):
                    f = bm.faces.new((grid[q][i], grid[q + 1][i], grid[q + 1][i + 1], grid[q][i + 1]))
                    for lp, (a_, b_) in zip(f.loops, ((i, q), (i, q + 1), (i + 1, q + 1), (i + 1, q))): lp[uvl].uv = (a_ * Wt / nx + k * .37, b_ * depth / 4)
            ob = FB.new_obj(f"ACV_thatch_{s}_{k}", bm, [M["thatch"]], smooth=True); so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.030; so.offset = -1 if s < 0 else 1
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")  # loose straws along the row's lower edge, longest at the eave
            for j in range(1500 if k == 0 else 1100):
                x = R.uniform(-Wt / 2, Wt / 2); l_ = R.uniform(.05, .17) * (1.9 if k == 0 else 1); w = R.uniform(.006, .016); t1 = t0 + depth + R.uniform(-.05, .05)
                p = S(s, x, t1, n0 + .04); dr = R.uniform(.25, .8) if k == 0 else R.uniform(.02, .2); q_ = S(s, x + R.uniform(-.03, .03), t1 + l_ * (1 - dr * .5), n0 + .04 - l_ * dr)
                f = bm.faces.new((bm.verts.new(p - Vector((w, 0, 0))), bm.verts.new(p + Vector((w, 0, 0))), bm.verts.new(q_)))
                for lp, uv_ in zip(f.loops, ((0, 0), (.03, 0), (.015, l_))): lp[uvl].uv = (uv_[0] + x, uv_[1] + R.uniform(0, 1))
            FB.new_obj(f"ACV_thatch_straw_{s}_{k}", bm, [M["thatch"]])
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx = 80      # the ridge roll
    ring = [[bm.verts.new((-Wt / 2 - .02 + (Wt + .04) * i / nx, .23 * math.cos(math.pi * q / 8) * (1 + R.uniform(-.06, .06)), RIDGE + .20 + .15 * math.sin(math.pi * q / 8) + R.uniform(-.012, .012))) for q in range(9)] for i in range(nx + 1)]
    for i in range(nx):
        for q in range(8):
            f = bm.faces.new((ring[i][q], ring[i][q + 1], ring[i + 1][q + 1], ring[i + 1][q]))
            for lp in f.loops: lp[uvl].uv = (lp.vert.co.y * 1.5, lp.vert.co.x)
    FB.new_obj("ACV_thatch_ridge", bm, [M["thatch"]], smooth=True)
    if tarp:                                                      # a plastic sheet thrown over the right half, held down by poles
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx, nt = 46, 40; xa, xb, T = -.35, 2.05, 1.75; G = []
        for j in range(nt + 1):
            t = -T + 2 * T * j / nt; s = -1 if t < 0 else 1; row = []
            for i in range(nx + 1):
                x = xa + (xb - xa) * i / nx; n = .33 - .05 * abs(t) / T * 2 + .022 * math.sin(x * 9 + t * 3) + .014 * math.sin(x * 23 + t * 11) + R.uniform(-.004, .004); tt = abs(t) + (.07 * math.sin(x * 4) if abs(t) > T * .92 else 0)
                p = S(s, x, tt, n); 
                if abs(t) < .18: p = p.lerp(Vector((x, t * .8, RIDGE + .44 - abs(t) * .35)), 1 - abs(t) / .18)
                row.append(bm.verts.new(p))
            G.append(row)
        for j in range(nt):
            for i in range(nx):
                f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
                for lp, (a_, b_) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a_ * .052, b_ * .0875)
        o = FB.new_obj("ACV_tarp", bm, [M["tarp"]], smooth=True); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.006
        for i, x in enumerate((.05, 1.0, 1.8)): post(f"hold{i}", S(-1, x, .1, .39), S(-1, x + R.uniform(-.2, .2), 1.95, .30), 0.022)
    return dict(door=(dx0, dx1, DOOR[2]), front=y0)


# ---------------------------------------------------------------- props
def lathe(name, prof, mat, loc, n=28, thick=0.0):
    bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); ob = FB.new_obj(name, bm, [mat], smooth=True); ob.location = loc
    if thick: so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = thick
    return ob


def tumbler(i, x, y, M, z=0.0): return lathe(f"ACV_tumbler_{i}", [(.030, 0), (.031, .004), (.037, .10), (.0385, .104)], M["steel"], (x, y, z), thick=.0015)


def pot(name, x, y, M, s=1.0, z=0.0):
    p = [(.05, 0), (.13, .03), (.18, .11), (.175, .19), (.12, .255), (.085, .275), (.082, .295), (.105, .32), (.112, .325)]
    return lathe(name, [(r * s, h * s) for r, h in p], M["clay"], (x, y, z), thick=.008)


def flat_mat(name, x, y, w, l, rot, M, z=0.012):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx, ny = 24, 50; f1 = R.uniform(0, 6)
    G = [[bm.verts.new((-w / 2 + w * i / nx, -l / 2 + l * j / ny, .004 + .004 * math.sin(j * .5 + f1) + .002 * math.sin(i * .7) + (.05 * ((i / nx - .9) / .1) ** 2 if i / nx > .9 and j / ny > .6 else 0))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
            for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    ob = FB.new_obj(name, bm, [M["mat"]], smooth=True); ob.location = (x, y, z + .016); ob.rotation_euler.z = rot; so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.006; return ob


def rolled(name, x, y, l, r, rot, mat, z=0.0, turns=5):
    """a rolled mat or blanket: a real spiral"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); n = turns * 22; ny = 10; G = []
    for i in range(n + 1):
        t = i / n; a = t * turns * 2 * math.pi; rr = r * (.16 + .84 * t); G.append([bm.verts.new((rr * math.cos(a) * 1.06, -l / 2 + l * j / ny + .012 * math.sin(a * .5) * (1 if j in (0, ny) else 0), r * .97 + rr * math.sin(a) * .97)) for j in range(ny + 1)])
    s = 0
    for i in range(n):
        ds = (G[i + 1][0].co - G[i][0].co).length
        for j in range(ny):
            f = bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
            for lp, uv_ in zip(f.loops, ((s, j), (s, j + 1), (s + ds, j + 1), (s + ds, j))): lp[uvl].uv = (uv_[0], uv_[1] * l / ny)
        s += ds
    ob = FB.new_obj(name, bm, [mat], smooth=True); ob.location = (x, y, z); ob.rotation_euler.z = rot; so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = r * .11; return ob


def slippers(i, x, y, rot, M, z=0.0):
    """a pair of worn rubber slippers"""
    for sd in (-1, 1):
        bm = bmesh.new(); n = 26; pts = []
        for k in range(n):
            a = 2 * math.pi * k / n; w = .047 - .008 * math.cos(a) * -1; pts.append((sd * .006 * math.cos(a) + w * math.sin(a) * (1 - .18 * (math.cos(a) < 0)), .128 * math.cos(a)))
        lo = [bm.verts.new((px, py, 0)) for px, py in pts]; hi = [bm.verts.new((px, py, .016)) for px, py in pts]; bm.faces.new(lo[::-1]); bm.faces.new(hi)
        for k in range(n): bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
        o = FB.new_obj(f"ACV_slipper_{i}_{sd}", bm, [M["rubber"]]); FB.bevel(o, .004); V, F, U = [], [], []
        for q in (-1, 1): _tube([(0, .062, .016), (q * .018, .045, .036), (q * .036, .005, .034), (q * .046, -.03, .014)], .0045, 6, V, F, U)
        s_ = _mesh(f"ACV_slipper_strap_{i}_{sd}", V, F, U, M["black"]); a = rot + sd * R.uniform(.02, .22); c, sn = math.cos(a), math.sin(a)
        for ob in (o, s_): ob.location = (x + c * sd * .062, y + sn * sd * .062 + R.uniform(-.03, .03) * (ob is o), z); ob.rotation_euler.z = a
        s_.location = o.location


def camcorder(loc, rot_z, M, tilt=0.0, scale=1.0, name="ACV_cam"):
    """a 1999 shoulder-strap video camera, no brand: body, lens with hood, viewfinder, tape door, microphone, hand strap, open side screen. Looks along -Y"""
    root = bpy.data.objects.new(name + "_root", None); C.col().objects.link(root); parts = []
    def b(n, c, s, m_, r=.006): o = C.box(name + "_" + n, c, s, m_, rnd=r); parts.append(o); return o
    def t(n, a, e, r, m_, r2=None): o = C.cyl(name + "_" + n, a, e, r, m_, seg=28, r2=r2); parts.append(o); return o
    b("body", (0, .02, .075), (.085, .20, .105), M["grey"], .014); b("tape", (-.046, .035, .08), (.012, .125, .085), M["black"], .005); b("grip", (-.056, .03, .062), (.02, .135, .035), M["strap"], .009)
    t("lens", (.004, -.075, .078), (.004, -.155, .078), .034, M["black"]); t("hood", (.004, -.152, .078), (.004, -.188, .078), .036, M["black"], .042); t("ring", (.004, -.108, .078), (.004, -.124, .078), .0365, M["grey"])
    t("glass", (.004, -.150, .078), (.004, -.1525, .078), .030, M["glass"]); t("vf", (.0, .05, .148), (.0, .175, .156), .017, M["black"]); t("cup", (0, .172, .156), (0, .20, .158), .019, M["rubber"], .024); b("vfb", (0, .03, .140), (.034, .09, .026), M["black"], .006)
    t("mic", (.012, -.02, .145), (.012, -.115, .145), .0105, M["black"]); b("lcd", (.105, .035, .092), (.118, .008, .072), M["black"], .004); b("btn", (.02, .124, .10), (.02, .006, .02), M["black"], .002); b("bat", (0, .135, .062), (.055, .03, .06), M["black"], .005)
    for o in parts: o.parent = root
    root.location = loc; root.rotation_euler = (tilt, 0, rot_z); root.scale = (scale,) * 3; return root


def bag(x, y, rot, M, z=0.0):
    """a soft canvas shoulder bag, half open"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    for v in bm.verts:
        px, py, pz = v.co; q = 1 - .22 * (abs(px) * 2) ** 4 - .15 * (abs(py) * 2) ** 4; v.co = Vector((px * .46 * (1 - .10 * (pz + .5)), py * .26 * (1 - .25 * (pz + .5)), (pz + .5) * .27 * q)) + Vector([R.uniform(-.004, .004) for _ in range(3)])
        if pz > .49: v.co.z -= .045 * (1 - (2 * abs(px)) ** 2)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)
    o = FB.new_obj("ACV_bag", bm, [M["tarp"]], smooth=True); V, F, U = [], [], []
    _tube([(-.22, 0, .20), (-.26, -.10, .10), (-.18, -.24, .012), (.05, -.30, .010), (.20, -.22, .012), (.25, -.09, .11), (.22, 0, .20)], .009, 6, V, F, U)
    s_ = _mesh("ACV_bag_strap", V, F, U, M["strap"])
    for ob in (o, s_): ob.location = (x, y, z); ob.rotation_euler.z = rot
    o.modifiers.new("s", "SUBSURF").render_levels = 1; return o


def rain(x0, x1, y0, y1, z1, count, frames, name="ACV_rain", speed=0.36, l=0.30, period=2.5, fine=1.0, alpha=.34):
    """falling streaks as geometry (for a doorway, where the rain is behind the wall): the pattern repeats every `period` metres, so it loops"""
    m = bpy.data.materials.new("ACV_rain_streak"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]
    B.inputs["Base Color"].default_value = (.75, .82, .82, 1); B.inputs["Roughness"].default_value = .25; B.inputs["Alpha"].default_value = alpha
    V, F, U = [], [], []; n = int(z1 / period) + 2
    for _ in range(count):
        x, y, z, r = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, period), R.uniform(.0010, .0021) * fine; ll = l * R.uniform(.7, 1.3)
        for k in range(n): _tube([(x, y, z + k * period), (x + .02, y, z + k * period + ll)], r, 3, V, F, U)
    ob = _mesh(name, V, F, U, m); ob.visible_shadow = False
    d = ob.driver_add("location", 2).driver; d.type = "SCRIPTED"; d.expression = f"-((frame*{speed}) % {period})"; return ob


SHRUBS = (5,)


def forest(field, n, area, keep, seed=5, scale=(6.0, 13.0), kinds=(0, 1, 2, 3, 3, 4, 5, 5), TP=None):
    rng = np.random.default_rng(seed); rn = random.Random(seed); X, Y, Z, KD, S = [], [], [], [], []
    for x, y in rng.uniform((area[0], area[2]), (area[1], area[3]), (n, 2)):
        if not keep(x, y): continue
        k = rn.choice(kinds); X.append(x); Y.append(y); Z.append(float(C.ground_z(field, np.array([x]), np.array([y]))[0]) - (.05 if k in SHRUBS else .25)); KD.append(k); S.append(rn.uniform(.7, 1.9) if k in SHRUBS else rn.uniform(*scale))
    return C.scatter(f"ACV_trees_{seed}", TP or C.tree_protos(), np.array(X, np.float32), np.array(Y, np.float32), np.array(KD, np.int32), np.array(S, np.float32), rng.uniform(0, 6.283, len(X)).astype(np.float32), z=np.array(Z, np.float32))


def leaf_cards(cam0, cam1, look, specs, tint=(0.16, 0.22, 0.20)):
    """out-of-focus leaves at the frame's edges (ChatGPT neem sprigs, ours)"""
    m = bpy.data.materials.new("ACV_leafcard"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(FOL, "GPT_ASSET_neem_sprigs_3x3_v1.png"), check_existing=True); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1); L.new(t.outputs["Color"], mx.inputs[6]); L.new(mx.outputs[2], B.inputs["Base Color"]); L.new(t.outputs["Alpha"], B.inputs["Alpha"]); B.inputs["Roughness"].default_value = .6
    mid = Vector(cam0).lerp(Vector(cam1), .55); fwd = (Vector(look) - mid).normalized(); rt = fwd.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fwd)
    for i, (u, v, dist, size, cell) in enumerate(specs):
        c_ = mid + fwd * dist + rt * u * dist * .55 + up * v * dist * .32; bm = bmesh.new(); uvc = bm.loops.layers.uv.new("UVMap"); cu, cv = cell % 3, 2 - cell // 3
        f = bm.faces.new([bm.verts.new(Vector(q) * size / 2) for q in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))])
        for lp, (a_, b_) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvc].uv = ((cu + a_) / 3, (cv + b_) / 3)
        ob = FB.new_obj(f"ACV_leafcard_{i}", bm, [m]); ob.matrix_world = Matrix.Translation(c_) @ fwd.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(R.uniform(-.6, .6), 4, "Z")


def key(ob, path, pairs, index=-1, interp="BEZIER"):
    """keyframes from (frame, value) pairs"""
    for f, v in pairs: 
        if index < 0: setattr(ob, path, v)
        else: getattr(ob, path)[index] = v
        ob.keyframe_insert(path, frame=f, index=index)


def area(name, loc, look, size, energy, colour=None):
    """a big soft light: the sky's glow in the mist, or daylight at a door"""
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = energy; d.color = colour or RC.MOON
    o = bpy.data.objects.new(name, d); C.col().objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = False; return o


def point(name, loc, energy, size=.08):
    d = bpy.data.lights.new(name, "POINT"); d.energy = energy; d.shadow_soft_size = size; o = bpy.data.objects.new(name, d); C.col().objects.link(o); o.location = loc; return o


def grey_leaves(sat=0.12, dim=0.8):
    """the light that shines THROUGH dry grass and leaves keeps the scan's orange (recolour only changes the front): grey it too. Call after recolour"""
    n_ = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree: continue
        N, L = m.node_tree.nodes, m.node_tree.links
        for t in [n for n in N if n.type == "BSDF_TRANSLUCENT"]:
            if t.inputs["Color"].links and not m.name.startswith(("ACV_sheet", "ACV_tarp")):
                h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = dim; L.new(t.inputs["Color"].links[0].from_socket, h.inputs["Color"]); L.new(h.outputs[0], t.inputs["Color"]); n_ += 1
    return n_


def mist_cards(cam, look, specs, colour=(.62, .74, .72)):
    """soft layers of glowing mist between the trees, square to the camera: (distance, strength, how solid, height).  This is what makes a night forest read: trunks go dark against it"""
    d = (Vector(look) - Vector(cam)); d.z = 0; d.normalize(); q = d.to_track_quat("Y", "Z")
    for i, (dist, st, al, h) in enumerate(specs):
        w = dist * 2.6; c = Vector(cam) + d * dist; me = bpy.data.meshes.new(f"ACV_mist_{i}")
        me.from_pydata([(-w / 2, 0, -.6), (w / 2, 0, -.6), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
        for li, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = co
        o = bpy.data.objects.new(f"ACV_mist_{i}", me); C.col().objects.link(o); o.location = (c.x, c.y, 0); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.visible_shadow = False; o.visible_diffuse = False
        m = bpy.data.materials.new(f"ACV_mist_{i}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        out = N.new("ShaderNodeOutputMaterial"); mix = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*colour, 1); em.inputs[1].default_value = st
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
        ry = N.new("ShaderNodeValToRGB"); e = ry.color_ramp; e.interpolation = "EASE"; e.elements[0].position = 0; e.elements[0].color = (.0, .0, .0, 1); e.elements[1].position = 1; e.elements[1].color = (0, 0, 0, 1); k = e.elements.new(.16); k.color = (1, 1, 1, 1); k = e.elements.new(.6); k.color = (.32, .32, .32, 1); L.new(sep.outputs[1], ry.inputs[0])
        rx = N.new("ShaderNodeValToRGB"); e = rx.color_ramp; e.interpolation = "EASE"; e.elements[0].color = (0, 0, 0, 1); e.elements[1].color = (0, 0, 0, 1); k = e.elements.new(.3); k.color = (.3, .3, .3, 1); k = e.elements.new(.62); k.color = (1, 1, 1, 1); L.new(sep.outputs[0], rx.inputs[0])      # one soft patch of sky glow, right of the hut
        no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.4; no.inputs["Detail"].default_value = 4; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.6, .8, 1); mp.inputs["Location"].default_value = (i * 3.7, i * 1.9, 0); L.new(tc.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], no.inputs["Vector"])
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(ry.outputs[0], a.inputs[0]); L.new(rx.outputs[0], a.inputs[1]); b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; L.new(a.outputs[0], b.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .45; mr.inputs[4].default_value = 1.0; L.new(no.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs[1])
        g = N.new("ShaderNodeMath"); g.operation = "MULTIPLY"; L.new(b.outputs[0], g.inputs[0]); g.inputs[1].default_value = al
        L.new(g.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0]); me.materials.append(m)


def point_flame(strength=45.0):
    """PC, 23 Dec: the lantern's flame as a small pointed flame on its wick. The old one read as a ball: the globe was a solid lens and showed the lamp's
    round light through it. Call after FB.lantern(), before recolour."""
    o = bpy.data.objects["ACV_lantern_flame"]; prof = [(0, -.015), (.0046, -.012), (.0070, -.005), (.0064, .003), (.0042, .012), (.0019, .021), (0, .029)]; n = 20; V, F = [], []
    for r, z in prof: V += [(r * math.cos(2 * math.pi * i / n) + .0016 * max(0, z / .029) ** 2, .62 * r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    mt = o.data.materials[0]; me = bpy.data.meshes.new("ACV_lantern_flame"); me.from_pydata(V, [], F); me.materials.append(mt); me.polygons.foreach_set("use_smooth", [True] * len(F)); o.data = me
    em = next(x for x in mt.node_tree.nodes if x.type == "EMISSION"); em.inputs["Strength"].default_value = strength; em.inputs["Color"].default_value = (1.0, .55, .20, 1)
    b = next(x for x in bpy.data.materials["ACV_lantern_glass"].node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["IOR"].default_value = 1.03; b.inputs["Roughness"].default_value = .02; b.inputs["Coat Weight"].default_value = .25
    for l in bpy.data.objects:
        if l.type == "LIGHT" and l.name.startswith("ACV_lantern"): l.visible_transmission = False; l.visible_camera = False
