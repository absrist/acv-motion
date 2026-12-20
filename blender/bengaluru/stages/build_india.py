"""India / Karnataka white model, Living Terrain look (Mac, 2026-12-20). Shots 5.3 (workers leave by rail) and 1.2 (rivers).

  BLR_SHOT=CH05_S03_workers_leave BLR_STILLS=1,300,720 blender -b --factory-startup --python build_india.py
  (no BLR_STILLS = render the whole shot to india/frames/<shot><BLR_FSUFFIX>/f_####.png, with _track.json)

Inputs from prep_india.py (stages/india/inputs): india.npz (heights, sea, India + Karnataka masks), india_vectors.json
(Natural Earth 10m: India outline from India's point of view, states, rivers; rail routes from Bengaluru through the stops of
the real trains, drawn on the Natural Earth track network). Shots in indiashots.json. 1 Blender unit = 1 km.
Look: white land, soft late-morning sun, ONE blue for all water (#4FA3D9), terracotta #C8613A only for what the shot is
about (the rail routes), neighbours a shade greyer than India, Karnataka a warm shade, tiny haze.
"""
import bpy, json, math, os, sys, time
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(HERE, "india", "inputs")
SHOT_ID = os.environ.get("BLR_SHOT", "CH05_S03_workers_leave")
SHOT = json.load(open(os.path.join(HERE, "indiashots.json")))[SHOT_ID]
SAMPLES = int(os.environ.get("BLR_SAMPLES", "24")); ZE = float(SHOT.get("ze", 10.0)); STRIDE = int(os.environ.get("BLR_STRIDE", "2"))
PAL = dict(india="#F7F5F0", kar="#F6EBD8", other="#DEDAD1", water="#4FA3D9", accent="#C8613A", border="#8C857A", state="#C4BDB0",
           karline="#7A7265", haze="#E3EBEF", haze_glow="#D3DFE6")
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)

D = np.load(os.path.join(IN, "india.npz")); g = json.loads(str(D["grid"]))
V = json.load(open(os.path.join(IN, "india_vectors.json")))
h = D["h"][::STRIDE, ::STRIDE].astype(np.float64); sea = D["sea"][::STRIDE, ::STRIDE]; mi = D["india"][::STRIDE, ::STRIDE]; mk = D["kar"][::STRIDE, ::STRIDE]
ny, nx = h.shape; xs = np.linspace(-g["w"] / 2, g["w"] / 2, nx); ys = np.linspace(-g["h"] / 2, g["h"] / 2, ny)
h = np.where(sea > 0, -2500.0, np.maximum(h, 8.0))   # steep drop at the coast: no z-fighting with the sea plane from far away     # sea floor under the water plane, land just above it
# ribbons sit on the highest of the neighbouring cells, so faceted slopes never swallow a line
hmax = h.copy()
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1): hmax = np.maximum(hmax, np.roll(np.roll(h, dy, 0), dx, 1))
hmax = np.maximum(hmax, 0.0)
def ll2xy(lat, lon): return (lon - g["clon"]) * g["mx"], (lat - g["clat"]) * g["my"]
def samp(A, x, y):
    fx = np.clip((np.asarray(x) + g["w"] / 2) / g["w"] * (nx - 1), 0, nx - 1.001); fy = np.clip((np.asarray(y) + g["h"] / 2) / g["h"] * (ny - 1), 0, ny - 1.001)
    i, j = fy.astype(int), fx.astype(int); a, b = fy - i, fx - j
    return A[i, j] * (1 - a) * (1 - b) + A[i, j + 1] * (1 - a) * b + A[i + 1, j] * a * (1 - b) + A[i + 1, j + 1] * a * b
def zbu(hm): return np.asarray(hm) * ZE / 1000.0

scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, int(os.environ.get("BLR_SCALE", "100"))
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
scn.view_settings.exposure = float(os.environ.get("BLR_EXP", "-0.25"))
scn.render.engine = "BLENDER_EEVEE"; ee = scn.eevee; ee.taa_render_samples = SAMPLES
for a_, v_ in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 3), ("shadow_step_count", 12), ("use_gtao", True),
               ("gtao_distance", 40.0), ("fast_gi_distance", 40.0), ("volumetric_start", 50.0), ("volumetric_end", 9000.0),
               ("volumetric_tile_size", "8"), ("volumetric_samples", 64), ("use_volumetric_shadows", False)):
    try: setattr(ee, a_, v_)
    except Exception as e: print("eevee setting skipped", a_, e)
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "8"


