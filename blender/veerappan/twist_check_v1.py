"""Pinched or twisted tubes: wheels, horns, arches, handles (PC, 27 Dec 2026). No rendering, about 3 s a scene.
A side of the tube whose 2 ends point in opposite directions = the ring flipped over there.
  blender -b scene.blend -y --python twist_check_v1.py -- [name]        prints TWIST name | object  number of bad sides, where, how big"""
import bpy, os, sys
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; n = a[0] if a else os.path.basename(bpy.data.filepath)[:-6]; seen = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render or not o.data.polygons: continue
    me = o.data
    if me.name in seen: seen[me.name][1].append(o.name); continue
    F = np.zeros(len(me.polygons), int); me.polygons.foreach_get("loop_total", F)
    if not (F == 4).any() or len(F) > 3_000_000: continue
    st = np.zeros(len(F), int); me.polygons.foreach_get("loop_start", st); li = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", li); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); q = st[F == 4]
    v = [co[li[q + k]] for k in range(4)]; e = v[1] - v[0], v[2] - v[3]; g = v[3] - v[0], v[2] - v[1]; l = lambda x: np.linalg.norm(x, axis=1) + 1e-12
    c1, c2 = (e[0] * e[1]).sum(1) / (l(e[0]) * l(e[1])), (g[0] * g[1]).sum(1) / (l(g[0]) * l(g[1])); bad = ((c1 < -.3) & (l(e[0]) > 2e-4) & (l(e[1]) > 2e-4)) | ((c2 < -.3) & (l(g[0]) > 2e-4) & (l(g[1]) > 2e-4))
    # a ring that shrank to a point between 2 full rings: its zero-long side belongs to 2 quads that are both open at the other end (the tip of a leaf or a cone belongs to 1)
    ix = [li[q + k] for k in range(4)]; P0 = [(ix[0], ix[1], l(e[0]), l(e[1])), (ix[3], ix[2], l(e[1]), l(e[0])), (ix[0], ix[3], l(g[0]), l(g[1])), (ix[1], ix[2], l(g[1]), l(g[0]))]; K_, W_, Q_ = [], [], []
    for i, j, s0, s1 in P0: z = (s0 < 2e-5) & (s1 > 1e-3) & (i != j); K_.append(np.minimum(i, j)[z] * len(co) + np.maximum(i, j)[z]); W_.append(s1[z]); Q_.append(np.nonzero(z)[0])
    K_, W_, Q_ = map(np.concatenate, (K_, W_, Q_)); un, iv, ct = np.unique(K_, return_inverse=True, return_counts=True); two = ct[iv] >= 2 if len(K_) else np.zeros(0, bool)
    if two.any(): bad[Q_[two]] = True
    if bad.sum(): c = (v[0] + v[2])[bad] / 2; seen[me.name] = [int(bad.sum()), [o.name], np.round(np.array(o.matrix_world @ __import__("mathutils").Vector(c.mean(0))), 2).tolist(), float(max(l(e[0])[bad].max(), l(g[0])[bad].max()))]
hits = [(k, v) for k, v in seen.items() if v[0]]
for k, v in sorted(hits, key=lambda t: -t[1][3])[:8]: print("TWIST %-12s | %-34s %4d bad sides, up to %.3f m, near %s, %d objects" % (n, v[1][0][:34], v[0], v[3], v[2], len(v[1])), flush=True)
if not hits: print("TWIST %-12s | none" % n, flush=True)
