"""Living Terrain data objects on white plinths (2026-12-19): ChatGPT's "data scenes on white plinths" idea,
in the film's locked look (white model, blue water, terracotta accent, red traffic, soft late-morning light).
Usage: BLR_SHOT=<id> blender -b --factory-startup --python build_plinth.py -- [samples]
       BLR_STILLS=1,200 renders only those frames as still_####.png (look checks).
Shots in plinths.json. Units: metres on a model table. Writes lpcity/frames/<shot>/f_####.png and _track.json
(screen position of each named anchor per frame, plus "value" per frame for the overlay counter).
Elements: plinth, tiles (sink = lost), stack (blocks appear one by one), reservoir (water level keyed), road (cars appear).
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[0]) if argv else 24
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT_ID = os.environ["BLR_SHOT"]
S = json.load(open(os.path.join(HERE, "plinths.json"), encoding="utf-8"))[SHOT_ID]
NF = int(S["frames"]); rng = np.random.default_rng(S.get("seed", 7))
COL = dict(floor="#E8E4D8", plinth="#F1EEE7", water="#4FA3D9", accent="#C8613A", traffic="#D8352A", road="#CFC9BE",
           mud="#D6C1A0", block="#FBFAF7", mark="#C8613A", green="#7DAE5C")


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


MATS = {}


def mat(key, rough=0.8, spec=0.3):
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("ACV_" + key); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(COL.get(key, key)), 1); p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = spec
    MATS[key] = m; return m


def box(name, size, loc, col, bevel=0.03, rough=0.8, spec=0.3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    o.data.materials.append(mat(col, rough, spec))
    for poly in o.data.polygons: poly.use_smooth = True
    return o


def ease(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def key_seq(o, path, frames_vals, idx=-1):
    for f, v in frames_vals:
        if idx >= 0:
            getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)
        else:
            setattr(o, path, v); o.keyframe_insert(path, frame=f)


scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn.render.engine = "BLENDER_EEVEE"; ee = scn.eevee; ee.taa_render_samples = SAMPLES
for a, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 3), ("shadow_step_count", 12), ("fast_gi_distance", 8.0)):
    try: setattr(ee, a, v)
    except Exception as e: print("eevee setting skipped", a, e)
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, 100
scn.view_settings.view_transform = os.environ.get("BLR_VT", "AgX"); scn.view_settings.look = "AgX - Punchy" if scn.view_settings.view_transform == "AgX" else "None"
scn.view_settings.exposure = float(os.environ.get("BLR_EXP", "0.95"))
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_depth = "8"
scn.render.fps = 24; scn.frame_start, scn.frame_end = 1, NF

# floor: a wide limestone table that fades into soft light
box("floor", (400, 400, 1), (0, 0, -0.5), "floor", bevel=0, rough=0.95, spec=0.1)
# light: late-morning sun + cool fill, as in the city shots
el, az = math.radians(S.get("sun_el", 38)), math.radians(S.get("sun_az", 125))
sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 5.6; sd.angle = math.radians(6); sd.color = (1.0, 0.96, 0.9)
so = bpy.data.objects.new("sun", sd); scn.collection.objects.link(so); so.rotation_euler = (math.pi / 2 - el, 0, -az + math.pi)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Color"].default_value = (*srgb("#D7E4EC"), 1); bg.inputs["Strength"].default_value = 0.75
outn = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], outn.inputs["Surface"])

ANCH = {}            # name -> world point for the overlay labels
VALUE = np.zeros(NF)  # per-frame value for the overlay counter

for E in S["elements"]:
    t = E["type"]; x0, y0 = E.get("at", [0, 0])
    if t == "plinth":
        sx, sy, h = E["size"]
        box(E.get("name", "plinth"), (sx, sy, h), (x0, y0, h / 2), "plinth", bevel=0.06)
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - sy / 2, h))
    elif t == "tiles":
        nx, ny = E["grid"]; n = E["count"]; sz = E.get("tile", 0.62); gap = E.get("gap", 0.18); z = E.get("z", 0.6)
        lost = set(rng.choice(n, E.get("lose", 0), replace=False).tolist()) if E.get("lose") else set()
        f0, f1 = E.get("lose_frames", [100, 300]); order = rng.permutation(sorted(lost)).tolist()
        mark0, mark1 = E.get("mark_frames", [0, 0]); keep = [i for i in range(n) if i not in lost]
        marked = set(rng.choice(keep, int(len(keep) * E.get("mark_share", 0)), replace=False).tolist()) if E.get("mark_share") else set()
        morder = rng.permutation(sorted(marked)).tolist()
        for i in range(n):
            gx, gy = i % nx, i // nx
            px = x0 + (gx - (nx - 1) / 2) * (sz + gap); py = y0 + (gy - (ny - 1) / 2) * (sz + gap)
            o = box("tile_%03d" % i, (sz, sz, 0.08), (px, py, z + 0.04), "water", bevel=0.02, rough=0.25, spec=0.6)
            if i in lost:     # the lost ones sink into the plinth one after another
                k = order.index(i); fs = f0 + (f1 - f0) * k / max(1, len(order) - 1)
                key_seq(o, "location", [(fs, z + 0.04), (fs + 14, z - 0.06)], idx=2)
                key_seq(o, "scale", [(fs, 1.0), (fs + 14, 0.55)], idx=0); key_seq(o, "scale", [(fs + 14, 0.55)], idx=1)
                key_seq(o, "scale", [(fs, 1.0)], idx=1)
            if i in marked:   # building or dumping found inside: a small terracotta block on the tile's edge
                k = morder.index(i); fm = mark0 + (mark1 - mark0) * k / max(1, len(morder) - 1)
                m = box("mark_%03d" % i, (sz * 0.34, sz * 0.22, 0.14), (px + sz * 0.24, py - sz * 0.28, z + 0.15), "mark", bevel=0.015)
                key_seq(m, "scale", [(fm, (0.001, 0.001, 0.001)), (fm + 10, (1, 1, 1))])
        lt = [f0 + (f1 - f0) * k / max(1, len(order) - 1) + 7 for k in range(len(order))]
        VALUE[:] = [n - sum(1 for q in lt if q <= f) for f in range(1, NF + 1)]
        for nm, (gx, gy) in E.get("anchors", {}).items():
            ANCH[nm] = Vector((x0 + (gx - (nx - 1) / 2) * (sz + gap), y0 + (gy - (ny - 1) / 2) * (sz + gap), z + 0.1))
    elif t == "stack":
        n = E["count"]; cols, rows = E.get("grid", [3, 3]); bs = E.get("block", 0.7); bh = E.get("height", 0.42); z = E.get("z", 0.6)
        f0, f1 = E.get("frames", [60, 300])
        for i in range(n):
            layer, j = i // (cols * rows), i % (cols * rows)
            px = x0 + (j % cols - (cols - 1) / 2) * (bs + 0.06); py = y0 + (j // cols - (rows - 1) / 2) * (bs + 0.06)
            o = box("blk_%02d" % i, (bs, bs, bh), (px, py, z + bh / 2 + layer * (bh + 0.03)), E.get("col", "block"), bevel=0.03)
            fs = f0 + (f1 - f0) * i / max(1, n - 1) if n > 1 else f0
            key_seq(o, "scale", [(fs, (1, 1, 0.001)), (fs + 9, (1, 1, 1))])
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0, z + bh * (1 + (n - 1) // (cols * rows)) + 0.1))
        if E.get("value"): VALUE[:] = [sum(1 for i in range(n) if f0 + (f1 - f0) * i / max(1, n - 1) <= f) for f in range(1, NF + 1)]
    elif t == "reservoir":
        sx, sy, d = E["size"]; z = E.get("z", 0.6); wt = 0.08
        box(E.get("name", "res") + "_floor", (sx, sy, 0.05), (x0, y0, z + 0.025), "mud", bevel=0.01)
        for (dx, dy, lx, ly) in ((0, sy / 2, sx + wt, wt), (0, -sy / 2, sx + wt, wt), (sx / 2, 0, wt, sy), (-sx / 2, 0, wt, sy)):
            box("wall", (lx, ly, d), (x0 + dx, y0 + dy, z + d / 2), "plinth", bevel=0.01)
        wat = box(E.get("name", "res") + "_water", (sx - 0.02, sy - 0.02, 1.0), (x0, y0, z + 0.05), "water", bevel=0, rough=0.2, spec=0.6)
        for v in wat.data.vertices: v.co.z += 0.5          # origin at the bottom so scale z = water depth
        keys = E["level"]   # [[frame, 0..1], ...]
        key_seq(wat, "scale", [(f, (1, 1, max(0.001, lv * (d - 0.1)))) for f, lv in keys], idx=-1)
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - sy / 2 - 0.1, z + d))
    elif t == "road":
        L, W = E["size"]; z = E.get("z", 0.6); n = E["cars"]; f0, f1 = E.get("frames", [60, 300])
        box("road", (L, W, 0.04), (x0, y0, z + 0.02), "road", bevel=0.005)
        lanes = E.get("lanes", 4); two = E.get("two_wheeler_share", 0.0)
        pos = rng.random(n) * (L - 0.2) - (L - 0.2) / 2; lane = rng.integers(0, lanes, n); kind = rng.random(n) < two
        for i in range(n):
            cl, cw = (0.09, 0.035) if kind[i] else (0.2, 0.09)
            o = box("car_%03d" % i, (cl, cw, 0.05 if kind[i] else 0.07), (x0 + pos[i], y0 + (lane[i] - (lanes - 1) / 2) * (W / lanes), z + 0.07), "traffic", bevel=0.01)
            fs = f0 + (f1 - f0) * (i / max(1, n - 1)); key_seq(o, "scale", [(fs, (0.001, 0.001, 0.001)), (fs + 6, (1, 1, 1))])
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 + W / 2, z + 0.05))
    for nm, p in E.get("pins", {}).items(): ANCH[nm] = Vector(p)

# camera: keys of position + look-at in metres
cam_d = bpy.data.cameras.new("cam"); camo = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(camo); scn.camera = camo
aim = bpy.data.objects.new("aim", None); scn.collection.objects.link(aim)
tc = camo.constraints.new("TRACK_TO"); tc.target = aim; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = aim; cam_d.dof.aperture_fstop = S.get("fstop", 4.0)
for k in S["cam"]:
    camo.location = k["pos"]; camo.keyframe_insert("location", frame=k["f"])
    aim.location = k["at"]; aim.keyframe_insert("location", frame=k["f"])
    cam_d.lens = k.get("lens", 50); cam_d.keyframe_insert("lens", frame=k["f"])

from bpy_extras.object_utils import world_to_camera_view
trk = {"shot": SHOT_ID, "frames": NF, "fps": 24, "res": [1920, 1080], "labels": {n: [] for n in ANCH}, "value": VALUE.round(3).tolist()}
for f in range(1, NF + 1):
    scn.frame_set(f)
    for n, P3 in ANCH.items():
        v = world_to_camera_view(scn, camo, P3); trk["labels"][n].append([round(v.x * 1920, 2), round((1 - v.y) * 1080, 2), int(v.z > 0)])
FD = os.path.join(HERE, "lpcity", "frames", SHOT_ID + os.environ.get("BLR_FSUFFIX", "")); os.makedirs(FD, exist_ok=True)
json.dump(trk, open(os.path.join(FD, "_track.json"), "w"))
if os.environ.get("BLR_SAVE") == "1":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "lpcity", SHOT_ID + "_plinth.blend"), compress=True)
if os.environ.get("BLR_STILLS"):
    for f in [int(v) for v in os.environ["BLR_STILLS"].split(",")]:
        scn.frame_set(f); scn.render.filepath = os.path.join(FD, "still_%04d.png" % f); bpy.ops.render.render(write_still=True)
else:
    scn.render.filepath = os.path.join(FD, "f_"); scn.render.use_overwrite = False; scn.render.use_placeholder = True
    fr = os.environ.get("BLR_FRAMES", "")
    if fr: scn.frame_start, scn.frame_end = [int(v) for v in fr.split("-")]
    bpy.ops.render.render(animation=True)
print("DONE plinth", SHOT_ID, flush=True)
