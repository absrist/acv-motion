"""Nokia reel: three portrait diorama shots in the ACV Blender day look (white clay, one terracotta accent,
round green trees, soft warm sun, miniature focus). Built from nothing; no AI.

    blender -b --python nokia_scenes.py            -> nokia_scenes_v1.blend (scenes NK_factory, NK_mill, NK_tower)
Each scene: 1080x1920, 24 fps, Cycles GPU. Frames: factory 87, mill 159, tower 159 (reel scene lengths 3.6 / 6.6 / 6.6 s).
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "acv_daylook.py"), encoding="utf-8").read())

P = PALETTE
OUT = os.path.join(HERE, "nokia_scenes_v1.blend")


# ---------- helpers ----------
def link(sc, ob):
    sc.collection.objects.link(ob)
    return ob


def mesh_obj(sc, name, verts, faces, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(sc, ob)


def box(sc, name, c, s, mat, bevel=0.0):
    x, y, z = c; a, b, h = s[0] / 2, s[1] / 2, s[2] / 2
    v = [(x - a, y - b, z - h), (x + a, y - b, z - h), (x + a, y + b, z - h), (x - a, y + b, z - h),
         (x - a, y - b, z + h), (x + a, y - b, z + h), (x + a, y + b, z + h), (x - a, y + b, z + h)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_obj(sc, name, v, f, mat)
    if bevel:
        m = ob.modifiers.new("bevel", "BEVEL"); m.width = bevel; m.segments = 2; m.use_clamp_overlap = True
    return ob


def house(sc, name, c, w, d, h, rot, wall_mat, roof_mat, roof_h=None):
    """Box + gable roof, softly bevelled."""
    roof_h = roof_h or w * 0.45
    a, b = w / 2, d / 2
    v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
    f = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    ob = mesh_obj(sc, name, v, f, wall_mat)
    o = 0.35
    rv = [(-a - o, -b - o, h), (a + o, -b - o, h), (a + o, b + o, h), (-a - o, b + o, h), (0, -b - o, h + roof_h), (0, b + o, h + roof_h)]
    rf = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2), (0, 3, 2, 1)]
    r = mesh_obj(sc, name + "_roof", rv, rf, roof_mat)
    for x in (ob, r):
        x.location = c; x.rotation_euler = (0, 0, rot)
        m = x.modifiers.new("bevel", "BEVEL"); m.width = 0.12; m.segments = 2; m.use_clamp_overlap = True
    return ob


def cyl(sc, name, p0, p1, r, mat, verts=8):
    p0, p1 = Vector(p0), Vector(p1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=(p1 - p0).length, location=(p0 + p1) / 2)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p1 - p0)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    sc.collection.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    return ob


TREE_MESH = {}


def tree_meshes(mat_leaf, mat_trunk):
    if TREE_MESH:
        return TREE_MESH
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    s = bpy.context.active_object; s.data.name = "NK_round"; s.data.materials.append(mat_leaf)
    bpy.ops.object.shade_smooth()
    TREE_MESH["round"] = s.data; bpy.data.objects.remove(s)
    # pine: three stacked cones + trunk in one mesh
    bm = bmesh.new()
    for i, (z, r, h) in enumerate([(1.0, 1.0, 1.6), (1.9, 0.8, 1.4), (2.7, 0.55, 1.2)]):
        geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=0.0, depth=h)
        bmesh.ops.translate(bm, verts=geom["verts"], vec=(0, 0, z + h / 2))
    me = bpy.data.meshes.new("NK_pine"); bm.to_mesh(me); bm.free()
    me.materials.append(mat_leaf)
    TREE_MESH["pine"] = me
    bm = bmesh.new()
    geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.18, radius2=0.18, depth=1.2)
    bmesh.ops.translate(bm, verts=geom["verts"], vec=(0, 0, 0.6))
    me = bpy.data.meshes.new("NK_trunk"); bm.to_mesh(me); bm.free(); me.materials.append(mat_trunk)
    TREE_MESH["trunk"] = me
    return TREE_MESH


def tree(sc, kind, p, scale):
    t = TREE_MESH
    if kind == "pine":
        ob = bpy.data.objects.new("pine", t["pine"]); ob.location = p; ob.scale = (scale,) * 3
        link(sc, ob)
    else:
        tr = bpy.data.objects.new("trunk", t["trunk"]); tr.location = p; tr.scale = (scale,) * 3; link(sc, tr)
        ob = bpy.data.objects.new("round", t["round"]); ob.location = (p[0], p[1], p[2] + 1.6 * scale)
        ob.scale = (1.05 * scale, 1.05 * scale, 0.95 * scale); link(sc, ob)


def ground(sc, name, size, mat, hills=0.0, hill_scale=60.0, res=200, z=0.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=size, location=(0, 0, z))
    g = bpy.context.active_object; g.name = name
    for c in list(g.users_collection): c.objects.unlink(g)
    sc.collection.objects.link(g)
    g.data.materials.append(mat)
    if hills:
        tex = bpy.data.textures.new(name + "_tex", "CLOUDS"); tex.noise_scale = hill_scale; tex.noise_depth = 2
        d = g.modifiers.new("hills", "DISPLACE"); d.texture = tex; d.strength = hills; d.mid_level = 0.35
        d.texture_coords = "GLOBAL"
    return g


BVH = {}


def height_at(g, x, y):
    """Ground height under (x, y), from the displaced mesh (built once per ground, after its edits)."""
    if g.name not in BVH:
        from mathutils.bvhtree import BVHTree
        sc = g.users_scene[0]
        dg = sc.view_layers[0].depsgraph
        dg.update()
        BVH[g.name] = BVHTree.FromObject(g.evaluated_get(dg), dg)
    loc, n, i, d = BVH[g.name].ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))
    return loc.z if loc is not None else 0.0


def water_material(name, rapids=False):
    m, nt, bsdf = new_material(name)
    L = nt.links
    bsdf.inputs["Roughness"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    # flow along +x
    fcu = mp.inputs["Location"].driver_add("default_value", 0)
    fcu.driver.expression = "-frame*0.12" if rapids else "-frame*0.02"
    wave = nt.nodes.new("ShaderNodeTexNoise"); wave.noise_dimensions = "4D"
    wave.inputs["Scale"].default_value = 0.5 if rapids else 0.12; wave.inputs["Detail"].default_value = 6
    wd = wave.inputs["W"].driver_add("default_value"); wd.driver.expression = "frame*0.02"
    L.new(mp.outputs["Vector"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35 if rapids else 0.15
    L.new(wave.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.6 if rapids else 0.7
    ramp.color_ramp.elements[0].color = hexrgb(P["water"])
    ramp.color_ramp.elements[1].position = 0.7 if rapids else 0.8
    ramp.color_ramp.elements[1].color = hexrgb("#EEF1EE")
    L.new(wave.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def emission_material(name, color, strength):
    m, nt, bsdf = new_material(name)
    bsdf.inputs["Base Color"].default_value = hexrgb(color)
    bsdf.inputs["Emission Color"].default_value = hexrgb(color)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def camera(sc, name, keys, lens=50, fstop=None, focus=None, shift_y=-0.1, sensor=36):
    """keys: [(frame, loc, target)]; eased bezier between them."""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = sensor; cd.shift_y = shift_y
    cd.clip_end = 5000
    cam = bpy.data.objects.new(name, cd); link(sc, cam); sc.camera = cam
    tgt = bpy.data.objects.new(name + "_target", None); link(sc, tgt)
    tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    for f, loc, t in keys:
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        tgt.location = t; tgt.keyframe_insert("location", frame=f)
    if fstop:
        cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = fstop
    return cam


def base_scene(name, frames, sun_elev, sun_az, samples=64, world_strength=0.9):
    sc = bpy.data.scenes.new(name)
    setup_light_and_render(sc, sun_elev=sun_elev, sun_azimuth=sun_az, samples=samples)
    sc.world = sc.world.copy(); sc.world.name = name + "_world"
    # setup_light_and_render reuses one sun object; give each scene its own
    sun = bpy.data.objects["ACV_sun"]
    s2 = sun.copy(); s2.data = sun.data.copy(); s2.name = name + "_sun"
    for c in list(sun.users_collection): c.objects.unlink(sun)
    link(sc, s2)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = world_strength
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    try:
        sc.cycles.denoiser = "OPTIX"
    except Exception:
        pass
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    return sc, s2


def haze(sc, name, size, depth, density, z0=0.0):
    m, nt, bsdf = new_material(name + "_haze_mat")
    out = nt.nodes["Material Output"]; nt.nodes.remove(bsdf)
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = hexrgb("#EADFCC"); vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    h = box(sc, name + "_haze", (0, 0, z0 + depth / 2), (size, size, depth), m)
    h.visible_shadow = False
    return h


MATS = {}


def mats():
    if MATS:
        return MATS
    MATS.update(
        wall=building_material("NK_wall", P["wall"], P["roof"], P["window"], P["window_glass"], floor_h=3.0, bay=2.6),
        wall_plain=flat_material("NK_wall_plain", P["wall"], 0.85, noise_amount=0.05, noise_scale=0.3),
        roof=flat_material("NK_roof", "#DCD2C1", 0.85, noise_amount=0.06, noise_scale=0.4),
        accent=building_material("NK_accent", P["accent"], P["accent"], "#9C6650", "#8C6A5E", floor_h=3.0, bay=2.4),
        accent_flat=flat_material("NK_accent_flat", P["accent"], 0.75, noise_amount=0.05, noise_scale=0.5),
        ground=flat_material("NK_ground", P["ground"], 0.95, noise_amount=0.10, noise_scale=0.02),
        green=flat_material("NK_green", P["green"], 0.95, noise_amount=0.15, noise_scale=0.05),
        tree=flat_material("NK_tree", P["tree"], 0.9, noise_amount=0.12, noise_scale=0.6),
        trunk=flat_material("NK_trunk", "#8E7A64", 0.9),
        road=flat_material("NK_road", P["road_main"], 0.9, noise_amount=0.04, noise_scale=0.05),
        floor=flat_material("NK_floor", "#CFC6B6", 0.9, noise_amount=0.05, noise_scale=0.2),
        bench=flat_material("NK_bench", "#F3EEE5", 0.6),
        metal=flat_material("NK_metal", "#B9B2A6", 0.5),
        rock=flat_material("NK_rock", "#BDB2A0", 0.95, noise_amount=0.2, noise_scale=0.8),
    )
    tree_meshes(MATS["tree"], MATS["trunk"])
    return MATS


# ---------- shot 1: the factory hall, lights going off row by row ----------
def build_factory():
    M = mats()
    sc, sun = base_scene("NK_factory", 87, sun_elev=9, sun_az=-150, world_strength=0.22)
    sun.data.energy = 0.7
    ground(sc, "NK_f_ground", 600, M["ground"], res=2)
    L, Wd, Hh, t = 40.0, 26.0, 6.5, 0.5
    box(sc, "NK_f_floor", (0, 0, 0.1), (L, Wd, 0.2), M["floor"])
    # cut-away diorama: no roof, two full walls at the back, low walls at the front
    box(sc, "NK_f_wall_back", (0, Wd / 2, Hh / 2), (L + t, t, Hh), M["wall"], 0.06)
    box(sc, "NK_f_wall_l", (-L / 2, 0, Hh / 2), (t, Wd, Hh), M["wall"], 0.06)
    box(sc, "NK_f_wall_r", (L / 2, 0, 0.6), (t, Wd, 1.2), M["wall_plain"], 0.06)
    box(sc, "NK_f_wall_front", (0, -Wd / 2, 0.6), (L + t, t, 1.2), M["wall_plain"], 0.06)
    for i in range(6):   # roof trusses, the terracotta accent
        x = -L / 2 + 3 + i * (L - 6) / 5
        box(sc, f"NK_f_truss{i}", (x, 0, Hh + 0.2), (0.4, Wd, 0.4), M["accent_flat"], 0.04)
    rows = 6
    for r in range(rows):
        y = Wd / 2 - 3.5 - r * (Wd - 7) / (rows - 1)
        box(sc, f"NK_f_bench{r}", (0, y, 0.95), (L - 8, 1.5, 0.12), M["bench"], 0.03)
        for k in range(9):
            x = -L / 2 + 5 + k * (L - 10) / 8
            box(sc, f"NK_f_leg{r}_{k}", (x, y, 0.5), (0.12, 1.3, 0.9), M["metal"])
            box(sc, f"NK_f_tray{r}_{k}", (x + 1.4, y, 1.06), (1.5, 0.85, 0.1), M["wall_plain"])
            box(sc, f"NK_f_stool{r}_{k}", (x + 1.4, y - 1.35, 0.35), (0.5, 0.5, 0.7), M["bench"], 0.08)
        lm = emission_material(f"NK_f_lamp{r}", "#FFE2B8", 4.0)
        box(sc, f"NK_f_lamp{r}", (0, y, 4.4), (L - 10, 0.3, 0.1), lm)
        off = 10 + r * 11
        for k in range(3):
            ld = bpy.data.lights.new(f"NK_f_pl{r}_{k}", "AREA"); ld.shape = "RECTANGLE"; ld.size = 10; ld.size_y = 0.6
            ld.energy = 500; ld.color = (1, 0.86, 0.68)
            lo = bpy.data.objects.new(ld.name, ld); lo.location = (-L / 2 + 9 + k * (L - 18) / 2, y, 4.3); link(sc, lo)
            for f, e in ((off, 500.0), (off + 3, 0.0)):
                ld.energy = e; ld.keyframe_insert("energy", frame=f)
        sock = lm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for f, e in ((off, 4.0), (off + 3, 0.0)):
            sock.default_value = e; sock.keyframe_insert("default_value", frame=f)
    random.seed(3)
    for i in range(40):
        a = random.uniform(0, 2 * math.pi); d = random.uniform(34, 80)
        tree(sc, "round", (math.cos(a) * d * 1.2, math.sin(a) * d, 0), random.uniform(1.4, 2.2))
    camera(sc, "NK_f_cam", [(1, (30, -44, 44), (0, 1, 0)), (87, (27, -40, 40), (0, 1, 0))],
           lens=32, fstop=0.02, shift_y=-0.06)
    return sc


# ---------- shot 2: a paper mill by the rapids, Finland 1865 ----------
def build_mill():
    M = mats()
    sc, sun = base_scene("NK_mill", 159, sun_elev=24, sun_az=-40)
    g = ground(sc, "NK_m_ground", 900, M["ground"], hills=10, hill_scale=55, res=220)
    # river channel along x, cut by a lower water plane; banks of rock
    wm = water_material("NK_m_water", rapids=True)
    w = mesh_obj(sc, "NK_m_river", [(-450, -60, 1.2), (450, -60, 1.2), (450, 60, 1.2), (-450, 60, 1.2)], [(0, 1, 2, 3)], wm)
    # flatten the ground along the river with a second displace weight: simplest is a ground cut, so lower the terrain there
    vg = g.vertex_groups.new(name="river")
    # sink the river bed: shrink terrain to below the water inside the channel via a hook-free edit
    me = g.data
    for v in me.vertices:
        if abs(v.co.y) < 25:
            v.co.z -= 18 * max(0, 1 - (abs(v.co.y) / 25) ** 2)
    me.update()
    random.seed(7)
    for i in range(40):  # rocks in the rapids
        x = random.uniform(-60, 60); y = random.uniform(-12, 12)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.6, 1.6), location=(x, y, 1.0))
        r = bpy.context.active_object; r.scale.z = 0.55; r.data.materials.append(M["rock"])
        for c in list(r.users_collection): c.objects.unlink(r)
        sc.collection.objects.link(r)
    # the mill: the terracotta accent building, timber hall with a gable roof, on the north bank
    by = 22
    house(sc, "NK_m_mill", (4, by + 4, height_at(g, 4, by + 4) - 0.3), 14, 26, 9, math.radians(90), M["accent"], M["roof"], roof_h=6)
    house(sc, "NK_m_store", (-20, by + 10, height_at(g, -20, by + 10) - 0.3), 9, 14, 6, math.radians(90), M["wall"], M["roof"], roof_h=4)
    house(sc, "NK_m_house", (24, by + 16, height_at(g, 24, by + 16) - 0.3), 7, 9, 5, math.radians(10), M["wall"], M["roof"], roof_h=3.5)
    # brick chimney
    cz = height_at(g, -11, by + 2)
    cyl(sc, "NK_m_chimney", (-11, by + 2, cz - 1), (-11, by + 2, cz + 26), 1.3, M["accent_flat"], verts=12)
    # water wheel on the river side of the mill, turning with the current
    wheel = bpy.data.objects.new("NK_m_wheel", None); wheel.location = (4, 17.5, 3.6); link(sc, wheel)
    rim = cyl(sc, "NK_m_wheel_rim", (4, 16.9, 3.6), (4, 18.1, 3.6), 4.2, M["trunk"], verts=24)
    rim.parent = wheel; rim.matrix_parent_inverse = wheel.matrix_world.inverted()
    for k in range(12):
        a = k * math.pi / 6
        p = box(sc, f"NK_m_paddle{k}", (4 + math.cos(a) * 3.4, 17.5, 3.6 + math.sin(a) * 3.4), (2.0, 1.4, 0.25), M["trunk"])
        p.rotation_euler = (0, -a, 0); p.parent = wheel; p.matrix_parent_inverse = wheel.matrix_world.inverted()
    prefs = bpy.context.preferences.edit; old = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = "LINEAR"
    wheel.rotation_euler = (0, 0, 0); wheel.keyframe_insert("rotation_euler", frame=1)
    wheel.rotation_euler = (0, math.radians(-150), 0); wheel.keyframe_insert("rotation_euler", frame=159)
    prefs.keyframe_new_interpolation_type = old
    # a timber race carrying water from upstream to the wheel
    box(sc, "NK_m_race", (-14, 17.5, 7.8), (36, 2.0, 0.5), M["trunk"])
    # pine forest on both banks, thinner near the mill
    for i in range(520):
        x = random.uniform(-260, 260); y = random.choice((-1, 1)) * random.uniform(24, 260)
        if -34 < x < 40 and 18 < y < 50:
            continue
        tree(sc, "pine" if random.random() < 0.85 else "round", (x, y, height_at(g, x, y) - 0.2), random.uniform(2.2, 4.2))
    haze(sc, "NK_m", 1400, 180, 0.0016)
    camera(sc, "NK_m_cam", [(1, (60, -110, 62), (2, 18, 6)), (159, (46, -84, 48), (2, 18, 6))],
           lens=55, fstop=0.012, shift_y=-0.1)
    return sc


# ---------- shot 3: a network tower over a small lakeside town ----------
def build_tower():
    M = mats()
    sc, sun = base_scene("NK_tower", 159, sun_elev=32, sun_az=-60)
    g = ground(sc, "NK_t_ground", 1600, M["ground"], hills=18, hill_scale=120, res=260)
    TX, TY = 20, 150
    me = g.data
    for v in me.vertices:   # a lake to the north behind the tower, a hill for the tower
        u = min(1, max(0, (v.co.y - 270) / 40))
        v.co.z -= 30 * u * u * (3 - 2 * u)
        hx, hy = v.co.x - TX, v.co.y - TY
        v.co.z += 30 * math.exp(-(hx * hx + hy * hy) / (2 * 60 * 60))
    me.update()
    mesh_obj(sc, "NK_t_lake", [(-800, 250, 1.0), (800, 250, 1.0), (800, 800, 1.0), (-800, 800, 1.0)], [(0, 1, 2, 3)], water_material("NK_t_water"))
    random.seed(11)
    n = 0
    streets = []
    for row in range(5):
        y = -40 + row * 26
        for k in range(13):
            x = -170 + k * 27 + random.uniform(-5, 5) + (row % 2) * 12
            if abs(x - TX) < 45 and y > 50:
                continue
            house(sc, f"NK_t_h{n}", (x, y, height_at(g, x, y) - 0.3), random.uniform(7, 11), random.uniform(9, 14), random.uniform(4.5, 8),
                  math.radians(random.uniform(-10, 10)), M["wall"], M["roof"], roof_h=random.uniform(2.6, 4.2))
            n += 1
        streets.append(y - 12.5)
    for i, cy in enumerate(streets):   # streets laid on the ground
        xs = [-200 + k * 4 for k in range(101)]
        verts = []
        for x in xs:
            for dy in (-2.4, 2.4):
                verts.append((x, cy + dy, height_at(g, x, cy + dy) + 0.12))
        faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(xs) - 1)]
        mesh_obj(sc, f"NK_t_street{i}", verts, faces, M["road"])
    for i in range(900):
        x = random.uniform(-520, 520); y = random.uniform(-260, 270)
        if -200 < x < 200 and -60 < y < 90:
            continue
        if abs(x - TX) < 16 and abs(y - TY) < 16:
            continue
        tree(sc, "pine" if random.random() < 0.7 else "round", (x, y, height_at(g, x, y) - 0.2), random.uniform(2.6, 4.4))
    tz = height_at(g, TX, TY) - 0.5
    Ht, base, top = 62.0, 5.5, 1.4
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    lat = M["accent_flat"]
    for i, (sx, sy) in enumerate(corners):
        cyl(sc, f"NK_t_leg{i}", (TX + sx * base, TY + sy * base, tz), (TX + sx * top, TY + sy * top, tz + Ht), 0.45, lat, 8)
    levels = 9
    for l in range(levels):
        z0 = tz + l * Ht / levels; z1 = tz + (l + 1) * Ht / levels
        w0 = base + (top - base) * l / levels; w1 = base + (top - base) * (l + 1) / levels
        for i in range(4):
            a, b2 = corners[i], corners[(i + 1) % 4]
            cyl(sc, f"NK_t_br{l}_{i}a", (TX + a[0] * w0, TY + a[1] * w0, z0), (TX + b2[0] * w1, TY + b2[1] * w1, z1), 0.2, lat, 6)
            cyl(sc, f"NK_t_br{l}_{i}b", (TX + b2[0] * w0, TY + b2[1] * w0, z0), (TX + a[0] * w1, TY + a[1] * w1, z1), 0.2, lat, 6)
            cyl(sc, f"NK_t_ring{l}_{i}", (TX + a[0] * w1, TY + a[1] * w1, z1), (TX + b2[0] * w1, TY + b2[1] * w1, z1), 0.2, lat, 6)
    cyl(sc, "NK_t_mast", (TX, TY, tz + Ht - 2), (TX, TY, tz + Ht + 9), 0.4, M["metal"], 8)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.4
        p = box(sc, f"NK_t_panel{k}", (TX + math.cos(a) * 2.4, TY + math.sin(a) * 2.4, tz + Ht + 2.5), (0.6, 1.6, 5.0), M["bench"], 0.08)
        p.rotation_euler = (0, 0, a)
    rl = emission_material("NK_t_redlight", "#E0583C", 30.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(TX, TY, tz + Ht + 9.4))
    s = bpy.context.active_object; s.data.materials.append(rl)
    for c in list(s.users_collection): c.objects.unlink(s)
    sc.collection.objects.link(s)
    # signal: thin terracotta rings that widen from the antennas over the town and fade
    for k in range(3):
        rm, nt, bsdf = new_material(f"NK_t_sig{k}")
        nt.nodes.remove(bsdf); out = nt.nodes["Material Output"]
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexrgb("#D9805E"); em.inputs["Strength"].default_value = 1.6
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.006, major_segments=160, minor_segments=6, location=(TX, TY, tz + Ht + 2.5))
        ring = bpy.context.active_object; ring.name = f"NK_t_sig{k}"; ring.data.materials.append(rm)
        for c in list(ring.users_collection): c.objects.unlink(ring)
        sc.collection.objects.link(ring)
        ring.visible_shadow = False
        f0 = 6 + k * 50
        for f, r, a in ((f0, 3, 0.0), (f0 + 8, 10, 0.9), (f0 + 110, 260, 0.0)):
            ring.scale = (r, r, 40); ring.keyframe_insert("scale", frame=f)
            mx.inputs["Fac"].default_value = a; mx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    haze(sc, "NK_t", 3000, 300, 0.0006)
    camera(sc, "NK_t_cam", [(1, (75, -150, 150), (20, 140, 58)), (159, (64, -112, 134), (20, 142, 60))],
           lens=50, fstop=0.012, shift_y=-0.1)
    return sc


def main():
    enable_gpu()
    built = [build_factory(), build_mill(), build_tower()]
    for s in list(bpy.data.scenes):
        if s not in built:
            bpy.data.scenes.remove(s)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("NKBUILT", [s.name for s in built], OUT)


if __name__ == "__main__":
    main()
