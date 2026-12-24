"""CH03_S06, M.M. Hills, long (PC, 24 Dec 23:20, point 4): the clip runs to 10 s, then 2 4K stills from the same camera carry on: the light of 10 s melts slowly into the light of 13 s. The clip's sideways drift doesn't stop dead: it dies away over about 4 s while a slow push begins.
The stills come from still_two_lights.py, 4 % wider than the clip, so there's room to drift.
  python -I hold_dusk_s06.py <frames folder> <still light 10 s> <still light 13 s> <seconds in all> <out.mp4>
  python -I hold_dusk_s06.py <...same...> --test <out.jpg> 9 9.8 10 10.2 12 16 22 28"""
import os, sys, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/motion/_kit")); import acv_push as A, acv_grade as G
D, fa, fb, sec, out = sys.argv[1:6]; FPS, W, H = 24, 1920, 1080; N = round(float(sec) * FPS); C, M0, M1 = 240, 234, 246; WIDE = 1.04; DUSK = 18.; V0, TAU, RATE = -4.6, 2., .004      # clip frame of the still, the melt, px a second at 1920 (measured), seconds, zoom a second
a, b = A.load(fa), A.load(fb)
def still(f):
    u = (f - C) / FPS; w = 1 - (1 - np.clip(u / DUSK, 0, 1)) ** 1.5; s = a if w <= 0 else a * (1 - w) + b * w; h, ww = s.shape[:2]
    dx = V0 * u if u < 0 else V0 * TAU * (1 - np.exp(-u / TAU)); v = max(u, 0); z = WIDE * (1 + RATE) ** (v * v / 6 if v < 3 else v - 1.5); k = 2 * W / (ww / z)
    m = np.float32([[k, 0, W - .5 - k * (ww / 2 - .5) + 2 * dx], [0, k, H - .5 - k * (h / 2 - .5)]]); return cv2.resize(cv2.warpAffine(s, m, (2 * W, 2 * H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (W, H), interpolation=cv2.INTER_AREA)
def pic(i):
    f = i + 1; w = float(np.clip((f - M0) / (M1 - M0), 0, 1)); w = w * w * (3 - 2 * w); return np.clip((A.load(f"{D}/f_{f:04d}.png") * (1 - w) if w < 1 else 0) + (still(f) * w if w > 0 else 0), 0, 1)
if "--test" in sys.argv:
    k = sys.argv.index("--test"); o = [cv2.resize(pic(round(float(t) * FPS)), (960, 540), interpolation=cv2.INTER_AREA) for t in sys.argv[k + 2:]]; print("level", [round(float(x.mean() * 255), 1) for x in o])
    g = lambda x: cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); q0, q1 = g(A.load(f"{D}/f_{C:04d}.png")), g(np.clip(still(C), 0, 1)); p0 = cv2.goodFeaturesToTrack(q0, 600, .01, 10); p1, st, _ = cv2.calcOpticalFlowPyrLK(q0, q1, p0, None, winSize=(31, 31)); d = (p1 - p0)[st[:, 0] == 1][:, 0]; print("still against the clip's frame 240, px at 1920: median", np.median(d, 0).round(2), "p90", np.percentile(np.abs(d), 90, 0).round(2))
    if len(o) % 2: o.append(np.zeros_like(o[0]))
    cv2.imwrite(sys.argv[k + 1], (np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)])[..., ::-1] * 255).clip(0, 255).astype(np.uint8), [1, 92]); sys.exit()
assert not os.path.exists(out), "never overwrite"; tmp = out + ".part.mp4"; p = subprocess.Popen(G._enc_cmd(tmp, FPS, 14), stdin=subprocess.PIPE)
for i in range(N): p.stdin.write((G.grain(pic(i), 1.0, np.random.default_rng(900000 + i)) * 255 + .5).clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait() == 0; os.rename(tmp, out); print("done", out, N)
