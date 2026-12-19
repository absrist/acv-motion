"""Veerappan CH10 land v2: one test still from a built plate, with optional light / haze overrides (for tuning).

  blender -b plates_v2/<PLATE>.blend --python still_v2.py -- <frame> <out.png> [key=value ...]

keys: sun (energy), ang (deg), col (r,g,b), az / el (sun or moon position, deg), win (window light gain), world (strength), wcol (r,g,b), expo, haze (amount), hcol (r,g,b),
vmist (amount), vcol (r,g,b), lamp (street-lamp gain), glow (town-glow gain), fstop, samples, pct (resolution %)
Values that work go back into build_plate_v2.py (RIG / HAZE tables), so the plates are built right.
GPU (OptiX / Metal) unless VEER_CPU=1.
"""
import bpy, math, os, sys, time
argv = sys.argv[sys.argv.index("--") + 1:]
FRAME = int(argv[0]); OUT = os.path.abspath(argv[1])
kv = dict(a.split("=", 1) for a in argv[2:])
scn = bpy.context.scene
trip = lambda s: tuple(float(v) for v in s.split(","))
sun = bpy.data.objects["ACV_sun"].data
if "sun" in kv: sun.energy = float(kv["sun"])
if "ang" in kv: sun.angle = math.radians(float(kv["ang"]))
if "col" in kv: sun.color = trip(kv["col"])
if "az" in kv or "el" in kv:
    so = bpy.data.objects["ACV_sun"]
    el = float(kv.get("el", 90 - math.degrees(so.rotation_euler[0]))); az = float(kv.get("az", (-math.degrees(so.rotation_euler[2])) % 360 - 180))
    so.rotation_euler = (math.radians(90 - el), 0, math.radians(-((az + 180) % 360)))
if "win" in kv and "ACV_house_v2" in bpy.data.materials:
    hn = bpy.data.materials["ACV_house_v2"].node_tree; HB = hn.nodes["Principled BSDF"]
    for l in list(HB.inputs["Emission Strength"].links):
        mu = hn.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = float(kv["win"])
        hn.links.new(l.from_socket, mu.inputs[0]); hn.links.remove(l); hn.links.new(mu.outputs[0], HB.inputs["Emission Strength"])
bg = scn.world.node_tree.nodes.get("ACV_sky_bg") or scn.world.node_tree.nodes["Background"]
if "world" in kv: bg.inputs["Strength"].default_value = float(kv["world"])
if "wcol" in kv and bg.name == "Background": bg.inputs["Color"].default_value = (*trip(kv["wcol"]), 1)
if "expo" in kv: scn.view_settings.exposure = float(kv["expo"])
tree = scn.compositing_node_group
if tree:
    mixes = [n for n in tree.nodes if n.bl_idname == "ShaderNodeMix"]
    mults = [n for n in tree.nodes if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and n.use_clamp]
    if "hcol" in kv and mixes: mixes[0].inputs[7].default_value = (*trip(kv["hcol"]), 1)
    if "vcol" in kv and len(mixes) > 1: mixes[1].inputs[7].default_value = (*trip(kv["vcol"]), 1)
    hz = [n for n in mults if any(l.from_socket.name == "Mist" for l in n.inputs[0].links)]
    vm = [n for n in mults if n not in hz]
    if "haze" in kv and hz: hz[0].inputs[1].default_value = float(kv["haze"])
    if "vmist" in kv and vm: vm[0].inputs[1].default_value = float(kv["vmist"])
for ob in bpy.data.objects:
    if "lamp" in kv and ob.name.startswith("ACV_streetlamps_disc"): ob["acv_gain"] = float(kv["lamp"])
    if "glow" in kv and ob.name.startswith("ACV_townglow_") and ob.name.endswith("_disc"): ob["acv_gain"] = float(kv["glow"])
if "fstop" in kv: bpy.data.objects["ACV_cam"].data.dof.aperture_fstop = float(kv["fstop"])
if "samples" in kv: scn.cycles.samples = int(kv["samples"])
if "pct" in kv:
    scn.render.resolution_percentage = int(kv["pct"])
    if tree:                                   # pixel-sized blurs (the valley mist) grow with the frame, so a 4K master looks like the 1080p plate
        for n in tree.nodes:
            if n.bl_idname == "CompositorNodeBlur":
                try:
                    sx, sy = n.inputs["Size"].default_value[:]; k = int(kv["pct"]) / 100
                    n.inputs["Size"].default_value = (sx * k, sy * k); print("blur", n.name, (sx, sy), "->", (sx * k, sy * k), flush=True)
                except Exception as e_:
                    print("blur scale failed", repr(e_), flush=True)
scn.cycles.use_denoising = True; scn.cycles.denoiser = "OPENIMAGEDENOISE"
if os.environ.get("VEER_CPU") != "1":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind_ = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind_; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind_
    scn.cycles.device = "GPU"
scn.frame_set(FRAME)
scn.render.filepath = OUT
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("STILL", FRAME, OUT, round(time.time() - t0, 1), "s", kv, flush=True)
