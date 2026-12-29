"""Leaves that hang loose in the picture: a leaf card (or twig card) with hardly another leaf round it, belonging to no branch you can see.   (PC, 29 Dec 2026: a twig stood in the sky over VIII S03, another grew out of the lamp post in S04)
  blender -b scene.blend -y --python loose_leaves.py -- [NAME] [number of pictures = 5] [least size in pixels = 34]
Prints per scene: picture, x, y (1080p), size in pixels, distance, object, polygon, what is behind it. Take it out with  leaf_out.py -- OUT.blend OBJECT POLYGON   and render only that spot again with patch_part.py + paste_part.py"""
import bpy, sys, os, time, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; NAME = a[0] if a else os.path.basename(bpy.data.filepath)[:-6]; NP = int(a[1]) if len(a) > 1 else 5; LEAST = float(a[2]) if len(a) > 2 else 34
sc = bpy.context.scene; cam = sc.camera; f0, f1 = sc.frame_start, sc.frame_end; F = sorted({round(f0 + (f1 - f0) * k / max(1, NP - 1)) for k in range(NP)}); T0 = time.time(); K = {}; found = {}; CELL = 24
def leafy(n): n = n.lower(); return any(w in n for w in ("leaf", "leaves", "foliage", "frond", "twig", "needle")) and not any(w in n for w in ("floor", "litter", "ground", "fallen"))
def mesh(ob):
    me = ob.data; k = (me.name, len(me.polygons))
    if k not in K:
        n = len(me.polygons); g = [bool(m) and leafy(m.name) for m in me.materials]
        if not n or not any(g): K[k] = None
        else:
            mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi); lf = np.nonzero(np.array(g + [False])[np.minimum(mi, len(g))])[0]; c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c); ar = np.empty(n, np.float32); me.polygons.foreach_get("area", ar); K[k] = (c.reshape(n, 3)[lf], ar[lf], lf, [m.name for m in me.materials][0])
    return K[k]
for f in F:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); C = cam.evaluated_get(dg).matrix_world.copy(); Mi = np.array(C.inverted()); fr = cam.data.view_frame(scene=sc); zx = max(abs(v.x / v.z) for v in fr); zy = max(abs(v.y / v.z) for v in fr); X = []; Y = []; Z = []; SZ = []; WHO = []; IDX = []; names = []
    for i in dg.object_instances:
        ob = i.object
        if ob.type != "MESH" or (not i.is_instance and ob.hide_render): continue
        q = mesh(ob)
        if q is None: continue
        T = Mi @ np.array(i.matrix_world); p = q[0] @ T[:3, :3].T + T[:3, 3]; z = -p[:, 2]; ok = z > .3
        if not ok.any(): continue
        zz = np.where(ok, z, 1); x = p[:, 0] / zz / zx; y = p[:, 1] / zz / zy; ok &= (np.abs(x) < 1.06) & (np.abs(y) < 1.06)
        if not ok.any(): continue
        s = abs(np.linalg.det(T[:3, :3])) ** (1 / 3); j = np.nonzero(ok)[0]; X.append(x[j] * 960 + 960); Y.append(540 - y[j] * 540); Z.append(z[j]); SZ.append(np.sqrt(q[1][j]) * s / z[j] / zx * 960); WHO.append(np.full(len(j), len(names))); IDX.append(q[2][j]); names.append((ob.name, q[3]))
    if not X: continue
    X, Y, Z, SZ, WHO, IDX = map(np.concatenate, (X, Y, Z, SZ, WHO, IDX)); gx = ((X + 120) // CELL).astype(int); gy = ((Y + 120) // CELL).astype(int); gz = np.clip((np.log(np.maximum(Z, .3) / .3) / np.log(1.22)).astype(int), 0, 39); gy = np.clip(gy, 0, 59); gx = np.clip(gx, 0, 94); H = np.zeros((40, 60, 95), np.float32); np.add.at(H, (gz, gy, gx), 1)      # only leaves at a similar distance count as neighbours: a near twig in front of a far tree is loose too
    def box(R): P = np.pad(H, ((1, 1), (R, R), (R, R))); return sum(P[1 + dz:41 + dz, R + dy:R + dy + 60, R + dx:R + dx + 95] for dz in (-1, 0, 1) for dy in range(-R, R + 1) for dx in range(-R, R + 1))
    n = np.where(SZ < 70, box(3)[gz, gy, gx], box(5)[gz, gy, gx]); A = H.sum(0); Q = np.pad(A, 3); N3 = sum(Q[3 + dy:63 + dy, 3 + dx:98 + dx] for dy in range(-3, 4) for dx in range(-3, 4))[gy, gx]      # N3 = every leaf within 70 pixels, near or far
    for k in np.nonzero(((n <= 2) | (N3 <= 3)) & (SZ > LEAST) & (X > 0) & (X < 1920) & (Y > 0) & (Y < 1080))[0][:60]:
        o = C.translation; t = C @ Vector(((X[k] - 960) / 960 * zx * Z[k], (540 - Y[k]) / 540 * zy * Z[k], -Z[k])); d = (t - o); L = d.length; d.normalize(); h = sc.ray_cast(dg, o + d * .02, d, distance=L * .97)
        if h[0]: continue
        b = sc.ray_cast(dg, t + d * .05 * max(.2, L / 10), d); found.setdefault((names[WHO[k]], int(IDX[k])), []).append((f, round(float(X[k])), round(float(Y[k])), round(float(SZ[k])), round(float(Z[k]), 1), int(n[k]), b[4].name if b[0] else "sky"))
for (who, idx), L in sorted(found.items(), key=lambda q: -max(w[3] for w in q[1])): print("[loose] %s | %s polygon %d | " % (NAME, who[0], idx) + "; ".join("picture %d at %d,%d size %d, %.1f m, %d near, behind: %s" % w for w in L))
print("[loose] %s | %s loose of %d kinds of leaf mesh, pictures %s, %.0f s" % (NAME, len(found) or "nothing", sum(v is not None for v in K.values()), F, time.time() - T0), flush=True)
