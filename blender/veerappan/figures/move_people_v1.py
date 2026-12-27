"""The 7 places with people outside Chapter XII as MOVING shots (PC, 27 Dec 2026; user, 15:14: "Put people in all 3 places", "render everything"). Grown out of still_people_v1.py (the stills the user saw); the finished empty scene stays as it is.
  New here: stop() = a man who stops: the free foot lands, the body settles, then he only breathes; carried() = the torch goes with the hand; TORCH: he stops, his light searches the trees, he turns back: the beam swings into our eyes, and when we see again nobody is there; CROP: 2 men stay in the yard, he goes up the steps into the dark; GUEST: they walk him to the steps, then the same picture with the door open, and nobody
  SHOT=CAMERA  VI S06   the reporter's camera on the rock is sharp; behind it, far out of focus, Veerappan
  SHOT=OUT     VI S39   "2 days later, 1 man comes out."  Govindaraj walks out of the forest, alone, into the last light
  SHOT=TORCH   X S18    "And he comes. About 20 kilometres away, he stops. And he turns back."  1 torch, his dark red back
  SHOT=STOP    XI S06   "Bus conductors. Cobblers. Cowherds. Beggars. Some of them are policemen."  4 men wait for the bus, from behind
  SHOT=GROUP   VII S01  "After dark, Nedumaran's group goes into the forest."  Dark backs in a line behind 1 torch
  SHOT=CROP    IX S01   "That night, he has 1 guard."  Men come out of the tall crop, the red one in front, towards the lit window
  SHOT=GUEST   IX S03   "They hold Veerappan in a forest guest house."  2 policemen walk him to the door. (Then the same picture, the door open, nobody)
  The frames of the stills shown to the user on 27 Dec (numbers 8 to 14): CAMERA 180, OUT 300, GROUP 75, CROP 420, GUEST 120, TORCH 120, STOP 1 (+ 2 labels: label_on_still_v1.py)
  Bases: renders/final/CH06_S06…, CH06_S39…, CH10_S18… and stills/CH11_S06…; the Mac's packed CH07_S01 v4, CH09_S01 v2, CH09_S03 v4 in renders/from_mac/blend
  blender -b <base.blend> -y --python move_people_v1.py -- <out.blend> <still.png> <samples> <w> <h> frame,frame"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3", "ambulance")]
import people3d as PP, walk3d as W, pose3d
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])); FR = [int(x) for x in A[5].split(",")]; SHOT = os.environ["SHOT"]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[people]", *a, flush=True)
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, PP.LOOKS["red"][4]); PP.LOOKS["plain"] = ((.30, .31, .29), .72, .62, .0, .85); PP.LOOKS["police"] = ((.30, .33, .27), .80, E("PGAIN", "1.5"), .0, .85); PP.LOOKS["red_day"] = (*PP.LOOKS["red"][:2], E("GAIN", ".42"), .0, .50); PP.LOOKS["pale_dusk"] = ((.74, .70, .60), .80, E("GAIN", "1.6"), .0, .80)
GROUND = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("ACV_path_ground", "ACV_forest_floor", "ACV_road", "ACV_camp_ground", "ACV_fh_land", "ACV_fh_near", "ACV_fh_field", "ACV_gh_land", "ACV_gh_near", "ACV_ve_near", "ACV_ve_land", "ACV_fields")) and "edge" not in o.name]


def gz(x, y):
    z = [-9.0]
    for o in GROUND:
        ok, p, _, _ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 6)), Vector((0, 0, -1)))
        if ok: z.append((o.matrix_world @ p).z)
    return max(z)


def eye(f):
    """the lens at frame f: place, look along the ground, to the right of it"""
    sc.frame_set(f); m = sc.camera.matrix_world; d = m.to_quaternion() @ Vector((0, 0, -1)); d.z = 0; d.normalize(); return m.translation.copy(), d, Vector((d.y, -d.x, 0))


def standing(kind):
    m = W.MEN[kind]; out = dict(bob=0, sway=0, yaw=0, arm=.2); full = {k: sum(W.lengths(m, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; low = min(m[k]["hip"][2] - (.050 + .994 * same) for k in "LR"); out["low"] = low; ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
    for k, dy in (("L", .030), ("R", -.025)):
        h0, k0, a0 = (np.array(m[k][j][1:]) for j in ("hip", "knee", "ankle")); h = h0 - [0, low]; a = np.array([h0[0] + dy, .050]); l1, l2 = (v * same / full[k] for v in W.lengths(m, k)); d = a - h; n = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); out[k] = dict(h=h, k=kn, a=a, thigh=ang(k0 - h0, kn - h), shin=ang(a0 - k0, a - kn), foot=-math.radians(0 - m[k]["pitch"]), size=same / full[k])
    return [out] * W.POSES


def dark_face(me):
    """from the ears forward his head is only a shadow, also in the sun and from the side (the plain front that people3d.no_face made)"""
    m = bpy.data.materials.get("PPL_face_shadow") or bpy.data.materials.new("PPL_face_shadow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .011, .010, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    w = np.empty(len(me.vertices), np.float32); me.attributes["noface"].data.foreach_get("value", w); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); st, nt = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", nt); top = np.maximum.reduceat(w[lv], st); ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", ix); ix[top > .01] = len(me.materials); me.materials.append(m); me.polygons.foreach_set("material_index", ix); me.update(); log("dark face:", int((top > .01).sum()), "of", len(ix), "faces")


def stand(n, kind, h, look, x, y, turn, gun=False):
    """a man who stands still. turn in degrees: 0 = he looks along +Y, 90 = along -X"""
    f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, look); o = next(c for c in f.children if c.name.endswith("_body")); src = W.ready(kind, o.data, False); old = W.bones; W.bones = lambda k, st=None: standing(k)
    try: P = W.bake(kind, src, "bones", .0131)
    finally: W.bones = old
    me = src.copy(); me.vertices.foreach_set("co", P[0].ravel()); me.update(); dark_face(me); o.data = me
    if gun: PP.rifle(f, coll=col)
    f.location = (x, y, gz(x, y) - .012); f.rotation_euler.z = math.radians(turn); log(n, [round(v, 2) for v in f.location], "turn", turn); return f


def cap_on(f, name):
    """the field cap of the policemen of Chapter XII; his hair is pressed flat under it. Before he starts walking"""
    import pose3d as PO
    o = next(c for c in f.children if c.name.endswith("_body")); me = o.data.copy(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = PO.press(a.reshape(-1, 3).astype(np.float64)); me.vertices.foreach_set("co", a.astype(np.float32).ravel()); me.update(); o.data = me; m = bpy.data.materials.get("PPL_cap") or bpy.data.materials.new("PPL_cap"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.040, .046, .036, 1); b.inputs["Roughness"].default_value = .85; c = bpy.data.objects.new(name + "_cap", PO.cap(name + "_cap", m)); col.objects.link(c); c.parent = f; c.scale = (f["height"],) * 3; c.location = (0, .046 * f["height"], .944 * f["height"])


def walker(n, kind, h, look, x, y, tx, ty, at, speed=1.0, phase=0.0, gun=False, path=None):
    """a man who walks and is at (x, y) in frame `at`, on his way to (tx, ty)"""
    yaw = math.atan2(x - tx, ty - y); back = speed * (at - 1) / 24; s = (x + math.sin(yaw) * back, y - math.cos(yaw) * back) if not path else (path(y - back), y - back); f = PP.person("ACV_" + n, kind, h, False, col); PP.look(f, look); f.location = (*s, gz(*s)); f.rotation_euler.z = yaw if not path else -math.atan2(path(s[1] + .25) - path(s[1] - .25), .5)
    if look == "police": cap_on(f, "ACV_" + n)
    if gun: PP.rifle(f, coll=col)
    W.walk(f, start=s, frames=(1, sc.frame_end + 8), phase=phase, speed=speed, ground=gz, path=path); return f


def body(f): return next(c for c in f.children if c.name.endswith("_body"))


def co(kb, n): a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); return a.reshape(-1, 3)


def stop(f, at, n=14, breathe=True):
    """he stops near frame `at`: at the moment when 1 foot has just taken his weight and the other one leaves the ground. That one comes down beside it, the body rolls on over the standing foot and rests; after that only his weight goes from side to side. Gives the frame"""
    o = body(f); me = o.data; K = me.shape_keys; c = W.curves(K.animation_data.action)[0]; t = [k.frame for k in K.key_blocks]; t0, t1 = t[1], t[-1]; H = f["height"]; kind = f["kind"]; N = len(me.vertices); u = lambda fr: ((c.evaluate(fr) - t0) / (t1 - t0)) % 1
    fs, leg = min(((fr, lg) for fr in range(at - 20, at + 21) for lg in "LR"), key=lambda q: abs((u(q[0]) + (.5 if q[1] == "R" else 0)) % 1 - .15) * 200 + abs(q[0] - at) * .1)
    x = u(fs) * W.POSES; i = int(x); A0 = co(K.key_blocks[1 + i], N) * (1 - x + i) + co(K.key_blocks[2 + i], N) * (x - i); src = W.ready(kind, PP.load(kind), False); old = W.bones; W.bones = lambda k, st=None: standing(k)
    try: A1 = np.array(W.bake(kind, src, "bones", .0131)[0], np.float32).reshape(-1, 3)
    finally: W.bones = old
    z = np.clip(A1[:, 2], 0, 1); A2 = A1 + np.column_stack([.011 * z ** 1.5, .003 * z, -.0015 * z]).astype(np.float32); foot = (A1[:, 2] < .05) & ((A1[:, 0] < -.012) if leg == "L" else (A1[:, 0] > .012)); go = float(A0[foot, 1].mean() - A1[foot, 1].mean()) * H
    kz = np.clip(1 - A1[:, 2] / .44, 0, 1); dx = np.tanh(A1[:, 0] / .018) * float(os.environ.get("STANCE", ".026")) * kz * kz * (3 - 2 * kz); gx = float(dx[foot].mean()) * H; A1[:, 0] += dx; A2[:, 0] += dx      # who walks sets his feet in 1 line; who waits stands wider: the foot on the ground stays where it is, the other one comes down further out
    for nm, a in (("m0", A0), ("m1", A1), ("m2", A2)): kb = o.shape_key_add(name=nm, from_mix=False); kb.data.foreach_set("co", a.ravel()); kb.interpolation = "KEY_LINEAR"
    m0, m1, m2 = [k.frame for k in K.key_blocks][-3:]; val = c.evaluate(fs); f.animation_data.action and None; root = W.curves(f.animation_data.action); sc.frame_set(fs); L0, R0 = f.location.copy(), f.rotation_euler.copy(); dr = Vector((-math.sin(R0.z), math.cos(R0.z), 0)); cut = lambda cv, fr: [cv.keyframe_points.remove(k) for k in list(cv.keyframe_points)[::-1] if k.co.x > fr]
    cut(c, fs - .05); K.eval_time = val; K.keyframe_insert("eval_time", frame=fs - .03); [cut(cv, fs + .5) for cv in root]; END = sc.frame_end + 8
    for ch in f.children:      # rifle, sling: they rest with him
        if ch is not o and ch.animation_data and ch.animation_data.action: [cut(cv, fs + .5) for cv in W.curves(ch.animation_data.action)]
    for fr in range(fs, END + 1):
        s = min(1, (fr - fs) / n); e = 1 - (1 - s) ** 2; w = (.5 - .5 * math.cos((fr - fs - n) / 24 * 2 * math.pi / 5.4)) if fr > fs + n and breathe else 0; K.eval_time = m0 + (m1 - m0) * e if fr <= fs + n else m1 + (m2 - m1) * w; K.keyframe_insert("eval_time", frame=fr); q = L0 + dr * go * e - Vector((math.cos(R0.z), math.sin(R0.z), 0)) * gx * e; q.z = L0.z * (1 - e) + (gz(q.x, q.y) - .012) * e; f.location = q; f.keyframe_insert("location", frame=fr); f.rotation_euler = (R0.x * (1 - e), R0.y, R0.z); f.keyframe_insert("rotation_euler", frame=fr)
    for cv in [c] + list(W.curves(f.animation_data.action)):
        for k in cv.keyframe_points:
            if k.co.x >= fs - .04: k.interpolation = "LINEAR"
    next(k for k in c.keyframe_points if abs(k.co.x - fs + .03) < .005).interpolation = "CONSTANT"; log(f.name, "stops at", fs, "on", leg, "rolls on %.2f m" % go, [round(v, 2) for v in f.location]); return fs


def carried(f, things, at, off):
    """things (children of f) go with his left hand in every frame; `at` = a frame in which the hand is easy to find; off = metres from the middle of the hand"""
    o = body(f); K = o.data.shape_keys; N = len(o.data.vertices); c = W.curves(K.animation_data.action)[0]; t = np.array([k.frame for k in K.key_blocks]); P = [co(k, N) for k in K.key_blocks]; i = int(np.argmin(np.abs(t - c.evaluate(at)))); a = P[i]; q = hand_only(a); lo = a[q, 2].min(); q &= a[:, 2] < lo + .055; h = np.array([p[q].mean(0) for p in P]) * f["height"]; h[0] = h[1]
    for fr in range(1, sc.frame_end + 9):
        v = c.evaluate(fr); at_ = [float(np.interp(v, t, h[:, k])) + off[k] for k in range(3)]
        for x in things: x.location = at_; x.keyframe_insert("location", frame=fr)


def key_all(o, path, fr, value, index=-1): setattr(o, path, value); o.keyframe_insert(path, frame=fr, index=index)


def glare(T, frames, colour=(1.0, .80, .52), power=2.3, half=75, a=.035, near=.70, wide=1.35):
    """a torch that shines into the lens. A lens effect, so it lies close before the lens, over everything: a hot spot with a soft halo that has no rim, strength from the angle between beam and lens. When it goes out the bulb needs 3 frames; our eyes see nothing (black), then the trees come back in 1.5 seconds"""
    cam = sc.camera; a0, a1, off = frames
    def layer(name, d):
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); m.cycles.emission_sampling = "NONE"; me = bpy.data.meshes.new(name); return m, N, L, me
    m, N, L, me = layer("ACV_glare", near); tc = N.new("ShaderNodeTexCoord"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(tc.outputs["Object"], ln.inputs[0]); ad = N.new("ShaderNodeMath"); ad.inputs[1].default_value = a; L.new(ln.outputs["Value"], ad.inputs[0]); dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[0].default_value = a; L.new(ad.outputs[0], dv.inputs[1]); sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.use_clamp = True; sb.inputs[1].default_value = a / (1 + a); L.new(dv.outputs[0], sb.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0; L.new(sb.outputs[0], mu.inputs[0]); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*colour, 1); L.new(mu.outputs[0], e.inputs[1]); tr = N.new("ShaderNodeBsdfTransparent"); ads = N.new("ShaderNodeAddShader"); L.new(e.outputs[0], ads.inputs[0]); L.new(tr.outputs[0], ads.inputs[1]); q = N.new("ShaderNodeOutputMaterial"); L.new(ads.outputs[0], q.inputs[0])
    me.from_pydata([(math.cos(6.2832 * i / 64), math.sin(6.2832 * i / 64), 0) for i in range(64)], [], [tuple(range(64))]); me.materials.append(m); g = bpy.data.objects.new("ACV_glare", me); col.objects.link(g); g.parent = cam; w_ = near * cam.data.sensor_width / cam.data.lens; g.scale = (w_ * wide,) * 3
    vm, VN, VL, vme = layer("ACV_glare_dark", near + .1); vt = VN.new("ShaderNodeBsdfTransparent"); vo = VN.new("ShaderNodeOutputMaterial"); VL.new(vt.outputs[0], vo.inputs[0]); z = near + .10; x_ = z * cam.data.sensor_width / cam.data.lens; vme.from_pydata([(-x_, -x_, -z), (x_, -x_, -z), (x_, x_, -z), (-x_, x_, -z)], [], [(0, 1, 2, 3)]); vme.materials.append(vm); w = bpy.data.objects.new("ACV_glare_dark", vme); col.objects.link(w); w.parent = cam      # how much of the picture comes through: 1 = all, 0 = black
    for x in (g, w): x.visible_diffuse = x.visible_shadow = x.visible_glossy = x.visible_volume_scatter = x.visible_transmission = False
    k = 0; last = None; ez = lambda t: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, t)))
    for fr in range(1, sc.frame_end + 1):
        if a0 <= fr < off:
            sc.frame_set(fr); bpy.context.view_layer.update(); p = T.matrix_world.translation; to = cam.matrix_world.translation - p; b = T.matrix_world.to_quaternion() @ Vector((0, 0, -1)); an = math.degrees(b.angle(to)); k = max(0, 1 - an / half) ** 2.2; c = cam.matrix_world.inverted() @ p; last = c * (near / -c.z); g.location = last; g.keyframe_insert("location", frame=fr)
            if fr % 3 == 0 or fr == off - 1: log("glare", fr, "angle %.0f" % an, "strength %.2f" % k, "place", [round(v, 2) for v in last])
        kk = k if fr < off else k * {0: .45, 1: .16, 2: .05}.get(fr - off, .035 * math.exp(-(fr - off) / 9)); kk = 0 if fr < a0 else kk; mu.inputs[1].default_value = power * kk; mu.inputs[1].keyframe_insert("default_value", frame=fr); th = 1 - .55 * min(1, k / .55) if a0 <= fr < off else (1 if fr < a0 else ez((fr - off - 8) / 36.0)); vt.inputs[0].default_value = (th, th, th, 1); vt.inputs[0].keyframe_insert("default_value", frame=fr); g.hide_render = w.hide_render = not (a0 <= fr < off + 46); g.keyframe_insert("hide_render", frame=fr); w.keyframe_insert("hide_render", frame=fr)


def gone(f, fr):
    """from frame fr on he isn't in the picture any more, nor anything he carries"""
    for o in f.children_recursive:
        if o.type in ("MESH", "LIGHT"): o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_render", frame=fr - 1); o.hide_render = True; o.keyframe_insert("hide_render", frame=fr)


