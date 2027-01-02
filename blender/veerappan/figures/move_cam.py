"""A camera ride on the camera that a scene already has, 1 key for every picture (PC, 2 Jan 2027). Pure numbers: no other helper of the film is needed, so it also works inside an opened scene.
  ride(cam, keys, n, lens, fstop)   keys = [(t 0..1, place, looks at, sharp at[, lens])]; end = share of the clip after which the ride is over; r = soft start and end
  trunk(name, x, y, z0, r, h, mat)  a dark tree trunk close to the lens, something to slide past
  sway(root, n, seed)               somebody who stands is never quite still
  freeze(keep=())                   everything in an opened scene stays as it is at this picture
  hold(o, root)                     o goes with root from now on, without a jump"""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
def ease(x, r=.28):
    x = min(1, max(0, x)); v = 1 / (1 - r); return v * x * x / (2 * r) if x < r else (1 - v * (1 - x) ** 2 / (2 * r) if x > 1 - r else v * (x - r / 2))
def path(keys, u):
    n = len(keys); t = [k[0] for k in keys]; p = [Vector(k[1]) for k in keys]
    if n == 1: return p[0]
    if n == 2: return p[0].lerp(p[1], (u - t[0]) / (t[1] - t[0]))
    m = [None] * n
    for i in range(1, n - 1): m[i] = (p[i + 1] - p[i - 1]) / (t[i + 1] - t[i - 1])
    m[0] = (p[1] - p[0]) / (t[1] - t[0]) * 1.5 - m[1] * .5; m[-1] = (p[-1] - p[-2]) / (t[-1] - t[-2]) * 1.5 - m[-2] * .5; i = min(n - 2, max(0, next((k for k in range(n - 1) if u <= t[k + 1]), n - 2))); h = t[i + 1] - t[i]; s = (u - t[i]) / h
    return p[i] * (2 * s ** 3 - 3 * s ** 2 + 1) + m[i] * h * (s ** 3 - 2 * s ** 2 + s) + p[i + 1] * (3 * s ** 2 - 2 * s ** 3) + m[i + 1] * h * (s ** 3 - s ** 2)
def ride(cam, keys, n, lens=None, fstop=None, r=.18, end=1.0, warp=None, follow=None):
    """follow(f) -> Vector added to place, aim and focus (the camera goes along with somebody)"""
    sc = bpy.context.scene; cam.animation_data_clear(); cam.data.animation_data_clear(); [cam.constraints.remove(c) for c in list(cam.constraints)]; cam.parent = None; cam.rotation_mode = "QUATERNION"; cam.scale = (1, 1, 1); cd = cam.data; cd.shift_x = cd.shift_y = 0
    if lens: cd.lens = lens
    fo = bpy.data.objects.new("ACV_ride_focus", None); sc.collection.objects.link(fo); cd.dof.use_dof = True; cd.dof.focus_object = fo
    if fstop: cd.dof.aperture_fstop = fstop
    W = warp or (lambda x: ease(min(1, x / end), r)); qp = None; z = len(keys[0]) > 4
    for f in range(1, n + 1):
        u = W((f - 1) / max(1, n - 1)); a, b, c = (path([(k[0], k[i]) for k in keys], u) for i in (1, 2, 3)); s = follow(f) if follow else Vector(); q = (b - a).to_track_quat("-Z", "Y"); q = -q if qp is not None and q.dot(qp) < 0 else q; qp = q.copy(); cam.location = a + s; cam.rotation_quaternion = q; fo.location = c + s; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); fo.keyframe_insert("location", frame=f)
        if z: cd.lens = path([(k[0], (k[4], 0, 0)) for k in keys], u).x; cd.keyframe_insert("lens", frame=f)
    sc.camera = cam; sc.frame_start, sc.frame_end = 1, n; sc.render.fps = 24; return cam
