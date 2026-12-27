import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('def walker(n, kind, h, look, x, y, tx, ty, at, speed=1.0, phase=0.0, gun=False, path=None):','''def cap_on(f, name):
    """the field cap of the policemen of Chapter XII; his hair is pressed flat under it. Before he starts walking"""
    import pose3d as PO
    o = next(c for c in f.children if c.name.endswith("_body")); me = o.data.copy(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = PO.press(a.reshape(-1, 3).astype(np.float64)); me.vertices.foreach_set("co", a.astype(np.float32).ravel()); me.update(); o.data = me; m = bpy.data.materials.get("PPL_cap") or bpy.data.materials.new("PPL_cap"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.040, .046, .036, 1); b.inputs["Roughness"].default_value = .85; c = bpy.data.objects.new(name + "_cap", PO.cap(name + "_cap", m)); col.objects.link(c); c.parent = f; c.scale = (f["height"],) * 3; c.location = (0, .046 * f["height"], .944 * f["height"])


def walker(n, kind, h, look, x, y, tx, ty, at, speed=1.0, phase=0.0, gun=False, path=None):'''),
('    if gun: PP.rifle(f, coll=col)\n    W.walk(f, start=s,','    if look == "police": cap_on(f, "ACV_" + n)\n    if gun: PP.rifle(f, coll=col)\n    W.walk(f, start=s,'),
('import people3d as PP, walk3d as W\n','import people3d as PP, walk3d as W, pose3d\n'),
('y0 = E("VY_", "-8.6")','y0 = E("VY_", "-10.6")'),
('"guard", -.42, y0 - .35, .60, True)','"police", E("VX_", ".42") - .86, y0 - .35, .60, True)'),('"guard", 1.24, y0 - .20, .30, True)','"police", E("VX_", ".42") + .84, y0 - .20, .30, True)'),
('E("VX_", "-.55"), E("VY_", "-9.6"), .12, True), ("a", "gang-blanket", 1.70, "gang_dark", -2.7, -11.6, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", 1.75, -11.0, .86, True), ("c", "man-lungi", 1.68, "gang_dark", 3.1, -13.2, .34, False)',
 'E("VX_", ".10"), E("VY_", "-10.8"), .12, True), ("a", "gang-blanket", 1.70, "gang_dark", -1.75, -13.3, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", 1.55, -12.4, .86, True), ("c", "man-lungi", 1.68, "gang_dark", 2.35, -13.9, .34, False)'),
])
