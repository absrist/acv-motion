# rows.py CHAPTER [from s] [to s]: each picture of a chapter with the exact words said over it (seconds in the chapter)
import sys, os
H = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; sys.path.insert(0, H); os.chdir(H)
import build_silent_test_v3 as T; B = T.B
sys.stdout.reconfigure(encoding="utf8")
k = sys.argv[1]; a = float(sys.argv[2]) if len(sys.argv) > 2 else 0; b = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
L = B.timed(k)
if a == 0 and b > 1e8: print("line looks like", L[0])
for s in T.segs(k):
    if s[1] < a or s[0] > b: continue
    print(f"--- {s[0]:6.1f}-{s[1]:6.1f} ({s[1]-s[0]:.1f}s)  S{s[4]}  {s[2]}")
    for l in L:
        t0, t1 = l[0], l[1]
        if t0 < s[1] - .05 and t1 > s[0] + .05: print(f"      {t0:6.1f} {t1:6.1f}  {l[2] if len(l) > 2 else ''}")
