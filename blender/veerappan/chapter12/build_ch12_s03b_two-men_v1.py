"""CH12 S03B with people (PC, 27 Dec 2026), 2 pictures. User, 27 Dec: "I would suggest to use some in between"
  SHOT=IN     "2 men come out of the dark."  From behind, low at the roadside: 2 dark shapes pass the lens and walk to the lit van
  SHOT=LOOK   "They get in. They look around. And they go back."  From the van's front corner: nobody is seen climbing in; 2 shadows move on the lit curtains, the van sinks on its springs, then 2 dark shapes leave
The Mac's scene stays (build_ch12_s03_village-edge_v2.py, SHOT=S03B). In LOOK the 3 side windows are really cut out of the van's wall and get real cloth, so the shadows are real ones.
  blender -b <village-edge S03B .blend> -y --python build_ch12_s03b_two-men_v1.py -- <out.blend> <still.png> <samples> [w h] [frame,frame]"""
import bpy, bmesh, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3", "ambulance")]
import people3d as PP, walk3d as W, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); SHOT = os.environ.get("SHOT", "IN"); FRAMES = {"IN": 168, "LOOK": 216}[SHOT]; FR = [int(x) for x in (A[5] if len(A) > 5 else {"IN": "70", "LOOK": "50"}[SHOT]).split(",")]
E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[two men]", *a, flush=True); sc.frame_set(1); near = bpy.data.objects["ACV_ve_near"]; root = bpy.data.objects["ACV_ambulance"]
def gz(x, y): ok, p, _, _ = near.ray_cast(near.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (near.matrix_world @ p).z if ok else 0.0
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85)
def shown(f, a, b):      # he is in the picture from frame a to frame b only
    for o in f.children:
        for fr, h in ((0, True), (a, False), (b + 1, True)): o.hide_render = h; o.hide_viewport = h; o.keyframe_insert("hide_render", frame=fr); o.keyframe_insert("hide_viewport", frame=fr)
        for c in W.curves(o.animation_data.action):
            if c.data_path.startswith("hide"): [setattr(k, "interpolation", "CONSTANT") for k in c.keyframe_points]
def man(n, kind, h, a, b, frames, phase, speed=.80):
    f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, "gang_dark"); f.location = (*a, gz(*a) - .01); f.rotation_euler.z = math.atan2(-(b[0] - a[0]), b[1] - a[1]); W.walk(f, start=a, frames=frames, phase=phase, speed=speed, ground=gz); return f
def spring(keys, amp=.016, tilt=.35):      # keys = [(frame, +1 somebody steps in | -1 steps out)]: the body goes down (or up) and swings out
    z0 = root.location.z; y0 = root.rotation_euler.y
    for f in range(1, FRAMES + 1):
        s = 0.0
        for f0, sg in keys: t = (f - f0) / 24; s += sg * (1 - math.exp(-3.2 * t) * math.cos(9.5 * t)) if t > 0 else 0
        root.location.z = z0 - amp * s; root.rotation_euler.y = y0 - math.radians(tilt) * s; root.keyframe_insert("location", index=2, frame=f); root.keyframe_insert("rotation_euler", index=1, frame=f)
if SHOT == "IN":
    man("man_1", "gang-lungi", 1.68, (-1.35, -7.9), (-.55, -3.2), (1, FRAMES), .15); man("man_2", "gang-blanket", 1.71, (-.40, -9.1), (-.12, -3.9), (1, FRAMES), .62)
    dl = bpy.data.objects["ACV_lantern_domelight"].data; dl.animation_data_clear(); dl.energy = E("DOME", "46"); ln = next(n for m in bpy.data.materials if m.name == "ACV_ambulance_domelens" for n in m.node_tree.nodes if n.type == "EMISSION"); ln.id_data.animation_data_clear(); ln.inputs[1].default_value = 7
    MV.path(FRAMES, [(0, (-3.05, -9.35, .42), (-.05, -2.7, 1.32), (-.2, -4.4, 1.2), 0, 32), (1, (-2.25, -9.05, .66), (-.25, -2.7, 1.36), (-.2, -4.0, 1.2), 0, 34)], fstop=2.8, a=.16, clip=.02, even=1)
