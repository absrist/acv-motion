"""Chapter V, line 379: "The gang gets smaller. From over 40 to 8 or 10." (PC, 2 Jan 2027). It takes the place of the 40 dots on black (user, 2 Jan, 3 times: "Instead of the dots, use something else here").
The same camp, the same camera, twice: 42 sleeping mats round the fire, then 8. Nobody is seen. Built inside the finished camp of VI S19.
  MATS=42|8 blender -b renders/final/CH06_S19_camp-before-dawn_v2.blend -y --python gang_smaller_v1.py -- <out.blend> [still.png frame]
The edit cuts (or dissolves) from one clip to the other at the same second: the camera stands at the same place."""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
V_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [V_, V_ + "/figures"]
import move_cam as MC
a = sys.argv[sys.argv.index("--") + 1:]; M = int(os.environ.get("MATS", "42")); N = int(os.environ.get("FB1_FRAMES", "240")); sc = bpy.context.scene; sc.frame_set(1); rs = random.Random(7); dg = bpy.context.evaluated_depsgraph_get()
B = [bpy.data.objects[f"ACV_blanket_{i}"] for i in range(18)]; P = [bpy.data.objects[f"ACV_pillow_{i}"] for i in range(18)]; ground = bpy.data.objects["ACV_camp_ground"]
def gz(x, y): ok, p, n, _ = ground.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1))); return (p.z, n) if ok else (0., Vector((0, 0, 1)))
# 3 rings: 9 + 14 + 19 mats, feet to the fire
ring = [(2.45, 9, .15), (4.75, 14, .05), (7.05, 19, .22)]; S = []
for r, n, o in ring:
    for k in range(n): t = 2 * math.pi * (k + o) / n + rs.uniform(-.05, .05); S.append((t, r + rs.uniform(-.14, .14)))
rel = []      # a mat and its pillow as 1 pair, seen from the fire
GEAR = []      # the rifle and the slippers beside a mat go with it
for i, (b, p) in enumerate(zip(B, P)):
    g = [o for o in bpy.data.objects if o.name == f"ACV_rifle_{i}" or o.name.startswith((f"ACV_slipper_{i}_", f"ACV_slipper_strap_{i}_"))]; GEAR += g
    w = b.matrix_world.translation; t = math.atan2(w.y, w.x); R = Matrix.Rotation(-t, 4, "Z"); c = Vector((w.x, w.y, 0)); rel.append(([(q, R @ Matrix.Translation(-c) @ q.matrix_world.copy()) for q in [b, p] + g], gz(w.x, w.y)[0]))
KEEP = {8: [0, 1, 2, 3, 5, 6, 7, 8]}.get(M, list(range(len(S)))); made = 0
for j, (t, r) in enumerate(S):
    if j not in KEEP: continue
    pair, z0 = rel[(j * 7) % 18]; x, y = r * math.cos(t), r * math.sin(t); z, nn = gz(x, y); tilt = Vector((0, 0, 1)).rotation_difference(nn).to_matrix().to_4x4(); W = Matrix.Translation((x, y, z - z0)) @ tilt @ Matrix.Rotation(t + rs.uniform(-.13, .13), 4, "Z")
    for q, m in pair:
        o = q.copy(); o.animation_data_clear(); o.name = f"ACV_mat{j}_{q.name[4:]}"; sc.collection.objects.link(o); o.parent = None; o.matrix_world = W @ m
    made += 1
for o in B + P + GEAR: o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith("ACV_radio"): o.hide_render = True      # it would stand on a mat now
print("MATS", made)
L = bpy.data.objects["ACV_lantern_embers"]; L.data.energy *= float(os.environ.get("FIRE", "13")); L.location.z = .62; L.data.shadow_soft_size = .2; L.data.color = (1.0, .36, .10); [setattr(m.node_tree.nodes[n].inputs[q], 'default_value', m.node_tree.nodes[n].inputs[q].default_value * float(os.environ.get('EMB', '2.5'))) for m in {o.data.materials[0] for o in bpy.data.objects if o.name.startswith('ACV_ember_') and o.data.materials} for n in m.node_tree.nodes.keys() for q in ('Emission Strength', 'Strength') if q in m.node_tree.nodes[n].inputs and m.node_tree.nodes[n].type in ('BSDF_PRINCIPLED', 'EMISSION') and not m.node_tree.nodes[n].inputs[q].is_linked]; L.data.animation_data_clear(); sc.view_settings.exposure += float(os.environ.get("EV", "-.85"))      # the glow reaches the mats round it
cam = sc.camera; K = [(0., Vector((-7.5, -3.3, 3.2)), Vector((.5, .25, .15)), Vector((0, 0, 0))), (1., Vector((-7.4, .0, 4.2)), Vector((.5, -.1, 0)), Vector((0, 0, 0)))]      # inside the clearing, under the branches: along the edge, slowly higher
if os.environ.get("CAM"): v = [float(x) for x in os.environ["CAM"].split(",")]; K = [(0., Vector(v[0:3]), Vector(v[3:6]), Vector((0, 0, 0))), (1., Vector(v[6:9]), Vector(v[9:12]), Vector((0, 0, 0)))]
MC.ride(cam, K, N, lens=float(os.environ.get("LENS", "22")), fstop=8.)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=True) if a[0] != "-" else None
if len(a) > 2:
    sc.frame_set(int(a[2])); sc.render.resolution_percentage = int(os.environ.get("PCT", "40")); sc.cycles.samples = 24; sc.cycles.device = "GPU"; sc.render.filepath = a[1]; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
print("DONE", flush=True)
