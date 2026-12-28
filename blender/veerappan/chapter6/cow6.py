"""Our own cow (PC, 27 Dec 2026): the grey hill cattle of the south, a hump, a deep fold under the neck, long horns that go up and back. Low-poly shape, 1 smooth body on bones, a real 4-beat walk. No marks.
    from cow6 import cow
    arm = cow("ACV_cow_1", skin, horn, hoof, x0, y0, yaw, zfun, frames=300, speed=.85, phase=.0, scale=1.0, seed=1, head=0.0)      # walks from (x0, y0) along yaw (0 = +x)
Real sizes: about 1.25 m at the shoulder, 2.1 m long. A walking cow has 2 or 3 feet on the ground at any time; the feet follow each other: hind left, front left, hind right, front right."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

SHO, HIP = 1.02, 1.04      # heights of the front and the hind joint
FRONT, HIND = .44, -.56    # their places along the body (x = forward)
BODY = [(-.805, 1.09, .88, .07), (-.77, 1.165, .79, .155), (-.67, 1.20, .71, .215), (-.52, 1.205, .665, .250), (-.33, 1.185, .620, .282), (-.08, 1.175, .585, .298), (.14, 1.185, .580, .288), (.32, 1.205, .600, .262), (.46, 1.205, .635, .228), (.57, 1.175, .70, .185), (.66, 1.11, .79, .115)]      # x, top, bottom, half the width
NECK = [(.42, 1.030, .235, .165), (.60, 1.075, .205, .128), (.76, 1.130, .170, .104), (.89, 1.185, .142, .092), (.99, 1.222, .118, .088)]      # x, z, half the height, half the width
FOLD = [(.985, 1.165, 1.075, .032), (.91, 1.12, .975, .028), (.82, 1.06, .870, .026), (.72, .99, .765, .028), (.61, .90, .675, .034), (.51, .80, .620, .048), (.42, .75, .615, .050)]      # the deep fold under the neck: x, top, bottom, half the thickness
SKULL = [(.00, .075, .068, 0), (.06, .104, .090, -.004), (.14, .117, .100, -.012), (.22, .110, .086, -.016), (.30, .088, .067, -.010), (.38, .069, .057, -.004), (.44, .063, .061, 0), (.485, .054, .058, 0), (.512, .032, .038, 0)]; HA, HD, HU = Vector((.98, 0, 1.235)), Vector((.788, 0, -.616)), Vector((.616, 0, .788))      # along the head from the poll to the nose
HUMP = ((.385, 0, 1.235), (.150, .082, .130))
FLANK = []; SKIN = (.5, 12)      # FLANK: more volumes of the body, as ((x, y, z), (rx, ry, rz)); SKIN: the smoothing after the bones
LEG = {"h": [(.40, -.63, .05), (.52, -.635, .052), (.66, -.57, .090), (.82, -.53, .150), (1.02, -.54, .175)], "f": [(.40, .444, .046), (.45, .44, .050), (.62, .44, .066), (.80, .45, .105), (1.02, .46, .130)]}      # height, middle, half the width of a leg seen from the side
EDGE = dict(hf=(-.02, .06), hb=(.10, .10), ff=(-.02, .06), fb=(-.02, .06))      # the skin goes along with the leg only as far as the leg itself reaches: (from, over) outside its front and its back edge. (29 Dec: before, 15 cm of belly turned up with the thigh at every step and left a dark arch)


def _limb(bm, pts):
    n = 14; rings = []
    for x, y, z, rx, ry in pts: rings.append([bm.verts.new((x + rx * math.cos(2 * math.pi * k / n), y + ry * math.sin(2 * math.pi * k / n), z)) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def _loft(bm, secs, n=30):      # secs: (centre, up, half height, half width)
    rings = [[bm.verts.new(c + u * (hh * math.sin(2 * math.pi * k / n)) + Vector((0, 1, 0)) * (hw * math.cos(2 * math.pi * k / n))) for k in range(n)] for c, u, hh, hw in secs]
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def _body(name, col):
    bm = bmesh.new(); Z = Vector((0, 0, 1)); fine = lambda rows, m: [tuple(np.interp(t, range(len(rows)), [r[j] for r in rows]) for j in range(len(rows[0]))) for t in np.linspace(0, len(rows) - 1, m)]
    _loft(bm, [(Vector((x, 0, (t + b) / 2)), Z, (t - b) / 2, w) for x, t, b, w in fine(BODY, 34)]); _loft(bm, [(Vector((x, 0, (t + b) / 2)), Z, (t - b) / 2, w) for x, t, b, w in fine(FOLD, 24)]); nk = fine(NECK, 16); _loft(bm, [(Vector((x, 0, z)), (lambda d: Vector((-d.z, 0, d.x)))((Vector((nk[min(i + 1, 15)][0], 0, nk[min(i + 1, 15)][1])) - Vector((nk[max(i - 1, 0)][0], 0, nk[max(i - 1, 0)][1]))).normalized()), hh, hw) for i, (x, z, hh, hw) in enumerate(nk)]); _loft(bm, [(HA + HD * s_ + HU * o_, HU, hh, hw) for s_, hh, hw, o_ in fine(SKULL, 24)])
    vs = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1)["verts"]; bmesh.ops.scale(bm, vec=HUMP[1], verts=vs); bmesh.ops.translate(bm, vec=HUMP[0], verts=vs)
    for s in (-1, 1):
        for (x, y, z), r in FLANK: vs = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1)["verts"]; bmesh.ops.scale(bm, vec=r, verts=vs); bmesh.ops.translate(bm, vec=(x, s * y, z), verts=vs)
    for s in (-1, 1):      # front: straight, a knee at .43; hind: a strong thigh, the hock at .50 points back
        _limb(bm, [(FRONT + .02, s * .150, 1.02, .130, .070), (FRONT + .01, s * .150, .80, .105, .066), (FRONT, s * .142, .62, .066, .052), (FRONT, s * .138, .45, .050, .046), (FRONT + .004, s * .137, .40, .046, .043), (FRONT, s * .136, .26, .031, .031), (FRONT, s * .136, .13, .035, .035), (FRONT + .012, s * .136, .085, .043, .042), (FRONT + .016, s * .137, .055, .040, .039), (FRONT + .018, s * .137, .032, .034, .034), (FRONT + .018, s * .137, .012, .026, .026)])
        _limb(bm, [(HIND + .02, s * .150, 1.02, .175, .085), (HIND + .03, s * .160, .82, .150, .078), (HIND - .01, s * .150, .66, .090, .058), (HIND - .075, s * .142, .52, .052, .042), (HIND - .085, s * .140, .46, .046, .038), (HIND - .060, s * .138, .30, .034, .033), (HIND - .040, s * .138, .13, .037, .037), (HIND - .024, s * .138, .085, .044, .043), (HIND - .019, s * .137, .055, .040, .039), (HIND - .018, s * .137, .032, .034, .034), (HIND - .018, s * .137, .012, .026, .026)])
    me = bpy.data.meshes.new(name + "_b"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name + "_b", me); col.objects.link(ob); rm = ob.modifiers.new("f", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = .016; rm.use_smooth_shade = True; sm = ob.modifiers.new("s", "SMOOTH"); sm.factor = .8; sm.iterations = 12
    dg = bpy.context.evaluated_depsgraph_get(); body = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return body


def _tube(pts, rad, n=10):
    V, F = [], []; a = None      # the ring's own x axis is carried along the curve: a fresh orthogonal() for every ring flips on a bend and pinches the horn in two
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized(); b = d.cross(a); V += [p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * rad[i] for k in range(n)]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pts) - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((len(pts) - 1) * n + k for k in range(n))]; return V, F


_CACHE = {}
def cow(name, skin, horn, hoof, x0, y0, yaw, zfun, frames=300, speed=.85, phase=0.0, scale=1.0, seed=0, head=0.0, turn=None, col=None, foot=None):      # foot(x, y) = the height of the ground a hoof stands on (default: zfun)
    col = col or bpy.context.scene.collection; rr = random.Random(seed)
    if "body" not in _CACHE: _CACHE["body"] = _body(name, col)
    me = _CACHE["body"].copy(); me.materials.clear(); me.materials.append(skin); [setattr(p, "use_smooth", True) for p in me.polygons]
    ad = bpy.data.armatures.new(name + "_rig"); arm = bpy.data.objects.new(name + "_rig", ad); col.objects.link(arm); bpy.ops.object.select_all(action="DESELECT") if bpy.context.view_layer.objects.active else None; bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    def bone(nm, a, b, par=None):
        e = ad.edit_bones.new(nm); e.head, e.tail = Vector(a), Vector(b); e.roll = 0
        if par: e.parent = ad.edit_bones[par]
    bone("body", (-.6, 0, 1.0), (.5, 0, 1.0)); bone("neck", (.54, 0, 1.05), (.97, 0, 1.20), "body"); bone("head", (.97, 0, 1.20), (1.36, 0, .93), "neck")
    for s, t in ((1, "L"), (-1, "R")):
        bone("fu" + t, (FRONT, s * .145, .92), (FRONT, s * .138, .43), "body"); bone("fl" + t, (FRONT, s * .138, .43), (FRONT, s * .136, .10), "fu" + t); bone("ff" + t, (FRONT, s * .136, .10), (FRONT + .03, s * .136, .0), "fl" + t)
        bone("hu" + t, (HIND + .03, s * .15, .94), (HIND - .08, s * .141, .49), "body"); bone("hl" + t, (HIND - .08, s * .141, .49), (HIND - .035, s * .138, .10), "hu" + t); bone("hf" + t, (HIND - .035, s * .138, .10), (HIND + .0, s * .138, .0), "hl" + t); bone("ear" + t, (.985, s * .08, 1.225), (.94, s * .23, 1.205), "head")
    tl = [(-.77, 0, 1.12), (-.84, 0, 1.0), (-.862, 0, .84), (-.866, 0, .68), (-.862, 0, .54), (-.858, 0, .36)]
    for i in range(5): bone(f"tail{i}", tl[i], tl[i + 1], f"tail{i - 1}" if i else "body")
    bpy.ops.object.mode_set(mode="OBJECT"); J = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ad.bones}
    ob = bpy.data.objects.new(name + "_body", me); col.objects.link(ob); G = {b.name: ob.vertex_groups.new(name=b.name) for b in ad.bones if not b.name.startswith(("tail", "ear"))}; st = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
    for v in me.vertices:
        c = v.co; W = {}
        if c.x > .50 and c.z > .64: a = st((c.x - .50) / .24) * st((c.z - .64) / .12); h = st((c.x - .90) / .14); W = {"body": 1 - a, "neck": a * (1 - h), "head": a * h}
        else:
            t = "L" if c.y > 0 else "R"; fr = abs(c.x - FRONT) < abs(c.x - HIND); u, l, f_, (kz, top) = ("fu", "fl", "ff", (.43, .86)) if fr else ("hu", "hl", "hf", (.49, .94)); cx = FRONT if fr else HIND; dx_ = c.x - cx; pr = LEG["f" if fr else "h"]; lx, lw = (float(np.interp(c.z, [q[0] for q in pr], [q[n_] for q in pr])) for n_ in (1, 2)); (f0, f1), (b0, b1) = (EDGE["ff"], EDGE["fb"]) if fr else (EDGE["hf"], EDGE["hb"]); near = 1 - (st((c.x - lx - lw - f0) / f1) if c.x > lx else st((lx - lw - c.x - b0) / b1)) if c.z > .55 else 1.0      # under the belly there is only leg
            leg = near * (1 - st((c.z - (top - .30)) / .26)) * st((abs(c.y) - .03) / .05 + (1 if c.z < .55 else 0))
            k = 1 - st((c.z - (kz - .045)) / .09); fo = 1 - st((c.z - .07) / .06); W = {"body": 1 - leg, u + t: leg * (1 - k), l + t: leg * k * (1 - fo), f_ + t: leg * k * fo}
        for g, w in W.items():
            if w > .001: G[g].add([v.index], w, "REPLACE")
    def rig(o, groups=None):
        for g in groups or (): o.vertex_groups.new(name=g).add(list(range(len(o.data.vertices))), 1, "REPLACE")
        m = o.modifiers.new("rig", "ARMATURE"); m.object = arm; o.parent = arm
    rig(ob); cs = ob.modifiers.new("skin", "CORRECTIVE_SMOOTH"); cs.factor, cs.iterations = SKIN; cs.use_only_smooth = False
    def part(nm, V, F, mat, bone_, smooth=True): q = bpy.data.meshes.new(nm); q.from_pydata([tuple(v) for v in V], [], F); q.materials.append(mat); [setattr(p, "use_smooth", smooth) for p in q.polygons]; o = bpy.data.objects.new(nm, q); col.objects.link(o); rig(o, [bone_]); return o
    for s, t in ((1, "L"), (-1, "R")):
        ln = .40 + rr.uniform(-.06, .08); hp = [Vector((.985, s * .050, 1.285)) + Vector((-.10 * u - .20 * u * u, s * (.10 * u + .05 * math.sin(u * math.pi)), ln * u + .02 * math.sin(u * 3))) for u in np.linspace(0, 1, 14)]; part(f"{name}_horn{t}", *_tube(hp, [.028 * (1 - u) ** .7 + .004 for u in np.linspace(0, 1, 14)]), horn, "head")
        V, F = [], []; n1, n2 = 9, 4
        for i in range(n1 + 1):
            u = i / n1; w = .042 * math.sin(math.pi * min(1, .15 + .85 * u)) ** .7 * (1 - u ** 6)
            for k in range(n2 + 1): e = k / n2 * 2 - 1; V.append((.985 - .05 * u + e * w * .8, s * (.075 + .165 * u), 1.222 - .035 * u + e * w * .45 - .02 * (1 - e * e)))
        F = [(i * (n2 + 1) + k, i * (n2 + 1) + k + 1, (i + 1) * (n2 + 1) + k + 1, (i + 1) * (n2 + 1) + k) for i in range(n1) for k in range(n2)]; e_ = part(f"{name}_ear{t}", V, F, skin, "ear" + t); e_.modifiers.new("t", "SOLIDIFY").thickness = .008
        for b_, x in (("ff", FRONT + .018), ("hf", HIND - .018)): part(f"{name}_hoof{b_}{t}", *_tube([Vector((x, s * .137, z)) for z in (.105, .080, .055, .03, .0)], [.030, .038, .045, .050, .056], 14), hoof, b_ + t)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=.016); bmesh.ops.translate(bm, vec=(1.105, s * .090, 1.165), verts=bm.verts); q = bpy.data.meshes.new(f"{name}_eye{t}"); bm.to_mesh(q); bm.free(); q.materials.append(hoof); o = bpy.data.objects.new(f"{name}_eye{t}", q); col.objects.link(o); rig(o, ["head"])
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1); bmesh.ops.scale(bm, vec=(.036, .054, .044), verts=bm.verts); bmesh.ops.translate(bm, vec=(1.366, 0, .934), verts=bm.verts); q = bpy.data.meshes.new(f"{name}_nose"); bm.to_mesh(q); bm.free(); q.materials.append(hoof); o = bpy.data.objects.new(f"{name}_nose", q); col.objects.link(o); rig(o, ["head"])
    TP_ = [Vector(tl[i]).lerp(Vector(tl[i + 1]), u) for i in range(5) for u in (0, .33, .66)] + [Vector(tl[5])]; rad = [.022 * (1 - i / 15) + .008 + (.024 * math.sin(math.pi * (i - 10.5) / 5.5) if i > 10 else 0) for i in range(16)]; V, F = _tube(TP_, rad, 8); q = bpy.data.meshes.new(name + "_tail"); q.from_pydata([tuple(v) for v in V], [], F); q.materials.append(skin); q.materials.append(hoof); [setattr(p, "use_smooth", True) for p in q.polygons]; o = bpy.data.objects.new(name + "_tail", q); col.objects.link(o)
    for i, p in enumerate(q.polygons): p.material_index = 1 if i // 8 >= 11 and i < 120 else 0
    TG = [o.vertex_groups.new(name=f"tail{i}") for i in range(5)]
    for v in q.vertices: z = (1.12 - v.co.z) / .76 * 5; i = min(4, max(0, int(z))); f = z - i; TG[i].add([v.index], 1 - .5 * max(0, (f - .6) / .4), "REPLACE"); i < 4 and f > .6 and TG[i + 1].add([v.index], .5 * (f - .6) / .4, "REPLACE")
    rig(o)
    # ------------------------------------------------------------ the walk. Each foot: 64% on the ground (it slides back at exactly the speed of the body), 36% in the air
    pb = arm.pose.bones; [setattr(b, "rotation_mode", "XYZ") for b in pb]; ST = 1.30 * scale; T = ST / speed; DUTY = .64; PH = {"hL": 0.0, "fL": .25, "hR": .5, "fR": .75}; arm.scale = (scale,) * 3; hd = yaw; px, py = x0, y0; dt = 1 / 24; ph0 = phase
    def two(hip, ank, l1, l2, bend):      # the angles of 2 bones that reach from the hip to the ankle (in the plane of the walk)
        dx, dz = ank[0] - hip[0], ank[1] - hip[1]; d = min(math.hypot(dx, dz), (l1 + l2) * .9995); a = math.atan2(dx, -dz); c1 = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); u = a + bend * c1; kx, kz = hip[0] + l1 * math.sin(u), hip[1] - l1 * math.cos(u); return u, math.atan2(ank[0] - kx, -(ank[1] - kz))
    rest = {}
    for t in "LR":
        for a, b, c in (("fu", "fl", "ff"), ("hu", "hl", "hf")): rest[a + t] = [(lambda h, e: (math.atan2(e.x - h.x, -(e.z - h.z)), (e - h).length))(*J[q + t]) for q in (a, b, c)]
    for f in range(1, frames + 1):
        tm = (f - 1) * dt
        if turn: hd = yaw + turn(f)
        if f > 1: px += speed * dt * math.cos(hd); py += speed * dt * math.sin(hd)
        cyc = ph0 + tm / T; bob = .012 * math.cos(4 * math.pi * (cyc + .10)); z = zfun(px, py); zf = zfun(px + math.cos(hd) * .5 * scale, py + math.sin(hd) * .5 * scale); zb = zfun(px - math.cos(hd) * .62 * scale, py - math.sin(hd) * .62 * scale); pit = math.atan2(zf - zb, 1.12 * scale)
        arm.location = (px, py, (zf * .55 + zb * .45) + (bob - .012) * scale); arm.rotation_euler = (math.radians(1.1) * math.sin(2 * math.pi * cyc), -pit, hd); arm.keyframe_insert("location", frame=f); arm.keyframe_insert("rotation_euler", frame=f)
        for leg in ("fL", "fR", "hL", "hR"):
            t = leg[1]; a, b, c = (("fu", "fl", "ff") if leg[0] == "f" else ("hu", "hl", "hf")); p = (cyc - PH[leg]) % 1.0; mid = (FRONT if leg[0] == "f" else HIND + .02); S_ = ST / scale; 
            if p < DUTY: q = p / DUTY; ax = mid + S_ * DUTY * (.5 - q); lift = 0.0; roll = math.radians(34) * max(0.0, (q - .80) / .20) ** 1.6 - math.radians(6) * max(0, .12 - q) / .12
            else: q = (p - DUTY) / (1 - DUTY); e = q * q * (3 - 2 * q); ax = mid + S_ * DUTY * (e - .5); lift = (.105 if leg[0] == "f" else .085) * math.sin(math.pi * q ** .8); roll = math.radians(34) * (1 - q) ** 1.2 + math.radians(20) * math.sin(math.pi * q) - math.radians(6) * q ** 4
            sd = .137 * (1 if t == "L" else -1); wz = arm.location.z + scale * (ax * math.sin(pit) + sd * math.sin(arm.rotation_euler.x)); gl = ((foot or zfun)(px + (math.cos(hd) * ax - math.sin(hd) * sd) * scale, py + (math.sin(hd) * ax + math.cos(hd) * sd) * scale) - wz) / (scale * math.cos(pit))      # each hoof stands on the ground under it (27 Dec: they sank up to 4 cm)
            ank = (ax, .10 * math.cos(roll) + max(.074 * math.sin(roll), -.038 * math.sin(roll)) + lift + gl); h0 = J[a + t][0]; (r1, l1), (r2, l2), (r3, _) = rest[a + t]; u, w = two((h0.x, h0.z), ank, l1, l2, 1 if leg[0] == "f" else -1); pb[a + t].matrix_basis.identity(); an = {a + t: u - r1, b + t: (w - r2) - (u - r1), c + t: roll * -1 - (w - r2)}
            for bn, v in an.items():      # every bone turns about the world's y axis: put into the bone's own axes
                ax_ = ad.bones[bn].matrix_local.to_3x3().inverted() @ Vector((0, 1, 0)); pb[bn].rotation_mode = "QUATERNION"; q_ = Matrix.Rotation(-v, 3, ax_).to_quaternion(); pb[bn].rotation_quaternion = q_; pb[bn].keyframe_insert("rotation_quaternion", frame=f)
        def setx(bn, axis, v): ax_ = ad.bones[bn].matrix_local.to_3x3().inverted() @ Vector(axis); pb[bn].rotation_mode = "QUATERNION"; pb[bn].rotation_quaternion = Matrix.Rotation(v, 3, ax_).to_quaternion(); pb[bn].keyframe_insert("rotation_quaternion", frame=f)
        nod = math.radians(3.2) * math.sin(4 * math.pi * (cyc + .05)); setx("neck", (0, 1, 0), nod + math.radians(head)); setx("head", (0, 1, 0), -nod * .6 - math.radians(head) * .5 + math.radians(1.5) * math.sin(tm * .9 + seed))
        for i in range(5): setx(f"tail{i}", (1, 0, 0), math.radians(3 + 2.2 * i) * math.sin(tm * 2.1 + seed - i * .7) * (.5 + .5 * math.sin(tm * .45 + seed * 2)))
        for s, t in ((1, "L"), (-1, "R")): fl = max(0, math.sin(tm * 1.1 + seed * 1.3 + (0 if s > 0 else 1.2))) ** 10; setx("ear" + t, (1, 0, 0), s * math.radians(-6 - 26 * fl * abs(math.sin(tm * 9))))
    return arm
