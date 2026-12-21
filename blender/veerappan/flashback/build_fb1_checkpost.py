"""Veerappan flashback 1, FB1-S08: a forest check post at night, 1980s, a lorry under a tarpaulin stopped at the barrier
(Blender 5.3, PC, 2026-12-20).

  blender -b --factory-startup --python build_fb1_checkpost.py -- <out.blend> [still.png] [samples]

Look: the ambulance road recipe (Frame Rules 2026-12-20 19:00): the same night light (faint teal moon key, teal-green
world, mist), the colours pulled into whites and greys, warm light only from the subject's own lamps (the lorry's
headlamps, the guard hut's hurricane lantern), glow and gloss only on the subject (lorry, barrier, the sandalwood).
Layout from ChatGPT's FB1 board (GPT References/11 .../GPT_FB1_board_four_frames_twotone_v1.png): red-white barrier
(here white and dark grey, inside the palette), tiled guard hut with a lantern, rounded-cab lorry, log ends under the
tarp. The camera sits behind and left of the lorry like the ambulance road's camA: the beams run ahead in the mist onto
the barrier. Lorry from the ChatGPT turnaround sheet (ambulance/lorry_profile.json + amb_vehicle.py), trees from the farm
(kidnap/farm/farm_v1.blend), road materials from the ambulance road (ambulance/road/road_v1.blend).
No people (no faces in reconstructions; the cab stays dark).
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
VEER = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(VEER, "ambulance"))
import build_fb1_scenes as FB          # helpers: photo_mat, flat, srgb, prism, new_obj, bevel, lantern, pbr_paths
import amb_vehicle as AV
import acv_megascans as ms
import acv_recolour as RC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(HERE, "fb1_checkpost_v1.blend")
STILL = argv[1] if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
FARM = os.path.join(VEER, "kidnap", "farm", "farm_v1.blend")
ROAD = os.path.join(VEER, "ambulance", "road", "road_v1.blend")
rng = np.random.default_rng(1985); random.seed(1985)
log = lambda *a: print("[checkpost]", *a, flush=True)

ms.clear_scene()
scn = bpy.context.scene; col = scn.collection; vl = scn.view_layers[0]
for b in list(bpy.data.objects): bpy.data.objects.remove(b)

# ---------------------------------------------------------------- materials (road ones from the ambulance road)
with bpy.data.libraries.load(ROAD, link=False) as (src, dst):
    dst.materials = [m for m in src.materials if m in ("ACV_road_tar_dry", "ACV_road_shoulder_mud")]
mats = {m.name: m for m in dst.materials if m}
lin, solid = AV.lin, AV.solid
paint_w = solid("ACV_barrier_white", "#e8e6df", 0.32, coat=0.35)
paint_d = solid("ACV_barrier_dark", "#2c302e", 0.35, coat=0.35)
conc = solid("ACV_post_concrete", "#bcbab3", 0.7)
iron = solid("ACV_iron", "#3a3c3b", 0.45, metal=0.6)
hole = solid("ACV_dark_opening", "#121514", 0.9, spec=0.1)
wood = solid("ACV_door_wood", "#5a5a55", 0.7)
plaster = None
VIL = FB.VIL
tile = FB.photo_mat("ACV_hut_tile", FB.pbr_paths("ACV_tile_mangalore_wet", VIL), (1.2, 1.2, 1), rough=(0.4, 0.75), bump=(0.7, 0.01), coat=(0.05, 0.3))
bark = FB.photo_mat("ACV_post_bark", FB.pbr_paths("ACV_bark_tamarind", VIL), (1.0, 1.0, 2.0), coords="BOX", rough=(0.55, 0.9), bump=(0.7, 0.008), coat=(0.05, 0.3))
sp = FB.pbr_paths("ACV_sandal_side")
sandal = FB.photo_mat("ACV_sandal_side", sp, (0.35, 0.35, 1), rough=(0.36, 0.62), bump=(0.4, 0.004), coat=(0.18, 0.14))
sand_end = FB.wood_proc("ACV_sandal_end", FB.srgb("#c99a58"), FB.srgb("#a8743a"), rings=True, rough=0.5, coat=(0.15, 0.15))


def plane(name, x0, x1, y0, y1, z, m_, nx=1, ny=1):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    uvl = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts: v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z))
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = ((lp.vert.co.x - x0) / (x1 - x0), (lp.vert.co.y - y0) / (y1 - y0))
    me = bpy.data.meshes.new(name); me.materials.append(m_); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob


def box(name, c, size, m_, rnd=0.02, coll=None):
    ob = bpy.data.objects.new(name, AV._box_mesh(name, c, size, [m_])); (coll or col).objects.link(ob)
    if rnd: AV._round(ob, rnd, 2)
    return ob


def cyl(name, p0, p1, r, m_, seg=16):
    a, b = Vector(p0), Vector(p1); d = b - a
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    ob = FB.new_obj(name, bm, [m_], smooth=True)
    ob.location = (a + b) / 2; ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); FB.bevel(ob, min(r * 0.3, 0.01))
    return ob


def uv_metres(ob):
    """box-projected UVs in metres (u, v = the face's two in-plane axes), so a surface tiles at its real size"""
    me = ob.data
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0].data
    for p in me.polygons:
        ax = max(range(3), key=lambda k: abs(p.normal[k])); a, b = [k for k in range(3) if k != ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co[a] if ax != 2 else co[0], co[b])


