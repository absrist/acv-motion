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
    for z, w in prof:
        for i in range(n): a = i * 6.2832 / n; q = (r - tp * max(0, z) * r) * w * (1 + .16 * (w - 1) * math.cos(4 * a + ph) + .09 * (w - 1) * math.cos(7 * a + 2 * ph)); V.append((q * math.cos(a), q * math.sin(a), z * r))
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i)); U += [(i / n, prof[j][0] * r), ((i + 1) / n, prof[j][0] * r), ((i + 1) / n, prof[j + 1][0] * r), (i / n, prof[j + 1][0] * r)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(U): uv.data[i].uv = c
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
