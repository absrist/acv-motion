"""Majestic v2: the Kempegowda (Majestic) BMTC bus stand, rebuilt from photos.

Studied 2026-12-15 (Google satellite view, aerial and ground photos):
- Half circle opening south. Four concentric curved platforms at about 34, 49, 78
  and 105 m from the centre (satellite measured against the OSM outline), plus one
  straight platform along the south edge.
- Platforms are low: raised grey concrete (about 0.4 m) with light-blue steel
  railings, under a long thin light-grey roof on steel posts (about 4 m up) with a
  blue-teal edge.
- Buses park nose-in at a shallow slant (about 28 degrees), packed side by side,
  along both sides of the middle platforms and the inner side of the outer one;
  driving lanes stay free between the rows. Grey asphalt yard.
- The centre is a green island with big trees and a small low building
  (the bus pass counter).
OSM tags the platforms as 11-23 m tall buildings; those pieces are removed.

Run inside Blender: exec(open(path).read()); remove_osm_rings(); build_station()
"""
import bpy, bmesh, math, random
from mathutils import Vector

CENTRE = Vector((96.0, 122.0))
PLATFORMS = [34.0, 49.0, 78.0, 105.0]    # centre-line radii of the curved platforms (m)
SIDES = {34.0: (), 49.0: (-1, 1), 78.0: (-1, 1), 105.0: (-1,)}   # -1 inner side, +1 outer side
P_HALF = 2.5                              # platform half width
ISLAND = 30.0                             # green island radius
YARD = (ISLAND, 109.0)
A0, A1 = math.radians(3), math.radians(177)
GAP_AT = math.radians(90)                 # walkway cut through the platforms
GAP_HALF = 2.5
ROOF_Z = (4.0, 4.2)
KERB_Z = 0.4
SOUTH = (-40.0, 240.0, 125.5, 3.2)        # straight south platform: x0, x1, y centre, half width
BAY_ANGLE = math.radians(28)
BAY_GAP = 0.9                             # space between neighbouring buses
OCCUPIED = 0.88
LIVERY = [("bus_sarige_dkblue", 3), ("bus_sarige_ltblue", 3), ("bus_sarige_turq", 2),
          ("bus_vajra", 1.0), ("bus_astra_violet", 1), ("bus_astra_turq", 1)]
BUS_L, BUS_W = 12.0, 2.55


def _lin(h):
    h = h.lstrip("#")
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
                 for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def _mat(name, hexcol, rough=0.6, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*_lin(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def _pt(r, a, z):
    return Vector((CENTRE.x + r * math.cos(a), CENTRE.y + r * math.sin(a), z))


def _sector(bm, r0, r1, z0, z1, a0, a1, mi, seg_len=2.0):
    """Closed curved slab between radii r0..r1 and angles a0..a1."""
    n = max(2, int((a1 - a0) * r1 / seg_len))
    rows = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        rows.append([bm.verts.new(_pt(r, a, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    faces = []
    for i in range(n):
        A, B = rows[i], rows[i + 1]
        for k in range(4):
            faces.append(bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])))
    faces.append(bm.faces.new(list(reversed(rows[0]))))
    faces.append(bm.faces.new(rows[-1]))
    for f in faces:
        f.material_index = mi


def _box(bm, c, sx, sy, z0, z1, ang, mi):
    fwd = Vector((math.cos(ang), math.sin(ang), 0)); side = Vector((-fwd.y, fwd.x, 0))
    vs = []
    for z in (z0, z1):
        for fx, s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new(Vector((c.x, c.y, 0)) + fwd * fx * sx / 2 + side * s * sy / 2 + Vector((0, 0, z))))
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in q]).material_index = mi


