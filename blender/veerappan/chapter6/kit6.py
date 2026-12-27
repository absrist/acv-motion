"""Shared pieces for Chapters VI, VIII and X (PC, 26 Dec 2026): free camera paths, windows with light behind them, shop shutters, poles with wires, puddles, wet ground.
Sits on chapter3/ch03_common.py (the ambulance road recipe).   from kit6 import *"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); os.environ.setdefault("FB1_GLOSS", "0.02"); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T, ch03_yard as Y, walk3d as W3
from ch03_common import *
HERE = os.path.join(VEER, "chapter6"); E = lambda k, d: float(os.environ.get(k, d)); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); TV = (.40, .80, 1.0); BULB = (1.0, .60, .26)
at = lambda x, y, z, yaw=0.0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z")


def ease(x, r=.28):
    """ease in, steady in the middle, ease out"""
    x = min(1, max(0, x)); v = 1 / (1 - r); return v * x * x / (2 * r) if x < r else (1 - v * (1 - x) ** 2 / (2 * r) if x > 1 - r else v * (x - r / 2))


def path(keys, u):
    """a smooth curve through [(t, Vector)]"""
    n = len(keys); t = [k[0] for k in keys]; p = [Vector(k[1]) for k in keys]
    if n == 1: return p[0]
    if n == 2: return p[0].lerp(p[1], (u - t[0]) / (t[1] - t[0]))
    m = [None] * n
    for i in range(1, n - 1): m[i] = (p[i + 1] - p[i - 1]) / (t[i + 1] - t[i - 1])
    m[0] = (p[1] - p[0]) / (t[1] - t[0]) * 1.5 - m[1] * .5; m[-1] = (p[-1] - p[-2]) / (t[-1] - t[-2]) * 1.5 - m[-2] * .5; i = min(n - 2, max(0, next((k for k in range(n - 1) if u <= t[k + 1]), n - 2))); h = t[i + 1] - t[i]; s = (u - t[i]) / h
    return p[i] * (2 * s ** 3 - 3 * s ** 2 + 1) + m[i] * h * (s ** 3 - 2 * s ** 2 + s) + p[i + 1] * (3 * s ** 2 - 2 * s ** 3) + m[i + 1] * h * (s ** 3 - s ** 2)


def evened(keys, r=.22, amount=1.0, near=.35):
    """a warp for fly(): the picture moves at an even speed along the whole path (turning + travelling, measured at the focus point), with a soft start and end. amount 0..1 mixes it with the plain ease. near = below this distance (m) it stops counting; smaller for a camera that goes along paper or a cup"""
    n = 400; us = np.linspace(0, 1, n + 1); g = lambda i, u: path([(k[0], k[i]) for k in keys], u); P, A = [g(1, u) for u in us], [g(2, u) for u in us]; Fo = [g(3, u) for u in us] if keys[0][3] is not None else A; v = []
    for i in range(n): d0, d1 = (A[i] - P[i]).normalized(), (A[i + 1] - P[i + 1]).normalized(); t = P[i + 1] - P[i]; v.append(math.hypot(d0.angle(d1), .8 * t.length / max(near, (Fo[i] - P[i]).length)))
    v = np.array(v); k = np.hanning(43); k /= k.sum(); v = np.convolve(np.pad(v, 21, "edge"), k, "valid"); v = np.maximum(v, v.mean() * .12); s = np.concatenate([[0], np.cumsum(v)]); s /= s[-1]
    return lambda x: (1 - amount) * ease(x, r) + amount * float(np.interp(ease(x, r), s, us))


def rising(keys, ground, r=.2, wait=.08):
    """a warp for fly() when the camera goes up from close to the ground: its height grows by the same factor every second, so the ground in front never rushes. wait = part of the time it stands still first"""
    us = np.linspace(0, 1, 2001); z = np.log([max(.05, path([(k[0], k[1]) for k in keys], u).z - ground) for u in us])
    lo, hi = int(np.nonzero(z <= z[0])[0][-1]), int(np.nonzero(z >= z[-1])[0][0])      # the smooth curve dips under its first key and shoots over its last one (27 Dec: the camera of 2 scenes dropped in 1 frame there): the ride goes from the last point at the first height to the first point at the last height
    us, z = us[lo:hi + 1], z[lo:hi + 1]; s = np.maximum.accumulate((z - z[0]) / (z[-1] - z[0])) + (us - us[0]) * 1e-6; s /= s[-1]
    return lambda x: float(np.interp(ease(max(0, (x - wait) / (1 - wait)), r), s, us))

def fly(keys, lens, fstop=8.0, frames=None, warp=None, roll=None, r=.28, shake=None, even=None):
    """the camera: keys = [(t, place, looks at, focus point or None)]. warp(x 0..1) -> 0..1 along the path (default: one soft ease). roll(x) in degrees. shake(f) -> Vector added to place and aim"""
    n = frames or FRAMES; sc = bpy.context.scene; cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = .02; cd.clip_end = 6000; cam = bpy.data.objects.new("cam", cd); C.col().objects.link(cam); cam.rotation_mode = "QUATERNION"; warp = warp or (evened(keys, r, float(even)) if even else (lambda x: ease(x, r))); fo = None; qp = None
    if keys[0][3] is not None: fo = bpy.data.objects.new("cam_focus", None); C.col().objects.link(fo); cd.dof.use_dof = True; cd.dof.focus_object = fo; cd.dof.aperture_fstop = fstop
    still = len(keys) == 1 and not roll and not shake
    for f in range(1, 2 if still else n + 1):
        x = (f - 1) / max(1, n - 1); u = warp(x); a, b = path([(k[0], k[1]) for k in keys], u), path([(k[0], k[2]) for k in keys], u); s = shake(f) if shake else Vector(); q = (b - a).to_track_quat("-Z", "Y")
        if roll: q = q @ Euler((0, 0, math.radians(roll(x)))).to_quaternion()
        q = -q if qp is not None and qt_dot(q, qp) < 0 else q; qp = q.copy(); cam.location = a + s; cam.rotation_quaternion = q
        if fo: fo.location = path([(k[0], k[3]) for k in keys], u)
        if not still:
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
            if fo: fo.keyframe_insert("location", frame=f)
    sc.camera = cam; sc.frame_start, sc.frame_end = 1, n; sc.render.fps = 24; sc.frame_set(1); return cam


qt_dot = lambda a, b: a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z


def bake(id_, prop, vals, first=1):
    """one key per frame (id_.prop = vals[f])"""
    for i, v in enumerate(vals): setattr(id_, prop, v); id_.keyframe_insert(prop, frame=first + i)


def tv_curve(n, seed=5, off=None):
    """the light of a television: it jumps when the programme cuts, and breathes a little in between; the same in every house. off = the frame it goes dark"""
    r = random.Random(seed); out, lv, nx, dr, f0 = [], .8, 0, 0, 0
    for f in range(1, n + 1):
        if f >= nx: lv = r.choice([v for v in (.42, .60, .78, .95, 1.15) if abs(v - lv) > .12]); nx = f + r.randint(11, 40); dr = r.uniform(-.005, .005); f0 = f
        out.append(0.0 if off and f >= off else max(.2, lv + dr * (f - f0) + .03 * math.sin(f * 1.3)))
    return out


def glow(name, colour, strength, side=.5):
    """a lit window seen from outside: brightest where the lamp stands, darker to the corners, every window a bit different. Returns (material, strength node)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*colour, 1); L.new(em.outputs[0], o.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); mp = N.new("ShaderNodeVectorMath"); cm = N.new("ShaderNodeCombineXYZ"); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = -side; mr.inputs[4].default_value = side; L.new(oi.outputs["Random"], mr.inputs[0]); L.new(mr.outputs[0], cm.inputs[0]); cm.inputs[2].default_value = .55
    mp.operation = "DISTANCE"; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(cm.outputs[0], mp.inputs[1]); fr = N.new("ShaderNodeMapRange"); fr.interpolation_type = "SMOOTHSTEP"; fr.inputs[1].default_value = .1; fr.inputs[2].default_value = 1.15; fr.inputs[3].default_value = 1.0; fr.inputs[4].default_value = .16; L.new(mp.outputs["Value"], fr.inputs[0])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength; st.label = "ACV_strength"; L.new(fr.outputs[0], st.inputs[0]); L.new(st.outputs[0], em.inputs[1]); return m, st