def mesh_obj(name, Vv, F, mat=None, fcol=None, nverts=3):
    me = bpy.data.meshes.new(name); Vv = np.asarray(Vv, np.float32).reshape(-1, 3); F = np.asarray(F, np.int32)
    me.vertices.add(len(Vv)); me.vertices.foreach_set("co", Vv.ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, nverts, dtype=np.int32))
    me.update(calc_edges=True)
    if fcol is not None:
        a = me.attributes.new("col", "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.asarray(fcol, np.float32).ravel())
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); return o


def mat_flat(name, hexc=None, rough=0.88, attr=False, spec=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = spec
    if attr:
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; a.attribute_type = "GEOMETRY"; nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value = (*srgb(hexc), 1)
    return m


# ---- terrain: faceted triangles, colour per face (India white, Karnataka warm, neighbours greyer) ----
X, Y = np.meshgrid(xs, ys); VV = np.stack([X / 1000, Y / 1000, zbu(h)], -1).reshape(-1, 3)
idx = np.arange(nx * ny).reshape(ny, nx); a0, b0, c0, d0 = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
land = ((sea[:-1, :-1] + sea[:-1, 1:] + sea[1:, 1:] + sea[1:, :-1]) < 4).ravel()
F = np.concatenate([np.stack([a0, b0, c0], 1)[land], np.stack([a0, c0, d0], 1)[land]])
cell_i = np.concatenate([np.where(land)[0], np.where(land)[0]])
ci = mi[:-1, :-1].ravel()[cell_i]; ck = mk[:-1, :-1].ravel()[cell_i]
col = np.tile((*srgb(PAL["other"]), 1.0), (len(F), 1)); col[ci > 0, :3] = srgb(PAL["india"]); col[ck > 0, :3] = srgb(PAL["kar"])
mesh_obj("ACV_land", VV, F, mat_flat("ACV_land", attr=True, rough=0.9), fcol=col)
mesh_obj("ACV_sea", [[-20000, -20000, 0], [20000, -20000, 0], [20000, 20000, 0], [-20000, 20000, 0]], [[0, 1, 2, 3]],
         mat_flat("ACV_sea", PAL["water"], rough=0.55, spec=0.35), nverts=4)
print("terrain", len(F), "faces", round(time.time() - T0), "s", flush=True)

PROG = {}; WIDTH = []
def width_group():
    """geometry nodes: position += o * (scale - 1), scale keyed per shot (lines stay readable from far, thin up close)"""
    if WIDTH: return WIDTH[0].id_data
    ng = bpy.data.node_groups.new("ACV_line_width", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    na = ng.nodes.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT_VECTOR"; na.inputs["Name"].default_value = "o"
    val = ng.nodes.new("ShaderNodeValue"); val.outputs[0].default_value = 1.0
    sub = ng.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 1.0; ng.links.new(val.outputs[0], sub.inputs[0])
    vm = ng.nodes.new("ShaderNodeVectorMath"); vm.operation = "SCALE"
    ng.links.new(na.outputs["Attribute"], vm.inputs[0]); ng.links.new(sub.outputs[0], vm.inputs["Scale"])
    sp_ = ng.nodes.new("GeometryNodeSetPosition"); ng.links.new(gi.outputs[0], sp_.inputs["Geometry"]); ng.links.new(vm.outputs[0], sp_.inputs["Offset"])
    ng.links.new(sp_.outputs[0], go.inputs[0]); WIDTH.append(val); return ng
def ref_param(q):
    sg = np.linalg.norm(np.diff(q, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(sg)]); return L / max(L[-1], 1)
def ribbon(name, lines, width_km, hexc, lift_km=0.6, step_km=4.0, rough=0.7, draw=None):
    Vs, Fs, Ss, Os = [], [], [], []; vo = 0
    for p in lines:
        p = np.asarray(p, np.float64).reshape(-1, 2)
        if len(p) < 2: continue
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < 1000: continue
        t = np.linspace(0, L[-1], max(2, int(L[-1] / (step_km * 1000)) + 1))
        q = np.stack([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])], 1)
        tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nr = np.stack([-tg[:, 1], tg[:, 0]], 1) * width_km * 500
        z = zbu(samp(hmax, q[:, 0], q[:, 1])) + lift_km
        lft = np.c_[(q + nr) / 1000, z]; rgt = np.c_[(q - nr) / 1000, z]; k = len(q)
        Vs.append(np.concatenate([lft, rgt])); s_ = t / L[-1]; Ss.append(np.concatenate([s_, s_]))
        Os.append(np.concatenate([np.c_[nr / 1000, np.zeros(k)], np.c_[-nr / 1000, np.zeros(k)]]))
        i = np.arange(k - 1); Fs.append(np.stack([vo + i, vo + i + 1, vo + k + i + 1, vo + k + i], 1)); vo += 2 * k
    if not Vs: return None
    m_ = mat_flat(name, hexc, rough=rough); o_ = mesh_obj(name, np.concatenate(Vs), np.concatenate(Fs), m_, nverts=4)
    ao = o_.data.attributes.new("o", "FLOAT_VECTOR", "POINT"); ao.data.foreach_set("vector", np.concatenate(Os).astype(np.float32).ravel())
    o_.modifiers.new("width", "NODES").node_group = width_group()
    if draw:
        at_ = o_.data.attributes.new("s", "FLOAT", "POINT"); at_.data.foreach_set("value", np.concatenate(Ss).astype(np.float32))
        nt_ = m_.node_tree; pb = nt_.nodes["Principled BSDF"]; out_ = nt_.nodes["Material Output"]
        a_ = nt_.nodes.new("ShaderNodeAttribute"); a_.attribute_name = "s"; a_.attribute_type = "GEOMETRY"
        pv_ = nt_.nodes.new("ShaderNodeValue"); pv_.outputs[0].default_value = 0.0; PROG.setdefault(draw, []).append(pv_)
        lt_ = nt_.nodes.new("ShaderNodeMath"); lt_.operation = "LESS_THAN"
        nt_.links.new(a_.outputs["Fac"], lt_.inputs[0]); nt_.links.new(pv_.outputs[0], lt_.inputs[1])
        tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt_.nodes.new("ShaderNodeMixShader")
        nt_.links.new(lt_.outputs[0], mx_.inputs[0]); nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(pb.outputs[0], mx_.inputs[2])
        nt_.links.new(mx_.outputs[0], out_.inputs["Surface"])
        try: m_.surface_render_method = "DITHERED"
        except Exception: pass
    return o_

