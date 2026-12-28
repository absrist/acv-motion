import json, numpy as np
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); Q = json.load(open(S + "islands.json")); G, come = [[tuple(q[:2]) for q in g] for g in Q["G"]], Q["come"]; L = lambda k: M[k][3]
def ck(k, s): assert L(k).startswith(s), (k, L(k))
ck(79, "Sandalwood"); G[79] = [G[80][0]]; G[80] = G[80][1:]
ck(201, "Policemen"); ck(202, "They've been told"); G[201].append(G[202][0]); G[202] = G[202][1:]
ck(280, "Bail was"); ck(281, "The next day"); G[280] = G[280][:-1]; G[281] = [(1564.58, 1566.01)]
ck(405, "So why would a poacher"); print("405:", G[405]); G[405] = [(a, min(b, 2289.62)) for a, b in G[405] if a < 2289.6]
for k, s in ((323, "Gopal's hoping"), (382, "He stays"), (682, "She doesn't know"), (746, "A hospital in Salem")): ck(k, s); G[k] = G[k][:-1]
for k in (504, 562): print(k, L(k), G[k], [(round(w[0], 2), w[2]) for w in W if come[k] - .5 < w[0] < come[k] + 4])
for k in (883, 834, 201, 75, 382, 603, 495): print(k, L(k), [(round(a, 2), round(b, 2)) for a, b in G[k]], [(round(w[0], 2), w[2]) for w in W if come[k] - .3 < w[0] < G[k][-1][1] + .5])
ck(883, 'For the man who'); G[883] = G[883][:2]; R = [(g[0][0], max(q[1] for q in g)) for g in G]; n = [len(L(k).split()) for k in range(len(M))]; print("speech with its inner stops: %.1f min; words a minute inside the lines %.0f" % (sum(b - a for a, b in R) / 60, sum(n) / sum(b - a for a, b in R) * 60))
gap = [(b2 - a2, k) for k, g in enumerate(G) for (a1, a2), (b2, _) in zip(g, g[1:])]; v = np.array([q[0] for q in gap]); print("stops inside lines: over 1.2 s:", [(round(q, 1), k, L(k)[:40]) for q, k in gap if q > 1.2][:20])
slow = [(round(n[k] / (R[k][1] - R[k][0]) * 60), k, L(k)[:46], [round(q, 1) for q in R[k]]) for k in range(len(M))]; print("slowest:", sorted(slow)[:12]); print("fastest:", sorted(slow)[-8:])
json.dump([dict(k=m[0], text=m[3], a=r[0], b=r[1]) for m, r in zip(M, R)], open("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test/voice_v7_lines.json", "w", encoding="utf8"), ensure_ascii=False, indent=0); print("written", len(R))