def window(name, M_, w, h, pane, fr, bars=5, d=.11, t=.07, rail=True, leaf=True):
    """a window on a wall. M_: x = right, -y = out of the wall, z = up, its foot in the middle at 0"""
    p = Y.boxes(name + "_pane", [((0, -.006, h / 2), (w, .008, h))], pane); it = [((-w / 2 - t / 2, -d / 2, h / 2), (t, d, h + 2 * t)), ((w / 2 + t / 2, -d / 2, h / 2), (t, d, h + 2 * t)), ((0, -d / 2, h + t / 2), (w, d, t)), ((0, -d / 2 - .02, -t / 2), (w + 2 * t + .08, d + .04, t))]
    if leaf: it.append(((0, -d * .35, h / 2), (.055, .035, h)))
    if rail: it.append(((0, -d * .35, h * .62), (w, .03, .035)))
    it += [((-w / 2 + w * (i + 1) / (bars + 1), -d * .62, h / 2), (.013, .013, h)) for i in range(bars)]; q = Y.boxes(name + "_frame", it, fr)
    for o in (p, q): o.matrix_world = M_
    return p, q


def spill(name, M_, h, data):
    """the light that falls out of a window; `data` is shared, so 1 curve moves them all"""
    o = bpy.data.objects.new(name, data); C.col().objects.link(o); o.matrix_world = M_ @ Matrix.Translation((0, -.16, h * .5)) @ (Vector((0, -1, -.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); o.visible_camera = False; return o


def area_data(name, sx, sy, energy, colour, spread=150):
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y, d.energy, d.color = sx, sy, energy, colour; d.spread = math.radians(spread); return d


def shutter(name, M_, w, h, mat, box=None, lift=0.0):
    """a rolled-down steel shutter: real ribs, 9 cm high each. M_ as in window()"""
    n = int((h - lift) / .09); V, F = [], []; k = 6
    for i in range(n * k + 1):
        z = lift + (h - lift) * i / (n * k); a = (i % k) / k; y = -.022 * math.sin(math.pi * a) ** .7 if a else 0.0; V += [(-w / 2, y, z), (w / 2, y, z)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n * k)]; o = K.mesh(name, V, F, mat); o.matrix_world = M_ @ Matrix.Translation((0, -.03, 0)); b = Y.boxes(name + "_box", [((0, -.10, h + .16), (w + .06, .26, .34)), ((-w / 2 - .03, -.04, h / 2), (.07, .10, h)), ((w / 2 + .03, -.04, h / 2), (.07, .10, h)), ((0, -.045, lift + .03), (w, .05, .07))], box or mat, .006); b.matrix_world = M_; return o


def wires(name, tops, mat, sag=.5, r=.007, side=(-.55, 0, .55)):
    """wires from pole to pole, 1 for each arm place"""
    runs = []
    for (a, ya), (b, yb) in zip(tops, tops[1:]):
        for s in side:
            p, q = Vector(a) + Vector((math.cos(ya) * s, math.sin(ya) * s, 0)), Vector(b) + Vector((math.cos(yb) * s, math.sin(yb) * s, 0)); runs.append(([tuple(p.lerp(q, t) - Vector((0, 0, sag * 4 * t * (1 - t) * (1 + .15 * s)))) for t in np.linspace(0, 1, 18)], r, r, 5))
    o = Q.tubes(name, runs, mat); o.visible_shadow = False; return o


def pole(name, x, y, z, h, mat, yaw=0.0, arms=((.0, 1.5), (-.55, 1.2)), r=(.13, .085)):
    """a power pole; returns where the wires hang"""
    C.cyl(name, (x, y, z - .3), (x, y, z + h), r[0], mat, seg=14, r2=r[1])
    for i, (dz, w) in enumerate(arms): C.box(f"{name}_arm{i}", (x, y, z + h - .25 + dz), (w, .09, .09), mat, .008, rot_z=yaw); [C.cyl(f"{name}_ins{i}{s}", (x + math.cos(yaw) * s * w * .45, y + math.sin(yaw) * s * w * .45, z + h - .21 + dz), (x + math.cos(yaw) * s * w * .45, y + math.sin(yaw) * s * w * .45, z + h - .08 + dz), .032, mat, seg=8) for s in (-1, 1)]
    return ((x, y, z + h - .08), yaw)


def antenna(name, x, y, z, yaw, mat, h=2.6):
    """a television aerial of the 90s on its pipe"""
    runs = [([(x, y, z), (x, y, z + h)], .018, .015, 7)]; a, b = math.cos(yaw), math.sin(yaw); runs.append(([(x - a * .8, y - b * .8, z + h - .05), (x + a * .9, y + b * .9, z + h - .05)], .010, .010, 6))
    for i in range(7): t = -.72 + i * .25; l = .52 - .035 * i; c = (x + a * t, y + b * t, z + h - .05); runs.append(([(c[0] - b * l, c[1] + a * l, c[2]), (c[0] + b * l, c[1] - a * l, c[2])], .0055, .0055, 5))
    return Q.tubes(name, runs, mat)


def puddle_land(name, x0, x1, y0, y1, n, H, pud, mat, WL, seed=3):
    """ground with real hollows; the water is 1 flat plane at WL, so every puddle gets a natural edge, and the earth beside it is dark and wet"""
    def Hp(X, Y):
        z = H(X, Y); wx, wy = .62 * Q.fbm(X, Y, 1.9, 2, seed) + .22 * Q.fbm(X, Y, .55, 3, seed + 3), .55 * Q.fbm(X, Y, 1.7, 2, seed + 9) + .22 * Q.fbm(X, Y, .5, 3, seed + 12)
        for px, py, rx, ry, d in pud: q = np.sqrt(((X + wx - px) / rx) ** 2 + ((Y + wy - py) / ry) ** 2); z = z - d * (1 - SS((q - .45) / .85))
        return z
    o, f = C.terrain(name, x0, x1, y0, y1, n, Hp, mat); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); z = v.reshape(-1, 3)[:, 2]; o.data.attributes.new("damp", "FLOAT", "POINT").data.foreach_set("value", (1 - SS((z - WL - .004) / .045)).astype(np.float32)); damp(mat); return o, f, Hp


