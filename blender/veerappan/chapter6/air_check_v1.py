# air_check_v1.py : prints the sky's low colour and the mist colour of a scene (they have to be the same, else far trees have a hard edge)
import bpy
s = bpy.context.scene; w = s.world; n = bpy.path.basename(bpy.data.filepath)
def col(v): return "(%s)" % ", ".join("%.3f" % x for x in v)
lows = []
for nd in w.node_tree.nodes:
    if nd.type == "MIX": lows.append(("low", [x for x in nd.inputs[6].default_value][:3], "top", [x for x in nd.inputs[7].default_value][:3]))
    if nd.type == "BACKGROUND": bgv = nd.inputs[1].default_value; bgl = [l.from_node.type for l in nd.inputs[0].links]
airs = {}
for m in bpy.data.materials:
    if m.use_nodes:
        for nd in m.node_tree.nodes:
            if nd.label == "ACV_air": k = (tuple(round(x, 3) for x in nd.inputs[0].default_value[:3]), round(nd.inputs[1].default_value, 3)); airs[k] = airs.get(k, 0) + 1
vols = [(o.name, [round(x, 2) for x in o.dimensions]) for o in s.objects if o.type == "MESH" and any(ms.material and ms.material.use_nodes and any(x.type in ("PRINCIPLED_VOLUME", "VOLUME_SCATTER") for x in ms.material.node_tree.nodes) for ms in o.material_slots) and not o.hide_render]
print("SKYAIR", n, "| bg strength", round(bgv, 3), bgl, "|", "; ".join("%s %s %s %s" % (a, col(b), c, col(d)) for a, b, c, d in lows), "| air", airs, "| volumes", vols)
print("SKYAIR nodes", [(x.type, x.name) for x in w.node_tree.nodes])
