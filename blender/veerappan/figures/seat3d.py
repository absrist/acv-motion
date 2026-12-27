"""Men who sit on a bench (PC, 27 Dec 2026). User, 17:35, about standing men that were cut at the hip: "The sitting position is weird here. Just make them sit normally". ChatGPT pictures of our own 3 men, sitting -> TRELLIS.2 -> .glb, as with the other figures.
    import people3d as PP, seat3d as ST
    f = ST.man("ACV_in_a", "gang-rifle-sitting", 1.70, "gang_dark", seat=.445, coll=col)      an empty on the FLOOR under his hips; he looks along +Y; seat = height of the bench over the floor (the shins are made that long); mirror=True turns left and right round
    f.location, f.rotation_euler.z                                                               put him anywhere
    ST.man(..., turn=30)                                                                        his head is turned 30 degrees to his left for good (user, 27 Dec, 18:12: "make the faces turn away from camera")
    ST.key(f, frame, lean=4, tilt=0, twist=0, turn=0, nod=0)                                      degrees: upper body forward, to his right, to his left (seen from above); head to his left, head down. Feet, legs and hands on the knees stay where they are
Kinds: leader-tall-sitting (Veerappan: forearms on his thighs), gang-rifle-sitting (rifle upright between his knees), man-lungi-sitting (hands on his knees). Only from behind or from the side with the head turned away: the face is a plain dark shape."""
import bpy, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people3d as PP
KEYS = dict(lean=8.0, tilt=8.0, twist=10.0, turn=15.0, nod=10.0)      # each key stands for that many degrees


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dark_face(me):
    """from the ears forward only a shadow (the plain front that people3d.no_face made)"""
    m = bpy.data.materials.get("PPL_face_shadow") or bpy.data.materials.new("PPL_face_shadow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .011, .010, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    w = np.empty(len(me.vertices), np.float32); me.attributes["noface"].data.foreach_get("value", w); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); top = np.maximum.reduceat(w[lv], st); ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", ix); ix[top > .01] = len(me.materials); me.materials.append(m); me.polygons.foreach_set("material_index", ix); me.update()


def man(name, kind, height=1.70, look="gang_dark", seat=.445, coll=None, mirror=False, dark=True, turn=0):
    f = PP.person(name, kind, height, mirror, coll); o = f.children[0]; me = o.data.copy(); me.name = "PPL_" + name; o.data = me; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); z0 = float(a[:, 2].min()); body = a[(a[:, 2] > z0 + .20) & (a[:, 2] < .80)]; yb = float(np.percentile(body[:, 1], .5)); under = a[(a[:, 1] > yb + .02) & (a[:, 1] < yb + .13) & (a[:, 2] > z0 + .10)]; zs = float(np.percentile(under[:, 2], .5)); xh = float(np.median(a[(a[:, 1] < yb + .13) & (a[:, 2] < zs + .10) & (a[:, 2] > zs), 0])); k = seat / height / (zs - z0)
    low = a[:, 2] < zs; a[low, 2] = zs - (zs - a[low, 2]) * k; me.vertices.foreach_set("co", a.ravel()); z1 = zs - (zs - z0) * k; yh = yb + .070; s = -1 if mirror else 1; o.location = (-xh * height * s, -yh * height, -z1 * height); print(f"[seat] {name}: seat {(zs - z0) * height:.3f} m -> {seat:.3f} m (shins x{k:.2f}), back {(yh - yb) * height:.2f} m behind the hips, knees {(a[(a[:, 2] > zs - .05) & (a[:, 2] < zs + .10), 1].max() - yh) * height:.2f} m in front, top of the head {(1 - z1) * height:.2f} m over the floor", flush=True)
    PP.look(f, look); dark_face(me) if dark else None
    # ---- a little life: the upper body moves over the hips, the head over the neck
    z = a[:, 2]; w = ease(zs + .05, zs + .27, z) * (1 - .92 * ease(.50, .58, z) * ease(yh + .12, yh + .20, a[:, 1]) * ease(.70, .60, z)); fore = ease(yh + .10, yh + .16, a[:, 1]) * ease(.70, .62, z); w = w * (1 - fore); P = np.array([xh, yh, zs + .04]); nr = PP.SIT[kind].get("near"); top = a[(z > .93) & (z < 1.0) & ((np.hypot(a[:, 0] - nr[0], a[:, 1] - nr[1]) < .10) if nr else (np.abs(a[:, 1] - yh) < .22))]; N = np.array([float(top[:, 0].mean()), float(top[:, 1].mean()) - .01, .84]); h = ease(.812, .868, z) * ease(.128, .102, np.hypot(a[:, 0] - N[0], a[:, 1] - N[1]))      # the head without the rifle beside it
    if turn:      # the head is turned for good (degrees to his left, seen from above): exact, so that it keeps its size
        t = np.radians(turn * s) * h; q = a - N; c, s_ = np.cos(t), np.sin(t); a[:, 0], a[:, 1] = N[0] + q[:, 0] * c - q[:, 1] * s_, N[1] + q[:, 0] * s_ + q[:, 1] * c; a = a.astype(np.float32); me.vertices.foreach_set("co", a.ravel()); me.update()
    o.shape_key_add(name="Basis", from_mix=False)
    def rot(axis, deg, piv, wt):
        t = math.radians(deg); c, s_ = math.cos(t), math.sin(t); q = a - piv; r = q.copy(); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]; r[:, i] = q[:, i] * c - q[:, j] * s_; r[:, j] = q[:, i] * s_ + q[:, j] * c; return a + (r - q) * wt[:, None]
    for nm, ax, d, pv, wt in (("lean", "x", -KEYS["lean"], P, w), ("tilt", "y", KEYS["tilt"], P, w), ("twist", "z", KEYS["twist"], P, w), ("turn", "z", KEYS["turn"], N, h), ("nod", "x", -KEYS["nod"], N, h)): kb = o.shape_key_add(name=nm, from_mix=False); kb.data.foreach_set("co", rot(ax, d, pv, wt).astype(np.float32).ravel()); kb.slider_min, kb.slider_max = -4, 4
    f["body"] = o.name; return f


def key(f, frame, **deg):
    o = bpy.data.objects[f["body"]]; s = -1 if f["mirror"] else 1
    for nm, d in deg.items(): kb = o.data.shape_keys.key_blocks[nm]; kb.value = d / KEYS[nm] * (s if nm in ("tilt", "twist", "turn") else 1); kb.keyframe_insert("value", frame=frame)
