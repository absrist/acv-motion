"""Veerappan CH10: wide shots from ONE still, the matte-painting way (camera projection).

User, 2026-12-19: "For wider shots like showing the ariel view, you can use the picture and show motion graphics on it
(But first check if it looks good). Find better ideas to avoid spending huge time".

  (GPU by default since 2026-12-19 17:05; VEER_CPU=1 for the CPU)
  still: blender -b plates_v2/<P>.blend -t 14 --python proj_still.py -- still <out_dir> [samples] [max_px] [from] [to] [tag] [over]
      (from/to/tag: one still for part of the move, written as proj_<tag>.exr; a long move gets two, a and b, each
      sharper on its own half; over = projector pixels per shot pixel, 1.4 by default)
      renders one big frame from a projector camera that stands where the shot's camera is half-way through its move
      and sees everything the shot's camera sees from frame 1 to the end (wider lens + lens shift), with no depth of
      field and no compositor haze, as linear EXR (proj.exr) + proj.json (the projector camera).
  shot:  blender -b plates_v2/<P>.blend -t 14 --python proj_still.py -- shot <out_dir> <frames|all> [samples]
      hides trees, towns, roads, lamps and cloud shadows, paints proj.exr back onto the terrain (emission, so the light
      and shadows are the still's own), and renders the shot's own camera path with its depth of field, then the
      plate's compositor haze from the new camera's mist pass, as 16-bit PNG f_####.png like render_plate.py.
      Parts of the frame the projector did not cover show magenta (look at the frames).

Why it is close to the real render: at 20-75 km the trees and roofs are 1-3 px tall, so flattening them onto the
ground moves them < 1 px; the terrain itself keeps its true 3D shape, so hills keep their real parallax.
"""
import bpy, json, math, os, sys, time
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
MODE = argv[0]; OUT = os.path.abspath(argv[1]); os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene
NF = scn.frame_end
shot_cam = scn.camera
t0 = time.time()


def log(*a):
    print("[proj]", *a, flush=True)


def cpu_setup(samples, adaptive=True, denoise=True):
    """GPU (OptiX on the PC, Metal on the Mac) unless VEER_CPU=1 (user, 2026-12-19 17:05: "Instead of CPU, use GPU for blender")"""
    c = scn.cycles
    c.samples = samples; c.use_adaptive_sampling = adaptive; c.adaptive_threshold = 0.02
    if os.environ.get("VEER_CPU") == "1":
        c.device = "CPU"
    else:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        kind = "METAL" if sys.platform == "darwin" else "OPTIX"
        prefs.compute_device_type = kind; prefs.get_devices()
        for dv in prefs.devices:
            dv.use = dv.type == kind
        c.device = "GPU"
        if hasattr(c, "denoising_use_gpu"):
            c.denoising_use_gpu = True
        log("device", kind, [dv.name for dv in prefs.devices if dv.use])
    c.use_denoising = denoise
    if denoise:
        c.denoiser = "OPENIMAGEDENOISE"
    scn.render.use_persistent_data = True


