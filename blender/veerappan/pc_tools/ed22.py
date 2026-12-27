import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('PP.LOOKS["plain"] = ((.30, .31, .29), .72, .62, .0, .85)\n','PP.LOOKS["plain"] = ((.30, .31, .29), .72, .62, .0, .85); PP.LOOKS["red_day"] = (*PP.LOOKS["red"][:2], E("GAIN", ".34"), .0, .50); PP.LOOKS["pale_dusk"] = ((.74, .70, .60), .80, E("GAIN", "1.6"), .0, .80)\n'),
('''    q = p + d * E("D", "8.6") + r * E("S", "-1.5"); v = stand("veerappan", "leader-tall", 1.80, "red_soft", q.x, q.y,''',
 '''    c = sc.camera; up = math.radians(E("UP", "5.6")); q = p + d * E("D", "7.0") + r * E("S", "-.55")
    for f in range(1, sc.frame_end + 1): sc.frame_set(f); c.rotation_quaternion = c.rotation_quaternion @ Quaternion((1, 0, 0), up); c.keyframe_insert("rotation_quaternion", frame=f)      # the lens looks a little higher now: there is somebody to see
    sc.frame_set(F0); v = stand("veerappan", "leader-tall", 1.80, "red_day", q.x, q.y,'''),
('from mathutils import Vector\nHERE','from mathutils import Vector, Quaternion\nHERE'),
('os.environ.get("LOOK", "pale")','os.environ.get("LOOK", "pale_dusk")'),
('T.rotation_euler = (math.radians(90 - E("DOWN", "7")), 0, math.radians(E("OUT", "4"))); only_him(','T.rotation_euler = (math.radians(90 - E("DOWN", "7")), 0, math.radians(E("OUT", "4"))); torch(v, E("TX", "-.26"), E("TY", ".42"), E("TZ", ".84"), math.radians(E("DOWN", "7")), math.radians(E("OUT", "4"))); only_him('),
('px = lambda y: 1.05','''def torch(f, x, y, z, down, out):
    """the old steel torch of Chapter XI (S12) in his hand; its glass sits just behind the lamp"""
    with bpy.data.libraries.load(os.environ["TORCHBLEND"], link=False) as (a, b): b.objects = [n for n in a.objects if n.startswith("ACV_torch")]
    e = bpy.data.objects.new("ACV_torch_hold", None); col.objects.link(e); e.parent = f; e.location = (x, y, z); e.rotation_euler = (math.radians(-90) - down, 0, out)
    for o in b.objects: col.objects.link(o); o.parent = e; o.matrix_parent_inverse.identity(); o.location = (0, 0, -.19); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); log("torch part", o.name, [round(v, 3) for v in o.dimensions])


px = lambda y: 1.05'''),
])
