"""Majestic v2: moving traffic on the real OSM roads (left-hand traffic).

Run inside Blender: exec(open(path).read()); build_traffic()
- Copies the main road splines near the bus station into ACV_traffic_roads.
- Places vehicles lane by lane; each lane has one speed, so nothing overlaps.
- Each vehicle stays on its own road piece for the whole shot (no wrap, no pop).
- Geometry nodes move them: position = road at (start + speed * seconds).
"""
import bpy, random, math
from mathutils import Vector

CENTRE = Vector((100, 184, 0))     # Kempegowda Bus Station (ACV_target)
RADIUS = 1200.0                    # metres of roads that get traffic
SHOT_S = 12.0                      # shot length in seconds
MARGIN = 4.0                       # keep vehicles this far from a road piece's ends

# road class -> lanes per direction as (offset from centre line, kind)
LANES = {
    "majestic_big.osm_roads_primary":   [(1.3, "main"), (3.3, "edge")],
    "majestic_big.osm_roads_secondary": [(1.1, "main"), (3.0, "edge")],
    "majestic_big.osm_roads_tertiary":  [(1.7, "main")],
}
DENSITY = {"majestic_big.osm_roads_primary": 1.0, "majestic_big.osm_roads_secondary": 0.85,
           "majestic_big.osm_roads_tertiary": 0.5}
# kit order = instance index
# BMTC liveries (research 2026-12-15, Wikipedia BMTC page + Deccan Herald):
# Sarige ordinary: dark blue/white (BS-IV), light blue/white or turquoise/white (BS-VI);
# Vajra AC: light blue; Astra electric: violet/white (Switch), turquoise (JBM).
BUSES = ["bus_sarige_dkblue", "bus_sarige_ltblue", "bus_sarige_turq", "bus_vajra",
         "bus_astra_violet", "bus_astra_turq"]
KIT = BUSES + ["auto", "scooter_cream", "scooter_dark", "scooter_blue", "car", "truck"]
# Geometry Nodes (Collection Info, separate children) orders the children by name,
# so the instance index must follow the same alphabetical order.
KIT = sorted(KIT)
LENGTH = {**{b: 12.0 for b in BUSES}, "auto": 2.65, "scooter_cream": 1.8, "scooter_dark": 1.8,
          "scooter_blue": 1.8, "car": 3.8, "truck": 7.4}
MIX_MAIN = [("bus_sarige_dkblue", 1.6), ("bus_sarige_ltblue", 1.4), ("bus_sarige_turq", 0.8),
            ("bus_vajra", 1.0), ("bus_astra_violet", 0.6), ("bus_astra_turq", 0.6),
            ("auto", 22), ("car", 24), ("truck", 3),
            ("scooter_cream", 14), ("scooter_dark", 14), ("scooter_blue", 14)]
MIX_EDGE = [("auto", 22), ("scooter_cream", 26), ("scooter_dark", 26), ("scooter_blue", 20), ("car", 6)]


def _pick(mix, rnd):
    t = sum(w for _, w in mix)
    x = rnd.uniform(0, t)
    for k, w in mix:
        x -= w
        if x <= 0:
            return k
    return mix[-1][0]


def _road_pieces():
    pieces = []
    for name in LANES:
        ob = bpy.data.objects[name]
        mw = ob.matrix_world
        for sp in ob.data.splines:
            pts = [mw @ (p.co.xyz) for p in (sp.bezier_points if sp.type == "BEZIER" else sp.points)]
            if len(pts) < 2:
                continue
            if min((Vector((p.x, p.y, 0)) - CENTRE).length for p in pts) > RADIUS:
                continue
            length = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
            if length < 40:
                continue
            pieces.append((name, pts, length))
    return pieces


def _make_kit():
    kit = bpy.data.collections.get("ACV_traffic_kit") or bpy.data.collections.new("ACV_traffic_kit")
    if kit.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(kit)
    for c in list(kit.children):
        kit.children.unlink(c)
    src = {k: ["ACV_" + k] for k in KIT if k not in ("car", "truck")}
    for k in KIT:
        c = bpy.data.collections.get("ACV_v_" + k) or bpy.data.collections.new("ACV_v_" + k)
        for o in list(c.objects):
            c.objects.unlink(o)
        if k in src:
            for n in src[k]:
                c.objects.link(bpy.data.objects[n])
            c.instance_offset = (0, 0, 0)
        else:
            root = bpy.data.objects["Low Poly Car" if k == "car" else "Low poly box truck"]
            # Blendkit models point along Y; turn them to +X (car front is -Y, truck front is +Y)
            root.rotation_euler = (0, 0, math.radians(90 if k == "car" else -90))
            bpy.context.view_layer.update()
            objs = [root] + list(root.children_recursive)
            for o in objs:
                c.objects.link(o)
            dg = bpy.context.evaluated_depsgraph_get()
            zmin = min((o.evaluated_get(dg).matrix_world @ Vector(b)).z
                       for o in objs if o.type == "MESH" for b in o.evaluated_get(dg).bound_box)
            c.instance_offset = (root.location.x, root.location.y, zmin)
        kit.children.link(c)
    return kit


