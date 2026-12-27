import bpy, sys, numpy as np, math
sc = bpy.context.scene; sc.frame_set(20); dg = bpy.context.evaluated_depsgraph_get()
o = next(o for o in sc.objects if o.name.startswith("ACV_gang_a_body")); ev = o.evaluated_get(dg); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); M = np.array(ev.matrix_world); w = a @ M[:3, :3].T + M[:3, 3]
r = o.parent
while r.parent: r = r.parent
R = np.array(r.matrix_world); f = R[:3, 1] / np.linalg.norm(R[:3, 1]); sd = R[:3, 0] / np.linalg.norm(R[:3, 0]); rel = w - R[:3, 3]; y = rel @ f; x = rel @ sd; lo = w[:, 2] < w[:, 2].min() + .10
Y, X, Z = y[lo], x[lo], w[lo, 2]; cut = (Y.min() + Y.max()) / 2; print("HEEL root", r.name, "y %.2f..%.2f cut %.2f" % (Y.min(), Y.max(), cut))
for nm, m in (("back foot", Y < cut), ("front foot", Y >= cut)):
    yy, zz = Y[m], Z[m]; n = 6; e = np.linspace(yy.min(), yy.max(), n + 1); print("HEEL", nm, "from heel to toe, lowest z:", ["%.3f" % zz[(yy >= e[i]) & (yy <= e[i + 1])].min() for i in range(n)], "length %.2f" % (yy.max() - yy.min()))
