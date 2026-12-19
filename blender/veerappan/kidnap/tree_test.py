"""close look at the farm's tree, palm and banana protos (test only): blender -b farm/farm_v1.blend --python tree_test.py -- <out.png> [moon]"""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]; moon = float(argv[1]) if len(argv) > 1 else 2.0
scn = bpy.context.scene
for ob in list(scn.objects):
    if ob.type == "MESH" and not ob.name.startswith("ACV_ground"): ob.hide_render = True
    if ob.type == "LIGHT" and ob.name != "ACV_key": ob.hide_render = True
row = []
for cn, sc in (("ACV_tree_protos", 9.0), ("ACV_palm_protos", 1.0), ("ACV_banana_protos", 1.6)):
    for ob in sorted(bpy.data.collections[cn].objects, key=lambda o: o.name): row.append((ob, sc))
for i, (ob, sc) in enumerate(row):
    ob.hide_render = False
    inst = bpy.data.objects.new("show_" + ob.name, None); inst.instance_type = "COLLECTION"
    c2 = bpy.data.collections.new("c_" + ob.name); c2.objects.link(ob)
    inst.instance_collection = c2; scn.collection.objects.link(inst)
    inst.location = (-77 + i * 9.5, -140, 0); inst.scale = (sc, sc, sc)
cd = bpy.data.cameras.new("tc"); cd.lens = 26
cam = bpy.data.objects.new("tc", cd); scn.collection.objects.link(cam)
target = Vector((-29.5, -140, 4)); cam.location = target + Vector((0, -62, 16))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.camera = cam
bpy.data.lights["ACV_key"].energy = moon
scn.render.resolution_x, scn.render.resolution_y = 1600, 540; scn.cycles.samples = 32; scn.cycles.device = "CPU"
scn.render.filepath = out; scn.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True); print("TREES", out)
