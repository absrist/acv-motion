"""two_chapters.py <timeline name> <film.mp4> <out prefix>: every scene that stands in 2 chapters or more: the timeline's picture at 15 %, 50 %, 85 % of each use, with the words spoken there (PC, 28 Dec 2026).
Why: Gopal came home on a path with somebody else on it, and the gang stood in front of the house at the funeral line: a finished scene with people had taken the place of an empty one"""
import sys, os, collections
from concurrent.futures import ThreadPoolExecutor
D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; TL, FILM, OUT = sys.argv[1:4]; os.chdir(D); sys.path[:0] = [D, D + "/checks"]; sys.argv = ["x", "none"]; os.environ["MOD"] = "silent_test_v8"
import silent_test_v8 as M, need
T3, B = M.T3, M.B; tc = lambda t: "%d:%02d" % (t // 60, t % 60); U = collections.defaultdict(list)
for k in B.ORDER:
    LN = [(r[0], r[1], r[2]) for r in B.timed(k)]
    for a, b, p, l, nr in T3.segs(k):
        m = T3.parse(p)
        if not m: continue
        s = need.scene(m[0]) or M.V7.MAP.get(m[0])
        if s: U[s].append((k, B.start(k) + a, B.start(k) + b, " / ".join(t for x, y, t in LN if t and x < b - .1 and y > a + .1)))
USE = [(s, u) for s, u in sorted(U.items()) if len({x[0] for x in u}) > 1 or s in ("CH09_S01_field-house", "CH09_S03_guest-house")]
src = open(D + "/timeline_every_shot_v1.py", encoding="utf8").read(); head = src.split("S = [s for s in TR[0]")[0]; sys.argv = ["x", TL, FILM, OUT + "_x"]; G = {}; exec(head, G); TR, grab, np, cv2, gW, gH = G["TR"], G["grab"], G["np"], G["cv2"], G["W"], G["H"]
def tl(n):
    im = np.zeros((gH, gW, 3), np.float32); w = ""
    for j, L in enumerate(TR):
        for a, b, i, sp, p, col in L:
            if a <= n < b:
                g = grab(p, int((i + n - a) * sp + 1e-6), j > 0)
                if j == 0: w = os.path.basename(p)
                if g is None: continue
                if j == 0: im = g
                else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
    return np.clip(im, 0, 255).astype(np.uint8), w
J = [(s, x, r) for s, u in USE for x in u for r in (.15, .5, .85)]
with ThreadPoolExecutor(8) as ex: P = list(ex.map(lambda j: tl(int((j[1][1] + (j[1][2] - j[1][1]) * j[2]) * 24)), J))
R = []; 
for i in range(0, len(J), 3):
    s, x, _ = J[i]; row = np.hstack([cv2.resize(P[i + q][0], (620, 349), interpolation=cv2.INTER_AREA) for q in range(3)]); bar = np.zeros((44, row.shape[1], 3), np.uint8); cv2.putText(bar, f"{s}  {x[0]} {tc(x[1])}-{tc(x[2])}  {P[i][1]}", (6, 17), 0, .5, (255, 210, 80), 1, cv2.LINE_AA); cv2.putText(bar, x[3].encode("ascii", "replace").decode()[:215], (6, 37), 0, .47, (230, 230, 230), 1, cv2.LINE_AA); R.append(np.vstack([bar, row])); print(s, x[0], tc(x[1]), tc(x[2]), "|", x[3][:400])
n = 8
for q in range(0, len(R), n): cv2.imwrite(f"{OUT}{q // n + 1}.jpg", np.vstack(R[q:q + n])[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
print(len(R), "uses")