if MODE == "still":
    SAMPLES = int(argv[2]) if len(argv) > 2 else 64
    MAXPX = int(argv[3]) if len(argv) > 3 else 6400
    FA = int(argv[4]) if len(argv) > 4 else 1; FB = int(argv[5]) if len(argv) > 5 else NF
    TAG = argv[6] if len(argv) > 6 and argv[6] != "-" else ""; OVER = float(argv[7]) if len(argv) > 7 else 1.4
    STEM = "proj_" + TAG if TAG else "proj"
    rx, ry = scn.render.resolution_x, scn.render.resolution_y
    ter = bpy.data.objects["ACV_terrain"]
    log("objects:", ", ".join(sorted("%s(%s)" % (o.name, o.type) for o in scn.objects if not o.name.startswith(("t", "p", "h")) or o.name.startswith("ACV")))[:1500])
    pts = []
    for f in list(range(FA, FB + 1, max(1, (FB - FA) // 40))) + [FB]:
        scn.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        te = ter.evaluated_get(dg); TW = te.matrix_world.copy(); TI = TW.inverted()
        M = shot_cam.matrix_world.copy(); cd = shot_cam.data
        sw = cd.sensor_width; L = cd.lens; o = M.translation
        for iu in range(13):
            for iv in range(9):
                u = iu / 12; v = iv / 8
                x = (u - 0.5 + cd.shift_x) * sw; y = ((v - 0.5) * ry / rx + cd.shift_y) * sw
                d = (M.to_3x3() @ Vector((x, y, -L))).normalized()
                hit, loc, *_ = te.ray_cast(TI @ o, (TI.to_3x3() @ d).normalized())
                if hit:
                    pts.append(TW @ loc)
                else:
                    log("frame", f, "ray", iu, iv, "MISSED (sky?)")
    fm = (FA + FB) // 2; scn.frame_set(fm)
    Mp = shot_cam.matrix_world.copy(); Minv = Mp.inverted()
    tx = []; ty = []
    for p in pts:
        q = Minv @ p
        tx.append(q.x / -q.z); ty.append(q.y / -q.z)
    m = 0.03
    hw = (max(tx) - min(tx)) / 2 / (1 - m); hh = (max(ty) - min(ty)) / 2 / (1 - m)
    cx = (max(tx) + min(tx)) / 2; cy = (max(ty) + min(ty)) / 2
    shot_hw = (shot_cam.data.sensor_width / 2) / shot_cam.data.lens          # the shot's own half-width, mid frame
    # enough pixels that the closest frame of the move still gets >= 1.25 projector px per shot px
    px = min(MAXPX, max(3840, int(math.ceil(1920 * (hw / shot_hw) * OVER / 16) * 16)))
    asp = max(0.40, min(1.0, hh / hw))
    PX, PY = px, int(round(px * asp / 2) * 2)
    hh = hw * PY / PX if hh <= hw * PY / PX else hh
    if hh > hw * PY / PX:                                   # taller than the cap: widen instead
        hw = hh * PX / PY
    sw = 36.0; L = (sw / 2) / hw
    pcd = bpy.data.cameras.new("proj_cam"); pcd.sensor_width = sw; pcd.sensor_fit = "HORIZONTAL"; pcd.lens = L
    pcd.shift_x = cx * L / sw; pcd.shift_y = cy * L / sw
    pcd.clip_start = shot_cam.data.clip_start; pcd.clip_end = shot_cam.data.clip_end * 2
    pcd.dof.use_dof = False
    pc = bpy.data.objects.new("ACV_proj_cam", pcd); scn.collection.objects.link(pc); pc.matrix_world = Mp
    scn.camera = pc
    scn.render.resolution_x = PX; scn.render.resolution_y = PY; scn.render.resolution_percentage = 100
    try:
        scn.render.use_compositing = False                  # no haze in the still: the shot render adds it per frame
    except Exception as e_:
        log("compositing switch:", repr(e_))
    cpu_setup(SAMPLES)
    im = scn.render.image_settings
    im.file_format = "OPEN_EXR"; im.color_depth = "16"; im.exr_codec = "ZIP"; im.color_mode = "RGB"
    scn.render.filepath = os.path.join(OUT, STEM + ".exr")
    info = dict(frame_mid=fm, f_from=FA, f_to=FB, tag=TAG, over=OVER, lens=L, sensor=sw, shift_x=pcd.shift_x, shift_y=pcd.shift_y, res=[PX, PY],
                matrix=[list(r) for r in Mp], shot_hw=shot_hw, proj_hw=hw, points=len(pts), samples=SAMPLES)
    json.dump(info, open(os.path.join(OUT, STEM + ".json"), "w"), indent=1)
    log("projector: frame", fm, "lens %.2f mm" % L, "shift %.3f %.3f" % (pcd.shift_x, pcd.shift_y), "res", PX, "x", PY,
        "covers %.2fx the shot width" % (hw / shot_hw), "from", len(pts), "ground points")
    bpy.ops.render.render(write_still=True)
    log("STILL DONE %.0f s" % (time.time() - t0))

elif MODE == "cams":
    # the shot camera per frame (world matrix, lens, shift, focus) + the scene scale, for overlays pinned to the ground
    # (clouds, mist, labels) in post: cams.json next to proj.json
    rows = []
    for f in range(1, NF + 1):
        scn.frame_set(f)
        M = shot_cam.matrix_world; cd = shot_cam.data
        fd = (cd.dof.focus_object.matrix_world.translation - M.translation).length if cd.dof.focus_object else cd.dof.focus_distance
        rows.append(dict(f=f, m=[list(r) for r in M], lens=cd.lens, sx=cd.shift_x, sy=cd.shift_y, fd=fd))
    ter = bpy.data.objects["ACV_terrain"]
    bb = [ter.matrix_world @ Vector(c) for c in ter.bound_box]
    suns = [o for o in scn.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    sun = list((suns[0].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()) if suns else None   # towards the sun
    json.dump(dict(sun=sun, sensor=shot_cam.data.sensor_width, res=[scn.render.resolution_x, scn.render.resolution_y],
                   fstop=shot_cam.data.dof.aperture_fstop, use_dof=shot_cam.data.dof.use_dof,
                   terrain_min=[min(v[i] for v in bb) for i in range(3)], terrain_max=[max(v[i] for v in bb) for i in range(3)],
                   frames=rows), open(os.path.join(OUT, "cams.json"), "w"))
    log("CAMS DONE", NF, "frames %.0f s" % (time.time() - t0))

elif MODE == "shot":
    FR = argv[2]; SAMPLES = int(argv[3]) if len(argv) > 3 else 32
    import glob
    js = sorted(glob.glob(os.path.join(OUT, "proj_*.json"))) or [os.path.join(OUT, "proj.json")]
    PJ = sorted(((json.load(open(j)), j[:-5] + ".exr") for j in js), key=lambda t: t[0]["frame_mid"])
    SPL = []                                                   # (split frame, half width) between projector k-1 and k
    for k in range(1, len(PJ)):
        A, B = PJ[k - 1][0], PJ[k][0]
        if "f_to" in A and "f_from" in B and A["f_to"] > B["f_from"]:
            SPL.append(((A["f_to"] + B["f_from"]) / 2, max(8.0, (A["f_to"] - B["f_from"]) / 2)))
        else:
            SPL.append(((A["frame_mid"] + B["frame_mid"]) / 2, 20.0))
    log("projectors:", [(os.path.basename(e), d["frame_mid"], d["res"]) for d, e in PJ], "splits", SPL)
    keep = {"ACV_terrain"} | {o.name for o in scn.objects if "table" in o.name.lower() and o.type == "MESH"}
    log("projection onto:", sorted(keep))
    for ob in scn.objects:
        if ob.type in ("MESH", "CURVE", "POINTCLOUD", "VOLUME", "CURVES", "LIGHT", "META", "FONT", "SURFACE") and ob.name not in keep:
            ob.hide_render = True
    ter = bpy.data.objects["ACV_terrain"]
    for md in ter.modifiers:
        log("terrain modifier", md.name, md.type, "(kept)")
    IM = [bpy.data.images.load(e) for d, e in PJ]
    for im_ in IM:
        log("projector image", im_.name, im_.size[:], "colour space", im_.colorspace_settings.name)
    done_m = set(); MATS = []
    for slot in [s_ for o_ in keep for s_ in bpy.data.objects[o_].material_slots]:
        if slot.material and slot.material.name in done_m:
            continue
        if slot.material:
            done_m.add(slot.material.name)
        mt = slot.material
        if not mt or not mt.use_nodes:
            continue
        N = mt.node_tree.nodes; Lk = mt.node_tree.links
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        for l_ in list(out.inputs["Surface"].links):
            Lk.remove(l_)
        geo = N.new("ShaderNodeNewGeometry")

        def proj_tex(info, img):
            Minv = Matrix(info["matrix"]).inverted()
            L = info["lens"]; sw = info["sensor"]; PX, PY = info["res"]; sx, sy = info["shift_x"], info["shift_y"]
            rows = []
            for i in range(3):
                r = Minv[i]
                dp = N.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = (r[0], r[1], r[2])
                Lk.new(geo.outputs["Position"], dp.inputs[0])
                ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = r[3]
                Lk.new(dp.outputs["Value"], ad.inputs[0]); rows.append(ad)
            nz = N.new("ShaderNodeMath"); nz.operation = "MULTIPLY"; nz.inputs[1].default_value = -1.0; Lk.new(rows[2].outputs[0], nz.inputs[0])

            def uv(row, scale, shift):
                dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; Lk.new(row.outputs[0], dv.inputs[0]); Lk.new(nz.outputs[0], dv.inputs[1])
                ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; Lk.new(dv.outputs[0], ma.inputs[0])
                ma.inputs[1].default_value = scale; ma.inputs[2].default_value = 0.5 - shift
                return ma
            u = uv(rows[0], L / sw, sx)
            v = uv(rows[1], L / sw * PX / PY, sy * PX / PY)
            cmb = N.new("ShaderNodeCombineXYZ"); Lk.new(u.outputs[0], cmb.inputs[0]); Lk.new(v.outputs[0], cmb.inputs[1])
            tex = N.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "CLIP"; tex.interpolation = "Linear"
            Lk.new(cmb.outputs[0], tex.inputs["Vector"])
            return tex
        t0_ = proj_tex(PJ[0][0], IM[0]); col = t0_.outputs["Color"]; alp = t0_.outputs["Alpha"]
        for k in range(1, len(PJ)):
            tk = proj_tex(PJ[k][0], IM[k])
            wv = N.new("ShaderNodeValue"); wv.name = "ACV_w_%d" % k; wv.outputs[0].default_value = 0.0
            m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; Lk.new(wv.outputs[0], m1.inputs[0]); Lk.new(tk.outputs["Alpha"], m1.inputs[1])
            s1 = N.new("ShaderNodeMath"); s1.operation = "SUBTRACT"; s1.inputs[0].default_value = 1.0; Lk.new(alp, s1.inputs[1])
            fa = N.new("ShaderNodeMath"); fa.operation = "ADD"; fa.use_clamp = True; Lk.new(m1.outputs[0], fa.inputs[0]); Lk.new(s1.outputs[0], fa.inputs[1])
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; Lk.new(fa.outputs[0], mx.inputs[0]); Lk.new(col, mx.inputs[6]); Lk.new(tk.outputs["Color"], mx.inputs[7])
            am = N.new("ShaderNodeMath"); am.operation = "MAXIMUM"; Lk.new(alp, am.inputs[0]); Lk.new(tk.outputs["Alpha"], am.inputs[1])
            col = mx.outputs[2]; alp = am.outputs[0]
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (1.0, 0.0, 1.0, 1.0)
        Lk.new(alp, mix.inputs[0]); Lk.new(col, mix.inputs[7])
        em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
        Lk.new(mix.outputs[2], em.inputs["Color"]); Lk.new(em.outputs[0], out.inputs["Surface"])
        MATS.append(mt)
        log("material", mt.name, "-> projection x", len(PJ))

    def set_weights(f):
        for k, (sp, hw_) in enumerate(SPL, 1):
            x = min(1.0, max(0.0, (f - (sp - hw_)) / (2 * hw_))); w = x * x * (3 - 2 * x)
            for mt in MATS:
                mt.node_tree.nodes["ACV_w_%d" % k].outputs[0].default_value = w
    c = scn.cycles
    cpu_setup(SAMPLES, adaptive=False, denoise=False)
    c.max_bounces = 0; c.diffuse_bounces = 0; c.glossy_bounces = 0; c.transmission_bounces = 0; c.transparent_max_bounces = 0
    c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
    scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"; scn.render.image_settings.color_mode = "RGB"
    frames = list(range(1, NF + 1)) if FR == "all" else [int(x) for x in FR.split(",")]
    for f in frames:
        fp = os.path.join(OUT, "f_%04d.png" % f)
        if os.path.exists(fp) and os.path.getsize(fp) > 0:
            continue
        t1 = time.time()
        scn.frame_set(f); set_weights(f); scn.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        log("FRAME", f, "%.1f s" % (time.time() - t1))
    log("SHOT DONE %.0f s" % (time.time() - t0))
