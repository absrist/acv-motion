import json, sys, os, difflib, re; D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; os.chdir(D); sys.path.insert(0, D)
import voice_on_film_v1 as F
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; M = json.load(open(S + "map.json", encoding="utf8")); W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); f = lambda t: "%d:%04.1f" % (t // 60, t % 60); used = [False] * len(W)
for m in M:
    if m[4]:
        for i in range(m[4][0], m[4][1] + 1): used[i] = True
print("words recorded", len(W), "in the script", sum(len(m[3].split()) for m in M), "not inside a line:", used.count(False)); i = 0; n = 0
while i < len(W):
    if used[i]: i += 1; continue
    j = i
    while j + 1 < len(W) and not used[j + 1]: j += 1
    nx = next((m for m in M if m[4] and m[4][0] > j), None); pv = [m for m in M if m[4] and m[4][1] < i][-1:]; n += 1; print(f"{f(W[i][0])}-{f(W[j][1])} '{' '.join(w[2] for w in W[i:j + 1])}'  | after: ...{(pv[0][3][-38:] if pv else '')} | before: {(nx[3][:44] if nx else '')}"); i = j + 1
print(n, "places")
