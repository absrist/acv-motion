"""IX S02b, the stopped bus (PC, 29 Dec 2026). The headlights began 1.7 m in front of the bus with a hard curved edge, and the flat road behind it was black: it looked as if the men stood on a hill.
A soft light under the bumper joins the two, so the light starts at the bus and the road is flat again. It lights only the road and its edges, and it follows the headlights' strength.
  blender -b <in.blend> -y --python bus_near_light_v1.py -- <out.blend | -> [energy as a share of 1 headlight]      env AT = a picture in which the bus stands; OUTB, NEARK = the same 2 values as env (for a test together with another script)"""
import bpy, sys, os
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; out = os.environ.get("OUTB") or a[0]; K = float(os.environ.get("NEARK", a[1] if len(a) > 1 else ".04")); sc = bpy.context.scene; sc.frame_set(int(os.environ.get("AT", "192"))); D = bpy.data.objects; bus = D["ACV_bus"]; B = [D["ACV_bus_beam1"], D["ACV_bus_beam-1"]]
m = sum((o.matrix_world.translation for o in B), Vector()) / 2; f = -(bus.matrix_world.to_3x3() @ Vector((-1, 0, 0))); f.z = 0; f.normalize(); FW = float(os.environ.get("FW", ".55")); ZL = float(os.environ.get("ZL", ".85")); SX, SY = float(os.environ.get("SX", "2.2")), float(os.environ.get("SY", "1.3"))
l = bpy.data.lights.new("ACV_bus_near", "AREA"); l.shape = "ELLIPSE"; l.size, l.size_y = SX, SY; l.color = B[0].data.color; o = D.new("ACV_bus_near", l); bus.users_collection[0].objects.link(o); o.visible_camera = False
z = -(f * float(os.environ.get("TILT", ".5")) + Vector((0, 0, -1))).normalized(); x = f.cross(Vector((0, 0, 1))).normalized(); y = z.cross(x); p = m + f * FW; p.z = ZL; W = Matrix((x, y, z)).transposed().to_4x4(); W.translation = p
o.parent = bus; o.matrix_parent_inverse = bus.matrix_world.inverted(); o.matrix_basis = W
rc = bpy.data.collections.new("ACV_road_only"); [rc.objects.link(q) for q in D if q.type == "MESH" and q.name.startswith(("ACV_road", "ACV_fields", "ACV_verge"))]; o.light_linking.receiver_collection = rc
for q in B:      # the cones: wider and soft to their middle, so the road brightens over some metres
    q.data.spot_size = float(os.environ.get("SPOT", q.data.spot_size)); q.data.spot_blend = float(os.environ.get("BLEND", q.data.spot_blend)); q.data.shadow_soft_size = float(os.environ.get("SOFT", q.data.shadow_soft_size)); gain = float(os.environ.get("GAIN", "1"))
K2 = float(os.environ.get("BOUNCE", "0"))      # the lit road throws a little light back on the bus: bumper, plate and tyres are seen, so it stands on the road
l2 = bpy.data.lights.new("ACV_bus_bounce", "AREA"); l2.shape = "ELLIPSE"; l2.size, l2.size_y = 2.6, .9; l2.color = B[0].data.color; o2 = D.new("ACV_bus_bounce", l2); bus.users_collection[0].objects.link(o2); o2.visible_camera = False
z = -(-f + Vector((0, 0, .10))).normalized(); y = z.cross(x); p = m + f * float(os.environ.get("BW", "1.7")); p.z = float(os.environ.get("BZ", ".34")); W = Matrix((x, y, z)).transposed().to_4x4(); W.translation = p
o2.parent = bus; o2.matrix_parent_inverse = bus.matrix_world.inverted(); o2.matrix_basis = W; bc = bpy.data.collections.new("ACV_bus_only"); [bc.objects.link(q) for q in bus.children_recursive if q.type == "MESH" and "haze" not in q.name and "beam" not in q.name]; o2.light_linking.receiver_collection = bc
fc = []
ad = B[0].data.animation_data
if ad and ad.action:
    for lay in ad.action.layers:
        for st in lay.strips:
            for bag in st.channelbags: fc += [c for c in bag.fcurves if c.data_path == "energy"]
if fc and gain != 1:
    for q in B:
        for lay in q.data.animation_data.action.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for c in bag.fcurves:
                        if c.data_path == "energy": [(setattr(kp, "co", (kp.co[0], kp.co[1] * gain)), setattr(kp, "handle_left", (kp.handle_left[0], kp.handle_left[1] * gain)), setattr(kp, "handle_right", (kp.handle_right[0], kp.handle_right[1] * gain))) for kp in c.keyframe_points]
if fc:
    for kp in fc[0].keyframe_points: l.energy = kp.co[1] * K; l.keyframe_insert("energy", frame=kp.co[0]); l2.energy = kp.co[1] * K2; l2.keyframe_insert("energy", frame=kp.co[0])
else: l.energy = B[0].data.energy * K; l2.energy = B[0].data.energy * K2
bpy.context.view_layer.update(); print("[near] at", [round(v, 2) for v in o.matrix_world.translation], "keys", len(fc[0].keyframe_points) if fc else 0, "lights", [q.name for q in rc.objects], flush=True)
if out != "-": bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("[near] saved", out, flush=True)
