"""A box that lies on a rounded stone sinks into it, or hangs in the air at its corners. This gives the stone a flat bed exactly under the box (PC, 29 Dec 2026, VI S13).
  blender -b <in.blend> -y --python flat_bed.py -- <out.blend | -> <stone object> <box object> [margin .010] [soft edge .10]
The bed lies at the box's own lowest point. Only the stone's upper side moves; its texture stays where it is."""
import bpy, bmesh, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, sn, bn = a[:3]; MA = float(a[3]) if len(a) > 3 else .010; SO = float(a[4]) if len(a) > 4 else .10
st, bx = bpy.data.objects[sn], bpy.data.objects[bn]; bpy.context.view_layer.update(); M = bx.matrix_world; I = M.inverted(); cs = [Vector(c) for c in bx.bound_box]
lo = [min(c[i] for c in cs) for i in range(3)]; hi = [max(c[i] for c in cs) for i in range(3)]; sc = M.to_scale(); Z = min((M @ c).z for c in cs)
if st.data.users > 1: st.data = st.data.copy()
W = st.matrix_world; WI = W.inverted()
def dist(p):
    q = I @ Vector((p.x, p.y, M.translation.z)); dx = max(lo[0] - q.x, q.x - hi[0], 0) * sc.x; dy = max(lo[1] - q.y, q.y - hi[1], 0) * sc.y; return math.hypot(dx, dy)
bm = bmesh.new(); bm.from_mesh(st.data); bm.normal_update()
for r in range(3):
    E = {e for f in bm.faces if (W.to_3x3() @ f.normal).z > .1 and min(dist(W @ v.co) for v in f.verts) < MA + SO * 1.3 for e in f.edges if (W @ e.verts[0].co - W @ e.verts[1].co).length > .012}
    if E: bmesh.ops.subdivide_edges(bm, edges=list(E), cuts=1, use_grid_fill=True)
bm.normal_update(); n = 0; before = [0, 0]
for v in bm.verts:
    p = W @ v.co; d = dist(p)
    if d > MA + SO or (W.to_3x3() @ v.normal).z < .1: continue
    if d <= 0: before = [min(before[0], p.z - Z), max(before[1], p.z - Z)]
    u = min(max((d - MA) / SO, 0), 1); w = 1 - u * u * (3 - 2 * u); p.z = p.z * (1 - w) + (Z - .0004) * w; v.co = WI @ p; n += 1
bm.normal_update(); bm.to_mesh(st.data); st.data.update(); bm.free()
print("[bed] the box's underside z %.4f; the stone under it lay %.1f to %+.1f mm from it; %d points moved, %d points now" % (Z, before[0] * 1000, before[1] * 1000, n, len(st.data.vertices)), flush=True)
if out != "-": bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("[bed] saved", out, flush=True)
