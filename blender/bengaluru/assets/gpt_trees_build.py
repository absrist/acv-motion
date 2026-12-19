# Build ChatGPT's six Bengaluru tree types (trees_blender5.py, its city dressing pack, 2026-12-19) once, as clean
# templates for instancing: transforms applied, base of the trunk at the origin, Z up, three material slots kept
# (crown, crown_shade, trunk). Saved to citykit/gpt_v1/gpt_trees_v1.blend, with a line-up check render.
# blender -b --factory-startup --python gpt_trees_build.py
import bpy, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "citykit", "gpt_v1")
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
ns = {"__name__": "gpt_trees"}
src = open(os.path.join(KIT, "trees_blender5.py"), encoding="utf-8").read()
# two fixes to ChatGPT's script (2026-12-19): the coconut palm's fronds lay tangential in a flat ring floating above the
# crown (long axis turned the wrong way, ends placed at the top): now radial, drooping from the crown; the ashoka
# ("false ashoka", Polyalthia) had 78% bare trunk: its foliage column now starts low, as on Bengaluru's avenues
fix = [("end=(x+dx*1.7*s,y+dy*1.7*s,z+height)", "end=(x+dx*1.5*s,y+dy*1.5*s,z+trunk_h-0.55*s)"),
       ('leaf=_ico("palm_frond",mid,(.22*s,.60*s,.10*s),mats["crown"],1)', 'leaf=_ico("palm_frond",mid,(.24*s,.85*s,.07*s),mats["crown"],1)'),
       ("leaf.rotation_euler[2]=a; parts.append(leaf)", "leaf.rotation_euler=(-0.38,0,a-math.pi/2); parts.append(leaf)"),
       ('"ashoka":.78', '"ashoka":.24')]
for a_, b_ in fix:
    assert src.count(a_) == 1, a_
    src = src.replace(a_, b_)
exec(compile(src, "trees_blender5.py", "exec"), ns)
out = []
for i, t in enumerate(ns["TREE_TYPES"]):
    ob = ns["build_tree"](t, "medium", (0, 0, 0), seed=7)
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.name = "GPT_tree_" + t; ob.data.name = "GPT_tree_" + t
    vs = [v.co for v in ob.data.vertices]
    r = max(math.hypot(v.x, v.y) for v in vs); h = max(v.z for v in vs); z0 = min(v.z for v in vs)
    out.append((t, round(r, 2), round(h, 2), round(z0, 2), len(ob.data.polygons), [m.name for m in ob.data.materials]))
    ob.location = (i * 12.0, 0, 0)
for row in out: print("TREE", *row)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KIT, "gpt_trees_v1.blend"))
# check render (EEVEE, sun, camera looking at the line-up)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = 1600; sc.render.resolution_y = 500
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (30, -95, 16); co.rotation_euler = (math.radians(83), 0, 0); cam.lens = 50
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4; so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(30))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.8, 0.78, 1)
sc.render.filepath = os.path.join(KIT, "gpt_trees_check.png"); bpy.ops.render.render(write_still=True)
