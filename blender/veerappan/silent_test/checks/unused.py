"""unused.py : for every clip of the silent film: its length, where it is used (part, time, seconds of the clip) and which stretch of at least 5 s nobody has seen yet"""
import sys
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B, N = V5.T3, V5.B, V5.N; mm = lambda t: f"{int(t // 60)}:{t % 60:02.0f}"; U = {}
for k in B.ORDER:
    prev = None
    for a, b, c, w, *_ in T3.segs(k):
        if c[:2] in ("S:", "T:", "G:") or c in ("K", ""): prev = None; continue
        try: n = T3.parse(c)[0]; m = T3.Mov(c, b - a, prev); prev = m; U.setdefault(n, []).append((m.a, min(m.D, m.a + (b - a) * m.sp), k, a))
        except Exception as e: U.setdefault(c, []).append((0, 0, k + "?" + str(e)[:40], a))
for n in sorted(U, key=lambda n: (B.ORDER.index(U[n][0][2].split("?")[0]), U[n][0][3])):
    try: D = T3.length(n)
    except Exception: continue
    g, t = [], 0
    for a, b, *_ in sorted(U[n]) + [(D, D, "", 0)]:
        if a - t >= 5: g.append(f"{t:.0f}-{a:.0f}")
        t = max(t, b)
    if g: print(f"{n:12s} {D:5.1f} s  used " + ", ".join(f"{k} {mm(x)} [{a:.0f}-{b:.0f}]" for a, b, k, x in U[n]) + "   UNSEEN " + ", ".join(g))
