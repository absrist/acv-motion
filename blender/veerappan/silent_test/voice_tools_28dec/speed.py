import json, sys, os, re; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); os.chdir(sys.path[0]); sys.argv = ["x", "none"]
import silent_test_v8 as V8, voice_on_film_v1 as F; L = V8.LINES; B = V8.B; f = lambda t: "%d:%02d" % (t // 60, t % 60)
T = [(k, B.start(k) + a) for k in B.ORDER for a, b, t, s in V8.timed8(k) if t]; o = []
for k in B.ORDER: q = [l for l in L if l["k"] == k]; n = sum(len(F.toks(l["text"])) for l in q); s = sum(l["b"] - l["a"] for l in q); print(f"{k:5} {n:4d} words in {f(s)} = {n / s * 60:.0f} a minute")
for l, (k, t) in zip(L, T): n = len(F.toks(l["text"])); o.append((n / (l["b"] - l["a"]) * 60, n, k, t, l["text"]))
print("fastest:"); [print(f"  {r:.0f} {f(t)} {k} {x[:110]}") for r, n, k, t, x in sorted(o, reverse=True) if n >= 8][:1]; q = [z for z in sorted(o, reverse=True) if z[1] >= 8][:24]; [print(f"  {r:.0f} {f(t)} {k} {x[:120]}") for r, n, k, t, x in q]
print("slowest:"); q = [z for z in sorted(o) if z[1] >= 5][:14]; [print(f"  {r:.0f} {f(t)} {k} {x[:120]}") for r, n, k, t, x in q]
