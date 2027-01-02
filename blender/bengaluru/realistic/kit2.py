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
    for me in K2.get("auto", []):      # the kit's dark wheel box is wider than the auto's nose and sticks out in front (seen 3 Jan 2027 at eye level): make it narrow. Does nothing once the kit itself is mended
        bx_ = [v for v in me.vertices if abs(abs(v.co.y) - .51) < .008 and min(abs(v.co.x - .85), abs(v.co.x - 1.35)) < .01 and min(abs(v.co.z - .1), abs(v.co.z - .5)) < .01]
        if len(bx_) == 8:
            for v in bx_: v.co.y *= .28; v.co.x = min(v.co.x, 1.16)
            me.update(); print("kit2: auto's front wheel box made narrow", flush=True)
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
K2PAL = [("#EDEDEA", .30), ("#B9BDC0", .20), ("#6E7276", .13), ("#1E2022", .10), ("#8E1F1F", .08), ("#2E3F5C", .07), ("#C9C2B0", .07), ("#4A5A48", .05)]      # Bengaluru's cars: mostly white, silver, grey (same list as the PC's realify_vehicles.py)
def k2_swap(night=False, wet=.8, kit=None, pal=None):
    """every vehicle that build_ulsoor scattered (UL_V_<kind>) becomes the textured one, at the same place; paint differs from car to car. pal = {"scooter": [("#C9281E", .5), ("#E23D2C", .5)]} gives one kind its own colours"""
    if not K2: k2_load(night, wet, kit)
    done = {}
    for o in list(sc.objects):
        if not o.name.startswith("UL_V_") or not o.modifiers: continue
        kd = o.name[5:].split(".")[0]; ms = K2.get(kd)
        if not ms: continue
        t = o.modifiers[0].node_group; N, L = t.nodes.new, t.links.new; ip = next(n for n in t.nodes if n.type == "INSTANCE_ON_POINTS"); go = next(n for n in t.nodes if n.type == "GROUP_OUTPUT"); col = bpy.data.collections.new("K2S_" + kd)
        for i, me in enumerate(ms): q = bpy.data.objects.new(f"K2S_{kd}_{i}", me); q.location = (0, 0, -min(v.co.z for v in me.vertices)); col.objects.link(q)
        ci = N("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = col; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = False; [t.links.remove(l) for l in list(ip.inputs["Instance"].links)]; L(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True
        so = lambda n_, nm, out=False: next(s for s in (n_.outputs if out else n_.inputs) if s.name == nm and s.enabled)
        rv = N("FunctionNodeRandomValue"); rv.data_type = "INT"; so(rv, "Min").default_value = 0; so(rv, "Max").default_value = len(ms) - 1; rv.inputs["Seed"].default_value = 11; L(so(rv, "Value", True), ip.inputs["Instance Index"])
        rc = N("FunctionNodeRandomValue"); rc.data_type = "FLOAT"; rc.inputs["Seed"].default_value = 29; rp = N("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; e = rp.color_ramp.elements; acc = 0.
        PL = (pal or {}).get(kd, K2PAL)
        while len(e) < len(PL): e.new(.5)
        for el, (h, w) in zip(e, PL): el.position = acc; el.color = (*_k2l(h), 1.); acc += w
        L(so(rc, "Value", True), rp.inputs[0]); st = N("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT_COLOR"; st.domain = "INSTANCE"; st.inputs["Name"].default_value = "vcol"; L(rp.outputs[0], so(st, "Value")); L(ip.outputs[0], st.inputs["Geometry"]); [t.links.remove(l) for l in list(go.inputs[0].links)]; L(st.outputs[0], go.inputs[0]); done[kd] = len(o.data.vertices)
    print("kit2: swapped", done, flush=True)

def k2_ground(pre=("UL_road", "UL_km_road", "UL_lane", "UL_edge", "UL_land", "VS_")):
    """a mesh of everything a wheel can stand on; gives the height under a point (user, 2 Jan: "The wheels of the vehicles aren't touching the road, check for all")"""
    from mathutils.bvhtree import BVHTree; V, F = [], []
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith(pre) and not o.hide_render and len(o.data.polygons): k = len(V); M = o.matrix_world; V += [tuple(M @ v.co) for v in o.data.vertices]; F += [[k + i for i in q.vertices] for q in o.data.polygons]
    t = BVHTree.FromPolygons(V, F); return lambda x, y, z: (lambda h: None if h[0] is None else h[0].z)(t.ray_cast(_V2((x, y, z + 1.2)), _V2((0, 0, -1)), 6.))
def k2_settle(**k):
    """puts every swapped vehicle on the road: height and slope from the road under its front and rear wheels. Call after k2_swap()"""
    g = k2_ground(**k); al, bad, far = [], 0, 0
    for o in list(sc.objects):
        kd = o.name[5:].split(".")[0]
        if not o.name.startswith("UL_V_") or not o.modifiers or kd not in K2: continue
        me = o.data; n = len(me.vertices); c = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); r = np.empty(n, np.float32); me.attributes["r"].data.foreach_get("value", r); xs = [v.co.x for v in K2[kd][0].vertices]; h = (max(xs) - min(xs)) * .31; tl = np.zeros(n, np.float32)
        for i in range(n):
            if c[i, 2] < -500: continue
            ca, sa = _m2.cos(r[i]), _m2.sin(r[i]); zf, zr = g(c[i, 0] + ca * h, c[i, 1] + sa * h, c[i, 2]), g(c[i, 0] - ca * h, c[i, 1] - sa * h, c[i, 2])
            if zf is None or zr is None: bad += 1; continue
            if abs(zf - zr) > .12 * 2 * h: zf = zr = g(*c[i]) or c[i, 2]; far += 1      # a wheel over a kerb: stay level
            al.append(c[i, 2] - (zf + zr) / 2); c[i, 2] = (zf + zr) / 2 + .002; tl[i] = -_m2.atan2(zf - zr, 2 * h)
        me.vertices.foreach_set("co", c.ravel()); a = me.attributes.get("tl") or me.attributes.new("tl", "FLOAT", "POINT"); a.data.foreach_set("value", tl); t = o.modifiers[0].node_group; cx = next(q for q in t.nodes if q.type == "COMBXYZ"); q = t.nodes.new("GeometryNodeInputNamedAttribute"); q.inputs["Name"].default_value = "tl"; t.links.new(next(s_ for s_ in q.outputs if s_.name == "Attribute" and s_.enabled), cx.inputs[1]); me.update()
    al = np.array(al) * 100; print("kit2: wheels, height over the road before: middle %.1f cm, worst %.1f to %.1f cm; now all at 0.2 cm; no road found %d, over a kerb %d, settled %d" % (np.median(al), al.min(), al.max(), bad, far, len(al)), flush=True)
