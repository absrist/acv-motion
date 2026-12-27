import sys, os
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B, N = V5.T3, V5.B, V5.N; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
for k in sys.argv[1:]:
    ch, a, b = k.split(":"); print("==", ch)
    for row in T3.segs(ch):
        q, e, p, l = row[:4]
        if e > float(a) and q < float(b): print("  ", mm(q), mm(e), f"{e - q:5.1f}", p[:44].ljust(44), "|", l[:90])
