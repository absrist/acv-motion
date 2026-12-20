"""Flashback 1: water passes for moving water on the 4K stills (user, 2026-12-20 20:40: "Add the moving water").

  blender -b <fb1_dam_v1.blend | fb1_elephants_v1.blend> --factory-startup --python fb1_water_pass.py -- <out_dir>

Renders the still's own camera (frame 1, 3840x2160, same depth of field) once per water class, every surface swapped for
one emission material: the class's objects emit (1, a, b) where a, b = two world axes scaled into the class bounds,
everything else emits black (and keeps its alpha, so leaf cards and grass hide the water the way they do in the still).
16-bit PNG, Raw colour. Post (motion/_kit/acv_stillwater.py) divides a, b by the coverage (R) at soft edges, so each
water pixel knows where on the ground (or on the falling jet) it is, and draws ripples and flow that stay there.
Also writes passes.json (bounds, axes, and per scene: sluice positions / where the elephants' trunks meet the water).
"""
import bpy, json, os, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); os.makedirs(OUT, exist_ok=True)
BLEND = os.path.basename(bpy.data.filepath)
scn = bpy.context.scene

SPECS = {
    "fb1_dam_v1.blend": [("water", ["ACV_water_lake", "ACV_water_river"], "XY", (-2200, 2200, -1600, 3400)),
                         ("jets", ["ACV_spray_jet_"], "XZ", (-70, 70, -2, 22)),
                         ("foam", ["ACV_spray_foam"], "XY", (-95, 95, -130, -46))],
    "fb1_elephants_v1.blend": [("water", ["ACV_water_hole"], "XY", (-26, 26, 9, 39))],
}
spec = SPECS[BLEND]


def black_tree(m):
    """emission black, keeping the material's alpha (cut-out leaves and grass)"""
    if not m.use_nodes:
        m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    alpha = None
    for n in N:
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Alpha"].is_linked:
            alpha = n.inputs["Alpha"].links[0].from_socket
        elif n.type == "BSDF_PRINCIPLED" and n.inputs["Alpha"].default_value < 0.999 and alpha is None:
            alpha = n.inputs["Alpha"].default_value
    out = next((n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or N.new("ShaderNodeOutputMaterial")
    for s in ("Surface", "Volume", "Displacement"):
        for l in list(out.inputs[s].links):
            L.remove(l)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0, 0, 0, 1); em.inputs["Strength"].default_value = 0
    if alpha is None:
        L.new(em.outputs[0], out.inputs["Surface"])
    else:
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
        if isinstance(alpha, float):
            mx.inputs[0].default_value = alpha
        else:
            L.new(alpha, mx.inputs[0])
        L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])


def code_mat(name, axes, b):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    geo = N.new("ShaderNodeNewGeometry"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sx.inputs[0])
    cc = N.new("ShaderNodeCombineColor"); cc.inputs[0].default_value = 1.0
    for k, (ax, lo, hi) in enumerate(((axes[0], b[0], b[1]), (axes[1], b[2], b[3]))):
        mr = N.new("ShaderNodeMapRange"); mr.clamp = True
        mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
        L.new(sx.outputs[ax], mr.inputs["Value"]); L.new(mr.outputs[0], cc.inputs[k + 1])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    L.new(cc.outputs["Color"], em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    return m


# ---- every material black (alpha kept); volumes (haze) off; world black; lights don't matter (no BSDFs left)
for m in list(bpy.data.materials):
    black_tree(m)
for o in scn.objects:
    if o.name.startswith("ACV_beam_haze") or (o.type == "MESH" and any(s.material and s.material.name.startswith("ACV_haze") for s in o.material_slots)):
        o.hide_render = True
wd = bpy.data.worlds.new("ACV_black"); wd.use_nodes = True
bg = wd.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0, 0, 0, 1); bg.inputs["Strength"].default_value = 0.0
scn.world = wd

# ---- render settings: the still's camera, frame and lens, no grading
scn.frame_set(1)
c = scn.cycles; c.device = "GPU"; c.samples = 32; c.use_adaptive_sampling = False; c.use_denoising = False
c.max_bounces = 0; c.diffuse_bounces = 0; c.glossy_bounces = 0; c.transmission_bounces = 0; c.volume_bounces = 0
c.transparent_max_bounces = 16; c.caustics_reflective = False; c.caustics_refractive = False
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
except Exception as e:
    print("[water] GPU setup:", e); c.device = "CPU"
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 3840, 2160, 100
scn.render.use_motion_blur = False; scn.render.film_transparent = False
scn.render.use_compositing = False; scn.render.use_sequencer = False
scn.view_settings.view_transform = "Raw"; scn.view_settings.look = "None"
scn.view_settings.exposure = 0.0; scn.view_settings.gamma = 1.0; scn.view_settings.use_curve_mapping = False
if hasattr(scn.render, "dither_intensity"):
    scn.render.dither_intensity = 0.0
ims = scn.render.image_settings; ims.file_format = "PNG"; ims.color_depth = "16"; ims.color_mode = "RGB"
if hasattr(ims, "color_management"):
    ims.color_management = "FOLLOW_SCENE"

# ---- one render per class
info = {"blend": BLEND, "frame": 1, "size": [3840, 2160], "passes": {}}
saved = {}
for name, prefixes, axes, b in spec:
    cm = code_mat("ACV_code_" + name, axes, b)
    objs = [o for o in scn.objects if o.type == "MESH" and any(o.name.startswith(p) for p in prefixes)]
    for o in objs:
        saved.setdefault(o.name, [s.material for s in o.material_slots])
        for s in o.material_slots:
            s.link = "OBJECT"; s.material = cm
    scn.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    info["passes"][name] = {"axes": axes, "bounds": list(b), "objects": [o.name for o in objs]}
    print("[water] pass", name, len(objs), "objects", flush=True)
    blk = bpy.data.materials.get("ACV_code_black")          # back to black for the next class
    if blk is None:
        blk = bpy.data.materials.new("ACV_code_black"); black_tree(blk)
    for o in objs:
        for s in o.material_slots:
            s.material = blk

# ---- extras the post needs
if BLEND == "fb1_dam_v1.blend":
    info["sluice_x"] = [-56.0 + 16.0 * i for i in range(8)]; info["sluice_z"] = 17.3; info["river_flow"] = [0, -1]
else:
    tips = []
    for o in scn.objects:                            # each elephant body: the trunk tip = its lowest vertex in front
        if o.type == "MESH" and o.name.endswith("_body"):
            mw = o.matrix_world; vs = [mw @ v.co for v in o.data.vertices]
            fwd = mw.to_3x3() @ Vector((1, 0, 0)); fwd.z = 0; fwd.normalize(); cen = sum(vs, Vector()) / len(vs)
            zmin = min(v.z for v in vs)
            low = [v for v in vs if v.z < zmin + 0.9]           # feet and the trunk's end; the trunk reaches furthest forward
            tip = max(low, key=lambda v: (v - cen).dot(fwd))
            tips.append({"name": o.name, "tip": [tip.x, tip.y, tip.z]})
    info["trunk_tips"] = tips
    wo = scn.objects.get("ACV_water_hole"); info["water_z"] = (wo.matrix_world @ wo.data.vertices[0].co).z if wo else 0.0
json.dump(info, open(os.path.join(OUT, "passes.json"), "w"), indent=1)
print("[water] DONE", OUT, flush=True)
