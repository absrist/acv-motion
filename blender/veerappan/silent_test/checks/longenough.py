"""for every passage of the silent film: how many seconds it lasts, how many the clip has, and at which speed the silent test plays it"""
import sys, json, os, re
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B, N = V5.T3, V5.B, V5.N; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
L = {e["name"]: e for e in json.load(open(V + "render_queue_27dec.json", encoding="utf-8"))}
bad = []
for ch in B.ORDER:
    prev = None
    try: S = T3.segs(ch)
    except Exception as x: print(ch, "?", x); continue
    for row in S:
        q, e, p, l = row[:4]; m = T3.parse(p)
        if not m or not os.path.exists(T3.wc(m[0])): prev = None; continue
        prev = T3.Mov(p, e - q, prev); d = e - q; n = T3.length(m[0]) if callable(getattr(T3, "length", None)) else None
        bad.append((prev.sp, ch, q, e, d, p, n, prev.a, l))
bad.sort(key=lambda z: z[0]); print(len(bad), "passages with moving pictures")
for sp, ch, q, e, d, p, n, a, l in bad:
    if sp < .82: print(f"{sp:.2f} {ch:4} {mm(q)}-{mm(e)} {d:5.1f} s  {p[:22]:22} clip {n if n is None else round(n, 1)} s from {a:.1f} | {l[:80]}")
