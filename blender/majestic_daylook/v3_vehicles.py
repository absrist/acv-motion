"""Majestic v3: vehicle colours as on Bengaluru roads, traffic on the widened roads.

v2 painted every car the same teal (the Blendkit model's own paint). v3 makes paint
variants of the car and truck (same model, own body paint) in the usual Indian mix:
cars mostly white and silver, then grey, black, red, blue, beige; goods-truck cabs in
orange, blue, yellow and white. BMTC buses, autos and scooters keep their v2 liveries.

Traffic is rebuilt with the v2 code (v2_traffic.py) on the new lane positions:
two lanes each way beside the median on primary and secondary roads.

Run inside Blender: exec v2_traffic.py into the same namespace first, then build_vehicles()
"""
import bpy, math
from mathutils import Vector

CAR_PAINTS = [("white", "#e9e9e6", 9), ("silver", "#b9bcbe", 5), ("grey", "#6d7174", 3),
              ("black", "#1c1d1f", 2.5), ("red", "#9e1f1d", 2), ("blue", "#24427a", 1.5),
              ("beige", "#cbbd9e", 1)]
TRUCK_PAINTS = [("orange", "#d2671f", 3), ("blue", "#2c5592", 2), ("yellow", "#d9ab1f", 2),
                ("white", "#e3e3de", 1.5)]
CAR_ROOT, CAR_BODY, CAR_SLOT = "Low Poly Car", "Cube.001", 0
TRUCK_ROOT, TRUCK_BODY, TRUCK_SLOT = "Low poly box truck", "Low poly box truck", 0

# Lanes as (offset from the centre line to the left, kind). Two-way roads get them in both
# directions; one-way ways (split out by v3_roads, splines pointing the way traffic goes) only forward.
# primary: median 0.5, lanes 0.5-3.5 and 3.5-6.5; secondary: median 0.35, lanes to 2.95 and 5.5
P = "majestic_big.osm_roads_"
V3_LANES = {
    P + "primary":   [(2.0, "main"), (5.0, "edge")],
    P + "secondary": [(1.75, "main"), (4.2, "edge")],
    P + "tertiary":  [(1.7, "main")],
    P + "primary_oneway":   [(3.33, "edge"), (0.0, "main"), (-3.33, "main")],
    P + "secondary_oneway": [(1.9, "edge"), (-1.9, "main")],
    P + "tertiary_oneway":  [(1.75, "edge"), (-1.75, "main")],
}
ONEWAY = {P + "primary_oneway", P + "secondary_oneway", P + "tertiary_oneway"}
V3_DENSITY = {P + "primary": 1.0, P + "secondary": 0.85, P + "tertiary": 0.5,
              P + "primary_oneway": 1.0, P + "secondary_oneway": 0.85, P + "tertiary_oneway": 0.5}


def build_traffic_v3(seed=4):
    """v2's build_traffic, with one-way roads: their lanes all run forward."""
    rnd = random.Random(seed)
    kit = _make_kit()
    pieces = [p for p in _road_pieces() if bpy.data.objects.get(p[0])]
    cu = bpy.data.curves.get("ACV_traffic_roads") or bpy.data.curves.new("ACV_traffic_roads", "CURVE")
    cu.splines.clear()
    cu.dimensions = "3D"
    for _, pts, _ in pieces:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p.x, p.y, p.z, 1)
    roads = bpy.data.objects.get("ACV_traffic_roads") or bpy.data.objects.new("ACV_traffic_roads", cu)
    if roads.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(roads)
    roads.hide_render = True
    roads.hide_set(True)
    rows = []
    for ci, (name, pts, length) in enumerate(pieces):
        dirs = (1,) if name in ONEWAY else (1, -1)
        for direction in dirs:
            for off, kind in LANES[name]:
                if rnd.random() > DENSITY[name]:
                    continue
                speed = rnd.uniform(2.5, 6.0) if kind == "main" else rnd.uniform(3.5, 7.0)
                travel = speed * SHOT_S
                lo, hi = (MARGIN, length - MARGIN - travel) if direction > 0 else (MARGIN + travel, length - MARGIN)
                if hi - lo < 15:
                    continue
                pos = lo + rnd.uniform(0, 8)
                while True:
                    vt = _pick(MIX_MAIN if kind == "main" else MIX_EDGE, rnd)
                    L = LENGTH[vt]
                    centre = pos + L / 2
                    if centre + L / 2 > hi:
                        break
                    rows.append((ci, centre, speed * direction, off * direction, direction, KIT.index(vt)))
                    pos = centre + L / 2 + rnd.uniform(2.5, 9.0) + (rnd.random() < 0.15) * rnd.uniform(10, 40)
    me = bpy.data.meshes.get("ACV_traffic") or bpy.data.meshes.new("ACV_traffic")
    me.clear_geometry()
    me.vertices.add(len(rows))
    me.vertices.foreach_set("co", [0.0] * (3 * len(rows)))
    for nm, typ in (("curve_index", "INT"), ("base_len", "FLOAT"), ("speed", "FLOAT"), ("lane", "FLOAT"),
                    ("dir", "FLOAT"), ("vtype", "INT")):
        if nm in me.attributes:
            me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm, typ, "POINT")
    for j, nm in enumerate(("curve_index", "base_len", "speed", "lane", "dir", "vtype")):
        me.attributes[nm].data.foreach_set("value", [r[j] for r in rows])
    ob = bpy.data.objects.get("ACV_traffic") or bpy.data.objects.new("ACV_traffic", me)
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    _traffic_nodes(ob, roads, kit)
    counts = {}
    for r in rows:
        counts[KIT[r[5]]] = counts.get(KIT[r[5]], 0) + 1
    return {"road_pieces": len(pieces), "oneway_pieces": sum(1 for p in pieces if p[0] in ONEWAY),
            "vehicles": len(rows), "by_type": counts}


