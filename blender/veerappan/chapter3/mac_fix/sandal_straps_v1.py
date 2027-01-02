"""CH03_S13 66 pairs: the strap ends hung in the air beside the soles (Mac, 2 Jan 2027). New straps that end inside the sole, a smooth sole outline. Places, sizes, colours, light and camera stay.
  blender -b -y scenes/CH03_S13_66-pairs_v1.blend --python sandal_straps_v1.py -- <out.blend> [still folder] [frames,comma]"""
import bpy, sys, math, re
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene
def outline(sd, n=72):
    p = []
    for k in range(n):
        t = 2 * math.pi * k / n; c = math.cos(t); h = min(1, max(0, (.30 - c) / .60)); h = h * h * (3 - 2 * h); w = .047 + .008 * c; p.append((sd * .006 * c + w * math.sin(t) * (1 - .15 * h), .128 * c))
    return p
def spline(P, m=6):
    Q = [P[0]] + P + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        for k in range(m):
            t = k / m; o.append(.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return o + [P[-1]]
def strap():
    V, F = [], []
    for q in (-1, 1):
        L = spline([Vector(v) for v in ((0, .062, .010), (q * .004, .057, .026), (q * .014, .042, .0345), (q * .024, .020, .034), (q * .0305, .000, .027), (q * .0325, -.020, .009))]); b0 = len(V); S = 10
        for i, p in enumerate(L):
            d = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]).normalized(); f = i / (len(L) - 1); wd = .0034 + .0032 * math.sin(math.pi * min(1, f * 1.15)) ; th = .0024
            side = d.cross(Vector((0, 0, 1))); side = (side if side.length > 1e-4 else Vector((1, 0, 0))).normalized(); up = side.cross(d).normalized()
            for k in range(S): t = 2 * math.pi * k / S; V.append(p + side * math.cos(t) * wd + up * math.sin(t) * th)
        for i in range(len(L) - 1):
            for k in range(S): F.append((b0 + i * S + k, b0 + i * S + (k + 1) % S, b0 + (i + 1) * S + (k + 1) % S, b0 + (i + 1) * S + k))
        F.append(tuple(b0 + k for k in range(S))[::-1]); F.append(tuple(b0 + (len(L) - 1) * S + k for k in range(S)))
    return V, F
def fill(o, V, F, smooth):
    m = bpy.data.meshes.new(o.name + "_v2"); m.from_pydata([tuple(v) for v in V], [], F); [m.materials.append(x) for x in o.data.materials]; m.update()
    for p in m.polygons: p.use_smooth = smooth(p)
    o.data = m
n = [0, 0]
for o in list(s.objects):
    r = re.match(r"ACV_slipper_(strap_)?(\d+)_(-?1)$", o.name)
    if not r: continue
    if r.group(1): V, F = strap(); fill(o, V, F, lambda p: len(p.vertices) == 4); n[1] += 1
    else:
        P = outline(int(r.group(3))); k = len(P); V = [(x, y, 0) for x, y in P] + [(x, y, .016) for x, y in P]; F = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        fill(o, V, F, lambda p: len(p.vertices) == 4); n[0] += 1
        for m in o.modifiers:
            if m.type == "BEVEL": m.width = .0035; m.segments = 3; m.limit_method = "ANGLE"; m.harden_normals = True
print("SOLES, STRAPS", n); assert n == [132, 132]
bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=True) if a[0] != "-" else None
if len(a) > 1:
    c = s.cycles; c.device = "CPU"; c.samples = 64; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.image_settings.file_format = "PNG"
    for f in a[2].split(","): s.frame_set(int(f)); r.filepath = f"{a[1]}/sandal2_{int(f):04d}.png"; bpy.ops.render.render(write_still=True); print("STILL", f, flush=True)
