"""The whole script against everything that was heard, word by word in one line-up; prints the lines where words really differ (names that Whisper hears wrongly are left out as far as they sound alike)."""
import json, re, difflib, sys, functools
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); import voice_on_film_v1 as F
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v7/voice/"; W = json.load(open(S + "raw_v7.wav.words.json", encoding="utf8")); L = json.load(open("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test/voice_v7_lines.json", encoding="utf8"))
A = [(t, i) for i, l in enumerate(L) for t in F.toks(l["text"])]; H = [(t, w[0]) for w in W for t in F.toks(w[2])]; print(len(A), "words in the script,", len(H), "heard")
snd = lambda x: re.sub(r"(.)\1+", r"\1", re.sub(r"[aeiouyhw]", "", x.replace("ph", "f").replace("ck", "k").replace("c", "k").replace("z", "s").replace("v", "w").replace("b", "p").replace("d", "t").replace("g", "k").replace("j", "k").replace("m", "n")))
@functools.lru_cache(None)
def cost(a, b):
    if a == b: return 0.
    r = difflib.SequenceMatcher(None, a, b).ratio()
    if len(a) > 3 and len(b) > 3 and (r >= .6 or (snd(a) and snd(a) == snd(b))): return .35
    return .7 if r >= .5 and min(len(a), len(b)) > 2 else 1.5
n, m = len(A), len(H); BW = 260; INF = 1e9; prev = {j: j * 1. for j in range(BW + 1)}; back = []
for i in range(1, n + 1):
    c = int(i * m / n); lo, hi = max(0, c - BW), min(m, c + BW); cur = {}; bk = {}
    for j in range(lo, hi + 1):
        d = prev.get(j - 1, INF) + (cost(A[i - 1][0], H[j - 1][0]) if j else INF); u = prev.get(j, INF) + 1; l = cur.get(j - 1, INF) + 1; v = min(d, u, l); cur[j] = v; bk[j] = 0 if v == d else 1 if v == u else 2
    prev = cur; back.append(bk)
i, j = n, m; P = []
while i or j:
    k = back[i - 1].get(j, 2) if i else 2
    if k == 0: i -= 1; j -= 1; P.append((i, j))
    elif k == 1: i -= 1; P.append((i, None))
    else: j -= 1; P.append((None, j))
P.reverse(); D = {}; cur = 0
for a, h in P:
    if a is not None: cur = A[a][1]
    x, y = A[a][0] if a is not None else "", H[h][0] if h is not None else ""
    if x and y and cost(x, y) <= .7: D.setdefault(cur, []).append(("=", x, y))
    else: D.setdefault(cur, []).append(("!", x, y))
o = []
for i, l in enumerate(L):
    R = D.get(i, []); r = []; q = None
    for t, x, y in R + [("=", "", "")]:
        if t == "!": q = q or [[], []]; x and q[0].append(x); y and q[1].append(y)
        elif q: r.append((" ".join(q[0]), " ".join(q[1]))); q = None
    r = [(a, b) for a, b in r if not (a and b and difflib.SequenceMatcher(None, a.replace(" ", ""), b.replace(" ", "")).ratio() > .62)]
    if r: o.append((i, r))
print(len(o), "lines"); json.dump(o, open(S + "differ.json", "w")); [print(f"{i:3d} {L[i]['k']:4} {L[i]['text'][:120]} || " + " ; ".join(f"[{a}] -> [{b}]" for a, b in r)) for i, r in o]
