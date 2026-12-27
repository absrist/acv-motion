"""Bright trunks at the edge of a picture, made quieter: only the bark's value goes down, the light stays as it is.
blender -b <packed.blend> -y --python bark_quiet_v1.py -- <out.blend> <factor> [material ...]     default materials: ACV_trunk ACV_trunk_foot
(27 Dec: at the end of the camp before dawn, seen from above, 1 lit trunk in the corner was the brightest thing in the picture.)"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; out, k = a[0], float(a[1]); names = a[2:] or ["ACV_trunk", "ACV_trunk_foot"]; done = 0
for n in names:
    m = bpy.data.materials.get(n)
    if not m: print("BARK missing", n); continue
    for b in [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"]:
        i = b.inputs["Base Color"]
        if not i.is_linked: c = i.default_value; i.default_value = (c[0] * k, c[1] * k, c[2] * k, 1); done += 1; continue
        t = m.node_tree; src = i.links[0].from_socket; h = t.nodes.new("ShaderNodeHueSaturation"); h.name = "bark_quiet"; h.inputs["Value"].default_value = k; t.links.new(src, h.inputs["Color"]); t.links.new(h.outputs["Color"], i); done += 1
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True); print("BARK", done, "materials x", k, "->", out, flush=True)
