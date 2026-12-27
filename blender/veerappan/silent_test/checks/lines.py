import sys
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B = V5.T3, V5.B; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
for k in sys.argv[1:]:
    ch, a, b = k.split(":"); print("==", ch)
    for x in B.timed(ch):
        if float(a) <= x[0] <= float(b): print("  ", mm(x[0]), [str(y)[:110] for y in x[1:]])
