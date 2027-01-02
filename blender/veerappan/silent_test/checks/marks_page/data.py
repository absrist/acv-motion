import sys, os, re, json, csv, collections
sys.path.insert(0, os.getcwd()); S = sys.argv[1]; sys.argv = ["x", "none"]
import silent_test_v9 as V9
T3, B = V9.T3, V9.B; sec = lambda s: sum(int(x) * 60 ** i for i, x in enumerate(reversed(s.split(":"))))
f = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
CL = list(csv.reader(open("S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/Veerappan_V8_timeline_v1_cut-list.csv", encoding="utf-8-sig")))
seg = []; lin = []
n = 0
for k in B.ORDER:
    s0 = B.start(k)
    for z in V9.segs9e(k): seg.append(dict(a=s0 + z[0], b=s0 + z[1], k=k, p=z[2], c=(T3.parse(z[2]) or [re.split(r"[@~^=]", z[2].split(":")[-1])[0]])[0], nr=z[4]))
    for a, b, x, s in B.timed(k):
        if x: lin.append(dict(a=s0 + a, b=s0 + b, k=k, x=B.clean(x), i=n)); n += 1
use = collections.Counter(s["c"] for s in seg); ch = collections.defaultdict(list); [ch[s["c"]].append(s) for s in seg]
M = [(sec(m[1]), m[2], m[3]) for m in re.finditer(r"(\d+:\d\d:\d\d)\s+(bored|didn't understand|don't like the picture|line sounds wrong)\s+\(.*?picture (\w+)\)", open(S + "/marks/marks_2jan.txt", encoding="utf8").read())]
out = []
for t, kind, pic in M:
    j = max(i for i, s in enumerate(seg) if s["a"] <= t + .9); cand = [i for i, s in enumerate(seg) if s["c"] == pic and s["a"] <= t + 1.5 and s["b"] > t - .5]; j = cand[-1] if cand else j
    out.append(dict(t=t, kind=kind, pic=pic, j=j))
json.dump(dict(seg=seg, lin=lin, marks=out), open(S + "/marks/data.json", "w", encoding="utf8"), ensure_ascii=False)
last = None
for m in out:
    s = seg[m["j"]]; L = [l for l in lin if l["b"] > m["t"] - 6 and l["a"] <= m["t"] + .6]
    print(f"{f(m['t'])} {m['kind'][:6]:6} {s['k']}{s['nr']} {s['c']} [{f(s['a'])} {s['b']-s['a']:.1f}s, {m['t']-s['a']:.1f}s in, used {use[s['c']]}x] | " + " / ".join(l["x"] for l in L))
