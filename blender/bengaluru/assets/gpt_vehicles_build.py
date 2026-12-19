"""ChatGPT's low-poly vehicle builder (2026-12-19, 'build_bengaluru_vehicles_blender5.py', read before use: it only adds
primitives in an empty scene), made usable for the junction traffic:
  - its joined objects keep the first part's 90-degree rotation and face -X (front at x = 0): transforms applied, turned 180
    degrees so the front faces +X, origin at the middle of the footprint on the ground (z = 0 under the tyres)
  - saved as vehicles/gpt_v1/gpt_vehicles_v1.blend (objects GPT_veh_<name>), plus a check render of the line-up
Usage: blender -b --factory-startup --python gpt_vehicles_build.py -- <check.png>
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, "vehicles", "gpt_v1")
exec(compile(open(os.path.join(G, "build_bengaluru_vehicles_blender5.py"), encoding="utf-8").read(), "gpt_builder", "exec"), {"__name__": "gpt"})
NAMES = {"scooter": "scooter", "motorbike": "motorbike", "auto_rickshaw": "auto", "hatchback": "hatchback", "sedan": "sedan",
         "suv": "suv", "bmtc_bus": "bus", "small_goods_truck": "truck"}
out = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    nm = NAMES.get(o.name)
    if not nm: continue
    me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    me.transform(Matrix.Rotation(math.pi, 4, "Z"))                         # front to +X
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    me.update(); o.name = "GPT_veh_" + nm; me.name = "GPT_veh_" + nm
    # check: the terracotta lamps (slot 4) should now sit at the front (+X)
    lx = [sum((me.vertices[i].co.x for i in p.vertices), 0) / len(p.vertices) for p in me.polygons if p.material_index == 4]
    xs = [v.co.x for v in me.vertices]
    out[nm] = (round(max(xs) - min(xs), 2), round(max(v.co.y for v in me.vertices) * 2, 2), round(max(v.co.z for v in me.vertices), 2),
               len(me.polygons), "lamps front" if lx and sum(lx) / len(lx) > 0 else "LAMPS BACK")
for k, v in out.items(): print("GPT vehicle", k, "L W H faces", v)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(G, "gpt_vehicles_v1.blend"))
# line-up check: white bodies and the same set tinted our traffic red, seen like the 4.3 camera (high, three-quarter)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if argv:
    scn = bpy.context.scene; order = ["scooter", "motorbike", "auto", "hatchback", "sedan", "suv", "truck", "bus"]
    red = bpy.data.materials.new("red"); red.use_nodes = True; red.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.69, 0.04, 0.025, 1)
    x = 0.0
    for row, tint in ((0, False), (1, True)):
        x = 0.0
        for nm in order:
            o = bpy.data.objects["GPT_veh_" + nm]
            if tint:
                o = o.copy(); o.data = o.data.copy(); scn.collection.objects.link(o); o.data.materials[0] = red
            L = o.dimensions.x; o.location = (x + L / 2, -row * 4.5, 0); x += L + 1.2
    bpy.ops.mesh.primitive_plane_add(size=200, location=(20, -2, 0)); g = bpy.context.object
    gm = bpy.data.materials.new("ground"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.38, 0.33, 1); g.data.materials.append(gm)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); scn.collection.objects.link(sun)
    sun.data.energy = 4.0; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    scn.world = bpy.data.worlds.new("w"); scn.world.use_nodes = True; scn.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 0.9, 1); scn.world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); cam.data.lens = 50
    cx = x / 2; cam.location = (cx - 6, -26, 17); d = Vector((cx, -2.2, 0.6)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); scn.camera = cam
    scn.render.engine = "BLENDER_EEVEE"; scn.render.resolution_x, scn.render.resolution_y = 1600, 700
    scn.view_settings.view_transform = "AgX"; scn.render.filepath = argv[0]; bpy.ops.render.render(write_still=True)
