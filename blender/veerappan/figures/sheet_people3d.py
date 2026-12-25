"""look at the detailed models from behind, the side and the front quarter (Workbench, with their own colours)"""
import sys, os, bpy, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP
bpy.ops.wm.read_factory_settings(use_empty=True); out, kinds = sys.argv[sys.argv.index("--") + 1:][:2]; sc = bpy.context.scene; K = kinds.split(",")
for row, rot in enumerate((0, 90) if len(sys.argv) < 4 or sys.argv[-1] != "front" else (180, 150)):
    for i, k in enumerate(K):
        f = PP.person(f"P{row}{i}", k, 1.70); f.location = (i * 1.05, 0, -row * 1.95); f.rotation_euler.z = math.radians(rot)
        if k.startswith(("gang", "leader")) and os.path.exists(os.path.join(PP.LIB, "rifle.glb")): PP.rifle(f)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(1.05 * len(K) + .2, 3.9 * 1.0); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = ((len(K) - 1) * .525, -10, -.10); o.rotation_euler = (math.radians(90), 0, 0); sc.camera = o
sc.render.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "TEXTURE"; sc.render.resolution_x = int(1500 * c.ortho_scale / 5.45); sc.render.resolution_y = 1080; sc.render.resolution_x = int(1080 * (1.05 * len(K) + .2) / 3.9); c.ortho_scale = max(1.05 * len(K) + .2, 3.9); w = sc.world = bpy.data.worlds.new("w"); s.background_type = "VIEWPORT"; s.background_color = (.35, .36, .36)
sc.view_settings.view_transform = "Standard"; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print({k: len(m.polygons) for k, m in PP._mesh.items()})
