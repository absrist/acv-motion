"""Veerappan Chapter I, shot I-03: the cassette on the table, the night of 30 July 2000 (Mac, 2026-12-20).

User: "For the cassette color, maintain the same color palette, not other colors. Also our visual style."
Look = the film's two-tone reconstruction look (Frame Rules 2026-12-19 22:24): every surface a shade of white or grey,
colour only from the lights (amber bulb #F4A340, teal moonlight #397F78), shadows charcoal, a pinch of gloss at night,
tiny rounded edges, low-poly shapes with real textures. Look frame: GPT References/10 Chapter I The Cassette/GPT_CH01_I03.
Real sizes: a compact cassette is 100.4 x 63.8 x 12 mm (8.7 mm body + the head ridge).

  Blender -b --python build_cassette_v1.py -- <out.blend>
"""
import bpy, math, os, sys
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGV[0] if ARGV else os.path.join(os.path.dirname(os.path.abspath(__file__)), "cassette_v1.blend")
TEX = os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures")

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
scn = bpy.context.scene


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def link(o):
    scn.collection.objects.link(o); return o


def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return link(bpy.data.objects.new(name, me))


def box(name, cx, cy, cz, sx, sy, sz, mat, bevel=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
    o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if bevel: bev(o, bevel, seg)
    return o


def cyl(name, x, y, z, r, h, mat, verts=32, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    if bevel: bev(o, bevel, 2)
    return o


def bev(o, w, seg=2):
    m = o.modifiers.new("tiny_round", "BEVEL"); m.width = w; m.segments = seg
    m.limit_method = "ANGLE"; m.angle_limit = math.radians(40); m.harden_normals = False
    return m


def principled(name, base, rough=0.6, coat=0.0, coat_r=0.1, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(base), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_r; b.inputs["Specular IOR Level"].default_value = spec
    return m


def photo_grey(name, stem, dark, light, rough_rng, scale, coat=0.0, coat_r=0.1, nstr=0.6):
    """Two-tone photo material: the scan's light and shade only, laid between two shades of grey/white."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, nc):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f"{stem}_{kind}_2k.jpg"))
        if nc: t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.2; L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("diff", False); bw = N.new("ShaderNodeRGBToBW"); L.new(d.outputs["Color"], bw.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.35
    L.new(bw.outputs[0], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*lin(dark), 1); mix.inputs["B"].default_value = (*lin(light), 1)
    L.new(mr.outputs["Result"], mix.inputs["Factor"]); L.new(mix.outputs["Result"], b.inputs["Base Color"])
    r = img("rough", True); rr = N.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough_rng
    L.new(r.outputs["Color"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    n = img("nor_gl", True); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr
    L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = coat_r
    return m


def emit(name, hexs, strength, glass=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*lin(hexs), 1); e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"]); return m


# ---------------- palette (two-tone) ----------------
WHITE, OFFW, PEARL, LGREY, MGREY, SHADOW, NIGHT = "#F2F0E9", "#E5E3DC", "#D8D7D1", "#A8AAA5", "#626762", "#303532", "#111917"
AMBER, TEAL = "#F4A340", "#397F78"

M = dict(
    table=photo_grey("ACV_table_wood", "dark_wooden_planks", "#1d211f", "#4f534f", (0.72, 0.88), 1.6),      # matte, a step darker (user 19:00)
    wall=photo_grey("ACV_lime_wall", "beige_wall_001", "#555854", "#9c9e99", (0.88, 0.97), 0.9, nstr=0.9),
    shell=principled("ACV_cassette_shell", OFFW, 0.16, coat=1.0, coat_r=0.03, spec=0.85),       # the one glossy thing
    label=principled("ACV_cassette_label", WHITE, 0.45, coat=0.5, coat_r=0.06),
    window=None,
    tape=principled("ACV_tape_pack", "#2b2f2d", 0.18, coat=0.8, coat_r=0.04),
    hub=principled("ACV_hub", WHITE, 0.45),
    hole=principled("ACV_dark_hole", "#141816", 0.9),
    screw=principled("ACV_screw", LGREY, 0.3, metal=1.0),
    frame=photo_grey("ACV_window_wood", "dark_wooden_planks", "#262a28", "#555955", (0.75, 0.9), 3.0),
    pot=principled("ACV_steel_pot", "#8d8f8a", 0.55, metal=0.6),
    shelf=principled("ACV_shelf", MGREY, 0.7),
    floor=principled("ACV_floor", "#2c302d", 0.8),
)
gw = bpy.data.materials.new("ACV_cassette_window"); gw.use_nodes = True
gb = gw.node_tree.nodes["Principled BSDF"]; gb.inputs["Transmission Weight"].default_value = 1.0
gb.inputs["Roughness"].default_value = 0.03; gb.inputs["Base Color"].default_value = (*lin(WHITE), 1); gb.inputs["IOR"].default_value = 1.5
M["window"] = gw

# ---------------- room ----------------
TOP = 0.75                                                   # table top height (m)
box("Table_top", 0.0, 0.0, TOP - 0.02, 1.8, 0.9, 0.04, M["table"], bevel=0.004)
box("Floor", 0, 0.6, -0.01, 6, 6, 0.02, M["floor"])
box("Back_wall", 0, 1.55, 1.5, 6, 0.1, 3.0, M["wall"])
box("Left_wall", -1.05, 0.5, 1.5, 0.1, 3.0, 3.0, M["wall"])
# window in the back wall, right side: opening with wooden frame and bars (90s village window)
WX, WZ, WW, WH = 0.62, 1.30, 0.95, 0.85
for o in [o for o in scn.objects if o.name == "Back_wall"]:
    cut = box("cut", WX, 1.55, WZ, WW, 0.3, WH, M["hole"])
    md = o.modifiers.new("win", "BOOLEAN"); md.object = cut; md.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="win")
    bpy.data.objects.remove(cut, do_unlink=True)
FT = 0.06
box("Win_frame_L", WX - WW / 2 + FT / 2, 1.53, WZ, FT, 0.12, WH, M["frame"], bevel=0.003)
box("Win_frame_R", WX + WW / 2 - FT / 2, 1.53, WZ, FT, 0.12, WH, M["frame"], bevel=0.003)
box("Win_frame_T", WX, 1.53, WZ + WH / 2 - FT / 2, WW, 0.12, FT, M["frame"], bevel=0.003)
box("Win_frame_B", WX, 1.50, WZ - WH / 2 + FT / 2, WW + 0.1, 0.2, FT, M["frame"], bevel=0.003)
for i in range(1, 5):
    x = WX - WW / 2 + i * WW / 5
    cyl(f"Win_bar_{i}", x, 1.55, WZ, 0.007, WH - 0.1, M["screw"], verts=12)
box("Win_mullion", WX, 1.56, WZ, 0.035, 0.05, WH - 0.1, M["frame"], bevel=0.002)
# outside: a dark teal night, rain streaks lit by the moon
sky = box("Night_outside", WX, 2.6, WZ, 3.0, 0.02, 2.5, emit("ACV_night_sky", "#0d1715", 0.25))
rain = bpy.data.materials.new("ACV_rain_streaks"); rain.use_nodes = True; rain.blend_method = "BLEND"
N, L = rain.node_tree.nodes, rain.node_tree.links; N.remove(N["Principled BSDF"])
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (90.0, 1.0, 1.2)
L.new(tc.outputs["Object"], mp.inputs["Vector"])
drv = mp.inputs["Location"].driver_add("default_value", 2).driver; drv.expression = "-frame*0.22"
mp.inputs["Rotation"].default_value = (0.0, math.radians(8), 0.0)
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 1.0
L.new(mp.outputs["Vector"], nz.inputs["Vector"])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.66; cr.color_ramp.elements[1].position = 0.74
L.new(nz.outputs["Fac"], cr.inputs["Fac"])
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin("#7fc4bb"), 1); em.inputs["Strength"].default_value = 1.4
tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
L.new(cr.outputs["Color"], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
for k, yy in enumerate((1.85, 2.15)):
    r_ = box(f"Rain_{k}", WX, yy, WZ, 2.2, 0.002, 2.2, rain)
    r_.rotation_euler = (0, 0, 0); r_.location.z += 0.13 * k
# shelf with a steel pot in the dark middle background (as in the look frame)
box("Shelf", -0.15, 1.42, 0.98, 0.6, 0.18, 0.03, M["shelf"], bevel=0.003)
pot = cyl("Steel_pot", -0.18, 1.42, 1.105, 0.09, 0.22, M["pot"], verts=40, bevel=0.004)
cyl("Pot_neck", -0.18, 1.42, 1.25, 0.055, 0.07, M["pot"], verts=40, bevel=0.003)

# ---------------- the cassette (real size) ----------------
CW, CD, CT = 0.1004, 0.0638, 0.0087                          # width, depth, body thickness
cas_parts = []
body = box("Cas_body", 0, 0, CT / 2, CW, CD, CT, M["shell"]); cas_parts.append(body)
ridge = box("Cas_head_ridge", 0, -CD / 2 + 0.006, CT + 0.0012, 0.066, 0.012, 0.0024, M["shell"]); cas_parts.append(ridge)
# window cavity through the top (tape visible), then glass
cut = box("cut", 0, 0.002, CT * 0.75, 0.046, 0.017, CT * 0.7, M["hole"])
md = body.modifiers.new("win", "BOOLEAN"); md.object = cut; md.operation = "DIFFERENCE"
bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="win"); bpy.data.objects.remove(cut, do_unlink=True)
bev(body, 0.0007, 2)
cas_parts.append(box("Cas_glass", 0, 0.002, CT - 0.0003, 0.046, 0.017, 0.0004, M["window"]))
# label: the plain top band (no writing)
cas_parts.append(box("Cas_label", 0, 0.017, CT + 0.00012, 0.088, 0.024, 0.0002, M["label"]))
cas_parts.append(box("Cas_label_low", 0, -0.0135, CT + 0.00012, 0.088, 0.008, 0.0002, M["label"]))
for sx in (-1, 1):
    hx = sx * 0.0212
    cas_parts.append(cyl(f"Cas_tape_{sx}", hx, 0.002, CT * 0.55, 0.0145 if sx < 0 else 0.0105, CT * 0.45, M["tape"], 48))
    cas_parts.append(cyl(f"Cas_hub_{sx}", hx, 0.002, CT * 0.6, 0.0062, CT * 0.5, M["hub"], 24, bevel=0.0003))
    cas_parts.append(cyl(f"Cas_hubhole_{sx}", hx, 0.002, CT * 0.62, 0.0038, CT * 0.52, M["hole"], 6))
for k, (x, wdt) in enumerate([(-0.028, 0.006), (-0.011, 0.004), (0.0, 0.007), (0.011, 0.004), (0.028, 0.006)]):
    cas_parts.append(box(f"Cas_head_open_{k}", x, -CD / 2 - 0.0002, CT * 0.42, wdt, 0.0006, CT * 0.38, M["hole"]))
for (x, y) in [(-0.046, 0.028), (0.046, 0.028), (-0.046, -0.028), (0.046, -0.028), (0, 0.028)]:
    cas_parts.append(cyl("Cas_screw", x, y, CT + 0.0001, 0.0016, 0.0004, M["screw"], 16))
cas = bpy.data.objects.new("Cassette", None); link(cas)
for p in cas_parts: p.parent = cas
CX, CY = -0.25, -0.05
cas.location = (CX, CY, TOP); cas.rotation_euler = (0, 0, math.radians(-12))

# ---------------- lights ----------------
BX, BY, BZ = -0.55, 0.05, 1.02                                 # bare bulb hanging above-left of the table (key light)
bulb_glass = cyl("Bulb", BX, BY, BZ + 0.035, 0.012, 0.03, M["screw"], 16)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(BX, BY, BZ)); b2 = bpy.context.active_object
b2.name = "Bulb_globe"; b2.data.materials.append(emit("ACV_bulb_globe", "#ffb76a", 18.0))
cyl("Bulb_wire", BX, BY, BZ + 0.7, 0.003, 1.3, M["hole"], 8)
# ambulance-road look (user 19:00): the warm light falls on the subject only. The bulb is a dim glow for the room and
# a narrow warm cone from it onto the cassette; the rest of the room is teal night and charcoal.
pl = bpy.data.lights.new("Bulb_light", "POINT"); pl.energy = 1.6; pl.color = lin(AMBER); pl.shadow_soft_size = 0.03
link(bpy.data.objects.new("Bulb_light", pl)).location = (BX, BY - 0.04, BZ)
sp = bpy.data.lights.new("Bulb_on_cassette", "SPOT"); sp.energy = 9; sp.color = (1.0, 0.82, 0.62); sp.shadow_soft_size = 0.03   # pale warm, like the ambulance headlight pool
sp.spot_size = math.radians(16); sp.spot_blend = 0.85
spo = link(bpy.data.objects.new("Bulb_on_cassette", sp)); spo.location = (BX, BY - 0.04, BZ - 0.04)
_d = Vector((CX, CY, TOP)) - spo.location; spo.rotation_euler = _d.to_track_quat("-Z", "Y").to_euler()
# gloss: a thin teal-cyan strip behind-right, unseen by the camera, so the coated shell carries one long highlight
rim = bpy.data.lights.new("Rim_gloss", "AREA"); rim.shape = "RECTANGLE"; rim.size = 0.45; rim.size_y = 0.04
rim.energy = 6.0; rim.color = (0.42, 1.0, 0.90)
rmo = link(bpy.data.objects.new("Rim_gloss", rim)); rmo.location = (CX + 0.22, CY + 0.38, TOP + 0.10); rmo.visible_camera = False
_r = Vector((CX, CY, TOP)) - rmo.location; rmo.rotation_euler = _r.to_track_quat("-Z", "Y").to_euler()
_cas = bpy.data.collections.new("ACV_cassette_parts")      # light linking: the strip lights the cassette only (not the table)
for _o in bpy.data.objects:
    _p = _o.parent
    while _p is not None and _p.name != "Cassette": _p = _p.parent
    if _p is not None: _cas.objects.link(_o)
rmo.light_linking.receiver_collection = _cas
moon = bpy.data.lights.new("Moon_window", "AREA"); moon.shape = "RECTANGLE"; moon.size = WW; moon.size_y = WH
moon.energy = 30; moon.color = (0.42, 1.0, 0.90)              # 90s teal-cyan
mo = link(bpy.data.objects.new("Moon_window", moon)); mo.location = (WX, 1.8, WZ + 0.15); mo.visible_camera = False
mo.rotation_euler = (math.radians(-75), 0, math.radians(-12))           # tilted down onto the table, as moonlight through bars
w = scn.world or bpy.data.worlds.new("World"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin(NIGHT), 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15

# ---------------- camera: 32 mm, low over the table, cassette lower-left third, bulb top-left, window right ----------------
cd = bpy.data.cameras.new("Cam"); cd.lens = 40; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0; cd.dof.focus_object = cas
cam = link(bpy.data.objects.new("Cam", cd)); scn.camera = cam
# placed by angles: cassette ~12 deg right / 22 deg down from the lens, window ~26 deg right / 10 deg up;
# aim between them so the cassette sits lower-left and the barred window glows upper-right
cd.lens = 32
P0 = Vector((CX - 0.08, CY - 0.36, TOP + 0.15))
YAW, PITCH = math.radians(24.5), math.radians(-12.0)
fwd = Vector((math.sin(YAW) * math.cos(PITCH), math.cos(YAW) * math.cos(PITCH), math.sin(PITCH)))
cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
scn.frame_start, scn.frame_end = 1, 240
cam.location = P0; cam.keyframe_insert("location", frame=1)
CAS_PT = Vector((CX + 0.02, CY, TOP + 0.006))                 # dolly straight down the line to the cassette: it keeps its
cam.location = P0 + (CAS_PT - P0) * 0.25; cam.keyframe_insert("location", frame=240)   # place in frame and grows (v1 slid down)

# ---------------- render ----------------
scn.render.engine = "CYCLES"; scn.cycles.samples = 160; scn.cycles.use_denoising = True
scn.render.resolution_x, scn.render.resolution_y = 1920, 1080; scn.render.fps = 24
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
scn.cycles.max_bounces = 6; scn.cycles.transmission_bounces = 6
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
