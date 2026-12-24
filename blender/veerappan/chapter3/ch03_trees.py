"""Trees that stand IN the ground (24 Dec, the PC's 20:15 notes): Chapter II's trees without loose leaves, slim bare trees, a wide foot under every trunk, sunk and turned with the slope."""
import ch03_common as Q
from ch03_common import *
from mathutils import kdtree


def tidy(coll, near=.085, least=7):
    """Chapter II's leafy trees, sorted by name, without the leaves that hang loose in the sky (cards with few neighbours)"""
    out = []
    for o in sorted(coll.objects, key=lambda o: o.name):
        me = o.data.copy(); o.data = me; bm = bmesh.new(); bm.from_mesh(me); fs = [f for f in bm.faces if f.material_index == 1]; kd = kdtree.KDTree(len(fs)); cs = [f.calc_center_median() for f in fs]
        for i, c in enumerate(cs): kd.insert(c, i)
        kd.balance(); bad = [f for f, c in zip(fs, cs) if len(kd.find_range(c, near)) < least]; vs = {v for f in bad for v in f.verts}; bmesh.ops.delete(bm, geom=list(vs), context="VERTS"); bm.to_mesh(me); bm.free(); print("[trees]", o.name, "loose leaves out:", len(bad), "of", len(fs), flush=True); out.append(o)
    return out


def bare(mat, kinds=6, seed=21):
    """slim bare trees, each one different: a bent trunk, forks, a few fine branches at the ends. About 1 unit high"""
    rn = random.Random(seed); out = []
    for k in range(kinds):
        runs = []; low = (.30, .42, .36, .26, .46, .34)[k % 6]; r0 = (.024, .020, .027, .022, .019, .025)[k % 6]; bend = rn.uniform(0, 6.28)
        def limb(p, d, l, r, dep, turn):
            up = .16 if dep else .04; q = p + d * l * .5 + Vector((rn.gauss(0, .09) * l, rn.gauss(0, .09) * l, 0)) if dep else p + Vector((0, 0, l * .5)); e = p + d * l + Vector((0, 0, up * l)); r1 = r * (.74 if dep < 4 else .30); runs.append(([tuple(v) for v in Q.spline([p, q, e], 9)], r, r1, 9 if dep < 2 else 6))
            if dep >= 5: return
            runs.append(([(e.x, e.y, e.z + r1 * 1.02 * z) for z in (-1.0, -.86, -.5, 0, .5, .86, 1.0)], r1 * 1.02, r1 * 1.02, -8)); m = 3 if (dep == 0 and k % 3 == 0) or (dep == 3 and rn.random() < .45) else 2
            for i in range(m):
                a = turn + i * 6.283 / m + rn.uniform(-.45, .45); w = rn.uniform(.30, .62) if i == 0 else rn.uniform(.65, 1.10); limb(e, (d + Vector((math.cos(a) * w, math.sin(a) * w, .06))).normalized(), l * (rn.uniform(.72, .90) if i == 0 else rn.uniform(.50, .74)), r1 * (.94 if i == 0 else .70), dep + 1, a + 1.35)
        limb(Vector((0, 0, -.02)), Vector((math.cos(bend) * .14, math.sin(bend) * .14, 1)).normalized(), low, r0, 0, rn.uniform(0, 6)); o = Q.tubes(f"ACV_bare_{k}", runs, mat); top = max(v.co.z for v in o.data.vertices)
        for v in o.data.vertices: v.co /= top
        o["r"] = r0 / top; C.col().objects.unlink(o); out.append(o)
    return out


FADE = False      # True: the foot's upper end melts into the trunk (no ring where it starts)


