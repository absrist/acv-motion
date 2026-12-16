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
    for c in ob.users_collection: c.objects.unlink(ob)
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
    for c in g.users_collection: c.objects.unlink(g)
    sc.collection.objects.link(g)
    g.data.materials.append(mat)
    if hills:
        tex = bpy.data.textures.new(name + "_tex", "CLOUDS"); tex.noise_scale = hill_scale; tex.noise_depth = 2
        d = g.modifiers.new("hills", "DISPLACE"); d.texture = tex; d.strength = hills; d.mid_level = 0.35
        d.texture_coords = "GLOBAL"
        bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = g
    return g


def height_at(g, x, y):
    """Ground height under (x, y), from the evaluated (displaced) mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, n, i = g.evaluated_get(dg).ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0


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
    wave.inputs["Scale"].default_value = 0.35 if rapids else 0.12; wave.inputs["Detail"].default_value = 6
    wd = wave.inputs["W"].driver_add("default_value"); wd.driver.expression = "frame*0.02"
    L.new(mp.outputs["Vector"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35 if rapids else 0.15
    L.new(wave.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5 if rapids else 0.62
    ramp.color_ramp.elements[0].color = hexrgb(P["water"])
    ramp.color_ramp.elements[1].position = 0.66 if rapids else 0.75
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
    bpy.context.window.scene = sc if bpy.context.window else sc
    setup_light_and_render(sc, sun_elev=sun_elev, sun_azimuth=sun_az, samples=samples)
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
    sc, sun = base_scene("NK_factory", 87, sun_elev=14, sun_az=-130, world_strength=0.35)
    sun.data.energy = 1.4
    ground(sc, "NK_f_ground", 600, M["ground"], res=2)
    L, Wd, Hh, t = 64.0, 34.0, 7.0, 0.6
    box(sc, "NK_f_floor", (0, 0, 0.1), (L, Wd, 0.2), M["floor"])
    # walls: cut-away diorama (no roof, front wall low)
    box(sc, "NK_f_wall_back", (0, Wd / 2, Hh / 2), (L + t, t, Hh), M["wall"], 0.08)
    box(sc, "NK_f_wall_l", (-L / 2, 0, Hh / 2), (t, Wd, Hh), M["wall"], 0.08)
    box(sc, "NK_f_wall_r", (L / 2, 0, Hh / 2), (t, Wd, Hh), M["wall"], 0.08)
    box(sc, "NK_f_wall_front", (0, -Wd / 2, 0.6), (L + t, t, 1.2), M["wall_plain"], 0.08)
    # roof trusses, terracotta (the one accent)
    for i in range(9):
        x = -L / 2 + 4 + i * (L - 8) / 8
        box(sc, f"NK_f_truss{i}", (x, 0, Hh + 0.2), (0.5, Wd, 0.5), M["accent_flat"], 0.05)
    # 8 rows of long assembly benches, a lamp bar over each; lamps go off from the far row to the near one
    rows = 8
    lamp_mats = []
    for r in range(rows):
        y = Wd / 2 - 4 - r * (Wd - 8) / (rows - 1)
        box(sc, f"NK_f_bench{r}", (0, y, 0.95), (L - 10, 1.6, 0.12), M["bench"], 0.03)
        for k in range(12):
            x = -L / 2 + 6 + k * (L - 12) / 11
            box(sc, f"NK_f_leg{r}_{k}", (x, y, 0.5), (0.12, 1.4, 0.9), M["metal"])
            box(sc, f"NK_f_tray{r}_{k}", (x + 1.3, y, 1.06), (1.6, 0.9, 0.1), M["wall_plain"])
            box(sc, f"NK_f_stool{r}_{k}", (x + 1.3, y - 1.4, 0.35), (0.55, 0.55, 0.7), M["bench"], 0.08)
        lm = emission_material(f"NK_f_lamp{r}", "#FFE2B8", 14.0)
        lamp_mats.append(lm)
        box(sc, f"NK_f_lamp{r}", (0, y, 4.6), (L - 12, 0.35, 0.12), lm)
        # a warm point light under each bar so the bench lights up
        for k in range(4):
            ld = bpy.data.lights.new(f"NK_f_pl{r}_{k}", "POINT"); ld.energy = 900; ld.color = (1, 0.86, 0.68); ld.shadow_soft_size = 1.2
            lo = bpy.data.objects.new(ld.name, ld); lo.location = (-L / 2 + 10 + k * (L - 20) / 3, y, 4.3); link(sc, lo)
            off = 8 + r * 9
            for f, e in ((off, 900), (off + 3, 0)):
                ld.energy = e; ld.keyframe_insert("energy", frame=f)
        bsdf = lm.node_tree.nodes["Principled BSDF"]
        off = 8 + r * 9
        for f, e in ((off, 14.0), (off + 3, 0.0)):
            bsdf.inputs["Emission Strength"].default_value = e
            bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    # a few trees outside
    random.seed(3)
    for i in range(30):
        a = random.uniform(0, 2 * math.pi); d = random.uniform(48, 90)
        tree(sc, "round", (math.cos(a) * d * 1.3, math.sin(a) * d, 0), random.uniform(1.6, 2.4))
    camera(sc, "NK_f_cam", [(1, (0, -58, 48), (0, 2, 0)), (87, (0, -53, 44), (0, 2, 0))],
           lens=40, fstop=0.9, shift_y=-0.08)
    return sc


# ---------- shot 2: a paper mill by the rapids, Finland 1865 ----------
def build_mill():
    M = mats()
    sc, sun = base_scene("NK_mill", 159, sun_elev=24, sun_az=-40)
    g = ground(sc, "NK_m_ground", 900, M["ground"], hills=10, hill_scale=55, res=220)
    # river channel along x, cut by a lower water plane; banks of rock
    wm = water_material("NK_m_water", rapids=True)
    w = mesh_obj(sc, "NK_m_river", [(-450, -14, 1.2), (450, -14, 1.2), (450, 14, 1.2), (-450, 14, 1.2)], [(0, 1, 2, 3)], wm)
    # flatten the ground along the river with a second displace weight: simplest is a ground cut, so lower the terrain there
    vg = g.vertex_groups.new(name="river")
    # sink the river bed: shrink terrain to below the water inside the channel via a hook-free edit
    me = g.data
    for v in me.vertices:
        if abs(v.co.y) < 22:
            v.co.z -= 14 * max(0, 1 - (abs(v.co.y) / 22) ** 2)
    me.update()
    random.seed(7)
    for i in range(40):  # rocks in the rapids
        x = random.uniform(-60, 60); y = random.uniform(-12, 12)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.6, 1.6), location=(x, y, 1.0))
        r = bpy.context.active_object; r.scale.z = 0.55; r.data.materials.append(M["rock"])
        for c in r.users_collection: c.objects.unlink(r)
        sc.collection.objects.link(r)
    # the mill: the terracotta accent building, timber hall with a gable roof, on the north bank
    by = 22
    house(sc, "NK_m_mill", (4, by + 4, height_at(g, 4, by + 4) - 0.3), 14, 26, 9, math.radians(90), M["accent"], M["roof"], roof_h=6)
    house(sc, "NK_m_store", (-20, by + 10, height_at(g, -20, by + 10) - 0.3), 9, 14, 6, math.radians(90), M["wall"], M["roof"], roof_h=4)
    house(sc, "NK_m_house", (24, by + 16, height_at(g, 24, by + 16) - 0.3), 7, 9, 5, math.radians(10), M["wall"], M["roof"], roof_h=3.5)
    # brick chimney
    cz = height_at(g, -6, by + 2)
    cyl(sc, "NK_m_chimney", (-6, by + 2, cz - 1), (-6, by + 2, cz + 26), 1.3, M["accent_flat"], verts=12)
    # water wheel on the river side of the mill, turning with the current
    wheel = bpy.data.objects.new("NK_m_wheel", None); wheel.location = (4, 14.2, 3.6); link(sc, wheel)
    rim = cyl(sc, "NK_m_wheel_rim", (4, 13.6, 3.6), (4, 14.8, 3.6), 4.2, M["trunk"], verts=24)
    rim.parent = wheel; rim.matrix_parent_inverse = wheel.matrix_world.inverted()
    for k in range(12):
        a = k * math.pi / 6
        p = box(sc, f"NK_m_paddle{k}", (4 + math.cos(a) * 3.4, 14.2, 3.6 + math.sin(a) * 3.4), (2.0, 1.4, 0.25), M["trunk"])
        p.rotation_euler = (0, -a, 0); p.parent = wheel; p.matrix_parent_inverse = wheel.matrix_world.inverted()
    wheel.rotation_euler = (0, 0, 0); wheel.keyframe_insert("rotation_euler", frame=1)
    wheel.rotation_euler = (0, math.radians(-150), 0); wheel.keyframe_insert("rotation_euler", frame=159)
    for fc in wheel.animation_data.action.fcurves if hasattr(wheel.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    # a timber race carrying water from upstream to the wheel
    box(sc, "NK_m_race", (-14, 14.2, 7.8), (36, 2.0, 0.5), M["trunk"])
    # pine forest on both banks, thinner near the mill
    for i in range(520):
        x = random.uniform(-260, 260); y = random.choice((-1, 1)) * random.uniform(24, 260)
        if -34 < x < 40 and 18 < y < 50:
            continue
        tree(sc, "pine" if random.random() < 0.85 else "round", (x, y, height_at(g, x, y) - 0.2), random.uniform(2.2, 4.2))
    haze(sc, "NK_m", 1400, 180, 0.0016)
    camera(sc, "NK_m_cam", [(1, (60, -110, 62), (2, 18, 6)), (159, (46, -84, 48), (2, 18, 6))],
           lens=45, fstop=1.0, shift_y=-0.1)
    return sc


# ---------- shot 3: a network tower over a small lakeside town ----------
def build_tower():
    M = mats()
    sc, sun = base_scene("NK_tower", 159, sun_elev=30, sun_az=-55)
    g = ground(sc, "NK_t_ground", 1400, M["ground"], hills=26, hill_scale=120, res=240)
    lake = mesh_obj(sc, "NK_t_lake", [(-700, -700, 2.5), (700, -700, 2.5), (700, -160, 2.5), (-700, -160, 2.5)], [(0, 1, 2, 3)],
                    water_material("NK_t_water"))
    me = g.data
    for v in me.vertices:   # a lake basin to the south, a hill for the tower in the north
        if v.co.y < -150:
            v.co.z -= 30
        hx, hy = v.co.x - 20, v.co.y - 120
        v.co.z += 34 * math.exp(-(hx * hx + hy * hy) / (2 * 70 * 70))
    me.update()
    random.seed(11)
    # town on the slope between lake and hill: houses along a few curved streets
    n = 0
    for row in range(6):
        y = -130 + row * 30
        for k in range(14):
            x = -190 + k * 28 + random.uniform(-6, 6) + (row % 2) * 12
            if abs(x - 20) < 40 and y > 40:
                continue
            z = height_at(g, x, y) - 0.3
            house(sc, f"NK_t_h{n}", (x, y, z), random.uniform(7, 11), random.uniform(9, 15), random.uniform(4.5, 8),
                  math.radians(random.uniform(-12, 12)), M["wall"], M["roof"], roof_h=random.uniform(2.6, 4.2))
            n += 1
        cy = y - 13
        road = mesh_obj(sc, f"NK_t_road{row}", [(-220, cy - 2.5, 0), (220, cy - 2.5, 0), (220, cy + 2.5, 0), (-220, cy + 2.5, 0)], [(0, 1, 2, 3)], M["road"])
        sw = road.modifiers.new("sub", "SUBSURF"); sw.subdivision_type = "SIMPLE"; sw.levels = 5
        sh = road.modifiers.new("onto", "SHRINKWRAP"); sh.target = g; sh.wrap_method = "PROJECT"; sh.use_project_z = True
        sh.use_negative_direction = True; sh.offset = 0.08
    for i in range(600):
        x = random.uniform(-500, 500); y = random.uniform(-150, 500)
        if -220 < x < 220 and -150 < y < 50:
            continue
        if abs(x - 20) < 14 and abs(y - 120) < 14:
            continue
        tree(sc, "pine" if random.random() < 0.7 else "round", (x, y, height_at(g, x, y) - 0.2), random.uniform(2.6, 4.6))
    # lattice tower on the hilltop, terracotta accent; white antenna panels; three slow rings leave the top
    tx, ty = 20, 120
    tz = height_at(g, tx, ty) - 0.5
    Ht, base, top = 58.0, 5.0, 1.3
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    lat = M["accent_flat"]
    for i, (sx, sy) in enumerate(corners):
        cyl(sc, f"NK_t_leg{i}", (tx + sx * base, ty + sy * base, tz), (tx + sx * top, ty + sy * top, tz + Ht), 0.32, lat, 6)
    levels = 9
    for l in range(levels):
        z0 = tz + l * Ht / levels; z1 = tz + (l + 1) * Ht / levels
        w0 = base + (top - base) * l / levels; w1 = base + (top - base) * (l + 1) / levels
        for i in range(4):
            a, b2 = corners[i], corners[(i + 1) % 4]
            cyl(sc, f"NK_t_br{l}_{i}a", (tx + a[0] * w0, ty + a[1] * w0, z0), (tx + b2[0] * w1, ty + b2[1] * w1, z1), 0.14, lat, 5)
            cyl(sc, f"NK_t_br{l}_{i}b", (tx + b2[0] * w0, ty + b2[1] * w0, z0), (tx + a[0] * w1, ty + a[1] * w1, z1), 0.14, lat, 5)
            cyl(sc, f"NK_t_ring{l}_{i}", (tx + a[0] * w1, ty + a[1] * w1, z1), (tx + b2[0] * w1, ty + b2[1] * w1, z1), 0.14, lat, 5)
    cyl(sc, "NK_t_mast", (tx, ty, tz + Ht - 2), (tx, ty, tz + Ht + 8), 0.35, M["metal"], 8)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.4
        p = box(sc, f"NK_t_panel{k}", (tx + math.cos(a) * 2.2, ty + math.sin(a) * 2.2, tz + Ht + 2.5), (0.5, 1.4, 4.6), M["bench"], 0.08)
        p.rotation_euler = (0, 0, a)
    rl = emission_material("NK_t_redlight", "#E0583C", 30.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(tx, ty, tz + Ht + 8.4))
    s = bpy.context.active_object; s.data.materials.append(rl)
    for c in s.users_collection: c.objects.unlink(s)
    sc.collection.objects.link(s)
    # signal rings: thin terracotta circles that widen from the top and fade
    for k in range(3):
        rm, nt, bsdf = new_material(f"NK_t_sig{k}")
        nt.nodes.remove(bsdf); out = nt.nodes["Material Output"]
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexrgb("#D9805E"); em.inputs["Strength"].default_value = 2.0
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.012, major_segments=96, minor_segments=6, location=(tx, ty, tz + Ht + 2.5))
        ring = bpy.context.active_object; ring.name = f"NK_t_sig{k}"; ring.data.materials.append(rm)
        for c in ring.users_collection: c.objects.unlink(ring)
        sc.collection.objects.link(ring)
        ring.visible_shadow = False
        f0 = 10 + k * 48
        for f, r, a in ((f0, 3, 0.0), (f0 + 6, 8, 0.85), (f0 + 100, 220, 0.0)):
            ring.scale = (r, r, r * 30); ring.keyframe_insert("scale", frame=f)
            mx.inputs["Fac"].default_value = a; mx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    haze(sc, "NK_t", 2600, 260, 0.0012)
    camera(sc, "NK_t_cam", [(1, (150, -330, 120), (16, 60, 34)), (159, (120, -255, 104), (18, 80, 40))],
           lens=45, fstop=1.4, shift_y=-0.1)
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
