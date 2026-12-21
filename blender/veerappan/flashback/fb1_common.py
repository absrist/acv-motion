"""Shared pieces for the Flashback 1 Blender scenes (village, dam, elephants), 2026-12-20, PC.

Everything here follows the film's one look (Frame Rules 2026-12-20 19:00): the ambulance road colours, warm light only
from the subject's own lamp, glow and gloss only on the subject, low-poly shapes with photo textures and tiny bevels.
    import fb1_common as C
    C.reset(); C.plane(...); C.box(...); C.scatter_trees(...); C.dusk_light(...); C.camera(...); C.finish(...)
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
VEER = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(VEER, "ambulance"))
import build_fb1_scenes as FB
import amb_vehicle as AV
import acv_megascans as ms
import acv_recolour as RC

FARM = os.path.join(VEER, "kidnap", "farm", "farm_v1.blend")
ROAD = os.path.join(VEER, "ambulance", "road", "road_v1.blend")
lin, solid, emit = AV.lin, AV.solid, AV.emit


def reset():
    ms.clear_scene()
    for b in list(bpy.data.objects): bpy.data.objects.remove(b)
    return bpy.context.scene


def col():
    return bpy.context.scene.collection


def append_materials(names, blend=ROAD):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.materials = [m for m in src.materials if m in names]
    return {m.name: m for m in dst.materials if m}


def uv_metres(ob):
    """box-projected UVs in metres, so a surface tiles at its real size"""
    me = ob.data
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0].data
    for p in me.polygons:
        ax = max(range(3), key=lambda k: abs(p.normal[k])); a, b = [k for k in range(3) if k != ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co[a] if ax != 2 else co[0], co[b])
    return ob


def plane(name, x0, x1, y0, y1, z, m_, nx=1, ny=1):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    uvl = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts: v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z))
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = ((lp.vert.co.x - x0) / (x1 - x0), (lp.vert.co.y - y0) / (y1 - y0))
    me = bpy.data.meshes.new(name); me.materials.append(m_); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col().objects.link(ob); return ob


def box(name, c, size, m_, rnd=0.02, rot_z=0.0, coll=None):
    ob = bpy.data.objects.new(name, AV._box_mesh(name, (0, 0, 0), size, [m_])); (coll or col()).objects.link(ob)
    ob.location = c; ob.rotation_euler.z = rot_z
    if rnd: AV._round(ob, rnd, 2)
    return ob


def cyl(name, p0, p1, r, m_, seg=16, r2=None):
    a, b = Vector(p0), Vector(p1); d = b - a
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    ob = FB.new_obj(name, bm, [m_], smooth=True)
    ob.location = (a + b) / 2; ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); FB.bevel(ob, min(r * 0.3, 0.01))
    return ob


def tree_protos():
    with bpy.data.libraries.load(FARM, link=False) as (src, dst):
        dst.collections = ["ACV_tree_protos"]
    TP = dst.collections[0]; col().children.link(TP)
    bpy.context.view_layer.layer_collection.children[TP.name].exclude = True
    return TP


def scatter(name, coll, x, y, kind, scale, rotz, z=None):
    """instance the protos of `coll` (sorted by name = index) on points; z = ground height per point"""
    pm = bpy.data.meshes.new(name + "_pts"); pm.vertices.add(len(x))
    zz = np.zeros_like(x) if z is None else np.asarray(z, np.float32)
    pm.vertices.foreach_set("co", np.stack([x, y, zz], -1).astype(np.float32).ravel())
    for an, at, val in (("kind", "INT", kind), ("scale", "FLOAT", scale), ("rot", "FLOAT", rotz)):
        pm.attributes.new(an, at, "POINT").data.foreach_set("value", np.asarray(val, np.int32 if at == "INT" else np.float32))
    ob = bpy.data.objects.new(name, pm); col().objects.link(ob)
    ng = bpy.data.node_groups.new("ACV_scatter_" + name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    GN = ng.nodes; GL = ng.links
    gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
    m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
    ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    na = {}
    for k_, t_ in (("scale", "FLOAT"), ("rot", "FLOAT"), ("kind", "INT")):
        na[k_] = GN.new("GeometryNodeInputNamedAttribute"); na[k_].data_type = t_; na[k_].inputs["Name"].default_value = k_
    cxyz = GN.new("ShaderNodeCombineXYZ")
    GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"]); GL.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True; GL.new(na["kind"].outputs["Attribute"], iop.inputs["Instance Index"])
    GL.new(na["rot"].outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
    GL.new(na["scale"].outputs["Attribute"], iop.inputs["Scale"]); GL.new(iop.outputs["Instances"], go.inputs[0])
    ob.modifiers.new("scatter", "NODES").node_group = ng
    return ob


def terrain(name, x0, x1, y0, y1, n, height_fn, m_):
    """a grid whose z = height_fn(x, y) (numpy arrays in, array out); UVs in metres"""
    xs = np.linspace(x0, x1, n[0] + 1); ys = np.linspace(y0, y1, n[1] + 1)
    X, Y = np.meshgrid(xs, ys); Z = height_fn(X, Y)
    me = bpy.data.meshes.new(name)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1)
    W = n[0] + 1
    faces = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(n[1]) for i in range(n[0])]
    me.from_pydata(verts.tolist(), [], faces); me.materials.append(m_)
    me.uv_layers.new(name="UVMap"); uv = me.uv_layers[0].data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co.x, co.y)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); col().objects.link(ob)
    return ob, (xs, ys, Z)


def ground_z(field, x, y):
    """bilinear height from terrain()'s (xs, ys, Z)"""
    xs, ys, Z = field
    fx = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001); fy = np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001)
    i, j = np.floor(fx).astype(int), np.floor(fy).astype(int); u, v = fx - i, fy - j
    return (Z[j, i] * (1 - u) * (1 - v) + Z[j, i + 1] * u * (1 - v) + Z[j + 1, i] * (1 - u) * v + Z[j + 1, i + 1] * u * v)