# ---------------------------------------------------------------- ground and road (road along X, traffic keeps left = +Y)
RW, SH = 1.9, 0.9
g = plane("ACV_ground", -260, 260, -260, 260, -0.05, bpy.data.materials.new("tmp"))
g.data.materials.clear(); ms.apply_surface(g, "Dried Leaves And Sticks")
rd = plane("ACV_road", -260, 260, -RW, RW, 0.0, mats["ACV_road_tar_dry"], 120, 1)
for s_ in (1, -1):
    y0, y1 = sorted((s_ * RW, s_ * (RW + SH)))
    plane(f"ACV_shoulder_{s_}", -260, 260, y0, y1, -0.02, mats["ACV_road_shoulder_mud"], 120, 1)
log("ground")

# ---------------------------------------------------------------- the barrier: two posts, a striped pole, counterweight
BX = 0.0
for yy in (-(RW + 0.7), RW + 0.7):
    box(f"ACV_barrier_post_{yy:+.0f}", (BX, yy, 0.55), (0.24, 0.24, 1.1), conc, 0.02)
    for k in range(3):                                                     # painted bands on the posts
        box(f"ACV_barrier_post_band_{yy:+.0f}_{k}", (BX, yy, 0.15 + k * 0.36), (0.25, 0.25, 0.16), paint_d, 0.01)
pole_y0, pole_y1, pz = -(RW + 0.7), RW + 1.0, 1.16
n_b = 10
for k in range(n_b):
    ya = pole_y0 + (pole_y1 - pole_y0) * k / n_b; yb = pole_y0 + (pole_y1 - pole_y0) * (k + 1) / n_b
    cyl(f"ACV_barrier_pole_{k:02d}", (BX, ya, pz), (BX, yb, pz), 0.055, paint_w if k % 2 == 0 else paint_d, seg=16)
cyl("ACV_barrier_pivot", (BX, pole_y0, 1.0), (BX, pole_y0, 1.25), 0.07, iron)
box("ACV_barrier_weight", (BX, pole_y0 - 0.55, pz), (0.22, 0.7, 0.24), iron, 0.02)
cyl("ACV_barrier_rest", (BX, pole_y1 - 0.1, 0.0), (BX, pole_y1 - 0.1, pz - 0.06), 0.05, conc)
log("barrier")

# ---------------------------------------------------------------- the guard hut: lime-washed walls, Mangalore tiles
HX, HY, HW, HD, HH = 4.2, -(RW + SH + 2.2), 2.6, 3.0, 2.35        # HW along X, HD along Y; ridge along Y
walls = box("ACV_hut_walls", (HX, HY, HH / 2), (HW, HD, HH), conc, 0.03)
uv_metres(walls); ms.apply_surface(walls, "Worn Painted Plaster Wall", metres=(1.0, 1.0))
for m_ in walls.data.materials: plaster = m_
fx = HX - HW / 2                                                            # the face toward oncoming traffic (-X)
fy = HY + HD / 2
box("ACV_hut_door", (fx - 0.005, HY + 0.55, 0.95), (0.04, 0.85, 1.9), hole, 0.0)
box("ACV_hut_door_leaf", (fx - 0.36, HY + 1.0, 0.95), (0.7, 0.05, 1.86), wood, 0.01)     # opened outward
box("ACV_hut_window", (fx - 0.005, HY - 0.75, 1.35), (0.04, 0.8, 0.65), hole, 0.0)
for k in range(4):
    box(f"ACV_hut_window_bar_{k}", (fx - 0.03, HY - 0.75 - 0.3 + k * 0.2, 1.35), (0.025, 0.025, 0.65), iron, 0.004)
