# mac_views.py: the last RF_BLOCK of realify.py on the Mac (2 Jan 2027): renders several cameras in one run on the processor, 9 times faster than the kit's own way.
# The big haze volume is left out of the picture and drawn as its own layer instead: <name>_fog.png says for every pixel how much haze lies before it, worked out from the kit's own haze numbers
# (RF_FOG, RF_FOG_LOW, RF_HAZE_D: thick near the ground, thin high up). fog_lay.sh puts it over the picture. The cones of light under the lamps stay real volumes (MK_CONES=0 leaves them out).
# MK_VIEWS="name:x,y,z,heading,pitch,lens;..." (heading 0 = north, clockwise; pitch + = down), UL_CPU = processor cores (4).
import sys as _s
def _num(k, d): return float(os.environ.get(k, "") or d)
_hz = []
for o in list(bpy.data.objects):
    if o.type == "MESH" and (o.name == "ACV_haze" or (o.name.startswith("cone_") and os.environ.get("MK_CONES", "1") == "0")): o.hide_render = True; _hz.append(o.name)
scn.render.engine = "CYCLES"; cy = scn.cycles; cy.device = "CPU"; scn.render.threads_mode = "FIXED"; scn.render.threads = int(_num("UL_CPU", 4)); cy.samples = SAMPLES; cy.use_denoising = True; cy.max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, SCALE; scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"; scn.render.use_persistent_data = True
try: scn.use_nodes = False
except Exception: pass
vs_ = scn.view_settings; EXP_ = _num("RF_EXP", .6); vs_.view_transform = "AgX"; vs_.look = "AgX - Base Contrast"; cam_ = scn.camera
for k_ in list(cam_.constraints): cam_.constraints.remove(k_)
cam_.animation_data_clear(); cam_.data.animation_data_clear(); cam_.data.clip_start = .1; cam_.data.dof.use_dof = False
# the haze layer's shader: 1 - exp(-haze between the camera and this point), for 3 layers that thin out with height (45 m, 12 m, and an even one)
fm = bpy.data.materials.new("MK_fog"); ft = fm.node_tree; ft.nodes.clear(); fo_ = ft.nodes.new("ShaderNodeOutputMaterial"); fe = ft.nodes.new("ShaderNodeEmission"); ft.links.new(fe.outputs[0], fo_.inputs[0])
def FM(op, a, b=0., c=None):
    n_ = ft.nodes.new("ShaderNodeMath"); n_.operation = op
    for i_, v_ in enumerate((a, b, c)):
        if v_ is None: continue
        if hasattr(v_, "node"): ft.links.new(v_, n_.inputs[i_])
        else: n_.inputs[i_].default_value = v_
    return n_.outputs[0]
fz = ft.nodes.new("ShaderNodeSeparateXYZ"); ft.links.new(ft.nodes.new("ShaderNodeNewGeometry").outputs["Position"], fz.inputs[0]); fd = ft.nodes.new("ShaderNodeCameraData").outputs["View Distance"]; fh = ft.nodes.new("ShaderNodeValue"); hp_ = FM("MAXIMUM", FM("SUBTRACT", fz.outputs[2], float(c0.z)), -5.); dh_ = FM("SUBTRACT", hp_, fh.outputs[0]); dh_ = FM("ADD", dh_, FM("MULTIPLY", FM("COMPARE", dh_, 0., .05), .1))
def lay_(H, dens): return FM("MULTIPLY", FM("DIVIDE", FM("MULTIPLY", FM("SUBTRACT", FM("EXPONENT", FM("DIVIDE", fh.outputs[0], -H)), FM("EXPONENT", FM("DIVIDE", hp_, -H))), H * dens), dh_), fd)
tau_ = FM("ADD", FM("ADD", lay_(45., _num("RF_FOG", .0013)), lay_(12., _num("RF_FOG_LOW", .0032))), FM("MULTIPLY", fd, _num("RF_HAZE_D", .00012))); ft.links.new(FM("SUBTRACT", 1., FM("EXPONENT", FM("MULTIPLY", tau_, -_num("MK_FOG", 1)))), fe.inputs[1])
for v_ in os.environ["MK_VIEWS"].split(";"):
    n_, q_ = v_.split(":"); x_, y_, z_, h_, p_, l_ = [float(t) for t in q_.split(",")]; cam_.location = (x_, y_, z_); cam_.rotation_euler = (math.pi / 2 - math.radians(p_), 0, -math.radians(h_)); cam_.data.lens = l_; fh.outputs[0].default_value = max(z_ - float(c0.z), -5.)
    base_ = os.path.splitext(OUT)[0] + "_" + n_; vl_ = bpy.context.view_layer
    vl_.material_override = None; vs_.view_transform = "AgX"; vs_.look = "AgX - Base Contrast"; vs_.exposure = EXP_; cy.samples = SAMPLES; cy.use_denoising = True; scn.render.film_transparent = False; scn.render.image_settings.color_mode = "RGB"; scn.render.filepath = base_ + ".png"; bpy.ops.render.render(write_still=True)
    vl_.material_override = fm; vs_.look = "None"; vs_.view_transform = "Raw"; vs_.exposure = 0; cy.samples = 8; cy.use_denoising = False; scn.render.film_transparent = True; scn.render.image_settings.color_mode = "BW"; scn.render.filepath = base_ + "_fog.png"; cn_ = [o for o in bpy.data.objects if o.name.startswith("cone_") and not o.hide_render]
    for o in cn_: o.hide_render = True
    bpy.ops.render.render(write_still=True)
    for o in cn_: o.hide_render = False
    print("DONE view", n_, flush=True)
print("DONE mac_views; haze volume left out:", len(_hz), flush=True); _s.stdout.flush(); os._exit(0)
