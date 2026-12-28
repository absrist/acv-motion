"""CH08 S03, the 5 men on the road, 30 July 2000 (PC, 28 Dec 2026), 2 shots. The voice: "5 men step out. They're going to sleep in the new house, across the road. They never get there. Men come out of the dark, with rifles. ... They make the 5 sit down in the wet. And they ask one question. Where is he?" Until now the picture showed the gang in the old house before the 5 were even stopped.
  SHOT=WALK   from behind: 5 pale men cross the wet road to the lit porch of the new house; dark men with rifles walk past the lens from both sides and close the circle
  SHOT=SIT    in front of the new house: the 5 sit on the wet road, their backs to us, dark men stand over them; at "Where is he?" the focus goes from them to the lit old house across the road
Facts (Madras High Court 2026, pages 4, 5 and 32): stopped in front of the new house, made to sit, asked where he was, 3 men stayed to guard them. How many came is never shown as a number: some are lost in the dark. No red man here: the ruling doesn't say who asked. Nobody shows a face, nobody aims at a head.
  blender -b ../kidnap/farm/farm_v1.blend -y --python five_men_v1.py -- <out.blend | -> <still.png | -> <samples> [w h] [frame,frame]          GUNS=0 = the same picture without rifles, the man on the left has his arms down (VIII S21, "Or by choice?"; both stills: frame 20, FST=4)
After Blender: figures/farm_people_post_v1.py (2 tones, rain), as for all night shots of the farm."""
import bpy, os, sys, math, random, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3")]
import people3d as PP, walk3d as W, dhoti3d as DH, pose3d as PO, seat3d as ST, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); SHOT = os.environ.get("SHOT", "WALK"); FRAMES = int(os.environ.get("FB1_FRAMES", {"WALK": 456, "SIT": 288}[SHOT])); FR = [int(x) for x in (A[5] if len(A) > 5 else {"WALK": "60,220,330,450", "SIT": "40,270"}[SHOT]).split(",")]
E = E_ = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; T0 = time.time(); log = lambda *a: print("[five %5.1fs]" % (time.time() - T0), *a, flush=True); GUNS = os.environ.get("GUNS", "1") == "1"; rn = random.Random(8)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.fps = 24; col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS.update(gang_dark=((.16, .17, .15), .80, .42, .0, .85), pale_yoga=((.70, .68, .60), .78, E_("PY", ".17"), .0, .85), pale_lungi=((.70, .68, .60), .84, E_("PL", "1.0"), .0, .9))
floor = [bpy.data.objects[n] for n in ("ACV_roads", "ACV_ground", "ACV_field_plots") if n in bpy.data.objects]
# the roads are thin plates that float 2 to 7 cm over the ground: seen from this close, the gap under each edge was a sharp black line. Here (only here) they lie almost flat
_r = bpy.data.objects["ACV_roads"].data; _a = np.empty(len(_r.vertices) * 3, np.float32); _r.vertices.foreach_get("co", _a); _a = _a.reshape(-1, 3); _a[:, 2] = .022 + (_a[:, 2] - .022) * .10; _r.vertices.foreach_set("co", _a.ravel()); _r.update(); bpy.data.objects["ACV_ground"].location.z = .0195; bpy.context.view_layer.update()
if os.environ.get("SOFT", "1") == "1":      # 28 Dec: the tar and the mud beside it ended like cut tiles; now their edges crumble
    import importlib.util; _s = importlib.util.spec_from_file_location("soft_road_v1", os.path.join(HERE, "soft_road_v1.py")); SR = importlib.util.module_from_spec(_s); _s.loader.exec_module(SR); floor += SR.soften((2, 30, -4, 12), coll=col)
def gz(x, y):
    z = [(o.matrix_world @ p).z for o in floor for ok, p, _, _ in [o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 2)), Vector((0, 0, -1)))] if ok]; return max(z) if z else 0.0
