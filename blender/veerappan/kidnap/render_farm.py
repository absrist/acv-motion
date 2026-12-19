"""Veerappan cold open: one still of the farm tile built by build_farm_v1.py.

  blender -b farm/farm_v1.blend --python render_farm.py -- <out.png> <camA|camB> [W H samples]

Writes <out.png> and <out>_mist####.png (16-bit distance pass for the rain haze in post; 0 = 15 m, 1 = 465 m).
Env: VEER_GPU=1 (OptiX / Metal; default CPU while the GPU renders the plates), VEER_EXPO (view exposure),
VEER_MIST=0 (no mist pass), VEER_TVOFF=1 (TV light and screen off: render once with and once without, and the
difference is the TV's light for its flicker in post).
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
if os.environ.get("VEER_MOON"):                                     # test the moonlight strength (W/m2 of the sun lamp)
    bpy.data.lights["ACV_key"].energy = float(os.environ["VEER_MOON"])
if os.environ.get("VEER_TVOFF") == "1":
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.name.startswith("ACV_L_tv"): ob.data.energy = 0.0
    m = bpy.data.materials.get("ACV_tv_screen")
    if m:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION": n.inputs["Strength"].default_value = 0.0
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.environ.get("VEER_MIST", "1") == "1":
    vl = scn.view_layers[0]; vl.use_pass_mist = True
    tree = bpy.data.node_groups.new("ACV_farm_out", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    T = tree.nodes; TL = tree.links
    rl = T.new("CompositorNodeRLayers"); go = T.new("NodeGroupOutput")
    TL.new(rl.outputs["Image"], go.inputs[0])
    fo = T.new("CompositorNodeOutputFile")
    fo.directory = os.path.dirname(OUT); fo.file_name = os.path.splitext(os.path.basename(OUT))[0] + "_"
    try: fo.format.media_type = "IMAGE"                               # Blender 5: the node starts as multilayer EXR
    except (AttributeError, TypeError): pass
    fo.format.file_format = "PNG"; fo.format.color_mode = "BW"; fo.format.color_depth = "16"
    it = fo.file_output_items.new("FLOAT", "mist"); it.save_as_render = False
    TL.new(rl.outputs["Mist"], fo.inputs["mist"])
    scn.compositing_node_group = tree; r.use_compositing = True
r.filepath = OUT; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT, CAM, W, H, S, "in", round(time.time() - t0, 1), "s", flush=True)
