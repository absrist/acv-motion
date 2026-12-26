"""New camera moves (26 Dec 2026, user: "most of them are slow zoom ins. Can we add some cinematic camera movements").
  MOVE=<name> blender -b scene.blend -y --python move.py -- <out_prefix> <"1,192,384" | "1:384:2"> <w> <h> <samples> [save.blend]
Keys: (t 0..1, camera, look at, focus point). "A" / "Z" = first / last pose of the approved shot. One gentle ease over the whole move, a smooth curve through the keys."""
import bpy, sys, os, math
from mathutils import Vector as V
A = sys.argv[sys.argv.index("--") + 1:]; OUT, FR, W, H, SMP = A[0], A[1], int(A[2]), int(A[3]), int(A[4]); sc = bpy.context.scene; N = sc.frame_end; old = sc.camera
M = {
 "court": [(0, (-.62, -.10, .87), (.02, .12, .80), (-.23, .15, .80)), (.5, (-.36, -.50, .95), (-.04, .0, .775), (-.08, -.04, .77)), (1, (.10, -.60, .99), (.24, -.03, .765), (.25, -.05, .77))],
 "desk": [(0, (-.80, -.06, .88), (-.26, .14, .82), (-.42, .10, .82)), (.55, (-.46, -.86, 1.02), (-.06, .08, .83), (-.10, -.02, .80)), (1, "Z", "Z", (.02, -.02, .79))],
 "stacks": [(0, (0, -.62, .90), (0, .30, .93), (0, .1, .80)), (1, (0, -2.15, 1.22), (0, .20, .98), (0, .0, .86))],
 "tap": [(0, (3.90, 4.20, .34), (4.31, 4.90, .44), (4.31, 4.90, .40)), (.45, (3.10, 3.0, .80), (4.25, 5.05, .58), (4.31, 4.90, .40)), (1, (1.30, -.40, 2.70), (4.00, 6.50, 1.10), (4.31, 4.90, .40))],
 "farm": [(0, (-13.5, -21.0, 1.5), (-4.5, 14.0, 3.6), None), (.5, (-14.6, -25.0, 6.2), (-4.2, 14.0, 3.0), None), (1, "A", "A", None)],
 "stream": [(0, (1.55, -3.9, -.02), (1.25, -1.6, -.42), (1.2, -1.2, -.34)), (.5, (1.15, -1.5, .06), (.45, 3.6, .15), (.0, 3.2, .1)), (1, (.75, .9, .40), (-.02, 5.35, 2.0), (0, 5.3, 2.2))],
 "lantern": [(0, (-3.0, -3.3, .62), (3.16, 4.6, .62), (3.0, 7.0, .6)), (1, (1.5, -2.9, 1.0), (3.6, 6.9, .72), (3.6, 8.5, .6))],
 "search": [(0, (-1.6, -5.1, 1.30), (-1.0, 5.0, 1.05), (0, 5, 1)), (.5, (-.75, -2.7, 1.15), (.1, 7.5, 1.55), (.5, 7, 1)), (1, (.1, -.3, 1.0), (1.2, 10.0, 2.35), (1, 9, 1))],
 "roofs": [(0, (-.6, -7.0, 27.0), (-.6, -5.4, 0), None), (.5, (-.5, -13.0, 17.0), (-.2, 5.0, 1.0), None), (1, (-.2, -13.5, 8.2), (.4, 40.0, 4.0), None)],
 "photo": [(0, (.03, -.12, .98), (.03, -.01, .10), (.03, -.01, .115)), (1, (.32, -.60, .36), (-.01, .07, .10), (.03, -.01, .115))],
 "radio": [(0, (-.92, .58, .56), (-.36, 1.03, .565), (-.32, 1.03, .56)), (.55, (-.62, .10, .66), (-.33, 1.03, .565), (-.28, 1.03, .57)), (1, "Z", "Z", "Z")],
 "lamp": [(0, (.07, -.44, 1.12), (-.01, -.12, 1.085), (-.02, -.14, 1.085)), (1, (.26, -1.45, 1.40), (.04, .0, 1.12), (0, -.12, 1.07))],
 "supreme": [(0, (-9.5, -88.0, 1.0), (-1.5, 0, 6.6), None), (1, (-2.0, -76.0, 9.0), (0, 0, 9.8), None)],
}[os.environ["MOVE"]]
def pose(f):
    sc.frame_set(f); m = old.matrix_world; p = m.translation.copy(); d = m.to_quaternion() @ V((0, 0, -1)); fo = old.data.dof.focus_object; D = (fo.matrix_world.translation - p).length if fo else 48
    return p, p + d * D, (fo.matrix_world.translation.copy() if fo else p + d * D)