def fading(mat):
    """a copy of the bark that turns see-through where the attribute "fade" goes to 0"""
    n = mat.name + "_foot"
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = mat.copy(); m.name = n; N, L = m.node_tree.nodes, m.node_tree.links; out = next(q for q in N if q.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "fade"; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(at.outputs["Fac"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); return m


def taper(me):
    """how much a trunk gets thinner per metre, from its first 2 rings"""
    lo = [v.co for v in me.vertices if v.co.z < .005]; r0 = max(Vector((c.x, c.y)).length for c in lo) if lo else .044; e = {}
    for q in me.edges:
        a, b = (me.vertices[i].co for i in q.vertices)
        if min(a.z, b.z) < .005 < .02 < max(a.z, b.z): t = b if b.z > a.z else a; e[tuple(round(x, 5) for x in t)] = t
    if len(e) < 3: return r0, 0.0
    c = sum((Vector(t) for t in e.values()), Vector()) / len(e); r1 = sum((Vector(t) - c).length for t in e.values()) / len(e); return r0, max(0.0, (r0 - r1) / c.z)


def foot(r, mat, name, seed=1, tp=0.0):
    """the wide foot of a trunk of radius r: roots spread, and it goes well under the ground"""
    rn = random.Random(seed); ph, n = rn.uniform(0, 6), 20; V, F, U = [], [], []; prof = ((-9.0, 2.0), (-3.0, 1.95), (-1.0, 1.85), (0, 1.72), (.9, 1.48), (2.0, 1.26), (2.9, 1.13), (3.8, 1.06), (4.6, .99), (5.2, .90))
    if FADE: prof = ((-9.0, 2.0), (-3.0, 1.95), (-1.0, 1.85), (0, 1.72), (.9, 1.48), (1.8, 1.30), (2.8, 1.17), (4.0, 1.09), (5.4, 1.05), (7.0, 1.025), (8.5, 1.015)); mat = fading(mat)
    for z, w in prof:
        for i in range(n): a = i * 6.2832 / n; q = (r - tp * max(0, z) * r) * w * (1 + .16 * (w - 1) * math.cos(4 * a + ph) + .09 * (w - 1) * math.cos(7 * a + 2 * ph)); V.append((q * math.cos(a), q * math.sin(a), z * r))
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i)); U += [(i / n, prof[j][0] * r), ((i + 1) / n, prof[j][0] * r), ((i + 1) / n, prof[j + 1][0] * r), (i / n, prof[j + 1][0] * r)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(U): uv.data[i].uv = c
    if FADE:
        a_ = me.attributes.new("fade", "FLOAT", "POINT"); f_ = [min(1, max(0, (8.0 - z) / 5.0)) for z, w in prof for i in range(n)]; a_.data.foreach_set("value", [q * q * (3 - 2 * q) for q in f_])
    me.polygons.foreach_set("use_smooth", [True] * len(F)); return me


def plant(name, protos, rows, gz, sink=.15, lean=.10, tilt=0.0, seed=1, feet=True):
    """rows (x, y, kind, height). Every trunk leans a little its own way, has a foot and stands `sink` m deep; tilt 1 = turned fully with the slope (bushes)"""
    rn = random.Random(seed); made = {}
    for i, (x, y, k, s) in enumerate(rows):
        src = protos[k]; e = .6; nrm = Vector((gz(x - e, y) - gz(x + e, y), gz(x, y - e) - gz(x, y + e), 2 * e)).normalized(); z = min(gz(x + a, y + b) for a, b in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2))) - sink; a = rn.uniform(0, 6.283); l_ = rn.uniform(.25, 1) * lean; ax = (Vector((0, 0, 1)).lerp(nrm, tilt) + Vector((math.cos(a) * l_, math.sin(a) * l_, 0))).normalized(); R = ax.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rn.uniform(0, 6.283), 4, "Z")
        o = bpy.data.objects.new(f"{name}_{i}", src.data); C.col().objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ R @ Matrix.Scale(s, 4)
        if feet:
            if k not in made: r_, tp = (src["r"], 0.0) if "r" in src else taper(src.data); made[k] = foot(r_, src.data.materials[0], f"ACV_foot_{name}_{k}", k + seed, tp); print("[trees] foot", src.name, round(r_, 4), round(tp, 3), flush=True)
            q = bpy.data.objects.new(f"ACV_foot_{name}_{i}", made[k]); C.col().objects.link(q); q.matrix_world = Matrix.Translation(Vector((x, y, z)) + ax * sink * .7) @ R @ Matrix.Scale(s, 4)


def palm(name, leaf, bark, h=11.0, fronds=13, seed=1):
    """a simple coconut palm: a slim bent trunk with a foot under the ground, big leaves made of a few broad blades. Its origin is on the ground"""
    rn = random.Random(seed); a = rn.uniform(0, 6.28); b = h * rn.uniform(.07, .12); T_ = Q.spline([(0, 0, -.8), (0, 0, 0), (b * .22 * math.cos(a), b * .22 * math.sin(a), h * .35), (b * .62 * math.cos(a), b * .62 * math.sin(a), h * .70), (b * math.cos(a), b * math.sin(a), h)], 26)
    tr = Q.tubes(name + "_trunk", [(T_, .20, .115, 12), ([(0, 0, z) for z in (-.8, -.2, .1, .4, .8)], .34, .17, 12)], bark); top = Vector(T_[-1]); V, F = [], []
    for i in range(fronds):
        an = i * 2.39996 + rn.uniform(-.15, .15); u = i / (fronds - 1); el = math.radians(72 - 88 * u + rn.uniform(-5, 5)); L_ = rn.uniform(3.3, 3.9) * (.72 + .28 * min(1, u * 3)); n = 13; out = Vector((math.cos(an), math.sin(an), 0)); side = Vector((-math.sin(an), math.cos(an), 0)); p = top.copy(); rib = [p.copy()]; dr = []
        for k in range(n):
            e = el - (1.15 + .35 * u) * (k / n) ** 1.35; d = out * math.cos(e) + Vector((0, 0, math.sin(e))); dr.append(d); p = p + d * L_ / n; rib.append(p.copy())
        for k in range(1, n):
            s = k / n; d = dr[k]; up = side.cross(d) * -1; up = up if up.z > 0 else -up; wl = 1.02 * math.sin(math.pi * (.10 + .84 * s)) ** .8 + .10; wd = L_ / n * .93
            for sg in (-1, 1):
                q = (side * sg * .86 + d * .55 - up * .22).normalized(); c = rib[k]; r = len(V); m_ = c + q * wl * .5 - up * .02; t = c + q * wl - Vector((0, 0, .20 * wl)); V += [c - d * wd * .30, c + d * wd * .34, m_ + d * wd * .42, m_ - d * wd * .24, t]; F += [(r, r + 1, r + 2, r + 3), (r + 3, r + 2, r + 4)]
        r = len(V); V += [rib[-1] - dr[-1] * .1 + side * .06, rib[-1] - dr[-1] * .1 - side * .06, rib[-1] + dr[-1] * .5]; F.append((r, r + 1, r + 2)); w = [.045 * (1 - .8 * k / n) for k in range(n + 1)]; r = len(V)
        for k in range(n + 1): V += [rib[k] + side * w[k], rib[k] - side * w[k], rib[k] - Vector((0, 0, w[k] * 1.4))]
        for k in range(n):
            for j in range(3): F.append((r + 3 * k + j, r + 3 * k + (j + 1) % 3, r + 3 * k + 3 + (j + 1) % 3, r + 3 * k + 3 + j))
    lf = K.mesh(name + "_leaves", [tuple(v) for v in V], F, leaf, smooth=False); lf.parent = tr; return tr
