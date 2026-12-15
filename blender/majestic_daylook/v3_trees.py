"""Majestic v3: many more trees.

v2 placed one tree every 13 m on one side of a road, 11 m out, and dropped any tree within
8 m of a building, so most were lost. v3:
- rows on both sides of every road, set just beyond the carriageway and footpath
- groves in open ground (clustered with a noise, as real compounds and plots are)
- a tree is dropped only if it stands on a road, inside or right against a building,
  on the railway, or in the bus stand yard
Uses the same tree kit (broadleaf, maple, coconut palm) as v2.

Run inside Blender (needs v3_common): build_trees()
"""
import bpy

PFX = "majestic_big.osm_roads_"
# treeline curve, spacing (m), distance from the centre line (m), chance a spot stays empty
ROWS = [
    ("ACV_treeline_roads_primary", 8.0, 10.6, 0.15),
    ("ACV_treeline_roads_secondary", 8.0, 9.4, 0.15),
    ("ACV_treeline_roads_tertiary", 8.5, 6.4, 0.2),
    ("ACV_treeline_roads_residential", 9.5, 4.8, 0.25),
    ("ACV_treeline_roads_unclassified", 9.5, 4.8, 0.25),
]
FILL_SIZE = 3600.0       # square of open-ground groves round the bus station (m)
FILL_DENSITY = 0.0022    # candidate trees per square metre before clustering


def build_trees():
    g = GN("ACV_v3_trees")
    Z = (0, 0, 1)
    bld = g.obj("majestic_big.osm_buildings")
    roads = g.join([g.obj(o.name) for o in bpy.data.objects
                    if o.name.startswith(PFX) and o.type == "CURVE"])
    rail = g.join([g.obj("majestic_big.osm_areas_railways"), g.obj("majestic_big.osm_railways")])
    bus = g.obj("ACV_busstand")

    rows = []
    for i, (name, spacing, lat, empty) in enumerate(ROWS):
        for sgn in (1, -1):
            pts, tan = g.curve_to_points(g.obj(name), spacing)
            side = g.vmath("NORMALIZE", g.vmath("CROSS_PRODUCT", Z, tan))
            jit = g.vmath("ADD", g.vmath("SCALE", side, scale=g.rand_f(sgn * lat - 0.7, sgn * lat + 0.9, 30 + i)),
                          g.vmath("SCALE", g.vmath("NORMALIZE", tan), scale=g.rand_f(-2.0, 2.0, 50 + i)))
            pts = g.setpos(pts, offset=jit)
            pts = g.delete(pts, g.rand_b(empty, 70 + i * 2 + (sgn > 0)))
            rows.append(pts)
    rows = g.delete(g.join(rows), g.cmp("LESS_THAN", g.proximity(roads, g.position()), 0.6))

    # groves on open ground
    grid = g.node("GeometryNodeMeshGrid")
    grid.inputs["Size X"].default_value = FILL_SIZE
    grid.inputs["Size Y"].default_value = FILL_SIZE
    grid.inputs["Vertices X"].default_value = 2
    grid.inputs["Vertices Y"].default_value = 2
    tr = g.node("GeometryNodeTransform")
    g.put(tr.inputs["Geometry"], grid.outputs["Mesh"])
    tr.inputs["Translation"].default_value = (CENTRE.x, CENTRE.y, 0.05)
    d = g.node("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM")
    g.put(d.inputs["Mesh"], tr.outputs["Geometry"])
    d.inputs["Density"].default_value = FILL_DENSITY
    d.inputs["Seed"].default_value = 19
    fill = d.outputs["Points"]
    nz = g.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.006
    nz.inputs["Detail"].default_value = 3
    g.put(nz.inputs["Vector"], g.position())
    fill = g.delete(fill, g.cmp("LESS_THAN", nz.outputs["Fac"], 0.5))
    fill = g.delete(fill, g.cmp("LESS_THAN", g.proximity(roads, g.position()), 3.0))

    pts = g.join([rows, fill])
    # inside a building footprint? cast a ray down from high above
    rc = g.node("GeometryNodeRaycast")
    g.put(rc.inputs["Target Geometry"], bld)
    g.put(sock(rc.inputs, "Source Position"), g.vmath("ADD", g.position(), (0, 0, 300)))
    sock(rc.inputs, "Ray Direction").default_value = (0, 0, -1)
    sock(rc.inputs, "Ray Length").default_value = 400
    _, _, hz = g.sep(g.out(rc, "Hit Position"))
    inside = g.bool_("AND", g.out(rc, "Is Hit"), g.cmp("GREATER_THAN", hz, 0.6))
    bad = g.any_([
        inside,
        g.cmp("LESS_THAN", g.proximity(bld, g.position()), 2.6),
        g.cmp("LESS_THAN", g.proximity(rail, g.position()), 3.0),
        g.cmp("LESS_THAN", g.proximity(bus, g.position()), 2.0),
    ])
    pts = g.delete(pts, bad)

    kit = g.node("GeometryNodeCollectionInfo")
    kit.inputs["Collection"].default_value = bpy.data.collections["ACV_tree_kit"]
    kit.inputs["Separate Children"].default_value = True
    kit.inputs["Reset Children"].default_value = True
    n_kit = len(bpy.data.collections["ACV_tree_kit"].children) + len(bpy.data.collections["ACV_tree_kit"].objects)
    vr = g.node("FunctionNodeRandomValue", data_type="INT")
    sock(vr.inputs, "Min").default_value = 0
    sock(vr.inputs, "Max").default_value = n_kit - 1
    vr.inputs["Seed"].default_value = 21
    rot = g.node("FunctionNodeRandomValue", data_type="FLOAT_VECTOR")
    sock(rot.inputs, "Min").default_value = (0, 0, 0)
    sock(rot.inputs, "Max").default_value = (0, 0, 6.2832)
    rot.inputs["Seed"].default_value = 5
    rot_e = g.node("FunctionNodeEulerToRotation")
    g.put(rot_e.inputs[0], sock(rot.outputs, "Value"))
    inst = g.instance(pts, kit.outputs[0], rot=rot_e.outputs[0], scale=g.rand_f(0.75, 1.25, 9),
                      pick=True, index=sock(vr.outputs, "Value"))
    g.finish(inst)
    ob = bpy.data.objects["ACV_trees"]
    ob.modifiers["trees"].node_group = g.ng
    return {"kit": n_kit}