def mist_on(objs):
    """the people stand in the same mist as the trees: the numbers are read off a tree"""
    import ch03_common as Q
    src = next(m for m in bpy.data.materials if m.use_nodes and not m.name.startswith("PPL_") and any(n.label == "ACV_air" for n in m.node_tree.nodes)); em = next(n for n in src.node_tree.nodes if n.label == "ACV_air"); mr = em.outputs[0].links[0].to_node.inputs[0].links[0].from_node; ms = {s.material for o in objs for s in o.material_slots if s.material}; Q.air(list(ms), mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value, tuple(em.inputs[0].default_value[:3]), em.inputs[1].default_value); log("mist like", src.name, [round(mr.inputs[k].default_value, 2) for k in (1, 2, 4)], "on", len(ms))


def only_him(f, name, at, energy, size=.8, colour=(1.0, .80, .72)):
    """a small light that only he gets, and that goes with him"""
    ll = bpy.data.collections.new("LL_" + name); [ll.objects.link(o) for o in f.children]; l = bpy.data.lights.new("ACV_" + name, "AREA"); l.energy = energy; l.size = size; l.color = colour; o = bpy.data.objects.new("ACV_" + name, l); col.objects.link(o); o.parent = f; o.location = at; o.rotation_euler = (Vector((0, 0, 1.2)) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); o.light_linking.receiver_collection = ll; o.visible_camera = o.visible_glossy = False; return o


