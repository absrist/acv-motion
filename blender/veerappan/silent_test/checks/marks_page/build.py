import sys, json, base64, cv2, os, html
from concurrent.futures import ThreadPoolExecutor
S = sys.argv[1]; OUT = sys.argv[2]; M = S + "/marks/"; ns = {}; exec(open(M + "content.py", encoding="utf8").read(), ns); D = json.load(open(M + "data.json", encoding="utf8")); CU = json.load(open(M + "cuts.json")); seg, lin, marks = D["seg"], D["lin"], D["marks"]
f = lambda t: "%d:%02d" % (t // 60, t % 60); hm = lambda t: "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60) if t >= 3600 else f(t)
NAME = {"Open": "Opening", "I": "I The cassette", "II": "II The hut", "III": "III The jail", "IV": "IV The petition", "V": "V The new moon", "VI": "VI The moustache", "VII": "VII The medallion", "VIII": "VIII The verdict", "IX": "IX The minister", "X": "X The northern star", "XI": "XI The cataract", "XII": "XII The ambulance", "End": "The grave"}
KIND = {"don't like the picture": "p", "didn't understand": "u", "line sounds wrong": "l", "bored": "b"}
keys = list(ns["C"]); first = {f(m["t"]): m["t"] for m in reversed(marks)}; T0 = [first[k] for k in keys]; assert T0 == sorted(T0); scenes = []; jobs = []
cutof = {}
for n, g in enumerate(CU["g"]):
    for i in g[1]: cutof[i] = n
for q, k in enumerate(keys):
    t0 = T0[q]; t1 = T0[q + 1] if q + 1 < len(keys) else 1e9; ms = [m for m in marks if t0 <= m["t"] < t1]; ts = sorted({m["t"] for m in ms}); last = ts[-1]; pts = [(t0 - 5, 0), (t0 - 2.5, 0)] + [(t, 1) for t in ts[:4]] + [(last + 2.5, 0)]
    if len(ts) > 2: pts = pts[1:]
    s = seg[ms[0]["j"]]; ch = next(x for x in reversed(seg) if x["a"] <= t0 + .9)["k"]; since = t0 - max(x["a"] for x in seg if x["a"] <= t0 + .9)
    W = [l for l in lin if l["b"] > t0 - 9 and l["a"] < last + 3]; cur = {max((l for l in lin if l["a"] <= t + .3), key=lambda l: l["a"])["i"] for t in ts}
    see, idea, grp = ns["C"][k]; pics = []
    for t, hit in pts: jobs.append((len(scenes), len(pics), t)); pics.append([hm(t), hit, round(t, 2), None])
    scenes.append(dict(n=q + 1, t=hm(t0) + (" to " + hm(last) if last > t0 else ""), ch=NAME[ch], k=sorted({KIND[m["kind"]] for m in ms}, key="pulb".index), see=see, idea=idea, g=grp, pics=pics, words=[[l["x"], l["i"] in cur] for l in W], early=since < 1.3))
def shot(J):
    v = cv2.VideoCapture(S + "/v10/film_v3.mp4"); o = []
    for a, b, t in J: v.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, x = v.read(); assert ok; x = cv2.resize(x[0:585, 120:1160], (520, 292), interpolation=cv2.INTER_AREA); o.append((a, b, "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", x, [1, 80])[1]).decode()))
    return o
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(shot, [jobs[len(jobs) * q // 6:len(jobs) * (q + 1) // 6] for q in range(6)]):
        for a, b, u in r: scenes[a]["pics"][b][3] = u
groups = []
for key, title, what, idea in ns["G"]:
    L = [s for s in scenes if s["g"] == key]; ex4 = [next(p for p in s["pics"] if p[1]) for s in L]; ex4 = [ex4[i] for i in sorted({round(j * (len(ex4) - 1) / 3) for j in range(4)})] if len(ex4) > 4 else ex4
    groups.append(dict(key=key, title=title, what=what, idea=idea, n=[s["n"] for s in L], times=[s["t"].split(" to ")[0] for s in L], ex=[[p[0], p[2], p[3]] for p in ex4]))
cuts = [dict(ch=NAME[g[0]], t=hm(lin[g[1][0]]["a"]), sec=g[2], why=w, lines=[lin[i]["x"] for i in g[1]], m=any(next((e for e in lin if e["i"] == i + 1), lin[i])["a"] > m["t"] - 1.5 >= lin[i]["a"] - 1.5 for i in g[1] for m in marks)) for g, w in zip(CU["g"], ns["CUTWHY"])]
one = [[hm(lin[i]["a"]), lin[i]["x"], x] for i, x in ns["ONE"].items()]; stay = [[hm(lin[i]["a"]), lin[i]["x"], x] for i, x in ns["STAY"]]
num = {c: "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", cv2.resize(cv2.imread(M + f"num_{c}.png"), (1120, 630), interpolation=cv2.INTER_AREA), [1, 84])[1]).decode() for c in "ABC"}
data = dict(scenes=scenes, groups=groups, cuts=cuts, one=one, stay=stay, num=num, base=CU["base"], total=round(CU["base"] - CU["all"], 1))
t = open(M + "page.html", encoding="utf8").read().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")); open(OUT, "w", encoding="utf8", newline="\n").write(t); print("page", round(len(t) / 1e6, 1), "MB", len(scenes), "scenes", sum(len(s["pics"]) for s in scenes), "pictures;", [(g["title"], len(g["n"])) for g in groups], "| cuts on a mark:", sum(c["m"] for c in cuts))
