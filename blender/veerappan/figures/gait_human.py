"""How a man really walks, as numbers (PC, 25 Dec 2026). User: "His knees seem bent more and he is walking like that. Make it more natural. It applies for all the walks."
The angles of thigh, knee and heel through 1 step are those of ordinary human walking (gait studies: the standing leg is bent only 5 to 14 degrees, the swinging knee 50 to 57).
From them follow the hips: they ride up over the standing leg and sink a little when both feet are down. The foot that stands never slides.
    G = human(D, L1, L2, foot, n=24)      D = stride (2 steps), L1, L2 = thigh and shin, foot = dict(ankle, ball, heel, pitch), all as shares of the man's height
    G[i] = dict(hy, hz = the hips, forward and up; L, R = (ankle y, ankle z, heel up in degrees)), i / n = 0: the left heel lands
    stride_for(speed, height)              how long a man's stride is at this speed: slow men take shorter AND slower steps"""
import math
import numpy as np
N = 240; ON = .62; Q = np.arange(N) / N
KNEE = [(0, 4), (.05, 7), (.10, 10.5), (.15, 11.5), (.20, 10), (.25, 8), (.30, 6), (.35, 5), (.40, 4.5), (.45, 6), (.50, 10), (.55, 18), (.60, 30), (.65, 43), (.70, 52), (.75, 54), (.80, 48), (.85, 35), (.90, 19), (.95, 7)]
THIGH = [(0, 21), (.05, 20), (.10, 17.5), (.15, 14), (.20, 10), (.25, 5.8), (.30, 1.5), (.35, -3), (.40, -7.3), (.45, -11.3), (.50, -14.3), (.55, -15.3), (.60, -12.5), (.65, -6), (.70, 2.5), (.75, 11), (.80, 17.5), (.85, 21.3), (.90, 23), (.95, 22.5)]
HEEL = [(0, -15), (.04, -8), (.08, -1), (.11, 0), (.33, 0), (.38, 2), (.44, 9), (.50, 21), (.56, 37), (.62, 52), (.66, 56), (.72, 46), (.78, 27), (.84, 8), (.90, -7), (.95, -14)]


def curve(P, soft=.012):
    """a smooth closed curve through the numbers"""
    q, v = np.array(P, float).T; y = np.interp(Q, np.r_[q - 1, q, q + 1], np.r_[v, v, v]); F = np.fft.rfft(y); return np.fft.irfft(F * np.exp(-2 * (math.pi * np.arange(len(F)) * soft) ** 2), N)


def turn(v, a): c, s = np.cos(a), np.sin(a); return np.stack([v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c], -1)
def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def stride_for(speed, height=1.7): return float(np.clip(.717 * max(speed, .2) ** .55 * (1.7 / height) ** .5, .34, .72))


def flat(foot):
    """where the ankle is when the heel is `pitch` degrees up (or the toes, below 0) and the foot stands on the ground: forward shift and height"""
    up = -math.radians(foot["pitch"]); a, b, h = (np.array(foot[k][1:] if len(foot[k]) == 3 else foot[k], float) for k in ("ankle", "ball", "heel")); ab, ah = turn(a - b, -up), turn(a - h, -up)
    def at(P):
        P = np.asarray(P, float); r = np.radians(-P); x = np.where((P >= 0)[..., None], turn(np.broadcast_to(ab, P.shape + (2,)), r) - ab, turn(np.broadcast_to(ah, P.shape + (2,)), r) - ah); return np.stack([x[..., 0], x[..., 1] + (ab[1] + .012)], -1)
    return at, ab, ah


