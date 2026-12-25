"""Mist sheets without steps on the ground (PC, 26 Dec 2026). A flat sheet (ACV_mist_*) cuts the ground in a hard line, and 6 to 10 of them behind each other look like terraces. Here each sheet fades in over FADE metres above the ground.
    blender -b <scene.blend> -y --python soft_mist_v1.py -- <new .blend> [fade in metres, .7]
The ground's height is read once from the scene into a small picture (from above), and every sheet looks up its own height over it. The picture is packed into the new file; the old file stays."""
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; FADE = float(a[1]) if len(a) > 1 else .7; X0, X1, Y0, Y1, S = -56., 56., -4., 60., .2
dg = bpy.context.evaluated_depsgraph_get(); G = [o for o in bpy.data.objects if o.type == "MESH" and (o.name == "ACV_forest_floor" or o.name.startswith("ACV_path_mud"))]; print("GROUND", [o.name for o in G]); assert len(G) >= 2
T = [(BVHTree.FromObject(o, dg), o.matrix_world.copy()) for o in G]; nx, ny = int((X1 - X0) / S), int((Y1 - Y0) / S); H = np.full((ny, nx), -1., np.float32)
for t, m in T:
    im = m.inverted(); dn = (im.to_3x3() @ Vector((0, 0, -1))).normalized()
    for j in range(ny):
        y = Y0 + (j + .5) * S
        for i in range(nx):
            h = t.ray_cast(im @ Vector((X0 + (i + .5) * S, y, 30)), dn)[0]
            if h is not None: z = (m @ h).z; H[j, i] = max(H[j, i], z)
print("HEIGHT", nx, ny, "from %.2f to %.2f" % (H.min(), H.max()))
px = np.ones((ny, nx, 4), np.float32); px[..., 0] = px[..., 1] = px[..., 2] = H; img = bpy.data.images.new("ACV_ground_height", nx, ny, alpha=False, float_buffer=True, is_data=True); img.pixels.foreach_set(px.ravel()); img.update(); img.pack(); n = 0
for mt in {o.data.materials[0] for o in bpy.data.objects if o.name.startswith("ACV_mist_") and o.type == "MESH"}:
    N, L = mt.node_tree.nodes, mt.node_tree.links; mix = next(q for q in N if q.type == "MIX_SHADER"); lk = mix.inputs[0].links[0]; src = lk.from_socket; ge = N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.vector_type = "POINT"; mp.inputs["Location"].default_value = (-X0 / (X1 - X0), -Y0 / (Y1 - Y0), 0); mp.inputs["Scale"].default_value = (1 / (X1 - X0), 1 / (Y1 - Y0), 1); L.new(ge.outputs["Position"], mp.inputs[0])
    ti = N.new("ShaderNodeTexImage"); ti.image = img; ti.interpolation = "Cubic"; ti.extension = "EXTEND"; L.new(mp.outputs[0], ti.inputs[0]); sp = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); sc = N.new("ShaderNodeSeparateColor"); L.new(ti.outputs[0], sc.inputs[0]); sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; L.new(sp.outputs[2], sb.inputs[0]); L.new(sc.outputs[0], sb.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[1].default_value = -.02; mr.inputs[2].default_value = FADE; L.new(sb.outputs[0], mr.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(src, mu.inputs[0]); L.new(mr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], mix.inputs[0]); n += 1
print("SOFT", n, "materials"); bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
