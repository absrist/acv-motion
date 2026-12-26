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


def evened(keys, lens, even=1.0, n=400):
    """time -> place on the path, so that the picture moves at an even speed (27 Dec; the PC's measure of what the eye bears: main part under 11 pixels per frame). Measured as the mean flow of 15 points at the focus distance: travel, turn, roll and zoom together"""
    ts = [k[0] for k in keys]; A, B, Fo = ([k[i] for k in keys] for i in (1, 2, 3)); R = [[k[4] if len(k) > 4 else 0] for k in keys]; Ln = [[k[5] if len(k) > 5 else lens] for k in keys]; us = np.linspace(0, 1, n + 1); S = []
    for u in us:
        p, q, fo = (Vector(curve(ts, X, u)) for X in (A, B, Fo)); d = (q - p).normalized(); S.append((p, d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(float(curve(ts, R, u)[0]))), max(.05, (fo - p).dot(d)), float(curve(ts, Ln, u)[0]) / 36 * 1920))
    G = [(x, y) for x in (-700, -350, 0, 350, 700) for y in (-330, 0, 330)]; v = []
    for (p0, r0, d0, l0), (p1, r1, d1, l1) in zip(S[:-1], S[1:]):
        m = []
        for x, y in G: w = r1.inverted() @ (p0 + r0 @ Vector((x / l0 * d0, y / l0 * d0, -d0)) - p1); z = max(1e-3, -w.z); m.append(math.hypot(w.x / z * l1 - x, w.y / z * l1 - y))
        v.append(sum(m) / len(m))
    v = np.array(v); k = np.hanning(33); k /= k.sum(); sm = np.convolve(np.pad(v, 16, "edge"), k, "valid"); sm = np.maximum(sm, max(1e-9, sm.mean() * .15)); s = np.concatenate([[0], np.cumsum(sm)]); s /= s[-1]
    return (lambda t: (1 - even) * t + even * float(np.interp(t, s, us))), np.concatenate([[0], np.cumsum(v)]), us


LAST = []      # the place on the path at every frame of the last camera, for things that go with it


def path(frames, keys, lens=35, fstop=5.6, a=.16, name="cam", clip=.01, f0=1, hold=0, even=0.0, at=None):
    """at = your own function frame -> place on the path (0..1), instead of the soft start, stop and even. f0 = first frame of the move, hold = frames that stand still at the end"""
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); C.col().objects.link(cam); sc = bpy.context.scene; sc.camera = cam; sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 24; cd.clip_start = clip; cd.clip_end = 6000; cd.dof.use_dof = fstop is not None
    if fstop: cd.dof.aperture_fstop = fstop
    cam.rotation_mode = "QUATERNION"; ts = [k[0] for k in keys]; A = [k[1] for k in keys]; B = [k[2] for k in keys]; Fo = [k[3] for k in keys]; R = [[k[4] if len(k) > 4 else 0] for k in keys]; Ln = [[k[5] if len(k) > 5 else lens] for k in keys]; last = None; LAST.clear(); warp = lambda t: t
    if len(keys) > 1:
        warp, cs, us = evened(keys, lens, even); warp = warp if even else (lambda t: t); w_ = [warp(ease((f - f0) / max(1, frames - f0 - hold), a)) for f in range(1, frames + 1)]; px = np.diff(np.interp(w_, us, cs)); mx = np.convolve(px, np.ones(24) / 24, "valid"); print(f"[cam] at the focus distance: mean {px.mean():.1f} pixels per frame, fastest second {mx.max():.1f} from frame {int(mx.argmax()) + 1}, even {even}", flush=True)
    for f in range(1, frames + 1):
        t = at(f) if at else warp(ease((f - f0) / max(1, frames - f0 - hold), a)); LAST.append(t); p, q, fo = (Vector(curve(ts, X, t)) for X in (A, B, Fo)); r = float(curve(ts, R, t)[0]); d = (q - p).normalized(); rot = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(r))
        if last and rot.dot(last) < 0: rot.negate()
        last = rot.copy(); cam.location = p; cam.rotation_quaternion = rot; cd.dof.focus_distance = max(.02, (fo - p).dot(d)); cd.lens = float(curve(ts, Ln, t)[0])
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.keyframe_insert("lens", frame=f)
    return cam
