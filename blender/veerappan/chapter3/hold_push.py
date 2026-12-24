"""A clip that has to run longer than its render: the clip, then a melt into a 4K still of its own frame, and a slow push on that still which starts from standing (Mac, 24 Dec; PC's message of 22:49, a and b).
  python -I hold_push.py <frames folder> <clip's fps frame the still was taken from> <still_4k.png> <first,last frame of the melt> <seconds in all> <u,v the push goes to> <zoom a second, e.g. .004> <out.mp4>
  python -I hold_push.py ... --test <out.jpg> 12 13 14 20     single frames on 1 sheet instead of the mp4
Without a 4K still yet: give the 1080p frame, the test works the same."""
import os, sys, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/motion/_kit")); import acv_push as A, acv_grade as G
D, fs, still, mm, sec, to, rate, out = sys.argv[1:9]; m0, m1 = map(int, mm.split(",")); P = tuple(map(float, to.split(","))); rate = float(rate); FPS = 24; N = round(float(sec) * FPS)
S = A.load(still); assert m0 < m1 <= len([f for f in os.listdir(D) if f.startswith("f_")])
def pic(i):                                                      # i from 0; the clip's file is i + 1
    f = i + 1; w = np.clip((f - m0) / (m1 - m0), 0, 1); w = w * w * (3 - 2 * w); u = max(0, f - m0) / FPS; z = (1 + rate) ** (u * u / 6 if u < 3 else u - 1.5)      # 3 s to get up to speed
    a = A.load(f"{D}/f_{f:04d}.png") if w < 1 else 0; b = A.frame(S, P, z, ss=2) if w > 0 else 0; return np.clip(a * (1 - w) + b * w, 0, 1)
if "--test" in sys.argv:
    k = sys.argv.index("--test"); o = [cv2.resize(pic(round(float(t) * FPS)), (960, 540), interpolation=cv2.INTER_AREA) for t in sys.argv[k + 2:]]; print([round(float(x.mean() * 255), 1) for x in o])
    if len(o) % 2: o.append(np.zeros_like(o[0]))
    cv2.imwrite(sys.argv[k + 1], (np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)])[..., ::-1] * 255).astype(np.uint8), [1, 92]); sys.exit()
assert not os.path.exists(out), "never overwrite"; tmp = out + ".part.mp4"; p = subprocess.Popen(G._enc_cmd(tmp, FPS, 14), stdin=subprocess.PIPE)
for i in range(N): p.stdin.write((G.grain(pic(i), 1.0, np.random.default_rng(900000 + i)) * 255 + .5).clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait() == 0; os.rename(tmp, out); print("done", out, N)
