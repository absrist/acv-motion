"""Which glowing shapes does Blender treat as lamps in this scene? One line a scene."""
import bpy, os
s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); n = os.path.basename(bpy.data.filepath)[:-6]; use = {}
for o in s.objects:
    if o.hide_render or o.type not in ("MESH", "CURVE", "FONT", "SURFACE") or not o.data: continue
    for k in o.material_slots:
        if k.material: use.setdefault(k.material.name, []).append(o.name)
L = []
for m in bpy.data.materials:
    if not m.node_tree or m.name not in use or m.cycles.emission_sampling == "NONE": continue
    for q in m.node_tree.nodes:
        if q.type == "EMISSION" and q.outputs[0].links: c, e = q.inputs[0], q.inputs[1]
        elif q.type == "BSDF_PRINCIPLED" and (q.inputs["Emission Strength"].links or q.inputs["Emission Strength"].default_value > 0): c, e = q.inputs["Emission Color"], q.inputs["Emission Strength"]
        else: continue
        v = "link" if e.links else round(e.default_value * (1 if c.links else max(c.default_value[:3])), 2)
        if v == "link" or v > .5: L.append((m.name, v, len(use[m.name])))
lamps = [o for o in s.objects if o.type == "LIGHT" and not o.hide_render]
print("SCAN", n, "| tree", s.cycles.use_light_tree, "| lamps", len(lamps), "| glowing materials", len(L), L[:9])