def remove_osm_rings():
    """Start from the original OSM mesh, drop the bus-stand pieces, recolour nearby accent bits."""
    ob = bpy.data.objects["majestic_big.osm_buildings"]
    orig = bpy.data.meshes.get("majestic_big.osm_buildings_orig")
    if orig is None:
        orig = ob.data.copy(); orig.name = "majestic_big.osm_buildings_orig"; orig.use_fake_user = True
    ai = [i for i, m in enumerate(orig.materials) if m and m.name == "ACV_building_accent"][0]
    bi = [i for i, m in enumerate(orig.materials) if m and m.name == "ACV_building"][0]
    bm = bmesh.new(); bm.from_mesh(orig)
    mw = ob.matrix_world
    seen, kill, recolour = set(), [], []
    for f in bm.faces:
        if f in seen or f.material_index != ai:
            continue
        island, stack = [], [f]
        seen.add(f)
        while stack:
            g = stack.pop(); island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h); stack.append(h)
        pts = [mw @ v.co for v in {v for g in island for v in g.verts}]
        rs = [math.hypot(p.x - CENTRE.x, p.y - CENTRE.y) for p in pts]
        if max(rs) < 115 and min(p.y for p in pts) > CENTRE.y - 6:
            kill.extend(island)            # curved platforms and the straight south platform
        else:
            recolour.extend(island)        # other accent bits: plain building colour
    for f in recolour:
        f.material_index = bi
    bmesh.ops.delete(bm, geom=list(set(kill)), context="FACES")
    me = ob.data
    bm.to_mesh(me); bm.free()
    me.update()
    return len(kill)


def _bays(rp, side):
    """Bus spots along one side of a curved platform: (centre, heading)."""
    extent = BUS_L * math.sin(BAY_ANGLE) + BUS_W * math.cos(BAY_ANGLE)
    rb = rp + side * (P_HALF + 0.3 + extent / 2)
    step = (BUS_W + BAY_GAP) / math.sin(BAY_ANGLE)
    out = []
    a = A0 + (extent / 2) / rb
    while a < A1 - (extent / 2) / rb:
        if abs(a - GAP_AT) * rb > GAP_HALF + 5.0:
            radial = Vector((math.cos(a), math.sin(a)))
            tangent = Vector((-math.sin(a), math.cos(a)))
            # nose towards the platform, slanted along the arc
            fwd = (-side * radial * math.sin(BAY_ANGLE) + tangent * math.cos(BAY_ANGLE)).normalized()
            out.append((CENTRE + radial * rb, math.atan2(fwd.y, fwd.x)))
        a += step / rb
    return out