PA, PZ = pose(sc.frame_start), pose(N); K = []
for t, lo, lk, fc in M: q = {"A": PA, "Z": PZ}; K.append((t, q[lo][0] if isinstance(lo, str) else V(lo), q[lk][1] if isinstance(lk, str) else V(lk), None if fc is None else q[fc][2] if isinstance(fc, str) else V(fc)))
def curve(u, i):      # Hermite through the keys (monotone enough for 2 or 3 keys)
    ks = [(k[0], k[i]) for k in K]
    if len(ks) == 2: return ks[0][1].lerp(ks[1][1], u)
    (t0, a), (t1, b), (t2, c) = ks; mt = (c - a) / (t2 - t0); m0 = (b - a) / (t1 - t0) * 2 - mt; m2 = (c - b) / (t2 - t1) * 2 - mt
    p, q, ma, mb, s, h = (a, b, m0, mt, u / t1, t1) if u <= t1 else (b, c, mt, m2, (u - t1) / (1 - t1), 1 - t1)
    return p * (2*s**3 - 3*s**2 + 1) + ma * h * (s**3 - 2*s**2 + s) + q * (3*s**2 - 2*s**3) + mb * h * (s**3 - s**2)
def ease(x, r=.28):      # ease in, steady in the middle, ease out
    x = min(1, max(0, x)); v = 1 / (1 - r); return v * x * x / (2 * r) if x < r else (1 - v * (1 - x) ** 2 / (2 * r) if x > 1 - r else v * (x - r / 2))
cd = old.data.copy(); cam = bpy.data.objects.new("cam_move", cd); sc.collection.objects.link(cam); cam.rotation_mode = "QUATERNION"; fo = bpy.data.objects.new("cam_move_focus", None); sc.collection.objects.link(fo)
if K[0][3] is not None: cd.dof.focus_object = fo
cd.clip_start = min(cd.clip_start, .02); qp = None
for f in range(sc.frame_start, N + 1):
    u = ease((f - sc.frame_start) / (N - sc.frame_start)); p, l = curve(u, 1), curve(u, 2); qt = (l - p).to_track_quat("-Z", "Y"); qt = -qt if qp and qt.dot(qp) < 0 else qt; qp = qt.copy(); cam.location = p; cam.rotation_quaternion = qt; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    if K[0][3] is not None: fo.location = curve(u, 3); fo.keyframe_insert("location", frame=f)
sc.camera = cam
for q in bpy.data.objects:
    for c in q.constraints:
        if c.type == "TRACK_TO" and c.target == old and "halo" in q.name: c.target = cam
if len(A) > 5: bpy.ops.wm.save_as_mainfile(filepath=A[5], copy=True); print("SAVED", A[5])
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True
fr = [int(x) if x != "end" else N for x in FR.split(",")] if ":" not in FR else list(range(int(FR.split(":")[0]), min(N, int(FR.split(":")[1])) + 1, int(FR.split(":")[2])))
for f in fr:
    p = f"{OUT}{f:04d}.png"
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
print("DONE", len(fr), flush=True)
