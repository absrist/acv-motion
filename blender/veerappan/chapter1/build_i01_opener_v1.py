"""Veerappan Chapter I, shot I-01: the chapter opener, "I / THE CASSETTE" typed on the cassette's own label (Mac, 2026-12-22).

Idea and look frame: GPT References/10 Chapter I The Cassette/GPT_CH01_I01_chapter_opener_label_v1.png (asked with our
frames first, as the shot list says). Same scene as I-03 (cassette_v1.blend: real sizes, two-tone, one amber bulb, teal
moonlight), seen from close up. 192 frames = 6 s + 1 s handles. Slow push in while the camera sinks a little; the focus
starts on the tape hubs and pulls to the title. Whites and greys, warm colour from the lamp only, subtle gloss.

  Blender -b cassette_v1.blend --python build_i01_opener_v1.py -- i01_opener_v1.blend
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
FONT = os.path.expanduser("~/ACViO/Assets/_Channel Assets/Fonts/Typewriter/CourierPrime-Bold.ttf")
scn = bpy.context.scene; D = bpy.data; cas = D.objects["Cassette"]; CT = 0.0087
N = 192


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def on_cassette(o, loc):
    o.parent = cas; o.location = loc
    lk = D.collections.get("ACV_cassette_parts")
    if lk and o.name not in lk.objects: lk.objects.link(o)
    return o


# ---- paper label and typewriter ink: a close-up needs fibre in the paper and uneven ink
lab = D.materials["ACV_cassette_label"]; nt = lab.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (*lin("#d9d7cf"), 1); b.inputs["Roughness"].default_value = 0.62; b.inputs["Coat Weight"].default_value = 0.10
tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 900; n1.inputs["Detail"].default_value = 6
nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.0001
nt.links.new(n1.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
ink = D.materials.new("ACV_type_ink"); ink.use_nodes = True; k = ink.node_tree; ib = k.nodes["Principled BSDF"]
ib.inputs["Roughness"].default_value = 1.0; ib.inputs["Specular IOR Level"].default_value = 0.0      # matte ink: no teal shine
itc = k.nodes.new("ShaderNodeTexCoord"); inz = k.nodes.new("ShaderNodeTexNoise"); inz.inputs["Scale"].default_value = 1400; inz.inputs["Detail"].default_value = 4
k.links.new(itc.outputs["Object"], inz.inputs["Vector"]); rp = k.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].position = 0.50; rp.color_ramp.elements[0].color = (*lin("#171a19"), 1)
rp.color_ramp.elements[1].position = 0.80; rp.color_ramp.elements[1].color = (*lin("#5a5c58"), 1)
k.links.new(inz.outputs["Fac"], rp.inputs["Fac"]); k.links.new(rp.outputs["Color"], ib.inputs["Base Color"])
# shell: fine moulded grain so the plastic is not a flat white
sh = D.materials["ACV_cassette_shell"]; st = sh.node_tree; sb = st.nodes["Principled BSDF"]
sb.inputs["Base Color"].default_value = (*lin("#c9c8c1"), 1); sb.inputs["Roughness"].default_value = 0.34; sb.inputs["Coat Weight"].default_value = 0.45; sb.inputs["Coat Roughness"].default_value = 0.10
stc = st.nodes.new("ShaderNodeTexCoord"); sn = st.nodes.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 2200
st.links.new(stc.outputs["Object"], sn.inputs["Vector"]); sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.12; sbp.inputs["Distance"].default_value = 0.0001
st.links.new(sn.outputs["Fac"], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

# ---- the title: real type on the label, each letter a hair off line, like a typewriter
import random
random.seed(4); font = D.fonts.load(FONT)
def typed(text, size, y, name):
    adv = size * 0.6; x0 = -adv * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        if ch == " ": continue
        cu = D.curves.new(f"{name}_{i}", "FONT"); cu.body = ch; cu.font = font; cu.size = size; cu.align_x = "CENTER"; cu.fill_mode = "FRONT"
        cu.materials.append(ink); o = D.objects.new(cu.name, cu); scn.collection.objects.link(o)
        on_cassette(o, (x0 + i * adv, y + random.uniform(-1, 1) * size * 0.012, CT + 0.00026))
        o.rotation_euler = (0, 0, math.radians(random.uniform(-0.9, 0.9)))
typed("THE CASSETTE", 0.0104, 0.0137, "Title"); typed("I", 0.0072, 0.0225, "Num")

# ---- tidy for the close-up: no top-centre screw (it sat under the "I"), no lower paper strip, softer ridge edge, round hub holes
for o in [o for o in cas.children if (o.name.startswith("Cas_screw") and abs((o.matrix_parent_inverse @ o.location).x) < 0.005) or o.name == "Cas_label_low"]:
    o.hide_render = o.hide_viewport = True
rb = D.objects["Cas_head_ridge"].modifiers.new("tiny_round", "BEVEL"); rb.width = 0.0006; rb.segments = 3
for sx in (-1, 1):
    h = D.objects[f"Cas_hubhole_{sx}"]; h.hide_render = h.hide_viewport = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.0044, depth=CT * 0.52); o = bpy.context.active_object; o.name = f"Hub_hole_round_{sx}"
    o.data.materials.append(D.materials["ACV_dark_hole"]); on_cassette(o, (sx * 0.0212, 0.002, CT * 0.615))
lb = D.objects["Cas_label"]; lb.scale.y = 0.73; lb.location.y = 0.0203 - 0.017 * 0.73      # the label ends above the tape window
# ---- hub teeth (a close-up sees them)
for sx in (-1, 1):
    for t in range(6):
        a = t * math.pi / 3 + 0.3 * sx
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = f"Hub_tooth_{sx}_{t}"
        o.scale = (0.0016, 0.0009, CT * 0.5); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(D.materials["ACV_hub"])
        on_cassette(o, (sx * 0.0212 + math.cos(a) * 0.0037, 0.002 + math.sin(a) * 0.0037, CT * 0.635)); o.rotation_euler = (0, 0, a)

# ---- light: the lamp covers the cassette at a level where the paper keeps its texture; the pool falls off on the wood
sp = D.objects["Bulb_on_cassette"]; sp.data.energy = 3.1; sp.data.spot_size = math.radians(24); sp.data.spot_blend = 1.0; sp.data.color = (1.0, 0.71, 0.46)
sp.data.shadow_soft_size = 0.02
D.objects["Rim_gloss"].data.energy = 0.8
# the moonlight through the bars stays on the wood: on the shell it read as a stray teal sticker
ex = D.collections.new("ACV_moon_skip"); D.objects["Moon_window"].light_linking.receiver_collection = ex
for o in cas.children:
    ex.objects.link(o)
for c in ex.collection_objects: c.light_linking.link_state = "EXCLUDE"

# ---- camera: 50 mm, close; push in and sink a little; focus hubs -> title
M = Matrix.Translation(cas.location) @ cas.rotation_euler.to_matrix().to_4x4()
aim = M @ Vector((0, 0.004, CT)); foc = D.objects.new("Focus", None); scn.collection.objects.link(foc)
cd = D.cameras.new("Cam_I01"); cd.lens = 50; cd.sensor_width = 36; cd.dof.use_dof = True; cd.dof.focus_object = foc; cd.dof.aperture_fstop = 4.5; cd.dof.aperture_blades = 7
cd.shift_x = -0.055; cd.shift_y = 0.055; cd.clip_start = 0.005
cam = D.objects.new("Cam_I01", cd); scn.collection.objects.link(cam); scn.camera = cam; cam.rotation_mode = "QUATERNION"
scn.frame_start, scn.frame_end = 1, N
ease = lambda t: t * t * (3 - 2 * t)
prev = None
for f in range(1, N + 1):
    t = (f - 1) / (N - 1); s = 0.35 * t + 0.65 * ease(t)
    dist = 0.262 + (0.212 - 0.262) * s; el = math.radians(36 + (30 - 36) * s); az = math.radians(-14 + (-6 + 14) * s) + cas.rotation_euler.z
    cam.location = aim + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    q = (aim - cam.location).to_track_quat("-Z", "Y")
    if prev and q.dot(prev) < 0: q.negate()
    cam.rotation_quaternion = q; prev = q
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    r = ease(min(max((f - 40) / 62, 0), 1))
    foc.location = M @ Vector((0, 0.002 + (0.0150 - 0.002) * r, CT)); foc.keyframe_insert("location", frame=f)

scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, 100
scn.render.use_persistent_data = True; scn.cycles.samples = 160
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False); print("saved", OUT)
