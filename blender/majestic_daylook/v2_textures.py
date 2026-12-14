"""Majestic v2: real surface textures (Poly Haven, CC0) layered onto the day-look materials.

The day-look colours stay as they are: each texture only adds light/dark detail
(multiplied in, normalised to its own average brightness), a little bump and some
roughness variation. Box projection in object space, so no UVs are needed.
Re-running replaces the earlier texture nodes (they are labelled ACVTEX).

Run inside Blender:  exec(open(path).read()); apply_textures()
"""
import os
import bpy
import numpy as np

TEX = os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures")

# material: (texture id, tile size in metres, colour strength, bump strength, second tile size or None,
#            contrast (power on the detail), height of the dark band at the foot of walls in m or 0)
PLAN = {
    "ACV_building":        ("plastered_wall_02", 7.0, 0.85, 0.25, 31.0, 3.0, 3.5),
    "ACV_building_accent": ("concrete_wall_008", 5.0, 0.85, 0.25, 29.0, 2.5, 3.5),   # Majestic bus stand
    "ACV_road_main":       ("asphalt_02",        4.0, 0.80, 0.20, 27.0, 2.0, 0),
    "ACV_road_minor":      ("asphalt_02",        4.0, 0.75, 0.20, 27.0, 2.0, 0),
    "ACV_path":            ("concrete_floor_worn_001", 3.0, 0.70, 0.10, None, 2.0, 0),
    "ACV_ground":          ("gravelly_sand",     9.0, 0.50, 0.15, 53.0, 1.0, 0),
    "ACV_rail_bed":        ("gravelly_sand",     3.0, 0.60, 0.25, None, 1.2, 0),
    "ACV_green":           ("gravelly_sand",     9.0, 0.35, 0.10, None, 1.0, 0),
}


def _img(name):
    path = os.path.join(TEX, name)
    img = bpy.data.images.get(name) or bpy.data.images.load(path, check_existing=True)
    return img


def _mean_lum(img):
    if "acv_mean_lin" in img:
        return img["acv_mean_lin"]
    px = np.empty(len(img.pixels), dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)[:, :3]
    # .pixels are sRGB-encoded; the shader sees linear values, so average in linear
    px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
    m = float((px @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).mean())
    img["acv_mean_lin"] = m
    return m


def _texture(nt, img, size, coord, x, y, non_color=False):
    mp = nt.nodes.new("ShaderNodeMapping"); mp.label = "ACVTEX"; mp.location = (x, y)
    mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1 / size)
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.label = "ACVTEX"; t.location = (x + 200, y)
    t.image = img
    t.projection = "BOX"; t.projection_blend = 0.25
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    return t


def _remove(nt, bsdf):
    """Take out an earlier texture layer and put the original colour and normal links back."""
    tex = [n for n in nt.nodes if n.label == "ACVTEX"]
    if not tex:
        return
    base_src = norm_src = None
    for n in tex:
        if n.bl_idname == "ShaderNodeMix":
            for s in n.inputs:
                if s.name == "A" and s.is_linked and s.links[0].from_node.label != "ACVTEX":
                    base_src = s.links[0].from_socket
        if n.bl_idname == "ShaderNodeBump" and n.inputs["Normal"].is_linked:
            norm_src = n.inputs["Normal"].links[0].from_socket
    rgb = next((n for n in tex if n.bl_idname == "ShaderNodeRGB"), None)
    plain = tuple(rgb.outputs[0].default_value) if rgb else None
    for n in tex:
        nt.nodes.remove(n)
    if base_src is not None:
        nt.links.new(base_src, bsdf.inputs["Base Color"])
    elif plain:
        bsdf.inputs["Base Color"].default_value = plain
    if norm_src is not None:
        nt.links.new(norm_src, bsdf.inputs["Normal"])


