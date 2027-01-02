# kit2.py: the shared textured vehicles (assets/vehicles/kit_v2, made on the PC) in the Mac's scenes. Mac, 2 Jan 2027. exec() it inside a render-time block, then:
#   k2_load(night=True, wet=.8)                                   newest kit; names(): auto, bus (sarige, vajra), hatchback, sedan, suv, truck, scooter, motorbike
#   k2("auto", x, y, z, heading, col="#EDEDEA", lamps=True)       heading: 0 = north, clockwise; z = the road's surface; lamps = head lamps with light on the road and red tail light
import glob as _g, math as _m2
from mathutils import Vector as _V2
K2 = {}
def k2_load(night=True, wet=.8, kit=None):
    f = kit or sorted(_g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "vehicles", "kit_v2", "ACV_vehicle_kit_v2_*.blend")))[-1]
    with bpy.data.libraries.load(f, link=False) as (a, b): b.collections = [c for c in a.collections if c.startswith("ACV_k2_")]
    for c in b.collections:
        for o in c.objects:
            if o.type == "MESH": K2.setdefault(c.name[7:], []).append(o.data)
    for m in bpy.data.materials:
        if m.get("acv_kit") == "k2" and m.node_tree:
            if "ACV_wet" in m.node_tree.nodes: m.node_tree.nodes["ACV_wet"].outputs[0].default_value = wet
            if "ACV_lamps" in m.node_tree.nodes: m.node_tree.nodes["ACV_lamps"].outputs[0].default_value = 6. if night else 0.
    print("kit2:", os.path.basename(f), {k: len(v) for k, v in K2.items()}, flush=True)
def _k2l(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
def k2(kind, x, y, z, heading, col="#EDEDEA", lamps=True, var=0, power=1.):
    me = K2[kind][var % len(K2[kind])]; o = bpy.data.objects.new("K2_" + kind, me); a = _m2.pi / 2 - _m2.radians(heading); o.location = (x, y, z - min(v[2] for v in o.bound_box)); o.rotation_euler = (0, 0, a); o["vcol"] = _k2l(col) + [1.]; sc.collection.objects.link(o)
    if not lamps: return o
    bb = [_V2(v) for v in o.bound_box]; L_, W_ = max(v.x for v in bb), max(abs(v.y) for v in bb); H_ = {"bus": .95, "truck": 1.0, "auto": .72, "scooter": .85, "motorbike": .85}.get(kind, .68); f_, s_ = _V2((_m2.cos(a), _m2.sin(a), 0)), _V2((-_m2.sin(a), _m2.cos(a), 0)); p0 = _V2((x, y, z))
    for d_ in ((0,) if kind in ("auto", "scooter", "motorbike") else (-.72, .72)):
        p_ = p0 + f_ * (L_ + .03) + s_ * d_ * W_ + _V2((0, 0, H_)); l_ = bpy.data.lights.new("K2_head", "SPOT"); l_.energy = (260 if kind in ("bus", "truck") else 150) * power; l_.color = (1, .86, .66) if kind in ("auto", "bus", "truck", "scooter") else (.92, .95, 1); l_.spot_size = _m2.radians(70); l_.spot_blend = .9; l_.shadow_soft_size = .05; q = bpy.data.objects.new("K2_head", l_); q.location = p_; q.rotation_euler = (f_ + _V2((0, 0, -.16))).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(q)
        me_ = bpy.data.meshes.get("K2_disc")
        if me_ is None: me_ = bpy.data.meshes.new("K2_disc"); n_ = 14; me_.from_pydata([(0, .085 * _m2.cos(t * 2 * _m2.pi / n_), .085 * _m2.sin(t * 2 * _m2.pi / n_)) for t in range(n_)], [], [tuple(range(n_))]); mt = bpy.data.materials.new("K2_lamp"); nt = mt.node_tree; nt.nodes.clear(); e_ = nt.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value = (1, .9, .74, 1); e_.inputs[1].default_value = 28; u_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e_.outputs[0], u_.inputs[0]); me_.materials.append(mt)
        q = bpy.data.objects.new("K2_disc", me_); q.location = p_; q.rotation_euler = (0, 0, a); sc.collection.objects.link(q)
    l_ = bpy.data.lights.new("K2_tail", "POINT"); l_.energy = 5 * power; l_.color = (1, .05, .02); l_.shadow_soft_size = .1; q = bpy.data.objects.new("K2_tail", l_); q.location = p0 - f_ * (L_ + .35) + _V2((0, 0, H_)); sc.collection.objects.link(q)
    return o
