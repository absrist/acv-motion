"""Camera paths for Chapters VII and IX (Mac, 26 Dec 2026). keys = [(t 0..1, camera, look, focus, [roll in degrees], [lens])]; the path runs smoothly through all keys, with a soft start and stop.
    import ch07_cam as MV; MV.path(FRAMES, keys, lens=35, fstop=5.6)"""
import bpy, math
import numpy as np
from mathutils import Vector, Quaternion
import ch02_mac_common as K
C = K.C


def ease(u, a=.16):
    """soft start and stop, steady in between (a = the part of the time spent on each)"""
    u = min(1, max(0, u)); v = 1 / (1 - a)
    return v * u * u / (2 * a) if u < a else (1 - v * (1 - u) ** 2 / (2 * a) if u > 1 - a else v * (u - a / 2))


def curve(ts, P, t):
    """monotone-ish Hermite through uneven keys: no overshoot past a key where the direction turns"""
    P = np.asarray(P, float); n = len(ts)
    if n == 1: return P[0]
    i = min(n - 2, max(0, int(np.searchsorted(ts, t, "right")) - 1)); d = [(P[k + 1] - P[k]) / (ts[k + 1] - ts[k]) for k in range(n - 1)]
    def m(k):
        if k in (0, n - 1): return d[0] if k == 0 else d[-1]
        a, b = ts[k] - ts[k - 1], ts[k + 1] - ts[k]; q = (d[k - 1] * b + d[k] * a) / (a + b); return np.where(d[k - 1] * d[k] <= 0, 0, q)
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h; return (2 * u ** 3 - 3 * u * u + 1) * P[i] + (u ** 3 - 2 * u * u + u) * h * m(i) + (3 * u * u - 2 * u ** 3) * P[i + 1] + (u ** 3 - u * u) * h * m(i + 1)


def path(frames, keys, lens=35, fstop=5.6, a=.16, name="cam", clip=.01, f0=1, hold=0):
    """f0 = first frame of the move, hold = frames that stand still at the end"""
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); C.col().objects.link(cam); sc = bpy.context.scene; sc.camera = cam; sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 24; cd.clip_start = clip; cd.clip_end = 6000; cd.dof.use_dof = fstop is not None
    if fstop: cd.dof.aperture_fstop = fstop
    cam.rotation_mode = "QUATERNION"; ts = [k[0] for k in keys]; A = [k[1] for k in keys]; B = [k[2] for k in keys]; Fo = [k[3] for k in keys]; R = [[k[4] if len(k) > 4 else 0] for k in keys]; Ln = [[k[5] if len(k) > 5 else lens] for k in keys]; last = None
    for f in range(1, frames + 1):
        t = ease((f - f0) / max(1, frames - f0 - hold), a); p, q, fo = (Vector(curve(ts, X, t)) for X in (A, B, Fo)); r = float(curve(ts, R, t)[0]); d = (q - p).normalized(); rot = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(r))
        if last and rot.dot(last) < 0: rot.negate()
        last = rot.copy(); cam.location = p; cam.rotation_quaternion = rot; cd.dof.focus_distance = max(.02, (fo - p).dot(d)); cd.lens = float(curve(ts, Ln, t)[0])
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.keyframe_insert("lens", frame=f)
    return cam