def hand_only(a):
    """which points of a figure (height 1) belong to his hanging left arm: between arm and trousers is a gap; without looking for it the side of his trousers was taken for the hand"""
    q = (a[:, 2] > .40) & (a[:, 2] < .48) & (a[:, 0] < -.06); h, e = np.histogram(a[q, 0], bins=np.arange(-.24, -.075, .01)); i0 = int(np.argmax(h > 12)); j = i0 + 2 + int(np.argmin(h[i0 + 2:])); return (a[:, 0] < e[j] + .005) & (a[:, 2] < .56) & (a[:, 2] > .30)


def left_hand(f, at):
    """middle of his hanging left hand in frame `at`, in his own metres"""
    sc.frame_set(at); bpy.context.view_layer.update(); o = next(c for c in f.children if c.name.endswith("_body")); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); ev.to_mesh_clear(); q = a[hand_only(a)]; lo = q[:, 2].min(); h = q[q[:, 2] < lo + .055]; m = h.mean(0) * f["height"]; log("left hand", [round(float(v), 3) for v in m], "points", len(h), "lowest", round(float(lo), 3)); return m


def torch(f, x, y, z, down, out):
    """the old steel torch of Chapter XI (S12) in his hand; its glass sits just behind the lamp"""
    with bpy.data.libraries.load(os.environ.get("TORCHBLEND", os.path.join(V, "renders", "final", "stills", "CH11_S12_until-six_4.blend")), link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith("ACV_torch")]
    e = bpy.data.objects.new("ACV_torch_hold", None); col.objects.link(e); e.parent = f; e.location = (x, y, z); e.rotation_euler = (math.radians(-90) - down, 0, out)
    for o in b.objects: col.objects.link(o); o.parent = e; o.matrix_parent_inverse.identity(); o.location = (0, 0, -.19); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); log("torch part", o.name, [round(v, 3) for v in o.dimensions])


