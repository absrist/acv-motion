"""each model with its look, from behind, under the film's night light (Cycles, small). -- <out.png> kind:look,kind:look,... [CPU|GPU]"""
import sys, os, bpy, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP
a = sys.argv[sys.argv.index("--") + 1:]; out, items, dev = a[0], [x.split(":") for x in a[1].split(",")], (a + ["CPU"])[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for i, (k, lk) in enumerate(items):
    f = PP.person(f"ACV_fig_{i}", k, 1.70); f.location = (i * .95, 0, 0); f.rotation_euler.z = math.radians(float(os.environ.get("SHEET_ROT", 0))); PP.look(f, lk) if lk != "own" else None
    if k.startswith("elder"): PP.rope(f)
    if k.startswith(("gang", "leader")) and os.path.exists(os.path.join(PP.LIB, "rifle.glb")): PP.rifle(f)
def sun(rot, e, c): l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.color = c; l.angle = .6; o = bpy.data.objects.new("s", l); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
sun((50, 0, -30), 2.4, (.80, .93, .92)); sun((-60, 0, 160), 1.6, (.80, .93, .92)); w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.04, .07, .064, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
c = bpy.data.cameras.new("c"); c.lens = 85; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); W = .95 * len(items); d = max(W, 1.95 * 16 / 9 * 0 + 1.95) * 85 / 36 * 1.02; o.location = ((len(items) - 1) * .475, -d, 1.0); o.rotation_euler = (math.radians(89.5), 0, 0); sc.camera = o
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x = int(460 * len(items)); sc.render.resolution_y = int(460 * len(items) * max(1.95 / W, .2)); sc.render.threads_mode = "FIXED"; sc.render.threads = 10
if dev == "GPU": cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in cp.devices]; sc.cycles.device = "GPU"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("DONE")
