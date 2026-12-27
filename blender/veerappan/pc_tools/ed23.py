import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('def torch(f, x, y, z, down, out):','''def left_hand(f, at):
    """middle of his hanging left hand in frame `at`, in his own metres"""
    sc.frame_set(at); bpy.context.view_layer.update(); o = next(c for c in f.children if c.name.endswith("_body")); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); ev.to_mesh_clear(); q = a[(a[:, 0] < -.088) & (a[:, 2] < .56) & (a[:, 2] > .30)]; lo = q[:, 2].min(); h = q[q[:, 2] < lo + .055]; m = h.mean(0) * f["height"]; log("left hand", [round(float(v), 3) for v in m], "points", len(h), "lowest", round(float(lo), 3)); return m


def torch(f, x, y, z, down, out):'''),
('T.parent = v; T.rotation_mode = "XYZ"; T.location = (E("TX", "-.26"), E("TY", ".42"), E("TZ", ".84"));','T.parent = v; T.rotation_mode = "XYZ"; hx, hy, hz = (float(q) for q in left_hand(v, F0)); hx += E("TX", "0"); hy += E("TY", ".16"); hz += E("TZ", ".03"); T.location = (hx, hy, hz);'),
('torch(v, E("TX", "-.26"), E("TY", ".42"), E("TZ", ".84"), math','torch(v, hx, hy, hz, math'),
])