# ---- lines: borders, rivers, routes ----
ribbon("ACV_states", [l["xy"] for l in V.get("state_lines", [])] if V.get("state_lines") else [], 1.4, PAL["state"], lift_km=0.4)
ribbon("ACV_india_border", V["india"], 2.6, PAL["border"], lift_km=0.5)
ribbon("ACV_kar_outline", V["karnataka"], 3.4, PAL["karline"], lift_km=0.7)
RIV = SHOT.get("rivers", "major")
def riv_dir(xy_):     # draw each river from its high end (source) to its low end (mouth)
    p = np.asarray(xy_); return p if samp(h, p[0, 0], p[0, 1]) >= samp(h, p[-1, 0], p[-1, 1]) else p[::-1]
rivs = [r for r in V["rivers"] if RIV == "all" or (r["rank"] is not None and r["rank"] <= int(SHOT.get("river_rank", 6))) or r["name"] in ("Cauvery", "Kolidam")]
if SHOT.get("river_draw"):
    ribbon("ACV_rivers", [riv_dir(r["xy"]) for r in rivs], float(SHOT.get("river_w", 3.0)), PAL["water"], lift_km=0.8, draw="rivers")
else:
    ribbon("ACV_rivers", [r["xy"] for r in rivs], float(SHOT.get("river_w", 3.0)), PAL["water"], lift_km=0.8)
ROUTES = {}
if SHOT.get("rail"):
    for i, rt in enumerate(V["rail_routes"]):
        ROUTES[rt["to"]] = rt
        ribbon("ACV_rail_" + rt["to"].replace(" ", "_"), [rt["xy"]], float(SHOT.get("rail_w", 5.0)), PAL["accent"], lift_km=1.0 + 0.05 * i,
               step_km=3.0, rough=0.75, draw="rail_" + rt["to"])