def damp(mat, k=.34, rough=.16):
    N, L = mat.node_tree.nodes, mat.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "damp"; m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[7].default_value = (k, k * 1.03, k * 1.03, 1); s = B.inputs["Base Color"].links[0].from_socket; L.new(a.outputs["Fac"], m.inputs[0]); L.new(s, m.inputs[6]); L.new(m.outputs[2], B.inputs["Base Color"])
    r = N.new("ShaderNodeMix"); s = B.inputs["Roughness"].links[0].from_socket; L.new(a.outputs["Fac"], r.inputs[0]); L.new(s, r.inputs[2]); r.inputs[3].default_value = rough; L.new(r.outputs[0], B.inputs["Roughness"])


def two_ways(mat, close=0.0, patch=1.25):
    """the same scan a second time, turned, mixed by soft patches (no pattern that repeats when the camera is high up); close > 0: where the attribute "press" is 1, the cracks close (a foot pressed there)"""
    N, L = mat.node_tree.nodes, mat.node_tree.links; g = N.new("ShaderNodeNewGeometry"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = patch; nz.inputs["Detail"].default_value = 3; L.new(g.outputs["Position"], nz.inputs["Vector"]); mk = N.new("ShaderNodeMapRange"); mk.interpolation_type = "SMOOTHSTEP"; mk.inputs[1].default_value = .485; mk.inputs[2].default_value = .525; L.new(nz.outputs["Fac"], mk.inputs[0])
    at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "press"
    for im in [n for n in N if n.type == "TEX_IMAGE"]:
        outs = [l.to_socket for l in im.outputs["Color"].links]; src = im.inputs["Vector"].links[0].from_socket; mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(67)); mp.inputs["Location"].default_value = (.37, .61, 0); mp.inputs["Scale"].default_value = (.88, .88, 1); L.new(src, mp.inputs[0]); i2 = N.new("ShaderNodeTexImage"); i2.image = im.image; L.new(mp.outputs[0], i2.inputs["Vector"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mk.outputs[0], mx.inputs[0]); L.new(im.outputs["Color"], mx.inputs[6]); L.new(i2.outputs["Color"], mx.inputs[7]); px = np.empty(im.image.size[0] * im.image.size[1] * im.image.channels, np.float32); im.image.pixels.foreach_get(px); av = px.reshape(-1, im.image.channels)[::97, :3].mean(0); av = np.where(av <= .04045, av / 12.92, ((av + .055) / 1.055) ** 2.4) if im.image.colorspace_settings.name.startswith("sRGB") else av
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = close; L.new(at_.outputs["Fac"], ml.inputs[0]); L.new(ml.outputs[0], m2.inputs[0]); L.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*map(float, av), 1)
        for s in outs: L.new(m2.outputs[2], s)


