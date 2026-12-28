import json, numpy as np
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); Q = json.load(open(S + "islands.json")); G = Q["G"]; come = Q["come"]
isl = [(a, b, k) for k, g in enumerate(G) for a, b, p in g]; A = np.array([i[0] for i in isl]); Bb = np.array([i[1] for i in isl]); K = np.array([i[2] for i in isl]); mis = {}
for i, m in enumerate(M):
    if not m[4]: continue
    for j in range(m[4][0], m[4][1] + 1):
        c = (W[j][0] + W[j][1]) / 2; h = np.flatnonzero((A - .02 <= c) & (Bb + .02 >= c))
        if len(h) and K[h[0]] != i: mis.setdefault((i, int(K[h[0]])), []).append((round(W[j][0], 1), W[j][2]))
print("words that lie in another line's piece:", sum(map(len, mis.values())), "in", len(mis), "lines")
for (i, k), v in list(mis.items())[:40]: print(f"  line {i} '{M[i][3][-44:]}' -> piece of line {k} '{M[k][3][:36]}' | {v[:6]} | sub of {i} {come[i]:.1f}, of {i + 1} {come[i + 1] if i + 1 < len(come) else 0:.1f}")
n = next(i for i, m in enumerate(M) if m[3] == "Sandalwood."); print("Sandalwood:", come[n - 1], come[n], come[n + 1], "pieces before/after:", G[n - 1], G[n], G[n + 1][:4], "Whisper", [W[j] for j in range(M[n][4][0] - 6, M[n][4][1] + 5)] if M[n][4] else None)
