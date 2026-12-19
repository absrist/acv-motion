"""Veerappan CH10: render or track one plate built by build_plate.py.

  blender -b plates/<PLATE>.blend --python render_plate.py -- <out_dir> <mode> [samples]

mode:
  all        every frame, first to last (the Mac's lane: it starts at frame 1)
  pc         the PC's lane: from the last frame backwards. It renders its own share (the last 30 % of the frames),
             then carries on into the Mac's part only while the Mac is idle (no heartbeat from the Mac's pusher
             for 20 minutes), so the plate gets done even if the Mac never starts.
  1,240,480  just those frames (test stills)
  track      no render: screen positions (1920 x 1080) of every pin, route dot and zone point for every frame,
             each flagged visible or not (in the frame and not behind a hill) -> <out_dir>/<PLATE>_track.json
Frames already on disk, frames another lane has claimed (a fresh .claim), and frames the Mac's pusher marked as
on the PC (.pc) are skipped, so lanes on two machines never render the same frame twice and a crash resumes.
Device: GPU (OptiX on the PC, Metal on the Mac) unless VEER_CPU=1.
"""
import bpy, json, math, os, sys, time, ctypes
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(bpy.data.filepath))
KID = os.path.dirname(HERE) if os.path.basename(HERE) == "plates" else HERE   # plates/ sits in the kidnap folder
for cand in (KID, os.path.dirname(os.path.abspath(__file__))):
    if os.path.exists(os.path.join(cand, "plates.py")):
        sys.path.insert(0, cand); break
import plates as PL

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0])
MODE = argv[1] if len(argv) > 1 else "all"
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
MAC_SHARE = float(os.environ.get("VEER_MAC_SHARE", "0.70"))   # 0 = the PC lane goes on down until it meets the Mac's frames
scn = bpy.context.scene
PLATE = scn.get("acv_plate") or os.path.splitext(os.path.basename(bpy.data.filepath))[0]
NF = scn.frame_end
os.makedirs(OUT, exist_ok=True)

# ---------------- track mode ----------------
if MODE == "track":
    from bpy_extras.object_utils import world_to_camera_view
    terrain = bpy.data.objects["ACV_terrain"]; camo = scn.camera
    RW, RH = 1920, 1080

    def ground(x, y):
        ok, loc, *_ = terrain.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
        return loc.z if ok else 0.0

    def at_ll(lat, lon, lift=0.002):
        x, y = PL.model_xy(lat, lon); return Vector((x, y, ground(x, y) + lift))

    def sample_ll(path, step_m):
        out = []
        for (la0, lo0), (la1, lo1) in zip(path[:-1], path[1:]):
            dkm = math.hypot((lo1 - lo0) * PL.G["mx"], (la1 - la0) * PL.G["my"]); k = max(1, int(dkm / step_m))
            out += [(la0 + (la1 - la0) * i / k, lo0 + (lo1 - lo0) * i / k) for i in range(k)]
        return out + [path[-1]]

    pins = {k: at_ll(*v) for k, v in PL.PINS.items()}
    routes = {k: [at_ll(*q) for q in sample_ll(v, 60.0)] for k, v in PL.ROUTES.items()}    # a point every 60 m
    zone = []
    for ring in PL._vec["zone"]:
        pts = []
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            k = max(1, int(math.hypot(x1 - x0, y1 - y0) / 250))
            for i in range(k):
                x = (x0 + (x1 - x0) * i / k) * PL.S; y = (y0 + (y1 - y0) * i / k) * PL.S
                pts.append(Vector((x, y, ground(x, y) + 0.002)))
        zone.append(pts)

    def scr(p3, campos):
        v = world_to_camera_view(scn, camo, p3)
        d = p3 - campos; ok, *_ = terrain.ray_cast(campos, d.normalized(), distance=d.length - 0.004)
        vis = int(v.z > 0 and not ok and -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05)
        return [round(v.x * RW, 1), round((1 - v.y) * RH, 1), vis]

    tr = {"plate": PLATE, "frames": NF, "res": [RW, RH], "route_step_m": 60.0,
          "pins": {k: [] for k in pins}, "routes": {k: [] for k in routes}, "zone": [[] for _ in zone]}
    for f in range(1, NF + 1):
        scn.frame_set(f); cp = camo.matrix_world.translation.copy()
        for k, p in pins.items(): tr["pins"][k].append(scr(p, cp))
        for k, ps in routes.items(): tr["routes"][k].append([scr(p, cp) for p in ps])
        for i, ps in enumerate(zone): tr["zone"][i].append([scr(p, cp) for p in ps])
    json.dump(tr, open(os.path.join(OUT, PLATE + "_track.json"), "w"), separators=(",", ":"))
    print("TRACK DONE", PLATE, NF, "frames", flush=True)
    sys.exit(0)