px = lambda y: 1.05 * math.sin(.135 * y + .35) + .28 * math.sin(.41 * y + 1.2)      # the line of the forest path (chapter6/path_v1.py)
F0 = int(os.environ.get("FK", {"CAMERA": 180, "OUT": 300, "GROUP": 75, "CROP": 420, "GUEST": 120, "TORCH": 120}.get(SHOT, 1))); p, d, r = eye(F0); log(SHOT, "lens at", [round(v, 2) for v in p], "looks", [round(v, 2) for v in d])
if SHOT == "CAMERA":
    c = sc.camera; up = math.radians(E("UP", "7")); q = p + d * E("D", "8.3") + r * E("S", "-.66")
    for f in range(1, sc.frame_end + 1): sc.frame_set(f); c.rotation_quaternion = c.rotation_quaternion @ Quaternion((1, 0, 0), up); c.keyframe_insert("rotation_quaternion", frame=f)      # the lens looks a little higher now: there is somebody to see
    sc.frame_set(F0); v = stand("veerappan", "leader-tall", 1.80, "red_day", q.x, q.y, math.degrees(math.atan2(-d.x, d.y)) + E("TURN", "24"), True); log("trunks near him", sorted((round((Vector(o.matrix_world.translation[:2]) - Vector((q.x, q.y))).length, 2), o.name) for o in bpy.data.objects if o.name.startswith("ACV_wood_ring") and "foot" not in o.name)[:3]); r0 = v.rotation_euler.z
    for f in range(1, sc.frame_end + 1, 4): v.rotation_euler = (math.radians(.5) * math.sin(f / 31), math.radians(.7) * math.sin(f / 24 + 1), r0 + math.radians(2.2) * math.sin(f / 47)); v.keyframe_insert("rotation_euler", frame=f)      # his weight goes from one leg to the other
