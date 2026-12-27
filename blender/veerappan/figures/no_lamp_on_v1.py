"""Leaves a figure out of a lamp (light linking), so a lamp doesn't catch the side of a dark face. blender -b scene.blend -y --python no_lamp_on_v1.py -- <new.blend> <lamp name part[,part]> <object name part[,part]>"""
import bpy, sys
out, lamps, objs = sys.argv[sys.argv.index("--") + 1:][:3]; sc = bpy.context.scene; O = [o for o in sc.objects if o.type == "MESH" and any(k in o.name for k in objs.split(","))]; assert O, objs
for L in [o for o in sc.objects if o.type == "LIGHT" and any(k in o.name for k in lamps.split(","))]:
    c = L.light_linking.receiver_collection
    if c is None: c = bpy.data.collections.new("LL_not_" + L.name); L.light_linking.receiver_collection = c
    for o in O:
        if o.name not in c.objects: c.objects.link(o)
        c.collection_objects[list(c.objects).index(o)].light_linking.link_state = "EXCLUDE"
    print("[nolamp]", L.name, "leaves out", [o.name for o in O])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("[nolamp] saved", out)