def _add(mat, tex_id, size, strength, bump, size2, contrast=1.0, foot=0.0):
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    _remove(nt, bsdf)
    base_in = bsdf.inputs["Base Color"]
    if not base_in.is_linked:
        rgb = nt.nodes.new("ShaderNodeRGB"); rgb.label = "ACVTEX"
        rgb.outputs[0].default_value = base_in.default_value
        nt.links.new(rgb.outputs[0], base_in)
    base_src = base_in.links[0].from_socket
    norm_src = bsdf.inputs["Normal"].links[0].from_socket if bsdf.inputs["Normal"].is_linked else None

    diff = _img(f"{tex_id}_diff_2k.jpg")
    mean = _mean_lum(diff)
    x0, y0 = bsdf.location.x - 900, bsdf.location.y - 500
    coord = nt.nodes.new("ShaderNodeTexCoord"); coord.label = "ACVTEX"; coord.location = (x0 - 200, y0)

    t1 = _texture(nt, diff, size, coord, x0, y0)
    bw = nt.nodes.new("ShaderNodeRGBToBW"); bw.label = "ACVTEX"; bw.location = (x0 + 480, y0)
    nt.links.new(t1.outputs["Color"], bw.inputs["Color"])
    lum = bw.outputs["Val"]
    if size2:
        # a second, much larger sample breaks up the repeat at a distance
        t2 = _texture(nt, diff, size2, coord, x0, y0 - 300)
        bw2 = nt.nodes.new("ShaderNodeRGBToBW"); bw2.label = "ACVTEX"; bw2.location = (x0 + 480, y0 - 300)
        nt.links.new(t2.outputs["Color"], bw2.inputs["Color"])
        avg = nt.nodes.new("ShaderNodeMath"); avg.label = "ACVTEX"; avg.operation = "MULTIPLY"
        avg.location = (x0 + 620, y0 - 150)
        # detail = lum1 * lum2 / mean  (both around the mean)
        nt.links.new(bw.outputs["Val"], avg.inputs[0]); nt.links.new(bw2.outputs["Val"], avg.inputs[1])
        div = nt.nodes.new("ShaderNodeMath"); div.label = "ACVTEX"; div.operation = "DIVIDE"
        div.location = (x0 + 760, y0 - 150)
        nt.links.new(avg.outputs[0], div.inputs[0]); div.inputs[1].default_value = mean
        lum = div.outputs[0]
    norm = nt.nodes.new("ShaderNodeMath"); norm.label = "ACVTEX"; norm.operation = "DIVIDE"
    norm.location = (x0 + 900, y0); norm.use_clamp = False
    nt.links.new(lum, norm.inputs[0]); norm.inputs[1].default_value = mean

    detail = norm.outputs[0]
    if contrast != 1.0:
        pw = nt.nodes.new("ShaderNodeMath"); pw.label = "ACVTEX"; pw.operation = "POWER"
        pw.location = (x0 + 950, y0 + 100)
        nt.links.new(detail, pw.inputs[0]); pw.inputs[1].default_value = contrast
        detail = pw.outputs[0]
    if foot:
        # weathering: walls darken towards the street
        sz = nt.nodes.new("ShaderNodeSeparateXYZ"); sz.label = "ACVTEX"; sz.location = (x0 + 700, y0 + 350)
        nt.links.new(coord.outputs["Object"], sz.inputs[0])
        fr = nt.nodes.new("ShaderNodeMapRange"); fr.label = "ACVTEX"; fr.location = (x0 + 850, y0 + 350)
        fr.inputs["From Min"].default_value = 0.0; fr.inputs["From Max"].default_value = foot
        fr.inputs["To Min"].default_value = 0.72; fr.inputs["To Max"].default_value = 1.0
        nt.links.new(sz.outputs["Z"], fr.inputs["Value"])
        fm = nt.nodes.new("ShaderNodeMath"); fm.label = "ACVTEX"; fm.operation = "MULTIPLY"
        fm.location = (x0 + 1000, y0 + 300)
        nt.links.new(detail, fm.inputs[0]); nt.links.new(fr.outputs[0], fm.inputs[1])
        detail = fm.outputs[0]
    mix = nt.nodes.new("ShaderNodeMix"); mix.label = "ACVTEX"; mix.location = (x0 + 1050, y0 + 200)
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.clamp_result = True
    mix.inputs["Factor"].default_value = strength
    nt.links.new(base_src, mix.inputs["A"])
    nt.links.new(detail, mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], base_in)

    bp = nt.nodes.new("ShaderNodeBump"); bp.label = "ACVTEX"; bp.location = (x0 + 1050, y0 - 200)
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(lum, bp.inputs["Height"])
    if norm_src:
        nt.links.new(norm_src, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    if not bsdf.inputs["Roughness"].is_linked:
        rimg = _img(f"{tex_id}_rough_2k.jpg")
        tr = _texture(nt, rimg, size, coord, x0, y0 - 600, non_color=True)
        rr = nt.nodes.new("ShaderNodeMapRange"); rr.label = "ACVTEX"; rr.location = (x0 + 480, y0 - 600)
        r0 = bsdf.inputs["Roughness"].default_value
        rr.inputs["To Min"].default_value = max(0.0, r0 - 0.15)
        rr.inputs["To Max"].default_value = min(1.0, r0 + 0.1)
        nt.links.new(tr.outputs["Color"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    return mean


def apply_textures():
    done = {}
    for mname, args in PLAN.items():
        m = bpy.data.materials.get(mname)
        if m and m.use_nodes:
            done[mname] = round(_add(m, *args), 3)
    return done
