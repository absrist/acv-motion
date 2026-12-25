"""a quick look at the figures themselves, from behind and from the side (Workbench)"""
import sys, os, bpy, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import figures as FG
bpy.ops.wm.read_factory_settings(use_empty=True); out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene
A = [("a", FG.walk(.24, 15), dict(outfit="wrap_dhoti", tied=True, shirt="#d4d5cd", lower="#cfd0c8", hair="#5a5d5a")), ("b", FG.walk(.05), dict(rifle=True, bag=True)), ("c", None, dict(rifle=True)), ("d", FG.walk(.70, 17), dict(outfit="wrap_lungi", scarf=True)), ("e", FG.walk(.5), dict())]
for row, rot in enumerate((20, 90)):
    for i, (n, ps, k) in enumerate(A): f = FG.person(f"F{row}{n}", ps, seed=i, **k); f.location = (i * 1.15, 0, -row * 2.05); f.rotation_euler.z = math.radians(rot)
for m in bpy.data.materials: m.diffuse_color = tuple(m.node_tree.nodes["Mix"].inputs[7].default_value)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 6.4; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = (2.3, -10, -.15); o.rotation_euler = (math.radians(90), 0, 0); sc.camera = o
sc.render.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_cavity = True; sc.render.resolution_x, sc.render.resolution_y = 1280, 860; sc.view_settings.view_transform = "Standard"; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("faces per figure", sum(len(o.data.polygons) for o in bpy.data.objects if o.name.startswith("F0b") and o.type == "MESH"))