yaw = lambda dx, dy: math.atan2(-dx, dy)
def halt(f, at, T=7.0):
    """he slows down within a few pictures and stands with his feet side by side, at about frame `at`: his whole walk is played slower and slower, so no foot slides; then he only sways a little"""
    o = next(c for c in f.children if c.name.endswith("_body")); K = o.data.shape_keys; ks = [k.co.x for k in W.curves(K.animation_data.action)[0].keyframe_points]; s, cyc = ks[0], ks[2] - ks[0]; n = round(((at - s) / cyc - .267) * 2) / 2 + .267; f0 = s + n * cyc - T; w = lambda x: x if x <= f0 else f0 + T * (1 - math.exp(-(x - f0) / T)); X = np.arange(-2, FRAMES + 4)
    for ad in [K.animation_data, f.animation_data] + [c.animation_data for c in f.children if c is not o and c.animation_data]:
        for c in W.curves(ad.action):
            v = [c.evaluate(w(x)) + (math.radians(.9 if c.array_index == 2 else .25) * min(1, max(0, (x - f0) / 40)) * math.sin((x - f0) / (19 + 7 * c.array_index) + at) if ad is f.animation_data and c.data_path == 'rotation_euler' else 0) for x in X]; c.keyframe_points.clear(); c.keyframe_points.add(len(X)); c.keyframe_points.foreach_set("co", np.stack([X, v], 1).astype(np.float32).ravel())
            for i, k in enumerate(c.keyframe_points): k.interpolation = "CONSTANT" if ad is K.animation_data and i + 1 < len(v) and v[i + 1] < v[i] else "LINEAR"
            c.update()
    return f0 + T
def walker(n, kind, h, a, b, look, speed=.80, phase=0.0, stop=None, gun=False, mir=False, f0=-2):
    """goes from a towards b (x, y); a = where he is at frame f0"""
    f = PP.person("ACV_" + n, kind, h, mir, col); PP.look(f, look); f.location = (*a, gz(*a) - .01); f.rotation_euler.z = yaw(b[0] - a[0], b[1] - a[1]); PP.rifle(f, coll=col) if gun and GUNS else None; W.walk(f, start=a, frames=(f0, FRAMES + 60), phase=phase, speed=speed, ground=gz)
    if stop: s = halt(f, stop); log(n, "stands at", round(s, 1))
    return f
def breathe(f, deg=.6, ph=0.0):
    b = f.rotation_euler.copy()
    for fr in range(-10, FRAMES + 21, 10): f.rotation_euler = (b.x + math.radians(.20) * math.sin(fr / 41 + ph), b.y + math.radians(.30) * math.sin(fr / 67 + ph * 2), b.z + math.radians(deg) * math.sin(fr / 83 + ph)); f.keyframe_insert("rotation_euler", frame=fr)
def only(lamp, objs, no=False):
    c = bpy.data.collections.new("LL_" + lamp.name); [c.objects.link(o) for o in objs]; lamp.light_linking.receiver_collection = c
    if no:
        for x in c.collection_objects: x.light_linking.link_state = "EXCLUDE"
def area(n, at, to, size, e, c, spread=None):
    l = bpy.data.lights.new("ACV_L_" + n, "AREA"); l.shape = "DISK"; l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new("ACV_L_" + n, l); col.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = False
    if spread: l.spread = math.radians(spread)
    return o
def arms_down(f, way=(.41, .38, -.70)):
    """the yoga model holds his arms out: here they go down to his knees (way = where a hand goes from the shoulder: out, forward, up), his hair goes dark"""
    o = next(c for c in f.children if c.name.endswith("_body")); me = o.data.copy(); o.data = me; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(np.float64); e = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1))
    for sd in (-1, 1):
        d0, d1 = np.array([sd, 0, 0.]), np.array([sd * way[0], way[1], way[2]]); d1 /= np.linalg.norm(d1); ax = np.cross(d0, d1); ax /= np.linalg.norm(ax); th = math.acos(float(d0 @ d1)); P = np.array([sd * .190, -.122, .668]); w = e(.165, .262, sd * a[:, 0]) * e(.515, .560, a[:, 2] + .30 * np.clip(sd * a[:, 0] - .22, 0, 1)); t = (w * th)[:, None]; v = a - P; a = P + v * np.cos(t) + np.cross(ax, v) * np.sin(t) + ax * (v @ ax)[:, None] * (1 - np.cos(t))
    me.vertices.foreach_set("co", a.astype(np.float32).ravel()); at_ = me.attributes["noface"]; w = np.empty(n, np.float32); at_.data.foreach_get("value", w); w = np.maximum(w, .86 * e(.872, .892, a[:, 2])).astype(np.float32); at_.data.foreach_set("value", w); me.update()
