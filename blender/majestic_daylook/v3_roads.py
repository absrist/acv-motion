"""Majestic v3: real Bengaluru roads.

Most main roads round Majestic are one-way in OpenStreetMap (217 of 228 primary ways,
123 of 155 secondary): dual carriageways drawn as two one-way ways side by side, and
one-way streets. v3 reads the 'oneway' tag from the OSM file and:
- moves one-way ways to their own road objects (<class>_oneway), pointing the way traffic
  goes, with their own width (3 lanes primary, 2 lanes secondary/links/tertiary)
- puts a raised median (black-and-yellow kerb, soil and grass on top) in the gap between the
  two halves of a dual carriageway, broken where a side road crosses, with double-arm street
  lights on it; two-way main roads get a median down the middle instead
- paints lane dashes and edge lines; footpaths with kerbs on the outer sides, broken at side roads
- concrete electric poles with a cross-arm, a small street light and sagging wires (three on
  the cross-arm plus a black cable bundle) along the side streets
- colours the carriageways as asphalt (main roads darker, side roads lighter and dustier)

Run inside Blender (needs v3_common in the same namespace): build_roads()
"""
import bpy, math
import xml.etree.ElementTree as ET
from mathutils import Vector, kdtree

FURN_R = 1400.0    # metres round the bus station that get road furniture
PFX = "majestic_big.osm_roads_"
OSM = "~/Documents/ACV-CLAUDE-Tools/blender-addons/blosm-data/osm/majestic_big.osm"
STAND, STAND_R = Vector((96, 122, 0)), 175.0    # bus stand yard (v2_busstand CENTRE): no poles inside

# half width of the carriageway (m); 'median' only for two-way roads (half width of the centre median)
WIDTH = {
    "primary": 6.5, "secondary": 5.5, "tertiary": 3.5,
    "primary_oneway": 5.0, "secondary_oneway": 3.8, "tertiary_oneway": 3.5,
}
CENTRE_MEDIAN = {"primary": 0.5, "secondary": 0.35}
# lane divider offsets (dashed lines), footpath width
DASHES = {
    "primary": (-3.5, 3.5), "secondary": (-2.95, 2.95), "tertiary": (0.0,),
    "primary_oneway": (-1.67, 1.67), "secondary_oneway": (0.0,), "tertiary_oneway": (),
}
FOOT = {"primary": 2.2, "secondary": 2.0, "tertiary": 1.6,
        "primary_oneway": 2.2, "secondary_oneway": 2.0, "tertiary_oneway": 1.6}
EDGE_LINES = ("primary", "secondary", "primary_oneway", "secondary_oneway")
DUAL = ("primary_oneway", "secondary_oneway")          # halves of dual carriageways
# electric poles: road object -> distance of the pole line from the centre line
POLES = {"tertiary": 4.7, "tertiary_oneway": 4.7, "residential": 4.2, "unclassified": 4.2, "service": 2.6}
POLE_GAP = 36.0
ROAD_COLOURS = {"ACV_road_main": "#6e6a64", "ACV_road_minor": "#857f77"}
ALL_ROADS = ("primary", "secondary", "tertiary", "primary_oneway", "secondary_oneway",
             "tertiary_oneway", "residential", "unclassified", "service")


