"""realify_plus.py: the extra realism pass, run from inside realify.py (RF_PLUS=1) just before the render.

Adds, on top of realify's PBR swap (low-poly geometry stays flat-shaded on purpose):
- Poly Haven PBR maps (box-projected): asphalt normal on all roads and decks, concrete on the flyovers, packed earth
  and worn concrete on the ground between houses.
- Mirror-like puddles on the roads (roughness 0.04), so lamps and tail lights reflect (Cycles traces them: real planar reflections).
- Volumetric light: street lamps become down-facing spot lights; the haze gets a height falloff, thick near the ground,
  so each lamp draws a soft cone and the distance fades into blue.
- A faint cool moon for soft shadows and a lifted sky.
Uses names defined in realify.py: bpy, M, N, L, lin, noise, mixc, mixf, step, NIGHT, MOOD, scn, Vector, c0.
"""
TEX = "S:/ACViO/Assets/_Channel Assets/Library/03 Textures/Poly Haven (CC0)/"


def _img(nt, name, non_color=False, scale=0.2, coord="Object"):
    im = bpy.data.images.load(TEX + name, check_existing=True)
    if non_color: im.colorspace_settings.name = "Non-Color"
    t = N(nt, "ShaderNodeTexImage", projection="BOX", projection_blend=0.3); t.image = im
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    tc = nt.nodes.new("ShaderNodeTexCoord"); L(nt, tc.outputs[coord], mp.inputs["Vector"]); L(nt, mp.outputs[0], t.inputs["Vector"])
    return t


def _bsdf(m):
    return [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"][0]


def _normal(m, name, strength, scale):
    nt = m.node_tree; bs = _bsdf(m)
    t = _img(nt, name, True, scale); nm = N(nt, "ShaderNodeNormalMap", Strength=strength)
    L(nt, t.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])


def _puddles(m):
    """sharpen the wet patches into mirrors: the roughness map-range of asphalt_into ends at 0.04"""
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["To Min"].default_value - 0.88) < 1e-3:
            n.inputs["To Max"].default_value = 0.04


# ---- roads and decks: asphalt grain + mirror puddles ----
for m in list(M):
    if m.name.startswith("ACV_road_") or m.name in ("ACV_junction_roads",):
        _normal(m, "asphalt_02_nor_gl_2k.jpg", 0.5, 0.18); _puddles(m)
if "ACV_flyovers" in M:
    m = M["ACV_flyovers"]; _puddles(m)
    nt = m.node_tree; bs = _bsdf(m)
    t = _img(nt, "concrete_wall_006_nor_gl_2k.jpg", True, 0.15); nm = N(nt, "ShaderNodeNormalMap", Strength=0.45)
    L(nt, t.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])
    # concrete colour variation from the real texture, folded into what realify built
    src = bs.inputs["Base Color"].links[0].from_socket
    d = _img(nt, "concrete_wall_006_diff_2k.jpg", False, 0.15)
    ov = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); ov.inputs[0].default_value = 0.4
    L(nt, src, ov.inputs[6]); L(nt, d.outputs["Color"], ov.inputs[7]); L(nt, ov.outputs[2], bs.inputs["Base Color"])