# ---------------- image paths ----------------
# a .blend built on the PC keeps its images' S:/ACViO paths (the land v2 HDRI sky); on the Mac the same files sit under
# ~/ACViO (acvio_pull.sh), so point every missing image there before rendering
for im in bpy.data.images:
    fp = bpy.path.abspath(im.filepath) if im.source == "FILE" else ""
    if fp and not os.path.exists(fp):
        norm = fp.replace("\\", "/"); i = norm.find("ACViO/")
        alt = os.path.join(os.path.expanduser("~/ACViO"), norm[i + 6:]) if i >= 0 else ""
        if alt and os.path.exists(alt):
            im.filepath = alt; im.reload(); print("image path ->", alt, flush=True)
        else:
            print("MISSING IMAGE", fp, flush=True)

# ---------------- render settings ----------------
c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True
scn.render.use_persistent_data = True
if os.environ.get("VEER_CPU") == "1":
    c.device = "CPU"; c.denoiser = "OPENIMAGEDENOISE"
else:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    kind = "METAL" if sys.platform == "darwin" else "OPTIX"
    prefs.compute_device_type = kind; prefs.get_devices()
    for dv in prefs.devices: dv.use = dv.type == kind
    c.device = "GPU"; c.denoiser = "OPENIMAGEDENOISE"
    if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = True
scn.render.resolution_x = 1920; scn.render.resolution_y = 1080; scn.render.resolution_percentage = 100
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"

SPLIT = int(round(NF * MAC_SHARE))          # frames 1..SPLIT are the Mac's share, SPLIT+1..NF the PC's
if MODE == "all":
    frames = list(range(1, NF + 1))
elif MODE == "pc":
    frames = list(range(NF, 0, -1))
else:
    frames = [int(x) for x in MODE.split(",")]
HEART = os.path.join(os.path.dirname(os.path.abspath(OUT)), "..", "MAC_HEARTBEAT.txt")


class _MS(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def commit_free_gb():
    if sys.platform != "win32":
        return 99.0
    m = _MS(); m.dwLength = ctypes.sizeof(_MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2**30


def mac_active():
    """the Mac's pusher touches MAC_HEARTBEAT.txt (next to the plate folders) every minute while it works."""
    for h in (HEART, os.path.join(os.path.dirname(os.path.abspath(OUT)), "MAC_HEARTBEAT.txt")):
        if os.path.exists(h) and time.time() - os.path.getmtime(h) < 20 * 60:
            return True
    return False


n_done = 0
for f in frames:
    if MODE == "pc" and f <= SPLIT and mac_active():
        print("PC share done; the Mac is working on the rest of", PLATE, flush=True); break
    path = os.path.join(OUT, f"f_{f:04d}.png"); claim = path + ".claim"
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    if os.path.exists(path + ".pc"):
        continue
    if os.path.exists(claim) and time.time() - os.path.getmtime(claim) < 900:
        continue
    try:
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.close(fd)
    except FileExistsError:
        if time.time() - os.path.getmtime(claim) < 900:
            continue
        os.utime(claim)
    while commit_free_gb() < 1.5:
        print("low memory, waiting", flush=True); time.sleep(30)
    t0 = time.time()
    scn.frame_set(f); scn.render.filepath = path
    bpy.ops.render.render(write_still=True)
    try: os.remove(claim)
    except OSError: pass
    n_done += 1
    print("FRAME", PLATE, f, round(time.time() - t0, 1), "s", flush=True)
print("LANE DONE", PLATE, MODE, n_done, "frames", flush=True)