def _paint(name, hexcol, metallic):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = lin(hexcol)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def _variants(root_name, body_name, slot, paints, prefix):
    """Copies of a model hierarchy (sharing the meshes) with the body paint set per object."""
    root = bpy.data.objects[root_name]
    made = []
    for tag, hexcol, _ in paints:
        # same prefix as v2's ACV_v_<kind> collections: GN orders the kit children by name
        cname = f"ACV_v_{prefix}_{tag}"
        coll = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        mat = _paint(f"ACV_v3_paint_{prefix}_{tag}", hexcol, 0.35 if tag in ("silver", "grey") else 0.1)
        mapping = {}
        for src in [root] + list(root.children_recursive):
            o = src.copy()
            o.name = f"{src.name}__{tag}"
            coll.objects.link(o)
            mapping[src] = o
            if src.name == body_name:
                o.material_slots[slot].link = "OBJECT"
                o.material_slots[slot].material = mat
        for src, o in mapping.items():
            if src.parent in mapping:
                o.parent = mapping[src.parent]
                o.matrix_parent_inverse = src.matrix_parent_inverse.copy()
        made.append((tag, coll, mapping[root]))
    return made


def build_vehicles(seed=4):
    g_ = globals()
    cars = _variants(CAR_ROOT, CAR_BODY, CAR_SLOT, CAR_PAINTS, "car")
    trucks = _variants(TRUCK_ROOT, TRUCK_BODY, TRUCK_SLOT, TRUCK_PAINTS, "truck")

    # new kit: v2 buses/autos/scooters + paint variants of the car and truck
    kit_names = [k for k in g_["KIT"] if k not in ("car", "truck")]
    kit_names += [f"car_{t}" for t, _, _ in CAR_PAINTS] + [f"truck_{t}" for t, _, _ in TRUCK_PAINTS]
    kit_names = sorted(kit_names)            # GN Collection Info orders children by name
    roots = {f"car_{t}": (c, r) for t, c, r in cars}
    roots.update({f"truck_{t}": (c, r) for t, c, r in trucks})

    length = dict(g_["LENGTH"])
    for k in kit_names:
        if k.startswith("car_"):
            length[k] = 3.8
        if k.startswith("truck_"):
            length[k] = 7.4

    def split(mix):
        out = []
        for k, w in mix:
            if k == "car":
                tot = sum(p[2] for p in CAR_PAINTS)
                out += [(f"car_{t}", w * pw / tot) for t, _, pw in CAR_PAINTS]
            elif k == "truck":
                tot = sum(p[2] for p in TRUCK_PAINTS)
                out += [(f"truck_{t}", w * pw / tot) for t, _, pw in TRUCK_PAINTS]
            else:
                out.append((k, w))
        return out

    def make_kit():
        kit = bpy.data.collections.get("ACV_traffic_kit") or bpy.data.collections.new("ACV_traffic_kit")
        if kit.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(kit)
        for c in list(kit.children):
            kit.children.unlink(c)
        for k in kit_names:
            if k in roots:
                c, root = roots[k]
                # Blendkit models point along Y; turn them to +X (car front is -Y, truck front is +Y)
                root.rotation_euler = (0, 0, math.radians(90 if k.startswith("car") else -90))
                bpy.context.view_layer.update()
                objs = [root] + list(root.children_recursive)
                dg = bpy.context.evaluated_depsgraph_get()
                zmin = min((o.evaluated_get(dg).matrix_world @ Vector(b)).z
                           for o in objs if o.type == "MESH" for b in o.evaluated_get(dg).bound_box)
                c.instance_offset = (root.location.x, root.location.y, zmin)
            else:
                c = bpy.data.collections["ACV_v_" + k]
            kit.children.link(c)
        return kit

    # the paint collections live only under ACV_traffic_kit, like v2's vehicle collections
    g_["KIT"] = kit_names
    g_["LENGTH"] = length
    g_["MIX_MAIN"] = split(g_["MIX_MAIN"])
    g_["MIX_EDGE"] = split(g_["MIX_EDGE"])
    g_["LANES"] = V3_LANES
    g_["DENSITY"] = V3_DENSITY
    g_["_make_kit"] = make_kit
    return build_traffic_v3(seed)