# ---- the ground between houses: packed earth and worn concrete lanes, damp, grey-brown (not red mud) ----
if "ACV_terrain" in M:
    m = M["ACV_terrain"]; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); L(nt, bs.outputs[0], out.inputs[0])
    g = _img(nt, "dry_ground_01_diff_2k.jpg", False, 0.08); cc = _img(nt, "concrete_floor_worn_001_diff_2k.jpg", False, 0.12)
    nz = noise(nt, 0.03, 5.0)
    mk = N(nt, "ShaderNodeMapRange", **{"From Min": 0.45, "From Max": 0.55}); L(nt, nz.outputs["Fac"], mk.inputs[0])
    mix = N(nt, "ShaderNodeMix", data_type="RGBA"); L(nt, mk.outputs[0], mix.inputs[0]); L(nt, g.outputs["Color"], mix.inputs[6]); L(nt, cc.outputs["Color"], mix.inputs[7])
    dk = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); dk.inputs[0].default_value = 1.0
    L(nt, mix.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = lin("#8A8070")
    L(nt, dk.outputs[2], bs.inputs["Base Color"])
    wn = noise(nt, 0.06, 6.0)
    wr = N(nt, "ShaderNodeMapRange", **{"From Min": 0.5, "From Max": 0.6, "To Min": 0.9, "To Max": 0.25}); L(nt, wn.outputs["Fac"], wr.inputs[0])
    L(nt, wr.outputs[0], bs.inputs["Roughness"])
    nrm = _img(nt, "dry_ground_01_nor_gl_2k.jpg", True, 0.08); nm = N(nt, "ShaderNodeNormalMap", Strength=0.6)
    L(nt, nrm.outputs["Color"], nm.inputs["Color"]); L(nt, nm.outputs[0], bs.inputs["Normal"])

# ---- volumetric light: lamps as down-facing spots; haze thick near the ground ----
if NIGHT:
    sod = bpy.data.lights.new("sodium_spot", "SPOT"); sod.energy = 2200.0; sod.color = (1.0, 0.6, 0.27)
    sod.spot_size = math.radians(115); sod.spot_blend = 0.55; sod.shadow_soft_size = 0.12
    led = bpy.data.lights.new("led_spot", "SPOT"); led.energy = 1300.0; led.color = (0.85, 0.92, 1.0)
    led.spot_size = math.radians(110); led.spot_blend = 0.5; led.shadow_soft_size = 0.1
    nl = 0
    for o in list(bpy.data.objects):
        if o.type != "LIGHT": continue
        if o.name.startswith("lamp_"): o.data = sod; o.rotation_euler = (0, 0, 0); nl += 1
        elif o.name.startswith("led_"): o.data = led; o.rotation_euler = (0, 0, 0); nl += 1
    print("realify_plus: spot lamps", nl, flush=True)
hz = bpy.data.materials.get("ACV_haze")
if hz:
    nt = hz.node_tree
    vp = [n for n in nt.nodes if n.bl_idname == "ShaderNodeVolumePrincipled"][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sp.inputs[0])
    zg = float(c0.z)
    d0 = N(nt, "ShaderNodeMath", operation="SUBTRACT"); L(nt, sp.outputs["Z"], d0.inputs[0]); d0.inputs[1].default_value = zg
    d1 = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, d0.outputs[0], d1.inputs[0]); d1.inputs[1].default_value = -45.0
    d2 = N(nt, "ShaderNodeMath", operation="EXPONENT"); L(nt, d1.outputs[0], d2.inputs[0])
    d3 = N(nt, "ShaderNodeMath", operation="MULTIPLY_ADD"); L(nt, d2.outputs[0], d3.inputs[0])
    d3.inputs[1].default_value = float(os.environ.get("RF_FOG", "0.0011")); d3.inputs[2].default_value = 0.00012
    d4 = N(nt, "ShaderNodeMath", operation="MINIMUM"); L(nt, d3.outputs[0], d4.inputs[0]); d4.inputs[1].default_value = 0.004
    L(nt, d4.outputs[0], vp.inputs["Density"])
    vp.inputs["Color"].default_value = lin("#A9B4C4" if NIGHT else "#EADCC8")
    try: vp.inputs["Anisotropy"].default_value = 0.55                      # forward scatter: light halos around lamps
    except Exception: pass
    scn.cycles.volume_bounces = 1
    try:
        scn.cycles.volume_step_rate = 1.0; scn.cycles.volume_max_steps = 256
    except Exception: pass

# ---- a faint cool moon: soft shadows under trees and flyovers ----
if NIGHT:
    md = bpy.data.lights.new("moon", "SUN"); md.energy = 0.06; md.color = (0.7, 0.8, 1.0); md.angle = math.radians(3)
    mo = bpy.data.objects.new("moon", md); scn.collection.objects.link(mo); mo.rotation_euler = (math.radians(50), 0, math.radians(140))
print("realify_plus: done", flush=True)