def light(kind="dusk", key_energy=None, key_rot=(35, 0, -120), world_strength=None, haze=None):
    """night = the ambulance road's light; dusk = the same colours, a brighter sky and a low soft key (blue hour)"""
    sc = bpy.context.scene
    e = key_energy if key_energy is not None else (0.9 if kind == "night" else 1.6)
    sd = bpy.data.lights.new("ACV_key", "SUN"); sd.energy = e; sd.color = RC.MOON; sd.angle = math.radians(40 if kind == "night" else 25)
    so = bpy.data.objects.new("ACV_key", sd); col().objects.link(so); so.rotation_euler = tuple(math.radians(a) for a in key_rot); so.visible_glossy = False
    w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.040, 0.070, 0.064, 1)
    bg.inputs["Strength"].default_value = world_strength if world_strength is not None else (0.18 if kind == "night" else 0.9)
    if haze:
        c, size, dens = haze
        hz = bpy.data.materials.new("ACV_beam_haze"); hz.use_nodes = True; N, L = hz.node_tree.nodes, hz.node_tree.links
        N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled")
        pv.inputs["Density"].default_value = dens; pv.inputs["Anisotropy"].default_value = 0.6; pv.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
        L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
        hb = box("ACV_beam_haze", c, size, hz, 0.0); hb.visible_shadow = False
    return so


def camera(name, loc, look, lens, focus=None, fstop=5.6, push=1.2, frames=96):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 6000
    cam = bpy.data.objects.new(name, cd); col().objects.link(cam); cam.location = loc
    cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = focus is not None
    if focus is not None: cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cd.dof.aperture_fstop = fstop
    fwd = (Vector(look) - Vector(loc)).normalized()
    cam.keyframe_insert("location", frame=1); cam.location = Vector(loc) + fwd * push; cam.keyframe_insert("location", frame=frames)
    try:
        for fc in cam.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    except Exception: pass
    cam.location = loc; sc.camera = cam; sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = 24
    return cam


# subtle gloss on every FB1 scene built from here on (user, 2026-12-21); FB1_GLOSS=0 gives the old matte supports
_rc_plain = RC.recolour
def _rc_gloss(*a, **k):
    k.setdefault("gloss", float(os.environ.get("FB1_GLOSS", "0.12")))
    return _rc_plain(*a, **k)
