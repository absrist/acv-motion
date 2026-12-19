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
           mud="#D6C1A0", block="#FBFAF7", mark="#C8613A", green="#7DAE5C", glass="#8C98A4", charcoal="#3A3D3B")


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


def boxes(name, C, Sz, col, loc=(0, 0, 0), rough=0.8, spec=0.3):
    """many boxes in one mesh (C centres, Sz sizes, relative to loc) - fast for hundreds of vehicles"""
    C = np.asarray(C, np.float64).reshape(-1, 3); Sz = np.asarray(Sz, np.float64).reshape(-1, 3)
    u = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], np.float64) * 0.5
    V = (C[:, None, :] + u[None] * Sz[:, None, :]).reshape(-1, 3)
    f = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    F = (f[None] + 8 * np.arange(len(C))[:, None, None]).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.data.materials.append(mat(col, rough, spec)); return o


def pop(o, fs, dur=6):
    """appear by growing up from its base (object origin at the base)"""
    key_seq(o, "scale", [(max(1, fs - 1), (1, 1, 0.001)), (fs + dur, (1, 1, 1))])


def meshobj(name, V, F, col, loc=(0, 0, 0), rough=0.8, spec=0.3):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.data.materials.append(mat(col, rough, spec)); return o


def cyl(name, r, h, loc, col, verts=48, rot=None, rough=0.8, spec=0.3):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc); o = bpy.context.active_object; o.name = name
    if rot: o.rotation_euler = rot
    o.data.materials.append(mat(col, rough, spec))
    for poly in o.data.polygons: poly.use_smooth = True
    return o