box("ACV_hut_window_r", (HX + 0.2, fy + 0.005, 1.35), (0.8, 0.04, 0.65), hole, 0.0)          # the road-side window
box("ACV_hut_plinth", (HX - 0.2, HY, 0.08), (HW + 0.9, HD + 0.5, 0.16), conc, 0.02)
# gable roof (ridge along Y), overhanging 0.55 m on the door side and the back, tiles; rafters show under the eave
ov = 0.55; rise = 0.95; half = HW / 2 + ov
for s_ in (1, -1):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    y0, y1 = HY - HD / 2 - 0.35, HY + HD / 2 + 0.35
    zl = HH + rise - rise * half / (HW / 2)
    pts = [(HX, y0, HH + rise), (HX, y1, HH + rise), (HX + s_ * half, y1, zl), (HX + s_ * half, y0, zl)]
    vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs if s_ > 0 else vs[::-1])
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.y, (lp.vert.co - Vector(pts[0])).length)
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.06)
    FB.bevel(FB.new_obj(f"ACV_hut_roof_{s_:+d}", bm, [tile]), 0.01)
for k in range(7):
    yy = HY - HD / 2 - 0.2 + k * (HD + 0.4) / 6
    for s_ in (1, -1):
        cyl(f"ACV_hut_rafter_{k}_{s_:+d}", (HX, yy, HH + rise - 0.08), (HX + s_ * half, yy, HH + rise - rise * half / (HW / 2) - 0.08), 0.035, wood, seg=6)
# gable ends: plastered triangles under the roof
for s_ in (1, -1):
    bm = bmesh.new(); yy = HY + s_ * HD / 2
    vs = [bm.verts.new(p) for p in ((HX - HW / 2, yy, HH), (HX + HW / 2, yy, HH), (HX, yy, HH + rise - 0.02))]
    bm.faces.new(vs if s_ > 0 else vs[::-1]); g_ = FB.new_obj(f"ACV_hut_gable_{s_:+d}", bm, [plaster]); uv_metres(g_)
# the lantern hangs from the door-side eave: the one warm light of the post
FB.lantern((fx - 0.42, HY + 0.05, 1.8), hang=0.25)
# a rope cot and a steel drum by the hut (supporting, matte)
cot_x, cot_y = HX - 0.4, fy + 0.85
for dx in (-0.9, 0.9):
    for dy in (-0.42, 0.42):
        cyl(f"ACV_cot_leg_{dx:+.0f}{dy:+.1f}", (cot_x + dx, cot_y + dy, 0), (cot_x + dx, cot_y + dy, 0.45), 0.035, wood, seg=6)
for dy in (-0.42, 0.42): cyl(f"ACV_cot_rail_{dy:+.1f}", (cot_x - 0.95, cot_y + dy, 0.42), (cot_x + 0.95, cot_y + dy, 0.42), 0.03, wood, seg=6)
for dx in (-0.9, 0.9): cyl(f"ACV_cot_end_{dx:+.0f}", (cot_x + dx, cot_y - 0.45, 0.42), (cot_x + dx, cot_y + 0.45, 0.42), 0.03, wood, seg=6)
jp = FB.pbr_paths("ACV_jute")
jute = FB.photo_mat("ACV_jute", jp, (0.5, 0.5, 1), rough=(0.7, 0.95), bump=(0.7, 0.004), coat=(0.0, 0.3), gain=0.72)
box("ACV_cot_weave", (cot_x, cot_y, 0.43), (1.8, 0.82, 0.025), jute, 0.005)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.29, radius2=0.29, depth=0.88)
dr = FB.new_obj("ACV_drum", bm, [solid("ACV_drum_steel", "#6c706d", 0.5, metal=0.5)], smooth=True); dr.location = (fx - 0.7, HY - 1.75, 0.44); FB.bevel(dr, 0.01)
log("hut")

