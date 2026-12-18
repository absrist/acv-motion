"""Map markers for the kidnap route shots: a red glowing ball pin, or a small cloth flag that flies in the wind
(user's notes, 2026-12-18: "instead of that circle highlight use small camping flag (if used the flag should react to
the wind), or a red pin (red bubble glowing)").

Opens the saved regional clay scene, plants the marker at a place, and renders it as a transparent layer over the
plate: everything else renders as a shadow catcher, so the layer holds the marker and its real shadow in the scene's
own light (and the hills and trees still hide it where they should). HyperFrames lays the layer over the plate and adds
the glow and the labels. The .blend is never saved.

blender -b veer_kidnap_region_v1.blend --python markers.py -- <out_dir> <lat> <lon> [pin|flag|both] [flag_frames] [samples]

Writes in <out_dir>: pin_full.png (pin + shadow), pin_obj.png (pin alone, for the drop-in), flag/f_####.png (flag +
shadow, flying), markers.json (screen points: the pin's ball and tip, the flag's top and foot; sizes).
"""
import bpy, bmesh, math, os, sys, json, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
LAT, LON = float(argv[1]), float(argv[2])
KIND = argv[3] if len(argv) > 3 else "both"
NF = int(argv[4]) if len(argv) > 4 else 48
SAMPLES = int(argv[5]) if len(argv) > 5 else 96
os.makedirs(OUT, exist_ok=True)

HERE = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(HERE, "data", "region_vectors.json")))["grid"]
S = 1 / 5000.0
scn = bpy.context.scene
cam = scn.camera; terrain = bpy.data.objects["ACV_terrain"]; sun = bpy.data.objects["ACV_sun"]
RW, RH = scn.render.resolution_x, scn.render.resolution_y
BALL_PX = 44         # the pin's ball, across, in pixels
POLE_PX = 118        # the flag pole's height on screen, in pixels
WIND_AZ = 125.0      # the flag flies towards az 125: screen right for this camera (a westerly breeze, late September)


def model_xy(lat, lon):
    return (lon - g["clon"]) * g["mx"] * S, (lat - g["clat"]) * g["my"] * S


def ground(x, y):
    ok, loc, *_ = terrain.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
    return loc.z


def px(p):
    v = world_to_camera_view(scn, cam, p)
    return Vector((v.x * RW, (1 - v.y) * RH))


x0, y0 = model_xy(LAT, LON)
base = Vector((x0, y0, ground(x0, y0)))
fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
right = fwd.cross(Vector((0, 0, 1))).normalized()
fwd_h = Vector((fwd.x, fwd.y, 0)).normalized()
ppu = (px(base + right * 0.1) - px(base)).length / 0.1           # pixels per model unit, across the view
ppu_v = (px(base + Vector((0, 0, 0.1))) - px(base)).length / 0.1  # ... for an upright length
light_dir = (sun.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
print("place", [round(c, 4) for c in base], "px/unit", round(ppu, 1), "upright", round(ppu_v, 1), flush=True)


def shadow_tip(p):
    ok, loc, *_ = terrain.ray_cast(p, light_dir)
    return loc if ok else p


def mat(name, color, rough, metal=0.0, coat=0.0, emit=None, bump=0.0, bump_scale=60.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    if bump:   # scuffs and grain, so it looks handled, not CG-perfect
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump")
        nz.inputs["Scale"].default_value = bump_scale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_obj(name, bm, material, smooth=True):
    if smooth:
        for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); return ob


def cyl(r1, r2, h, z0, seg=40):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z0 + h / 2)); return bm


markers = {"pin": [], "flag": []}
info = {"res": [RW, RH], "place": [LAT, LON], "px_per_unit": round(ppu, 2)}

