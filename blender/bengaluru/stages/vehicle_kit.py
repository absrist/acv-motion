"""Low-poly Bengaluru vehicles built from ChatGPT's sprite sheet (Living Terrain, 2026-12-19).

User: "Get real reference images from GPT, ask it for assets like PNG files for Buildings, Cars, Bikes, use those
assets and build on it." ChatGPT drew each vehicle from the top and from the left side (transparent PNG, saved in
03 Storyboard/GPT References/Living Terrain/Assets). assets/cut_vehicle_sheet.py cut it into vehicles.json + a clean
atlas. Here each vehicle's side outline is extruded across its width into a low-poly body: the two flat sides carry
the side drawing, everything facing up or out carries the top drawing. White bodies are tinted (our traffic red), dark
glass and tyres stay dark. Blender only (bpy, bmesh); used by build_lpcity.py for the junction traffic.
"""
import os, json
import bpy, bmesh
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets", "vehicles")
# which drawings each traffic kind uses (traffic_sim kinds: 0 two-wheeler, 1 auto, 2 car, 3 bus, 4 truck)
VARIANTS = {0: [("scooter", 0.55), ("motorbike", 0.45)], 1: [("auto", 1.0)],
            2: [("hatchback", 0.45), ("sedan", 0.30), ("suv", 0.25)], 3: [("bus", 1.0)], 4: [("truck", 1.0)]}


def _srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def material(tint="#D8352A", name="ACV_vehicle_atlas", emit=0.15):
    """one material for every vehicle: the atlas, white parts multiplied by the tint, dark parts kept"""
    meta = json.load(open(os.path.join(ASSETS, "vehicles.json")))
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.35
    tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ASSETS, meta["atlas"]), check_existing=True)
    tex.interpolation = "Linear"; tex.extension = "CLIP"
    bw = N.new("ShaderNodeRGBToBW"); Lk.new(tex.outputs["Color"], bw.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 0.45; mr.inputs["From Max"].default_value = 0.80
    Lk.new(bw.outputs[0], mr.inputs["Value"])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    Lk.new(tex.outputs["Color"], mul.inputs["A"]); mul.inputs["B"].default_value = (*_srgb(tint), 1)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    Lk.new(mr.outputs["Result"], mix.inputs["Factor"]); Lk.new(tex.outputs["Color"], mix.inputs["A"]); Lk.new(mul.outputs["Result"], mix.inputs["B"])
    Lk.new(mix.outputs["Result"], p.inputs["Base Color"])
    if emit:
        Lk.new(mix.outputs["Result"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m


def build(name, scale=1.0, mat=None, coll=None):
    """the template mesh of one vehicle, front along +X, standing on z = 0, centred on its footprint"""
    meta = json.load(open(os.path.join(ASSETS, "vehicles.json"))); AW, AH = meta["size"]; v = meta["vehicles"][name]
    L, W, H = v["length"], v["width"], v["height"]
    sx, sy, sw, sh = v["side_px"]; tx, ty, tw, th = v["top_px"]
    poly = np.array(v["side_poly"], float)                       # x from the front (m), z up (m)
    xl = L / 2 - poly[:, 0]; zz = poly[:, 1]
    # keep a counter-clockwise outline in the (x, z) plane seen from +Y, so the +Y cap faces +Y
    area = 0.5 * np.sum(xl * np.roll(zz, -1) - np.roll(xl, -1) * zz)
    if area > 0: xl, zz = xl[::-1], zz[::-1]
    bm = bmesh.new()
    left = [bm.verts.new((x * scale, W / 2 * scale, z * scale)) for x, z in zip(xl, zz)]
    right = [bm.verts.new((x * scale, -W / 2 * scale, z * scale)) for x, z in zip(xl, zz)]
    n = len(left)
    capL = bm.faces.new(left); capR = bm.faces.new(right[::-1])
    for i in range(n):
        j = (i + 1) % n
        try: bm.faces.new((left[i], left[j], right[j], right[i]))
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    caps = {capL, capR}
    res = bmesh.ops.triangulate(bm, faces=list(caps), quad_method="BEAUTY", ngon_method="EAR_CLIP")
    cap_faces = set(res["faces"])
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        side = f in cap_faces or abs(f.normal.y) > 0.9
        for lp in f.loops:
            x, y, z = (c / scale for c in lp.vert.co)
            if side:     # the side drawing: front at the drawing's left edge, wheels at its bottom
                u_img = sx + (L / 2 - x) / L * sw; v_img = sy + sh - z / H * sh
            else:        # the top drawing: front at its top edge, the vehicle's left on its left
                u_img = tx + (W / 2 - y) / W * tw; v_img = ty + (L / 2 - x) / L * th
            lp[uv].uv = (min(max(u_img, sx if side else tx), (sx + sw) if side else (tx + tw)) / AW,
                         1 - min(max(v_img, sy if side else ty), (sy + sh) if side else (ty + th)) / AH)
    me = bpy.data.meshes.new("ACV_veh_" + name); bm.to_mesh(me); bm.free()
    for poly_ in me.polygons: poly_.use_smooth = False
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new("ACV_veh_" + name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = (0, 0, -5000); o.hide_render = True; o.hide_viewport = True
    return o, (L * scale, W * scale, H * scale)


def pick_variant(kind, vid):
    """a stable variant per vehicle id (same vehicle, same drawing, every frame)"""
    opts = VARIANTS[int(kind)]
    r = ((int(vid) * 2654435761) % 4294967296) / 4294967296.0
    acc = 0.0
    for nm, w in opts:
        acc += w
        if r < acc: return nm
    return opts[-1][0]


GPT_BLEND = os.path.join(ASSETS, "gpt_v1", "gpt_vehicles_v1.blend")


def build_gpt(name, scale=1.0, body_mat=None, coll=None):
    """ChatGPT's own low-poly 3D vehicle (assets/gpt_vehicles_build.py made gpt_vehicles_v1.blend from its Blender script):
    material slots body, glass, tyres, trim, lights; the body takes our traffic material, the rest keep ChatGPT's colours"""
    with bpy.data.libraries.load(GPT_BLEND, link=False) as (src, dst):
        dst.objects = ["GPT_veh_" + name]
    o = dst.objects[0]
    o.data = o.data.copy(); o.data.transform(Matrix.Scale(scale, 4))
    if body_mat is not None: o.data.materials[0] = body_mat
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = (0, 0, -5000); o.hide_render = True; o.hide_viewport = True
    d = o.dimensions
    return o, (d.x, d.y, d.z)