# ---------------------------------------------------------------- the lorry (ChatGPT sheet), headlamps on, sandalwood under the tarp
vc = bpy.data.collections.new("ACV_vehicles"); col.children.link(vc)
lorry = AV.build_vehicle(os.path.join(VEER, "ambulance", "lorry_profile.json"), "ACV_lorry", vc, body_white="#d6d5cf", tyre_w=0.27,
                         track=2.0, dual_rear=True, wheel_r=0.56, mirrors=dict(x=2.85, z=2.05, h=0.36, l=0.18), bevel=0.04,
                         lamps=dict(z=1.1, y=0.8, r=0.1, strength=1400.0, spot_deg=62.0, lens_strength=90.0, blend=0.5, tilt_deg=4.0))
LX, LY = -(4.0 + 3.4), 0.95                         # bumper 3.4 m short of the barrier, in the left lane
lorry.location = (LX, LY, 0.0)
# billet ends poking out under the tarp at the tailgate (hewn 6-8 sided, like S06)
rr = random.Random(41)
ends = [(yy + rr.uniform(-0.025, 0.025), zz + rr.uniform(-0.02, 0.02)) for zz in (2.06, 2.25) for yy in np.arange(-1.0, 1.02, 0.2)]
for i, (yy, zz) in enumerate(ends):
    r_ = rr.uniform(0.085, 0.1); out = rr.uniform(0.1, 0.32)
    M = Matrix.Translation((LX - 4.0 - out / 2 + 0.3, LY + yy, zz)) @ Euler((0, math.radians(90), rr.uniform(0, 3))).to_matrix().to_4x4()
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    FB.prism(bm, uvl, M, out + 0.6, r_, n=rr.choice((6, 7, 8)), jit=0.1, s1=rr.uniform(-0.25, 0.25), s2=0.0, rng=rr)
    FB.bevel(FB.new_obj(f"ACV_sandal_billet_{i:02d}", bm, [sandal, sand_end]), 0.006)
log("lorry")

# ---------------------------------------------------------------- dense forest (farm leaf-card trees), kept out of the sight lines
with bpy.data.libraries.load(FARM, link=False) as (src, dst):
    dst.collections = ["ACV_tree_protos"]
TP = dst.collections[0]; col.children.link(TP)
vl.layer_collection.children[TP.name].exclude = True
CAM = dict(loc=(-20.5, -3.0, 1.6), look=(2.5, 0.3, 1.55), lens=32.0)     # behind and right: lorry left third, beams, barrier, hut right
TARGETS = [(LX - 4.0, LY, 1.8), (BX, 0.0, 1.0), (HX, HY, 1.8), (12.0, 0.0, 1.0)]


def sight_ok(x, y, s_):
    cl = Vector(CAM["loc"])
    for tg in TARGETS:
        tg = Vector(tg)
        for t in np.linspace(0.05, 1.0, 12):
            p = cl.lerp(tg, t)
            if math.hypot(x - p.x, y - p.y) < 0.45 * s_ + 1.2: return False
    return True


