"""Asian elephants with one smooth body and real bones (Mac, 2026-12-21; user: "Get the elephant's shape right, add some
motion to them, like a little tail wiggle, or trunks movement").

Shape: ChatGPT's model sheet (03 Storyboard/GPT References/10 Flashback 1 fixes/GPT_FB1_S06a_asian_elephant_modelsheet_v1.png):
the twin-domed head is the highest point, the back is arched (highest at the middle), small rounded ears, column legs
with a slight knee bend, broad round feet, a long trunk hanging straight with a small curl at the tip, the tail with a
tuft down to the hocks. Bull 2.8 m at the shoulder; the cow and calf are the same build scaled (the calf's head larger).

How: a skeleton of points with radii -> Blender's Skin modifier makes one closed body -> a level of subdivision ->
applied, UV'd in metres -> an armature (body, head, trunk x6, tail x4, ears) with smooth weights -> animated with slow
sine waves (trunk sway and tip curl, tail swish, ear flaps, a little head nod and breathing), each animal on its own phase.

    import fb1_elephant_rig as E
    parts, arm = E.elephant("ACV_ele_bull", skin_mat, scale=1.0, tusks=True, ivory=ivory, nail=nail, eye=eye, frames=384, seed=1)
    E.place(arm, (x, y), yaw, z)          # everything is parented to arm
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

# rounded volumes (centre, half sizes) read off the model sheet's bull; "H" = part of the head group (scaled by head_k)
VOLS = [("B", (-0.15, 0, 1.95), (1.50, 0.80, 0.80)), ("B", (-1.20, 0, 1.92), (0.62, 0.70, 0.78)), ("B", (0.70, 0, 1.85), (0.75, 0.72, 0.82)),
        ("B", (-0.35, 0, 2.32), (1.05, 0.60, 0.52)), ("B", (0.72, 0, 2.22), (0.55, 0.56, 0.50)), ("B", (-0.10, 0, 1.50), (1.05, 0.72, 0.42)),
        ("B", (1.22, 0, 2.15), (0.45, 0.50, 0.55)),
        ("H", (1.62, 0, 2.24), (0.50, 0.48, 0.56)), ("H", (1.58, 0.17, 2.55), (0.32, 0.26, 0.28)), ("H", (1.58, -0.17, 2.55), (0.32, 0.26, 0.28)),
        ("H", (1.95, 0, 2.14), (0.30, 0.36, 0.50)), ("H", (1.80, 0, 1.80), (0.38, 0.33, 0.28)),
        ("H", (1.74, 0.30, 2.00), (0.30, 0.20, 0.35)), ("H", (1.74, -0.30, 2.00), (0.30, 0.20, 0.35))]
# legs: (x, |y|, top z, top radius, bottom radius); feet are flattened discs
LEGS = [(0.85, 0.42, 1.70, 0.38, 0.29), (-1.15, 0.43, 1.70, 0.40, 0.28)]
NECK = Vector((1.25, 0.0, 2.15))


def skeleton(head_k=1.0):
    """the points the bones and parts hang on (bull metres)"""
    hk = head_k; H = lambda v: NECK + (Vector(v) - NECK) * hk
    P = {"loin": Vector((-0.85, 0, 2.0)), "chest": Vector((0.45, 0, 1.95)), "neck": NECK.copy(), "head": H((1.62, 0, 2.24)),
         "brow": H((2.02, 0, 2.05)), "jaw": H((1.85, 0, 1.75))}
    tr = [(2.02, 2.05), (2.16, 1.70), (2.24, 1.34), (2.27, 0.98), (2.27, 0.64), (2.30, 0.34), (2.40, 0.14)]
    b = P["brow"]
    for i, (x, z) in enumerate(tr): P[f"tr{i}"] = Vector((b.x + (x - 2.02), 0, z if i else b.z))
    for i, (x, z) in enumerate(((-1.86, 2.12), (-1.97, 1.82), (-2.01, 1.48), (-2.01, 1.16), (-2.00, 0.90))): P[f"ta{i}"] = Vector((x, 0, z))
    P["tailroot"] = Vector((-1.62, 0, 2.18))
    return P


def _body_mesh(name, head_k):
    hk = head_k; bm = bmesh.new()
    for g, c, h in VOLS:
        c = Vector(c); h = Vector(h)
        if g == "H": c = NECK + (c - NECK) * hk; h = h * hk
        vs = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)["verts"]
        bmesh.ops.scale(bm, vec=h, verts=vs); bmesh.ops.translate(bm, vec=c, verts=vs)
    for x, y, top, rt, rb in LEGS:                               # each leg one loft: thigh/shoulder narrowing to the knee, the wrist, a broad foot
        front = x > 0
        prof = ((0.00, 1.18, 1.18, 0.00), (0.10, 1.16, 1.14, 0.00), (0.22, 1.00, 1.00, 0.00), (0.45, 0.98, 0.96, 0.01),
                (0.62, 1.06 if front else 1.0, 1.02, 0.02 if front else -0.02), (0.85, 1.04, 0.98, 0.0), (1.10, 1.18, 1.02, -0.02),
                (1.35, 1.45, 1.10, -0.04 if front else 0.05), (1.60, 1.75, 1.15, -0.06 if front else 0.10), (1.85, 1.95, 1.10, -0.06 if front else 0.12))
        for sg in (1, -1):
            rings = []
            for z, kx, ky, dx in prof:
                rx, ry = rb * kx, rb * ky
                rings.append([bm.verts.new((x + dx + rx * math.cos(2 * math.pi * k / 24), sg * y + ry * math.sin(2 * math.pi * k / 24), z)) for k in range(24)])
            for r0, r1 in zip(rings, rings[1:]):
                for k in range(24): bm.faces.new((r0[k], r0[(k + 1) % 24], r1[(k + 1) % 24], r1[k]))
            bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name + "_blob"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name + "_blob", me); bpy.context.scene.collection.objects.link(ob)
    rm = ob.modifiers.new("fuse", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.03; rm.use_smooth_shade = True
    sm = ob.modifiers.new("soften", "SMOOTH"); sm.factor = 0.9; sm.iterations = 26
    dg = bpy.context.evaluated_depsgraph_get(); body = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    bmf = bmesh.new(); bmf.from_mesh(body)                       # flatten the soles so the feet stand on the ground
    for v in bmf.verts:
        if v.co.z < 0.02: v.co.z = 0.0
    bmf.to_mesh(body); bmf.free()
    return body, skeleton(head_k)


def _uv_metres(me):
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0].data
    for p in me.polygons:
        ax = max(range(3), key=lambda k: abs(p.normal[k])); a, b = [k for k in range(3) if k != ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co[a], co[b])


def _ear_mesh(name, side, hinge, hk):
    """an Asian elephant ear: a rounded plate the shape of a map of India, lying along the side of the head,
    its front edge on the hinge, the back edge standing a little off the neck, the lobe at the bottom"""
    prof = [(0.00, 0.10), (-0.18, 0.16), (-0.40, 0.10), (-0.55, -0.10), (-0.58, -0.35), (-0.48, -0.58), (-0.30, -0.70),
            (-0.14, -0.80), (-0.04, -0.70), (0.02, -0.45), (0.03, -0.15)]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(hinge + Vector((px * 1.25 * hk, side * (0.02 + 0.20 * max(0.0, -px) ** 1.4) * hk, pz * 1.2 * hk))) for px, pz in prof]
    f = bm.faces.new(vs if side < 0 else vs[::-1])
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x, lp.vert.co.z)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.045 * hk; so.offset = 0
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 3; sd.render_levels = 3
    return ob


def _tube(name, path, radii, n=12):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rings = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * radii[i]) for k in range(n)])
    for i in range(len(path) - 1):
        for k in range(n):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))
            for lp in f.loops: lp[uvl].uv = (k / n, i / len(path))
    bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def _seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9))); return (a + ab * t - p).length


def _weights_along(ob, chain, before="head"):
    """weight a tube's vertices to a chain of bones by where they sit along it (smooth hand-over at the joints)"""
    pts = chain
    seglen = [(pts[i + 1][1] - pts[i][1]).length for i in range(len(pts) - 1)]
    groups = {nm: ob.vertex_groups.new(name=nm) for nm, _ in pts[:-1]}
    if before: groups[before] = ob.vertex_groups.new(name=before)
    for v in ob.data.vertices:
        best = min(range(len(pts) - 1), key=lambda i: _seg_dist(v.co, pts[i][1], pts[i + 1][1]))
        a, b_ = pts[best][1], pts[best + 1][1]; ab = b_ - a
        t = max(0.0, min(1.0, (v.co - a).dot(ab) / max(ab.length_squared, 1e-9)))
        nm = pts[best][0]
        if best == 0 and t < 0.25 and before:                       # the root of the tube blends into the head / body
            w = t / 0.25; groups[nm].add([v.index], w, "REPLACE"); groups[before].add([v.index], 1 - w, "REPLACE"); continue
        if t < 0.2 and best > 0:                                     # blend with the bone before at each joint
            w = 0.5 + t / 0.4; groups[nm].add([v.index], w, "REPLACE"); groups[pts[best - 1][0]].add([v.index], 1 - w, "REPLACE"); continue
        groups[nm].add([v.index], 1.0, "REPLACE")


