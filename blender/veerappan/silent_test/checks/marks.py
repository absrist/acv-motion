"""Reads the marks the user copied from the watching page (lines like "0:29:41  bored  (VI THE MOUSTACHE, picture PLAYER)") and says for each what was heard and seen there.
  python -I checks/marks.py <marks.txt> [V8|V7]        (cwd = silent_test; needs the ComfyUI python because of cv2)
People press late: the words of the last 15 seconds are shown. Marks closer than 40 s to each other are 1 place. "expected" = one of the places in my_weak_spots_28dec.md (written before they watched, times of V7, moved to V8 here)."""
import sys, os, re; A = sys.argv[1:]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); os.chdir(HERE); sys.argv = ["x", "none"]
import silent_test_v8 as V8, voice_on_film_v1 as F; B = V8.B; film = (A[1] if len(A) > 1 else "V8").upper(); sec = lambda s: sum(int(x) * 60 ** i for i, x in enumerate(reversed(s.split(":")))); f = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
def lines(T, start, segs):
    o = []
    for k in B.ORDER:
        s0 = start(k); S = segs(k)
        for a, b, x, s in T(k):
            if x: q = next((z for z in S if z[0] - .01 <= a < z[1] - .01), None); o.append((s0 + a, s0 + b, k, B.clean(x), q[2] if q else "", q[4] if q else ""))
    return o
def world(v):
    B.timed, B.start = (V8.timed8, st8) if v == "V8" else (V8.T7, V8.start7); r = lines(B.timed, B.start, V8.segs8 if v == "V8" else V8.segs7); B.timed, B.start = V8.timed8, st8; return r
st8 = B.start; L8, L7 = world("V8"), world("V7"); L = L8 if film == "V8" else L7; assert [l[3] for l in L8] == [l[3] for l in L7]
def move(t):                                            # a time of V7 -> the same words in V8
    i = max((j for j, l in enumerate(L7) if l[0] <= t + .01), default=0); a, b = L7[i][:2]; u = min(1, (t - a) / (b - a)); return L8[i][0] + u * (L8[i][1] - L8[i][0])
W = []
for r in open("checks/my_weak_spots_28dec.md", encoding="utf8"):
    m = re.match(r"\| *(\d+)? *\|? *([^|]*?)(\d+:\d\d)(?: to (\d+:\d\d))?[^|]*\| *([^|]*)\|", r)
    if m: a = sec(m[3]); b = sec(m[4]) if m[4] else a + 30; W.append(((move(a), move(b)) if film == "V8" else (a, b)) + (m[2].strip(" ,"), m[5].strip()[:110]))
TXT = open(A[0], encoding="utf8").read(); PIC = {}; [PIC.setdefault(sec(m[1]), m[2]) for m in re.finditer(r"(\d+:\d\d:\d\d)[^\n]*?picture (\w+)\)", TXT)]
M = sorted((sec(m[1]), m[2].strip()) for m in re.finditer(r"(\d+:\d\d:\d\d)\s+(bored|didn't understand|don't like the picture|line sounds wrong)", open(A[0], encoding="utf8").read())); G = []
for t, k in M:
    if G and t - G[-1][-1][0] < 40: G[-1].append((t, k))
    else: G.append([(t, k)])
odd = [r for r in TXT.splitlines() if re.search(r"\d+:\d\d:\d\d", r) and not re.search(r"bored|didn't understand|don't like the picture|line sounds wrong", r)]; odd and print("NOT READ:", odd)
print(f"{len(M)} marks in {len(G)} places, film {film}; per kind:", {k: sum(q == k for _, q in M) for k in sorted({q for _, q in M})}); hit = set()
for g in G:
    t0, t1 = g[0][0], g[-1][0]; w = [i for i, x in enumerate(W) if x[0] - 5 <= t1 and t0 <= x[1] + 15]; hit |= set(w); print(f"\n== {f(t0)}" + (f" to {f(t1)}" if t1 > t0 else "") + "  " + ", ".join(k + (f" [{PIC[t]}]" if t in PIC else "") for t, k in g) + ("   (expected: " + "; ".join(W[i][3] for i in w) + ")" if w else "   (not expected)"))
    for a, b, k, x, p, nr in L:
        if b > t0 - 15 and a <= t1 + .5: print(f"   {f(a)} {k} {nr or '':>3} {p[:34]:34} {x[:110]}")
print("\nexpected, but no mark:"); [print(f"   {f(x[0])} to {f(x[1])} {x[2]}: {x[3]}") for i, x in enumerate(W) if i not in hit]