# Bengaluru marker: a low terracotta disc with a white rim (tiny bevel)
bx, by = ll2xy(12.97, 77.59); bz = float(zbu(samp(hmax, bx, by))) + 1.2
for r_, hexc, zz in ((float(SHOT.get("pin_r", 14)), "#FFFFFF", 0.0), (float(SHOT.get("pin_r", 14)) * 0.72, PAL["accent"], 0.25)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r_, depth=1.2, location=(bx / 1000, by / 1000, bz + zz))
    o_ = bpy.context.active_object; o_.name = "ACV_blr_pin"; o_.data.materials.append(mat_flat("pin" + hexc, hexc, rough=0.6))
    bv = o_.modifiers.new("bevel", "BEVEL"); bv.width = 0.25; bv.segments = 2

# ---- light, sky, haze ----
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = float(os.environ.get("BLR_SUN", "3.4")); sun_d.angle = math.radians(5); sun_d.color = (1.0, 0.95, 0.88)
sun = bpy.data.objects.new("sun", sun_d); scn.collection.objects.link(sun)
el, az = math.radians(float(SHOT.get("sun_el", 40))), math.radians(float(SHOT.get("sun_az", 150)))
sun.rotation_euler = (math.pi / 2 - el, 0, -az + math.pi)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = False; sk.sun_elevation = el; sk.sun_rotation = az
sk.altitude = 2000.0; sk.aerosol_density = 1.6
bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.10
fill = nt.nodes.new("ShaderNodeBackground"); fill.inputs["Color"].default_value = (*srgb("#C9DCE8"), 1); fill.inputs["Strength"].default_value = 0.55
lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"]); nt.links.new(fill.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
outn = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(mix.outputs[0], outn.inputs["Surface"])
HZ = float(SHOT.get("haze", 0.00010))
if HZ > 0:      # thin haze slab, per km (the far edge of the map fades)
    bpy.ops.mesh.primitive_cube_add(size=1); hz = bpy.context.active_object; hz.name = "ACV_haze"
    top = float(zbu(np.percentile(h, 99.9))) + 20; hz.scale = (40000, 40000, top + 5); hz.location = (0, 0, (top - 5) / 2)
    hm_ = bpy.data.materials.new("ACV_haze"); hm_.use_nodes = True; hnt = hm_.node_tree; hnt.nodes.remove(hnt.nodes["Principled BSDF"])
    pv = hnt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*srgb(PAL["haze"]), 1); pv.inputs["Density"].default_value = HZ
    if "Emission Strength" in pv.inputs:
        pv.inputs["Emission Color"].default_value = (*srgb(PAL["haze_glow"]), 1); pv.inputs["Emission Strength"].default_value = HZ * 1.3
    hnt.links.new(pv.outputs[0], hnt.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm_)

# ---- camera + keys ----
NF = int(SHOT["frames"]); scn.frame_start, scn.frame_end = 1, NF; scn.render.fps = 24
cam = bpy.data.cameras.new("cam"); cam.clip_start = 20.0; cam.clip_end = 60000.0; cam.sensor_width = 36
camo = bpy.data.objects.new("cam", cam); scn.collection.objects.link(camo); scn.camera = camo
aim = bpy.data.objects.new("aim", None); scn.collection.objects.link(aim)
tcn = camo.constraints.new("TRACK_TO"); tcn.target = aim; tcn.track_axis = "TRACK_NEGATIVE_Z"; tcn.up_axis = "UP_Y"
def gz(x, y): return float(zbu(samp(hmax, x, y)))
for k in SHOT["cam"]:
    f = k["f"]; x, y = ll2xy(*k["cam"][:2]); camo.location = (x / 1000, y / 1000, gz(x, y) + k["cam"][2]); camo.keyframe_insert("location", frame=f)
    ax_, ay_ = ll2xy(*k["at"][:2]); aim.location = (ax_ / 1000, ay_ / 1000, gz(ax_, ay_)); aim.keyframe_insert("location", frame=f)
    if "lens" in k: cam.lens = k["lens"]; cam.keyframe_insert("lens", frame=f)
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    fcs = list(ad.action.fcurves) if hasattr(ad.action, "fcurves") else []
    if not fcs:
        try: fcs = [fc for lay in ad.action.layers for st_ in lay.strips for cb in st_.channelbags for fc in cb.fcurves]
        except Exception: fcs = []
    return fcs
