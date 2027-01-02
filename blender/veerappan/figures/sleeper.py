"""A man asleep on his side under a blanket (PC, 2 Jan 2027). The blanket is a soft cloth with the shape of a body below it (head end, shoulder, waist, hip, bent knees, feet); at its end lies the real head of one of our people models, hair to the camera,
on a folded cloth. No face, ever. (First try: the whole model under a draped cloth: the arm stuck up like a tent pole.)
  import sleeper as SL;  SL.man("ACV_sleeper_1", "man-dhoti", x, y, head_deg, cam_xy, blanket_material, gz, length=1.70, seed=1, pillow=material)"""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
import people3d as PP
PP.LOOKS.setdefault("gang_dark", ((.16, .17, .15), .80, .42, .0, .85))
#            u along him, height, half width, sideways (towards his front)
PT = np.array([(0, .035, .17, 0), (.03, .15, .20, .0), (.10, .255, .225, .0), (.17, .265, .23, .01), (.27, .215, .215, .01), (.37, .180, .20, .0), (.48, .235, .225, -.02), (.58, .215, .235, .05), (.70, .165, .205, .14), (.82, .125, .155, .08), (.92, .135, .125, .0), (.97, .10, .10, 0), (1, .03, .06, 0)])


# 2 Jan 2027, 18:05, user: "No faces please, somehow cover them." cover=True: the blanket goes over his head too, as people sleep outside here; only the crown of his hair looks out (a body covered from end to end would look like a dead man)
PTC = np.array([(0, .190, .128, 0), (.012, .222, .142, 0), (.045, .246, .152, 0), (.085, .250, .152, 0), (.120, .228, .146, .005), (.155, .192, .160, .01), (.19, .216, .195, .01), (.24, .266, .228, .01), (.31, .266, .230, .01), (.40, .215, .215, .01), (.49, .182, .200, 0), (.58, .235, .225, -.02), (.67, .215, .235, .05), (.77, .165, .205, .14), (.87, .125, .155, .08), (.94, .135, .125, 0), (.975, .10, .10, 0), (1, .03, .06, 0)])


def fbm(x, y, s, o=3, seed=1):
    r = np.random.default_rng(seed); v = np.zeros_like(x, float); a = 1
    for i in range(o):
        for _ in range(3): th, ph = r.uniform(0, 6.28, 2); v += a * np.sin((x * np.cos(th) + y * np.sin(th)) * 6.28 * 2 ** i / s + ph)
        a *= .55
    return v / 4


def man(name, kind, x, y, head_deg, cam, wool, gz, length=1.70, seed=1, pillow=None, NU=120, NV=70, hair=.55, cover=False):
    sc = bpy.context.scene; L = length; hz = Vector((math.cos(math.radians(head_deg)), math.sin(math.radians(head_deg)), 0)); fy = Vector((-hz.y, hz.x, 0)); toc = Vector((cam[0] - x, cam[1] - y, 0)); fy = -fy if fy.dot(toc) > 0 else fy; z0 = gz(x, y); BL = L * (.958 if cover else .845); PT_ = PTC if cover else PT; NU = 150 if cover else NU      # he looks away from the camera; the blanket ends at his neck
    u = np.linspace(0, 1, NU); v = np.linspace(-1.75, 1.75, NV); k = np.ones(7) / 7; f = lambda c: np.convolve(np.pad(np.interp(u, PT_[:, 0], PT_[:, c]), 3, mode="edge"), k, "valid"); U, VV = np.meshgrid(u, v, indexing="ij"); H_, W_, C_ = f(1)[:, None], f(2)[:, None], f(3)[:, None]
    X = C_ + VV * W_ * np.where(np.abs(VV) > 1, 1 + .30 * (np.abs(VV) - 1), 1); Y = BL * U; prof = np.clip(1 - np.abs(VV) ** 2.2, 0, 1) ** .60; side = prof * (1 - prof) * 4
    fold = .016 * np.sin(Y * 23 + 2.6 * np.sin(X * 5 + seed) + seed * 2.1) * side + .012 * np.sin(Y * 41 + 3.1 * np.sin(X * 7 + 1.3 * seed)) * side + .016 * fbm(X, Y, .55, 3, 11 + seed) * (.3 + .7 * prof); flat = np.clip(np.abs(VV) - 1, 0, 1)
    Z = H_ * prof + fold * np.clip(H_ / .14, 0, 1) + .012 + .020 * flat * (1 + np.sin(Y * 17 + 3 * seed)) * .5; Z = np.maximum(Z, .010); ed = .035 * fbm(X * 0, Y, .5, 2, seed + 3) * flat; X = X + np.sign(VV) * ed
    V_ = [];
    for i in range(NU):
        for j in range(NV): p = Vector((x, y, 0)) + hz * (L * .5 - (L - BL) - float(Y[i, j])) + fy * float(X[i, j]); V_.append((p.x, p.y, gz(p.x, p.y) + float(Z[i, j])) if flat[i, j] > 0 else (p.x, p.y, z0 + float(Z[i, j])))
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], [(a * NV + b, a * NV + b + 1, (a + 1) * NV + b + 1, (a + 1) * NV + b) for a in range(NU - 1) for b in range(NV - 1)]); [setattr(p, "use_smooth", True) for p in me.polygons]; uv = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); uv.data.foreach_set("uv", np.stack([X.ravel(), Y.ravel()], -1)[li].astype(np.float32).ravel()); me.materials.append(wool); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.update(); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .014; s2 = o.modifiers.new("s", "SUBSURF"); s2.levels = s2.render_levels = 1
    # ---- the head: everything above the shoulders of the model, laid on its side
    f_ = PP.person(name + "_who", kind, 1.70); PP.look(f_, "gang_dark"); bpy.context.view_layer.update(); R = Matrix((fy.cross(hz), fy, hz)).transposed().to_4x4(); ph = .060; nx = Vector((x, y, 0)) + hz * (L * .5)
    for q in [q for q in f_.children_recursive if q.type == "MESH"]:
        M = f_.matrix_world.inverted() @ q.matrix_world; P = np.array([(M @ w.co)[:] for w in q.data.vertices]); cut = 1.70 * .835
        if P[:, 2].max() < cut: bpy.data.objects.remove(q); continue
        import bmesh
        bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[w for w in bm.verts if P[w.index][2] < cut or abs(P[w.index][0]) > .135], context="VERTS"); md = q.data.copy(); bm.to_mesh(md); bm.free(); q.data = md; P = P[(P[:, 2] >= cut) & (np.abs(P[:, 0]) <= .135)]; A = np.array(R)[:3, :3]; lo = np.quantile((P @ A.T)[:, 2], .01); top = P[:, 2].max(); cx, cy = np.median(P[:, 0]), np.median(P[:, 1])
        f_.matrix_world = Matrix.Translation((nx.x - hz.x * top, nx.y - hz.y * top, z0 + ph - lo)) @ R; bpy.context.view_layer.update()
    bpy.ops.mesh.primitive_cube_add(size=1, location=(nx.x - hz.x * .11, nx.y - hz.y * .11, z0 + ph * .5)); q = bpy.context.object; q.name = name + "_pillow"; q.scale = (.26, .40, ph + .014) if not cover else (.20, .27, ph + .006); q.rotation_euler.z = math.radians(head_deg + 7 * (-1) ** seed); b = q.modifiers.new("b", "BEVEL"); b.width = .03; b.segments = 5; s3 = q.modifiers.new("s", "SUBSURF"); s3.levels = s3.render_levels = 2; q.data.materials.append(pillow or wool); return f_
