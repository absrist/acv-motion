"""seat_check.py: does everything near the cameras stand on something? (PC, 3 Jan 2027)
Run after realify.py in the same Blender, without rendering:
    RF_NORENDER=1 <the same RF_ env as the render> blender -b scene.blend --python realify.py --python seat_check.py -- out.png 300 8 25 rain
For every piece (a loose part of a mesh, or one instanced vehicle or tree) within SC_R metres (default 60) of a camera, straight lines go
down from its lowest points: a piece whose lowest points hang SC_MIN (2 cm) to 60 cm over the thing under them is listed as FLOAT,
a vehicle whose wheels are more than 3 cm inside the road as SUNK. Things meant to hang (windows, signs, AC units, balconies) hang
higher than 60 cm and are not listed. Prints one line per object kind with the worst pieces and their places (relative to the aim).
"""
import bpy, os, math
import numpy as np
from mathutils import Vector

R = float(os.environ.get("SC_R", "60")); MINF = float(os.environ.get("SC_MIN", "0.02"))
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
aim = bpy.data.objects.get("aim"); c0_ = aim.matrix_world.translation.copy() if aim else Vector((0, 0, 0))
cams = []; views = []          # views: (name, position, forward, right, up, tan of half width, tan of half height)
def _view(name, p, look, lens):
    f = (look - p).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    tw = 18.0 / lens; views.append((name, p, f, r, u, tw * 1.08, tw * 9 / 16 * 1.08))
if os.environ.get("RF_MOVE"):
    sm = {"__name__": "silk_moves"}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "silk_moves.py"), encoding="utf-8").read(), sm)
    for mv in os.environ["RF_MOVE"].split(","):
        for t in [float(x) for x in os.environ.get("RF_TS", "0,0.5,1").split(",")]:
            po, lo, le = sm["pose"](mv, t); p = c0_ + po; cams.append((p.x, p.y)); _view(mv, p, c0_ + lo, le)
else:
    p = sc.camera.matrix_world.translation; cams.append((p.x, p.y))
    M = sc.camera.matrix_world; _view("camera", p, p + M.to_3x3() @ Vector((0, 0, -1)), sc.camera.data.lens)
cams = np.array(cams)


def seen(w):
    """the names of the cameras that have the world point w in their picture (within R metres)"""
    out = []
    for name, p, f, r, u, tw, th in views:
        d = Vector(w) - p; z = d.dot(f)
        if 0.3 < z < R and abs(d.dot(r)) < z * tw and abs(d.dot(u)) < z * th: out.append(name)
    return out
SKIP = ("ACV_haze", "ACV_far", "ACV_terrain", "ACV_lakes", "RF_", "rain", "Rain", "ACV_sky")
ROADLIKE = ("ACV_road_", "ACV_drains")


def near(P):
    return np.min(np.linalg.norm(P[None, :, :2] - cams[:, None, :], axis=2), axis=0) < R


def down(p, self_obj=None, self_mat=None, self_faces=None, self_lab=None):
    """the first thing under p (from 5 cm over it) that is not the piece itself: (height, name) or None"""
    z = p.z + 0.05
    for _ in range(8):
        h, loc, n, i, ob, mat = sc.ray_cast(dg, Vector((p.x, p.y, z)), Vector((0, 0, -1)), distance=3.0)
        if not h: return None
        if self_obj is not None and ob.name == self_obj:
            if self_faces is not None:
                if i < len(self_faces) and self_faces[i] == self_lab: z = loc.z - 0.003; continue
            elif self_mat is None or (mat.translation - self_mat.translation).length < 1e-3:
                z = loc.z - 0.003; continue
        return loc.z, ob.name
    return None


found = {}


def note(kind, gap, where, under):
    v = seen(where)
    if not v: return                                                   # no camera sees it
    f = found.setdefault(kind, [])
    f.append((gap, tuple(round(c, 1) for c in (Vector(where) - c0_)), under + " [" + ",".join(v) + "]"))


