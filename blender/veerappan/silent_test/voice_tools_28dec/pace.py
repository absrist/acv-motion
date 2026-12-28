import json, sys, os, numpy as np; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D); sys.argv = ["x", "none"]
import silent_test_v7 as V7; B = V7.B
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); R = json.load(open(S + "onsets.json"))
# natural stop between 2 sentences inside 1 line (nothing made them wait there)
g = []; cm = []
for m in M:
    if m[4]:
        for i in range(m[4][0], m[4][1]):
            d = W[i + 1][0] - W[i][1]; e = W[i][2][-1:]
            if e in ".?!": g.append(d)
            elif e == ",": cm.append(d)
g, cm = np.array(g), np.array(cm); print("stop between sentences inside a line: n %d, median %.2f s, 75 %% %.2f, 90 %% %.2f | at a comma %.2f" % (len(g), np.median(g), np.percentile(g, 75), np.percentile(g, 90), np.median(cm)))
sp = sum(r[1] - r[0] for r in R if r); words = sum(len(m[3].split()) for m in M); print("speaking %.1f min, %d words, %.0f words a minute while speaking" % (sp / 60, words, words / sp * 60))
tot = {}; P = 0
for k in B.ORDER:
    T = B.timed(k); a = B.start(k); p = sum(x[1] - x[0] for x in T if not x[2]); n = sum(1 for x in T if x[2]); s = sum(r[1] - r[0] for r, m in zip(R, M) if r and m[0] == k); tot[k] = (T[-1][1], s, n, p); P += p
print("planned silences ([Beat] and the like): %.1f min; film now %.1f min" % (P / 60, sum(v[0] for v in tot.values()) / 60))
for name, gap, slow, keep in (("as fast as this reading", float(np.median(g)) + .15, 1.0, 1.0), ("with room to breathe (0.8 s after every line)", .8, 1.0, 1.0), ("told slowly (12 % slower, 1.0 s after every line)", 1.0, 1.12, 1.0)):
    L = {k: v[1] * slow + v[2] * gap + v[3] * keep for k, v in tot.items()}; t = sum(L.values()); print(f"{name}: {int(t // 3600)}:{int(t // 60) % 60:02d}:{int(t % 60):02d} |", " ".join(f"{k} {v / 60:.1f}" for k, v in L.items()))
