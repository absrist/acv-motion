"""python build2.py <scratchpad> <out.html>  - the page "Your answers: what changes" """
import sys, json, base64, cv2, re, os
from concurrent.futures import ThreadPoolExecutor
S, OUT = sys.argv[1], sys.argv[2]; M = S + "/marks/"; ns = {}; exec(open(M + "plan.py", encoding="utf8").read(), ns); nl = {}; exec(open(M + "newlines.py", encoding="utf8").read().split("if __name__")[0], nl); D = json.load(open(M + "data.json", encoding="utf8")); L = {r["i"]: r for r in D["lin"]}; C = json.load(open(S + "/cards/list/cards_v2.json", encoding="utf8"))
NAME = {"Open": "Opening", "I": "I The cassette", "II": "II The hut", "III": "III The jail", "IV": "IV The petition", "V": "V The new moon", "VI": "VI The moustache", "VII": "VII The medallion", "VIII": "VIII The verdict", "IX": "IX The minister", "X": "X The northern star", "XI": "XI The cataract", "XII": "XII The ambulance", "End": "The grave"}
sec = lambda t: sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":")))); f = lambda t: "%d:%02d" % (t // 60, t % 60) if t < 3600 else "%d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)
you = {int(a): b.strip() for a, b in re.findall(r"^Scene (\d+) at [^\n]*?(?<=\d): ([^\n]*)", open(M + "answers_2jan.txt", encoding="utf8").read(), re.M)}
uri = lambda im, w, h, q: "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), [1, q])[1]).decode()
path = lambda c: S + ("/v9pics/" if c[0] == "P" else "/cards/v9/mix/") + c[2:] + ".png"; allp = sorted({c for p in ns["PL"] for c in p[3]} | {c for p in ns["FI"] for c in p[2]}); bt = sorted({t for p in ns["PL"] for t in p[1]}, key=sec)
def old(t):
    v = cv2.VideoCapture(S + "/v10/film_v3.mp4"); v.set(cv2.CAP_PROP_POS_MSEC, sec(t) * 1000 + 300); ok, x = v.read(); assert ok; return uri(x[0:585, 120:1160], 560, 315, 80)
with ThreadPoolExecutor(8) as ex: NEW = dict(zip(allp, ex.map(lambda c: uri(cv2.imread(path(c)), 1280, 720, 85), allp))); OLD = dict(zip(bt, ex.map(old, bt)))
CUTOF = {4: [150], 6: [171, 172, 173, 174], 31: [417, 418, 419, 420, 421], 41: [460, 461], 57: [549, 550, 551, 552], 87: [822, 823]}; SC = nl["SCENE"]; used = set(); scenes = []
WALK, WC, COWS, CC = (os.environ.get(k, "") for k in ("WALK", "WALKCLIP", "COWS", "COWCLIP"))
for nn, ts, what, new, clip in ns["PL"]:
    li = {}
    for n in nn:
        li.update(SC.get(n, {})); li.update({i: None for i in CUTOF.get(n, [])})
    used |= set(li); what = what.replace("/*WALK*/", WALK).replace("/*COWS*/", COWS); clip = (tuple(WC.split("|")) if WC else None) if clip == "/*WALKCLIP*/" else (tuple(CC.split("|")) if CC else None) if clip == "/*COWCLIP*/" else clip; assert what
    ch = next(x for x in reversed(D["lin"]) if x["a"] <= sec(ts[0]) + .9)["k"]
    scenes.append(dict(n=" and ".join(map(str, nn)), id="Scene " + " and ".join(map(str, nn)) + " at " + ts[0], t=" and ".join(ts) if len(nn) > 1 else ts[0] if len(ts) < 2 else ts[0] + " to " + ts[-1] if sec(ts[-1]) > sec(ts[0]) else ts[0], ch=NAME[ch], you=[you[n] for n in nn], what=what, old=[[t, sec(t), OLD[t]] for t in ts], pics=[NEW[c] for c in new], clip=clip, cut=what.startswith("Cut"), lines=[[f(L[i]["a"]), L[i]["x"], li[i]] for i in sorted(li)]))
scenes.sort(key=lambda s: int(s["n"].split()[0]))
ALL = nl["ALL"]; rest = [i for i in sorted(ALL) if i not in used]; row = lambda i, w="": [f(L[i]["a"]), L[i]["x"], ALL[i]] + ([w] if w else [])
ours = {n: v for n, v in SC.items() if n not in {x for p in ns["PL"] for x in p[0]}}; own = sorted({i for v in ours.values() for i in v} | (set(nl["CUT"]) - used)); he = sorted(nl["HE"]); mk = sorted(nl["MARK"]); fa = sorted(nl["FACT"]); assert set(rest) == set(own) | set(he) | set(mk) | set(fa), set(rest) ^ (set(own) | set(he) | set(mk) | set(fa))
G = [dict(title="Clear who \u201che\u201d is", what="You asked for this in scene 15. So I went through the whole film.", rows=[row(i) for i in he], why=False), dict(title="With the small number on screen", what="1 source has this detail. The voice just tells it, and the number shows where it's from.", rows=[row(i) for i in mk], why=False),
     dict(title="Closer to what was really said", what="I compared every line with its source again. These didn't match exactly.", rows=[row(i, nl["FACT"][i][1]) for i in fa], why=True), dict(title="The cuts you chose, and the scenes you left open", what="Most of these follow the idea from the last page.", rows=[row(i) for i in own], why=False)]
KN = {"P": "Name", "L": "Place or court", "D": "Date", "Q": "Exact words", "S": "Statement", "N": "Number", "M": "On the map or calendar", "X": "Label on a person", "B": "Book or film"}; V = lambda t: t.replace(" / ", " ")
def P3(t): q = t.split(" / "); return ", ".join(f"{a} ({b[0].lower() + b[1:]})" for a, b in zip(q[::2], q[1::2]))
cards = [[c["tm"] if c["t"] < 3600 else f(c["t"]), "P" if c["k"] == "P3" else c["k"], ("\u201c" + V(c["w"]).strip() + "\u201d") if c["k"] == "Q" else P3(c["w"]) if c["k"] == "P3" else V(c["w"]), ". ".join(x for x in (V(c["s"]), c["x"]) if x), c["line"]] for c in C]
first = [dict(title=a, what=b, pics=[NEW[c] for c in p]) for a, b, p in ns["FI"]]; a_ = sum(1 for i in used if ALL.get(i)); cu = sum(1 for i in ALL if ALL[i] is None)
data = dict(scenes=scenes, first=first, w=dict(a=a_, cut=cu, o=sum(1 for i in rest if ALL[i]), g=G), cards=cards, kinds=KN, buy=ns["BUY"], open=96 - sum(len(p[0]) for p in ns["PL"]))
t = open(M + "page2.html", encoding="utf8").read().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")); open(OUT, "w", encoding="utf8", newline="\n").write(t); print("page", round(len(t) / 1e6, 1), "MB", len(scenes), "scene cards", sum(len(s["pics"]) for s in scenes), "new pictures", len(bt), "old", "| words: answers", a_, "cut", cu, "others", len(rest), [len(g["rows"]) for g in G], "| cards", len(cards), "| open scenes", data["open"], "| no words", [s["n"] for s in scenes if not s["you"][0]])
