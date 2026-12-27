# oil lamp (V S17): the wick's end was folded into itself; new smooth wick and a round burnt end on the same line, nothing else changes (Mac, 27 Dec 2026)
import bpy, math, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene
w = bpy.data.objects["ACV_lamp_wick"]; e = bpy.data.objects["ACV_lamp_wickend"]; V = [v.co.copy() for v in w.data.vertices]; n = len(V) // 10
C = [sum(V[i * 10:i * 10 + 10], Vector()) / 10 for i in range(n)]
print("ZZ rings", n, [tuple(round(x, 4) for x in c) for c in C[-6:]], "comp", getattr(sc, "use_nodes", None), [x.bl_idname for x in (sc.compositing_node_group.nodes if getattr(sc, "compositing_node_group", None) else [])])
def tube(o, P, R, seg=20):
    vs, fs = [], []; side = (P[-1] - P[0]).cross(Vector((0, 0, 1))).normalized()      # the line lies in 1 upright plane, so 1 fixed side vector never twists
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); up = side.cross(d).normalized()
        vs += [p + (side * math.cos(2 * math.pi * k / seg) + up * math.sin(2 * math.pi * k / seg)) * R[i] for k in range(seg)]
    for i in range(len(P) - 1): fs += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    vs += [P[0], P[-1]]; a = len(vs) - 2; fs += [(a, (k + 1) % seg, k) for k in range(seg)] + [(a + 1, (len(P) - 1) * seg + k, (len(P) - 1) * seg + (k + 1) % seg) for k in range(seg)]
    m = bpy.data.meshes.new(o.name + "_b"); m.from_pydata(vs, [], fs); m.update()
    for x in o.data.materials: m.materials.append(x)
    for q in m.polygons: q.use_smooth = True
    m.validate(); o.data = m; import bmesh; b = bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free()
def dense(P, k=6):
    r = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): t = j / k; r.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [P[-1]]
D = dense(C); tip = D[-1]; h = Vector((D[-1].x - D[0].x, D[-1].y - D[0].y, 0)).normalized(); L = len(D)
D += [tip + h * x + Vector((0, 0, z)) for x, z in ((.0004, .0008), (.0007, .0017), (.0008, .0027))]
def rad(P, r0, r1, cap0=True, cap1=True):
    s = [0]; [s.append(s[-1] + (P[i] - P[i - 1]).length) for i in range(1, len(P))]; T = s[-1]; R = []
    for x in s:
        r = r0 + (r1 - r0) * x / T; k = min(1, (x if cap0 else 9) / r, (T - x if cap1 else 9) / r); R.append(max(.0002, r * math.sqrt(max(0, 1 - (1 - k) ** 2))))
    return R
W = D[:L]; tube(w, W, rad(W, .0030, .0025))
s = 0; i = len(D) - 1
while s < .0062: s += (D[i] - D[i - 1]).length; i -= 1
B = dense(D[i:], 4); tube(e, B, rad(B, .0029, .0022))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
