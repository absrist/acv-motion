"""Finds jolts in a camera move before the render (PC, 27 Dec 2026): 1 step that is much bigger than the steps next to it, or a step the other way. Reads the camera's own curves, so it is quick.
  blender -b <scene.blend> -y --python jolt_check_v1.py            prints: name, frames, fastest step (px a frame at 1080p), and every jolt
  Why: kit6.rising() let the camera of 2 scenes drop 2% in 1 frame, and nobody saw it in the small sheets."""
import bpy, math, os
from mathutils import Vector, Quaternion, Euler
import numpy as np
sc = bpy.context.scene; cam = sc.camera; n0, n1 = sc.frame_start, sc.frame_end; name = os.path.basename(bpy.data.filepath)[:-6]
def curves(o):
    a = o.animation_data.action if o.animation_data else None
    if not a: return []
    if hasattr(a, "layers") and len(a.layers): return [fc for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]
    return list(a.fcurves)
simple = cam.parent is None and not cam.constraints; C = {(c.data_path, c.array_index): c for c in curves(cam)}; P, R = [], []
for f in range(n0, n1 + 1):
    if simple:
        g = lambda p, i, d: C[(p, i)].evaluate(f) if (p, i) in C else d; P.append(Vector([g("location", i, cam.location[i]) for i in range(3)]))
        R.append(Quaternion([g("rotation_quaternion", i, cam.rotation_quaternion[i]) for i in range(4)]).normalized() if cam.rotation_mode == "QUATERNION" else Euler([g("rotation_euler", i, cam.rotation_euler[i]) for i in range(3)], cam.rotation_mode).to_quaternion())
    else: sc.frame_set(f); m = cam.matrix_world; P.append(m.translation.copy()); R.append(m.to_quaternion())
fo = cam.data.dof.focus_object; sc.frame_set(n0); D = (fo.matrix_world.translation - cam.matrix_world.translation).length if fo else cam.data.dof.focus_distance if cam.data.dof.use_dof else 4.0; D = min(12, max(.25, D)); px = 1920 * cam.data.lens / cam.data.sensor_width
def rot(a, b):      # the small turn from a to b, seen from the camera; from the vector part (Quaternion.angle is too coarse for tiny turns)
    q = a.inverted() @ b; k = 2 if q.w >= 0 else -2; return Vector((q.x, q.y, q.z)) * k
S_ = np.array([[*(R[i].inverted() @ (P[i + 1] - P[i]) / D * px), *(rot(R[i], R[i + 1]) * px)] for i in range(len(P) - 1)]) if len(P) > 1 else np.zeros((1, 6)); st = np.linalg.norm(S_, axis=1); out = []
for i in range(1, len(st) - 1):
    a, b = max(0, i - 7), min(len(st), i + 8); ne = np.concatenate([S_[a:i], S_[i + 1:b]]); mid = np.median(ne, axis=0); d = float(np.linalg.norm(S_[i] - mid)); lo = float(np.median(np.linalg.norm(ne - mid, axis=1)))
    if d > .9 and d > 4 * lo + .5: out.append((n0 + i + 1, round(d, 1)))
runs = []
for f, d in out:
    if runs and f - runs[-1][1] <= 2: runs[-1][1] = f; runs[-1][2] = max(runs[-1][2], d)
    else: runs.append([f, f, d])
print(f"[jolt] {name:48} {n1 - n0 + 1:4} frames, fastest step {st.max():5.1f} px", "OK" if not runs else "JOLT " + ", ".join(f"frame {a}" + (f" to {b}" if b > a else "") + f" ({d} px)" for a, b, d in runs), flush=True)
