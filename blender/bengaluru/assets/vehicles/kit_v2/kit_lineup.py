"""Build every traced sheet of kit v2 and render a lineup test (PC, 2027-01-02).

  blender -b --factory-startup --python kit_lineup.py -- <out.png> [day|night] [samples] [names,comma] [view: front34|rear34|top|side]
Also saves <out>.blend (the kit as built) when KIT_SAVE=1.
"""
import bpy, sys, os, math, glob, json
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(argv[0]); LOOK = argv[1] if len(argv) > 1 else "day"
SPP = int(argv[2]) if len(argv) > 2 else 64; ONLY = argv[3].split(",") if len(argv) > 3 and argv[3] not in ("", "all") else None
VIEW = argv[4] if len(argv) > 4 else "front34"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import veh_build as VB
KINDS = {"scooter": "two_wheeler", "moto": "two_wheeler", "hatch": "car", "sedan": "car", "suv": "car", "auto": "auto",
         "bus": "bus", "truck": "truck"}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; coll = sc.collection
PAINT = ["#EDEDEA", "#B9BDC0", "#8E1F1F", "#2E3F5C", "#5B5F63", "#1E2022", "#C9C2B0", "#F2F2F0"]
x = 0.0; n = 0
for js in sorted(glob.glob(os.path.join(HERE, "*.json"))):
    nm = os.path.splitext(os.path.basename(js))[0]
    if ONLY and nm not in ONLY: continue
    kind = next((v for k, v in KINDS.items() if nm.startswith(k)), "car")
    ob = VB.build(js, "ACV_k2_" + nm, coll, kind=kind, front_single=nm.startswith("auto"))
    L = ob["acv_len"]; W = ob.dimensions.y
    ob.location = (0.0, x + W / 2, 0.0); x += W + 1.2
    ob.color = (*VB.lin(PAINT[n % len(PAINT)]), 1.0); n += 1
    print("built", nm, kind, "dims", tuple(round(d, 2) for d in ob.dimensions), "faces", len(ob.data.polygons), flush=True)
span = max(x - 1.2, 2.0)
# ground: wet asphalt
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, span / 2, 0)); gp = bpy.context.object
gm = bpy.data.materials.new("ground"); gm.use_nodes = True; gb = gm.node_tree.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (*VB.lin("#3a3b3a"), 1); gb.inputs["Roughness"].default_value = 0.35 if LOOK == "night" else 0.55
gp.data.materials.append(gm)
# light
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
hd = sorted(glob.glob(r"S:\ACViO\Assets\_Channel Assets\Library\06 3D\HDRI skies (Poly Haven, CC0)\overcast*.hdr") +
            glob.glob(r"S:\ACViO\Assets\_Channel Assets\Library\06 3D\HDRI skies (Poly Haven, CC0)\*\overcast*.hdr"))
if hd:
    et = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); et.image = bpy.data.images.load(hd[-1]); w.node_tree.links.new(et.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 1.0 if LOOK == "day" else 0.03
if LOOK == "night":
    for i, (px, py, e, c) in enumerate([(6, span * 0.2, 900, (1.0, 0.72, 0.42)), (7, span * 0.8, 900, (0.85, 0.92, 1.0)), (-9, span * 0.5, 500, (1.0, 0.8, 0.6))]):
        ld = bpy.data.lights.new("l%d" % i, "POINT"); ld.energy = e; ld.color = c; ld.shadow_soft_size = 0.4
        lo = bpy.data.objects.new("l%d" % i, ld); coll.objects.link(lo); lo.location = (px, py, 6.5)
    for m in bpy.data.materials:
        if m.get("acv_kit") == "k2":
            m.node_tree.nodes["ACV_lamps"].outputs[0].default_value = 6.0; m.node_tree.nodes["ACV_wet"].outputs[0].default_value = 1.0
else:
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 1.2; sd.angle = math.radians(6)
    so = bpy.data.objects.new("sun", sd); coll.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(140))
# camera
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); coll.objects.link(cam); sc.camera = cam
cd.lens = 50; c = (0, span / 2, 0.8)
import re as _re
_m = _re.match(r"([a-z0-9]+?)_(\d+)m$", VIEW); DIST = float(_m.group(2)) if _m else None; VIEW = _m.group(1) if _m else VIEW
if DIST:                                      # a real distance: 35 mm at eye height, the vehicle as big as it would be
    cd.lens = 35; a = math.radians({"front34": -35, "rear34": 145, "side": -90, "front": 0}.get(VIEW, -35))
    cam.location = (DIST * math.cos(a), span / 2 + DIST * math.sin(a), 1.5); c = (0, span / 2, 0.9)
elif VIEW == "front34": cam.location = (span * 0.6 + 3.2, span * 0.5 - (span * 0.6 + 2.2), 1.6)
elif VIEW == "rear34": cam.location = (-(span * 0.6 + 3.2), span * 0.5 + (span * 0.6 + 2.2), 1.6)
elif VIEW == "side": cam.location = (0.0, -span * 1.05 - 2, 1.0)
else: cam.location = (0.01, span / 2, span * 1.25 + 4)
d = (__import__("mathutils").Vector(c) - cam.location); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.filepath = OUT
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.render.render(write_still=True)
if os.environ.get("KIT_SAVE") == "1": bpy.ops.wm.save_as_mainfile(filepath=OUT[:-4] + ".blend")
print("DONE lineup", OUT, flush=True)
