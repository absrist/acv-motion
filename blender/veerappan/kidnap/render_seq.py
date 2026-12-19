"""Veerappan cold open: render a camera move as frames, for the farm tile (farm_v1.blend) or the ambulance road
(road_v1.blend). 2026-12-20.

  blender -b <scene.blend> --python render_seq.py -- <frames_dir> <camA|camB> [samples] [first] [last]

Writes <frames_dir>/f_####.png (16-bit) and <frames_dir>/mist/m_####.png (16-bit distance pass, for the rain haze in
motion/_kit/acv_twotone.py). Frames already on disk are skipped, so a stopped render picks up where it left off.
GPU (OptiX on the PC, Metal on the Mac) unless VEER_CPU=1.
"""
import bpy, os, sys, time

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); CAM = argv[1] if len(argv) > 1 else "camA"
S = int(argv[2]) if len(argv) > 2 else 64
scn = bpy.context.scene
FA = int(argv[3]) if len(argv) > 3 else scn.frame_start
FB = int(argv[4]) if len(argv) > 4 else scn.frame_end
scn.camera = bpy.data.objects[CAM]
r = scn.render; r.resolution_percentage = 100
c = scn.cycles; c.samples = S
if os.environ.get("VEER_CPU") == "1":
    c.device = "CPU"
else:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind
    c.device = "GPU"
r.use_persistent_data = True
os.makedirs(os.path.join(OUT, "mist"), exist_ok=True)
vl = scn.view_layers[0]; vl.use_pass_mist = True
tree = bpy.data.node_groups.new("ACV_seq_out", "CompositorNodeTree")
tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
T = tree.nodes; TL = tree.links
rl = T.new("CompositorNodeRLayers"); go = T.new("NodeGroupOutput"); TL.new(rl.outputs["Image"], go.inputs[0])
fo = T.new("CompositorNodeOutputFile"); fo.directory = os.path.join(OUT, "mist"); fo.file_name = "m_"
try: fo.format.media_type = "IMAGE"
except (AttributeError, TypeError): pass
fo.format.file_format = "PNG"; fo.format.color_mode = "BW"; fo.format.color_depth = "16"
it = fo.file_output_items.new("FLOAT", "mist"); it.save_as_render = False
TL.new(rl.outputs["Mist"], fo.inputs["mist"])
scn.compositing_node_group = tree; r.use_compositing = True
r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
for f in range(FA, FB + 1):
    p = os.path.join(OUT, "f_%04d.png" % f)
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    scn.frame_set(f); r.filepath = p; t0 = time.time()
    bpy.ops.render.render(write_still=True)
    mm = os.path.join(OUT, "mist", "m_mist.png")          # Blender 5.3 writes the same name on every single-frame render
    if os.path.exists(mm): os.replace(mm, os.path.join(OUT, "mist", "m_%04d.png" % f))
    print("FRAME", f, CAM, "in", round(time.time() - t0, 1), "s", flush=True)
print("SEQ DONE", OUT, flush=True)
