"""The same camera path, only its speed spread evenly (Mac, 27 Dec 2026). For a camera with a key on every frame. Saves a new scene file, never over the old one. Things that appear in the shot (hide_render keys) keep their place on the path, so they still come behind the same post.
  blender -b <scene.blend> -y --python retime_camera_v1.py -- <pace.npy from pace_measure_v1.py> <hold frames at the end, or same> <new.blend>"""
import bpy, sys, os, numpy as np
npy, hold, out = sys.argv[sys.argv.index("--") + 1:][:3]; hold = None if hold == 'same' else int(hold); assert not os.path.exists(out), "exists: " + out
sc = bpy.context.scene; cam = sc.camera; n0, n = sc.frame_start, sc.frame_end - sc.frame_start + 1; v = np.load(npy); assert len(v) == n, (len(v), n)
fcs = {}
for o in (cam, cam.data):
    a = o.animation_data.action if o.animation_data else None
    for l in (a.layers if a else []):
        for s in l.strips:
            for b in s.channelbags:
                for fc in b.fcurves: fcs[(fc.data_path, fc.array_index)] = fc
for fc in fcs.values(): assert len(fc.keyframe_points) == n, (fc.data_path, len(fc.keyframe_points))
key = {k: np.array([p.co.y for p in fc.keyframe_points]) for k, fc in fcs.items()}
loc = np.array([key[("location", i)] for i in range(3)]); mv = np.linalg.norm(np.diff(loc, axis=1), axis=0); go = np.nonzero(mv > mv.max() * 1e-4)[0]; a, b = go[0], go[-1] + 1       # the camera's moving part
hold = n - 1 - b if hold is None else hold; k = np.hanning(25); k /= k.sum(); w = np.convolve(np.pad(v, 12, "edge"), k, "valid")[a:b]; w = np.maximum(w, w.mean() * .25); s = np.concatenate([[0], np.cumsum(w)]); s /= s[-1]
def ease(x, r=.2):      # soft start and end, even between
    x = np.clip(x, 0, 1); h = 1 / (1 - r); return np.where(x < r, h * (x / 2 - r / (2 * np.pi) * np.sin(np.pi * x / r)), np.where(x > 1 - r, 1 - h * ((1 - x) / 2 - r / (2 * np.pi) * np.sin(np.pi * (1 - x) / r)), h * (x - r / 2)))
x = np.arange(n) / (n - 1 - hold); src = np.interp(ease(x), s, np.arange(a, b + 1)); ks = np.arange(n)
new = {q: np.interp(src, ks, d) for q, d in key.items()}; qn = np.sqrt(sum(new[("rotation_quaternion", i)] ** 2 for i in range(4)))
for i in range(4): new[("rotation_quaternion", i)] /= qn
for q, fc in fcs.items():
    for p, y in zip(fc.keyframe_points, new[q]): p.co.y = float(y); p.interpolation = "LINEAR"
    fc.update()
print("[retime]", os.path.basename(out), n, "frames; moving part was", a + n0, "to", b + n0, "now 1 to", n - hold, "; first and last place the same:", all(abs(new[q][0] - key[q][0]) < 1e-4 and abs(new[q][-1] - key[q][-1]) < 1e-3 for q in key if q[0] != "rotation_quaternion"))
for o in bpy.data.objects:
    A = o.animation_data.action if o.animation_data and o != cam else None
    for fc in [f for l in A.layers for t in l.strips for c in t.channelbags for f in c.fcurves] if A else []:
        if fc.data_path != "hide_render": continue
        ch = [i for i in range(1, len(fc.keyframe_points)) if fc.keyframe_points[i].co.y != fc.keyframe_points[i - 1].co.y]
        for i in ch:
            old = fc.keyframe_points[i].co.x; t = int(np.argmax(src >= old - n0 - .5)) + n0; fc.keyframe_points[i].co.x = t
            if fc.keyframe_points[i - 1].co.x > n0: fc.keyframe_points[i - 1].co.x = t - 1
            print("[appear]", o.name, int(old), "->", t)
        fc.update()
sc.frame_set(n0); bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=True)
