"""Low-poly human figures for the Veerappan film (PC, 25 Dec 2026). Our own: built from simple solids, nothing downloaded. No faces, ever.
    import figures as FG
    f = FG.person("ACV_man_1", FG.walk(.2), outfit="shirt_trousers", height=1.70)      -> an empty with the parts under it; it looks along +Y, feet on z = 0
    f.location, f.rotation_euler.z                                                   -> put it in the scene
    FG.light_up(f, FG.GOLD, 1.0)                                                      -> colours one person: who is who
A pose is a dict of angles in degrees: see STAND. walk(phase) gives a step, phase 0 to 1. rifle=True hangs one on the right shoulder; tied=True: hands behind the back."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
GOLD, TEAL, PALE = (1.0, .56, .16), (.30, 1.0, .84), (.93, .93, .86)          # the film's own colours: gold = Rajkumar (his route on the maps), teal = Veerappan (his zone on the maps)
STAND = dict(lean=2, side=0, hipL=2, hipR=-3, kneeL=3, kneeR=2, shL=2, shR=-2, abL=9, abR=9, elL=12, elR=14, head=4, yaw=0)


def walk(ph, stride=24, lean=5, arms=1.0, head=8):
    s, c = math.sin(ph * 6.2832), math.cos(ph * 6.2832)
    return dict(lean=lean, side=1.5 * c, hipL=stride * s + 4, hipR=-stride * s + 4, kneeL=8 + 34 * max(0, c) * (1 - .3 * abs(s)) + 10 * max(0, -s), kneeR=8 + 34 * max(0, -c) * (1 - .3 * abs(s)) + 10 * max(0, s),
                shL=-20 * s * arms, shR=20 * s * arms, abL=8, abR=8, elL=16 + 8 * max(0, -s), elR=16 + 8 * max(0, s), head=head, yaw=0)


def _basis(d):
    d = d.normalized(); a = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0)); u = a.cross(d).normalized(); return u, d.cross(u)


def cap(bm, p, q, r0, r1, n=16, flat=1.0):
    """a tapered capsule from p to q"""
    p, q = Vector(p), Vector(q); d = q - p; L = max(d.length, 1e-4); d /= L; u, v = _basis(d); rings = []
    for t, r in [(-r0 * math.cos(a), r0 * math.sin(a)) for a in (.35, .8, 1.2)] + [(0, r0), (L * .5, (r0 + r1) / 2), (L, r1)] + [(L + r1 * math.cos(a), r1 * math.sin(a)) for a in (1.2, .8, .35)]:
        rings.append([bm.verts.new(p + d * t + (u * math.cos(k * 6.2832 / n) + v * math.sin(k * 6.2832 / n) * flat) * r) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def ell(bm, c, s, R=None, n=18, m=12):
    c = Vector(c); R = R or Matrix.Identity(3); top, bot = bm.verts.new(c + R @ Vector((0, 0, s[2]))), bm.verts.new(c - R @ Vector((0, 0, s[2]))); rings = []
    for j in range(1, m):
        a = math.pi * j / m; rings.append([bm.verts.new(c + R @ Vector((s[0] * math.sin(a) * math.cos(k * 6.2832 / n), s[1] * math.sin(a) * math.sin(k * 6.2832 / n), s[2] * math.cos(a)))) for k in range(n)])
    for k in range(n): bm.faces.new((top, rings[0][k], rings[0][(k + 1) % n])); bm.faces.new((bot, rings[-1][(k + 1) % n], rings[-1][k]))
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))


def tube(bm, rows, n=40, fold=0.0, folds=11, seed=0, cap_top=True):
    """a loft of ellipses: rows = (centre, a, b); folds grow downwards (a dhoti, the hem of a shirt)"""
    rn = random.Random(seed); ph = [rn.uniform(0, 6.28) for _ in range(4)]; rings = []
    for i, (c, a, b) in enumerate(rows):
        t = i / (len(rows) - 1); ring = []
        for k in range(n):
            w = k * 6.2832 / n; f = 1 + fold * t ** 1.3 * (.6 * math.sin(folds * w + ph[0] + t * .7) + .4 * math.sin((folds * 2 - 5) * w + ph[1]) + .3 * math.sin(3 * w + ph[2])); ring.append(bm.verts.new(Vector(c) + Vector((a * f * math.cos(w), b * f * math.sin(w), 0))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    if cap_top: bm.faces.new(rings[0])
    return rings


def wrap(bm, rows, n=84, fold=.012, folds=13, seed=0):
    """1 cloth round 2 legs: rows = (left xy, right xy, radius, z). Each ring is the tight line round 2 circles, then folds that grow downwards"""
    rn = random.Random(seed); ph = [rn.uniform(0, 6.28) for _ in range(4)]; rings = []
    for i, (l, q, r, z) in enumerate(rows):
        l, q = np.array(l), np.array(q); w = np.linspace(-math.pi / 2, 1.5 * math.pi, 361)[:-1]; nn = np.stack([np.cos(w), np.sin(w)], 1); pts = np.where((nn @ l > nn @ q)[:, None], l, q) + nn * r; cl = np.vstack([pts, pts[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cl, axis=0), axis=1))]); u = np.linspace(0, s[-1], n + 1)[:-1]
        P2 = np.stack([np.interp(u, s, cl[:, 0]), np.interp(u, s, cl[:, 1])], 1); c = P2.mean(0); d = P2 - c; d /= np.linalg.norm(d, axis=1)[:, None]; t = i / (len(rows) - 1); a = u / s[-1] * 6.2832; f = fold * (.15 + t) * (.6 * np.sin(folds * a + ph[0] + t * .8) + .45 * np.sin((2 * folds - 7) * a + ph[1]) + .5 * np.sin(4 * a + ph[2] + t)); rings.append([bm.verts.new((*(p + e * k), z)) for p, e, k in zip(P2, d, f)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    bm.faces.new(rings[0]); return rings


def solid(name, bm, mat, voxel=.013, smooth=6, keep=.22, wrinkle=0.0, seed=0, coll=None):
    """parts that overlap become 1 clean skin with few polygons"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    if voxel:
        r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = smooth; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2
        if wrinkle:
            off = Vector((seed * 3.1, seed * 1.7, 0))
            for v in m2.vertices: q = v.co; v.co = q + v.normal * wrinkle * (noise.noise(Vector((q.x * 9, q.y * 9, q.z * 5)) + off) + .5 * noise.noise(Vector((q.x * 20, q.y * 20, q.z * 9)) - off))
        d = o.modifiers.new("d", "DECIMATE"); d.ratio = keep; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m3 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m3
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o


