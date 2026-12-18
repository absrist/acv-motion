"""Use the Library's Megascans in Blender, wired the same way every time (user's Library rule, 2026-12-18).

    import sys; sys.path.insert(0, "<...>/ACV-CLAUDE-Tools/motion/_kit"); import acv_megascans as ms
    ms.assets()                                        # {'Forest Boulder': 'model', 'Dry Mud Ground': 'surface', ...}
    rock = ms.add_model("Forest Boulder", (2, 3), rot_z=40)      # real size in metres, sits on z = 0, material wired
    tuft = ms.add_model("Dry Grass", (0, 1), variant="C", lod=1)  # plants: variant A-E, lod 0 (near) to 2 (far)
    ms.scatter("Dry Grass", 120, area=(-8, -3, 8, 15), avoid=[(2, 3, 0.8)])   # tufts on flat ground, seeded
    ms.apply_surface(ground, "Dry Fallen Leaves")      # tiles at its real scan size, from the object's size
    ms.apply_surface(patch, "River Bank Rocks", displace=True)   # true height (needs a dense mesh, e.g. a 512 grid)
    ms.world_hdri("kloofendal_48d_partly_cloudy_puresky_4k.hdr", sun_azimuth=225)  # Library sky, sun turned to 225 deg
    ms.setup_cycles(128, (1920, 1080)); ms.camera((0, -6, 1.3), (0, 3, 0.4), lens=32, fstop=4)

How the maps are used: BaseColor sRGB, the rest Non-Color. Normals are OpenGL style, which is Blender's own, so they go
straight into a Normal Map node (Unreal needs "Flip Green Channel" instead). Roughness map (not Gloss). AO, Cavity and
Specular are left out: Cycles makes its own shadows. Fuzz (moss) drives Sheen. One-value maps (roughness,
opacity, height, fuzz) are read from the red channel, because Fab packs Dry Grass's maps in red only. Plants: Opacity cuts the leaf shape,
Translucency lets light through. Surfaces repeat at their real scan size ("scanArea" in the json) and displace by the
scan's real depth ("height"). Licence: Fab Standard License (Personal tier); films and stills are fine, raw files never
leave the private Library. Check renders: megascans_check.py in this folder.
"""
import glob, json, math, os, random, sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acv_library as lib

MODELS = "06 3D/Megascans models (Fab, Standard License)"
SURFACES = "03 Textures/Megascans surfaces (Fab, Standard License)"
SKIES = "06 3D/HDRI skies (Poly Haven, CC0)"
_MESH, _MAT = {}, {}


def assets():
    out = {}
    for kind, rel in (("model", MODELS), ("surface", SURFACES)):
        for d in sorted(glob.glob(os.path.join(lib.path(rel), "*", ""))):
            out[os.path.basename(os.path.dirname(d))] = kind
    return out


def _folder(name):
    kind = assets().get(name)
    if not kind:
        raise KeyError(f"No Megascans asset called {name!r}; have: {', '.join(assets())}")
    return kind, lib.path(f"{MODELS if kind == 'model' else SURFACES}/{name}")


def info(name):
    """The scan's facts: kind, real size (m), depth (m) and the raw json."""
    kind, folder = _folder(name)
    js = glob.glob(os.path.join(folder, "*.json"))
    d = json.load(open(js[0])) if js else {}
    meta = {m.get("key"): m.get("value") for m in d.get("meta", []) if isinstance(m, dict)}
    num = lambda s: float(str(s).replace("m", "").strip())
    out = {"kind": kind, "folder": folder, "json": d}
    if "scanArea" in meta:
        out["size"] = tuple(num(v) for v in meta["scanArea"].replace(" m", "").split("x"))
    if "height" in meta:
        out["depth" if kind == "surface" else "height"] = num(meta["height"])
    for k in ("length", "width"):
        if k in meta:
            out[k] = num(meta[k])
    return out


