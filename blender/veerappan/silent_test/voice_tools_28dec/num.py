"""num.py CH[:from-to] ...: the lines of a chapter with their number, V8 time, seconds, picture"""
import sys, os; A = sys.argv[1:]; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); sys.argv = ["x", "none"]
import silent_test_v8 as V8; B = V8.B; n = 0; f = lambda t: "%d:%02d" % (t // 60, t % 60)
for k in B.ORDER:
    S = V8.segs8(k)
    for a, b, x, s in V8.timed8(k):
        if x:
            q = next((z for z in S if z[0] - .01 <= a < z[1] - .01), None)
            if any(z.split(":")[0] == k and (":" not in z or int(z.split(":")[1].split("-")[0]) <= n <= int(z.split("-")[1])) for z in A): print(f"{n:3d} {f(B.start(k) + a)} {b - a:4.1f}s {(q[2] if q else '')[:24]:24} {B.clean(x)}")
            n += 1
        elif any(z.split(":")[0] == k and (":" not in z or int(z.split(":")[1].split("-")[0]) <= n <= int(z.split("-")[1])) for z in A): print(f"    {f(B.start(k) + a)} {b - a:4.1f}s   [pause]")