def vehicles(L, lanes, lane_w, n, two, rng_, car, bike, jitter=0.25, open_lanes=None):
    """n vehicles spread evenly along each lane (no overlaps when they fit). Returns centres (x, y) and sizes."""
    lanes_ix = list(open_lanes) if open_lanes is not None else list(range(lanes))
    per = [n // len(lanes_ix) + (1 if k < n % len(lanes_ix) else 0) for k in range(len(lanes_ix))]
    C, Sz = [], []
    for li, m in zip(lanes_ix, per):
        if m == 0: continue
        sp = (L - 0.05) / m; xs = -L / 2 + 0.025 + sp * (np.arange(m) + 0.5) + (rng_.random(m) - 0.5) * sp * jitter
        kind = rng_.random(m) < two
        for x, k in zip(xs, kind):
            d = bike if k else car
            C.append((x, (li - (lanes - 1) / 2) * lane_w + (rng_.random() - 0.5) * lane_w * 0.18, d[2] / 2)); Sz.append(d)
    return np.array(C), np.array(Sz)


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
        # a road with vehicles filling it, evenly spread per lane (sizes in metres of the model); order "x" fills from one end
        L, W = E["size"]; z = E.get("z", 0.6); n = E["cars"]; f0, f1 = E.get("frames", [60, 300]); lanes = E.get("lanes", 4)
        box(E.get("name", "road"), (L, W, 0.04), (x0, y0, z + 0.02), "road", bevel=0.005)
        car = E.get("car", [0.2, 0.09, 0.07]); bike = E.get("bike", [0.09, 0.035, 0.05])
        C, Sz = vehicles(L, lanes, W / lanes, n, E.get("two_wheeler_share", 0.0), rng, car, bike)
        o_ = np.argsort(C[:, 0] * (-1 if E.get("from_far") else 1)) if E.get("order", "x") == "x" else rng.permutation(len(C))
        nb_ = min(len(C), E.get("batches", 48))
        for b_, ids in enumerate(np.array_split(o_, nb_)):
            ob = boxes("veh_%s_%02d" % (E.get("name", "road"), b_), C[ids], Sz[ids], "traffic", loc=(x0, y0, z + 0.04))
            pop(ob, f0 + (f1 - f0) * b_ / max(1, nb_ - 1))
        if E.get("value"): VALUE[:] = [n * min(1.0, max(0.0, (f - f0) / max(1, f1 - f0))) for f in range(1, NF + 1)]
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - W / 2, z + 0.05))
        if "end_label" in E: ANCH[E["end_label"]] = Vector((x0 + L / 2, y0, z + 0.05))
    elif t == "road_widen":
        # a road that widens in steps (lanes open from the middle out); each time the new lanes fill with traffic again
        L = E["length"]; lw = E.get("lane_w", 0.42); z = E.get("z", 0.6); stages = E["stages"]; nmax = max(q[1] for q in stages)
        rd = box("road", (L, lw, 0.04), (x0, y0, z + 0.02), "road", bevel=0.0)
        ks, prev = [], stages[0][1]
        for f, nl in stages: ks += [(f, (1, prev, 1)), (f + 36, (1, nl, 1))]; prev = nl
        key_seq(rd, "scale", ks)
        order = sorted(range(nmax), key=lambda i_: (abs(i_ - (nmax - 1) / 2), i_))
        car = E.get("car", [0.26, 0.15, 0.1]); bike = E.get("bike", [0.12, 0.05, 0.07]); per_lane = E.get("per_lane", 34)
        prev = 0
        for si, (f, nl) in enumerate(stages):
            new_l = order[prev:nl]; prev = nl
            C, Sz = vehicles(L, nmax, lw, per_lane * len(new_l), E.get("two_wheeler_share", 0.6), rng, car, bike, open_lanes=new_l)
            fa, fb = (E.get("first_fill", [10, 60]) if si == 0 else (f + 50, f + 50 + E.get("fill_dur", 130)))
            o_ = np.argsort(C[:, 0]); nb_ = 24
            for b_, ids in enumerate(np.array_split(o_, nb_)):
                pop(boxes("veh_s%d_%02d" % (si, b_), C[ids], Sz[ids], "traffic", loc=(x0, y0, z + 0.04)), fa + (fb - fa) * b_ / (nb_ - 1))
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - lw * nmax / 2, z + 0.05))
    elif t == "clock":
        # a dial; a terracotta wedge fills minute by minute while the hand sweeps
        r = E.get("r", 1.3); z = E.get("z", 0.6); mins = float(E["minutes"]); full = E.get("full", 60); f0, f1 = E.get("frames", [60, 300])
        cyl("dial", r, 0.12, (x0, y0, z + 0.06), "block", verts=96)
        for k in range(12):
            a = 2 * math.pi * k / 12
            tk = box("tick", (0.05, 0.2 if k % 3 == 0 else 0.11, 0.03), (x0 + math.sin(a) * r * 0.86, y0 + math.cos(a) * r * 0.86, z + 0.135), "road", bevel=0)
            tk.rotation_euler[2] = -a
        nsl = int(math.ceil(mins)); rr = r * 0.78; zt = 0.125; th = 0.02
        for k in range(nsl):
            a0 = 2 * math.pi * k / full; a1 = 2 * math.pi * min(k + 1, mins) / full
            P = [(0, 0), (math.sin(a0) * rr, math.cos(a0) * rr), (math.sin(a1) * rr, math.cos(a1) * rr)]
            V = [(px, py, 0) for px, py in P] + [(px, py, th) for px, py in P]
            Fc = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
            w = meshobj("wedge_%02d" % k, V, Fc, E.get("col", "accent"), loc=(x0, y0, z + zt))
            fs = f0 + (f1 - f0) * k / max(1, nsl - 1); key_seq(w, "scale", [(max(1, fs - 1), (0.001, 0.001, 1)), (fs + 4, (1, 1, 1))])
        hd = meshobj("hand", [(-0.035, -0.08, 0), (0.035, -0.08, 0), (0.035, r * 0.8, 0), (-0.035, r * 0.8, 0),
                              (-0.035, -0.08, 0.04), (0.035, -0.08, 0.04), (0.035, r * 0.8, 0.04), (-0.035, r * 0.8, 0.04)],
                     [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "charcoal", loc=(x0, y0, z + 0.15))
        hk = [(1, 0.0), (f0, 0.0)] + [(f0 + (f1 - f0) * q / 12, -2 * math.pi * mins / full * q / 12) for q in range(1, 13)]
        key_seq(hd, "rotation_euler", hk, idx=2)
        cyl("hub", 0.09, 0.06, (x0, y0, z + 0.2), "charcoal", verts=32)
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - r, z + 0.12))
    elif t == "column":
        # a bar that grows to a height (keys [[frame, metres], ...]); origin at the bottom
        w = E.get("w", 0.9); d = E.get("d", w); z = E.get("z", 0.6)
        o = box(E.get("name", "column"), (w, d, 1.0), (x0, y0, z + 0.5), E.get("col", "water"), bevel=0.0,
                rough=0.25 if E.get("col", "water") == "water" else 0.8, spec=0.6 if E.get("col", "water") == "water" else 0.3)
        for v in o.data.vertices: v.co.z += 0.5
        o.location.z = z
        key_seq(o, "scale", [(f, (1, 1, max(0.001, h))) for f, h in E["height"]])
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - d / 2 - 0.05, z))
        if "top" in E: ANCH[E["top"]] = Vector((x0, y0, z + E["height"][-1][1] + 0.15))
    elif t == "grid":
        # a waffle of nx*ny white blocks; the first 'share' of them rise in terracotta (a share of the whole)
        nx, ny = E["grid"]; bs = E.get("block", 0.36); gap = E.get("gap", 0.07); bh = E.get("height", 0.2); z = E.get("z", 0.6)
        a0, a1 = E.get("frames", [20, 120]); s0, s1 = E.get("share_frames", [300, 400]); share = E.get("share", 0)
        rows = []
        for j in range(ny):
            C = [((i - (nx - 1) / 2) * (bs + gap), (j - (ny - 1) / 2) * (bs + gap), bh / 2) for i in range(nx)]
            ob = boxes("grid_row_%02d" % j, C, [(bs, bs, bh)] * nx, "block", loc=(x0, y0, z)); pop(ob, a0 + (a1 - a0) * j / max(1, ny - 1), 8)
        for k in range(share):
            i, j = k % nx, k // nx
            ob = box("share_%02d" % k, (bs * 1.02, bs * 1.02, 1.0), (x0 + (i - (nx - 1) / 2) * (bs + gap), y0 + (j - (ny - 1) / 2) * (bs + gap), z + 0.5), "accent", bevel=0.0)
            for v in ob.data.vertices: v.co.z += 0.5
            ob.location.z = z; fs = s0 + (s1 - s0) * k / max(1, share - 1)
            key_seq(ob, "scale", [(max(1, fs - 1), (1, 1, 0.001)), (fs + 8, (1, 1, bh * 2.2))])
        if E.get("value"): VALUE[:] = [sum(1 for k in range(share) if s0 + (s1 - s0) * k / max(1, share - 1) + 4 <= f) for f in range(1, NF + 1)]
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - ny * (bs + gap) / 2, z + 0.05))
    elif t == "prop":
        # simple white models: bus, train, pump, milk, drop, pipe, channel, track, tower; appear at 'frame'; optional
        # terracotta 'steps' (price rises) stacking beside it at their frames
        kind = E["kind"]; z = E.get("z", 0.6); sc = E.get("scale", 1.0); fr = E.get("frame", 30); parts = []
        def P(sz, off, col="block"):
            o = box("%s_part" % kind, tuple(v * sc for v in sz), (x0 + off[0] * sc, y0 + off[1] * sc, z + off[2] * sc), col, bevel=0.015 * sc); parts.append(o); return o
        if kind == "bus":
            P((1.3, 0.46, 0.42), (0, 0, 0.29)); P((1.18, 0.47, 0.13), (0.02, 0, 0.36), "glass")
            for wx in (-0.4, 0.4):
                for wy in (-0.235, 0.235): parts.append(cyl("wheel", 0.08 * sc, 0.05 * sc, (x0 + wx * sc, y0 + wy * sc, z + 0.08 * sc), "charcoal", 24, rot=(math.pi / 2, 0, 0)))
        elif kind == "train":
            for k in range(3): P((0.62, 0.34, 0.34), (-0.66 + k * 0.66, 0, 0.21)); P((0.56, 0.35, 0.1), (-0.66 + k * 0.66, 0, 0.27), "glass")
            P((2.1, 0.5, 0.04), (0, 0, 0.02), "road")
        elif kind == "pump":
            P((0.42, 0.32, 0.86), (0, 0, 0.43)); P((0.3, 0.33, 0.2), (0, 0, 0.62), "glass"); P((0.5, 0.4, 0.06), (0, 0, 0.89), "accent")
            P((0.05, 0.05, 0.36), (0.25, 0, 0.5), "charcoal")
        elif kind == "milk":
            P((0.42, 0.42, 0.62), (0, 0, 0.31))
            V = [(-0.21, -0.21, 0), (0.21, -0.21, 0), (0.21, 0.21, 0), (-0.21, 0.21, 0), (0, -0.21, 0.2), (0, 0.21, 0.2)]
            parts.append(meshobj("milk_roof", [tuple(c * sc for c in v) for v in V], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], "block", loc=(x0, y0, z + 0.62 * sc)))
            P((0.3, 0.43, 0.16), (0, 0, 0.36), "water")
        elif kind == "drop":
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3 * sc, location=(x0, y0, z + 0.34 * sc)); o = bpy.context.active_object; o.data.materials.append(mat("water", 0.2, 0.6)); parts.append(o)
            bpy.ops.mesh.primitive_cone_add(radius1=0.255 * sc, depth=0.4 * sc, location=(x0, y0, z + 0.62 * sc)); o = bpy.context.active_object; o.data.materials.append(mat("water", 0.2, 0.6)); parts.append(o)
            for o in parts[-2:]:
                for poly in o.data.polygons: poly.use_smooth = True
        elif kind == "pipe":
            parts.append(cyl("pipe", 0.2 * sc, 2.2 * sc, (x0, y0, z + 0.36 * sc), "water", 48, rot=(0, math.pi / 2, 0), rough=0.3, spec=0.5))
            for px in (-0.8, 0, 0.8): P((0.12, 0.34, 0.16), (px, 0, 0.08))
        elif kind == "channel":
            P((2.2, 0.16, 0.18), (0, 0.32, 0.09)); P((2.2, 0.16, 0.18), (0, -0.32, 0.09)); P((2.2, 0.5, 0.05), (0, 0, 0.04), "water")
            parts.append(cyl("lake", 0.5 * sc, 0.05 * sc, (x0 + 0.6 * sc, y0 + 0.75 * sc, z + 0.03 * sc), "water", 48, rough=0.2, spec=0.6))
        elif kind == "track":
            P((2.3, 0.36, 0.05), (0, 0, 0.025), "road")
            for k in range(9): P((0.06, 0.42, 0.03), (-1.0 + k * 0.25, 0, 0.065))
            P((2.3, 0.04, 0.04), (0, 0.11, 0.1), "charcoal"); P((2.3, 0.04, 0.04), (0, -0.11, 0.1), "charcoal")
            P((0.36, 0.3, 0.3), (1.0, 0, 0.25)); P((0.5, 0.5, 0.06), (1.02, 0, 0.42), "accent")
        elif kind == "tower":
            h = E.get("h", 2.4); P((0.7, 0.7, h), (0, 0, h / 2))
            for k in range(int(h / 0.32)): P((0.71, 0.71, 0.05), (0, 0, 0.2 + k * 0.32), "glass")
        for o in parts:
            o.parent = None
        # grow from the base: parent the parts to an empty at the base and scale it
        root = bpy.data.objects.new("prop_" + kind, None); bpy.context.scene.collection.objects.link(root); root.location = (x0, y0, z)
        for o in parts:
            mw = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
        pop(root, fr, 8)
        for k, fs in enumerate(E.get("steps", [])):
            st_ = box("step_%s_%d" % (kind, k), (0.34 * sc, 0.34 * sc, 1.0), (x0 + E.get("step_x", 0.9) * sc, y0, z + 0.5), "accent", bevel=0.0)
            for v in st_.data.vertices: v.co.z += 0.5
            st_.location.z = z + k * 0.26 * sc
            key_seq(st_, "scale", [(max(1, fs - 1), (1, 1, 0.001)), (fs + 8, (1, 1, 0.22 * sc))])
        if "label" in E: ANCH[E["label"]] = Vector((x0, y0 - E.get("label_dy", 0.6) * sc, z + 0.02))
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