def smooth(idb, kind="AUTO_CLAMPED"):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = kind
for o_ in (camo, aim, cam): smooth(o_)
def keyv(nodes, keys):
    for n_ in nodes:
        for f, v in keys: n_.outputs[0].default_value = v; n_.outputs[0].keyframe_insert("default_value", frame=f)
        smooth(n_.id_data)
DRAW = dict(SHOT.get("draw", {}))
if SHOT.get("rail") and SHOT.get("rail_speed_kmpf"):     # all trains leave together and run at one speed: longer routes arrive later
    f0 = int(SHOT.get("rail_start", 48)); sp = float(SHOT["rail_speed_kmpf"])
    for nm, rt in ROUTES.items():
        DRAW.setdefault("rail_" + nm, [[1, 0], [f0, 0], [min(NF, f0 + int(rt["km"] / sp)), 1.0]])
for nm, keys in DRAW.items():
    if nm in PROG: keyv(PROG[nm], keys)
if WIDTH and SHOT.get("line_scale"): keyv(WIDTH, SHOT["line_scale"])

# ---- track for the overlays ----
trk = {"shot": SHOT_ID, "stage": "india", "frames": NF, "fps": 24, "res": [1920, 1080], "labels": {}, "progress": {},
       "routes": {nm: {"km": rt["km"], "via": rt["via"]} for nm, rt in ROUTES.items()},
       "note": "rail routes = paths along the Natural Earth track network through the stops of the real trains (Rajdhani via Kacheguda/Nagpur/Bhopal, Sanghamitra via Vijayawada/Itarsi/Prayagraj, the Howrah/Hatia/Guwahati expresses up the east coast); show them as routes, not exact tracks"}
pts3 = {}
for p_ in V["places"]:
    x, y = ll2xy(p_["lat"], p_["lon"]); pts3[p_["name"]] = Vector((x / 1000, y / 1000, gz(x, y) + 1.5))
for n_, ll in SHOT.get("pins", {}).items():
    x, y = ll2xy(*ll[:2]); pts3[n_] = Vector((x / 1000, y / 1000, gz(x, y) + 1.5))
for n_ in pts3: trk["labels"][n_] = []
for nm in PROG: trk["progress"][nm] = []
for f in range(1, NF + 1):
    scn.frame_set(f)
    for n_, P3 in pts3.items():
        v = world_to_camera_view(scn, camo, P3); trk["labels"][n_].append([round(v.x * 1920, 2), round((1 - v.y) * 1080, 2), int(v.z > 0)])
    for nm in PROG: trk["progress"][nm].append(round(PROG[nm][0].outputs[0].default_value, 4))
FD = os.path.join(HERE, "india", "frames", SHOT_ID + os.environ.get("BLR_FSUFFIX", "")); os.makedirs(FD, exist_ok=True)
json.dump(trk, open(os.path.join(FD, "_track.json"), "w"))
print("built in", round(time.time() - T0), "s;", SHOT_ID, NF, "frames", flush=True)
if os.environ.get("BLR_SAVE") == "1": bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "india", SHOT_ID + "_shot.blend"), compress=True)
scn.render.filepath = os.path.join(FD, "f_"); scn.render.use_overwrite = False; scn.render.use_placeholder = True
# ---- neon glow on route lines (user, 2026-12-20: "metro lines, or any routes ... need some glow, like a neon glow"; motion/_kit/acv_glow.py) ----
try:
    import sys as _sg, re as _rg
    _kd = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))
    if _kd not in _sg.path: _sg.path.insert(0, _kd)
    import acv_glow as _AG
    for _m in bpy.data.materials:
        if _m.users and _rg.match(r"ACV_rail_", _m.name) and _m.use_nodes and "Principled BSDF" in _m.node_tree.nodes:
            _AG.mark(_m, tuple(_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3])
    _AG.setup(scn)
except Exception as _e:
    print("glow hook failed:", repr(_e), flush=True)
if os.environ.get("BLR_STILLS"):
    for f in [int(v) for v in os.environ["BLR_STILLS"].split(",")]:
        scn.frame_set(f); scn.render.filepath = os.path.join(FD, "still_%04d.png" % f); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("DONE", SHOT_ID, "total", round(time.time() - T0), "s", flush=True)
