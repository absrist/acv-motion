"""Does a scene in another length still have its old camera path? (Mac, 30 Dec 2026)   python path_compare.py <folder with .npy from cam_dump.py> [name part]
off = how far the new camera leaves the old path; missed = how far the old path goes where the new one never comes; both in cm and degrees at the same place. ratio of missed to the whole path length: over 3 % = cut."""
import sys, re, os, glob, collections, numpy as np
d = collections.defaultdict(dict)
for f in glob.glob(sys.argv[1] + "/*.npy"):
    m = re.match(r"(.*)_v(\d+)$", os.path.basename(f)[:-4])
    if len(sys.argv) < 3 or sys.argv[2] in m[1]: d[m[1]][int(m[2])] = np.load(f)
def far(A, B):      # each place of A: nearest place of B, place and direction together (1 degree counts like 1 % of the path)
    L = max(np.linalg.norm(np.diff(B[:, 1:4], axis=0), axis=1).sum(), np.linalg.norm(np.ptp(B[:, 1:4], axis=0)), .02); P = np.linalg.norm(A[:, None, 1:4] - B[None, :, 1:4], axis=2); Q = np.degrees(2 * np.arccos(np.clip(np.abs(A[:, None, 4:8] @ B[:, 4:8].T).reshape(len(A), len(B)), 0, 1))); T = P / L + Q / 100; j = T.argmin(1); i = np.arange(len(A)); k = T[i, j].argmax(); return P[k, j[k]] * 100, Q[k, j[k]], int(A[k, 0]), L * 100
for n in sorted(d):
    v = sorted(d[n])
    for a, b in zip(v, v[1:]):
        X, Y = d[n][a], d[n][b]; X = X[:: max(1, len(X) // 400)]; Y = Y[:: max(1, len(Y) // 400)]; o, m = far(Y, X), far(X, Y); bad = max(m[0] / m[3], o[0] / o[3]) > .03 or max(m[1], o[1]) > 1
        print("%-32s v%d %4d -> v%d %4d | off %7.1f cm %5.1f deg | missed %7.1f cm %5.1f deg at old %4d | path %7.0f cm %s" % (n, a, d[n][a][-1, 0], b, d[n][b][-1, 0], o[0], o[1], m[0], m[1], m[2], o[3], "<<< OTHER PATH" if bad else "same"))
