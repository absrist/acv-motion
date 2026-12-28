"""Where does each of the 884 lines begin and end in the recording? The user read along with V7: line k was spoken after its sub came and (nearly always) before the next one came. Speech islands by loudness, given to the line whose sub was up; Whisper's words check it."""
import sys, os, json, wave, numpy as np; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D); sys.argv = ["x", "none"]
import silent_test_v7 as V7; B = V7.B; S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"
M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); w = wave.open(S + "raw_v7.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; h = int(.01 * sr); e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
come = []      # when each sub came, in film time
for k in B.ORDER: s = B.start(k); come += [s + a for a, b, t in V7.subtimes(k)]
come = np.array(come); assert len(come) == len(M); BASE = float(os.environ.get("BASE", 2.35))
sm = np.convolve(e, np.ones(3) / 3, "same"); hi, lo = -66, -71; on = np.zeros(len(sm), bool); st = False      # speech begins over -66 dB and lasts until it falls under -71 (room: -79)
for i, v in enumerate(sm): st = v > (lo if st else hi); on[i] = st
I = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])).reshape(-1, 2); J = []
for a, b in I:
    if J and a - J[-1][1] < 12: J[-1][1] = b      # 0.12 s: a stop consonant, still the same island
    else: J.append([a, b])
J = [(a / 100, b / 100, float(e[a:b].max())) for a, b in J if b - a >= 7 and e[a:b].max() > -62]; print("islands", len(J), "speech", round(sum(b - a for a, b, _ in J) / 60, 1), "min")
G = [[] for _ in M]
for a, b, p in J:
    k = int(np.searchsorted(come + BASE, a + .12, "right")) - 1
    if k >= 0: G[k].append((a, b, p))
R = [(g[0][0], max(q[1] for q in g)) if g else None for g in G]; none = [i for i, r in enumerate(R) if not r]; print("lines without speech in their time:", len(none), [M[i][3][:40] for i in none][:12])
# Whisper's word middles against the islands of the line
bad = []
for i, (m, r) in enumerate(zip(M, R)):
    if not m[4] or not r: continue
    c = [(W[j][0] + W[j][1]) / 2 for j in range(m[4][0], m[4][1] + 1)]; inn = np.mean([r[0] - .25 <= q <= r[1] + .25 for q in c]); (inn < .6) and bad.append((i, round(float(inn), 2)))
print("lines where Whisper's words lie elsewhere:", len(bad)); d = np.array([r[0] for r in R if r]) - (come + BASE)[[i for i, r in enumerate(R) if r]]; print("reaction after the sub came: 5%% %.2f middle %.2f 95%% %.2f max %.2f" % (*np.percentile(d, (5, 50, 95)), d.max()))
wpm = [(len(m[3].split()) / (r[1] - r[0]) * 60, i) for i, (m, r) in enumerate(zip(M, R)) if r]; v = np.array([q[0] for q in wpm]); print("words a minute per line: 2%% %.0f 50%% %.0f 98%% %.0f" % tuple(np.percentile(v, (2, 50, 98)))); print("too fast (over 330) or too slow (under 55) to be true:", [(M[i][3][:34], int(q)) for q, i in wpm if q > 330 or q < 55][:30])
json.dump(dict(R=R, G=G, bad=bad, come=(come + BASE).tolist()), open(S + "islands.json", "w"))
for i, q in bad[:40]: m, r = M[i], R[i]; c0, c1 = W[m[4][0]][0], W[m[4][1]][1]; print(f"  {i} {q} | island {r[0]:.1f}-{r[1]:.1f} | Whisper {c0:.1f}-{c1:.1f} | sub {come[i] + BASE:.1f}-{(come[i + 1] + BASE) if i + 1 < len(come) else 0:.1f} | {m[3][:60]}")
