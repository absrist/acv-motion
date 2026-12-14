"""
ACV day look for Blosm (OpenStreetMap) city scenes in Blender.

Run inside Blender (Claude runs it through the Blender connector):
    exec(open(r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/acv_daylook.py").read())
    style_scene(bpy.context.scene, prefix="majestic_wide.osm", accent_polygon=[(x, y), ...])

Look (ACV Style.md, "Day look"): warm off-white matte buildings with softly
bevelled edges, windows on the walls, light warm-grey textured ground, cream
roads, soft sun shadows, one warm terracotta accent on the highlighted place,
water always blue.
"""
import bpy, math


def hexrgb(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, 1.0)


PALETTE = {
    "wall": "#EDE6DA", "roof": "#E4DCCD", "window": "#B8B0A3", "window_glass": "#9FA6A8",
    "accent": "#C98466",          # terracotta, the one highlighted place
    "ground": "#D9CEBB", "ground_dark": "#CDBFA8",
    "road_main": "#F1E9DB", "road_minor": "#E9DFCD", "path": "#E2D7C3",
    "rail_bed": "#C9BCA5", "rail": "#7E7468",
    "green": "#9DAE86", "tree": "#7F9868", "water": "#7FA2B4",
}


def new_material(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def flat_material(name, color, rough=0.85, noise_amount=0.0, noise_scale=0.08):
    m, nt, bsdf = new_material(name)
    bsdf.inputs["Roughness"].default_value = rough
    if noise_amount <= 0:
        bsdf.inputs["Base Color"].default_value = hexrgb(color)
        return m
    # subtle large + fine variation so no surface is flat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = noise_scale; n1.inputs["Detail"].default_value = 6
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = noise_scale * 40; n2.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    nt.links.new(n1.outputs["Fac"], mix.inputs[0]); mix.inputs[1].default_value = 0.6
    nt.links.new(n2.outputs["Fac"], mix.inputs[2])  # n1*0.6 + n2
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[1].position = 1.1
    c = hexrgb(color)
    lo = tuple(max(0, v * (1 - noise_amount)) for v in c[:3]) + (1,)
    hi = tuple(min(1, v * (1 + noise_amount * 0.5)) for v in c[:3]) + (1,)
    ramp.color_ramp.elements[0].color = lo; ramp.color_ramp.elements[1].color = hi
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def building_material(name, wall, roof, window, glass, floor_h=3.2, bay=3.0):
    """Walls get a window grid (from world position along the wall), roofs a light texture."""
    m, nt, bsdf = new_material(name)
    L = nt.links
    def math_node(op, a=None, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        if a is not None:
            (L.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__("default_value", a))
        if b is not None:
            (L.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__("default_value", b))
        return n
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    pos = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], pos.inputs[0])
    nrm = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nrm.inputs[0])
    # roof factor: |n.z| > 0.5
    az = math_node("ABSOLUTE", nrm.outputs["Z"]); roof_f = math_node("GREATER_THAN", az.outputs[0], 0.5)
    # coordinate along the wall: x*|n.y| + y*|n.x|
    ax = math_node("ABSOLUTE", nrm.outputs["X"]); ay = math_node("ABSOLUTE", nrm.outputs["Y"])
    hx = math_node("MULTIPLY", pos.outputs["X"], ay.outputs[0]); hy = math_node("MULTIPLY", pos.outputs["Y"], ax.outputs[0])
    h = math_node("ADD", hx.outputs[0], hy.outputs[0])
    # window columns
    hs = math_node("DIVIDE", h.outputs[0], bay); hf = math_node("FRACT", hs.outputs[0])
    c1 = math_node("GREATER_THAN", hf.outputs[0], 0.22); c2 = math_node("LESS_THAN", hf.outputs[0], 0.78)
    col = math_node("MULTIPLY", c1.outputs[0], c2.outputs[0])
    # window rows (skip the ground floor band below 1.4 m: shop fronts read as a darker band instead)
    zs = math_node("DIVIDE", pos.outputs["Z"], floor_h); zf = math_node("FRACT", zs.outputs[0])
    r1 = math_node("GREATER_THAN", zf.outputs[0], 0.32); r2 = math_node("LESS_THAN", zf.outputs[0], 0.80)
    row = math_node("MULTIPLY", r1.outputs[0], r2.outputs[0])
    above = math_node("GREATER_THAN", pos.outputs["Z"], 1.4)
    win = math_node("MULTIPLY", col.outputs[0], row.outputs[0]); win = math_node("MULTIPLY", win.outputs[0], above.outputs[0])
    notroof = math_node("SUBTRACT", 1.0, roof_f.outputs[0]); win = math_node("MULTIPLY", win.outputs[0], notroof.outputs[0])
    # slight per-building tone variation from a big noise
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.02; nz.inputs["Detail"].default_value = 1
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    wall_mix = nt.nodes.new("ShaderNodeMix"); wall_mix.data_type = "RGBA"
    L.new(nz.outputs["Fac"], wall_mix.inputs["Factor"])
    wall_mix.inputs["A"].default_value = tuple(v * 0.94 for v in hexrgb(wall)[:3]) + (1,)
    wall_mix.inputs["B"].default_value = hexrgb(wall)
    wr = nt.nodes.new("ShaderNodeMix"); wr.data_type = "RGBA"
    L.new(roof_f.outputs[0], wr.inputs["Factor"]); L.new(wall_mix.outputs["Result"], wr.inputs["A"]); wr.inputs["B"].default_value = hexrgb(roof)
    wglass = nt.nodes.new("ShaderNodeMix"); wglass.data_type = "RGBA"
    L.new(nz.outputs["Fac"], wglass.inputs["Factor"]); wglass.inputs["A"].default_value = hexrgb(window); wglass.inputs["B"].default_value = hexrgb(glass)
    final = nt.nodes.new("ShaderNodeMix"); final.data_type = "RGBA"
    L.new(win.outputs[0], final.inputs["Factor"]); L.new(wr.outputs["Result"], final.inputs["A"]); L.new(wglass.outputs["Result"], final.inputs["B"])
    L.new(final.outputs["Result"], bsdf.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeMapRange"); L.new(win.outputs[0], rough.inputs["Value"])
    rough.inputs["To Min"].default_value = 0.85; rough.inputs["To Max"].default_value = 0.45
    L.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    return m


def point_in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def style_scene(sc, prefix, accent_polygons=(), ground_size=6000):
    P = PALETTE
    mats = {
        "bld": building_material("ACV_building", P["wall"], P["roof"], P["window"], P["window_glass"]),
        "acc": building_material("ACV_building_accent", P["accent"], P["accent"], "#9C6650", "#8C6A5E"),
        "ground": flat_material("ACV_ground", P["ground"], 0.95, noise_amount=0.10, noise_scale=0.012),
        "road_main": flat_material("ACV_road_main", P["road_main"], 0.9, noise_amount=0.04, noise_scale=0.05),
        "road_minor": flat_material("ACV_road_minor", P["road_minor"], 0.9, noise_amount=0.04, noise_scale=0.05),
        "path": flat_material("ACV_path", P["path"], 0.9),
        "rail_bed": flat_material("ACV_rail_bed", P["rail_bed"], 0.95, noise_amount=0.12, noise_scale=0.2),
        "rail": flat_material("ACV_rail", P["rail"], 0.6),
        "green": flat_material("ACV_green", P["green"], 0.95, noise_amount=0.15, noise_scale=0.05),
        "water": flat_material("ACV_water", P["water"], 0.35),
    }
    report = {}
    for o in list(sc.objects):
        n = o.name
        if not n.startswith(prefix):
            continue
        kind = n[len(prefix):].lstrip("_")
        if o.type == "MESH" and kind == "buildings":
            me = o.data
            me.materials.clear(); me.materials.append(mats["bld"]); me.materials.append(mats["acc"])
            hits = 0
            if accent_polygons:
                # a building is accented when its footprint centre lies inside an accent polygon
                import bmesh
                bm = bmesh.new(); bm.from_mesh(me)
                bm.faces.ensure_lookup_table()
                # group faces into buildings by connectivity
                seen = set()
                for f in bm.faces:
                    if f.index in seen:
                        continue
                    stack = [f]; island = []
                    seen.add(f.index)
                    while stack:
                        g = stack.pop(); island.append(g)
                        for e in g.edges:
                            for h in e.link_faces:
                                if h.index not in seen:
                                    seen.add(h.index); stack.append(h)
                    cx = sum(g.calc_center_median().x for g in island) / len(island)
                    cy = sum(g.calc_center_median().y for g in island) / len(island)
                    if any(point_in_poly(cx, cy, poly) for poly in accent_polygons):
                        hits += 1
                        for g in island:
                            g.material_index = 1
                bm.to_mesh(me); bm.free()
            report["accent_buildings"] = hits
            bev = o.modifiers.get("ACV_bevel") or o.modifiers.new("ACV_bevel", "BEVEL")
            bev.width = 0.35; bev.segments = 2; bev.limit_method = "ANGLE"; bev.angle_limit = math.radians(30)
            bev.use_clamp_overlap = True
        elif o.type == "CURVE":
            if kind.startswith("roads_"):
                m = mats["road_main"] if kind in ("roads_primary", "roads_secondary", "roads_trunk", "roads_tertiary") else mats["road_minor"]
                z = 0.06 if m is mats["road_main"] else 0.04
            elif kind.startswith("paths_"):
                m, z = mats["path"], 0.02
            elif kind == "railways":
                m, z = mats["rail"], 0.08
            else:
                m, z = mats["road_minor"], 0.04
            o.data.materials.clear(); o.data.materials.append(m)
            o.location.z = z
        elif o.type == "MESH":
            if "water" in kind:
                m, z = mats["water"], 0.03
            elif kind in ("vegetation", "forest") or "grass" in kind or "park" in kind:
                m, z = mats["green"], 0.025
            elif kind == "areas_railways":
                m, z = mats["rail_bed"], 0.015
            else:
                m, z = mats["path"], 0.02
            o.data.materials.clear(); o.data.materials.append(m)
            o.location.z = z
    # ground plane
    g = bpy.data.objects.get("ACV_ground")
    if g is None:
        me = bpy.data.meshes.new("ACV_ground")
        s = ground_size / 2
        me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
        g = bpy.data.objects.new("ACV_ground", me)
    if g.name not in sc.collection.objects:
        sc.collection.objects.link(g)
    g.data.materials.clear(); g.data.materials.append(mats["ground"])
    report["materials"] = list(mats)
    return report


def setup_light_and_render(sc, sun_elev=38, sun_azimuth=-35, samples=96):
    # warm soft sun + warm sky fill
    sd = bpy.data.lights.get("ACV_sun") or bpy.data.lights.new("ACV_sun", "SUN")
    sd.energy = 3.2; sd.angle = math.radians(3.0); sd.color = (1.0, 0.95, 0.86)
    sun = bpy.data.objects.get("ACV_sun") or bpy.data.objects.new("ACV_sun", sd)
    if sun.name not in sc.collection.objects:
        sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_azimuth))
    w = bpy.data.worlds.get("ACV_world") or bpy.data.worlds.new("ACV_world")
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hexrgb("#E9DFCF"); bg.inputs["Strength"].default_value = 0.9
    sc.world = w
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.device = "GPU"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
    sc.render.fps = 24
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0


def enable_gpu():
    cp = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            cp.compute_device_type = t
            cp.get_devices()
            devs = [d for d in cp.devices if d.type == t]
            if devs:
                for d in cp.devices:
                    d.use = d.type == t
                return t, [d.name for d in devs]
        except Exception:
            continue
    return None, []