def recolour_roads():
    for mname, hexcol in ROAD_COLOURS.items():
        m = bpy.data.materials[mname]
        # asphalt seen from the air is smooth: soften v2's gravel-like texture layer
        for n in m.node_tree.nodes:
            if n.label == "ACVTEX" and n.bl_idname == "ShaderNodeMix":
                n.inputs["Factor"].default_value = 0.45
            if n.label == "ACVTEX" and n.bl_idname == "ShaderNodeMath" and n.operation == "POWER":
                n.inputs[1].default_value = 1.1
        ramp = next(n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeValToRGB")
        c = lin(hexcol)
        ramp.color_ramp.elements[0].color = tuple(v * 0.9 for v in c[:3]) + (1,)
        ramp.color_ramp.elements[1].color = tuple(min(1, v * 1.04) for v in c[:3]) + (1,)


def _profile(name, half):
    """Flat road profile (a 2-point line) in the protected ACV_road_profiles collection."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        src = bpy.data.objects["profile_roads_secondary"]
        ob = src.copy()
        ob.data = src.data.copy()
        ob.name = name
        bpy.data.collections["ACV_road_profiles"].objects.link(ob)
    sp = ob.data.splines[0]
    pts = sp.points if sp.type != "BEZIER" else sp.bezier_points
    pts[0].co.x, pts[-1].co.x = -half, half
    return ob


def _osm_ways(lat0, lon0):
    """Projected OSM ways with highway class and oneway flag (same projection as Blosm: checked,
    endpoints match the imported splines to a few cm)."""
    import os
    R = 6378137.0
    root = ET.parse(os.path.expanduser(OSM)).getroot()
    nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in root.iter("node")}
    ways = []
    for w in root.iter("way"):
        tags = {x.get("k"): x.get("v") for x in w.iter("tag")}
        h = tags.get("highway")
        if h not in ("primary", "secondary", "tertiary", "primary_link", "secondary_link", "tertiary_link"):
            continue
        pts = []
        for nd in w.iter("nd"):
            ll = nodes.get(nd.get("ref"))
            if ll:
                pts.append(Vector((R * math.radians(ll[1] - lon0) * math.cos(math.radians(lat0)),
                                   R * math.radians(ll[0] - lat0), 0)))
        if len(pts) >= 2:
            ways.append((h, tags.get("oneway", "no"), pts))
    return ways


def split_oneway():
    """Move one-way ways to <class>_oneway objects, each spline pointing the way traffic goes."""
    sc = bpy.context.scene
    ways = _osm_ways(sc["lat"], sc["lon"])
    kd = kdtree.KDTree(len(ways) * 2)
    for i, (_, _, p) in enumerate(ways):
        kd.insert(p[0], i * 2)
        kd.insert(p[-1], i * 2 + 1)
    kd.balance()
    report = {}
    for cls in ("primary", "secondary", "tertiary"):
        src = bpy.data.objects[PFX + cls]
        mw = src.matrix_world
        moved = {"primary": [], "secondary": [], "tertiary": []}
        keep_out = []
        for s in src.data.splines:
            pts = [mw @ p.co.xyz for p in (s.bezier_points if s.type == "BEZIER" else s.points)]
            a, b = Vector((pts[0].x, pts[0].y, 0)), Vector((pts[-1].x, pts[-1].y, 0))
            best = None
            for _, idx, _ in kd.find_n(a, 4):
                w = ways[idx // 2][2]
                for fwd, (s0, s1) in ((True, (w[0], w[-1])), (False, (w[-1], w[0]))):
                    e = (s0 - a).length + (s1 - b).length
                    if best is None or e < best[0]:
                        best = (e, idx // 2, fwd)
            if best is None or best[0] > 4.0:
                continue
            h, ow, _ = ways[best[1]]
            if ow not in ("yes", "-1", "true", "1"):
                continue
            forward = best[2] if ow != "-1" else not best[2]
            target = "secondary" if h.endswith("_link") else cls     # slip roads: two lanes
            moved[target].append(pts if forward else pts[::-1])
            keep_out.append(s)
        for s in keep_out:
            src.data.splines.remove(s)
        for target, runs in moved.items():
            if not runs:
                continue
            name = PFX + target + "_oneway"
            tmpl = bpy.data.objects[PFX + target]
            ob = bpy.data.objects.get(name)
            if ob is None:
                cu = tmpl.data.copy()
                cu.splines.clear()
                ob = bpy.data.objects.new(name, cu)
                for c in tmpl.users_collection:
                    c.objects.link(ob)
                ob.location = tmpl.location
            cu = ob.data
            cu.bevel_object = _profile("profile_roads_" + target + "_oneway", WIDTH[target + "_oneway"])
            inv = ob.matrix_world.inverted()
            for run in runs:
                ns = cu.splines.new("POLY")
                ns.points.add(len(run) - 1)
                for i, p in enumerate(run):
                    q = inv @ p
                    ns.points[i].co = (q.x, q.y, q.z, 1)
            report[name] = report.get(name, 0) + len(runs)
    for cls in ("primary", "secondary"):
        _profile("profile_roads_" + cls, WIDTH[cls])
    return report


def line_copies():
    """Bevel-less copies of the road centre lines near the bus station (furniture follows these)."""
    coll = bpy.data.collections.get("ACV_v3_lines") or bpy.data.collections.new("ACV_v3_lines")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    made = {}
    for cls in ALL_ROADS:
        src = bpy.data.objects.get(PFX + cls)
        if src is None:
            continue
        mw = src.matrix_world
        name = "ACV_v3_line_" + cls
        cu = bpy.data.curves.get(name) or bpy.data.curves.new(name, "CURVE")
        cu.splines.clear()
        cu.dimensions = "3D"
        n = 0
        for s in src.data.splines:
            pts = [mw @ p.co.xyz for p in (s.bezier_points if s.type == "BEZIER" else s.points)]
            if len(pts) < 2 or min((Vector((p.x, p.y, 0)) - CENTRE).length for p in pts) > FURN_R:
                continue
            runs = [pts]
            if cls in POLES:
                # no poles or wires inside the bus stand yard: keep only the parts outside it
                runs, cur = [], []
                for p in pts:
                    if (Vector((p.x, p.y, 0)) - STAND).length < STAND_R:
                        if len(cur) > 1:
                            runs.append(cur)
                        cur = []
                    else:
                        cur.append(p)
                if len(cur) > 1:
                    runs.append(cur)
            for run in runs:
                ns = cu.splines.new("POLY")
                ns.points.add(len(run) - 1)
                for i, p in enumerate(run):
                    ns.points[i].co = (p.x, p.y, p.z, 1)
                n += 1
        ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, cu)
        ob.data = cu
        if ob.name not in coll.objects:
            coll.objects.link(ob)
        ob.hide_render = True
        made[cls] = n
    return made


def _samples(names, step):
    """Points every 'step' m along the line copies: (pos, tangent, half width, spline uid, class)."""
    out = []
    uid = 0
    for cls in names:
        ob = bpy.data.objects.get("ACV_v3_line_" + cls)
        if ob is None:
            continue
        for s in ob.data.splines:
            pts = [Vector((p.co.x, p.co.y, 0)) for p in s.points]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                L = (b - a).length
                if L < 1e-3:
                    continue
                t = (b - a) / L
                k = 0.0
                while k < L:
                    out.append((a + t * k, t, WIDTH.get(cls, 3.5), uid, cls))
                    k += step
            uid += 1
    return out


def median_points():
    """Medians between the two halves of dual carriageways, as a point cloud for the GN:
    each point is the middle of a 4 m piece of median with its width; 'light' marks lamp posts."""
    S = _samples(DUAL, 4.0)
    kd = kdtree.KDTree(len(S))
    for i, s in enumerate(S):
        kd.insert(s[0], i)
    kd.balance()
    # every road (any class) as 2 m samples, to find side roads crossing a median
    X = _samples(ALL_ROADS, 2.0)
    kx = kdtree.KDTree(len(X))
    for i, s in enumerate(X):
        kx.insert(s[0], i)
    kx.balance()
    pos, tan, wid, light = [], [], [], []
    count = {}
    for i, (p, t, h, uid, cls) in enumerate(S):
        side = Vector((-t.y, t.x, 0))
        best = None
        for q, j, d in kd.find_range(p, 45.0):
            p2, t2, h2, uid2, _ = S[j]
            if uid2 == uid or t.dot(t2) > -0.8:
                continue                                # the other half runs the opposite way
            off = q - p
            lat = -off.dot(side)                        # partner is on the right (India drives on the left)
            if lat <= 0 or abs(off.dot(t)) > 6.0:
                continue
            if best is None or lat < best[0]:
                best = (lat, h2, uid2)
        if best is None:
            continue
        lat, h2, uid2 = best
        gap = lat - h - h2
        if gap < -1.0 or gap > 30.0:
            continue                                    # wide medians (up to 30 m) are planted strips
        mid = p - side * (h + gap / 2)
        # a side road crossing here? (a road at an angle whose surface covers the midline)
        cut = False
        for q, j, d in kx.find_range(mid, 14.0):
            _, tx, hx, uidx, _ = X[j]
            if abs(tx.dot(t)) > 0.8:
                continue                                # own road, the other half, parallel roads
            if d < hx + 1.5:
                cut = True
                break
        if cut:
            continue
        wh = max(gap / 2, 0.4)
        centre = p - side * (h + gap / 2 - wh / 2)
        pos.append(centre)
        tan.append(t)
        wid.append(wh)
        count[uid] = count.get(uid, -1) + 1
        light.append(False)
        if count[uid] % 8 == (0 if uid < uid2 else 4):
            # single-arm lamp post on the median edge, its arm over this carriageway (staggered
            # with the other half's posts)
            pos.append(p - side * (h + min(max(gap, 0.0) / 2, 0.6)))
            tan.append(t)
            wid.append(-1.0)        # marker: a lamp post, not a median piece
            light.append(True)
    me = bpy.data.meshes.get("ACV_v3_median_pts") or bpy.data.meshes.new("ACV_v3_median_pts")
    me.clear_geometry()
    me.vertices.add(len(pos))
    me.vertices.foreach_set("co", [c for p in pos for c in (p.x, p.y, 0.06)])
    for nm, typ in (("tan", "FLOAT_VECTOR"), ("width", "FLOAT")):
        if nm in me.attributes:
            me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm, typ, "POINT")
    me.attributes["tan"].data.foreach_set("vector", [c for t in tan for c in (t.x, t.y, 0)])
    me.attributes["width"].data.foreach_set("value", wid)
    ob = bpy.data.objects.get("ACV_v3_median_pts") or bpy.data.objects.new("ACV_v3_median_pts", me)
    if ob.name not in bpy.data.collections["ACV_v3_lines"].objects:
        bpy.data.collections["ACV_v3_lines"].objects.link(ob)
    ob.hide_render = True
    return {"median_pieces": sum(1 for w in wid if w > 0), "lights": sum(1 for w in wid if w < 0)}


def _mats():
    M = {}
    M["paint"] = simple_mat("ACV_v3_paint", "#e8e5dc", 0.55, noise=0.18, noise_scale=0.8)
    M["steel"] = simple_mat("ACV_v3_steel", "#8d9193", 0.45, metal=0.5, noise=0.1)
    M["pole"] = simple_mat("ACV_v3_pole_concrete", "#aaa69d", 0.85, noise=0.15, noise_scale=2.0)
    M["wire"] = simple_mat("ACV_v3_wire", "#1b1b1c", 0.55, noise=0)
    M["lamp"] = simple_mat("ACV_v3_lamp", "#e2e2dc", 0.3, noise=0)
    M["tank"] = simple_mat("ACV_v3_tank", "#1e1f21", 0.45, noise=0.06)

    # median: black-and-yellow kerb on the sides, soil and grass on top
    m = bpy.data.materials.get("ACV_v3_median") or bpy.data.materials.new("ACV_v3_median")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    out = g.node("ShaderNodeOutputMaterial")
    b = g.node("ShaderNodeBsdfPrincipled")
    g.L.new(b.outputs[0], out.inputs[0])
    b.inputs["Roughness"].default_value = 0.8
    tc = g.node("ShaderNodeTexCoord")
    x, _, _ = g.sep(tc.outputs["Object"])
    stripe = g.math("LESS_THAN", g.math("FRACT", g.math("DIVIDE", x, 0.6)), 0.5)
    side = g.mix_c(stripe, lin("#1f1f1f"), lin("#d4a72a"))
    geo = g.node("ShaderNodeNewGeometry")
    _, _, nz = g.sep(geo.outputs["Normal"])
    top = g.math("GREATER_THAN", nz, 0.5)
    noise = g.node("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.9
    noise.inputs["Detail"].default_value = 8
    g.L.new(geo.outputs["Position"], noise.inputs["Vector"])
    grass = g.mix_c(noise.outputs["Fac"], lin("#6a5a44"), lin("#6f8a48"))
    g.L.new(g.mix_c(top, side, grass), b.inputs["Base Color"])
    M["median"] = m

    # footpath: grey pavers on top, plain grey kerb on the sides
    m = bpy.data.materials.get("ACV_v3_footpath") or bpy.data.materials.new("ACV_v3_footpath")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    out = g.node("ShaderNodeOutputMaterial")
    b = g.node("ShaderNodeBsdfPrincipled")
    g.L.new(b.outputs[0], out.inputs[0])
    b.inputs["Roughness"].default_value = 0.85
    geo = g.node("ShaderNodeNewGeometry")
    br = g.node("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = lin("#b5afa5")
    br.inputs["Color2"].default_value = lin("#a49e94")
    br.inputs["Mortar"].default_value = lin("#8c867c")
    br.inputs["Scale"].default_value = 2.5
    br.inputs["Mortar Size"].default_value = 0.01
    g.L.new(geo.outputs["Position"], br.inputs["Vector"])
    noise = g.node("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    g.L.new(geo.outputs["Position"], noise.inputs["Vector"])
    dirt = g.maprange(noise.outputs["Fac"], 0.35, 0.7, 0.82, 1.0)
    topc = g.mix_c(1.0, br.outputs["Color"], dirt, "MULTIPLY")
    _, _, nz = g.sep(geo.outputs["Normal"])
    top = g.math("GREATER_THAN", nz, 0.5)
    g.L.new(g.mix_c(top, lin("#9d988f"), topc), b.inputs["Base Color"])
    M["footpath"] = m
    return M


def trim_busstand():
    """v2's straight south platform ran from x -40 to 240 m and crossed Dhanvanthari Road:
    keep only the part along the station itself (its half circle spans x -13..205)."""
    import bmesh
    me = bpy.data.objects["ACV_busstand"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    cut = [f for f in bm.faces
           if abs(f.calc_center_median().y - 125.5) < 4.5
           and not (-15.0 < f.calc_center_median().x < 207.0)]
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    bm.to_mesh(me)
    bm.free()
    return len(cut)


def build_roads():
    recolour_roads()
    rep0 = trim_busstand()
    rep = {"busstand_faces_trimmed": rep0, "oneway": split_oneway()}
    rep["lines"] = line_copies()
    rep.update(median_points())
    M = _mats()
    g = GN("ACV_v3_street")
    Z = (0, 0, 1)
    roads = g.join([g.obj(PFX + c) for c in ALL_ROADS if bpy.data.objects.get(PFX + c)])
    # paved ground where a footpath must stop too: the bus stand and paved areas
    paved = g.join([roads, g.obj("ACV_busstand"), g.obj("majestic_big.osm_areas_service"),
                    g.obj("majestic_big.osm_areas_pedestrian")])
    meds = g.obj("ACV_v3_median_pts")
    parts = []

    def prep(cls, spacing, half, reach=0.8):
        """Points along the line with 'side' (unit vector to the left), 'tan', junction flags
        'jl'/'jr' (another road meets this one on that side) and 'mr' (a median on the right)."""
        pts, tan = g.curve_to_points(g.obj("ACV_v3_line_" + cls), spacing)
        side = g.vmath("NORMALIZE", g.vmath("CROSS_PRODUCT", Z, tan))
        pts = g.store(pts, "side", side, "FLOAT_VECTOR")
        pts = g.store(pts, "tan", tan, "FLOAT_VECTOR")
        pos = g.position()
        for nm, sgn in (("jl", 1), ("jr", -1)):
            probe = g.vmath("ADD", pos, g.vmath("SCALE", side, scale=sgn * (half + reach)))
            pts = g.store(pts, nm, g.cmp("LESS_THAN", g.proximity(paved, probe), 0.3), "BOOLEAN")
        probe = g.vmath("ADD", pos, g.vmath("SCALE", side, scale=-(half + 1.0)))
        pts = g.store(pts, "mr", g.cmp("LESS_THAN", g.proximity(meds, probe, "POINTS"), 4.0), "BOOLEAN")
        return pts

    def place(pts, lat, mesh, sel=None, z=0.0):
        side = g.named("side", "FLOAT_VECTOR")
        moved = g.setpos(pts, offset=g.vmath("ADD", g.vmath("SCALE", side, scale=lat), (0, 0, z)))
        rot = g.align_x(g.named("tan", "FLOAT_VECTOR"))
        return g.instance(moved, mesh, rot=rot, sel=sel)

    def every(n, k=0):
        return g.cmp("EQUAL", g.math("FLOORED_MODULO", g.index(), n), k)

    def notj(*names):
        return g.bool_("NOT", g.any_([g.named(nm, "BOOLEAN") for nm in names]))

    light = g.join([
        g.cube((0.22, 0.22, 9.5), (0, 0, 4.75), M["steel"]),
        g.cube((0.07, 5.2, 0.07), (0, 0, 9.35), M["steel"]),
        g.cube((0.7, 0.3, 0.12), (0, 2.6, 9.25), M["lamp"]),
        g.cube((0.7, 0.3, 0.12), (0, -2.6, 9.25), M["lamp"]),
    ])
    med_box = g.cube((4.05, 1.0, 0.22), (0, 0, 0.11), M["median"])
    dash = g.cube((3.0, 0.14, 0.02), (0, 0, 0.012), M["paint"])
    edge = g.cube((4.0, 0.12, 0.02), (0, 0, 0.012), M["paint"])

    for cls in ("primary", "secondary", "tertiary", "primary_oneway", "secondary_oneway", "tertiary_oneway"):
        if not bpy.data.objects.get("ACV_v3_line_" + cls):
            continue
        H, F = WIDTH[cls], FOOT[cls]
        pts = prep(cls, 4.0, H, F + 0.3)       # a footpath must fit before the next paved surface
        if cls in CENTRE_MEDIAN:
            Mh = CENTRE_MEDIAN[cls]
            both = notj("jl", "jr")
            parts.append(place(pts, 0.0, g.cube((4.05, 2 * Mh, 0.22), (0, 0, 0.11), M["median"]), both))
            parts.append(place(pts, 0.0, light, g.bool_("AND", both, every(8))))
        for d in DASHES[cls]:
            parts.append(place(pts, d, dash, every(2)))
        foot = g.cube((4.05, F, 0.15), (0, 0, 0.075), M["footpath"])
        for sgn, j in ((1, "jl"), (-1, "jr")):
            sel = notj(j) if sgn > 0 else notj(j, "mr")     # no footpath on the median side
            if cls in EDGE_LINES:
                parts.append(place(pts, sgn * (H - 0.3), edge, notj(j)))
            parts.append(place(pts, sgn * (H + F / 2), foot, sel))

    # medians between dual carriageways (point cloud from median_points)
    mp = g.obj("ACV_v3_median_pts")
    w = g.named("width")
    rot = g.align_x(g.named("tan", "FLOAT_VECTOR"))
    parts.append(g.instance(mp, med_box, rot=rot, sel=g.cmp("GREATER_THAN", w, 0.0),
                            scale=g.xyz(1.0, g.math("MULTIPLY", w, 1.0), 1.0)))
    light1 = g.join([
        g.cube((0.2, 0.2, 9.5), (0, 0, 4.75), M["steel"]),
        g.cube((0.07, 2.7, 0.07), (0, 1.35, 9.35), M["steel"]),
        g.cube((0.7, 0.3, 0.12), (0, 2.7, 9.25), M["lamp"]),
    ])
    parts.append(g.instance(mp, light1, rot=rot, sel=g.cmp("LESS_THAN", w, 0.0)))

    # electric poles and wires on the side streets.
    # pole: local X along the road, +Y away from the road (the road is at -Y)
    pole = g.join([
        g.cube((0.24, 0.24, 9.0), (0, 0, 4.5), M["pole"]),
        g.cube((0.1, 1.9, 0.1), (0, 0, 8.6), M["steel"]),
        g.cube((0.06, 1.5, 0.06), (0, -0.75, 7.2), M["steel"]),
        g.cube((0.55, 0.28, 0.12), (0, -1.5, 7.14), M["lamp"]),
    ])
    WIRES = [(-0.8, 8.68, 0.022), (0.0, 8.68, 0.022), (0.8, 8.68, 0.022), (0.2, 6.6, 0.05)]
    CUTS = 7
    circle = g.node("GeometryNodeCurvePrimitiveCircle", mode="RADIUS")
    circle.inputs["Resolution"].default_value = 5
    circle.inputs["Radius"].default_value = 1.0
    for cls, lat in POLES.items():
        if not bpy.data.objects.get("ACV_v3_line_" + cls):
            continue
        line = g.obj("ACV_v3_line_" + cls)
        slen = g.node("GeometryNodeSplineLength")
        line = g.delete(line, g.cmp("LESS_THAN", slen.outputs["Length"], 30.0), domain="CURVE")
        rs = g.node("GeometryNodeResampleCurve")
        try:
            rs.inputs["Mode"].default_value = "Length"
        except TypeError:
            rs.inputs["Mode"].default_value = "LENGTH"
        g.put(rs.inputs["Curve"], line)
        rs.inputs["Length"].default_value = POLE_GAP
        curve = rs.outputs[0]
        ct = g.node("GeometryNodeInputTangent").outputs[0]
        curve = g.store(curve, "side", g.vmath("NORMALIZE", g.vmath("CROSS_PRODUCT", Z, ct)), "FLOAT_VECTOR")
        pts, tan = g.curve_to_points(curve, mode="EVALUATED")
        pts = g.store(pts, "tan", tan, "FLOAT_VECTOR")
        parts.append(place(pts, lat, pole))
        sub = g.node("GeometryNodeSubdivideCurve")
        g.put(sub.inputs["Curve"], curve)
        sub.inputs["Cuts"].default_value = CUTS
        sp = g.node("GeometryNodeSplineParameter")
        t = g.math("DIVIDE", g.math("FLOORED_MODULO", sp.outputs["Index"], CUTS + 1), CUTS + 1)
        sag = g.math("MULTIPLY", g.math("MULTIPLY", t, g.math("SUBTRACT", 1.0, t)), -4 * 0.55)
        for y, z, r in WIRES:
            side = g.named("side", "FLOAT_VECTOR")
            off = g.vmath("ADD", g.vmath("SCALE", side, scale=lat + y), g.xyz(0, 0, g.math("ADD", sag, z)))
            wcurve = g.setpos(sub.outputs[0], offset=off)
            c2m = g.node("GeometryNodeCurveToMesh")
            g.put(c2m.inputs["Curve"], wcurve)
            g.put(c2m.inputs["Profile Curve"], circle.outputs["Curve"])
            g.put(sock(c2m.inputs, "Scale"), r)
            parts.append(g.setmat(c2m.outputs[0], M["wire"]))

    g.finish(g.join(parts))
    ob = bpy.data.objects.get("ACV_v3_street")
    if ob is None:
        ob = bpy.data.objects.new("ACV_v3_street", bpy.data.meshes.new("ACV_v3_street"))
        bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.get("street") or ob.modifiers.new("street", "NODES")
    mod.node_group = g.ng
    return rep
