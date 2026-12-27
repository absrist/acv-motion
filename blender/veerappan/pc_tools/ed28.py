import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('def stand(n, kind, h, look,','''def dark_face(me):
    """from the ears forward his head is only a shadow, also in the sun and from the side (the plain front that people3d.no_face made)"""
    m = bpy.data.materials.get("PPL_face_shadow") or bpy.data.materials.new("PPL_face_shadow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .011, .010, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    w = np.empty(len(me.vertices), np.float32); me.attributes["noface"].data.foreach_get("value", w); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); st, nt = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", nt); top = np.maximum.reduceat(w[lv], st); ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", ix); ix[top > .01] = len(me.materials); me.materials.append(m); me.polygons.foreach_set("material_index", ix); me.update(); log("dark face:", int((top > .01).sum()), "of", len(ix), "faces")


def stand(n, kind, h, look,'''),
('me.vertices.foreach_set("co", P[0].ravel()); me.update(); o.data = me\n','me.vertices.foreach_set("co", P[0].ravel()); me.update(); dark_face(me); o.data = me\n'),
('-1.22, 1.05, 12), ("cobbler", "man-lungi", 1.64, -.28, 1.35, -8), ("cowherd", "gang-lungi", 1.68, .62, 1.00, 5), ("beggar", "man-dhoti", 1.60, 1.42, 1.30, 16)','-1.22, 1.05, -5), ("cobbler", "man-lungi", 1.64, -.28, 1.35, -17), ("cowherd", "gang-lungi", 1.68, .62, 1.00, -12), ("beggar", "man-dhoti", 1.60, 1.42, 1.30, -24)'),
(', ("c", "man-lungi", 1.68, "gang_dark", 2.35, -13.9, .34, False)):','):'),
('only_him(v, "red_back", (E("RX", "1.5"), -2.4, 2.4), E("RED", "7"))','only_him(v, "red_back", (E("RX", "1.5"), -2.4, 2.4), E("RED", "7")); only_him(v, "night_back", (-1.3, -1.7, 3.2), E("COOL", "5"), 1.2, (.80, .93, .92))'),
('    y0 = E("VY_", "-10.6")\n','    y0 = E("VY_", "-10.6"); xs = [(o.matrix_world @ Vector(c)).x for o in bpy.data.objects if o.name.startswith("ACV_gh_step") for c in o.bound_box]; xs = (min(xs) + max(xs)) / 2; log("steps at x", round(xs, 2))\n'),
('x - .10, -3.2, F0, E("SP", ".80"), ph, gun)','x - E("VX_", ".42") + xs, -3.2, F0, E("SP", ".80"), ph, gun)'),
])