def build_traffic(seed=4):
    rnd = random.Random(seed)
    kit = _make_kit()
    pieces = _road_pieces()

    # 1. road copy the vehicles follow
    cu = bpy.data.curves.get("ACV_traffic_roads") or bpy.data.curves.new("ACV_traffic_roads", "CURVE")
    cu.splines.clear()
    cu.dimensions = "3D"
    for _, pts, _ in pieces:
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            s.points[i].co = (p.x, p.y, p.z, 1)
    roads = bpy.data.objects.get("ACV_traffic_roads") or bpy.data.objects.new("ACV_traffic_roads", cu)
    if roads.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(roads)
    roads.hide_render = True
    roads.hide_set(True)

    # 2. vehicles, lane by lane
    rows = []  # (curve_index, base_len, speed, lane_offset, dir, vtype)
    for ci, (name, pts, length) in enumerate(pieces):
        for direction in (1, -1):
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
                    # a vehicle's centre is at 'centre'; its front faces the travel direction
                    rows.append((ci, centre, speed * direction, off * direction, direction, KIT.index(vt)))
                    pos = centre + L / 2 + rnd.uniform(2.5, 9.0) + (rnd.random() < 0.15) * rnd.uniform(10, 40)

    # 3. a point per vehicle with its numbers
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
    return {"road_pieces": len(pieces), "vehicles": len(rows), "by_type": counts}


def _traffic_nodes(ob, roads, kit):
    ng = bpy.data.node_groups.get("ACV_traffic_move") or bpy.data.node_groups.new("ACV_traffic_move", "GeometryNodeTree")
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")

    def attr(name, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ
        a.inputs["Name"].default_value = name
        return [s for s in a.outputs if s.enabled and s.name == "Attribute"][0]

    def math_(op, a, b):
        m = N.new("ShaderNodeMath"); m.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                Lk.new(v, m.inputs[i])
        return m.outputs[0]

    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = roads
    oi.transform_space = "RELATIVE"
    t = N.new("GeometryNodeInputSceneTime")
    sec = [s for s in t.outputs if s.name == "Seconds"][0]
    length = math_("MULTIPLY_ADD", attr("speed", "FLOAT"), sec)
    # MULTIPLY_ADD needs a third input: base_len
    madd = length.node
    Lk.new(attr("base_len", "FLOAT"), madd.inputs[2])

    sc = N.new("GeometryNodeSampleCurve"); sc.mode = "LENGTH"; sc.use_all_curves = False
    Lk.new(oi.outputs["Geometry"], sc.inputs["Curves"])
    Lk.new(length, sc.inputs["Length"])
    Lk.new(attr("curve_index", "INT"), sc.inputs["Curve Index"])

    # left of the road direction = Z x tangent; lane carries the side sign
    cross = N.new("ShaderNodeVectorMath"); cross.operation = "CROSS_PRODUCT"
    cross.inputs[0].default_value = (0, 0, 1)
    Lk.new(sc.outputs["Tangent"], cross.inputs[1])
    norm = N.new("ShaderNodeVectorMath"); norm.operation = "NORMALIZE"
    Lk.new(cross.outputs[0], norm.inputs[0])
    side = N.new("ShaderNodeVectorMath"); side.operation = "SCALE"
    Lk.new(norm.outputs[0], side.inputs[0])
    Lk.new(attr("lane", "FLOAT"), side.inputs["Scale"])
    pos = N.new("ShaderNodeVectorMath"); pos.operation = "ADD"
    Lk.new(sc.outputs["Position"], pos.inputs[0]); Lk.new(side.outputs[0], pos.inputs[1])

    sp = N.new("GeometryNodeSetPosition")
    Lk.new(gi.outputs[0], sp.inputs["Geometry"]); Lk.new(pos.outputs[0], sp.inputs["Position"])

    # heading: X axis along tangent * dir, kept flat
    flat = N.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"
    flat.inputs[1].default_value = (1, 1, 0)
    Lk.new(sc.outputs["Tangent"], flat.inputs[0])
    head = N.new("ShaderNodeVectorMath"); head.operation = "SCALE"
    Lk.new(flat.outputs[0], head.inputs[0]); Lk.new(attr("dir", "FLOAT"), head.inputs["Scale"])
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = "X"
    Lk.new(head.outputs[0], al.inputs["Vector"])

    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = kit
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = N.new("GeometryNodeInstanceOnPoints")
    Lk.new(sp.outputs[0], iop.inputs["Points"]); Lk.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    Lk.new(attr("vtype", "INT"), iop.inputs["Instance Index"])
    Lk.new(al.outputs[0], iop.inputs["Rotation"])
    Lk.new(iop.outputs[0], go.inputs[0])

    mod = ob.modifiers.get("traffic") or ob.modifiers.new("traffic", "NODES")
    mod.node_group = ng
