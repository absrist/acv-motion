"""Render test views of kit v2 vehicles, each framed on its own at a real distance (PC, 2027-01-02).

  blender -b --factory-startup --python kit_views.py -- <out_prefix> [day|night] [samples] [names,comma|all] [views,comma]
views: front34, rear34, side, front, top, or any of them with _<metres>m for a fixed distance (front34_12m).
Writes <out_prefix>_<name>_<view>.png at 960x540. KIT_SAVE=1 also saves <out_prefix>_kit.blend.
"""
import bpy, sys, os, math, glob
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(argv[0]); LOOK = argv[1] if len(argv) > 1 else "day"
SPP = int(argv[2]) if len(argv) > 2 else 48; ONLY = argv[3].split(",") if len(argv) > 3 and argv[3] not in ("", "all") else None
VIEWS = argv[4].split(",") if len(argv) > 4 else ["front34", "rear34"]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import veh_build as VB
import rider_join as RJ
TYRE_R = {"hatch": 0.31, "sedan": 0.31, "suv": 0.345, "bus_sarige": 0.52, "bus_vajra": 0.52, "auto": 0.205, "truck": 0.485}   # as kit_make
KINDS = {"scooter": "two_wheeler", "moto": "two_wheeler", "rider": "two_wheeler", "hatch": "car", "sedan": "car", "suv": "car",
         "auto": "auto", "bus": "bus", "truck": "truck"}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; coll = sc.collection
PAINT = {"hatch": "#B9BDC0", "sedan": "#8E1F1F", "suv": "#EDEDEA", "scooter": "#2E3F5C", "moto": "#5B5F63"}
built = []
for js in sorted(glob.glob(os.path.join(HERE, "*.json"))):
    nm = os.path.splitext(os.path.basename(js))[0]
    if ONLY and nm not in ONLY: continue
    kind = next((v for k, v in KINDS.items() if nm.startswith(k)), "car")
    ob = VB.build(js, "ACV_k2_" + nm, coll, kind=kind, front_single=nm.startswith("auto"), tyre_r=TYRE_R.get(nm))
    ob.color = (*VB.lin(next((v for k, v in PAINT.items() if nm.startswith(k)), "#EDEDEA")), 1.0)
    built.append((nm, ob))
    print("built", nm, kind, "dims", tuple(round(d, 2) for d in ob.dimensions), "faces", len(ob.data.polygons), flush=True)
for v in (ONLY or []):                       # a seated rider: <bike>_rider_<r> = <bike>_bare + rider_<r> (rider_join)
    if "_rider_" not in v: continue
    bike, r_ = v.split("_rider_")
    ob = RJ.make(os.path.join(HERE, bike + "_bare.json"), os.path.join(HERE, "rider_" + r_ + ".json"), "ACV_k2_" + v, coll,
                 pose="moto" if bike == "moto" else "scooter", build=VB.build)
    ob.color = (*VB.lin(PAINT.get(bike, "#2E3F5C")), 1.0); built.append((v, ob))
    print("built", v, "dims", tuple(round(d, 2) for d in ob.dimensions), flush=True)
# wet asphalt with puddles
bpy.ops.mesh.primitive_plane_add(size=400); gp = bpy.context.object
gm = bpy.data.materials.new("ground"); gm.use_nodes = True; nt = gm.node_tree; gb = nt.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (*VB.lin("#3b3c3b"), 1)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.48; mr.inputs["From Max"].default_value = 0.56
wet = LOOK == "night" or os.environ.get("KIT_WET") == "1"
mr.inputs["To Min"].default_value = 0.06 if wet else 0.5; mr.inputs["To Max"].default_value = 0.45 if wet else 0.72
nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], gb.inputs["Roughness"])
gp.data.materials.append(gm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
hd = sorted(glob.glob(r"S:\ACViO\Assets\_Channel Assets\Library\06 3D\HDRI skies (Poly Haven, CC0)\overcast*.hdr"))
if hd:
    et = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); et.image = bpy.data.images.load(hd[-1]); w.node_tree.links.new(et.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.9 if LOOK == "day" else 0.025
lights = []
if LOOK == "night":
    for i, (px, py, e, c) in enumerate([(5, -7, 1400, (1.0, 0.70, 0.40)), (-6, 8, 1100, (0.82, 0.90, 1.0)), (14, 9, 900, (1.0, 0.78, 0.55))]):
        ld = bpy.data.lights.new("l%d" % i, "POINT"); ld.energy = e; ld.color = c; ld.shadow_soft_size = 0.35
        lo = bpy.data.objects.new("l%d" % i, ld); coll.objects.link(lo); lo.location = (px, py, 7.0); lights.append(lo)
    for m in bpy.data.materials:
        if m.get("acv_kit") == "k2":
            m.node_tree.nodes["ACV_lamps"].outputs[0].default_value = 6.0; m.node_tree.nodes["ACV_wet"].outputs[0].default_value = 1.0
else:
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 0.9; sd.angle = math.radians(8)
    so = bpy.data.objects.new("sun", sd); coll.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(150))
    if wet:
        for m in bpy.data.materials:
            if m.get("acv_kit") == "k2": m.node_tree.nodes["ACV_wet"].outputs[0].default_value = 1.0
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); coll.objects.link(cam); sc.camera = cam; cd.lens = 35
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
import re
AZ = {"front34": 35, "rear34": 215, "side": 90, "front": 0, "rear": 180, "rside34": -35}
for nm, ob in built:
    for o2 in [b for _, b in built]: o2.hide_render = o2 is not ob
    d = ob.dimensions; R = 0.5 * math.sqrt(d.x ** 2 + d.y ** 2 + d.z ** 2); cz = d.z * 0.45
    for v in VIEWS:
        m = re.match(r"([a-z0-9]+?)_(\d+)m$", v); dist = float(m.group(2)) if m else None; vb = m.group(1) if m else v
        if vb == "top":
            cam.location = Vector((0.0, 0.01, max(R * 3.8, (dist or 0)))); aim = Vector((0, 0, 0))
        else:
            a = math.radians(AZ.get(vb, 35)); r = dist or R / math.sin(math.radians(15.5))
            cam.location = Vector((r * math.cos(a), r * math.sin(a), 1.5)); aim = Vector((0, 0, cz if not dist else 0.9))
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        for i, lo in enumerate(lights):                           # keep the night lights around the vehicle being shot
            lo.location = Vector((5 + 0.4 * R, -7, 7.0)) if i == 0 else lo.location
        sc.render.filepath = f"{OUT}_{nm}_{v}.png"
        bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath, flush=True)
if os.environ.get("KIT_SAVE") == "1":
    for _, o2 in built: o2.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "_kit.blend")
print("DONE views", flush=True)
