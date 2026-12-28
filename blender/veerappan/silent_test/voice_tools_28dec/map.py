import sys, os, json; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D)
import voice_on_film_v1 as F, numpy as np
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; L, Dur = F.lines(); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); m = F.match(L, W); f = lambda t: "%d:%04.1f" % (t // 60, t % 60)
off = [(l["a"], W[x[0]][0] - l["a"], x[2]) for l, x in zip(L, m) if x]; o = np.array([q[1] for q in off]); print("lines", len(L), "found", len(off), "| recording minus film, s: median %.2f, 5%% %.2f, 95%% %.2f, min %.2f, max %.2f" % (np.median(o), *np.percentile(o, (5, 95)), o.min(), o.max()))
for k in dict.fromkeys(l["k"] for l in L):
    q = [W[x[0]][0] - l["a"] for l, x in zip(L, m) if x and l["k"] == k]; n = sum(l["k"] == k for l in L); print(f"  {k:5} found {len(q):3d} of {n:3d} | offset first {q[0]:6.2f} median {np.median(q):6.2f} last {q[-1]:6.2f} | min {min(q):6.2f} max {max(q):6.2f}")
print("sure below .85:", sum(1 for x in m if x and x[2] < .85), "| not found:")
for l, x in zip(L, m):
    if not x: print("   ", l["k"], f(l["a"]), l["text"])
json.dump([(l["k"], round(l["a"], 2), round(l["b"], 2), l["text"], x) for l, x in zip(L, m)], open(S + "map.json", "w", encoding="utf8"), ensure_ascii=False)
