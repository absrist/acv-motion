"""A real front windscreen for the round white car of the film (PC, 2 Jan 2027). User: "The car's front windsheild should look more like front windshield please. Only that fix".
After photos of the real car on Wikimedia Commons (1996 saloon, and a white one from the front): one wide curved glass over nearly the whole width of the cabin, wider below than above, round corners, a black
rubber seal with a thin bright strip, 2 wipers whose blades lie low and point to the car's left, the back of the mirror in the middle above. Nobody can be seen through it: sky and trees are mirrored in it and glide past while it drives.
  import car_front as CF;  CF.front(root)      root = ACV_car_root; the glass follows the cabin that is there, nothing of the car is changed"""
import bpy, math, sys
import numpy as np
from mathutils import Vector
B0, T0, YB, YT = Vector((.915, 0, 1.085)), Vector((.452, 0, 1.512)), .588, .535      # middle of the lower and the upper edge (in the car's own frame), half widths
def _mat(name, c, rough, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; return m
def _glass():
    m = _mat("ACV_front_glass", (.0055, .0075, .0078), .05); t = m.node_tree; N, L = t.nodes, t.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); b.inputs["IOR"].default_value = 1.6
    w, h = 768, 432; x, y = np.meshgrid((np.arange(w) + .5) / w * 1.3 - .65, (np.arange(h) + .5) / h); ss = lambda a, lo, hi: (lambda u: u * u * (3 - 2 * u))(np.clip((a - lo) / (hi - lo), 0, 1))
    dash = (1 - ss(y, .12, .19)) * .016; mir = (1 - ss(np.maximum(np.abs(x) / .135, np.abs(y - .865) / .060), .86, 1.06)) * .030; stem = (1 - ss(np.abs(x), .010, .018)) * ss(y, .90, .95) * .022; v = .0045 + dash + np.maximum(mir, stem); px = np.ones((h, w, 4), np.float32); px[..., 0], px[..., 1], px[..., 2] = v * .86, v * 1.0, v * .98
    im = bpy.data.images.new("ACV_front_glass_inside", w, h, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); ti = N.new("ShaderNodeTexImage"); ti.image = im; uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; L.new(uv.outputs[0], ti.inputs[0]); L.new(ti.outputs[0], b.inputs["Base Color"])
    # what the glass mirrors: pale sky with the dark crowns of trees in it; the pattern belongs to the road, so it glides over the glass
    ge, tc = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = (.22, .22, .22); L.new(ge.outputs["Position"], a.inputs[0]); r = N.new("ShaderNodeVectorMath"); r.operation = "MULTIPLY"; r.inputs[1].default_value = (.55, .55, .55); L.new(tc.outputs["Reflection"], r.inputs[0]); s = N.new("ShaderNodeVectorMath"); L.new(a.outputs[0], s.inputs[0]); L.new(r.outputs[0], s.inputs[1])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.35; n.inputs["Detail"].default_value = 2.2; n.inputs["Roughness"].default_value = .55; L.new(s.outputs[0], n.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .40, .62, .12, 1.0; L.new(n.outputs[0], mr.inputs[0])
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sx.inputs[0]); up = N.new("ShaderNodeMapRange"); up.interpolation_type = "SMOOTHSTEP"; up.inputs[1].default_value, up.inputs[2].default_value, up.inputs[3].default_value, up.inputs[4].default_value = .05, .98, .20, 1.0; L.new(sx.outputs[1], up.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(mr.outputs[0], mu.inputs[0]); L.new(up.outputs[0], mu.inputs[1]); st = N.new("ShaderNodeMath"); st.name = "ACV_sky_in_glass"; st.operation = "MULTIPLY"; st.inputs[1].default_value = .17; L.new(mu.outputs[0], st.inputs[0]); b.inputs["Emission Color"].default_value = (.80, .93, .92, 1); L.new(st.outputs[0], b.inputs["Emission Strength"]); return m
def front(root):
    sc = bpy.context.scene; bpy.context.view_layer.update(); cab = next(o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("ACV_car_cabin")); M = root.matrix_world.inverted() @ cab.matrix_world; I = M.inverted(); R = I.to_3x3(); d = (T0 - B0); SL = d.length; d.normalize(); nv = Vector((-d.z, 0, d.x)); nv = nv if nv.x > 0 else -nv
    def on(y, s, off=.010):      # a place on the cabin: y = to the car's left, s = metres up the slope
        P = B0 + d * s + Vector((0, y, 0)); ok, p, q, _ = cab.ray_cast(I @ (P + nv * .7), (R @ -nv).normalized()); assert ok, ("no cabin under the glass", y, s); return (M @ p) + ((M.to_3x3() @ q).normalized()) * off
    # the outline: 4 corners, rounded; both long edges a little higher in the middle
    C = [(-YB, 0, .060), (YB, 0, .060), (YT, SL, .105), (-YT, SL, .105)]; O = []
    for i in range(4):
        p0, p1, p2 = (np.array(C[(i + k) % 4][:2]) for k in (-1, 0, 1)); r = C[i][2]; a, b = (p0 - p1) / np.linalg.norm(p0 - p1), (p2 - p1) / np.linalg.norm(p2 - p1); th = math.acos(float(a @ b)); k = r / math.tan(th / 2); c = p1 + (a + b) / np.linalg.norm(a + b) * r / math.sin(th / 2); u0, u1 = p1 + a * k - c, p1 + b * k - c; g0 = math.atan2(u0[1], u0[0]); dg = (math.atan2(u1[1], u1[0]) - g0 + math.pi) % (2 * math.pi) - math.pi; O += [c + r * np.array([math.cos(g0 + dg * j / 12), math.sin(g0 + dg * j / 12)]) for j in range(13)]
        q0, q1 = O[-1], None; p3 = np.array(C[(i + 2) % 4][:2]); a2, b2 = (p1 - p2) / np.linalg.norm(p1 - p2), (p3 - p2) / np.linalg.norm(p3 - p2); th2 = math.acos(float(a2 @ b2)); q1 = p2 + a2 * C[(i + 1) % 4][2] / math.tan(th2 / 2); m = 26 if i % 2 == 0 else 16; O += [q0 + (q1 - q0) * j / m for j in range(1, m)]
    O = np.array(O); O[:, 1] += (.016 + .016 * O[:, 1] / SL) * (1 - (O[:, 0] / YB) ** 2); cen = np.array([0, SL * .5]); n, K_ = len(O), 16; V, U = [on(*cen)], [(0.5, .5)]
    for k in range(1, K_ + 1):
        for q in O: p = cen + (q - cen) * k / K_; V.append(on(float(p[0]), float(p[1]))); U.append((p[0] / 1.3 + .5, p[1] / SL))
    F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + (k - 1) * n + j, 1 + k * n + j, 1 + k * n + (j + 1) % n, 1 + (k - 1) * n + (j + 1) % n) for k in range(1, K_) for j in range(n)]; me = bpy.data.meshes.new("ACV_car_front_glass"); me.from_pydata([tuple(v) for v in V], [], F); uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): uv.data[li].uv = U[vi]
    me.update(); g = me.polygons[n + 5].normal.x; (me.flip_normals() if g < 0 else None); me.materials.append(_glass()); out = [bpy.data.objects.new("ACV_car_front_glass", me)]
    def tube(name, pts, r, mat, cyclic=False, r1=None):
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True; s_ = cu.splines.new("POLY"); s_.points.add(len(pts) - 1); [setattr(a, "co", (*b, 1)) for a, b in zip(s_.points, pts)]; s_.use_cyclic_u = cyclic
        if r1: [setattr(a, "radius", 1 + (r1 / r - 1) * i / (len(pts) - 1)) for i, a in enumerate(s_.points)]
        cu.materials.append(mat); o = bpy.data.objects.new(name, cu); out.append(o); return o
    rub, chr_, blk = _mat("ACV_front_seal", (.010, .012, .012), .55), _mat("ACV_front_strip", (.62, .66, .65), .22, 1.0), _mat("ACV_front_wiper", (.008, .009, .009), .45); grow = lambda e: [on(float(q[0] + e * np.sign(q[0]) * min(1, abs(q[0]) / YT)), float(q[1] + e * (1 if q[1] > SL * .5 else -1) * min(1, abs(q[1] - SL * .5) / (SL * .42))), .008) for q in O]
    tube("ACV_car_front_seal", grow(0), .0165, rub, True); tube("ACV_car_front_strip", grow(.017), .0055, chr_, True)
    for y0 in (-.335, .135):      # the 2 wipers
        an = math.radians(15); a = np.array([y0 + .035, .050]); b = a + .375 * np.array([math.cos(an), math.sin(an)]); bl = [on(float(p[0]), float(p[1]), .024) for p in (a + (b - a) * i / 12 for i in range(13))]; tube("ACV_car_wiper_blade", bl, .0075, blk); mid = a + (b - a) * .52; piv = np.array([y0, -.012]); arm = [on(float(p[0]), float(p[1]), .020 + .024 * math.sin(math.pi * i / 8) ** .8) for i, p in enumerate(piv + (mid - piv) * i / 8 for i in range(9))]; tube("ACV_car_wiper_arm", arm, .0068, blk, r1=.0045)
        bm_ = bpy.data.meshes.new("ACV_car_wiper_foot"); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.018); bm.to_mesh(bm_); bm.free(); [setattr(p, "use_smooth", True) for p in bm_.polygons]; bm_.materials.append(chr_); f = bpy.data.objects.new("ACV_car_wiper_foot", bm_); f.location = on(float(piv[0]), float(piv[1]), .012); out.append(f)
    for o in out: sc.collection.objects.link(o); o.parent = root
    return out
