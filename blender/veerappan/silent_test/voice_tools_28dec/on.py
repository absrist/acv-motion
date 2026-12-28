import sys, os, json, wave, numpy as np; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D)
import voice_on_film_v1 as F
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); w = wave.open(S + "raw_v7.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; h = int(.01 * sr); e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); sp = np.convolve(e, np.ones(3) / 3, "same") > -68
f = lambda t: "%d:%04.1f" % (t // 60, t % 60); R = []
for k, a, b, t, m in M:
    if not m: R.append(None); continue
    s, en = W[m[0]][0], W[m[1]][1]; i, j = int(s * 100), min(len(sp) - 1, int(en * 100)); on = np.where(sp[max(0, i - 12):j + 15])[0]
    if len(on) < 5: R.append((s, en)); continue
    # first voice that belongs to the line: skip lone clicks (under 60 ms)
    r = np.split(on, np.where(np.diff(on) > 12)[0] + 1); r = [q for q in r if len(q) >= 6] or [on]; g = r[0]
    if len(r) > 1 and (r[1][0] - r[0][-1]) > 90 and len(r[0]) < 18: g = r[1]
    R.append(((max(0, i - 12) + g[0]) / 100, (max(0, i - 12) + r[-1][-1] + 1) / 100))
d = np.array([r[0] - m[1] for r, m in zip(R, M) if r]); print("voice begins minus line's time: 0.5%% %.2f 2%% %.2f 10%% %.2f median %.2f 90%% %.2f" % tuple(np.percentile(d, (.5, 2, 10, 50, 90))))
json.dump(R, open(S + "onsets.json", "w")); D5 = [np.percentile([r[0] - m[1] for r, m in zip(R, M) if r and lo <= m[1] < lo + 600], (2, 10, 50)).round(2).tolist() for lo in range(0, 5100, 600)]; print("per 10 minutes (2 %, 10 %, middle):", D5)
low = sorted((r[0] - m[1], f(m[1]), m[3][:60], f(r[0])) for r, m in zip(R, M) if r)[:8]; print(*low, sep="\n")
for k in dict.fromkeys(m[0] for m in M):
    q = [(r[1] - r[0], m[2] - m[1], len(m[3].split())) for r, m in zip(R, M) if r and m[0] == k]; s, p, n = map(sum, zip(*q)); print(f"  {k:5} speaking {s:6.1f} s, lines were planned {p:6.1f} s ({s / p * 100:.0f} %), {n / s * 60:.0f} words a minute while speaking")
