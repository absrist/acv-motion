"""Calms a finished camera: the same path, the same length, but the picture moves evenly all the way (measured with rays, no rendering). Lights and moving things keep their own time.
blender -b in.blend -y --python camera_even_v1.py -- <out.blend> [main=7 near=17 r=.2 from=0 to=1 end=1]
  main, near = where the main part and the near things count as equally quick (px per frame); a dark trunk that passes the lens may be quicker: near=35
  r = soft start and end (part of the time) | from, to = use only this part of the path (0..1 of its time) | end = the camera arrives at this part of the time and then stands"""
import bpy, sys, os, math
import numpy as np
from mathutils import Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import camera_speed_scene as CS
out, *R = sys.argv[sys.argv.index("--") + 1:]; A = {k: float(v) for k, v in (r.split("=") for r in R)}; sc = bpy.context.scene; cam = sc.camera; n0, n1 = sc.frame_start, sc.frame_end; N = n1 - n0 + 1; hid = [(o, o.hide_viewport) for o in sc.objects]; CS.hide_soft(); STEP = 4
before = CS.measure(STEP); CS.report(before, STEP, "before"); fo = cam.data.dof.focus_object if cam.data.dof.use_dof else None; P, Q, F = [], [], []
assert not cam.parent and not cam.constraints, "the camera hangs on something else"
for f in range(n0, n1 + 1): sc.frame_set(f); P.append(cam.matrix_world.translation.copy()); q = cam.matrix_world.to_quaternion(); Q.append(-q if Q and Q[-1].dot(q) < 0 else q); F.append(fo.matrix_world.translation.copy() if fo else None)
fr = np.arange(n0, n1 + 1); c = np.interp(fr, [r[0] + .5 for r in before], [max(r[1] / A.get("main", 7), r[2] / A.get("near", 17)) for r in before]); k = np.hanning(27); k /= k.sum(); c = np.convolve(np.pad(c, 13, "edge"), k, "valid"); i0, i1 = round(A.get("from", 0) * (N - 1)), round(A.get("to", 1) * (N - 1)); c[:i0] = 0; c[i1:] = 0; S = np.concatenate([[0], np.cumsum(np.maximum(c[:-1], c.mean() * .03) * ((np.arange(N - 1) >= i0) & (np.arange(N - 1) < i1)))]); S = S / S[-1] + np.arange(N) * 1e-9; r = A.get("r", .2)
def ease(x):      # even speed with a soft start and a soft end
    v = 1 / (1 - r); x = min(1, max(0, x))
    if x < r: return v * (x / 2 - r / (2 * math.pi) * math.sin(math.pi * x / r))
    if x > 1 - r: return 1 - ease(1 - x)
    return v * (x - r / 2)
if cam.animation_data: cam.animation_data_clear()
if fo and fo.animation_data: fo.animation_data_clear()
cam.rotation_mode = "QUATERNION"; at = lambda L, u: L[int(u)].lerp(L[min(N - 1, int(u) + 1)], u - int(u))
for i in range(N):
    x = i / (N - 1) / A.get("end", 1); u = min(i1, max(i0, float(np.interp(ease(x), S, np.arange(N))))) if x < 1 else float(i1); cam.location = at(P, u); a = int(u); cam.rotation_quaternion = Q[a].slerp(Q[min(N - 1, a + 1)], u - a); cam.keyframe_insert("location", frame=n0 + i); cam.keyframe_insert("rotation_quaternion", frame=n0 + i)
    if fo: fo.location = at(F, u); fo.keyframe_insert("location", frame=n0 + i)
CS.report(CS.measure(STEP), STEP, "after")
for o, h in hid: o.hide_viewport = h
sc.frame_set(n0); bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True); print("EVEN", os.path.basename(out))