def build_station(seed=11):
    scene = bpy.context.scene
    coll = bpy.data.collections.get("ACV_busstand") or bpy.data.collections.new("ACV_busstand")
    if coll.name not in scene.collection.children:
        scene.collection.children.link(coll)
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    roof = _mat("ACV_bs_roof", "#cfd0cc", 0.55)
    steel = _mat("ACV_bs_steel", "#3d7f98", 0.45, 0.3)
    rail = _mat("ACV_bs_rail", "#7fb2cf", 0.5, 0.2)
    grass = bpy.data.materials["ACV_green"]
    mats = [bpy.data.materials["ACV_road_main"], bpy.data.materials["ACV_path"], steel, roof, rail, grass,
            bpy.data.materials["ACV_building"]]
    # 0 asphalt, 1 platform concrete, 2 steel posts / roof edge, 3 roof, 4 railings, 5 island green, 6 building
    bm = bmesh.new()
    _sector(bm, YARD[0], YARD[1], 0.0, 0.08, A0 - math.radians(3), A1 + math.radians(3), 0, 3.0)
    _sector(bm, 0.0001, ISLAND, 0.0, 0.25, A0 - math.radians(3), A1 + math.radians(3), 5, 3.0)
    _sector(bm, ISLAND - 0.4, ISLAND, 0.0, 0.35, A0 - math.radians(3), A1 + math.radians(3), 1, 2.0)
    _box(bm, Vector((CENTRE.x + 11, CENTRE.y + 13, 0)), 12, 7, 0.25, 3.6, math.radians(-20), 6)     # pass counter
    for rp in PLATFORMS:
        g = GAP_HALF / rp
        for a0, a1 in ((A0, GAP_AT - g), (GAP_AT + g, A1)):
            _sector(bm, rp - P_HALF, rp + P_HALF, 0.0, KERB_Z, a0, a1, 1)
            _sector(bm, rp - 3.2, rp + 3.2, ROOF_Z[0], ROOF_Z[1], a0, a1, 3)
            for rr in (rp - 3.2, rp + 3.05):
                _sector(bm, rr, rr + 0.15, ROOF_Z[0] - 0.35, ROOF_Z[1] + 0.05, a0, a1, 2)   # roof edge trim
            for rr in (rp - P_HALF + 0.1, rp + P_HALF - 0.15):
                _sector(bm, rr, rr + 0.05, KERB_Z + 0.9, KERB_Z + 1.0, a0, a1, 4)          # railing top bar
            n = max(1, int((a1 - a0) * rp / 6.0))
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                _box(bm, _pt(rp, a, 0), 0.3, 0.3, KERB_Z, ROOF_Z[0], a, 2)                  # steel post
            m = max(1, int((a1 - a0) * rp / 1.6))
            for i in range(m + 1):
                a = a0 + (a1 - a0) * i / m
                for rr in (rp - P_HALF + 0.12, rp + P_HALF - 0.12):
                    _box(bm, _pt(rr, a, 0), 0.05, 0.05, KERB_Z, KERB_Z + 0.95, a, 4)        # railing posts
    # straight south platform
    x0, x1, yc, hw = SOUTH
    _box(bm, Vector(((x0 + x1) / 2, yc, 0)), x1 - x0, 2 * hw - 1.0, 0.0, KERB_Z, 0, 1)
    _box(bm, Vector(((x0 + x1) / 2, yc, 0)), x1 - x0, 2 * hw + 1.2, ROOF_Z[0], ROOF_Z[1], 0, 3)
    for x in range(int(x0) + 2, int(x1), 6):
        _box(bm, Vector((x, yc, 0)), 0.3, 0.3, KERB_Z, ROOF_Z[0], 0, 2)
    me = bpy.data.meshes.new("ACV_busstand_mesh")
    for mt in mats:
        me.materials.append(mt)
    bm.to_mesh(me); bm.free()
    st = bpy.data.objects.new("ACV_busstand", me)
    bv = st.modifiers.new("bevel", "BEVEL"); bv.width = 0.03; bv.segments = 1; bv.limit_method = "ANGLE"
    coll.objects.link(st)

    # big trees on the island
    rnd = random.Random(seed)
    for i, (r, a) in enumerate([(9, 40), (17, 70), (21, 120), (12, 150), (22, 25), (6, 105)]):
        e = bpy.data.objects.new(f"ACV_island_tree_{i}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = bpy.data.collections["ACV_tree_broad_1" if i % 2 else "ACV_tree_maple_1"]
        e.location = _pt(r, math.radians(a), 0.25)
        e.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        s = rnd.uniform(1.3, 1.6); e.scale = (s, s, s)
        coll.objects.link(e)

    # parked buses
    bld = bpy.data.objects["majestic_big.osm_buildings"]
    dg = bpy.context.evaluated_depsgraph_get()
    placed = 0
    for rp in PLATFORMS:
        for side in SIDES[rp]:
            for c, heading in _bays(rp, side):
                fwd = Vector((math.cos(heading), math.sin(heading))); sv = Vector((-fwd.y, fwd.x))
                ok = True
                for fx in (-1, 0, 1):
                    for sy in (-1, 1):
                        p = c + fwd * fx * BUS_L / 2 + sv * sy * BUS_W / 2
                        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, Vector((p.x, p.y, 60)), Vector((0, 0, -1)))
                        if hit and ob is bld and loc.z > 0.5:
                            ok = False
                if not ok or rnd.random() > OCCUPIED:
                    continue
                t = sum(w for _, w in LIVERY); x = rnd.uniform(0, t)
                for kind, w in LIVERY:
                    x -= w
                    if x <= 0:
                        break
                e = bpy.data.objects.new(f"ACV_parked_{placed:03d}", None)
                e.instance_type = "COLLECTION"
                e.instance_collection = bpy.data.collections["ACV_v_" + kind]
                e.location = (c.x, c.y, 0.08)
                e.rotation_euler = (0, 0, heading)
                coll.objects.link(e)
                placed += 1
    return placed