else:
    # ---- the 3 side windows of the wall that we see: cut, a rubber edge, cloth, a thin glass
    S_, FP, GP_ = .005561497326203209, 455, 667; WN = [(2.6 - (b + 440 - FP) * S_, 2.6 - (a + 440 - FP) * S_) for a, b in ((355, 509), (535, 694), (720, 873))]; Z = ((GP_ - 389) * S_, (GP_ - 286) * S_); rub = bpy.data.materials["ACV_ambulance_seal"]; body = bpy.data.objects["ACV_ambulance_body"]
    def outline(x0, x1, z0, z1, r, n=6): return [(cx + r * math.cos(t), cz + r * math.sin(t)) for cx, cz, t0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)) for t in np.radians(np.linspace(t0, t0 + 90, n))]
    bm = bmesh.new()
    for x0, x1 in WN:
        o_ = outline(x0, x1, Z[0], Z[1], .055); a, b = [bm.verts.new((x, -1.10, z)) for x, z in o_], [bm.verts.new((x, -.80, z)) for x, z in o_]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % len(a)], a[(i + 1) % len(a)])) for i in range(len(a))]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new("ACV_cut_windows"); bm.to_mesh(me); bm.free(); me.materials.append(rub); cut = bpy.data.objects.new("ACV_cut_windows", me); col.objects.link(cut); cut.parent = root; cut.hide_render = True; cut.display_type = "WIRE"
    m = body.modifiers.new("cut2", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.material_mode = "TRANSFER"
    while body.modifiers.find("cut2") > 2: body.modifiers.move(body.modifiers.find("cut2"), 2)
    cl = bpy.data.materials.new("ACV_curtain_lit"); cl.use_nodes = True; N, L = cl.node_tree.nodes, cl.node_tree.links; N.clear(); d = N.new("ShaderNodeBsdfDiffuse"); t = N.new("ShaderNodeBsdfTranslucent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .62; q = N.new("ShaderNodeOutputMaterial"); c_ = (.60, .54, .44, 1); d.inputs[0].default_value = c_; t.inputs[0].default_value = c_; L.new(d.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], q.inputs[0])
    wv = N.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 420; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .15; bp.inputs["Distance"].default_value = .0006; L.new(wv.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], d.inputs["Normal"]); L.new(bp.outputs[0], t.inputs["Normal"])
    gm = bpy.data.materials.new("ACV_window_glass"); gm.use_nodes = True; N, L = gm.node_tree.nodes, gm.node_tree.links; N.clear(); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.86, .90, .88, 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .06; fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.45; mx = N.new("ShaderNodeMixShader"); q = N.new("ShaderNodeOutputMaterial"); L.new(fr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], q.inputs[0])
    rn = random.Random(4)
    for i, (x0, x1) in enumerate(WN):
        nx, nz = 240, 14; ph = [rn.uniform(0, 6.28) for _ in range(4)]; bm = bmesh.new(); g = []
        for a in range(nx + 1):
            x = x0 - .02 + (x1 - x0 + .04) * a / nx; row = []
            for b in range(nz + 1): v_ = b / nz; z = Z[0] - .02 + (Z[1] - Z[0] + .04) * v_; w_ = x * 118 + .9 * math.sin(x * 23 + ph[0]) + .35 * (1 - v_) * math.sin(x * 9 + ph[1]); row.append(bm.verts.new((x, -.935 + (.0075 + .003 * math.sin(x * 14 + ph[2])) * (1.15 - .35 * v_) * math.sin(w_), z)))
            g.append(row)
        for a in range(nx):
            for b in range(nz): bm.faces.new((g[a][b], g[a + 1][b], g[a + 1][b + 1], g[a][b + 1])).smooth = True
        me = bpy.data.meshes.new("ACV_curtain"); bm.to_mesh(me); bm.free(); me.materials.append(cl); o = bpy.data.objects.new("ACV_curtain", me); col.objects.link(o); o.parent = root
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x, -.966, z)) for x, z in outline(x0 - .01, x1 + .01, Z[0] - .01, Z[1] + .01, .055)]); me = bpy.data.meshes.new("ACV_window_glass"); bm.to_mesh(me); bm.free(); me.materials.append(gm); o = bpy.data.objects.new("ACV_window_glass", me); col.objects.link(o); o.parent = root; o.visible_shadow = False; o.visible_diffuse = False
    # ---- the light: the same lamp, but small like a bulb, so a man's shadow has an edge
    lo = bpy.data.objects["ACV_lantern_domelight"]; dl = lo.data; dl.animation_data_clear(); dl.size, dl.size_y = E("LS", ".07"), E("LS", ".07"); dl.spread = math.pi; lo.location = (E("LX", "-1.25"), E("LY", ".45"), E("LZ", "2.29")); DOME = E("DOME", "46"); ln = next(n for m in bpy.data.materials if m.name == "ACV_ambulance_domelens" for n in m.node_tree.nodes if n.type == "EMISSION"); ln.id_data.animation_data_clear()
    for f, k in ((1, 1), (68, 1), (76, .5), (86, .85), (90, .85), (97, .5), (108, 1), (FRAMES, 1)): dl.energy = DOME * k; dl.keyframe_insert("energy", frame=f); ln.inputs[1].default_value = 7 * k; ln.inputs[1].keyframe_insert("default_value", frame=f)
    # ---- 2 men inside: only their shadows are seen
    def standing(kind):
        m = W.MEN[kind]; out = dict(bob=0, sway=0, yaw=0, arm=.2); full = {k: sum(W.lengths(m, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; low = min(m[k]["hip"][2] - (.050 + .994 * same) for k in "LR"); out["low"] = low; ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
        for k, dy in (("L", .030), ("R", -.025)):
            h0, k0, a0 = (np.array(m[k][j][1:]) for j in ("hip", "knee", "ankle")); h = h0 - [0, low]; a = np.array([h0[0] + dy, .050]); l1, l2 = (v * same / full[k] for v in W.lengths(m, k)); d = a - h; n = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); out[k] = dict(h=h, k=kn, a=a, thigh=ang(k0 - h0, kn - h), shin=ang(a0 - k0, a - kn), foot=-math.radians(0 - m[k]["pitch"]), size=same / full[k])
        return [out] * W.POSES
    def inside(n, kind, h, keys, last):
        """keys = [(frame, x along the van, y across, turn 0 = looks to the cab, bend forward)]"""
        f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, "gang_dark"); o = next(c for c in f.children if c.name.endswith("_body")); src = W.ready(kind, o.data, False); old = W.bones; W.bones = lambda k, st=None: standing(k)
        try: P = W.bake(kind, src, "bones", .0131)
        finally: W.bones = old
        me = src.copy(); me.vertices.foreach_set("co", P[0].ravel()); me.update(); o.data = me; f.parent = root; f.rotation_mode = "ZXY"
        for fr, x, y, tn, bend in keys: f.location = (x, y, .676); f.rotation_euler = (math.radians(-bend), 0, math.radians(tn - 90)); f.keyframe_insert("location", frame=fr); f.keyframe_insert("rotation_euler", frame=fr)
        for o in f.children: o.visible_camera = False
        shown(f, 1, last); return f
    inside("in_1", os.environ.get("M1", "gang-lungi"), 1.50, [(1, -1.72, -.60, 20, 5), (16, -1.66, -.62, 35, 6), (34, -1.60, -.62, -10, 8), (54, -1.62, -.62, -28, 7), (66, -1.74, -.60, 130, 6), (78, -2.2, -.45, 175, 6), (88, -2.7, -.30, 180, 4)], 88)      # he hardly bends: bent forward, head and shoulders melt into 1 shape that looks like long hair
    inside("in_2", os.environ.get("M2", "man-lungi"), 1.52, [(1, -1.12, -.60, 10, 5), (20, -1.03, -.62, -25, 6), (44, -.98, -.62, 55, 7), (64, -1.04, -.62, 20, 6), (76, -1.14, -.60, 165, 5), (92, -1.95, -.52, 178, 5), (106, -2.7, -.30, 180, 4)], 106)
    spring([(78, -1), (99, -1)])
    a = man("out_1", "gang-lungi", 1.68, (-.20, -2.95), (-.75, -12.0), (80, FRAMES), .20, .95); b = man("out_2", "gang-blanket", 1.71, (-.50, -2.95), (-1.60, -12.0), (100, FRAMES), .70, .95); shown(a, 81, FRAMES); shown(b, 101, FRAMES); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name.startswith(("ACV_van_oxy", "ACV_van_glassbottle", "ACV_van_bottle", "ACV_van_drip", "ACV_van_hook", "ACV_van_strap"))]      # the bottle's shadow on the cloth looked like an animal
    MV.path(FRAMES, [(0, (E("CX0", "6.1"), E("CY0", "2.5"), E("CZ0", ".95")), (-.05, E("LY0", "-1.35"), 1.42), (.63, -1.2, 1.7), 0, E("LENS0", "32")), (1, (E("CX1", "5.6"), E("CY1", "1.2"), E("CZ1", "1.10")), (-.35, E("LY1", "-2.35"), 1.40), (.2, -2.6, 1.5), 0, E("LENS1", "33"))], fstop=4.0, a=.16, clip=.02, even=1)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
if os.environ.get("BOX"): sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = (float(q) for q in os.environ["BOX"].split(","))
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