RC.recolour = _rc_gloss


def camera_move(name, loc0, loc1, look0, look1, lens, focus=None, fstop=4.0, frames=384, mid=None):
    """a motivated camera move (user, 2026-12-21: subtle pans, cinematic push, aerial looks): the camera eases from loc0 to
    loc1 (optionally through `mid` at the half-way frame) while it stays aimed at a target that eases from look0 to look1;
    focus is locked on `focus` (a point, kept still) for a soft, subtle depth blur. Bezier keys = gentle ease in and out."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 6000
    cam = bpy.data.objects.new(name, cd); col().objects.link(cam)
    tgt = bpy.data.objects.new(name + "_target", None); col().objects.link(tgt)
    keys = [(1, loc0, look0)] + ([(frames // 2, mid, [(a + b) / 2 for a, b in zip(look0, look1)])] if mid else []) + [(frames, loc1, look1)]
    for f, lo, lk in keys:
        cam.location = lo; cam.keyframe_insert("location", frame=f)
        tgt.location = lk; tgt.keyframe_insert("location", frame=f)
    tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    if focus is not None:
        fo = bpy.data.objects.new(name + "_focus", None); col().objects.link(fo); fo.location = focus
        cd.dof.use_dof = True; cd.dof.focus_object = fo; cd.dof.aperture_fstop = fstop
    sc.camera = cam; sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = 24; sc.frame_set(1)
    return cam


def animate_noise(rates, frames=384):
    """moving water/spray for real camera moves: every Noise texture in materials whose name starts with a key of `rates`
    goes 4D and its W runs 0 -> rate over the shot (keys every 48 frames, so the speed stays even between the ends)"""
    n_ = 0
    for m in bpy.data.materials:
        rate = next((r for k, r in rates.items() if m.name.startswith(k)), None)
        if rate is None or not m.use_nodes: continue
        for nd in m.node_tree.nodes:
            if nd.type != "TEX_NOISE": continue
            nd.noise_dimensions = "4D"
            for f in list(range(1, frames, 48)) + [frames]:
                nd.inputs["W"].default_value = rate * (f - 1) / (frames - 1); nd.inputs["W"].keyframe_insert("default_value", frame=f)
            nd.inputs["W"].default_value = 0.0; n_ += 1
    bpy.context.scene.frame_set(1)
    return n_


def fix_paths(log=print):
    """images appended from PC scenes carry S:/ACViO paths: point them at this machine's ACViO copy (Mac: ~/ACViO)"""
    if os.name == "nt": return 0
    root, n = os.path.expanduser("~/ACViO"), 0
    for im in bpy.data.images:
        fp = im.filepath.replace("\\", "/")
        if fp[:9].lower() in ("s:/acvio/", "//s/acvio"[:9]) or fp.lower().startswith("s:/acvio"):
            new = root + fp[8:]
            if os.path.exists(new): im.filepath = new; im.reload(); n += 1
            else: log("missing on this machine:", new)
    return n


def finish(outb, still=None, samples=96, exposure=1.0, log=print):
    log("image paths fixed", fix_paths(log))
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 32; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False; c.volume_step_rate = 4.0
    RES = tuple(int(v) for v in os.environ.get("FB1_RES", "1920x1080").split("x"))
    sc.render.resolution_x, sc.render.resolution_y = RES
    vs = sc.view_settings; vs.view_transform = "AgX"; vs.look = "AgX - Medium High Contrast"; vs.exposure = exposure
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"; sc.render.use_persistent_data = True
    os.makedirs(os.path.dirname(os.path.abspath(outb)), exist_ok=True)
    bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(outb), compress=True); log("SAVED", outb)
    if still:
        gdev = "METAL" if sys.platform == "darwin" else "OPTIX"                  # Mac or PC
        cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = gdev; cp.get_devices()
        for d in cp.devices: d.use = d.type == gdev
        c.device = "GPU" if os.environ.get("VEER_GPU", "1") == "1" else "CPU"
        sc.render.filepath = still; sc.render.image_settings.color_depth = "8"
        import time; t0 = time.time(); bpy.ops.render.render(write_still=True); log("RENDERED", still, "%.1f s" % (time.time() - t0))