elif SHOT == "OUT":
    y = p.y + E("D", "4.6"); v = walker("govindaraj", "man-trousers", 1.70, os.environ.get("LOOK", "pale_dusk"), px(y), y, px(y + 1), y + 1, F0, E("SP", "1.0"), E("PH", ".10"), path=px); only_him(v, "last_light", (-1.8, 2.2, 2.7), E("RIM", "10"), 1.2, (1.0, .82, .66)); only_him(v, "sky_back", (1.2, -2.6, 2.8), E("BACK", "5"), 1.4, (.80, .93, .92))
elif SHOT == "TORCH":
    y = p.y + E("D", "3.5"); v = walker("veerappan", "leader-tall", 1.80, "red_soft", px(y) + E("S", "0"), y, px(y + 1), y + 1, F0, E("SP", ".80"), E("PH", ".12"), True, path=lambda t: px(t) + E("S", "0")); T = bpy.data.objects["ACV_lantern_torch"]; T.animation_data_clear(); T.data.animation_data_clear(); T.data.energy = E("TORCH", "1450"); T.parent = v; T.rotation_mode = "XYZ"; hx, hy, hz = (float(q) for q in left_hand(v, F0)); hx += E("TX", "0"); hy += E("TY", ".16"); hz += E("TZ", ".03"); T.location = (hx, hy, hz); T.rotation_euler = (math.radians(90 - E("DOWN", "7")), 0, math.radians(E("OUT", "4"))); torch(v, hx, hy, hz, math.radians(E("DOWN", "7")), math.radians(E("OUT", "4"))); only_him(v, "red_back", (E("RX", "1.5"), -2.4, 2.4), E("RED", "7")); only_him(v, "night_back", (-1.3, -1.7, 3.2), E("COOL", "5"), 1.2, (.80, .93, .92)); hold = bpy.data.objects["ACV_torch_hold"]; dark_face(body(v).data)
    S_, T1, T2, OFF = stop(v, int(E("STOPAT", "202"))), int(E("T1", "304")), int(E("T2", "336")), int(E("OFF", "331")); carried(v, (T, hold), F0, (E("TX", "0"), E("TY", ".16"), E("TZ", ".03"))); y0 = v.rotation_euler.z; ez = lambda a, b, f: (lambda s: s * s * (3 - 2 * s))(min(1, max(0, (f - a) / (b - a)))); tz, tx, hz_ = T.rotation_euler.z, T.rotation_euler.x, hold.rotation_euler.z      # he stops. The light goes over the trees, left, right, and rests. He turns back: his body only 60 degrees, so that we never see a face (user, 27 Dec, 18:12: "make the faces turn away from camera"); the torch goes ahead of him and blinds us
    for f in range(S_, sc.frame_end + 1): look_ = 13 * ez(S_ + 14, S_ + 40, f) - 27 * ez(S_ + 48, S_ + 78, f) + 14 * ez(S_ + 84, S_ + 98, f); tu = E("BODY", "60") * ez(T1, T1 + 22, f); lead = E("LEAD", "102") * ez(T1 + 3, OFF - 3, f); v.rotation_euler.z = y0 + math.radians(.45 * look_ + tu); v.keyframe_insert("rotation_euler", index=2, frame=f); T.rotation_euler = (tx + math.radians(5 * ez(T1, T1 + 22, f)), 0, tz + math.radians(.75 * look_ + lead)); T.keyframe_insert("rotation_euler", frame=f); hold.rotation_euler.z = hz_ + math.radians(.75 * look_ + lead); hold.keyframe_insert("rotation_euler", index=2, frame=f)
    for f, k in ((1, 1), (OFF - 1, 1), (OFF, 0)): T.data.energy = E("TORCH", "1450") * k; T.data.keyframe_insert("energy", frame=f)
    [setattr(k, "interpolation", "CONSTANT") for k in W.curves(T.data.animation_data.action)[0].keyframe_points]; glare(T, (T1, T2, OFF), half=E("HALF", "75"), power=E("GP", "2.3")); gone(v, OFF)
