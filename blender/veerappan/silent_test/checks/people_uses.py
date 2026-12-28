"""people_uses.py <timeline name> <film.mp4> <out prefix>: every use of a scene with people (by the words in KEY, add new ones): the timeline's picture at 15 %, 50 %, 85 %, with the words spoken there (PC, 28 Dec 2026)"""
import sys, os, collections, json
from concurrent.futures import ThreadPoolExecutor
D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; TL, FILM, OUT = sys.argv[1:4]; os.chdir(D); sys.path[:0] = [D, D + "/checks"]; sys.argv = ["x", "none"]; os.environ["MOD"] = "silent_test_v8"
import silent_test_v8 as M
T3, B = M.T3, M.B; tc = lambda t: "%d:%02d" % (t // 60, t % 60)
src = open(D + "/timeline_every_shot_v1.py", encoding="utf8").read(); head = src.split("S = [s for s in TR[0]")[0]; sys.argv = ["x", TL, FILM, OUT + "_x"]; G = {}; exec(head, G); TR, grab, np, cv2, gW, gH = G["TR"], G["grab"], G["np"], G["cv2"], G["W"], G["H"]
KEY = "field-house bus-stop in-the-bus past-the-inspector guest-house_v6 men-look men-check he-comes mirror doors-close police-wait van-far cab-with after-the-van camera-on-a-rock negatives march night-walk last-light car-behind car-drives path-at-night runway day-108 5-men made-to-sit farm-people path-with-a-torch tent-in-white yoga track_v creek S18 two-cameras board shadow men-on xfire empty-path".split()
LN = []
for k in B.ORDER:
    for r in B.timed(k):
        if r[2]: LN.append((B.start(k) + r[0], B.start(k) + r[1], r[2], k))
def tl(n):
    im = np.zeros((gH, gW, 3), np.float32)
    for j, L in enumerate(TR):
        for a, b, i, sp, p, col in L:
            if a <= n < b:
                g = grab(p, int((i + n - a) * sp + 1e-6), j > 0)
                if g is None: continue
                if j == 0: im = g
                else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
    return np.clip(im, 0, 255).astype(np.uint8)
C = [(a / 24, b / 24, os.path.basename(p)) for a, b, i, sp, p, col in TR[0]]; X = [c for c in C if any(q in c[2] for q in KEY)]; print(len(C), "pictures,", len(X), "with people (by name)")
J = [(c, r) for c in X for r in (.15, .5, .85)]
with ThreadPoolExecutor(8) as ex: P = list(ex.map(lambda j: tl(int((j[0][0] + (j[0][1] - j[0][0]) * j[1]) * 24)), J))
R = []
for i in range(0, len(J), 3):
    c = J[i][0]; w = " / ".join(t for x, y, t, k in LN if x < c[1] - .1 and y > c[0] + .1); ch = next((k for x, y, t, k in LN if y > c[0] + .1), "?"); row = np.hstack([cv2.resize(P[i + q], (480, 270), interpolation=cv2.INTER_AREA) for q in range(3)]); bar = np.zeros((40, row.shape[1], 3), np.uint8)
    cv2.putText(bar, f"{ch} {tc(c[0])}-{tc(c[1])}  {c[2]}", (6, 15), 0, .46, (255, 210, 80), 1, cv2.LINE_AA); cv2.putText(bar, w.encode("ascii", "replace").decode()[:190], (6, 33), 0, .42, (230, 230, 230), 1, cv2.LINE_AA); R.append(np.vstack([bar, row])); print(ch, tc(c[0]), tc(c[1]), c[2], "|", w[:230])
while len(R) % 2: R.append(np.zeros_like(R[0]))
n = 12
for q in range(0, len(R), n): B_ = R[q:q + n]; cv2.imwrite(f"{OUT}{q // n + 1}.jpg", np.vstack([np.hstack(B_[z:z + 2]) for z in range(0, len(B_), 2)])[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 86])