def scatter(name, coll, x, y, kind, scale, rotz):
    pm = bpy.data.meshes.new(name + "_pts"); pm.vertices.add(len(x))
    pm.vertices.foreach_set("co", np.stack([x, y, np.zeros_like(x)], -1).astype(np.float32).ravel())
    for an, at, val in (("kind", "INT", kind), ("scale", "FLOAT", scale), ("rot", "FLOAT", rotz)):
        pm.attributes.new(an, at, "POINT").data.foreach_set("value", np.asarray(val, np.int32 if at == "INT" else np.float32))
    ob = bpy.data.objects.new(name, pm); col.objects.link(ob)
    ng = bpy.data.node_groups.new("ACV_scatter_" + name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    GN = ng.nodes; GL = ng.links
    gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput")
    m2p = GN.new("GeometryNodeMeshToPoints"); iop = GN.new("GeometryNodeInstanceOnPoints")
    ci = GN.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    na = {}
    for k_, t_ in (("scale", "FLOAT"), ("rot", "FLOAT"), ("kind", "INT")):
        na[k_] = GN.new("GeometryNodeInputNamedAttribute"); na[k_].data_type = t_; na[k_].inputs["Name"].default_value = k_
    cxyz = GN.new("ShaderNodeCombineXYZ")
    GL.new(gi.outputs[0], m2p.inputs["Mesh"]); GL.new(m2p.outputs["Points"], iop.inputs["Points"]); GL.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True; GL.new(na["kind"].outputs["Attribute"], iop.inputs["Instance Index"])
    GL.new(na["rot"].outputs["Attribute"], cxyz.inputs["Z"]); GL.new(cxyz.outputs[0], iop.inputs["Rotation"])
    GL.new(na["scale"].outputs["Attribute"], iop.inputs["Scale"]); GL.new(iop.outputs["Instances"], go.inputs[0])
    ob.modifiers.new("scatter", "NODES").node_group = ng
    return ob


TX, TY, TK, TS = [], [], [], []
clear = lambda x, y: (abs(y) < RW + SH + 0.8) or (HX - 4.5 < x < HX + 4.0 and HY - 3.6 < y < HY + 3.5)
for _ in range(5200):                                       # tall forest, thick near the road, thinning into the mist
    x, y = random.uniform(-90, 160), random.uniform(-70, 70)
    if clear(x, y): continue
    d = abs(y) - (RW + SH)
    if random.random() > (0.75 if d < 14 else 0.45 if d < 35 else 0.25): continue
    s_ = random.uniform(9.0, 15.0)
    if d < 0.6 * s_ + 0.5: s_ = max(5.0, (d - 0.5) / 0.6)    # a gap in the canopy over the road and the post: the moon gets in
    if d < 3.0: continue
    if sight_ok(x, y, s_): TX.append(x); TY.append(y); TK.append(random.choice((0, 1, 2, 3, 3, 4))); TS.append(s_)
for _ in range(1600):                                       # undergrowth along the road and around the clearing
    x = random.uniform(-60, 90); side = random.choice((1, -1)); y = side * (RW + SH + random.uniform(0.3, 12.0))
    if clear(x, y) and not (abs(y) > RW + SH + 0.3 and not (HX - 4.5 < x < HX + 5.0 and HY - 3.2 < y < HY + 3.5)): continue
    s_ = random.uniform(1.0, 3.2)
    if sight_ok(x, y, s_ * 0.5): TX.append(x); TY.append(y); TK.append(5); TS.append(s_)
scatter("ACV_forest", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32),
        np.array(TS, np.float32), rng.uniform(0, 6.283, len(TX)).astype(np.float32))
log("trees", len(TX))
for nm, xy, rz, s in (("Forest Boulder", (HX + 5.2, HY + 1.0), 30, 0.9), ("Forest Rock", (-6.0, -(RW + SH + 0.9)), 200, 0.8),
                      ("Tree Stump", (-12.5, RW + SH + 1.4), 0, 1.0)):
    try: ms.add_model(nm, xy, rot_z=rz, scale=s)
    except Exception as e: log("model skipped", nm, e)