def side_dust(mat, x0, x1, col, wob=.55, axis=0):
    """a road that gets dusty towards its edges: a soft, broken border in the material itself"""
    N, L = mat.node_tree.nodes, mat.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0]); ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sp.outputs[axis], ab.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.1; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .68; L.new(g.outputs["Position"], nz.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 2 * wob; L.new(nz.outputs[0], ad.inputs[0]); L.new(ab.outputs[0], ad.inputs[2]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = x0 + wob; r.inputs[2].default_value = x1 + wob; L.new(ad.outputs[0], r.inputs[0]); m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; s = B.inputs["Base Color"].links[0].from_socket; L.new(r.outputs[0], m.inputs[0]); L.new(s, m.inputs[6]); m.inputs[7].default_value = (*lin(col), 1); L.new(m.outputs[2], B.inputs["Base Color"])


def clear(name, tint=(.93, .97, .96), edge=.55, rough=.03, amt=1.0):
    """simple clear glass or water: see-through in the middle, darker and shinier at its edges. No refraction, so no black glass in a room with few bounces"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; t = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*tint, 1); mx.inputs[7].default_value = (*[edge * v for v in tint], 1); L.new(lw.outputs["Facing"], mx.inputs[0]); L.new(mx.outputs[2], t.inputs[0]); g = N.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = rough; g.inputs[0].default_value = (1, 1, 1, 1); fr = N.new("ShaderNodeMath"); fr.operation = "POWER"; fr.inputs[1].default_value = 3.5; L.new(lw.outputs["Facing"], fr.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = .55 * amt; q.inputs[2].default_value = .035 * amt; q.use_clamp = True; L.new(fr.outputs[0], q.inputs[0]); ms = N.new("ShaderNodeMixShader"); L.new(q.outputs[0], ms.inputs[0]); L.new(t.outputs[0], ms.inputs[1]); L.new(g.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs[0]); return m


def weave(m, pitch=.0013, depth=.00035, mix=.30):
    """a plain woven cloth seen close: threads over and under, from the UV map (metres x .5 as in camp6.folded)"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 60; va = N.new("ShaderNodeVectorMath"); va.operation = "MULTIPLY_ADD"; va.inputs[1].default_value = (.0009,) * 3; L.new(tc.outputs["UV"], va.inputs[2]); L.new(ns.outputs[1], va.inputs[0]); L.new(tc.outputs["UV"], ns.inputs["Vector"]); L.new(va.outputs[0], sp.inputs[0]); sn = []
    for a in (0, 1): s = N.new("ShaderNodeMath"); s.operation = "MULTIPLY"; s.inputs[1].default_value = 2 / pitch * math.pi; L.new(sp.outputs[a], s.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "SINE"; L.new(s.outputs[0], q.inputs[0]); sn.append(q)
    p = N.new("ShaderNodeMath"); p.operation = "MULTIPLY"; L.new(sn[0].outputs[0], p.inputs[0]); L.new(sn[1].outputs[0], p.inputs[1]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .8; b.inputs["Distance"].default_value = depth; L.new(p.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], B.inputs["Normal"]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[3].default_value = 1 - mix; mr.inputs[4].default_value = 1 + mix * .4; L.new(p.outputs[0], mr.inputs[0]); s = B.inputs["Base Color"]; mx = N.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; L.new(mr.outputs[0], mx.inputs["Scale"])
    if s.links: L.new(s.links[0].from_socket, mx.inputs[0])
    else: mx.inputs[0].default_value = tuple(s.default_value)[:3]
    L.new(mx.outputs[0], s); return m


def stripes(m, colour, bands, w):
    """plain stripes across a cloth, from its UV map (x in metres x .5, as in camp6.folded): bands = [(from, to)] in metres from the left edge. Straight edges, whatever the mesh does"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); s = B.inputs["Base Color"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0]); x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = 2; x.inputs[2].default_value = w / 2; L.new(sp.outputs[0], x.inputs[0]); tot = None
    for a, b in bands:
        c = N.new("ShaderNodeMath"); c.operation = "COMPARE"; c.inputs[1].default_value = (a + b) / 2; c.inputs[2].default_value = (b - a) / 2; L.new(x.outputs[0], c.inputs[0])
        if tot is None: tot = c
        else: q = N.new("ShaderNodeMath"); L.new(tot.outputs[0], q.inputs[0]); L.new(c.outputs[0], q.inputs[1]); tot = q
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(tot.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (*lin(colour), 1)
    if s.links: L.new(s.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = s.default_value
    L.new(mx.outputs[2], s); return m


def gz_of(F): return lambda x, y: float(C.ground_z(F, np.array([x]), np.array([y]))[0])


def woods(slim=.62):
    """the film's big trees, trunks slimmed"""
    TP = C.tree_protos(); LF = T.tidy(TP); T.FADE = True
    for o in LF[:5]: [setattr(v, "co", Vector((v.co.x * slim, v.co.y * slim, v.co.z))) for v in o.data.vertices]
    return TP, LF


def tuft_protos(cols=("#7a7d52", "#a0966a"), seed=1, h=(.08, .26), root=0):
    """root=.07: dark down to the ground over 7 cm, for close grass in a torch or headlight (without it the blades look like cut straw)"""
    rs = random.Random(seed); gm = [solid(f"ACV_leaf_grass{i}", c, .85) for i, c in enumerate(cols)]; G = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(G)
    for m in gm if root else ():
        N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); at_z = N.new("ShaderNodeAttribute"); at_z.attribute_name = "blade_z"; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .004; mr.inputs[2].default_value = root; mr.inputs[3].default_value = .10; mr.inputs[4].default_value = 1; L.new(at_z.outputs["Fac"], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; L.new(mr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"])
    for k in range(4):
        V, F_, mi = [], [], []
        for i in range(26):
            a = rs.uniform(0, 6.283); hh = rs.uniform(*h); w = rs.uniform(.0035, .007); bx, by = rs.gauss(0, .05), rs.gauss(0, .05); lean = rs.uniform(.15, .8); dx, dy = math.cos(a), math.sin(a); b_ = len(V)
            for q in range(5): t = q / 4; o_ = hh * lean * t * t; z = hh * (t - .22 * lean * t * t); ww = w * (1 - t ** 1.6) + .0004; V += [(bx + dx * o_ - dy * ww, by + dy * o_ + dx * ww, z), (bx + dx * o_ + dy * ww, by + dy * o_ - dx * ww, z)]
            F_ += [(b_ + 2 * q, b_ + 2 * q + 1, b_ + 2 * q + 3, b_ + 2 * q + 2) for q in range(4)]; mi += [int(rs.random() < .4)] * 4
        o = K.mesh(f"ACV_grass_{k}", V, F_, gm, smooth=False); o.data.attributes.new("blade_z", "FLOAT", "POINT").data.foreach_set("value", [v[2] for v in V]); [setattr(p, "material_index", m) for p, m in zip(o.data.polygons, mi)]; C.col().objects.unlink(o); G.objects.link(o)
    bpy.context.view_layer.layer_collection.children[G.name].exclude = True; return G


def tufts(name, G, xy, gz, seed=2, scale=(.6, 1.5)):
    r = np.random.default_rng(seed); x, y = np.array([p[0] for p in xy], np.float32), np.array([p[1] for p in xy], np.float32); return C.scatter(name, G, x, y, r.integers(0, 4, len(x)).astype(np.int32), r.uniform(*scale, len(x)).astype(np.float32), r.uniform(0, 6.283, len(x)).astype(np.float32), z=np.array([gz(a, b) for a, b in zip(x, y)], np.float32))


def bulb(name, loc, energy, r=.032, colour=BULB, strength=22, cord=None, soft=.05):
    """a bare bulb: a small glowing pear, its socket, its light"""
    x, y, z = loc; g = emit(name + "_glass", "#ffb765", strength); o = K.lathe(name + "_glass", [(0, -r * 1.25), (r * .62, -r * 1.05), (r, -r * .3), (r * .92, r * .3), (r * .5, r * 1.1), (r * .42, r * 1.5), (0, r * 1.5)], g, 20); o.location = loc; o.visible_shadow = False
    s = solid("ACV_socket", "#1c1f1e", .5); C.cyl(name + "_socket", (x, y, z + r * 1.4), (x, y, z + r * 2.9), r * .5, s, seg=12)
    if cord: C.cyl(name + "_cord", (x, y, z + r * 2.8), (x, y, z + cord), .004, s, seg=6)
    l = K.lamp(name + "_light", "POINT", loc, energy, colour, shadow_soft_size=soft); l.visible_camera = False; return l


def wrap(subjects, warm, keep, exp, args, log, sat=.20, ssat=.55, sup=.95, warm_emit=(), green=0.0, leaves=(.3, .95), coat=None, late=None):
    """recolour, leaves, save, still. late = a function that runs after the recolour (it gives every subject a coat)"""
    log("recolour", RC.recolour(subjects=list(subjects), warm=list(warm), warm_emit=list(warm_emit), sat=sat, support_dim=sup, keep=list(keep), subject_sat=ssat, **({} if coat is None else {"subject_coat": coat}))); P.grey_leaves(*leaves)
    if green: Q.green(green)
    if late: late()
    sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; OUTB, STILL, SMP, FR = args; Q.finish(OUTB, STILL, SMP, FR or "1", exp, log)