# ---------------- the red ball pin (after the user's reference: red ball, steel collar, long needle) ----------------
if KIND in ("pin", "both"):
    R = BALL_PX / 2 / ppu
    LN, CH = 2.6 * R, 0.34 * R                       # needle length, collar height
    m_ball = mat("pin_ball", (0.42, 0.010, 0.008), 0.32, coat=0.55, bump=0.05, bump_scale=9 / R)   # glow: HyperFrames
    m_coll = mat("pin_collar", (0.17, 0.165, 0.16), 0.33, metal=1.0, bump=0.03, bump_scale=20 / R)
    m_need = mat("pin_needle", (0.72, 0.72, 0.74), 0.25, metal=1.0, bump=0.02, bump_scale=30 / R)
    parts = [mesh_obj("pin_needle", cyl(0.012 * R, 0.15 * R, LN, 0.0, 24), m_need),
             mesh_obj("pin_collar_lo", cyl(0.40 * R, 0.40 * R, 0.11 * R, LN, 48), m_coll),
             mesh_obj("pin_collar_hi", cyl(0.33 * R, 0.30 * R, CH - 0.11 * R, LN + 0.11 * R, 48), m_coll)]
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=R)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, LN + CH + 0.93 * R)); parts.append(mesh_obj("pin_ball", bm, m_ball))
    # stuck in leaning a little away from the camera and to the left, as a hand would push it in: seen from this
    # height an upright pin hides its needle behind the ball, so the lean away shows the collar and the needle
    axis = (Vector((0, 0, 1)) + fwd_h * math.sin(math.radians(22)) - right * math.sin(math.radians(5))).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()
    sink = 0.55 * R
    for o in parts:
        o.location = base - axis * sink; o.rotation_euler = rot
    markers["pin"] = parts
    top = base + axis * (LN + CH + 1.93 * R - sink)
    ball = base + axis * (LN + CH + 0.93 * R - sink)
    info["pin"] = {"tip": [round(c, 1) for c in px(base)], "ball": [round(c, 1) for c in px(ball)],
                   "ball_px": BALL_PX, "top": [round(c, 1) for c in px(top)],
                   "shadow_tip": [round(c, 1) for c in px(shadow_tip(top))]}

# ---------------- the small camping flag (brass pole, red cloth with a swallowtail, flying in the wind) ----------------
flag_rig = []
if KIND in ("flag", "both"):
    P = POLE_PX / ppu_v
    RP, WF, HF, ND = 0.012 * P, 0.50 * P, 0.40 * P, 0.22
    NXF, NZF = 34, 26
    m_brass = mat("flag_brass", (0.62, 0.43, 0.18), 0.33, metal=1.0, bump=0.03, bump_scale=40 / P)
    m_cloth = mat("flag_cloth", (0.50, 0.035, 0.03), 0.82, sheen=0.5, bump=0.12, bump_scale=260 / P)
    pole = mesh_obj("flag_pole", cyl(RP, RP * 0.9, P + 0.08 * P, -0.08 * P, 20), m_brass)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=RP * 2.6)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, P + RP * 2.2)); knob = mesh_obj("flag_knob", bm, m_brass)
    for o in (pole, knob): o.location = base
    me = bpy.data.meshes.new("flag_cloth"); bm = bmesh.new(); vs = {}
    ztop = P - 0.03 * P
    for j in range(NZF + 1):
        xend = WF * (1 - ND * (1 - abs(2 * j / NZF - 1)))
        for i in range(NXF + 1):
            vs[i, j] = bm.verts.new((RP + xend * i / NXF, 0.0, ztop - HF + HF * j / NZF))
    for j in range(NZF):
        for i in range(NXF):
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1])); f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(m_cloth)
    cloth = bpy.data.objects.new("flag_cloth", me); scn.collection.objects.link(cloth)
    cloth.location = base
    cloth.rotation_euler = (0, 0, math.radians(90 - WIND_AZ + 70))   # starts across the wind; the wind swings it round
    vg = cloth.vertex_groups.new(name="pin"); vg.add([v.index for v in me.vertices if v.co.x < RP + 1e-6], 1.0, "REPLACE")
    cm = cloth.modifiers.new("cloth", "CLOTH"); s = cm.settings          # tuned in a test scene at this size
    s.quality = 12; s.mass = 0.006; s.air_damping = 1.0
    s.tension_stiffness = 15; s.compression_stiffness = 15; s.shear_stiffness = 8; s.bending_stiffness = 6
    s.vertex_group_mass = "pin"
    cloth.modifiers.new("smooth", "SUBSURF").levels = 1
    cloth.modifiers["smooth"].render_levels = 1
    wdir = Vector((math.sin(math.radians(WIND_AZ)), math.cos(math.radians(WIND_AZ)), 0.0))
    centre = base + Vector((0, 0, ztop - HF / 2))
    bpy.ops.object.effector_add(type="WIND", location=centre - wdir * 0.6 * P, rotation=wdir.to_track_quat("Z", "Y").to_euler())
    wind = bpy.context.view_layer.objects.active; wind.field.strength = 80; wind.field.noise = 1.5; wind.field.flow = 0.0
    bpy.ops.object.effector_add(type="TURBULENCE", location=centre)
    gust = bpy.context.view_layer.objects.active; gust.field.strength = 28; gust.field.size = 0.35 * P; gust.field.flow = 0.0
    gust.location = centre - wdir * 1.0 * P; gust.keyframe_insert("location", frame=1)
    gust.location = centre + wdir * 2.0 * P; gust.keyframe_insert("location", frame=200)   # the gusts drift through
    cm.point_cache.frame_start = 1; cm.point_cache.frame_end = 60 + NF
    markers["flag"] = [pole, knob, cloth]
    ptop = base + Vector((0, 0, P))
    info["flag"] = {"foot": [round(c, 1) for c in px(base)], "top": [round(c, 1) for c in px(ptop)],
                    "shadow_tip": [round(c, 1) for c in px(shadow_tip(ptop))], "pole_px": POLE_PX, "frames": NF,
                    "fps": scn.render.fps}

