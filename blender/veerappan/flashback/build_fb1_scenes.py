"""Veerappan flashback 1: the sandalwood hideout (FB1_S06) and the tusks (FB1_S07). 2026-12-20.

User: "build the sandalwood and tusk scenes - remember we are going for low-poly, 3D minimal look, with real textures,
but not the photorealistic, we need a bit of glossy look as well so that we get some good soft light".

  blender -b --factory-startup --python build_fb1_scenes.py -- sandal|tusks <out.blend> [render.png] [samples]

Look: low-poly shapes (hewn billets 6-8 sides, 12-sided tusks, 8-sided poles) with tiny bevels, real photo textures,
a little gloss (coat) everywhere so a big soft dusk key and the lantern leave soft highlights. Rendered neutral; the
flashback colour came after, from motion/_kit/acv_flashback_grade.py (warm archive look). Since 2026-12-20 19:00 the colours
are the ambulance road's instead (FB1_LOOK=twotone, the default; _kit/acv_recolour.py); FB1_LOOK=archive builds the old way.
Real references: 01 Research/Images/Flashback 1 refs (sandalwood, tusks)/ (billets are axe-hewn, pale cream to golden;
Asian tusks 1-1.4 m, creamy with grey-brown weathering, hollow root). Facts: 1990, the STF seized 65 tonnes of
sandalwood from his hideout at Marthahalli (research v2 timeline).
Textures: ChatGPT-generated photos made into PBR sets (acv_photo_pbr.py) in gpt_kit/fb1_v1/pbr/<SET>/; a procedural
stand-in is used for any set not there yet.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["sandal"]
SCENE = argv[0]
OUT = argv[1] if len(argv) > 1 else None
RENDER = argv[2] if len(argv) > 2 else None
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
KIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))   # PC or Mac
ACV = r"S:/ACViO" if os.name == "nt" else os.path.expanduser("~/ACViO")    # the ACViO root on this machine
sys.path.insert(0, KIT)
import acv_megascans as ms

HERE = os.path.dirname(os.path.abspath(__file__))
PBR = os.path.normpath(os.path.join(HERE, "..", "gpt_kit", "fb1_v1", "pbr"))
VIL = ACV + r"/Assets/_Channel Assets/Library/03 Textures/Village set (ChatGPT generated, ours)"
R = random.Random(7)


def log(*a): print("[fb1]", *a, flush=True)


# ---------------------------------------------------------------- materials
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    return m, N, L, N["Principled BSDF"]


def pbr_paths(name, root=PBR):
    d = os.path.join(root, name)
    p = lambda k: os.path.join(d, f"{name}_{k}.png")
    return p if os.path.exists(p("BaseColor")) else None


def gloss(B, coat=0.25, coat_r=0.12):
    B.inputs["Coat Weight"].default_value = coat; B.inputs["Coat Roughness"].default_value = coat_r


def photo_mat(name, paths, tile, coords="UV", uv="UVMap", rough=(0.3, 0.7), bump=(0.5, 0.01), coat=(0.2, 0.12), gain=1.0):
    m, N, L, B = mat(name)
    if coords == "UV":
        src = N.new("ShaderNodeUVMap"); src.uv_map = uv; so = src.outputs["UV"]
    else:
        src = N.new("ShaderNodeTexCoord"); so = src.outputs["Object"]
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; vm.inputs[1].default_value = tuple(1.0 / t for t in tile)
    L.new(so, vm.inputs[0])

    def T(k, nc):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(paths(k), check_existing=True); t.interpolation = "Cubic"
        if nc: t.image.colorspace_settings.name = "Non-Color"
        if coords == "BOX": t.projection = "BOX"; t.projection_blend = 0.3
        L.new(vm.outputs[0], t.inputs["Vector"]); return t
    tb, th, tr = T("BaseColor", False), T("Height", True), T("Roughness", True)
    col = tb.outputs["Color"]
    if gain != 1.0:
        mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs[0].default_value = 1.0
        mm.inputs[7].default_value = (gain, gain, gain, 1); L.new(col, mm.inputs[6]); col = mm.outputs[2]
    L.new(col, B.inputs["Base Color"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = rough[0]; mr.inputs[4].default_value = rough[1]
    L.new(tr.outputs["Color"], mr.inputs[0]); L.new(mr.outputs[0], B.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[0]; bp.inputs["Distance"].default_value = bump[1]
    L.new(th.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    gloss(B, *coat)
    return m


def desat(m_, sat=0.4, val=1.0):
    """put a Hue/Saturation node in front of the Base Color: the flashback grade keeps amber only for the lantern"""
    N = m_.node_tree.nodes; L = m_.node_tree.links
    B = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if not B.inputs["Base Color"].links: return
    src = B.inputs["Base Color"].links[0].from_socket
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
    L.new(src, hs.inputs["Color"]); L.new(hs.outputs["Color"], B.inputs["Base Color"])


def wood_proc(name, c1, c2, rings=False, rough=0.45, coat=(0.2, 0.12)):
    """stand-in until the ChatGPT photo arrives: grain along the UV v (length), or rings for end grain"""
    m, N, L, B = mat(name)
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    if rings:
        w = N.new("ShaderNodeTexWave"); w.wave_type = "RINGS"; w.inputs["Scale"].default_value = 18.0
    else:
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (40.0, 2.0, 1.0); L.new(uv.outputs["UV"], mp.inputs["Vector"])
        w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 3.0; w.inputs["Detail"].default_value = 8.0
        L.new(mp.outputs["Vector"], w.inputs["Vector"])
    if rings: L.new(uv.outputs["UV"], w.inputs["Vector"]); w.inputs["Distortion"].default_value = 2.0; w.inputs["Detail"].default_value = 3.0
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(w.outputs[0], cr.inputs[0])
    L.new(cr.outputs[0], B.inputs["Base Color"]); B.inputs["Roughness"].default_value = rough
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.004
    L.new(w.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    gloss(B, *coat)
    return m


def flat(name, rgb, rough=0.5, metal=0.0, coat=(0.2, 0.15)):
    m, N, L, B = mat(name)
    B.inputs["Base Color"].default_value = (*rgb, 1); B.inputs["Roughness"].default_value = rough; B.inputs["Metallic"].default_value = metal
    gloss(B, *coat); return m


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---------------------------------------------------------------- mesh helpers
def new_obj(name, bm, mats, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    for m_ in mats: me.materials.append(m_)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def bevel(ob, w=0.006, seg=2, ang=35):
    md = ob.modifiers.new("ACV_round", "BEVEL"); md.width = w; md.segments = seg
    md.limit_method = "ANGLE"; md.angle_limit = math.radians(ang); return md


def prism(bm, uvl, M, length, radius, n=8, jit=0.12, s1=0.0, s2=0.0, rng=R, cap_mi=1, side_mi=0, taper=1.0):
    """hewn billet / pole: n-sided prism along local z, radius jitter per edge, slanted ends (axe cuts).
    UV in metres: u around, v along (grain)."""
    angs = [2 * math.pi * i / n + rng.uniform(-0.12, 0.12) for i in range(n)]
    rr = [radius * rng.uniform(1 - jit, 1 + jit) for _ in range(n)]
    sx, sy = rng.uniform(-1, 1), rng.uniform(-1, 1)
    bot, top = [], []
    for a, r in zip(angs, rr):
        x, y = math.cos(a) * r, math.sin(a) * r
        zb = -length / 2 + s1 * (x * sx + y * sy) / max(radius, 1e-3) * radius
        zt = length / 2 + s2 * (x * sy - y * sx) / max(radius, 1e-3) * radius
        bot.append(bm.verts.new(M @ Vector((x, y, zb)))); top.append(bm.verts.new(M @ Vector((x * taper, y * taper, zt))))
    u = 0.0
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((bot[i], bot[j], top[j], top[i])); f.material_index = side_mi
        w = (Vector((math.cos(angs[i]) * rr[i], math.sin(angs[i]) * rr[i], 0)) - Vector((math.cos(angs[j]) * rr[j], math.sin(angs[j]) * rr[j], 0))).length
        for lp, (uu, vv) in zip(f.loops, ((u, 0), (u + w, 0), (u + w, length), (u, length))): lp[uvl].uv = (uu, vv)
        u += w
    for ring, rev in ((bot, True), (top, False)):
        f = bm.faces.new(list(reversed(ring)) if rev else ring); f.material_index = cap_mi
        c = sum((v.co for v in ring), Vector()) / n
        for lp in f.loops:
            d = M.inverted().to_3x3() @ (lp.vert.co - c); lp[uvl].uv = (d.x + 0.5, d.y + 0.5)


def prism_obj(name, M, length, radius, mats, **kw):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    prism(bm, uvl, M, length, radius, **kw)
    return new_obj(name, bm, mats)


# ---------------------------------------------------------------- shared set
def set_common():
    ms.clear_scene()
    for b in list(bpy.data.meshes) + list(bpy.data.materials) + list(bpy.data.cameras) + list(bpy.data.lights):
        try: (bpy.data.meshes if isinstance(b, bpy.types.Mesh) else bpy.data.materials if isinstance(b, bpy.types.Material)
              else bpy.data.cameras if isinstance(b, bpy.types.Camera) else bpy.data.lights).remove(b)
        except Exception: pass
    sc = bpy.context.scene
    # ground: leaf litter scan at real size
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); g = bpy.context.object; g.name = "ACV_ground"   # no edge in a low camera
    ms.apply_surface(g, "Dry Fallen Leaves")
    for ms_ in g.data.materials: desat(ms_, 0.4, 0.45)
    # world: dusk sky, a little cool so the lantern reads warm
    w = bpy.data.worlds.new("ACV_dusk"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.50, 0.53, 0.58, 1); bg.inputs["Strength"].default_value = 0.22
    sc.world = w
    # big soft key (the dusk sky glow), neutral: soft glossy highlights
    kl = bpy.data.lights.new("ACV_key_soft", "AREA"); kl.shape = "DISK"; kl.size = 6.0; kl.energy = 700; kl.color = (0.93, 0.95, 1.0)
    ko = bpy.data.objects.new("ACV_key_soft", kl); sc.collection.objects.link(ko); ko.location = (-6.5, -3.5, 6.0)
    ko.rotation_euler = (Vector((0, 0, 0.6)) - ko.location).to_track_quat("-Z", "Y").to_euler()
    # low dusk sun from behind: rim + long soft shadows
    sl = bpy.data.lights.new("ACV_dusk_sun", "SUN"); sl.energy = 1.4; sl.angle = math.radians(6); sl.color = (1.0, 0.90, 0.80)
    so = bpy.data.objects.new("ACV_dusk_sun", sl); sc.collection.objects.link(so); so.rotation_euler = Euler((math.radians(76), 0, math.radians(200)))
    # background forest: low-poly trunks with the tamarind bark photo, simple faceted crowns
    bark = photo_mat("ACV_bark", pbr_paths("ACV_bark_tamarind", VIL), (1.0, 1.0, 2.0), coords="BOX", rough=(0.55, 0.9), bump=(0.8, 0.01), coat=(0.1, 0.2))
    crown = flat("ACV_crown", srgb("#4a4e44"), rough=0.6, coat=(0.08, 0.3))
    rng = random.Random(11)
    for i in range(130):
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(4.0, 20.0)
        x, y = math.cos(a) * d, math.sin(a) * d + 3.0
        if y < 1.5 and abs(x) < 6.0: continue          # keep the camera side open
        h = rng.uniform(7.5, 12.0); r = rng.uniform(0.06, 0.16)
        M = Matrix.Translation((x, y, h / 2 - 0.1)) @ Euler((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(0, 6))).to_matrix().to_4x4()
        t = prism_obj(f"ACV_trunk_{i:02d}", M, h, r, [bark, bark], n=8, jit=0.06, taper=0.55, cap_mi=0); bevel(t, 0.01)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts: v.co = Vector((v.co.x * rng.uniform(1.8, 2.6), v.co.y * rng.uniform(1.8, 2.6), v.co.z * rng.uniform(1.1, 1.6)))
        c = new_obj(f"ACV_crown_{i:02d}", bm, [crown]); c.location = (x, y, h + 0.6)
    shrub = flat("ACV_shrub", srgb("#565b4c"), rough=0.6, coat=(0.08, 0.3))
    for i in range(0):
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(4.5, 14.0)
        x, y = math.cos(a) * d, math.sin(a) * d + 3.0
        if y < 1.0 and abs(x) < 5.0: continue
        for j in range(3):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
            s_ = rng.uniform(0.35, 0.8)
            for v in bm.verts: v.co = Vector((v.co.x * s_ * rng.uniform(0.9, 1.4), v.co.y * s_ * rng.uniform(0.9, 1.4), v.co.z * s_ * rng.uniform(0.6, 0.9)))
            c = new_obj(f"ACV_shrub_{i:02d}_{j}", bm, [shrub]); c.location = (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), s_ * 0.45)
            bevel(c, 0.01)
    for nm, xy, rz, s in (("Forest Rock", (-4.4, 3.2), 30, 0.8), ("Forest Boulder", (-6.5, 8.0), 200, 1.0)):
        try: ms.add_model(nm, xy, rot_z=rz, scale=s)
        except Exception as e: log("model skipped", nm, e)
    try: ms.scatter("Dry Grass", 260, area=(-11, 1.8, 11, 16), seed=3, lod=1)
    except Exception as e: log("grass skipped", e)
    # haze: depth into the dusk
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 8, 3.75)); hz = bpy.context.object; hz.name = "ACV_haze"; hz.scale = (110, 100, 8.5)
    hm = bpy.data.materials.new("ACV_haze"); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.016; pv.inputs["Anisotropy"].default_value = 0.5
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm)
    hz.visible_shadow = False


def lantern(loc, hang=None):
    """hurricane lantern (Dietz-style, ~33 cm): tank, globe, guard, side tubes, cap, bail; one amber flame light"""
    paint = flat("ACV_lantern_paint", srgb("#3c4446"), rough=0.32, metal=0.6, coat=(0.4, 0.1))
    tin = flat("ACV_lantern_tin", srgb("#8a8478"), rough=0.35, metal=0.9, coat=(0.2, 0.15))
    gl = bpy.data.materials.new("ACV_lantern_glass"); gl.use_nodes = True; N = gl.node_tree.nodes; L = gl.node_tree.links
    B = N["Principled BSDF"]; B.inputs["Transmission Weight"].default_value = 1.0; B.inputs["Roughness"].default_value = 0.08
    B.inputs["Base Color"].default_value = (1.0, 0.93, 0.80, 1)
    lp = N.new("ShaderNodeLightPath"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L.new(B.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    fl = bpy.data.materials.new("ACV_flame"); fl.use_nodes = True; N2 = fl.node_tree.nodes
    em = N2.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.62, 0.26, 1); em.inputs["Strength"].default_value = 140
    fl.node_tree.links.new(em.outputs[0], N2["Material Output"].inputs["Surface"])
    x, y, z = loc; parts = []
    def cyl(name, r, h, zc, m_, n=16):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=h)
        o = new_obj(name, bm, [m_], smooth=True); o.location = (x, y, z + zc); bevel(o, 0.003); parts.append(o); return o
    cyl("ACV_lantern_tank", 0.085, 0.07, 0.035, paint)
    cyl("ACV_lantern_burner", 0.04, 0.03, 0.085, tin)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * 0.062, v.co.y * 0.062, v.co.z * 0.075))
    g = new_obj("ACV_lantern_globe", bm, [gl], smooth=True); g.location = (x, y, z + 0.17); parts.append(g)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * 0.008, v.co.y * 0.004, v.co.z * 0.016))
    f = new_obj("ACV_lantern_flame", bm, [fl], smooth=True); f.location = (x, y, z + 0.14); parts.append(f)
    for sgn in (-1, 1):
        t = cyl(f"ACV_lantern_tube_{sgn}", 0.007, 0.21, 0.17, paint, n=8); t.location.x += sgn * 0.078
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        t = cyl(f"ACV_lantern_guard_{i}", 0.0025, 0.15, 0.17, tin, n=6); t.location.x += math.cos(a) * 0.068; t.location.y += math.sin(a) * 0.068
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.075, radius2=0.03, depth=0.06)
    c = new_obj("ACV_lantern_cap", bm, [paint], smooth=True); c.location = (x, y, z + 0.28); bevel(c, 0.003); parts.append(c)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=24, radius=0.07)
    bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.01], context="VERTS")
    b = new_obj("ACV_lantern_bail", bm, [tin]); b.rotation_euler = (math.radians(90), 0, 0); b.location = (x, y, z + 0.3)
    sk = b.modifiers.new("wire", "SKIN"); parts.append(b)
    for v in b.data.skin_vertices[0].data: v.radius = (0.0025, 0.0025)
    li = bpy.data.lights.new("ACV_lantern_light", "POINT"); li.energy = 75; li.shadow_soft_size = 0.02; li.color = (1.0, 0.62, 0.28)
    lo = bpy.data.objects.new("ACV_lantern_light", li); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z + 0.15)
    if hang:
        t = cyl("ACV_lantern_wire", 0.0015, hang, 0.36 + hang / 2, tin, n=6)
    return parts


def rigid_drop(objs, ground, frames=160, friction=0.95):
    """real settling: drop the billets under gravity and keep where they come to rest"""
    sc = bpy.context.scene
    bpy.ops.object.select_all(action="DESELECT")
    if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    sc.rigidbody_world.point_cache.frame_end = frames
    sc.rigidbody_world.substeps_per_frame = 20; sc.rigidbody_world.solver_iterations = 20
    for o in objs + [ground]:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.rigidbody.object_add(); o.select_set(False)
        rb = o.rigid_body; rb.friction = friction; rb.restitution = 0.0; rb.use_margin = True; rb.collision_margin = 0.002
        if o is ground: rb.type = "PASSIVE"; rb.collision_shape = "MESH"
        else: rb.collision_shape = "CONVEX_HULL"; rb.mass = 8.0; rb.linear_damping = 0.35; rb.angular_damping = 0.6
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        mw = o.evaluated_get(dg).matrix_world.copy(); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.rigidbody.object_remove(); o.matrix_world = mw; o.select_set(False)
    ground.select_set(True); bpy.context.view_layer.objects.active = ground; bpy.ops.rigidbody.object_remove(); ground.select_set(False)
    sc.frame_set(1)


# ---------------------------------------------------------------- scene A: sandalwood hideout
def build_sandal():
    set_common()
    sp = pbr_paths("ACV_sandal_side")
    side = photo_mat("ACV_sandal_side", sp, (0.35, 0.35, 1), rough=(0.36, 0.62), bump=(0.4, 0.004), coat=(0.18, 0.14)) if sp else \
        wood_proc("ACV_sandal_side", srgb("#d9b77a"), srgb("#b98a4c"), rough=0.42, coat=(0.25, 0.1))
    desat(side, 0.62, 1.12)
    ep = pbr_paths("ACV_sandal_end")
    end = photo_mat("ACV_sandal_end", ep, (1.0, 1.0, 1), rough=(0.4, 0.7), bump=(0.4, 0.003), coat=(0.15, 0.15)) if ep else \
        wood_proc("ACV_sandal_end", srgb("#c99a58"), srgb("#a8743a"), rings=True, rough=0.5, coat=(0.15, 0.15))
    thp = pbr_paths("ACV_thatch")
    thatch = photo_mat("ACV_thatch", thp, (1.2, 1.2, 1), rough=(0.55, 0.9), bump=(0.9, 0.02), coat=(0.08, 0.3)) if thp else \
        wood_proc("ACV_thatch", srgb("#a59a80"), srgb("#7d7258"), rough=0.75, coat=(0.05, 0.3))
    jp = pbr_paths("ACV_jute")
    jute = photo_mat("ACV_jute", jp, (0.5, 0.5, 1), rough=(0.7, 0.95), bump=(0.7, 0.004), coat=(0.0, 0.3)) if jp else \
        flat("ACV_jute", srgb("#9a8a6a"), rough=0.9, coat=(0.0, 0.3))
    pole = photo_mat("ACV_pole", pbr_paths("ACV_bark_tamarind", VIL), (1.0, 1.0, 2.0), coords="BOX", rough=(0.5, 0.85), bump=(0.7, 0.008), coat=(0.12, 0.2))
    rng = random.Random(5)
    # lean-to: 4 poles, beams, sloped thatch roof (front 2.35 m, back 1.75 m), 3.6 x 2.6 m
    W, D, HF, HB = 3.6, 2.6, 2.35, 1.75
    corners = [(-W / 2, -D / 2, HF), (W / 2, -D / 2, HF), (-W / 2, D / 2, HB), (W / 2, D / 2, HB)]
    for i, (x, y, h) in enumerate(corners):
        M = Matrix.Translation((x, y, h / 2)) @ Euler((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), rng.uniform(0, 3))).to_matrix().to_4x4()
        bevel(prism_obj(f"ACV_pole_{i}", M, h + 0.1, 0.055, [pole, pole], n=8, jit=0.08, cap_mi=0, rng=rng), 0.008)
    for i, (y, h) in enumerate(((-D / 2, HF), (D / 2, HB))):
        M = Matrix.Translation((0, y, h + 0.02)) @ Euler((0, math.radians(90), 0)).to_matrix().to_4x4()
        bevel(prism_obj(f"ACV_beam_{i}", M, W + 0.5, 0.05, [pole, pole], n=8, jit=0.06, cap_mi=0, rng=rng), 0.008)
    slope = math.atan2(HF - HB, D)
    # thatch: overlapping rows from the back (low) to the front (high), each with a jagged lower edge (palm-leaf ends)
    rows = 7; depth = 0.72; span = D + 1.0; Wt = W + 0.9
    for k in range(rows):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        nx = 36; teeth = []
        top = [bm.verts.new((-Wt / 2 + Wt * i / nx, 0.0, 0.0)) for i in range(nx + 1)]
        bot = [bm.verts.new((-Wt / 2 + Wt * i / nx + rng.uniform(-0.02, 0.02), depth + (0.09 if i % 2 else 0.0) + rng.uniform(0, 0.05),
                             -0.02 + rng.uniform(-0.015, 0.015))) for i in range(nx + 1)]
        for i in range(nx):
            f = bm.faces.new((top[i], bot[i], bot[i + 1], top[i + 1]))
            for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.07)
        o = new_obj(f"ACV_thatch_{k}", bm, [thatch], smooth=True)
        # shingle order: row 0 at the high front, its jagged end pointing down-slope (to the back, +Y); front rows lie on top
        y0, y1 = -D / 2 - 0.35, D / 2 + 0.5 - depth
        yb = y0 + (y1 - y0) * k / (rows - 1)
        zb = HF + 0.07 - (yb + D / 2) * math.tan(slope) + 0.03 * (rows - 1 - k)
        o.location = (rng.uniform(-0.03, 0.03), yb, zb); o.rotation_euler = (-slope - math.radians(4), 0, rng.uniform(-0.01, 0.01))
        bevel(o, 0.006)
    # ragged frond fringe hanging off the front eave and both sides (ChatGPT FB1 sheet: the roof reads by its fringe)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    y0f = -D / 2 - 0.35; zf = HF + 0.07 + 0.03 * (rows - 1) + 0.02
    def strip(P, down, side, w, l):
        a_ = bm.verts.new(P - side * w / 2); b_ = bm.verts.new(P + side * w / 2)
        tip_ = bm.verts.new(P + down * l + side * rng.uniform(-0.03, 0.03))
        f = bm.faces.new((a_, b_, tip_))
        for lp, uv_ in zip(f.loops, ((0, 0), (w, 0), (w / 2, l))): lp[uvl].uv = (uv_[0] + rng.uniform(0, 1), uv_[1] + rng.uniform(0, 1))
    for i in range(300):                                           # front eave
        x = -Wt / 2 + Wt * (i + rng.uniform(0, 1)) / 300
        d_ = Vector((0, -math.sin(math.radians(rng.uniform(15, 35))), -math.cos(math.radians(rng.uniform(15, 35)))))
        strip(Vector((x, y0f + rng.uniform(-0.03, 0.06), zf + rng.uniform(-0.04, 0.01))), d_, Vector((1, 0, 0)), rng.uniform(0.04, 0.1), rng.uniform(0.08, 0.26) * (1.4 if rng.random() < 0.12 else 1.0))
    for sgn in (-1, 1):                                            # the two sloping sides
        for i in range(180):
            t_ = (i + rng.uniform(0, 1)) / 180
            y = y0f + t_ * (D + 0.85 + 0.35); z = zf - (y - y0f) * math.tan(slope) - 0.02
            d_ = Vector((sgn * math.sin(math.radians(rng.uniform(15, 35))), 0, -math.cos(math.radians(rng.uniform(15, 35)))))
            strip(Vector((sgn * Wt / 2 + rng.uniform(-0.04, 0.02) * sgn, y, z + rng.uniform(-0.03, 0.01))), d_, Vector((0, 1, 0)), rng.uniform(0.04, 0.1), rng.uniform(0.07, 0.22))
    fr = new_obj("ACV_thatch_fringe", bm, [thatch]); sd = fr.modifiers.new("thin", "SOLIDIFY"); sd.thickness = 0.006
    # pyramid stacks of parallel billets (as in forest depots), then a few loose ones; all settled by real physics
    billets = []
    def billet_obj(name, M, L0, r):
        o = prism_obj(name, Matrix.Identity(4), L0, r, [side, end], n=rng.choice((6, 7, 8)), jit=0.13,
                      s1=rng.uniform(-0.45, 0.45), s2=rng.uniform(-0.55, 0.55), rng=rng)
        o.matrix_world = M; billets.append(o); return o
    def pyramid(cx, cy, rows, L0, along_x=True, tag="A"):
        z = 0.0; k = 0
        for li, cnt in enumerate(rows):
            r_avg = 0.085; z += r_avg * (1.0 if li == 0 else 1.75)
            for j in range(cnt):
                r = rng.uniform(0.075, 0.092); off = (j - (cnt - 1) / 2) * 0.19 + (0.095 if li % 2 else 0) * 0
                p = (cx + (rng.uniform(-0.05, 0.05) if along_x else off), cy + (off if along_x else rng.uniform(-0.05, 0.05)), z + 0.005)
                lay = Euler((0, math.radians(90), 0) if along_x else (math.radians(90), 0, 0)).to_matrix().to_4x4()   # length along X or Y
                roll = Euler((0, 0, rng.uniform(0, 6.28))).to_matrix().to_4x4()                                         # turn about its own length
                M = Matrix.Translation(p) @ Euler((0, 0, rng.uniform(-0.04, 0.04))).to_matrix().to_4x4() @ lay @ roll
                billet_obj(f"ACV_billet_{tag}{k:02d}", M, L0 * rng.uniform(0.85, 1.08), r); k += 1
    pyramid(-0.6, 0.6, (8, 7, 6, 5, 4, 3, 2), 1.1, True, "A")
    pyramid(1.15, 0.45, (6, 5, 4, 3, 2), 0.95, False, "B")
    pyramid(0.35, 1.0, (5, 4, 3), 1.0, True, "C")
    for i in range(9):
        r = rng.uniform(0.06, 0.09); L0 = rng.uniform(0.55, 1.0)
        M = Matrix.Translation((rng.uniform(-0.2, 1.7), rng.uniform(-1.7, -0.95), 0.25 + i * 0.24)) @ \
            Euler((math.radians(90) + rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(0, 6.28))).to_matrix().to_4x4()
        billet_obj(f"ACV_billet_L{i:02d}", M, L0, r)
    rigid_drop([b_ for b_ in billets if "_L" in b_.name], bpy.data.objects["ACV_ground"])
    for o in billets: bevel(o, 0.004, 1, 30)
    # gunny sacks of chips: rounded, flat-bottomed, the top gathered and tied
    for i, (x, y, s) in enumerate(((-1.55, -0.45, 1.0), (-1.15, -0.95, 0.92), (-1.75, -1.0, 0.96))):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=1.0, radius2=1.0, depth=2.0)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            t = (v.co.z + 1) / 2                                   # 0 bottom .. 1 top
            bul = 1.0 + 0.16 * math.sin(math.pi * min(t, 0.85) / 0.85) - (0.62 * ((t - 0.8) / 0.2) if t > 0.8 else 0)
            n_ = 1.0 + rng.uniform(-0.05, 0.05)
            v.co.x *= bul * n_; v.co.y *= bul * n_
            if t > 0.97: v.co.z += 0.25                            # tied tuft
        for f in bm.faces:
            for lp in f.loops: lp[uvl].uv = (math.atan2(lp.vert.co.y, lp.vert.co.x) * 0.45, lp.vert.co.z * 0.45)
        o = new_obj(f"ACV_sack_{i}", bm, [jute], smooth=True)
        o.scale = (0.27 * s, 0.24 * s, 0.37 * s); o.location = (x, y, 0.37 * s); o.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(0, 6))
    lantern((0.35, -1.30, HF - 0.62), hang=0.25)
    try: ms.add_model("Forest Rock", (-3.0, -2.1), rot_z=110, scale=0.75)      # foreground rock, left (ChatGPT S06 look frame)
    except Exception as e: log("model skipped", e)
    # low and close like the look frame: the shelter fills the picture, forest all round
    cam = ms.camera((-1.2, -6.4, 1.7), (0.15, 0.3, 1.05), lens=28, fstop=5.6)
    return cam


# ---------------------------------------------------------------- scene B: the tusks
def tusk(bm, uvl, uvt, M, L, R0, bend, roll=0.0, n=12, seg=28):
    """an Asian elephant tusk lying on its side: arc in the ground plane, thick for its first third, tapering to a
    blunt tip; hollow root (inner ring pushed in). UVMap: u around, v along (metres); UV 'T': u = 0 root .. 1 tip"""
    rings = []
    Rc = L / bend
    for s in range(seg + 1):
        t = s / seg; th = t * bend
        P = Vector((Rc * math.sin(th), Rc * (1 - math.cos(th)), 0))
        T = Vector((math.cos(th), math.sin(th), 0)); Nh = Vector((-T.y, T.x, 0)); Z = Vector((0, 0, 1))
        r = R0 * max(0.1, (1 - t ** 2.0)) ** 0.6 * (1.0 + 0.03 * math.sin(t * 9))      # stays thick, tapers in the last third to a worn tip
        lift = 0.0                      # lying on its side, the whole curve rests on the cloth
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n + roll
            rj = r * (1 + (0.09 if s == 0 else 0.045 if s == 1 else 0.0) * math.sin(i * 2.7 + L * 13) * math.cos(i * 1.3 + L * 7))   # broken, uneven root lip
            q = P + Nh * (math.cos(a) * rj) + Z * (math.sin(a) * rj * 0.92 + r * 0.92 + lift)
            ring.append(bm.verts.new(M @ q))
        rings.append((ring, r, t))
    for s in range(seg):
        (r0, ra, t0), (r1, rb, t1) = rings[s], rings[s + 1]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            for lp, (uu, vv, tt) in zip(f.loops, ((i / n, t0 * L, t0), ((i + 1) / n, t0 * L, t0), ((i + 1) / n, t1 * L, t1), (i / n, t1 * L, t1))):
                lp[uvl].uv = (uu * 2 * math.pi * R0, vv); lp[uvt].uv = (tt, 0)
    th_ = bend; Tl = Vector((math.cos(th_), math.sin(th_), 0))
    tip = bm.verts.new(sum((v.co for v in rings[-1][0]), Vector()) / n + (M.to_3x3() @ (Tl * rings[-1][1] * 0.8)))
    for i in range(n):
        f = bm.faces.new((rings[-1][0][i], rings[-1][0][(i + 1) % n], tip))
        for lp in f.loops: lp[uvl].uv = (i / n, L); lp[uvt].uv = (1.0, 0)
    root, r0_, _ = rings[0]; c = sum((v.co for v in root), Vector()) / n
    inner = [bm.verts.new(c + (v.co - c) * (0.3 + 0.06 * math.sin(7 * k_)) + (M.to_3x3() @ Vector((0.025, 0, 0)))) for k_, v in enumerate(root)]   # broken root, small hollow
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((root[j], root[i], inner[i], inner[j])); f.material_index = 1
        for lp in f.loops: lp[uvl].uv = (i / n, 0); lp[uvt].uv = (0.0, 0)
    f = bm.faces.new(list(reversed(inner))); f.material_index = 1
    for lp in f.loops: lp[uvt].uv = (0.0, 0)


def build_tusks():
    set_common()
    ip = pbr_paths("ACV_ivory")
    if ip:
        ivory = photo_mat("ACV_ivory", ip, (0.45, 0.45, 1), rough=(0.3, 0.5), bump=(0.3, 0.002), coat=(0.28, 0.1))
    else:
        ivory = wood_proc("ACV_ivory", srgb("#efe4cc"), srgb("#d8c7a4"), rough=0.3, coat=(0.4, 0.07))
    # root end weathered grey-brown (the part that sat in the skull), blended along UV 'T'
    N = ivory.node_tree.nodes; L = ivory.node_tree.links; B = N["Principled BSDF"]
    src = B.inputs["Base Color"].links[0].from_socket
    ut = N.new("ShaderNodeUVMap"); ut.uv_map = "T"; sx = N.new("ShaderNodeSeparateXYZ"); L.new(ut.outputs["UV"], sx.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 4.0
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.16; ad.inputs[2].default_value = -0.08
    L.new(nz.outputs["Fac"], ad.inputs[0]); ad2 = N.new("ShaderNodeMath"); ad2.operation = "ADD"; L.new(sx.outputs[0], ad2.inputs[0]); L.new(ad.outputs[0], ad2.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.08; mr.inputs[2].default_value = 0.30; L.new(ad2.outputs[0], mr.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[7].default_value = (*srgb("#8c7559"), 1); L.new(src, mx.inputs[6])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(mr.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], B.inputs["Base Color"])
    desat(ivory, 0.5, 1.1)          # real ivory is a pale cream (#EDE3CF); the generated tile is too yellow, and the subject must be the brightest thing
    B.inputs["Subsurface Weight"].default_value = 0.08; B.inputs["Subsurface Radius"].default_value = (0.02, 0.015, 0.01)
    hollow = flat("ACV_tusk_hollow", srgb("#7a6449"), rough=0.9, coat=(0.0, 0.3))
    jp = pbr_paths("ACV_jute")
    jute = photo_mat("ACV_jute", jp, (0.5, 0.5, 1), rough=(0.7, 0.95), bump=(0.7, 0.004), coat=(0.0, 0.3), gain=0.72) if jp else \
        flat("ACV_jute", srgb("#9a8a6a"), rough=0.9, coat=(0.0, 0.3))
    rng = random.Random(9)
    # gunny cloth spread on the litter, wrinkled
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=70, y_segments=46, size=1.0)
    for v in bm.verts:
        v.co.x *= 1.35; v.co.y *= 0.92
        v.co.z = 0.03 + 0.014 * math.sin(v.co.x * 6.1 + math.sin(v.co.y * 3)) * math.cos(v.co.y * 4.3) + 0.01 * math.sin(v.co.x * 17 + v.co.y * 9) + rng.uniform(-0.002, 0.002)
        e_ = max(abs(v.co.x) / 1.35, abs(v.co.y) / 0.92)
        if e_ > 0.9: v.co.z = 0.008 + (v.co.z - 0.008) * (1 - e_) / 0.1        # edges settle onto the litter
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)
    cl = new_obj("ACV_gunny_cloth", bm, [jute], smooth=True); cl.rotation_euler = (0, 0, math.radians(-4))
    # 7 tusks in a row, roots towards the camera, sizes 1.0-1.35 m, curving the same way, laid by hand
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); uvt = bm.loops.layers.uv.new("T")
    # laid side by side on the cloth like a seized-ivory display (ChatGPT FB1 sheet + the seized-ivory photos): roots
    # toward the camera, tips away, every curve flat on the cloth and bowing the same way, shortest on the left
    Ls = sorted(rng.uniform(0.95, 1.36) for _ in range(7))
    flip = Matrix.Scale(-1, 4, Vector((0, 1, 0)))            # bow to the right as seen from the camera
    for k in range(7):
        L0 = Ls[k]; R0 = 0.07 + (L0 - 1.0) * 0.075 + rng.uniform(-0.003, 0.003)
        x0 = -0.92 + k * 0.28 + rng.uniform(-0.02, 0.02)
        M = Matrix.Translation((x0, -0.70 + rng.uniform(-0.04, 0.04), 0.032)) @ Euler((0, 0, math.radians(90 + rng.uniform(-4, 4)))).to_matrix().to_4x4()
        tusk(bm, uvl, uvt, M @ flip, L0, R0, bend=math.radians(rng.uniform(34, 44)), roll=rng.uniform(0, 0.5), n=16, seg=32)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])        # mirrored pairs flip the winding
    tk = new_obj("ACV_tusks", bm, [ivory, hollow], smooth=True)
    tk.data.shade_auto_smooth(angle=math.radians(50)) if hasattr(tk.data, "shade_auto_smooth") else None
    # soft dusk skylight from the front-left so the ivory reads as the brightest thing (the sun is behind the trees)
    fl = bpy.data.lights.new("ACV_tusk_fill", "AREA"); fl.shape = "DISK"; fl.size = 3.0; fl.energy = 260; fl.color = (1.0, 0.96, 0.9)
    fo = bpy.data.objects.new("ACV_tusk_fill", fl); bpy.context.scene.collection.objects.link(fo); fo.location = (-2.6, -3.2, 2.6)
    fo.rotation_euler = (Vector((0.1, -0.2, 0.1)) - fo.location).to_track_quat("-Z", "Y").to_euler()
    lantern((1.32, 0.28, 0.0))
    cam = ms.camera((0.15, -2.3, 1.1), (0.15, 0.25, 0.1), lens=30, fstop=2.8)
    return cam


# ---------------------------------------------------------------- run
if __name__ == "__main__":      # importable: build_fb1_checkpost.py etc. reuse the helpers
    cam = build_sandal() if SCENE == "sandal" else build_tusks()
    if os.environ.get("FB1_LOOK", "twotone") == "twotone":
        # 2026-12-20 19:00: only the colours change, to the ambulance road's (Frame Rules); glow and gloss only on the subject
        import acv_recolour as RC
        SUBJ = {"sandal": ["ACV_sandal"], "tusks": ["ACV_ivory"]}[SCENE]
        log("recolour", RC.recolour(subjects=SUBJ, warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"],
                                    gloss=float(os.environ.get("FB1_GLOSS", "0.12"))))      # subtle sheen (user, 2026-12-21)
    if SCENE == "tusks":
        # real camera move (user, 2026-12-21): a low slow slide along the row of tusks from the shortest to the lantern,
        # rising a touch; focus fixed on the middle tusk so the ends of the row fall gently soft. 384 frames = 16 s.
        FR = int(os.environ.get("FB1_FRAMES", "384")); sc_ = bpy.context.scene
        tgt = bpy.data.objects.new("ACV_cam_target", None); sc_.collection.objects.link(tgt)
        for f_, lo, lk in ((1, (-0.75, -2.15, 0.85), (-0.25, 0.2, 0.12)), (FR, (0.75, -2.0, 1.05), (0.55, 0.3, 0.12))):
            cam.location = lo; cam.keyframe_insert("location", frame=f_); tgt.location = lk; tgt.keyframe_insert("location", frame=f_)
        tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
        fo = bpy.data.objects.new("ACV_cam_focus", None); sc_.collection.objects.link(fo); fo.location = (0.2, -0.15, 0.15)
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 2.8
        sc_.frame_start, sc_.frame_end = 1, FR; sc_.render.fps = 24; sc_.frame_set(1)
    RES = tuple(int(v) for v in os.environ.get("FB1_RES", "1920x1080").split("x"))   # finals at 3840x2160: room for a slow push in post
    ms.setup_cycles(SAMPLES, RES, look="Medium High Contrast")
    sc = bpy.context.scene
    sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.exposure = 0.0
    if OUT:
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT)); log("SAVED", OUT)
    if RENDER:
        if os.environ.get("VEER_GPU", "1") != "1": sc.cycles.device = "CPU"
        sc.render.filepath = RENDER; sc.render.image_settings.file_format = "PNG"
        import time; t0 = time.time(); bpy.ops.render.render(write_still=True); log("RENDERED", RENDER, "%.1f s" % (time.time() - t0))
