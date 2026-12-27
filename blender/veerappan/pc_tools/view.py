"""blender -b --factory-startup --python view.py -- <glb> <out.png> : 4 views (behind, left, right, front) in plain light, only the texture"""
import bpy, sys, math, numpy as np
g, out = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g); s = bpy.context.scene
O = [o for o in s.objects if o.type == "MESH"]; print("[v]", [(o.name, len(o.data.vertices), [round(x, 3) for x in o.dimensions], [m.name for m in o.data.materials]) for o in O], [(i.name, tuple(i.size)) for i in bpy.data.images])
for m in bpy.data.materials:
    nt = m.node_tree; T = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links)), None) or next(n for n in nt.nodes if n.type == "TEX_IMAGE"); e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(T.outputs[0], e.inputs[0]); o_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(e.outputs[0], o_.inputs[0])
o = O[0]; bpy.context.view_layer.update(); M = o.matrix_world; P = np.array([M @ v.co for v in o.data.vertices]); lo, hi = P.min(0), P.max(0); print("[v] box", lo.round(3), hi.round(3)); c = (lo + hi) / 2; H = hi[2] - lo[2]
base = [x for x in s.objects if x.type == "MESH"]
for k, a in enumerate((0, 90, 270, 180)):
    d = o.copy(); d.data = o.data; s.collection.objects.link(d); d.parent = None; from mathutils import Matrix, Vector; d.matrix_world = Matrix.Translation(Vector((k * H * .55, 0, 0))) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation(-Vector((c[0], c[1], lo[2]))) @ M
o.hide_render = True
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cd.type = "ORTHO"; cd.ortho_scale = H * 2.25; cam.location = (H * .825, -H * 4, H * .5); cam.rotation_euler = (math.radians(90), 0, 0)
s.render.engine = "CYCLES"; s.cycles.samples = 8; s.cycles.device = "CPU"; s.render.resolution_x, s.render.resolution_y = 2400, 1120; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; s.render.film_transparent = False; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.25, .28, .28, 1); s.render.filepath = out; bpy.ops.render.render(write_still=True); print("[v] done")
