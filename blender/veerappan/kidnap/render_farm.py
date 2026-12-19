"""Veerappan cold open: one still of the farm tile built by build_farm_v1.py.

  blender -b farm/farm_v1.blend --python render_farm.py -- <out.png> <camA|camB> [W H samples]

Env: VEER_GPU=1 (OptiX / Metal; default CPU while the GPU renders the plates), VEER_EXPO (view exposure),
VEER_EXR=1 (also a multilayer EXR next to the PNG with every light group as its own pass, for post: the TV's
flicker, breathing lamps).
"""
import bpy, os, sys, time

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); CAM = argv[1] if len(argv) > 1 else "camA"
W = int(argv[2]) if len(argv) > 2 else 1920; H = int(argv[3]) if len(argv) > 3 else 1080
S = int(argv[4]) if len(argv) > 4 else 64
scn = bpy.context.scene; scn.camera = bpy.data.objects[CAM]
r = scn.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
scn.cycles.samples = S
if os.environ.get("VEER_GPU") == "1":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind_ = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind_; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind_
    scn.cycles.device = "GPU"
else:
    scn.cycles.device = "CPU"
if os.environ.get("VEER_EXPO"):
    scn.view_settings.exposure = float(os.environ["VEER_EXPO"])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.environ.get("VEER_EXR") == "1":
    vl = scn.view_layers[0]
    tree = bpy.data.node_groups.new("ACV_exr_out", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    T = tree.nodes; TL = tree.links
    rl = T.new("CompositorNodeRLayers"); go = T.new("NodeGroupOutput")
    TL.new(rl.outputs["Image"], go.inputs[0])
    fo = T.new("CompositorNodeOutputFile")
    fo.format.file_format = "OPEN_EXR_MULTILAYER"; fo.format.color_depth = "16"
    try:
        fo.directory = os.path.dirname(OUT); fo.file_name = os.path.splitext(os.path.basename(OUT))[0] + "_layers"
    except AttributeError:
        fo.base_path = os.path.join(os.path.dirname(OUT), os.path.splitext(os.path.basename(OUT))[0] + "_layers")
    names = ["Image"] + ["Combined_" + g.name for g in vl.lightgroups]
    for nm in names:
        if nm not in rl.outputs: continue
        try:
            fo.file_output_items.new("RGBA", nm)
        except AttributeError:
            fo.layer_slots.new(nm)
        TL.new(rl.outputs[nm], fo.inputs[nm] if nm in fo.inputs else fo.inputs[-1])
    scn.compositing_node_group = tree; r.use_compositing = True
r.filepath = OUT; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT, CAM, W, H, S, "in", round(time.time() - t0, 1), "s", flush=True)
