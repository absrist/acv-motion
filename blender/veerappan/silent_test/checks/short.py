import sys, json, os, re, glob
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B, N = V5.T3, V5.B, V5.N; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
tot = 0
for ch in B.ORDER:
    prev = None
    for row in T3.segs(ch):
        q, e, p, l = row[:4]; m = T3.parse(p)
        if not m or not os.path.exists(T3.wc(m[0])): prev = None; continue
        prev = T3.Mov(p, e - q, prev); d = e - q; av = prev.D - prev.a
        if m[3]: continue                          # its own speed was given on purpose (a standing page)
        short = d - av
        if short > 1.0:
            tot += short; t0 = q + av; src = str(N.MOV.get(m[0], "?")); src = re.sub(r"[\[\]']", "", src).split("/")[-1][:46]
            print(f"\n{ch:4} {mm(q)}-{mm(e)}  needs {d:4.1f} s, has {av:4.1f} s, SHORT {short:4.1f} s  {p}  ({src})")
            for a, b, w, *_ in B.timed(ch):
                if w and b > q and a < e: print("      ", mm(a), "   " if a < t0 else ">>>", w[:120])
print("\ntotal short", round(tot), "s")
