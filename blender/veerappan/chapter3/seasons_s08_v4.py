"""CH03_S08, the jail wall's 4 seasons, v4: every season and its rain follow the spoken years (PC, 24 Dec 22:49, c). When the voice is recorded, make both again with its times.
rain (1996) - winter light, there when "1997" is said - dry heat, there just before "1998" - rain again, coming in on "1999".
  python -I seasons_s08_v4.py wall <out.mp4> <1997> <1998> <1999> <seconds>        the 3 times = seconds after the shot starts (build_ch03_timing_draft_v2.py times)
  python -I seasons_s08_v4.py rain <out.mov> <1997> <1998> <1999> <seconds>        its rain, see-through, same length
  python -I seasons_s08_v4.py test <out.jpg> <1997> <1998> <1999> <seconds> 5 10 ...   single frames with the rain on them"""
import os, sys, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/motion/_kit"), HERE]
import acv_push as A, acv_grade as G, rain_layer_s08 as R
what, out = sys.argv[1:3]; t97, t98, t99, sec = map(float, sys.argv[3:7]); FPS = 24; N = round(sec * FPS); TO = (.56, .42)
MELT = [(t97 - .9, t97 + .5), (t98 - 1.6, t98 - .2), (t99, t99 + 1.6)]; assert MELT[0][1] < MELT[1][0] and MELT[1][1] < MELT[2][0]
ss = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); w = lambda k, t: ss((t - MELT[k][0]) / (MELT[k][1] - MELT[k][0]))
R.level = lambda i: max(1 - w(0, i / FPS), w(2, i / FPS))
if what != "rain":
    L = lambda s: A.load(f"{HERE}/stills/s08_jail-wall_v4_still_4k_{s}.png"); S = [L("rain"), L("winter"), L("dry_b")]; S.append(S[0])
def wall(i):
    t = i / FPS; k = sum(t >= m[0] for m in MELT); src = S[k] if k == 0 or t >= MELT[k - 1][1] else S[k - 1] * (1 - w(k - 1, t)) + S[k] * w(k - 1, t)
    return np.clip(A.frame(src, TO, 1.05 * (1.15 / 1.05) ** (t / 28), ss=2), 0, 1)
if what == "test":
    o = []
    for t in map(float, sys.argv[7:]): i = round(t * FPS); a = R.alpha(i)[..., None]; o.append(cv2.resize(wall(i) * 255 * (1 - a) + np.array(R.COL, np.float32) * a, (960, 540), interpolation=cv2.INTER_AREA))
    if len(o) % 2: o.append(np.zeros_like(o[0]))
    cv2.imwrite(out, np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)])[..., ::-1], [1, 90]); sys.exit()
assert not os.path.exists(out), "never overwrite"; tmp = out + ".part" + os.path.splitext(out)[1]
if what == "wall":
    p = subprocess.Popen(G._enc_cmd(tmp, FPS, 14), stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write((np.clip(G.grain(wall(i), 1.0, np.random.default_rng(800000 + i)), 0, 1) * 255 + .5).astype(np.uint8).tobytes())
else:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{R.W}x{R.H}", "-r", str(FPS), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", tmp], stdin=subprocess.PIPE)
    F = np.empty((R.H, R.W, 4), np.uint8); F[..., :3] = R.COL
    for i in range(N): F[..., 3] = (R.alpha(i) * 255 + .5).astype(np.uint8); p.stdin.write(F.tobytes())
p.stdin.close(); assert p.wait() == 0; os.rename(tmp, out); print("done", out, N)
