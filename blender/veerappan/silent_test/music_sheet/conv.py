import json, re
O = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/sheet8/"; A = json.load(open(O + "v7.json", encoding="utf8")); C = json.load(open(O + "v8.json", encoding="utf8"))
P = "S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/"
sec = lambda s: sum(float(x) * 60 ** i for i, x in enumerate(reversed(s.split(":")))); f = lambda t: "%d:%02d" % (int(t + .5) // 60, int(t + .5) % 60); f1 = lambda t: "%d:%04.1f" % (t // 60, t % 60)
def line(k, t):
    """V7 chapter time -> (V8 chapter time, line spoken there or the next one)"""
    a = A[k]["timed"]; c = C[k]["timed"]; o = 1 if c[0][2] is None and len(c) == len(a) + 2 else 0
    for j, (x, y, s) in enumerate(a):
        if x <= t < y or j == len(a) - 1:
            u, v = c[j + o][:2]; q = min(1, (t - x) / (y - x)); nx = next((z[2] for z in a[j:] if z[2]), "(end)")
            return u + q * (v - u), ("" if s else "> ") + nx, t - x
def pic(k, t):
    """a moment in the picture: same clip, same second of the clip"""
    for z in A[k]["segs"]:
        if z[0] <= t < z[1] and z[4]:
            q = z[5] + (t - z[0]) * z[6]; L = [w for w in C[k]["segs"] if w[4] and w[4] == z[4]]
            for w in L:
                u = w[0] + (q - w[5]) / w[6]
                if w[0] - .05 <= u <= w[1] + .05: return u, z[4], q
            return None, z[4], [(w[2], round(w[0], 1), round(w[1], 1)) for w in L] or "not there: " + str([w[2] for w in C[k]["segs"] if w[0] <= line(k, t)[0] < w[1]])
    return None, "still or nothing", ""
if __name__ == "__main__":
    k = None; names = {"Cold open": "Open", "Chapter I and": "I", "Chapter II,": "II", "Chapter III,": "III"}
    for fn in ("Music sheet - cold open to Chapter III v1.md", "Music sheet - Chapters IV to the Ending v2.md"):
        for l in open(P + fn, encoding="utf8"):
            if l.startswith("## "):
                h = l[3:]; k = next((v for n, v in names.items() if h.startswith(n)), None) or next((q for q in A if h.startswith(q + ",")), None) or ("End" if h.startswith("The Ending") else None); print("##", k, h.strip()); continue
            if not l.startswith("|") or not k or k == "III": continue
            c = [x.strip() for x in l.strip().strip("|").split("|")]; t = re.findall(r"\d+:\d\d(?:\.\d)?", c[0])
            if not t: continue
            r = [line(k, sec(x)) for x in t]; print(c[0].replace("*", ""), "->", " to ".join(f(x[0]) for x in r), "| film", f(C[k]["start"] + r[0][0]), "|", c[1][:48], "||", r[0][1][:60], "(+%.1f)" % r[0][2], *(["// " + r[1][1][:40] + " (+%.1f)" % r[1][2]] if len(r) > 1 else []))
