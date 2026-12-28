"""when exactly is a word spoken? python -I checks/word_at.py Open "33" "Dimbam" "old house" ...  -> seconds in the chapter and on the film (V8; MOD=silent_test_v9 with its CUTS works too). Word times: Whisper, about 0.1 s right"""
import os, sys, json, importlib
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE); A = sys.argv[1:]; sys.argv = ["x", "none"]
M = importlib.import_module(os.environ.get("MOD", "silent_test_v8")); B = M.B; L = json.load(open(HERE + "/voice_v7_lines.json", encoding="utf8")); W = json.load(open("C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/raw_v7.wav.words.json", encoding="utf8"))
k = A[0]; T = [(a, x) for a, b, x, s in B.timed(k) if x]; keep = getattr(M, "KEPT", None) or range(len(L)); n0 = sum(len([1 for y in B.timed(q) if y[2]]) for q in B.ORDER[:B.ORDER.index(k)]); I = list(keep)[n0:n0 + len(T)]
for w in A[1:]:
    for (a, x), i in zip(T, I):
        l = L[i]; Q = [q for q in W if l["a"] - .15 <= (q[0] + q[1]) / 2 <= l["b"] + .15]; s = [q[2].strip(" .,?!\"'").lower() for q in Q]; p = w.lower().split()
        for j in range(len(s) - len(p) + 1):
            if s[j:j + len(p)] == p: t = a + max(0, Q[j][0] - l["a"]); print(f"{w:16} {t:7.2f} in {k}, film {int((B.start(k) + t) // 60)}:{(B.start(k) + t) % 60:05.2f}, {t - a:.2f} s into: {l['text'][:70]}")
