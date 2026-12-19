#!/usr/bin/env python3
# ACV documentary procedural material kit — Blender 5.x, bpy only.
# Run:
# blender -b --factory-startup --python acv_texture_kit.py -- C:/out/acv_texture_kit.blend

import bpy
import sys
import os
import math

MATERIALS = [
    ("ACV_mud_farmland",       8.0, 0.42, 0.78, 0.78, 0.37, "clods and broken furrows"),
    ("ACV_mud_shoulder",       6.0, 0.30, 0.72, 0.72, 0.39, "two broad longitudinal ruts"),
    ("ACV_tarmac_village",     7.0, 0.14, 0.35, 0.30, 0.32, "worn asphalt and irregular repairs"),
    ("ACV_mud_lane_wet",       6.0, 0.34, 0.92, 0.95, 0.29, "puddled red-mud lane"),
    ("ACV_bark_tamarind",      2.0, 0.20, 0.80, 0.12, 0.42, "deep vertical bark fissures"),
    ("ACV_tile_mangalore_wet", 2.0, 0.10, 0.52, 0.82, 0.48, "rounded overlapping roof tiles"),
    ("ACV_wall_limewash",      3.0, 0.12, 0.84, 0.10, 0.69, "plaster patches and rain streaks"),
    ("ACV_tarpaulin_canvas",   2.0, 0.08, 0.92, 0.08, 0.51, "canvas weave, folds and seams"),
    ("ACV_granite_hill",      4.0, 0.25, 0.72, 0.12, 0.49, "weathered granite and lichen relief"),
    ("ACV_forest_floor",      3.0, 0.40, 0.90, 0.10, 0.36, "leaf litter and twigs"),
    ("ACV_riverbank_sand",    4.0, 0.16, 0.65, 0.48, 0.56, "wet sand, pebbles and ripple marks"),
]

def clear_material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        bpy.data.materials.remove(mat, do_unlink=True)

def new_node(tree, node_type, name, label, loc):
    n = tree.nodes.new(node_type)
    n.name = name
    n.label = label
    n.location = loc
    return n