# ---------------- render: the marker (and its shadow) alone, over transparent ----------------
all_marker = {o.name for v in markers.values() for o in v}
others = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name not in all_marker]


def mode(kind, catch):
    """catch: the land catches the marker's shadow; else it only hides the marker (holdout). Other marker hidden."""
    for o in others:
        o.is_shadow_catcher = catch; o.is_holdout = not catch
    for k, objs in markers.items():
        for o in objs: o.hide_render = k != kind


def border(points, margin=60):
    xs = [p.x for p in points]; ys = [p.y for p in points]
    r = scn.render
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0.0, (min(xs) - margin) / RW); r.border_max_x = min(1.0, (max(xs) + margin) / RW)
    r.border_min_y = max(0.0, 1 - (max(ys) + margin) / RH); r.border_max_y = min(1.0, 1 - (min(ys) - margin) / RH)


r = scn.render; c = scn.cycles
r.film_transparent = True; r.use_persistent_data = True
sun.data.angle = math.radians(5)   # a slightly softer sun for the markers: their long 5 pm shadows fade with distance
c.device = "CPU"; c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.015
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "8"
print("scene ready", round(time.time() - T0), "s", flush=True)

if markers["pin"]:
    pts = [px(base), px(shadow_tip(top)), px(top)]
    for o in markers["pin"]:
        pts += [px(o.matrix_world @ Vector(b)) for b in o.bound_box]
    border(pts)
    for name, catch in (("pin_full", True), ("pin_obj", False)):
        mode("pin", catch); r.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("wrote", name, round(time.time() - T0), "s", flush=True)

if markers["flag"]:
    mode("flag", True)
    reach = WF * 1.15
    pts = [px(base), px(ptop), px(shadow_tip(ptop))]
    for dz in (0.0, -HF):
        for d in (wdir, -wdir, right, -right, fwd_h, -fwd_h):
            q = ptop + Vector((0, 0, dz)) + d * reach; pts += [px(q), px(shadow_tip(q))]
    border(pts, 40)
    os.makedirs(os.path.join(OUT, "flag"), exist_ok=True)
    c.samples = max(32, SAMPLES // 2)
    for f in range(1, 61 + NF):
        scn.frame_set(f)             # the cloth needs every frame in order; frames 1-60 let it settle into the wind
        if f > 60:
            r.filepath = os.path.join(OUT, "flag", f"f_{f - 60:04d}.png")
            bpy.ops.render.render(write_still=True)
            if (f - 60) % 8 == 0:
                print("flag frame", f - 60, "/", NF, round(time.time() - T0), "s", flush=True)

jp = os.path.join(OUT, "markers.json")      # keep what an earlier run (the other marker) wrote
old = json.load(open(jp)) if os.path.exists(jp) else {}
old.update(info); json.dump(old, open(jp, "w"), indent=1)
print("DONE", OUT, round(time.time() - T0), "s", flush=True)