elif SHOT == "STOP":
    for n, kind, h, x, y, t in (("conductor", "man-trousers", 1.70, -1.22, 1.05, -5), ("cobbler", "man-lungi", 1.64, -.28, 1.35, -17), ("cowherd", "gang-lungi", 1.68, .62, 1.00, -12), ("beggar", "man-dhoti", 1.60, 1.42, 1.30, -24)): stand(n, kind, h, "plain", x + E("DX", "0"), y + E("DY", "0"), t)
elif SHOT == "GROUP":      # they walk where the lens will walk later: that line lies on the path
    ln = [eye(f)[0] for f in range(1, sc.frame_end + 1, 12)]; ys, xs = np.array([q.y for q in ln]), np.array([q.x for q in ln]); ord_ = np.argsort(ys); line = lambda y: float(np.interp(y, ys[ord_], xs[ord_])) + E("S", "0"); sc.frame_set(F0); D = E("D", "4.0")
    for i, (n, kind, h, dy, dx, ph) in enumerate((("last", "man-trousers", 1.72, 0, .12, .05), ("third", "man-lungi", 1.66, 1.5, -.16, .48), ("second", "man-dhoti", 1.68, 3.1, .10, .80), ("first", "gang-lungi", 1.70, 4.7, -.06, .30))): y = p.y + D + dy; v = walker(n, kind, h, "plain", line(y) + dx, y, 0, 0, F0, E("SP", ".80"), ph, path=lambda t, dx=dx: line(t) + dx)
    T = bpy.data.objects["ACV_torch"]; ours = T.copy(); ours.data = T.data.copy(); ours.name = "ACV_torch_ours"; col.objects.link(ours)      # our own torch stays, weaker: it follows them and lights the trunks beside us (without it the second half was black)
    ours.animation_data and None; sh = E("OURS", ".38")
    if ours.data.animation_data and ours.data.animation_data.action:
        ours.data.animation_data.action = ours.data.animation_data.action.copy(); [[setattr(k.co, "y", k.co.y * sh) for k in c.keyframe_points] or c.update() for c in W.curves(ours.data.animation_data.action) if c.data_path == "energy"]
    ours.data.energy *= sh; log("our torch", round(ours.data.energy, 1), "parent", ours.parent and ours.parent.name)
    T.animation_data_clear(); T.data.animation_data_clear(); [T.constraints.remove(c) for c in list(T.constraints)]; T.parent = v; T.matrix_parent_inverse.identity(); hx, hy, hz = (float(q) for q in left_hand(v, F0)); T.rotation_mode = "XYZ"; T.location = (hx, hy + .18, hz + .03); T.rotation_euler = (math.radians(90 - E("DOWN", "6")), 0, math.radians(E("OUT", "-3"))); T.data.energy = E("TORCH", "900"); T.data.spot_size = math.radians(E("CONE", "50")); log("torch", T.data.energy); carried(v, (T,), F0, (0, .18, .03))