def elephant(name, skin, scale=1.0, head_k=1.0, tusks=False, ivory=None, nail=None, eye=None, frames=384, seed=0,
             trunk_amp=1.0, tail_amp=1.0, ear_amp=1.0, drink=False):
    rr = random.Random(seed); hk = head_k
    body_me, P = _body_mesh(name, head_k)
    sc = bpy.context.scene
    # ---------------------------------------------------------------- bones
    ad = bpy.data.armatures.new(name + "_rig"); arm = bpy.data.objects.new(name + "_rig", ad); sc.collection.objects.link(arm)
    for o in sc.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    def bone(nm, a, b, parent=None):
        eb = ad.edit_bones.new(nm); eb.head = a; eb.tail = b; eb.roll = 0.0
        if parent: eb.parent = ad.edit_bones[parent]; eb.use_connect = False
        return nm
    bone("root", P["loin"], P["chest"]); bone("head", P["neck"], P["brow"], "root")
    prev = "head"
    for i in range(6): prev = bone(f"trunk{i}", P[f"tr{i}"], P[f"tr{i+1}"], prev)
    prev = "root"; tl = ["tailroot"] + [f"ta{i}" for i in range(5)]
    for i in range(5): prev = bone(f"tail{i}", P[tl[i]], P[tl[i + 1]], prev)
    hinges = {}
    for s_, sg in (("L", 1), ("R", -1)):
        hp = P["head"] + Vector((-0.30 * hk, sg * 0.50 * hk, 0.26 * hk)); hinges[s_] = hp
        bone(f"ear{s_}", hp, hp + Vector((0, 0, -0.6 * hk)), "head")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = []
    def attach(ob, groups):
        for nm, w in groups:
            g = ob.vertex_groups.get(nm) or ob.vertex_groups.new(name=nm); g.add(list(range(len(ob.data.vertices))), w, "REPLACE")
        m = ob.modifiers.new("rig", "ARMATURE"); m.object = arm; ob.modifiers.move(len(ob.modifiers) - 1, 0)
        ob.parent = arm; parts.append(ob)
    # ---------------------------------------------------------------- the body: legs and trunk-of-body on root, the head mass on head
    body = bpy.data.objects.new(name + "_body", body_me); sc.collection.objects.link(body)
    body_me.materials.append(skin); _uv_metres(body_me)
    gr = body.vertex_groups.new(name="root"); gh = body.vertex_groups.new(name="head")
    x0, x1 = NECK.x - 0.15, NECK.x + 0.25 * hk
    for v in body_me.vertices:
        t = 0.0 if v.co.z < 1.45 else max(0.0, min(1.0, (v.co.x - x0) / (x1 - x0))); t = t * t * (3 - 2 * t)
        if t < 1: gr.add([v.index], 1 - t, "REPLACE")
        if t > 0: gh.add([v.index], t, "REPLACE")
    m = body.modifiers.new("rig", "ARMATURE"); m.object = arm; body.parent = arm; parts.append(body)
    # ---------------------------------------------------------------- trunk and tail: tubes on their bone chains
    tp = [P[f"tr{i}"] for i in range(7)]
    path = []
    for i in range(6):
        for u in np.linspace(0, 1, 6, endpoint=False): path.append(tp[i].lerp(tp[i + 1], u))
    path.append(tp[6] + Vector((0.08, 0, 0.04)))                   # the small curl at the tip
    path = [path[0] + Vector((-0.25 * hk, 0, 0.12 * hk))] + path    # start inside the head
    rad = list(np.interp(np.linspace(0, 1, len(path)), [0, 0.1, 0.5, 1], [0.30 * hk, 0.24 * hk, 0.15 * hk, 0.075 * hk]))
    trunk = _tube(name + "_trunk", path, rad, n=16); trunk.data.materials.append(skin); _uv_metres(trunk.data)
    _weights_along(trunk, [(f"trunk{i}", tp[i]) for i in range(6)] + [("end", tp[6] + Vector((0.08, 0, 0.04)))])
    if "end" in trunk.vertex_groups: trunk.vertex_groups.remove(trunk.vertex_groups["end"])
    sd = trunk.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    m = trunk.modifiers.new("rig", "ARMATURE"); m.object = arm; trunk.modifiers.move(1, 0); trunk.parent = arm; parts.append(trunk)
    tq = [P[k] for k in tl]
    tpath = []
    for i in range(5):
        for u in np.linspace(0, 1, 5, endpoint=False): tpath.append(tq[i].lerp(tq[i + 1], u))
    tpath.append(tq[5])
    tail = _tube(name + "_tail", tpath, list(np.linspace(0.075, 0.03, len(tpath))), n=10); tail.data.materials.append(skin)
    _weights_along(tail, [(f"tail{i}", tq[i]) for i in range(5)] + [("end", tq[5])], before="root")
    if "end" in tail.vertex_groups: tail.vertex_groups.remove(tail.vertex_groups["end"])
    m = tail.modifiers.new("rig", "ARMATURE"); m.object = arm; tail.parent = arm; parts.append(tail)
    bt = bmesh.new()                                                # the tuft: a dark brush of hair at the tail's end
    for k in range(14):
        a_ = k / 14 * 6.283; d = Vector((math.cos(a_) * 0.03, math.sin(a_) * 0.03, 0))
        vs = bmesh.ops.create_cone(bt, cap_ends=True, segments=4, radius1=0.004, radius2=0.012, depth=0.26)["verts"]
        bmesh.ops.translate(bt, vec=tq[5] + d + Vector((rr.uniform(-0.02, 0.02), 0, -0.08)), verts=vs)
    me = bpy.data.meshes.new(name + "_tuft"); bt.to_mesh(me); bt.free(); me.materials.append(eye or skin)
    tuft = bpy.data.objects.new(name + "_tuft", me); sc.collection.objects.link(tuft); attach(tuft, [("tail4", 1.0)])
    # ---------------------------------------------------------------- ears, eyes, tusks, toenails
    for s_, sg in (("L", 1), ("R", -1)):
        ear = _ear_mesh(f"{name}_ear{s_}", sg, hinges[s_], hk); ear.data.materials.append(skin); _uv_metres(ear.data)
        attach(ear, [(f"ear{s_}", 1.0)])
        if eye:
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.035 * hk)
            bmesh.ops.translate(bm, vec=P["head"] + Vector((0.33 * hk, sg * 0.36 * hk, -0.02 * hk)), verts=bm.verts)
            me = bpy.data.meshes.new(f"{name}_eye{s_}"); bm.to_mesh(me); bm.free(); me.materials.append(eye)
            ob = bpy.data.objects.new(f"{name}_eye{s_}", me); sc.collection.objects.link(ob); attach(ob, [("head", 1.0)])
        if tusks and ivory:
            t0 = P["jaw"] + Vector((0.12, sg * 0.20, 0.0))
            path = [t0 + Vector((0.75 * t, sg * 0.12 * t, -0.50 * t + 0.32 * t * t)) for t in np.linspace(0, 1, 16)]
            tk = _tube(f"{name}_tusk{s_}", path, list(np.linspace(0.08, 0.022, 16)), n=12); tk.data.materials.append(ivory)
            attach(tk, [("head", 1.0)])
    if nail:
        bm = bmesh.new()
        for x, y, top, rt, rb in LEGS:
            for sg in (1, -1):
                for t in range(4 if x > 0 else 3):
                    a_ = -0.8 + t * (1.6 / (3 if x > 0 else 2))
                    vs = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.055)["verts"]
                    bmesh.ops.scale(bm, vec=(0.6, 1.0, 0.75), verts=vs)
                    bmesh.ops.translate(bm, vec=(x + 0.03 + math.cos(a_) * rb * 1.16, sg * y + math.sin(a_) * rb * 1.16, 0.07), verts=vs)
        me = bpy.data.meshes.new(f"{name}_nails"); bm.to_mesh(me); bm.free(); me.materials.append(nail)
        for p in me.polygons: p.use_smooth = True
        ob = bpy.data.objects.new(f"{name}_nails", me); sc.collection.objects.link(ob); attach(ob, [("root", 1.0)])
    # ---------------------------------------------------------------- motion: slow waves, each animal on its own phase
    ph = rr.uniform(0, 6.28); sp = rr.uniform(0.9, 1.1); pb = arm.pose.bones
    for b in pb: b.rotation_mode = "XYZ"
    for f in range(1, frames + 1, 2):
        t = f / 24.0 * sp
        curl = 0.5 + 0.5 * math.sin(t * 0.37 + ph * 1.7)
        for i in range(6):                                           # trunk: a side sway that travels down it; the tip curls in and out
            lag = math.sin(t * 0.55 + ph - i * 0.5)
            pb[f"trunk{i}"].rotation_euler = (math.radians(3.5 * lag * trunk_amp * (0.4 + i * 0.2)), 0.0,
                                              math.radians(-(2 + 16 * curl * (i >= 3)) * trunk_amp * (i / 5.0)))
            pb[f"trunk{i}"].keyframe_insert("rotation_euler", frame=f)
        flick = max(0.0, math.sin(t * 0.23 + ph * 2.3)) ** 6
        for i in range(5):                                           # tail: a lazy swish, quicker at the tip, now and then a flick
            sw = math.sin(t * 1.3 + ph - i * 0.7) * (0.5 + i * 0.3) + flick * 2.0 * math.sin(t * 4.2 - i)
            pb[f"tail{i}"].rotation_euler = (math.radians(8 * sw * tail_amp), 0.0, math.radians(2.5 * math.sin(t * 0.8 + i) * tail_amp))
            pb[f"tail{i}"].keyframe_insert("rotation_euler", frame=f)
        for s_, sg in (("L", 1), ("R", -1)):                         # ears: slow fanning on the front-edge hinge
            fan = 0.5 + 0.5 * math.sin(t * 0.95 + ph + (0.7 if sg < 0 else 0.0))
            pb[f"ear{s_}"].rotation_euler = (0.0, math.radians(-sg * 22 * fan * ear_amp), 0.0)
            pb[f"ear{s_}"].keyframe_insert("rotation_euler", frame=f)
        pb["head"].rotation_euler = (math.radians(1.5 * math.sin(t * 0.45 + ph) - (4 if drink else 0)), 0.0, math.radians(1.2 * math.sin(t * 0.3 + ph)))
        pb["head"].keyframe_insert("rotation_euler", frame=f)
    arm.scale = (scale, scale, scale)
    return parts, arm


def place(arm, loc, yaw, z0=0.0):
    arm.location = (loc[0], loc[1], z0); arm.rotation_euler = (0.0, 0.0, yaw)