def trunk(name, x, y, z0, r, h, mat, seed=1, lean=(0.0, 0.0), dark=None):
    """dark = how much of the bark's own light is left (.3 = a dark trunk against a lit scene)"""
    rs = random.Random(seed); bx, by, q1, q2 = rs.uniform(0, 6.28), rs.uniform(0, 6.28), rs.uniform(1.1, 1.7), rs.uniform(1.9, 2.8); knots = [(rs.uniform(.3, h), rs.uniform(0, 6.28), rs.uniform(.12, .30)) for _ in range(9)]; NA, NZ = 48, 160; a0 = [rs.uniform(0, 6.28) for _ in range(6)]; V = []
    for i in range(NZ):
        t = i / (NZ - 1); z = h * t; k = 1 + .55 * math.exp(-z / .22) - .22 * t
        for j in range(NA): an = 2 * math.pi * j / NA; w = 1 + .070 * math.sin(3 * an + a0[0] + .7 * z) + .045 * math.sin(7 * an + a0[1] - 1.1 * z) + .028 * math.sin(17 * an + a0[2] + 2.3 * z) + .16 * math.exp(-z / .16) * math.sin(5 * an + a0[3]) + sum(kh * math.exp(-((z - kz) / .09) ** 2) * max(0, math.cos(an - ka)) ** 4 for kz, ka, kh in knots); V.append((r * k * w * math.cos(an) + lean[0] * z + r * .32 * math.sin(q1 * z + bx), r * k * w * math.sin(an) + lean[1] * z + r * .25 * math.sin(q2 * z + by), z))
    F = [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(NZ - 1) for j in range(NA)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); uv = me.uv_layers.new(name="UVMap"); co = np.array(V)
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): uv.data[li].uv = ((vi % NA) / NA * 2, co[vi, 2] * .8)
    if dark is not None:
        mat = mat.copy(); mat.name = mat.name + "_near"; t = mat.node_tree
        for b in [q for q in t.nodes if q.type == "BSDF_PRINCIPLED"]:
            s_ = b.inputs["Base Color"]; m_ = t.nodes.new("ShaderNodeMix"); m_.data_type = "RGBA"; m_.blend_type = "MULTIPLY"; m_.inputs[0].default_value = 1; m_.inputs[7].default_value = (dark, dark, dark, 1); (t.links.new(s_.links[0].from_socket, m_.inputs[6]) if s_.links else setattr(m_.inputs[6], "default_value", s_.default_value)); t.links.new(m_.outputs[2], s_); b.inputs["Specular IOR Level"].default_value = .1; b.inputs["Coat Weight"].default_value = 0
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z0 - .05); return o
def sway(root, n, seed, deg=.32, every=12):
    r = random.Random(seed); root.rotation_mode = "XYZ"; r0 = root.rotation_euler.copy(); a, b, c = (r.uniform(0, 6.28) for _ in range(3)); k1, k2, k3 = r.uniform(4.6, 6.2), r.uniform(6.3, 8.4), r.uniform(8.8, 12.5)
    for k in range(1, n + every, every): t = k / 24; root.rotation_euler = (r0.x + math.radians(deg * .6 * math.sin(2 * math.pi * t / k1 + a)), r0.y + math.radians(deg * math.sin(2 * math.pi * t / k2 + b)), r0.z + math.radians(deg * 2.4 * math.sin(2 * math.pi * t / k3 + c))); root.keyframe_insert("rotation_euler", frame=k)
def freeze(keep=()):
    D = bpy.data; n = 0
    for group in (D.objects, D.lights, D.cameras, D.materials, D.worlds, D.node_groups, D.shape_keys, D.meshes, D.curves):
        for i in group:
            if i.name.startswith(tuple(keep)) if keep else False: continue
            for q in (i, getattr(i, "node_tree", None)):
                if q is not None and getattr(q, "animation_data", None): q.animation_data_clear(); n += 1
    return n
def hold(o, root): bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted(); o.matrix_basis = m
