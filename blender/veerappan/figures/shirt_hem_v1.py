"""A shirt that is worn outside the trousers hangs from the back. In walk3d.py (way "bones") each half of it belonged to 1 thigh, so the hem tore open in the middle at every step (27 Dec 2026, night: seen in VII S01 and VI S39).
Here it goes with the body, and is only pushed out by the leg that swings behind (or in front of) it, softly from one side to the other; the top edge of the trousers stays with the hem.
walk3d.walk() calls fix() by itself for the men in HANGS since 28 Dec (env ACV_HEM=0 = the old way). For a finished, packed scene, only the stored poses of the man change:
  blender -b scene.blend -y --python shirt_hem_v1.py -- <new.blend> <root object> [<root object> ...]"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import walk3d as W
HANGS = ("man-trousers",); log = lambda *a: print("[hem]", *a, flush=True)


def get(kb, n): a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); return a.reshape(-1, 3).astype(np.float64)


def fix(root, stride=None):
    kind = root["kind"]; M = W.MEN[kind]; ease = W.ease; o = next(c for c in root.children if c.name.endswith("_body")); me = o.data; K = me.shape_keys.key_blocks; n = len(me.vertices); a = get(K["rest"], n); x, y, z = a.T; P = [get(K[f"p{i:02d}"], n) for i in range(W.POSES)]
    # which stride was he given? The one whose body movement is the one stored in the poses
    t = np.where((z > .62) & (z < .70) & (np.abs(x) < .05))[0][::7]; best = min((max(np.abs(W.body_move(a[t], b, M) - P[i][t]).max() for i, b in enumerate(W.bones(kind, s)) if i in (0, 5, 11, 17)), s) for s in ([stride] if stride else [round(q * .01, 2) for q in range(30, 90)])); log(root.name, kind, "stride", best[1], "error", round(best[0], 6)); assert best[0] < 2e-4; B = W.bones(kind, best[1])
    # the shirt: light cloth between the hem and the waist, not a hand
    c = W.colour(me); lum = c.mean(1); sat = (c.max(1) - c.min(1)) / (c.max(1) + 1e-4); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); near = np.maximum.reduce([W.spread(ease(at, at + .018, x * sd) * ease(.74, .60, z) * (z > .33), E, 4) for _, sd, at, _, _ in M["arms"]]) < .05; hi, lo = (np.median(lum[near & (z > p) & (z < q)]) for p, q in ((.47, .56), (.28, .37))); thr = float(os.environ.get("THR", (hi + lo) / 2))
    raw = near & (z > .37) & (((lum > thr) & (sat < .38) & (z < .53)) | (z >= .53)); m = W.spread(raw.astype(np.float64), E, 6) > .5; m &= near & (z > .37) & (z < .62); back = m & (y < np.median(y[m])); log("shirt", round(float(hi), 3), "trousers", round(float(lo), 3), "points", int(m.sum()), "hem at the back", round(float(np.percentile(z[back & (np.abs(x) < .06)], .5)), 3), "in front", round(float(np.percentile(z[m & ~back & (np.abs(x) < .06)], .5)), 3))
    zz = np.linspace(.36, .64, 29); sel = near & (np.abs(x) < .10); mid = np.array([np.mean(np.percentile(y[sel & (np.abs(z - h) < .012)], [3, 97])) for h in zz]); u = ease(-.03, .03, y - np.interp(z, zz, mid)); sx = ease(-.07, .07, x); fade = ease(.53, .455, z); e = .010; new = []
    top = ease(float(os.environ.get("LOW", ".325")), float(np.percentile(z[m], .3)) - .004, z) * near * ~m      # the top edge of the trousers stays with the hem, further down they go with the leg
    for i, b in enumerate(B):
        T = W.body_move(a, b, M); push = np.zeros(n)
        for k, side in (("L", 1 - sx), ("R", sx)):
            h = b[k]["h"]; th = b[k]["thigh"]; H = M[k]["hip"]; s_ = np.minimum(T[:, 2] - h[1], 0); d = h[0] + (y - H[1]) * b[k]["size"] / math.cos(th) - s_ * math.tan(th) - T[:, 1]      # where the skin of this thigh is now, at the height of this point of the shirt, against the body
            out = .5 * (d - np.sqrt(d**2 + e**2)) * (1 - u) + .5 * (d + np.sqrt(d**2 + e**2)) * u; push += out * side
        Q = P[i].copy(); T[:, 1] += push * fade; Q[m] = T[m]; Q = Q * (1 - top[:, None]) + T * top[:, None]; new.append(Q)
    for i in range(W.POSES + 1): K[f"p{i:02d}"].data.foreach_set("co", new[i % W.POSES].astype(np.float32).ravel())
    me.update(); log("poses", len(new), "largest push", round(float(max(np.abs(q[m, 1] - p[m, 1]).max() for q, p in zip(new, P))), 3))


if __name__ == "__main__" and "--" in sys.argv:
    A = sys.argv[sys.argv.index("--") + 1:]; [fix(bpy.data.objects[r]) for r in A[1:]]; bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True); log("saved", A[0])