def soften(f):
    """his dark shirt gets lighter, the white towel on his shoulder darker, his hair black"""
    for o in f.children_recursive:
        if o.type != "MESH": continue
        at_ = o.data.attributes.get("noface")
        if at_: n = len(o.data.vertices); a = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", a); z = a.reshape(-1, 3)[:, 2]; w = np.empty(n, np.float32); at_.data.foreach_get("value", w); t = np.clip((z - .868) / .020, 0, 1); at_.data.foreach_set("value", np.maximum(w, .86 * t * t * (3 - 2 * t)).astype(np.float32))
        for sl in o.material_slots:
            N, L = sl.material.node_tree.nodes, sl.material.node_tree.links; bw = next((n for n in N if n.type == "RGBTOBW"), None)
            if not bw: continue
            pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = E("PW", ".50"); L.new(bw.outputs[0], pw.inputs[0]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = E("PM", ".34"); L.new(pw.outputs[0], ml.inputs[0])
            for l in [l for l in bw.outputs[0].links if l.to_node.type == "MIX" and l.to_node.blend_type == "MULTIPLY"]: L.new(ml.outputs[0], l.to_socket)
parts = lambda f: [o for o in f.children_recursive if o.type == "MESH"]
def grey_hair(f, c=.10):
    """an older man: his hair is dark grey, so his head shows in front of a black sky (above the neck, not on the face)"""
    for m in {sl.material for o in parts(f) for sl in o.material_slots if sl.material}:
        N, L = m.node_tree.nodes, m.node_tree.links; B = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
        if not B or not B.inputs["Base Color"].links: continue
        src = B.inputs["Base Color"].links[0].from_socket; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .885; mr.inputs[2].default_value = .910; L.new(sp.outputs[2], mr.inputs[0])
        at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "noface"; iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L.new(at_.outputs["Fac"], iv.inputs[1]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.use_clamp = True; L.new(mr.outputs[0], ml.inputs[0]); L.new(iv.outputs[0], ml.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(ml.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (c, c, c, 1); L.new(mx.outputs[2], B.inputs["Base Color"])
def cool_skin(f, grey=.90):
    """the 2 tones after Blender turn warm skin into gold, and gold is only for 1 man: their arms and feet go grey here (people3d keeps 70 % of the skin's own colour)"""
    k = 0
    for m in {sl.material for o in parts(f) for sl in o.material_slots if sl.material}:
        for n in m.node_tree.nodes:
            if n.type == "MIX" and n.data_type == "RGBA" and n.blend_type == "MIX" and not n.inputs[0].is_linked and abs(n.inputs[0].default_value - .30) < 1e-4: n.inputs[0].default_value = grey; k += 1
    if not k: log("NO SKIN NODE", f.name)
COOL = (.78, .95, .92)
if SHOT == "WALK":
    AX, BX = Vector((E("SX", "9.0"), E("SY", "5.25"))), Vector((E("TX", "23.4"), E("TY", "4.55"))); d = (BX - AX).normalized(); q = Vector((-d.y, d.x)); at = lambda u, v: tuple(AX + d * u + q * v)      # u along the way, v to the left
    five = []
    for i, (n, kind, h, u, v, ph, st, mir) in enumerate([("one", "man-lungi", 1.68, 0, .96, .10, 266, False), ("two", "man-trousers", 1.72, .75, -.82, .55, 257, False), ("three", "man-dhoti", 1.67, 1.9, .52, .30, 250, False), ("four", "man-lungi", 1.70, 2.7, -.40, .80, 243, True), ("five", "man-trousers", 1.69, 3.7, .07, .05, 236, False)]):      # the near ones walk outside, the far ones in the middle: all 5 can be counted from behind
        a = at(u, v); b = at(u + 10, v * .95); five.append(walker(n, kind, h, a, b, "pale", E("FS", ".92"), ph, st, False, mir))
    # dark men: past the lens from behind and from the left side of the road; given by the spot where each one stops (u, v), the way he comes (du, dv) and when he stands there. Right of v = -1.6 is the wall
    GANG = [("a", "gang-lungi", 1.70, (8.4, 1.55), (1, .01), .15, 364, 0), ("b", "gang-blanket", 1.68, (9.0, -1.25), (1, 0), .60, 402, 0), ("c", "gang-blanket", 1.71, (6.6, 2.30), (1, -.02), .35, 430, 1), ("d", "gang-lungi", 1.67, (7.5, -1.55), (1, .02), .85, 446, 1), ("e", "gang-blanket", 1.71, (11.4, 2.05), (.75, -.66), .45, 344, 0), ("f", "gang-lungi", 1.69, (13.7, 2.00), (.52, -.85), .05, 390, 0)]
    GS = E("GS", "1.10"); gang = []
    for n, k, h, z, dr, ph, st, mir in GANG: dr = Vector(dr).normalized(); a = Vector(z) - dr * GS * (st + 2) / 24; gang.append(walker("gang_" + n, k, h, at(*a), at(*z), "gang_dark", GS, ph, st, True, bool(mir)))
    C0, C1 = at(E("C0U", "-3.5"), E("C0V", "-.55")), at(E("C1U", "3.7"), E("C1V", "-.05")); L0, L1 = at(9, -.5), at(17, -.9)
    MV.path(FRAMES, [(0, (*C0, E("C0Z", "1.30")), (*L0, 1.25), (*at(1.2, 0), 1.1), 0, E("LENS0", "34")), (.55, (*at(1.9, -.15), 1.42), (*at(13.5, -.7), 1.32), (*at(10.6, 0), 1.1), 0, 33), (1, (*C1, E("C1Z", "1.72")), (*L1, 1.05), (*at(11, 0), 1.0), 0, E("LENS1", "31"))], fstop=E("FST", "2.8"), a=.16, clip=.02, even=1)
    tl = bpy.data.objects["ACV_L_street_tube"]; own = tl.copy(); own.data = tl.data.copy(); own.name = "ACV_L_tube_five"; own.data.energy = tl.data.energy * E("TUBE5", ".55"); col.objects.link(own); own.visible_glossy = False; own.visible_camera = False; fl = [o for f in five for o in parts(f)]; only(tl, fl, no=True); only(own, fl)      # right under the lamp their wet hair shone like teal caps
    grey_hair(five[1], E("HAIR", ".028"))      # the man on the right: at the start his head is in front of the dark trees, and black hair on black had no head
    key = area("five", (*at(7.5, 7.5), 6.2), (*at(11, 0), .8), 1.2, E("KEY", "420"), COOL, 100)
else:
    cx, cy = E("PX", "19.6"), E("PY", "5.0"); d = (Vector((E("HX", "-1.0"), E("HY", "8.6"))) - Vector((cx, cy))).normalized(); q = Vector((-d.y, d.x)); at = lambda u, v: tuple(Vector((cx, cy)) + d * u + q * v)      # u towards the old house, v to its left
    face = yaw(d.x, d.y); five = []; PPB = []
    for n, kind, h, u, v, t, mir, turn, lean in [("one", "man-lungi-sitting", 1.68, .02, 1.82, 13, False, 14, 12), ("two", "elder-yoga", 1.70, .40, .92, -6, False, 0, 0), ("three", "man-lungi-sitting", 1.73, -.06, .02, -2, True, -10, 20), ("four", "elder-yoga", 1.65, .45, -1.02, 8, True, 0, 0), ("five", "man-lungi-sitting", 1.66, .16, -1.90, -15, False, 6, 7)]:
        p = at(u, v); z = gz(*p)
        if kind.endswith("sitting"): f = ST.man("ACV_" + n, kind, h, "pale_lungi", seat=E("SEAT", ".10"), coll=col, mirror=mir, turn=turn); [ST.key(f, fr, lean=lean + 1.2 * math.sin(fr / 23 + u * 9 + v), nod=14 + 2 * math.sin(fr / 31 + v)) for fr in range(1, FRAMES + 13, 12)]; soften(f)
        else: f = PP.person("ACV_" + n, kind, h / 1.87, mir, col); arms_down(f); PP.look(f, "pale_yoga"); PPB.append(f)      # 1.87: he sits, see people3d.SEATED
        f.location = (*p, z - .01); f.rotation_euler.z = face + math.radians(t); five.append(f)
    for i, f in enumerate(PPB): breathe(f, .5, i * 2.1)
    gang = []
    def guard(n, how, h, u, v, look_at, extra=None):      # rifle in his hands, the barrel down
        f = PO.cop("ACV_gang_" + n, how, h, look="gang_dark", coll=col, gun=GUNS, hat=False, extra=extra); p = at(u, v); L = at(*look_at); f.location = (*p, gz(*p) - .012); f.rotation_euler.z = yaw(L[0] - p[0], L[1] - p[1]); gang.append(f); breathe(f, .7, len(gang) * 1.7); return f
    def stands(n, kind, h, u, v, look_at, mir=False, ph=0.0):      # rifle on his shoulder; he came a moment ago and stands
        z = Vector((u, v)); dr = (Vector(look_at) - z).normalized(); gang.append(walker("gang_" + n, kind, h, at(*(z - dr * 1.4)), at(*z), "gang_dark", .8, ph, -20, True, mir, f0=-62))
    LEGS = dict(Lfoot=(-.075, E("AF", ".205"), E("AFZ", ".053")), Ltoe=(-.02, .081, -.0415), Rfoot=(.070, -.045, .064), Rtoe=(.035, .068, -.052))      # "ready" bends his left knee by 49 degrees (fine from behind, not from the side): 1 foot forward, both legs nearly straight
    if GUNS: guard("a", "ready", 1.72, E("AU", "-.35"), E("AV", "3.05"), (.35, 1.2), dict(LEGS, head=(E("AH", "62"), 0, 3)))
    else: guard("a", "ready", 1.72, E("AU", "-.35"), E("AV", "3.05"), (.35, 1.2), dict(LEGS, head=(E("AH", "62"), 0, 3), Rhand=Vector((.142, .020, .480)), Relbow=(.35, -1, -.1), Rgrip=(-.05, .12, -1), Lhand=Vector((-.142, .018, .480)), Lelbow=(-.35, -1, -.1), Lgrip=(.05, .12, -1)))      # the same man at the same place, his arms down
    stands("c", "gang-lungi", 1.71, 2.5, .30, (12, 1.9), False, .2); stands("d", "gang-blanket", 1.69, 4.2, -2.3, (16, -.4), False, .6); stands("e", "gang-lungi", 1.67, 6.4, 2.6, (18, 1.6), True, .4)
    CAM = [(0, (*at(E("C0U", "-5.4"), E("C0V", "2.2")), E("C0Z", "1.02")), (*at(3.0, .3), 1.05), (*at(0, 0), .6), 0, E("LENS0", "36")), (.62, (*at(-5.3, .7), 1.12), (*at(3.4, .1), 1.08), (*at(0, 0), .6), 0, 36), (1, (*at(E("C1U", "-5.2"), E("C1V", "-.3")), E("C1Z", "1.18")), (*at(4, .1), 1.15), (*at(19.5, .4), 1.6), 0, E("LENS1", "37"))]
    MV.path(FRAMES, CAM, fstop=E("FST", "1.6"), a=.16, clip=.02, even=1)
    key = area("five", (*at(E("KU", "-3.5"), E("KV", "5.5")), 5.2), (*at(0, 0), .5), 1.4, E("KEY", "260"), COOL, 90)
[cool_skin(f) for f in five]; men = [o for f in five for o in parts(f)]; dark = [o for f in gang for o in parts(f)]; only(key, men + dark + floor)      # not the white posts and walls
for o in sc.objects:      # warm bulbs would make the 5 gold, and gold is only for 1 man: they get the cool light alone
    if o.type == "LIGHT" and o.data.type != "SUN" and o.data.color[0] > o.data.color[2] * 1.5: only(o, men, no=True)
cam = sc.camera; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = RES[0], RES[1], 100; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"; r.use_persistent_data = True; r.use_motion_blur = False; log("built", SHOT, FRAMES, "camera", cam.name)
if OUTB != "-": bpy.ops.wm.save_as_mainfile(filepath=OUTB); log("saved")
if STILL != "-":
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for x in p.devices: x.use = x.type == "OPTIX"
    sc.cycles.device = "CPU" if os.environ.get("CPU") == "1" else "GPU"
    if sc.cycles.device == "CPU": r.threads_mode = "FIXED"; r.threads = 11
    for f in FR: sc.frame_set(f); r.filepath = STILL.replace(".png", f"_{f:04d}.png"); t = time.time(); bpy.ops.render.render(write_still=True); log("DONE", f, "%.1f s" % (time.time() - t))
