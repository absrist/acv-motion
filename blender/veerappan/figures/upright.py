"""NOT NEEDED ANY MORE (25 Dec 2026, 21:50): walk3d.py itself walks upright now, with the numbers of gait_human.py. Kept for old scenes only.
An upright walk for a man seen from the SIDE (PC, 25 Dec 2026). walk3d keeps the hips at 1 low height, so the knees stay bent: from behind nobody sees it, from the side he creeps.
Here the hips ride over the standing leg, as in real walking: highest when the leg is under him, lowest when both feet are down.
    import upright as U
    with U.on(): W.walk(f, start=..., frames=..., phase=..., speed=.55)"""
import math, contextlib
import numpy as np
import walk3d as W
_old = W.bones
def bones(kind, stride=None):
    M = W.MEN[kind]; D = stride or M["stride"]; mid = M["L"]["hip"][1] - .030; full = {k: sum(W.lengths(M, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; n = W.POSES; out, need = [], []
    for i in range(n):
        p = i / n; b = dict(sway=-.011 * math.sin(2 * math.pi * (p - .03)), yaw=math.radians(-4) * math.cos(2 * math.pi * p), arm=math.cos(2 * math.pi * (p - .02))); lows = []
        for k, q in (("L", p), ("R", (p + .5) % 1)):
            b[k] = W.foot_path(q, D, mid, M[k]); a = b[k][0]; h = np.array(M[k]["hip"][1:]); R = same * (.988 if q < .60 else .975); lows.append(h[1] - a[1] - math.sqrt(max(R * R - (a[0] - h[0]) ** 2, 1e-6)))      # how far the hips must come down for this leg
        out.append(b); need.append(max(lows))
    need = np.array(need); t = np.arange(n) / n; best = None
    for amp in np.linspace(0, .030, 13):      # 1 smooth wave, 2 times a round, that is never higher than the legs allow
        for sh in np.linspace(0, .5, 25, endpoint=False):
            w = amp * np.cos(4 * math.pi * (t - sh)); c = float((need - w).max()); s = float((c + w - need).mean())
            if best is None or s < best[0]: best = (s, c, w)
    low, wave = best[1], best[2]
    for i, b in enumerate(out):
        b["bob"] = -float(wave[i]); b["low"] = low
        for k in "LR":
            H, K, A = (np.array(M[k][j][1:]) for j in ("hip", "knee", "ankle")); h = H + [0, b["bob"] - low]; a, pitch = b[k]; l1, l2 = (v * same / full[k] for v in W.lengths(M, k)); d = a - h; m = min(np.linalg.norm(d), .999 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + m**2 - l2**2) / (2 * l1 * m), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
            b[k] = dict(h=h, k=kn, a=a, thigh=ang(K - H, kn - h), shin=ang(A - K, a - kn), foot=-math.radians(pitch - M[k]["pitch"]), size=same / full[k])
    print("UPRIGHT %s hips down %.3f, wave %.3f" % (kind, low, float(np.ptp(wave)) / 2)); return out
@contextlib.contextmanager
def on():
    W.bones = bones
    try: yield
    finally: W.bones = _old
