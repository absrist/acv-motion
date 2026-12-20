"""Veerappan Chapter I, shot I-04: the 200 km night drive, Gajanur to Bengaluru, 30-31 July 2000 (Mac, 2026-12-20).

Plate only (Blender): a night clay terrain of south Karnataka, towns as low white blocks with amber lights (Frame Rules
2026-12-19: "towns read as structure and lights, not dots"), lit by a dim teal moon. The route draw-on (neon red,
people's movement, PC's "final" theme) and the box-card names (major names only) go on top in HyperFrames from the
track file, as in the CH10 comps. Route = OSRM on OSM roads through the towns Google's route takes (checked against
Google Maps 2026-12-20: 197 km via NH 948 + NH 275; ours 202 km; 01 Research/Images/Google Maps checks 2026-12-20).
Terrain: AWS Terrarium elevation tiles, zoom 10 (data/terrarium10). 1 Blender unit = 1 km.

  Blender -b --python build_nightmap_v1.py -- <out.blend>
  Blender -b <out.blend> --python build_nightmap_v1.py -- track <out_dir>     (screen tracks, no render)
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CLAT, CLON = 12.40, 77.25
MX, MY = 111.320 * math.cos(math.radians(CLAT)), 110.574
EXAG = 2.5                                                     # vertical exaggeration (heights in km x 2.5)
LON0, LON1, LAT0, LAT1 = 76.52, 78.12, 11.52, 13.70
STEP = 0.4                                                     # km between terrain vertices
FPS, NF = 24, 264                                              # 11 s

def xy(lat, lon): return ((lon - CLON) * MX, (lat - CLAT) * MY)

TOWNS = {   # name: (lat, lon, radius km, blocks, lights, major name on screen)
    "Gajanur": (11.76402, 76.99564, 0.5, 40, 30, True),
    "Chamarajanagar": (11.9261, 76.9398, 1.9, 380, 420, True),
    "Yelandur": (12.0603, 77.0307, 0.9, 110, 110, False),
    "Kollegal": (12.1536, 77.1036, 1.7, 300, 330, False),
    "Malavalli": (12.3855, 77.0583, 1.5, 260, 280, True),
    "Maddur": (12.5843, 77.0447, 1.5, 260, 280, True),
    "Channapatna": (12.6518, 77.2089, 1.7, 300, 320, False),
    "Ramanagara": (12.7209, 77.2827, 2.0, 360, 400, True),
    "Mandya": (12.5218, 76.8958, 2.4, 500, 520, False),
    "Mysuru": (12.2958, 76.6394, 5.5, 1600, 2000, False),
    "Nanjangud": (12.1176, 76.6830, 1.6, 260, 280, False),
    "T. Narasipura": (12.2105, 76.9010, 1.0, 140, 140, False),
    "Kanakapura": (12.5462, 77.4200, 1.8, 320, 340, False),
    "Bidadi": (12.7975, 77.3910, 1.2, 180, 200, False),
    "Halaguru": (12.4128, 77.1966, 0.7, 70, 70, False),
    "Bengaluru": (12.9716, 77.5946, 11.0, 9000, 16000, True),
}

BLR_SUBS = [  # lat, lon, radius km, weight: the older centres of Bengaluru around 2000
    (12.9767, 77.5713, 4.0, 1.0), (12.9250, 77.5938, 3.5, 0.95), (13.0030, 77.5700, 3.0, 0.95), (12.9784, 77.6408, 3.0, 0.9),
    (13.0300, 77.5300, 3.2, 0.8), (12.9600, 77.6700, 2.5, 0.75), (12.8450, 77.6600, 1.6, 0.6), (12.9250, 77.5460, 3.0, 0.85),
    (13.0350, 77.5970, 2.4, 0.7), (13.0070, 77.6950, 2.0, 0.6), (12.9100, 77.4800, 1.4, 0.5), (13.1000, 77.5960, 1.8, 0.55)]

# ---------------- terrain from Terrarium tiles ----------------
def load_dem():
    import numpy as np
    tl = [f for f in os.listdir(os.path.join(DATA, "terrarium10")) if f.endswith(".png")]
    xs = sorted({int(f.split("_")[1]) for f in tl}); ys = sorted({int(f.split("_")[2][:-4]) for f in tl})
    mos = np.zeros(((ys[-1] - ys[0] + 1) * 256, (xs[-1] - xs[0] + 1) * 256), np.float32)
    for x in xs:
        for y in ys:
            im = bpy.data.images.load(os.path.join(DATA, "terrarium10", f"10_{x}_{y}.png")); im.colorspace_settings.name = "Non-Color"
            a = np.round(np.array(im.pixels[:], np.float32).reshape(256, 256, 4)[::-1] * 255.0); bpy.data.images.remove(im)
            mos[(y - ys[0]) * 256:(y - ys[0] + 1) * 256, (x - xs[0]) * 256:(x - xs[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    n = 2 ** 10
    def px(lat, lon):
        return ((lon + 180) / 360 * n - xs[0]) * 256, ((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - ys[0]) * 256
    def h(lat, lon):
        u, v = px(lat, lon); i, j = int(v), int(u); fu, fv = u - j, v - i
        return float(mos[i, j] * (1 - fu) * (1 - fv) + mos[i, j + 1] * fu * (1 - fv) + mos[i + 1, j] * (1 - fu) * fv + mos[i + 1, j + 1] * fu * fv)
    return h


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    scn = bpy.context.scene
    H = load_dem()
    x0, y0 = xy(LAT0, LON0); x1, y1 = xy(LAT1, LON1)
    nx, ny = int((x1 - x0) / STEP) + 1, int((y1 - y0) / STEP) + 1
    base = 600.0                                               # metres: the plateau floor sits near z 0
    verts = []
    for j in range(ny):
        for i in range(nx):
            X, Y = x0 + i * STEP, y0 + j * STEP
            lat, lon = CLAT + Y / MY, CLON + X / MX
            verts.append((X, Y, max(-0.3, (H(lat, lon) - base) / 1000.0 * EXAG)))
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new("ACV_terrain"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    ter = bpy.data.objects.new("ACV_terrain", me); scn.collection.objects.link(ter)
    json.dump({"nx": nx, "ny": ny, "x0": x0, "y0": y0, "step": STEP}, open(os.path.join(DATA, "i04_grid.json"), "w"))

    def lin(h): c = [int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)

    # clay: shades of white/grey only; slope and a fine noise give the low-poly paper-clay texture
    m = bpy.data.materials.new("ACV_night_clay"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85; b.inputs["Specular IOR Level"].default_value = 0.25
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*lin("#858984"), 1); mx.inputs["B"].default_value = (*lin("#E5E3DC"), 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.80; mr.inputs["From Max"].default_value = 1.0
    L.new(sep.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs["Result"], mx.inputs["Factor"])
    mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs["Factor"].default_value = 0.25
    L.new(mx.outputs["Result"], mx2.inputs["A"]); L.new(nz.outputs["Color"], mx2.inputs["B"])
    cdat = N.new("ShaderNodeCameraData"); far = N.new("ShaderNodeMapRange")          # far land sinks into the night: no map edge
    far.inputs["From Min"].default_value = 30.0; far.inputs["From Max"].default_value = 120.0
    far.inputs["To Min"].default_value = 1.0; far.inputs["To Max"].default_value = 0.0
    L.new(cdat.outputs["View Z Depth"], far.inputs["Value"])
    mx3 = N.new("ShaderNodeMix"); mx3.data_type = "RGBA"; mx3.inputs["A"].default_value = (*lin("#111917"), 1)
    L.new(far.outputs["Result"], mx3.inputs["Factor"]); L.new(mx2.outputs["Result"], mx3.inputs["B"]); L.new(mx3.outputs["Result"], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    ter.data.materials.append(m)

    def ground(x, y):
        i = min(nx - 2, max(0, int((x - x0) / STEP))); j = min(ny - 2, max(0, int((y - y0) / STEP)))
        return verts[j * nx + i][2]

    white = bpy.data.materials.new("ACV_town_white"); white.use_nodes = True
    wb = white.node_tree.nodes["Principled BSDF"]; wb.inputs["Base Color"].default_value = (*lin("#F2F0E9"), 1); wb.inputs["Roughness"].default_value = 0.6
    lamp = bpy.data.materials.new("ACV_town_lamp"); lamp.use_nodes = True; LN = lamp.node_tree.nodes
    LN.remove(LN["Principled BSDF"]); e = LN.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*lin("#F4A340"), 1)
    e.inputs["Strength"].default_value = 60.0; lamp.node_tree.links.new(e.outputs[0], LN["Material Output"].inputs["Surface"])
    rnd = random.Random(7)
    for name, (lat, lon, rad, nb, nl, _) in TOWNS.items():
        cx, cy = xy(lat, lon)
        bm = bmesh.new(); bl = bmesh.new()
        sp = 0.16 if name != "Bengaluru" else 0.42                       # street spacing (km)
        ang = rnd.uniform(0, math.pi / 2); ca, sa = math.cos(ang), math.sin(ang)
        if name == "Bengaluru":                                 # 2000-era city: several older centres, not one round cloud
            subs = [(xy(la_, lo_), r_ , w_) for (la_, lo_, r_, w_) in BLR_SUBS]
            def dens_w(x, y): return max(w_ * math.exp(-(math.hypot(x - p_[0], y - p_[1]) / r_) ** 2) for p_, r_, w_ in subs)
        else:
            def dens_w(x, y, cx=cx, cy=cy, rad=rad): return math.exp(-(math.hypot(x - cx, y - cy) / (rad * 0.62)) ** 2)
        dens = None
        lights, blocks = [], []
        n = int(rad * 1.6 / sp) + 1
        for g in range(-n, n + 1):                             # grid streets in both directions, lights every ~45-70 m
            for t in [q * 0.055 for q in range(-int(rad * 1.6 / 0.055), int(rad * 1.6 / 0.055))]:
                for (u, v) in ((g * sp, t), (t, g * sp)):
                    x_, y_ = cx + u * ca - v * sa, cy + u * sa + v * ca
                    if rnd.random() < dens_w(x_, y_) * 0.55: lights.append((x_, y_))
        if name == "Bengaluru":                                 # real main roads out of the city (OSRM on OSM, 2026-12-20)
            for geo in json.load(open(os.path.join(DATA, "i04_blr_arterials.json"))).values():
                acc, prev = 0.0, None
                for lo_, la_ in geo:
                    x_, y_ = xy(la_, lo_)
                    if prev is not None:
                        seg = math.hypot(x_ - prev[0], y_ - prev[1]); acc += seg
                        k_ = max(1, int(seg / 0.045))
                        for q in range(k_):
                            px_, py_ = prev[0] + (x_ - prev[0]) * q / k_, prev[1] + (y_ - prev[1]) * q / k_
                            rr = math.hypot(px_ - cx, py_ - cy)
                            if rr < rad * 2.0 and rnd.random() < 0.8 * math.exp(-rr / (rad * 0.9)) + 0.1: lights.append((px_, py_))
                    prev = (x_, y_)
        else:
            for a in range(5):                                  # short main roads out of a small town
                th = a * 2 * math.pi / 5 + rnd.uniform(-0.3, 0.3); bend = rnd.uniform(-0.3, 0.3)
                for q in range(int(rad * 1.3 / 0.04)):
                    r = q * 0.04; t2 = th + bend * r / rad
                    if rnd.random() < 0.75 * math.exp(-r / (rad * 0.8)) + 0.05: lights.append((cx + r * math.cos(t2), cy + r * math.sin(t2)))
        for g1 in range(-n, n):                                 # blocks fill the cells between streets
            for g2 in range(-n, n):
                u, v = (g1 + 0.5) * sp, (g2 + 0.5) * sp; r = math.hypot(u, v)
                dd = dens_w(cx + u * ca - v * sa, cy + u * sa + v * ca)
                for _ in range(2 if name != "Bengaluru" else 5):
                    if rnd.random() < dd * 0.9:
                        du, dv = rnd.uniform(-0.3, 0.3) * sp, rnd.uniform(-0.3, 0.3) * sp
                        blocks.append((cx + (u + du) * ca - (v + dv) * sa, cy + (u + du) * sa + (v + dv) * ca, r))
        rnd.shuffle(lights); lights = lights[:int(nl * 1.6)]; rnd.shuffle(blocks); blocks = blocks[:nb]
        for (x, y, r) in blocks:
            w = rnd.uniform(0.05, 0.12) * (min(1.0, sp / 0.16) if name != "Bengaluru" else 1.5); d = w * rnd.uniform(0.6, 1.4)
            hgt = rnd.uniform(0.03, 0.08) * (1 + 1.8 * math.exp(-r / (rad * 0.3))) * (1.6 if name == "Bengaluru" else 1.0)
            z = ground(x, y)
            res = bmesh.ops.create_cube(bm, size=1.0)
            for vv in res["verts"]:
                vv.co.x *= w; vv.co.y *= d; vv.co.z = (vv.co.z + 0.5) * hgt - 0.01
                X = vv.co.x * ca - vv.co.y * sa; Y = vv.co.x * sa + vv.co.y * ca
                vv.co.x, vv.co.y, vv.co.z = X + x, Y + y, vv.co.z + z
        for (x, y) in lights:
            s_ = 0.02 if name != "Bengaluru" else 0.024
            res = bmesh.ops.create_icosphere(bl, subdivisions=1, radius=s_)
            z = ground(x, y) + 0.03
            for vv in res["verts"]: vv.co.x += x; vv.co.y += y; vv.co.z += z
        for src, mat, tag in ((bm, white, "blocks"), (bl, lamp, "lights")):
            me2 = bpy.data.meshes.new(f"{name}_{tag}"); src.to_mesh(me2); src.free(); me2.materials.append(mat)
            o = bpy.data.objects.new(f"Town_{name}_{tag}", me2); scn.collection.objects.link(o)
        pl = bpy.data.lights.new(f"Glow_{name}", "POINT"); pl.color = lin("#F4A340")
        pl.energy = 260.0 * rad if name != "Bengaluru" else 9000.0; pl.shadow_soft_size = rad
        po = bpy.data.objects.new(f"Glow_{name}", pl); scn.collection.objects.link(po); po.location = (cx, cy, ground(cx, cy) + rad * 0.5 + 0.4)

    # moon: dim teal key from the north-west; world: the film's night #111917
    sd = bpy.data.lights.new("Moon", "SUN"); sd.energy = 0.35; sd.color = (0.36, 0.78, 0.72); sd.angle = math.radians(1.5)
    so = bpy.data.objects.new("Moon", sd); scn.collection.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(135))
    w = scn.world or bpy.data.worlds.new("World"); scn.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin("#111917"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

    # camera: starts low behind Gajanur looking up the route, rises and travels north-east, ends on the Bengaluru glow
    route = json.load(open(os.path.join(DATA, "i04_route_osrm.json")))["routes"][0]["geometry"]["coordinates"]
    rp = [xy(la, lo) for lo, la in route]
    cd = bpy.data.cameras.new("Cam"); cd.lens = 30; cd.clip_start = 0.05; cd.clip_end = 2000
    cam = bpy.data.objects.new("Cam", cd); scn.collection.objects.link(cam); scn.camera = cam
    aim = bpy.data.objects.new("Cam_aim", None); scn.collection.objects.link(aim)
    tc = cam.constraints.new("TRACK_TO"); tc.target = aim; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    gx, gy = xy(11.76402, 76.99564); bx, by = xy(12.9716, 77.5946); kx, ky = xy(11.9261, 76.9398)
    keys = [(1, (gx - 3, gy - 22, 22), (gx + 2, gy + 14, 0)),
            (NF, (bx - 26, by - 42, 52), (bx - 4, by - 2, 0))]
    for f, p, a in keys:
        cam.location = p; cam.keyframe_insert("location", frame=f); aim.location = a; aim.keyframe_insert("location", frame=f)

    scn.frame_start, scn.frame_end = 1, NF; scn.render.fps = FPS
    scn.render.engine = "CYCLES"; scn.cycles.samples = 64; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 4
    scn.render.resolution_x, scn.render.resolution_y = 1920, 1080
    scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "16"
    scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.wm.save_as_mainfile(filepath=ARGV[0]); print("saved", ARGV[0], nx, ny, flush=True)


def track(out_dir):
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene; ter = bpy.data.objects["ACV_terrain"]; camo = scn.camera
    def ground(x, y):
        ok, loc, *_ = ter.ray_cast(Vector((x, y, 50.0)), Vector((0, 0, -1)))
        return loc.z if ok else 0.0
    route = json.load(open(os.path.join(DATA, "i04_route_osrm.json")))["routes"][0]["geometry"]["coordinates"]
    pts, acc = [], 0.0                                          # a route point every ~250 m
    prev = None
    for lo, la in route:
        x, y = xy(la, lo)
        if prev is None or math.hypot(x - prev[0], y - prev[1]) >= 0.25: pts.append(Vector((x, y, ground(x, y) + 0.02))); prev = (x, y)
    pins = {k: Vector((*xy(v[0], v[1]), 0)) for k, v in TOWNS.items()}          # every town (the overlay picks)
    for k, p in pins.items(): p.z = ground(p.x, p.y) + 0.05
    def scr(p3, cp):
        v = world_to_camera_view(scn, camo, p3); d = p3 - cp
        ok, *_ = ter.ray_cast(cp, d.normalized(), distance=d.length - 0.05)
        return [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), int(v.z > 0 and not ok and -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05)]
    tr = {"plate": "I04_night_drive", "frames": NF, "res": [1920, 1080], "route_step_m": 250.0,
          "pins": {k: [] for k in pins}, "routes": {"drive": []}}
    for f in range(1, NF + 1):
        scn.frame_set(f); cp = camo.matrix_world.translation.copy()
        for k, p in pins.items(): tr["pins"][k].append(scr(p, cp))
        tr["routes"]["drive"].append([scr(p, cp) for p in pts])
    os.makedirs(out_dir, exist_ok=True)
    json.dump(tr, open(os.path.join(out_dir, "I04_night_drive_track.json"), "w"), separators=(",", ":"))
    print("TRACK DONE", len(pts), "route points", flush=True)


if ARGV and ARGV[0] == "track": track(ARGV[1])
else: build()