def build_material(name, tile_size, clod_size, damp, gloss, base_grey, description):
    clear_material(name)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (base_grey, base_grey, base_grey, 1.0)
    mat["ACV_description"] = description
    mat["ACV_coordinate_units"] = "Object coordinates in metres; 1 Blender unit = 1 metre"
    mat["ACV_tile_size_m"] = tile_size

    nt = mat.node_tree
    nt.nodes.clear()
    nodes, links = nt.nodes, nt.links

    # Exposed controls: keep these together at the top-left of the node graph.
    controls = {}
    control_values = {
        "CTRL | Tile Size (m)": tile_size,
        "CTRL | Clod Size (m)": clod_size,
        "CTRL | Damp Amount": damp,
        "CTRL | Gloss Amount": gloss,
        "CTRL | Base Grey": base_grey,
    }
    for i, (label, value) in enumerate(control_values.items()):
        n = new_node(nt, "ShaderNodeValue", label, label, (-1100, 620-i*115))
        n.outputs[0].default_value = value
        controls[label] = n

    tex = new_node(nt, "ShaderNodeTexCoord", "Object Coordinates", "OBJECT SPACE · METRES", (-1100, 0))
    # Main multi-scale forms.
    noise_large = new_node(nt, "ShaderNodeTexNoise", "Large Forms", "BIG FORMS · 0.3–3 m", (-820, 250))
    noise_large.inputs["Detail"].default_value = 3.0
    noise_large.inputs["Roughness"].default_value = 0.72
    noise_fine = new_node(nt, "ShaderNodeTexNoise", "Fine Grain", "FINE GRAIN", (-820, -40))
    noise_fine.inputs["Detail"].default_value = 5.0
    noise_fine.inputs["Roughness"].default_value = 0.78

    # Tile size and clod size directly drive procedural frequency.
    tile_freq = new_node(nt, "ShaderNodeMath", "Tile Frequency", "TILE FREQUENCY", (-900, 520))
    tile_freq.operation = "DIVIDE"
    tile_freq.inputs[0].default_value = 18.0
    links.new(controls["CTRL | Tile Size (m)"].outputs[0], tile_freq.inputs[1])
    clod_freq = new_node(nt, "ShaderNodeMath", "Clod Frequency", "CLOD FREQUENCY", (-900, 390))
    clod_freq.operation = "DIVIDE"
    clod_freq.inputs[0].default_value = 1.0
    links.new(controls["CTRL | Clod Size (m)"].outputs[0], clod_freq.inputs[1])
    links.new(tex.outputs["Object"], noise_large.inputs["Vector"])
    links.new(tex.outputs["Object"], noise_fine.inputs["Vector"])
    links.new(tile_freq.outputs[0], noise_large.inputs["Scale"])
    links.new(clod_freq.outputs[0], noise_fine.inputs["Scale"])

    vor = new_node(nt, "ShaderNodeTexVoronoi", "Irregular Fracture", "BROKEN CLUSTERS / AGGREGATE", (-820, -320))
    vor.distance = "EUCLIDEAN"
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = max(1.0, 1.0/clod_size)
    links.new(tex.outputs["Object"], vor.inputs["Vector"])

    wave = new_node(nt, "ShaderNodeTexWave", "Soft Directional Structure", "SUBTLE DIRECTIONAL GRAIN", (-820, -570))
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 5.0
    wave.inputs["Detail"].default_value = 2.0
    links.new(tex.outputs["Object"], wave.inputs["Vector"])

    # Mix node uses the current Blender 5.x ShaderNodeMix, FLOAT mode.
    mix = new_node(nt, "ShaderNodeMix", "Macro Detail Mix", "MACRO + MICRO DETAIL", (-510, 210))
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.28
    links.new(noise_large.outputs["Fac"], mix.inputs["A"])
    links.new(vor.outputs["Distance"], mix.inputs["B"])

    damp_mix = new_node(nt, "ShaderNodeMath", "Damp Mask Strength", "DAMP AMOUNT CONTROL", (-260, 80))
    damp_mix.operation = "MULTIPLY"
    links.new(mix.outputs[0], damp_mix.inputs[0])
    links.new(controls["CTRL | Damp Amount"].outputs[0], damp_mix.inputs[1])

    ramp = new_node(nt, "ShaderNodeValToRGB", "Surface Tonal Range", "DESATURATED GREY MICRO-CONTRAST", (-30, 260))
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.20, 0.205, 0.20, 1)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.76, 0.755, 0.73, 1)
    links.new(damp_mix.outputs[0], ramp.inputs["Fac"])

    hue = new_node(nt, "ShaderNodeHueSaturation", "Grey Base Control", "BASE GREY CONTROL", (220, 260))
    hue.inputs["Saturation"].default_value = 0.0
    links.new(ramp.outputs["Color"], hue.inputs["Color"])
    links.new(controls["CTRL | Base Grey"].outputs[0], hue.inputs["Value"])

    rough_map = new_node(nt, "ShaderNodeMapRange", "Roughness Range", "DRY TO DAMP ROUGHNESS", (-10, -100))
    rough_map.inputs["From Min"].default_value = 0.0
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.94
    rough_map.inputs["To Max"].default_value = 0.30
    links.new(noise_large.outputs["Fac"], rough_map.inputs["Value"])

    gloss_adjust = new_node(nt, "ShaderNodeMath", "Gloss Control", "GLOSS AMOUNT CONTROL", (220, -100))
    gloss_adjust.operation = "MULTIPLY"
    links.new(rough_map.outputs["Result"], gloss_adjust.inputs[0])
    links.new(controls["CTRL | Gloss Amount"].outputs[0], gloss_adjust.inputs[1])

    height_mix = new_node(nt, "ShaderNodeMath", "Height Detail", "HEIGHT DETAIL", (-260, -390))
    height_mix.operation = "ADD"
    links.new(noise_fine.outputs["Fac"], height_mix.inputs[0])
    links.new(wave.outputs["Color"], height_mix.inputs[1])

    bump = new_node(nt, "ShaderNodeBump", "Physical Surface Relief", "MICRO RELIEF · KEEP SUBTLE", (470, -120))
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.045
    links.new(height_mix.outputs[0], bump.inputs["Height"])

    bsdf = new_node(nt, "ShaderNodeBsdfPrincipled", "Principled BSDF", "PRINCIPLED · ACV TWO-TONE", (720, 230))
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.72
    links.new(hue.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(gloss_adjust.outputs[0], bsdf.inputs["Roughness"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    out = new_node(nt, "ShaderNodeOutputMaterial", "Material Output", "SURFACE OUTPUT", (1020, 230))
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Keep all named controls visible and easy to locate.
    for n in nodes:
        n.select = False
    mat.use_fake_user = True
    return mat

def output_path():
    argv = sys.argv
    if "--" in argv:
        args = argv[argv.index("--")+1:]
        if args:
            return os.path.abspath(args[0])
    return os.path.abspath("acv_texture_kit.blend")

def main():
    # Remove default scene objects but leave the scene itself.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for name, tile, clod, damp, gloss, grey, desc in MATERIALS:
        build_material(name, tile, clod, damp, gloss, grey, desc)
    path = output_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("ACV Texture Kit saved:", path)
    print("Created", len(MATERIALS), "fake-user procedural materials.")

if __name__ == "__main__":
    main()
