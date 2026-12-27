"""Labels and dates that stand on a black picture (a fade, a dark doorway): that looks like a mistake. Wanted only in the dark scene of XII. (28 Dec 2026: "10 KM TO GAJANUR" stood 6 seconds on black.)
  python checks/onblack.py [CH ...]            from the folder silent_test; reads the finished chapters (parts)"""
import sys, os, importlib, cv2, numpy as np
sys.path.insert(0, os.getcwd()); V6 = importlib.import_module(os.environ.get("MOD", "silent_test_v6")); B, N, T3 = V6.V5.B, V6.V5.N, V6.V5.T3; fmt = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
for ch in sys.argv[1:] or list(N.OVER):
    p = V6.O6 + f"parts/{ch}.mp4"
    if not os.path.exists(p): print("no part", ch); continue
    v = cv2.VideoCapture(p); T, S = V6.timed6(ch), T3.segs(ch)
    for first, off, dur, what in (r[:4] for r in N.OVER.get(ch, [])):
        l = next((x for x in T if x[2] and x[2].startswith(first)), None)
        if not l: continue
        t0 = l[0] + off; seg = next((s for s in S if s[0] - .01 <= t0 < s[1]), None); t1 = t0 + dur if dur else (seg[1] if seg else t0 + 5); dark = []
        for t in np.arange(t0 + .3, t1 - .05, .5):
            v.set(cv2.CAP_PROP_POS_FRAMES, int(t * 24)); ok, im = v.read()
            if ok and im[int(im.shape[0] * .12):int(im.shape[0] * .62), int(im.shape[1] * .12):int(im.shape[1] * .88)].max() < 26: dark.append(t)
        if len(dark) > 1: print(f"{ch:4} {fmt(t0)}-{fmt(t1)} {what[:52]:52} black from {fmt(min(dark))} to {fmt(max(dark))}")
print("checked")