def _maps(folder):
    """{'BaseColor': path, 'Normal': path, ...} for the 4K maps (billboard maps left out)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(folder, "*.jpg")) + glob.glob(os.path.join(folder, "*.exr"))):
        stem = os.path.splitext(os.path.basename(p))[0]
        if "_Billboard_" in stem or stem.startswith("_"):
            continue
        out[stem.split("_")[-1]] = p
    return out


def _colorspace(img, srgb):
    for cs in (("sRGB",) if srgb else ("Non-Color", "Raw", "Linear")):
        try:
            img.colorspace_settings.name = cs
            return
        except TypeError:
            pass


def _material(name, repeat=(1.0, 1.0), displace=False, strength=1.0):
    key = (name, round(repeat[0], 4), round(repeat[1], 4), displace, strength)
    if key in _MAT:
        return _MAT[key]
    meta = info(name)
    maps = _maps(meta["folder"])
    mat = bpy.data.materials.new(f"MS {name}")
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial"); out.location = (900, 0)
    bsdf = N("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    tc = N("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = N("ShaderNodeMapping"); mp.location = (-700, 0)
    mp.inputs["Scale"].default_value = (repeat[0], repeat[1], 1.0)
    L(tc.outputs["UV"], mp.inputs["Vector"])

    def tex(kind, y, srgb=False):
        if kind not in maps:
            return None
        n = N("ShaderNodeTexImage"); n.location = (-350, y); n.label = kind
        n.image = bpy.data.images.load(maps[kind], check_existing=True)
        _colorspace(n.image, srgb)
        L(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    def red(node):
        # One-value maps are read from the red channel: Fab's Dry Grass keeps its opacity, roughness, height etc.
        # in red only (green and blue empty), which Blender's colour-to-value step turned into ~21% (2026-12-18).
        # For the usual grey maps red is the same value, so this is safe for every scan.
        sep = N("ShaderNodeSeparateColor"); sep.location = (node.location.x + 280, node.location.y - 40)
        L(node.outputs["Color"], sep.inputs["Color"])
        return sep.outputs["Red"]

    base = tex("BaseColor", 400, srgb=True)
    L(base.outputs["Color"], bsdf.inputs["Base Color"])
    if (r := tex("Roughness", 120)):
        L(red(r), bsdf.inputs["Roughness"])
    if (n := tex("Normal", -160)):
        nm = N("ShaderNodeNormalMap"); nm.location = (0, -160)
        nm.inputs["Strength"].default_value = strength
        L(n.outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if (f := tex("Fuzz", -440)):
        L(red(f), bsdf.inputs["Sheen Weight"])
        bsdf.inputs["Sheen Roughness"].default_value = 0.6
    shader = bsdf.outputs["BSDF"]
    if (t := tex("Translucency", -720)):
        tint = N("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.location = (300, -560)
        tint.inputs["Factor"].default_value = 1.0
        L(base.outputs["Color"], tint.inputs["A"]); L(t.outputs["Color"], tint.inputs["B"])
        tb = N("ShaderNodeBsdfTranslucent"); tb.location = (500, -560)
        L(tint.outputs["Result"], tb.inputs["Color"])
        if "Normal" in maps:
            L(nm.outputs["Normal"], tb.inputs["Normal"])
        mix = N("ShaderNodeMixShader"); mix.location = (650, -200)
        mix.inputs["Fac"].default_value = 0.35
        L(shader, mix.inputs[1]); L(tb.outputs["BSDF"], mix.inputs[2]); shader = mix.outputs["Shader"]
    if (o := tex("Opacity", -1000)):
        cut = N("ShaderNodeMixShader"); cut.location = (750, 0)
        tr = N("ShaderNodeBsdfTransparent"); tr.location = (550, 200)
        L(red(o), cut.inputs["Fac"]); L(tr.outputs["BSDF"], cut.inputs[1]); L(shader, cut.inputs[2])
        shader = cut.outputs["Shader"]
    L(shader, out.inputs["Surface"])
    method = "BUMP"
    if displace and "Displacement" in maps and meta.get("depth"):
        d = tex("Displacement", -1280)
        dn = N("ShaderNodeDisplacement"); dn.location = (600, -900)
        dn.space = "WORLD"
        dn.inputs["Midlevel"].default_value = 0.5
        dn.inputs["Scale"].default_value = meta["depth"] * strength
        L(red(d), dn.inputs["Height"]); L(dn.outputs["Displacement"], out.inputs["Displacement"])
        method = "BOTH"
    for owner in (mat, getattr(mat, "cycles", None)):
        try:
            owner.displacement_method = method
            break
        except Exception:
            pass
    _MAT[key] = mat
    return mat


def _import_fbx(path):
    """Import once; later calls reuse the mesh (linked copies). Mesh baked to metres, Z up, origin at the bottom centre."""
    if path in _MESH:
        return _MESH[path]
    before = set(bpy.data.objects)
    if hasattr(bpy.ops.import_scene, "fbx"):
        bpy.ops.import_scene.fbx(filepath=path, use_image_search=False)
    else:
        bpy.ops.wm.fbx_import(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world.identity()
    if len(meshes) > 1:
        with bpy.context.temp_override(active_object=meshes[0], selected_objects=meshes,
                                       selected_editable_objects=meshes):
            bpy.ops.object.join()
    me = meshes[0].data
    xs, ys, zs = zip(*(v.co[:] for v in me.vertices))
    from mathutils import Matrix
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    me.materials.clear()
    me.name = os.path.splitext(os.path.basename(path))[0]
    for o in new:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    _MESH[path] = me
    return me


def add_model(name, location=(0, 0), rot_z=0.0, scale=1.0, variant=None, lod=0, sink=0.03, collection=None):
    """Place a Megascans model at its real size, standing on z = location[2] (default 0), sunk `sink` metres in."""
    kind, folder = _folder(name)
    fbxs = sorted(glob.glob(os.path.join(folder, "*.fbx")))
    if variant:
        fbxs = [f for f in fbxs if f"_Var{variant}_" in f]
    lods = [f for f in fbxs if f.endswith(f"_LOD{lod}.fbx")]
    fbx = (lods or [f for f in fbxs if f.endswith("_High.fbx")] or fbxs)[0]
    me = _import_fbx(fbx)
    if not me.materials:
        me.materials.append(_material(name))
    ob = bpy.data.objects.new(f"{name}{' ' + variant if variant else ''}", me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    x, y, z = (tuple(location) + (0.0,))[:3]
    ob.location = (x, y, z - sink * scale)
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    ob.scale = (scale,) * 3
    return ob


def scatter(name, count, area, variants="ABCDE", lod=0, seed=1, scale=(0.8, 1.25), avoid=(), collection=None):
    """`count` copies on flat ground inside area=(x0, y0, x1, y1), none within r of avoid=[(x, y, r), ...]."""
    rnd, out = random.Random(seed), []
    tries = 0
    while len(out) < count and tries < count * 50:
        tries += 1
        x, y = rnd.uniform(area[0], area[2]), rnd.uniform(area[1], area[3])
        if any((x - ax) ** 2 + (y - ay) ** 2 < r * r for ax, ay, r in avoid):
            continue
        out.append(add_model(name, (x, y), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(*scale),
                             variant=rnd.choice(variants) if variants else None, lod=lod, sink=0.01,
                             collection=collection))
    return out


def apply_surface(ob, name, displace=False, strength=1.0, metres=None):
    """Give a mesh a Megascans surface at real scale. `metres` = the size its UV square covers (default: the object's
    own size, right for planes and grids). displace=True uses the scan's real depth: give it a dense mesh."""
    size = info(name).get("size", (2.0, 2.0))
    mx, my = metres or (ob.dimensions.x or 1.0, ob.dimensions.y or 1.0)
    mat = _material(name, (mx / size[0], my / size[1]), displace, strength)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return mat