def human(D, L1, L2, foot, n=24, info=False):
    at, ab, ah = flat(foot); S = L1 + L2; big = D / S / 1.33; kn = curve(KNEE); stance = Q < .5; kn = np.where(stance, 4.5 + (kn - 4.5) * min(1.1, .55 + .45 * big), 4.5 + (kn - 4.5) * (.80 + .20 * min(big, 1.15))); th = curve(THIGH); half = np.roll(np.arange(N), -N // 2); half = (np.arange(N) + N // 2) % N
    long_ = lambda k: np.sqrt(L1 ** 2 + L2 ** 2 + 2 * L1 * L2 * np.cos(np.radians(k)))      # hip to ankle, when the knee is k degrees bent
    def low(x, k): f = np.fft.rfft(x); f[k + 1:] = 0; return np.fft.irfft(f, N)
    y0 = .262 * D; hy = .0045 * np.sin(4 * math.pi * (Q - .06)); P = curve(HEEL, .010) * (.62 + .38 * min(big, 1.1)); P[(Q > .10) & (Q < .46)] = 0      # P for the landing and the swing; the push-off is worked out below
    def ankle(q, p): return np.stack([y0 - D * q, 0 * q], -1) + at(p)
    # the hips: as high as the standing leg holds them, with its knee bent as a man's is
    i = np.where(Q <= .455)[0]; a = ankle(Q[i], P[i]); z = a[:, 1] + np.sqrt(np.maximum(long_(kn[i]) ** 2 - (a[:, 0] - hy[i]) ** 2, 1e-6)); q2, z2 = np.r_[Q[i] - .5, Q[i], Q[i] + .5], np.r_[z, z, z]; hz = low(np.interp(Q % .5, q2, z2), 8)
    # the push-off: the heel comes up just so far that the leg behind reaches the ground with its knee as it should be
    pp = np.arange(0, 75, .5)
    for i in np.where((Q >= .30) & (Q <= ON + .004))[0]:
        a = ankle(np.full(len(pp), Q[i]), pp); l = np.hypot(a[:, 0] - hy[i], a[:, 1] - hz[i]); w = long_(kn[i]); ok = np.where(l <= w)[0]; P[i] = pp[ok[0]] if len(ok) else pp[np.argmin(l)]
    m = (Q >= .28) & (Q <= ON); P[m] = np.maximum.accumulate(P[m]); top = P[m][-1]; sw = np.where(Q > ON)[0]; ref = curve(HEEL, .010); u = (Q[sw] - ON) / (1 - ON); P[sw] = np.interp(u, [0, .10, .26, .42, .58, .74, .88, 1], [top, top + 3, top * .80, top * .42, 6, -7, P[0] * .95, P[0]])
    x = np.r_[P, P, P]; k = np.exp(-.5 * (np.arange(-9, 10) / 3.2) ** 2); P = np.convolve(x, k / k.sum(), "same")[N:2 * N]
    st = ankle(Q, P); fk = lambda A: np.stack([L1 * np.sin(np.radians(2 + A * (th - 2))) + L2 * np.sin(np.radians(2 + A * (th - 2) - kn)) + hy, hz - L1 * np.cos(np.radians(2 + A * (th - 2))) - L2 * np.cos(np.radians(2 + A * (th - 2) - kn))], -1)
    lo, hi = .1, 1.8
    for _ in range(40): A = (lo + hi) / 2; lo, hi = (A, hi) if fk(A)[0, 0] < st[0, 0] else (lo, A)
    free = fk(A); i1 = int(ON * N); t = np.clip((Q - ON) / (1 - ON), 0, 1); s = ease(0, 1, t)[:, None]; an = np.where((Q <= ON)[:, None], st, free + (1 - s) * (st[i1] - free[i1]) + s * (st[0] - free[0]))
    tip = an + turn(np.broadcast_to(-ab + np.array([.050, 0]), (N, 2)), np.radians(-P)); need = np.clip(.012 * np.clip((Q - ON) / .10, 0, 1) - tip[:, 1], 0, None) * (Q > ON); k = np.exp(-.5 * (np.arange(-30, 31) / 9) ** 2); lift = np.convolve(np.r_[need, need, need], k / k.sum(), "same")[N:2 * N]; lift *= min(3, need.max() / max(lift.max(), 1e-9)); an[:, 1] += lift * ease(0, .2, t) * (1 - ease(.85, 1, t))      # the toes clear the ground
    x = np.r_[an, an, an]; k = np.exp(-.5 * (np.arange(-6, 7) / 2.) ** 2); sm = np.stack([np.convolve(x[:, c], k / k.sum(), "same")[N:2 * N] for c in (0, 1)], -1); an = np.where((Q > ON)[:, None], sm, an)
    for _ in range(80):      # never longer than the leg
        d = np.maximum(*(np.hypot(an[r, 0] - hy, hz - an[r, 1]) for r in (np.arange(N), half))) - .9988 * S
        if d.max() <= 0: break
        hz = low(hz - np.clip(d, 0, None) * 1.2, 8)
    out = [dict(hy=float(hy[j]), hz=float(hz[j]), L=(float(an[j, 0]), float(an[j, 1]), float(P[j])), R=(float(an[half[j], 0]), float(an[half[j], 1]), float(P[half[j]]))) for j in (int(round(i * N / n)) % N for i in range(n))]
    if info:
        l = np.minimum(np.hypot(an[:, 0] - hy, hz - an[:, 1]), .9999 * S); k = np.degrees(math.pi - np.arccos(np.clip((L1 ** 2 + L2 ** 2 - l ** 2) / (2 * L1 * L2), -1, 1))); tip = an + turn(np.broadcast_to(-ab + np.array([.050, 0]), (N, 2)), np.radians(-P)); return out, dict(A=A, knee=k, want=kn, hz=hz, hy=hy, y0=y0, lift=float(lift.max()), an=an, P=P, tip=tip)
    return out


if __name__ == "__main__":
    foot = dict(ankle=(0, 0, .055), ball=(0, .075, .012), heel=(0, -.03, .010), pitch=0); print("phase", *("%3d" % (100 * v) for v in Q[::10])); print("human ", *("%3.0f" % v for v in curve(KNEE)[::10]))
    for D in (.40, .48, .52, .60, .66):
        g, i = human(D, .225, .228, foot, info=True); print("D %.2f" % D, *("%3.0f" % v for v in i["knee"][::10]), "| size %.2f hips %.3f to %.3f (%.1f cm) lift %.3f lowest tip in swing %.3f" % (i["A"], i["hz"].min(), i["hz"].max(), np.ptp(i["hz"]) * 170, i["lift"], i["tip"][Q > .68, 1].min())); print("  heel", *("%3.0f" % v for v in i["P"][::10]))
