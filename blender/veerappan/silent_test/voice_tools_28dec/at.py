"""at.py CH "first words" ...: where a line starts in its chapter in V8 (line start, line end, picture code)"""
import sys, os; A = sys.argv[1:]; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); sys.argv = ["x", "none"]
import silent_test_v8 as V8
for q in A:
    k, w = q.split(":", 1); X = V8.timed8(k); S = V8.segs8(k)
    for x in X:
        if x[2] and V8.B.clean(x[2]).startswith(w): s = next(z for z in S if z[0] - .01 <= x[0] < z[1] - .01); print(f"{k}@{x[0]:.1f} to {x[1]:.1f} | {s[2]} from {s[0]:.1f} to {s[1]:.1f} | {x[2][:60]}")