def world_hdri(file="kloofendal_48d_partly_cloudy_puresky_4k.hdr", strength=1.0, sun_azimuth=None):
    """A Library sky as the world. sun_azimuth (degrees, 0 = +X, 90 = +Y) turns the sky so its sun shines from there."""
    import numpy as np
    img = bpy.data.images.load(lib.path(f"{SKIES}/{file}"), check_existing=True)
    w = bpy.data.worlds.new(f"Sky {file}")
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = img
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    for a, b in ((tc.outputs["Generated"], mp.inputs["Vector"]), (mp.outputs["Vector"], env.inputs["Vector"]),
                 (env.outputs["Color"], bg.inputs["Color"]), (bg.outputs["Background"], out.inputs["Surface"])):
        nt.links.new(a, b)
    sun = None
    if sun_azimuth is not None:
        W, H = img.size
        px = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(px)
        px = px.reshape(H, W, 4)
        lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
        row, col = np.unravel_index(int(np.argmax(lum)), lum.shape)
        az_img = (0.5 - (col + 0.5) / W) * 2 * math.pi        # Cycles: u = 0.5 - atan2(y, x) / 2pi
        mp.inputs["Rotation"].default_value[2] = az_img - math.radians(sun_azimuth)
        sun = {"azimuth_in_image": round(math.degrees(az_img), 1),
               "elevation": round(((row + 0.5) / H - 0.5) * 180, 1)}
    bpy.context.scene.world = w
    return sun


def setup_cycles(samples=128, res=(1920, 1080), look="Medium High Contrast"):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cp = bpy.context.preferences.addons["cycles"].preferences
    gpu = "METAL" if sys.platform == "darwin" else "OPTIX"
    try:
        cp.compute_device_type = gpu
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type == gpu
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    for lk in (f"AgX - {look}", look):
        try:
            sc.view_settings.look = lk
            break
        except TypeError:
            pass


def camera(location, target, lens=35, fstop=None):
    from mathutils import Vector
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = (Vector(target) - Vector(location)).length
    bpy.context.scene.camera = cam
    return cam


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    _MESH.clear(); _MAT.clear()