# ---------------------------------------------------------------- night light: the ambulance road's, plus one dim cyan tube on the hut
sun_d = bpy.data.lights.new("ACV_key", "SUN"); sun_d.energy = 0.9; sun_d.color = (0.80, 0.93, 0.92); sun_d.angle = math.radians(40)
so = bpy.data.objects.new("ACV_key", sun_d); col.objects.link(so); so.rotation_euler = (math.radians(35), 0, math.radians(-120)); so.visible_glossy = False   # moon from behind-left: the tailgate and the hut front catch it
world = bpy.data.worlds.new("world"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.040, 0.070, 0.064, 1); bg.inputs["Strength"].default_value = 0.26   # a forest swallows more light than the open road
tube_m = AV.emit("ACV_tube_light", "#8affe8", 4.0)
box("ACV_tube_fitting", (HX + 0.3, fy + 0.06, 2.12), (0.7, 0.08, 0.06), conc, 0.01)
box("ACV_tube_lamp", (HX + 0.3, fy + 0.1, 2.08), (0.62, 0.035, 0.035), tube_m, 0.01)
ld = bpy.data.lights.new("ACV_tube", "AREA"); ld.shape = "RECTANGLE"; ld.size = 0.62; ld.size_y = 0.04; ld.energy = 22.0; ld.color = (0.42, 1.0, 0.90)
lo = bpy.data.objects.new("ACV_tube", ld); col.objects.link(lo); lo.location = (HX + 0.3, fy + 0.16, 2.06); lo.rotation_euler = (math.radians(-70), 0, 0)
hz = bpy.data.materials.new("ACV_beam_haze"); hz.use_nodes = True; N, L = hz.node_tree.nodes, hz.node_tree.links
N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled")
pv.inputs["Density"].default_value = 0.02; pv.inputs["Anisotropy"].default_value = 0.6; pv.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
hb = box("ACV_beam_haze", (10.0, 0.0, 4.0), (90.0, 46.0, 8.0), hz, 0.0); hb.visible_shadow = False
for lo_ in [o_ for o_ in bpy.data.objects if o_.name.startswith("ACV_lorry_beam")]:
    lo_.light_linking.blocker_collection = vc            # beam shadows only from the lorry: leaf cards overhead read as stickers
log("light")

# ---------------------------------------------------------------- the colours: ambulance road palette, gloss only on the subject
log("recolour", RC.recolour(subjects=["ACV_lorry", "ACV_barrier", "ACV_sandal"],
                            warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"],
                            keep=["ACV_lorry_beam", "ACV_lorry_headlamp", "ACV_tube", "ACV_key", "ACV_beam_haze"],
                            gloss=float(os.environ.get("FB1_GLOSS", "0.12"))))     # subtle sheen (user, 2026-12-21)

# ---------------------------------------------------------------- camera: slow push over 96 frames, render settings
# real camera move (user, 2026-12-21): a slow dolly in that drifts right past the lorry's tail, so the hut and the barrier
# open up; aim eases from the road ahead to the barrier; focus locked at the barrier gap. FB1_FRAMES (default 384 = 16 s).
FRAMES = int(os.environ.get("FB1_FRAMES", "384"))
cd = bpy.data.cameras.new("camA"); cd.lens = CAM["lens"]; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 2000
cam = bpy.data.objects.new("camA", cd); col.objects.link(cam)
tgt = bpy.data.objects.new("camA_target", None); col.objects.link(tgt)
for f_, lo, lk in ((1, (-21.0, -2.4, 1.5), CAM["look"]), (FRAMES, (-15.0, -4.3, 1.85), (1.5, 1.0, 1.35))):
    cam.location = lo; cam.keyframe_insert("location", frame=f_); tgt.location = lk; tgt.keyframe_insert("location", frame=f_)
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
fo = bpy.data.objects.new("camA_focus", None); col.objects.link(fo); fo.location = (LX + 2.0, LY - 0.5, 1.4)
cd.dof.use_dof = True; cd.dof.focus_object = fo; cd.dof.aperture_fstop = 4.0
scn.camera = cam; scn.frame_start, scn.frame_end = 1, FRAMES; scn.render.fps = 24; scn.frame_set(1)
scn.render.engine = "CYCLES"; c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 32; c.volume_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False; c.volume_step_rate = 4.0
RES = tuple(int(v) for v in os.environ.get("FB1_RES", "1920x1080").split("x"))
scn.render.resolution_x, scn.render.resolution_y = RES
vs_ = scn.view_settings; vs_.view_transform = "AgX"; vs_.look = "AgX - Medium High Contrast"; vs_.exposure = 1.0
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
scn.render.use_persistent_data = True
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True); log("SAVED", OUTB)
if STILL:
    _dev = "METAL" if sys.platform == "darwin" else "OPTIX"           # Mac: Metal; PC: OptiX
    cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = _dev; cp.get_devices()
    for d in cp.devices: d.use = d.type == _dev
    c.device = "GPU" if os.environ.get("VEER_GPU", "1") == "1" else "CPU"
    scn.render.filepath = STILL; scn.render.image_settings.color_depth = "8"
    import time; t0 = time.time(); bpy.ops.render.render(write_still=True); log("RENDERED", STILL, "%.1f s" % (time.time() - t0))