def cloth(name, col, rough=.92, weave=520, bump=.0009, var=.18):
    """a plain cloth with a fine weave and worn patches: the texture is real, the shape is simple"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = rough
    c = tuple(int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)); c = tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c); tc = N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 7; a.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], a.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*(x * (1 - var) for x in c), 1); mx.inputs[7].default_value = (*(min(1, x * (1 + var)) for x in c), 1); L.new(a.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], B.inputs["Base Color"])
    w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = weave; b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = bump; b.inputs["Strength"].default_value = .6; L.new(tc.outputs["Object"], w.inputs["Vector"]); L.new(w.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], B.inputs["Normal"]); return m


def person(name, pose=None, outfit="shirt_trousers", height=1.70, tied=False, rifle=False, bag=False, scarf=False, shirt="#4b504c", lower="#3a3f3c", skin="#3b3a36", hair="#141716", build=1.0, seed=0, coll=None):
    p = {**STAND, **(pose or {})}; r = math.radians; coll = coll or bpy.context.scene.collection; J = {}; P = Vector((0, 0, 0)); u = Vector((math.sin(r(p["side"])), math.sin(r(p["lean"])), math.cos(r(p["lean"])))).normalized()
    for s, k in ((-1, "L"), (1, "R")):
        a, b = r(p["hip" + k]), r(p["hip" + k] - p["knee" + k]); h = P + Vector((s * .092, 0, -.02)); kn = h + Vector((s * .008, math.sin(a), -math.cos(a))) * .425; an = kn + Vector((0, math.sin(b), -math.cos(b))) * .415; f = max(-.75, min(.25, (b if b < 0 else b * .4))); fd = Vector((s * .12, math.cos(f), math.sin(f))).normalized(); J["hip" + k], J["knee" + k], J["ank" + k], J["toe" + k], J["heel" + k] = h, kn, an, an + fd * .155 + Vector((0, 0, -.045)), an - fd * .045 + Vector((0, 0, -.045))
    low = min(min(J[a + k].z for a in ("toe", "heel")) for k in "LR") - .036; up = Vector((0, 0, -low)); P = P + up; J = {k: v + up for k, v in J.items()}; ch, sc, nk = P + u * .30, P + u * .465, P + u * .53; hd = (Matrix.Rotation(-r(p["head"]), 3, "X") @ u).normalized(); H = nk + hd * .136 + Vector((0, .020, 0)); HR = Matrix.Rotation(r(p["yaw"]), 3, "Z") @ Matrix.Rotation(-r(p["head"] + p["lean"]), 3, "X")
    for s, k in ((-1, "L"), (1, "R")):
        sh = sc + Vector((s * .170 * build, 0, -.032)); t, ab, e = r(p["sh" + k]), r(p["ab" + k]), r(p["el" + k]); el = sh + Vector((s * math.sin(ab), math.sin(t) * math.cos(ab), -math.cos(t) * math.cos(ab))) * .285; wr = el + Vector((s * math.sin(ab * .2), math.sin(t + e), -math.cos(t + e))).normalized() * .25
        if tied: el = sh + Vector((s * .055, -.115, -.255)); wr = P + Vector((s * .028, -.175, .065 + (.02 if s > 0 else 0)))
        J["sh" + k], J["el" + k], J["wr" + k] = sh, el, wr; J["ha" + k] = wr + ((wr - el).normalized() * .085 if not tied else Vector((-s * .045, -.012, -.03)))
    root = bpy.data.objects.new(name, None); root.empty_display_size = .2; coll.objects.link(root); parts = []
    sk = cloth("FIG_skin_" + skin, skin, .62, 260, .0006, .10); hm = cloth("FIG_hair_" + hair, hair, .75, 300, .002, .2); sm = cloth("FIG_shirt_" + shirt, shirt); lm = cloth("FIG_lower_" + lower, lower)
    bm = bmesh.new()                                                       # skin: head, neck, arms, lower legs, feet
    ell(bm, H, (.074, .092, .112), HR); ell(bm, H + HR @ Vector((0, .030, -.055)), (.056, .062, .062), HR); cap(bm, nk - u * .05, H - hd * .05, .056, .050)
    for s, k in ((-1, "L"), (1, "R")):
        ell(bm, H + HR @ Vector((s * .076, -.006, -.008)), (.012, .020, .030), HR); cap(bm, J["sh" + k].lerp(J["el" + k], .45), J["el" + k], .040, .038); cap(bm, J["el" + k], J["wr" + k], .040, .026); cap(bm, J["wr" + k], J["ha" + k], .031, .030, flat=.62); kn, ca = J["knee" + k], (J["knee" + k] + J["ank" + k]) / 2 + Vector((0, -.012, .03)); long = outfit == "shirt_trousers"; cap(bm, J["ank" + k].lerp(kn, .25), J["ank" + k], .034, .034) if long else (cap(bm, kn, ca, .052, .053), cap(bm, ca, J["ank" + k], .053, .034)); cap(bm, J["heel" + k], J["toe" + k], .036, .036); cap(bm, J["ank" + k], J["heel" + k], .034, .034)
    parts.append(solid(name + "_skin", bm, sk, .011, 4, .22, coll=coll))
    bm = bmesh.new(); ell(bm, H + HR @ Vector((0, -.012, .020)), (.083, .096, .104), HR); cut = H + HR @ Vector((0, .050, .0)); nrm = HR @ Vector((0, .80, -.55)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=cut, plane_no=nrm.normalized(), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); parts.append(solid(name + "_hair", bm, hm, .010, 3, .25, .010, seed, coll))
    bm = bmesh.new(); w = build                                            # the shirt, worn over the waist
    ell(bm, ch + u * .05, (.168 * w, .116 * w, .180)); ell(bm, P + u * .16, (.164 * w, .116 * w, .20)); cap(bm, J["shL"] + Vector((.03, 0, -.004)), J["shR"] + Vector((-.03, 0, -.004)), .052, .052); cap(bm, nk - u * .045, J["shL"] + Vector((.012, 0, .006)), .050, .046); cap(bm, nk - u * .045, J["shR"] + Vector((-.012, 0, .006)), .050, .046); cap(bm, sc - u * .03, nk - u * .015, .100, .060); hem = P + Vector((0, -.004, -.115)); rows = [((P + u * (.36 - .475 * t)) + Vector((0, -.004 * t, 0)), (.163 + .025 * t) * w, (.114 + .030 * t) * w) for t in np.linspace(0, 1, 7)]; rg = tube(bm, rows, 40, .035, 7, seed); bm.faces.new(rg[-1][::-1])
    for k in "LR": a = J["sh" + k] + Vector((-.006 if k == "R" else .006, 0, -.004)); e = J["sh" + k].lerp(J["el" + k], .88); cap(bm, a, e, .0585, .0585)
    parts.append(solid(name + "_shirt", bm, sm, .013, 5, .24, .013, seed + 1, coll))
    bm = bmesh.new()
    if outfit == "shirt_trousers":
        ell(bm, P + Vector((0, 0, -.03)), (.152 * w, .115 * w, .12))
        for k in "LR": cap(bm, J["hip" + k], J["knee" + k], .092, .072); cap(bm, J["knee" + k], J["ank" + k] + Vector((0, 0, .03)), .073, .060)
        parts.append(solid(name + "_trousers", bm, lm, .013, 5, .24, .014, seed + 2, coll))
    else:                                                                  # a dhoti or a lungi: 1 cloth round both legs
        hz = {"dhoti": .17, "lungi": .20, "half": .46}[outfit.split("_")[-1]]; rows = []
        def leg(k, z):
            a, b, c = J["hip" + k], J["knee" + k], J["ank" + k]; return a.lerp(b, min(1, max(0, (a.z - z) / max(.05, a.z - b.z)))) if z > b.z else b.lerp(c, min(1, max(0, (b.z - z) / max(.05, b.z - c.z))))
        for t in np.linspace(0, 1, 16): z = (P.z - .02) * (1 - t) + hz * t; l, q = leg("L", z), leg("R", z); rows.append(((l.x, l.y - .004), (q.x, q.y - .004), .084 + .017 * min(1, t * 2.5), z))
        wrap(bm, rows, seed=seed + 3); o = solid(name + "_cloth", bm, lm, 0, coll=coll); th = o.modifiers.new("t", "SOLIDIFY"); th.thickness = .006; parts.append(o)
    dk = cloth("FIG_dark", "#1a1d1c", .55, 200, .0005, .1)
    if scarf: bm = bmesh.new(); cap(bm, J["shL"] + Vector((.05, .05, .03)), J["shR"] + Vector((-.05, .05, .03)), .050, .050); cap(bm, J["shR"] + Vector((-.045, .02, .06)), J["shR"] + Vector((-.055, -.13, -.30)), .052, .044, flat=.5); parts.append(solid(name + "_scarf", bm, cloth("FIG_scarf", "#5c625e"), .013, 5, .24, .014, seed + 4, coll))
    if rifle:                                                               # slung on the right shoulder, muzzle up. Only a shape
        b0 = J["shR"] + Vector((.015, -.135, .30)); b1 = P + Vector((.10, -.165, -.17)); d = (b1 - b0).normalized(); bm = bmesh.new(); cap(bm, b0, b0 + d * .46, .0105, .0105, 8); cap(bm, b0 + d * .22, b0 + d * .72, .021, .024, 8); cap(bm, b0 + d * .72, b0 + d * .80, .024, .021, 8); cap(bm, b0 + d * .80, b1, .024, .046, 10, .5); parts.append(solid(name + "_rifle", bm, dk, 0, coll=coll))
        bm = bmesh.new(); pts = [b0 + d * .30, J["shR"] + Vector((-.035, -.075, .072)), J["shR"] + Vector((-.03, .03, .070)), J["shR"] + Vector((-.02, .115, -.05)), P + Vector((.155, .06, .14)), b0 + d * .86]
        for a, b in zip(pts, pts[1:]): cap(bm, a, b, .011, .011, 8, .45)
        parts.append(solid(name + "_strap", bm, dk, 0, coll=coll))
    if bag: bm = bmesh.new(); c = P + Vector((-.215 * w, -.03, -.03)); ell(bm, c, (.055, .13, .13)); parts.append(solid(name + "_bag", bm, cloth("FIG_bag", "#33372f"), .014, 5, .25, .02, seed + 5, coll))
    for o in parts: o.parent = root
    s = height / 1.70; root.scale = (s,) * 3; root["J_head"] = tuple(H * s); return root


def light_up(root, colour, amount=1.0, base=.55):
    """gives 1 person their own colour: the cloth and skin take it, and the edges glow a little, as if the light came from them"""
    for o in root.children:
        for i, sl in enumerate(o.material_slots):
            m = sl.material.copy(); m.name = f"{sl.material.name}_lit_{root.name}"; sl.link = "OBJECT"; sl.material = m; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; bc = B.inputs["Base Color"]; dark = any(k in o.name for k in ("rifle", "strap", "hair")); skin_ = o.name.split(".")[0].endswith("_skin")
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = base * (.5 if skin_ else 1); mx.inputs[7].default_value = (*(c * (.10 if dark else .62) for c in colour), 1)
            if bc.links: L.new(bc.links[0].from_socket, mx.inputs[6])
            else: mx.inputs[6].default_value = bc.default_value
            L.new(mx.outputs[2], bc); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; pw = N.new("ShaderNodeMath"); pw.operation = "MULTIPLY_ADD"; k_ = amount * (.18 if dark else .45 if skin_ else 1); pw.inputs[1].default_value = .55 * k_; pw.inputs[2].default_value = .06 * k_; L.new(lw.outputs["Facing"], pw.inputs[0]); B.inputs["Emission Color"].default_value = (*colour, 1); L.new(pw.outputs[0], B.inputs["Emission Strength"])
