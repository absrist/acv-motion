import sys, os; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); sys.argv = ["x", "none"]
import silent_test_v9 as V9; B, N = V9.B, V9.N; bad = 0
for k in B.ORDER:
    a, b = V9.s8(k), V9.segs9(k); t = V9.t8(k); u = V9.timed9(k)
    if len(a) != len(b) or any(abs(x[0] - y[0]) > .011 or abs(x[1] - y[1]) > .011 or x[2] != y[2] or x[3] != y[3] for x, y in zip(a, b)): bad += 1; print("pictures differ", k, len(a), len(b), [(x, y) for x, y in zip(a, b) if abs(x[0] - y[0]) > .011 or x[2] != y[2]][:3])
    if len(t) != len(u) or any(abs(x[0] - y[0]) > 1e-6 or x[2] != y[2] for x, y in zip(t, u)): bad += 1; print("times differ", k)
    v, w = V9.O8.get(k, []), N.OVER.get(k, [])
    if [(l, round(o, 3), d and round(d, 3), z) for l, o, d, z in v] != [(l, round(o, 3), d and round(d, 3), z) for l, o, d, z in w]: bad += 1; print("layers differ", k)
print("same as version 8" if not bad else f"{bad} differences")