# ---- instanced things (vehicles, trees) ----
bottoms = {}
for inst in dg.object_instances:
    if not inst.is_instance: continue
    ob = inst.object
    if ob.type != "MESH": continue
    M = inst.matrix_world.copy(); t = M.translation
    if np.min(np.hypot(cams[:, 0] - t.x, cams[:, 1] - t.y)) > R: continue
    pname = inst.parent.name if inst.parent else "?"
    if not (pname.startswith("ACV_junction_") or pname.startswith("ACV_trees_")): continue
    key = ob.data.name
    if key not in bottoms:
        me = ob.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        lo = co[:, 2].min(); b = co[co[:, 2] < lo + 0.02]
        pick = [b[np.argmin(b[:, 0])], b[np.argmax(b[:, 0])], b[np.argmin(b[:, 1])], b[np.argmax(b[:, 1])]]
        bottoms[key] = [Vector(q) for q in pick]
    gaps = []
    for q in bottoms[key]:
        w = M @ q; d = down(w, ob.name, M)
        if d is None: continue
        gaps.append((w.z - d[0], d[1]))
    if not gaps: continue
    kind = pname.replace("ACV_junction_", "vehicle ").replace("ACV_trees_", "tree ")
    g = min(x[0] for x in gaps)                      # the wheel nearest the road
    if "vehicle" in kind:
        # sunk: cast from above the wheel: is the road over the tyre's lowest point?
        for q in bottoms[key]:
            w = M @ q; h, loc, n, i, o2, m2 = sc.ray_cast(dg, w + Vector((0, 0, 0.25)), Vector((0, 0, -1)), distance=0.5)
            if h and o2.name != ob.name and loc.z - w.z > 0.03: note("SUNK " + kind, -(loc.z - w.z), w, o2.name); break
    if MINF < g < 0.6: note("FLOAT " + kind, g, t, gaps[0][1])

# ---- loose parts of meshes ----
for ob in sc.objects:
    if ob.type != "MESH" or ob.hide_render or any(s in ob.name for s in SKIP): continue
    if ob.data.attributes.get("fc") is not None: continue              # facade pieces (windows, AC units, signs) hang on walls by design
    if ob.name.startswith("ACV_trees_") or ob.name.startswith("ACV_junction_") and ob.name != "ACV_junction_roads" and ob.name != "ACV_junction_lamps": continue
    e = ob.evaluated_get(dg)
    try: me = e.to_mesh()
    except RuntimeError: continue
    if me is None or not len(me.vertices): e.to_mesh_clear(); continue
    n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co)
    W = (np.c_[co.reshape(-1, 3).astype(np.float64), np.ones(n)] @ np.array(e.matrix_world).T)[:, :3]
    m = near(W)
    if not m.any(): e.to_mesh_clear(); continue
    ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls); lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
    fv0 = lv[ls] if len(ls) else np.zeros(0, np.int64); e.to_mesh_clear()
    ed_all = ed
    ed = ed[m[ed[:, 0]] & m[ed[:, 1]]]
    lab = np.arange(n)
    for _ in range(300):
        mm = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]]); old = lab.copy()
        np.minimum.at(lab, ed[:, 0], mm); np.minimum.at(lab, ed[:, 1], mm); lab = lab[lab]
        if np.array_equal(lab, old): break
    lab_all = lab.copy(); flab = lab_all[fv0] if len(fv0) else fv0
    idx = np.nonzero(m)[0]; L = lab[idx]; order = np.argsort(L); L = L[order]; idx = idx[order]
    cuts = np.nonzero(np.diff(L))[0] + 1
    thr = 0.06 if ob.name.startswith(ROADLIKE) else MINF
    for grp in np.split(idx, cuts):
        if len(grp) < 3: continue
        P = W[grp]; lo = P[:, 2].min(); B = P[P[:, 2] < lo + 0.03]
        dd = np.ptp(P, axis=0)
        if ob.name == "ACV_junction_roads" and len(grp) <= 8 and max(dd[0], dd[1]) < 1.6 and dd[2] < 0.3: continue   # a lamp's arm or head
        if np.ptp(P[:, 0]) > 80 or np.ptp(P[:, 1]) > 80: B = B[np.argsort(np.min(np.hypot(B[:, None, 0] - cams[None, :, 0], B[:, None, 1] - cams[None, :, 1]), axis=1))[:40]]
        pick = B[np.linspace(0, len(B) - 1, min(len(B), 8)).astype(int)]
        gs = []
        me_lab = lab_all[grp[0]]
        for q in pick:
            d = down(Vector(q), ob.name, None, flab, me_lab)
            if d is not None: gs.append((q[2] - d[0], d[1], q))
        if not gs: continue
        g = min(x[0] for x in gs)
        if ob.name == "ACV_flyovers" and gs[0][1] == "ACV_junction_roads": continue     # a deck over a lamp standing under it
        if thr < g < 0.6: note("FLOAT " + ob.name, g, gs[0][2], gs[0][1])

print("SEATCHECK cameras", len(cams), "radius", R)
if not found: print("SEATCHECK nothing hovers or sinks")
for k, v in sorted(found.items(), key=lambda kv: -len(kv[1])):
    v.sort(key=lambda t: -abs(t[0]))
    print("SEATCHECK %-34s %4d pieces | worst: %s" % (k, len(v), "; ".join("%.2f m at %s on %s" % (g, w, u.replace("ACV_", "")) for g, w, u in v[:4])))
