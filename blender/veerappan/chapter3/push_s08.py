"""CH03_S08, the jail wall (v3 of the seasons: dry_b, half the colour out of the dry ground): 1 slow push over the 4K season stills (stills/s08_jail-wall_v4_still_4k_<season>.png).
evening: 13 s, zoom 1.00 to 1.05 ("And the people they arrested?"). seasons: 28 s, the push goes on from 1.05 to 1.15 while rain, winter light, dry heat and rain pass (1996 to 1999), each melting into the next over 2 s. 1 s spare at both ends.
python push_s08.py evening|seasons <out.mp4>"""
import os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/motion/_kit")); import acv_push as A, acv_grade as G
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stills"); what, out = sys.argv[1:3]; assert not os.path.exists(out), "never overwrite"
L = lambda s: A.load(f"{D}/s08_jail-wall_v4_still_4k_{s}.png"); TO, FPS = (.56, .42), 24
if what == "evening": S, z0, z1, n = [L("evening")], 1.0, 1.05, 13 * FPS
else: r = L("rain"); S, z0, z1, n = [r, L("winter"), L("dry_b"), r], 1.05, 1.15, 28 * FPS
hold, mix = n / len(S), 2 * FPS; tmp = out + ".part.mp4"; p = subprocess.Popen(G._enc_cmd(tmp, FPS, 14), stdin=subprocess.PIPE)
for i in range(n):
    k = min(int(i / hold), len(S) - 1); src = S[k]; e = (i - ((k + 1) * hold - mix / 2)) / mix; b = ((i - (k * hold - mix / 2)) / mix)
    if k + 1 < len(S) and e > 0: w = e * e * (3 - 2 * e); src = S[k] * (1 - w) + S[k + 1] * w
    elif k > 0 and b < 1: w = b * b * (3 - 2 * b); src = S[k - 1] * (1 - w) + S[k] * w
    f = np.clip(A.frame(src, TO, z0 * (z1 / z0) ** (i / (n - 1)), ss=2), 0, 1); f = G.grain(f, 1.0, np.random.default_rng(800000 + i)); p.stdin.write((f * 255 + .5).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait() == 0; os.rename(tmp, out); print("done", out, n)