elif SHOT == "CROP":
    # with the words of Chapter IX (27 Dec): 12 calm seconds while the voice tells who Nagappa is; in the pause after "he never raised his voice at anyone" (frame 315) he comes past the lens, close, on the left; at the steps on "There's a knock" (700). In the still the user saw he was 7 m ahead with 1 man on each side: that is frame 560 now
    PF, PX, PY, SV = E("PF", "306"), E("PX", "-.62"), E("PY", "-20.15"), E("SP", "1.10"); VY0 = PY + SV * (F0 - PF) / 24; TX = E("TX", ".32"); VX0 = PX + (TX - PX) * (VY0 - PY) / (-2.0 - PY)
    for n, kind, h, lk, x, y, tx, sp, ph, gun in (("veerappan", "leader-tall", 1.80, "red_soft", VX0, VY0, TX, SV, .12, True), ("a", "gang-blanket", 1.70, "gang_dark", -1.75, -13.3 - .95 * 80 / 24, -.76, .95, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", 1.55, -12.4 - .95 * 80 / 24, 1.05, .95, .86, True)):
        f = walker(n, kind, h, lk, x, y, tx, -2.0, F0, sp, ph, gun); v = f if n == "veerappan" else v
    la, lb = only_him(v, "red_back", (1.6, -2.6, 2.6), E("RED", "8")), only_him(v, "red_side", (-2.0, .4, 2.2), E("RED2", "3")); men = {q: bpy.data.objects["ACV_" + q] for q in "ab"}; stop(men["a"], int(E("SA", "694"))); stop(men["b"], int(E("SB", "708"))); st = next(f for f in range(400, sc.frame_end) if (sc.frame_set(f) or v.location.y) > -.62); st = stop(v, st)      # 2 stay in the yard. He goes on, up the steps, to the door in the dark
    zs = lambda y: float(np.interp(y, [-2.62, -2.30, -2.00, -1.72], [0, .14, .28, .41])); cz = next(c for c in W.curves(v.animation_data.action) if c.data_path == "location" and c.array_index == 2); cy = next(c for c in W.curves(v.animation_data.action) if c.data_path == "location" and c.array_index == 1); up = np.array([zs(cy.evaluate(f)) for f in range(-20, sc.frame_end + 40)]); up = np.convolve(np.pad(up, 7, "edge"), np.hanning(17)[1:-1] / np.hanning(17).sum(), "valid")
    for k in cz.keyframe_points: k.co.y += float(up[int(round(k.co.x)) + 20])
    cz.update()
    for q in (la, lb):      # the dark of the verandah takes his colour
        e0 = q.data.energy
        for f, k in ((1, 1), (st - 62, 1), (st - 4, .16), (st + 26, .0)): q.data.energy = e0 * k; q.data.keyframe_insert("energy", frame=f)
elif SHOT == "GUEST":
    J = int(E("J", "262")); SPG = E("SP", ".95"); y0 = E("VY_", str(-3.95 - SPG * (J - 1 - F0) / 24)); xs = [(o.matrix_world @ Vector(c)).x for o in bpy.data.objects if o.name.startswith("ACV_gh_step") for c in o.bound_box]; xs = (min(xs) + max(xs)) / 2; log("steps at x", round(xs, 2))
    for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.78, "red_soft", E("VX_", ".42"), y0, .12, False), ("left", "leader-olive", 1.74, "police", E("VX_", ".42") - .86, y0 - .35, .60, True), ("right", "leader-olive", 1.72, "police", E("VX_", ".42") + E("RX_", ".50"), y0 - E("RY_", ".40"), .30, True)):
        f = walker(n, kind, h, lk, x, y, x - E("VX_", ".42") + xs, -3.2, F0, SPG, ph, gun); v = f if n == "veerappan" else v; men = [f] if n == "veerappan" else men + [f]
    only_him(v, "red_back", (1.4, -2.6, 2.6), E("RED", "7")); [gone(f, J) for f in men]      # the door stands open: nobody
bpy.context.view_layer.update(); mist_on([o for o in col.all_objects if o.type == "MESH"])
sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(q, "use", q.type == "OPTIX") for q in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.frame_set(F0); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
