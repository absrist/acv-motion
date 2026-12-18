"""Veerappan film: animated shots on the clay forest model (veer_clay_forest_v1.blend).

  blender -b veer_clay_forest_v1.blend --python shots.py -- <SHOT> <out_dir> [samples] [scale%] [frames]

SHOT is a key of SHOTS below. frames: "all" (default) or a comma list like "1,144,288" for test stills.
Frames already on disk are skipped, so a crashed render resumes where it stopped.
Device: GPU (OptiX) unless env VEER_CPU=1.
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
SHOT = argv[0]
OUT = argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
SCALE = int(argv[3]) if len(argv) > 3 else 100
FRAMES = argv[4] if len(argv) > 4 else "all"
S = 1 / 5000.0

scn = bpy.context.scene
vec = json.load(open(os.path.join(HERE, "data", "vectors.json")))
P = {p["name"]: Vector((p["x"] * S, p["y"] * S, 0)) for p in vec["places"]}
terrain = bpy.data.objects["ACV_terrain"]


def ground(x, y):
    """terrain height under model x, y (ray down on the terrain only)."""
    ok, loc, nrm, idx = terrain.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0


def at(name, dx=0.0, dy=0.0, dz=0.0):
    p = P[name]
    return Vector((p.x + dx, p.y + dy, ground(p.x + dx, p.y + dy) + dz))


gop = at("Gopinatham"); hog = at("Hogenakkal")
d = (hog - gop); d.z = 0; d.normalize()          # down the gorge, Gopinatham -> Hogenakkal
side = Vector((-d.y, d.x, 0))                    # to the left of that line


# ---------------- the Kaveri as a smooth path (longest OSM river line) ----------------
def _dmin(r, q):
    a = np.array(r, float) * S; return float(np.min(np.linalg.norm(a - np.array(q[:2]), axis=1)))
riv = min(vec["rivers"], key=lambda r: _dmin(r, gop) + _dmin(r, hog))   # the Kaveri between the two
rp = np.array(riv, float) * S
seg = np.linalg.norm(np.diff(rp, axis=0), axis=1); arc = np.concatenate([[0], np.cumsum(seg)])
if np.linalg.norm(rp[0] - np.array(gop[:2])) > np.linalg.norm(rp[-1] - np.array(gop[:2])):
    pass
s_gop = arc[np.argmin(np.linalg.norm(rp - np.array(gop[:2]), axis=1))]
s_hog = arc[np.argmin(np.linalg.norm(rp - np.array(hog[:2]), axis=1))]
SGN = 1.0 if s_hog > s_gop else -1.0


def river_at(s, smooth=0.25):
    """point and smoothed downstream direction (toward Hogenakkal) at arc length s."""
    def pt(t):
        t = float(np.clip(t, 0, arc[-1])); i = int(np.clip(np.searchsorted(arc, t) - 1, 0, len(rp) - 2))
        f = (t - arc[i]) / max(seg[i], 1e-9); return rp[i] * (1 - f) + rp[i + 1] * f
    p0 = pt(s); a = pt(s - SGN * smooth); b = pt(s + SGN * smooth)
    tg = Vector((*(b - a), 0)); tg.normalize()
    return Vector((p0[0], p0[1], ground(p0[0], p0[1]))), tg


# ---------------- detail pass on the clay: real field patchwork (plots, bunds, furrows) ----------------
def detail_fields():
    m = bpy.data.materials["ACV_clay"]; nt = m.node_tree; N = nt.nodes; L = nt.links
    if "ACV_plots" in N:
        return
    target = None
    for n in N:  # the field colour feeds mix1's B input; find mix1 by its A colour (forest floor)
        if n.type == "MIX" and abs(n.inputs[6].default_value[0] - 0.47) < 1e-3 and abs(n.inputs[6].default_value[1] - 0.48) < 1e-3:
            target = n
    tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi"); vor.name = "ACV_plots"; vor.inputs["Scale"].default_value = 95
    vor.feature = "F1"; vor.inputs["Randomness"].default_value = 0.85
    L.new(tc.outputs["Object"], vor.inputs["Vector"])
    edge = N.new("ShaderNodeTexVoronoi"); edge.feature = "DISTANCE_TO_EDGE"; edge.inputs["Scale"].default_value = 95
    edge.inputs["Randomness"].default_value = 0.85; L.new(tc.outputs["Object"], edge.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    cols = [(0.0, (0.47, 0.31, 0.20)),   # red-brown ploughed soil (Chamarajanagar red earth)
            (0.22, (0.66, 0.58, 0.38)),  # dry yellow grass
            (0.42, (0.36, 0.42, 0.20)),  # green crop (ragi, maize)
            (0.58, (0.72, 0.66, 0.53)),  # pale fallow
            (0.78, (0.56, 0.45, 0.31)),  # tilled brown
            (0.90, (0.44, 0.47, 0.27))]  # young crop
    cr.elements[0].position, cr.elements[0].color = cols[0][0], (*cols[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = cols[-1][0], (*cols[-1][1], 1)
    for pos_, c in cols[1:-1]:
        e = cr.elements.new(pos_); e.color = (*c, 1)
    vs = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], vs.inputs["Color"]); L.new(vs.outputs[0], ramp.inputs["Fac"])
    # furrows: fine bands, direction varies per plot
    wave = N.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 1400; wave.inputs["Distortion"].default_value = 1.5
    wave.wave_profile = "SIN"; L.new(tc.outputs["Object"], wave.inputs["Vector"])
    fur = N.new("ShaderNodeMix"); fur.data_type = "RGBA"; fur.blend_type = "MULTIPLY"
    fur.inputs[0].default_value = 0.0; fur.inputs[7].default_value = (0.86, 0.84, 0.80, 1)
    fmr = N.new("ShaderNodeMapRange"); fmr.inputs["To Min"].default_value = 0.0; fmr.inputs["To Max"].default_value = 0.55
    L.new(wave.outputs["Fac"], fmr.inputs["Value"]); L.new(fmr.outputs["Result"], fur.inputs[0])
    L.new(ramp.outputs["Color"], fur.inputs[6])
    # bunds: thin darker lines along the plot edges
    bmr = N.new("ShaderNodeMapRange"); bmr.inputs["From Min"].default_value = 0.0; bmr.inputs["From Max"].default_value = 0.035
    bmr.inputs["To Min"].default_value = 1.0; bmr.inputs["To Max"].default_value = 0.0
    L.new(edge.outputs["Distance"], bmr.inputs["Value"])
    bund = N.new("ShaderNodeMix"); bund.data_type = "RGBA"; bund.inputs[7].default_value = (0.34, 0.30, 0.22, 1)
    L.new(fur.outputs[2], bund.inputs[6]); L.new(bmr.outputs["Result"], bund.inputs[0])
    L.new(bund.outputs[2], target.inputs[7])
    # bunds also raise the surface a hair (relief you can see in raking light)
    print("detail pass: field plots on")


def np_round(t):
    return t

detail_fields()

# ---------------- shots ----------------
# keys: (frame, camera position, look-at point, focus point or None = look-at)
# all moves are eased (Bezier, auto-clamped); 24 fps
SHOTS = {
    # 12 s: the whole forest from high up, a slow descending push toward Gopinatham
    "CH01_S02_forest_push": dict(
        light="day", lens=35, fstop=6.0, frames=288,
        keys=[(1, Vector((-0.339, -0.801, 4.25)), Vector((-0.185, 0.187, 0.20)), None),
              (288, gop - d * 1.55 - side * 0.35 + Vector((0, 0, 2.10)), gop + d * 0.20, gop)]),  # v2 (2026-12-18, Mac): look point 0.45 -> 0.20 so the model's far edge stays out of the top-left corner
    # 5 s: hold on the forest, then a fast zoom down to Gopinatham (the particulars), then settle
    "CH01_S03_zoom_gopinatham": dict(
        light="day", lens=35, fstop=4.0, frames=120,
        keys=[(1, Vector((-0.339, -0.801, 4.25)), Vector((-0.185, 0.187, 0.20)), None),
              (22, Vector((-0.336, -0.792, 4.21)), Vector((-0.185, 0.187, 0.20)), None),
              (78, gop - d * 0.62 - side * 0.12 + Vector((0, 0, 0.62)), gop + d * 0.14, gop),
              (120, gop - d * 0.58 - side * 0.10 + Vector((0, 0, 0.58)), gop + d * 0.14, gop)],
        fstop_keys=[(1, 6.0), (60, 3.0), (90, 1.6)]),
    # 12 s: golden hour, low over the trees, trucking down the Kaveri gorge toward Hogenakkal
    "CH01_S04_gorge_golden": dict(
        light="golden", lens=40, fstop=2.6, frames=288,
        river=dict(s0=s_gop + SGN * 0.15, s1=s_gop + SGN * 0.95, back=0.50, up=0.56, off=0.16, ahead=0.22)),
    # 10 s: night, moonlight and lamp light in the village, a slow 25 degree orbit around Gopinatham
    "CH01_S05_gopinatham_night": dict(
        light="night", lens=45, fstop=2.0, frames=240, orbit=dict(center=gop, radius=0.95, height=0.62,
                                                                 a0=-0.30, a1=0.14, look=gop + d * 0.10)),
}
sh = SHOTS[SHOT]

# ---------------- lighting variants ----------------
sun = bpy.data.objects["ACV_sun"]
world = scn.world; bg = world.node_tree.nodes["Background"]
house = bpy.data.materials["ACV_house"]


def set_house_glow(strength):
    nt = house.node_tree; N = nt.nodes
    b = N["Principled BSDF"]
    if "ACV_glow" not in N:
        oi = N.new("ShaderNodeObjectInfo"); oi.name = "ACV_oi"
        gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.72; gt.name = "ACV_glow"
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.name = "ACV_glow_amt"
        nt.links.new(oi.outputs["Random"], gt.inputs[0]); nt.links.new(gt.outputs[0], mu.inputs[0])
        nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.22, 1)
    N["ACV_glow_amt"].inputs[1].default_value = strength


if sh["light"] == "day":
    pass  # the locked Look V1 light: sun 3.6 at 56/-118, cool fill 0.55
elif sh["light"] == "golden":
    sun.data.energy = 4.2; sun.data.color = (1.0, 0.74, 0.50); sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(76), 0, math.radians(-96))   # low sun (14 deg), raking across the gorge
    bg.inputs["Color"].default_value = (0.36, 0.40, 0.50, 1); bg.inputs["Strength"].default_value = 0.42
elif sh["light"] == "night":
    sun.data.energy = 0.55; sun.data.color = (0.62, 0.74, 1.0); sun.data.angle = math.radians(1.2)
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))  # moon, high, from the south
    sun.visible_glossy = False  # v2 (2026-12-18, Mac): the moon is not mirrored, so the lake doesn't flare white during the orbit (Cycles ignores specular_factor)
    bg.inputs["Color"].default_value = (0.10, 0.14, 0.26, 1); bg.inputs["Strength"].default_value = 0.035
    set_house_glow(3.0)
    # pools of warm lamp light on the clay around each village (LEMMiNO-style night: dark model, small warm pools)
    for p in vec["places"]:
        for k in range(3 if p["kind"] == "village" else 1):
            ang = k * 2.1
            x = p["x"] * S + math.cos(ang) * 0.012 * k; y = p["y"] * S + math.sin(ang) * 0.012 * k
            li = bpy.data.lights.new(f"lamp_{p['name']}_{k}", "POINT")
            li.energy = 0.02 if p["kind"] == "village" else 0.012; li.color = (1.0, 0.58, 0.26)
            li.shadow_soft_size = 0.004
            ob = bpy.data.objects.new(li.name, li); scn.collection.objects.link(ob)
            ob.location = (x, y, ground(x, y) + 0.010)

# ---------------- camera animation ----------------
camo = bpy.data.objects["ACV_cam"]; cam = camo.data
cam.lens = sh["lens"]; cam.dof.use_dof = True; cam.dof.aperture_fstop = sh["fstop"]
camo.constraints.clear(); camo.animation_data_clear()
tgt = bpy.data.objects.get("ACV_look") or bpy.data.objects.new("ACV_look", None)
if tgt.name not in scn.collection.objects: scn.collection.objects.link(tgt)
foc = bpy.data.objects["ACV_focus"]; cam.dof.focus_object = foc
for o in (tgt, foc): o.animation_data_clear()
tc = camo.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"

if "orbit" in sh:
    o = sh["orbit"]; n = sh["frames"]
    for f in range(1, n + 1, 6):
        t = (f - 1) / (n - 1); t = t * t * (3 - 2 * t)  # smoothstep
        a = o["a0"] + (o["a1"] - o["a0"]) * t
        base = math.atan2(-d.y, -d.x)  # start behind Gopinatham, looking down the gorge
        pos = o["center"] + Vector((math.cos(base + a) * o["radius"], math.sin(base + a) * o["radius"], o["height"]))
        camo.location = pos; camo.keyframe_insert("location", frame=f)
    tgt.location = o["look"]; tgt.keyframe_insert("location", frame=1)
    foc.location = o["center"]; foc.keyframe_insert("location", frame=1)
elif "river" in sh:
    r = sh["river"]; n = sh["frames"]
    for f in range(1, n + 1, 8):
        t = (f - 1) / (n - 1); t = t * t * (3 - 2 * t)
        sc = r["s0"] + (r["s1"] - r["s0"]) * t
        p, tg = river_at(sc); sd = Vector((-tg.y, tg.x, 0))
        camo.location = p - tg * r["back"] + sd * r["off"] + Vector((0, 0, r["up"])); camo.keyframe_insert("location", frame=f)
        q, _ = river_at(sc + SGN * r["ahead"]); tgt.location = q; tgt.keyframe_insert("location", frame=f)
        foc.location = q; foc.keyframe_insert("location", frame=f)
else:
    for f, pos, look, focus in sh["keys"]:
        camo.location = pos; camo.keyframe_insert("location", frame=f)
        tgt.location = look; tgt.keyframe_insert("location", frame=f)
        foc.location = focus if focus is not None else look; foc.keyframe_insert("location", frame=f)
for f, v in sh.get("fstop_keys", []):
    cam.dof.aperture_fstop = v; cam.dof.keyframe_insert("aperture_fstop", frame=f)
for ob in (camo, tgt, foc, cam):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

scn.frame_start = 1; scn.frame_end = sh["frames"]; scn.render.fps = 24

# ---------------- render settings ----------------
scn.render.engine = "CYCLES"
c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2
c.transparent_max_bounces = 4; c.volume_bounces = 0
scn.render.use_persistent_data = True
if os.environ.get("VEER_CPU") == "1":
    c.device = "CPU"; c.denoiser = "OPENIMAGEDENOISE"
else:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind = "METAL" if sys.platform == "darwin" else "OPTIX"  # Mac: M5 Pro GPU via Metal
    prefs.compute_device_type = kind; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind
    c.device = "GPU"; c.denoiser = "OPENIMAGEDENOISE"
    if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = True
    # VEER_CPU_DENOISE=1 (2026-12-19, Mac): the rich-day scene (veer_rich_day_v1.blend, 4.6 M trees) came out as a
    # corrupt frame (squashed, repeated band on flat grey) twice at 1920x1080 with Metal GPU denoising; CPU denoising
    # was clean and only ~1 s slower. Use it for the rich-day renders.
    if os.environ.get("VEER_CPU_DENOISE") == "1" and hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = False
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = SCALE
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
os.makedirs(OUT, exist_ok=True)


# ---------------- track mode: screen positions of the labelled places for every frame (no render) ----------------
if FRAMES == "track":
    from bpy_extras.object_utils import world_to_camera_view
    RW, RH = 1920, 1080
    scn.render.resolution_percentage = 100
    anchors = {n: at(n) for n in P}
    s_mid = s_gop + SGN * 0.55
    for k, sc in (("Kaveri_a", s_gop + SGN * 0.25), ("Kaveri_b", s_gop + SGN * 0.55), ("Kaveri_c", s_gop + SGN * 0.95),
                  ("Kaveri_d", s_gop + SGN * 1.30)):
        anchors[k] = river_at(sc)[0]
    # state names: points on each side of the Kaveri (it is the border here), 1.1 units off the river
    pm, tg = river_at(s_gop + SGN * 0.55); sd = Vector((-tg.y, tg.x, 0))
    for nm, sg in (("side_left", 1), ("side_right", -1)):
        q = pm + sd * (1.1 * sg); anchors[nm] = Vector((q.x, q.y, ground(q.x, q.y)))
    # which side is Karnataka: the side Gopinatham is on
    gl = (gop - pm).dot(sd) > 0
    anchors["KARNATAKA"] = anchors.pop("side_left" if gl else "side_right")
    anchors["TAMIL NADU"] = anchors.pop("side_right" if gl else "side_left")
    if os.environ.get("VEER_TRACK_GRID"):
        # 2026-12-19: a grid of ground points every VEER_TRACK_GRID units (default 0.1 = 500 m) over the terrain, for
        # overlays that must sit on the ground (clouds); written to <SHOT>_grid_track.json, the label track is untouched
        step = float(os.environ.get("VEER_TRACK_GRID") or 0.1)
        bb = [terrain.matrix_world @ Vector(c) for c in terrain.bound_box]
        x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
        pts = [Vector((x, y, ground(x, y))) for x in np.arange(x0 + step / 2, x1, step) for y in np.arange(y0 + step / 2, y1, step)]
        grid = []
        for f in range(1, sh["frames"] + 1):
            scn.frame_set(f); fr = []
            for v in pts:
                c = world_to_camera_view(scn, camo, v)
                fr.append([round(c.x * RW, 1), round((1 - c.y) * RH, 1), int(c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1)] if c.z > 0
                          else [-99999.0, -99999.0, 0])
            grid.append(fr)
        os.makedirs(OUT, exist_ok=True)
        json.dump({"shot": SHOT, "frames": sh["frames"], "step": step, "grid": grid}, open(os.path.join(OUT, SHOT + "_grid_track.json"), "w"))
        print("GRID TRACK DONE", SHOT, len(pts), "points", flush=True)
        sys.exit(0)
    out = {"shot": SHOT, "frames": sh["frames"], "pos": {}}
    for f in range(1, sh["frames"] + 1):
        scn.frame_set(f); fr = {}
        for n, v in anchors.items():
            c = world_to_camera_view(scn, camo, v)
            fr[n] = [round(c.x * RW, 1), round((1 - c.y) * RH, 1), int(c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1)]
        out["pos"][f] = fr
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, SHOT + "_track.json"), "w"))
    print("TRACK DONE", SHOT, flush=True)
    sys.exit(0)

if FRAMES == "all":
    frames = range(1, sh["frames"] + 1)
elif FRAMES == "rev":  # PC share: from the last frame backwards, so the Mac (going forwards) meets it in the middle
    frames = range(sh["frames"], 0, -1)
else:
    frames = [int(x) for x in FRAMES.split(",")]
if os.environ.get("VEER_REVERSE") == "1":  # Mac lane: from the end backwards
    frames = list(frames)[::-1]
STOP_FLAG = os.path.join(OUT, "STOP_PC.flag")  # the Mac creates this over SSH when it takes over the shot
import time, ctypes


class _MS(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def commit_free_gb():
    if sys.platform != "win32":
        return 99.0  # the memory guard is only needed on the PC
    m = _MS(); m.dwLength = ctypes.sizeof(_MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2**30


for f in frames:
    if sys.platform == "win32" and os.path.exists(STOP_FLAG):
        print("STOP flag from the Mac, handing over", flush=True); break
    path = os.path.join(OUT, f"f_{f:04d}.png")
    claim = path + ".claim"
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    if os.path.exists(path + ".pc"):  # Mac pusher: the PC already has this frame
        continue
    if os.path.exists(claim) and time.time() - os.path.getmtime(claim) < 900:
        continue  # another render lane is on this frame
    try:
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.close(fd)
    except FileExistsError:
        if time.time() - os.path.getmtime(claim) < 900:
            continue
        os.utime(claim)
    while commit_free_gb() < 1.5:  # leave room for ComfyUI on the same PC
        print("low memory, waiting", flush=True); time.sleep(30)
    scn.frame_set(f)
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)
    try: os.remove(claim)
    except OSError: pass
    print("FRAME", f, flush=True)
print("SHOT DONE", SHOT, flush=True)
