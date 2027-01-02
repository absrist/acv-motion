"""The back of the round white car, for shots in which we stand close behind it (PC, 2 Jan 2027). The tail lamps were plain dark balls and read as 2 holes; the rear wings were loose shapes stuck through the body, with a torn line where they met.
  import car_back as CB;  CB.back(root)      root = ACV_car_root. Body and wings become 1 piece whose seams are rounded off in the light; each lamp gets a bright ring and a smoky lens with ribs (never clear red: red belongs to Veerappan)"""
import bpy, bmesh, math
from mathutils import Matrix, Vector
def _mat(name, c, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; return m
def back(root, radius=.055):
    bpy.context.view_layer.update(); sc = bpy.context.scene; kids = root.children_recursive; get = lambda p: [o for o in kids if o.type == "MESH" and o.name.startswith(p)]
    body = get("ACV_car_body")[0]; old = get("ACV_car_taillamp"); parts = [body] + get("ACV_car_rear") + get("ACV_car_fender"); I = body.matrix_world.inverted(); bm = bmesh.new()
    for o in parts:
        me = o.data.copy(); me.transform(I @ o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("ACV_car_body_1piece"); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]; [setattr(p, "material_index", 0) for p in me.polygons]; pm = body.material_slots[0].material.copy(); pm.name = "ACV_car_paint_1piece"; me.materials.append(pm); body.data = me
    for o in parts[1:]: bpy.data.objects.remove(o)
    t = pm.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); bv = t.nodes.new("ShaderNodeBevel"); bv.samples = 8; bv.inputs["Radius"].default_value = radius; t.links.new(bv.outputs[0], b.inputs["Normal"])
    for o in old: bpy.data.objects.remove(o)
    lens, ring = _mat("ACV_car_tail_lens", (.085, .034, .024), .16, coat=1.0), _mat("ACV_car_tail_ring", (.62, .66, .65), .22, 1.0); t = lens.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); tc = t.nodes.new("ShaderNodeTexCoord"); w = t.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS"; w.rings_direction = "X"; w.inputs["Scale"].default_value = 26; bu = t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .25; bu.inputs["Distance"].default_value = .002; t.links.new(tc.outputs["Object"], w.inputs["Vector"]); t.links.new(w.outputs["Color"], bu.inputs["Height"]); t.links.new(bu.outputs[0], b.inputs["Normal"])
    out = []; C = body.matrix_world.inverted()
    for s in (-1, 1):      # where the body stands behind the wing: straight from behind onto the paint
        y, z = s * .605, .735; ok, p, n, _ = body.ray_cast(Vector((-3.2, y, z)), Vector((1, 0, 0))); assert ok, "no body behind the lamp"; q = Vector((-1, 0, 0)).rotation_difference(Vector(n).normalized().lerp(Vector((-1, 0, 0)), .55).normalized()).to_matrix().to_4x4(); M = Matrix.Translation(p) @ q
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1); bm.transform(Matrix.Diagonal((.030, .050, .050, 1))); me = bpy.data.meshes.new("ACV_car_tail_lens"); bm.to_mesh(me); bm.free(); [setattr(f, "use_smooth", True) for f in me.polygons]; me.materials.append(lens); o = bpy.data.objects.new("ACV_car_tail_lens", me); o.matrix_world = M; out.append((o, M))
        me = bpy.data.meshes.new("ACV_car_tail_ring"); R, r, V, F = .053, .0085, [], []
        for i in range(48):
            for j in range(12): a, c = i / 48 * math.tau, j / 12 * math.tau; k = R + r * math.cos(c); V.append((-r * math.sin(c) - .002, k * math.cos(a), k * math.sin(a))); F.append((i * 12 + j, i * 12 + (j + 1) % 12, ((i + 1) % 48) * 12 + (j + 1) % 12, ((i + 1) % 48) * 12 + j))
        me.from_pydata(V, [], F); me.update(); [setattr(f, "use_smooth", True) for f in me.polygons]; me.materials.append(ring); o = bpy.data.objects.new("ACV_car_tail_ring", me); out.append((o, M))
    L = body.matrix_local.copy() if body.parent == root else root.matrix_world.inverted() @ body.matrix_world
    for o, M in out: sc.collection.objects.link(o); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_basis = L @ M
    return [o for o, _ in out]
