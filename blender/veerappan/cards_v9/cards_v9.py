"""Every name, place, date, quote, number and book card of version 9 as its own see-through layer, timed to the word in the voice (PC, 2 Jan 2027; the user's first inputs and answers of 2 January).
  PY cards_v9.py plan                 which card when (writes silent_test/v9_cards.json), warnings
  PY cards_v9.py png [name ...]       the cards as see-through pictures -> 05 Videos/Graphics/Cards v1/png
  PY cards_v9.py files                the same under their full names, a folder for each chapter -> 05 Videos/Graphics/Cards v1/<chapter>: stills; the 6 labels that follow somebody as clips
card_list.json = the list of 2 January (227 cards; number n). OV = what differs from the automatic layout. Kinds: P name, L place or court, D date, Q exact words, S statement, N number, X label with a line, M part of a map, B book.
One thing at a time: 2 cards never share a zone (T top, B bottom left, M middle); cards wait until the chapter's title is gone."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "silent_test")]; ARG = list(sys.argv); sys.argv = ["x", "none"]
import look as L; from look import *; import kit as K
import film_v9 as F
OUT = F.G + "Cards v1/"; PNG = OUT + "png/"; C = json.load(open(HERE + "/card_list.json", encoding="utf8")); W = F.where(); VW = json.load(open(F.SCR + "v7/voice/raw_v7.wav.words.json", encoding="utf8")); MARK = F.W9["mark"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def line(i): k, a, b = W[i]; s = F.B.start(k); return s + a, s + b
def said(i): k, a, b = W[i]; return F.B.start(k) + a + (sum(d - c for c, d in F.VOICE[i]) if i in F.VOICE else F.LINES[i]["b"] - F.LINES[i]["a"] if i not in F.NEW else max(.5, b - a - 1.0))      # when its last word is out
def cue(i, tok):
    """film time at which a word of line i is said"""
    t0, t1 = line(i); x = F.NEW.get(i); T = [norm(q) for q in (tok if isinstance(tok, (list, tuple)) else [tok])]
    if x is None or i in F.VOICE:
        l = F.LINES[i]; h = [(w[0] - l["a"], norm(w[2])) for w in VW if l["a"] - .05 <= w[0] < l["b"]]
        for q in T:
            for a, w in h:
                if q and (w == q or len(q) > 3 and w.startswith(q[:5])): return t0 + max(0., a)
        x = x or F.B.clean(F.LINES[i]["text"])
    S = x.split(); n = [F.spoken(w) for w in S]
    for q in T:
        for j, w in enumerate(S):
            if q and (norm(w) == q or len(q) > 3 and norm(w).startswith(q[:5])): return t0 + (said(i) - t0) * sum(n[:j]) / sum(n)
    return None
def cuts(t):      # the picture that stands at film time t: (start, end, code, second in the clip at t)
    for k in F.B.ORDER:
        s = F.B.start(k)
        for z in F.segs(k):
            if s + z[0] - .01 <= t < s + z[1] - .01: m = F.T3.parse(z[2]); return s + z[0], s + z[1], z[2], ((m[1] or 0) + (t - s - z[0]) * (m[3] or 1), m[0], m[3] or 1) if m else None
fit = lambda ls, big=54, w=1180: int(min(big, w / (.535 * max(len(l) for l in ls))))
words_ = lambda s: len(s.replace("/", " ").split())
Y12 = [(237, "1995", "The law runs out."), (239, "1996", "Supreme Court: bail for most of them."), (241, "1997", "The judge starts reading the charges."), (242, "1998", "Still reading, until the end of March."), (243, "1999", "Still no room for the trial.")]
Y76 = [(674, "1989", "He notices her. They marry.|She’s 16."), (675, "1993", "She’s caught."), (677, "2000", "He comes once more.|The last time, she said.")]
DROP = {64, 74, 163, 207, 28, 29, 30, 37, 38, 39, 40, 41, 42, 54, 71, 92, 131, 142, 143, 144, 147, 156, 157, 159, 166, 168, 169, 170, 174, 179, 182, 200}      # part of a map or the calendar, a layer that already exists, or made below as a set
J = []
def add(name, i, html, a, b=None, z="M", dur=None, blur=0, fi=.45, fo=.35, track=None, run=False, kind="S", grp=None): J.append(dict(name=name, i=i, html=html, a=a, b=b, z=z, dur=dur, blur=blur, fi=fi, fo=fo, track=track, run=run, kind=kind, grp=grp))      # run: may stand over a cut
def sets():
    """cards whose rows come one after the other: every row is its own layer"""
    e = lambda i: line(i)[0]
    add("3-statements_shade", 221, dark(.50), e(221) - .1, e(225) - .05, z="0", fi=.5, grp="a")
    for i, w, l, y in ((221, "The task force", ["It’s all made up, for money."], 190), (222, "The panel", ["Some of it could be false, or exaggerated."], 350), (224, "Its finding", ["Villagers were beaten,", "and given electric shocks."], 510)): add("3-statements_" + w.lower().replace(" ", "-"), i, stmt(w, l, 150, y), e(i) + (.9 if i == 221 else .3), e(225) - .05, grp="a")
    t8 = line(379)[0] + 2.95      # the gang gets smaller: 42 sleeping mats, then 8 (no dots for people)
    add("gang_over-40", 379, shade("top", .72, 46) + big("Over 40", ["men in his gang"], 120, 52, 130), line(379)[0] + .35, t8, grp="g")
    add("gang_8-or-10", 379, shade("top", .72, 46) + big("8 or 10", ["men are left"], 120, 52, 130), t8 + .1, line(380)[0] - .05, grp="g")
    y0 = next(F.B.start("III") + z[0] for z in F.segs("III") if "v9years" in z[2]) + .1      # not over the page before
    add("years-in-jail_shade", 237, shade("low", .80, 62), max(y0, e(237) - .1), e(244) - .05, z="0", fi=.5, run=True, grp="b")
    for k, (i, y, t) in enumerate(Y12): add("years-in-jail_" + y, i, row(y, t, 150, 560 + 73 * k), max(y0 + .1, (cue(i, y) or e(i)) - .1), e(244) - .05, run=True, grp="b")
    add("special-court-1997", 241, place("Special court (TADA)", "Mysuru").replace("bottom:94px", "top:120px"), cue(241, "judge") - .1, dur=4.2, z="T")
    add("50-tried", 248, shade("left", .55, 52) + big("50", ["people were tried"], 120, 330), e(248) - .05, e(249) - .05); add("4-convicted", 249, shade("left", .55, 52) + big("4", ["were convicted"], 120, 330), e(249) - .05, e(250) - .1)
    add("task-force-camp", 664, place("Task force camp", "Tamil Nadu"), F.B.start("X") + F.TITLE["X"][0] + .2, dur=2.4, z="B", kind="first")
    add("she_shade", 674, shade("left", .66, 70), e(674) - .1, e(678) - .05, z="0", fi=.5, run=True, grp="c"); ys = (300, 300 + 98 + 34, 300 + 98 + 34 + 49 + 34)
    for k, (i, y, t) in enumerate(Y76): add("she_" + y, i, row(y, t, 150, ys[k]), (cue(i, y) or e(i)) - .1 if i != 674 else e(674), e(678) - .05, run=True, grp="c")
    b = e(417 + 5) if 422 in W else None; h = [(412, "pardon", "A pardon"), (412, ["1000", "1,000", "thousand", "crore"], "1,000 crore rupees"), (412, ["lease", "granite"], "A granite quarry, for 100 years")]; t2 = e(413)
    add("demands-1994_shade", 412, shade("low", .78, 52), e(412) - .1, e(415) - .05, z="0", fi=.5, grp="d")
    for k, (i, c, t) in enumerate(h): add("demands-1994_%d" % (k + 1), i, words([t], 120, 745 + 84 * k, 50), (cue(i, c) or e(i) + 1.3 * k), t2 - .1, grp="d")
    for k, (i, t) in enumerate(((413, "A film about his life."), (414, "With himself as the hero."))): add("demands-1994_film_%d" % (k + 1), i, words([t], 120, 790 + 92 * k, 66), e(i) + (1.0 if i == 413 else .1), e(415) - .05, grp="d")
    add("7-dead", 296, shade("left", .66, 62) + big("7", ["dead"], 120, 120), e(296) - .05, e(298) - .05, grp="e")
    for k, (i, c, t) in enumerate(((296, "chief", "The chief"), (296, "informer", "The informer"), (296, ["4", "four"], "4 men from the lorry"), (297, "Shakeel", "And Shakeel"))): add("7-dead_%d" % (k + 1), i, words([t], 120, 400 + 79 * k, 46), (cue(i, c) or e(i)) - .05, e(298) - .05, grp="e")
    add("cyanide_shade", 446, dark(.25), e(446) + 1.5, e(447) - .05, z="0", grp="f"); add("cyanide", 446, big("CYANIDE", ["It was reported"], 150, 300, 120), cue(446, "cyanide") - .1, e(447) - .05, grp="f"); add("poisoned", 446, big("POISONED", ["Veerappan claimed"], 1010, 300, 120), cue(446, "poisoned") - .1, e(447) - .05, grp="f")
    add("21-people", 586, shade("low", .99, 74) + '<div style="left:120px;bottom:84px;display:flex;align-items:flex-end"><div class="bn" style="font-size:190px;margin-right:44px">21</div><div style="padding-bottom:20px"><div class="bl">people asked</div><div class="sw" style="margin-top:6px;opacity:0">Nobody paid, they all said.</div></div></div>', e(586) - .05, e(588) - .1, grp="g")
    add("21-people_answer", 587, '<div style="left:120px;bottom:84px;display:flex;align-items:flex-end"><div class="bn" style="font-size:190px;margin-right:44px;opacity:0">21</div><div style="padding-bottom:20px"><div class="bl" style="opacity:0">people asked</div><div class="sw" style="margin-top:6px">Nobody paid, they all said.</div></div></div>', e(587) - .05, e(588) - .1, grp="g")
    add("who-fired_shade", 804, dark(.34), e(805) - .15, e(811) - .05, z="0", fi=.5, grp="h"); add("who-fired_police-chief", 805, stmt("The police chief", ["The gang fired first."], 150, 300), e(805) + .2, e(811) - .05, grp="h"); add("who-fired_officer", 807, stmt("The officer in the van", ["The grenade came first."], 150, 500), e(807) - .05, e(811) - .05, grp="h")
    add("4-men_shade", 812, dark(.34), e(812) - .15, e(816) - .05, z="0", fi=.5, grp="i")
    for k, (i, t) in enumerate(((812, "1 had wanted to leave him."), (813, "1 had wanted to go home."), (814, "1 had wanted to be the leader."), (815, "And Veerappan."))): add("4-men_%d" % (k + 1), i, words([t], 150, 330 + 87 * k, 52), e(i) - .05, e(816) - .05, grp="i")
    add("changadi-forest", 652, place("Changadi forest", "Karnataka"), e(652) + 4.35, line(653)[1], z="B"); add("8-december_ridge", 652, date("8 DECEMBER 2002", "DAY 106 / 106"), e(652) + 4.35, line(654)[0] - .1, z="T")
    add("forest-guest-house", 632, place("Forest guest house", "Boodipada, 10 km from Gajanur"), e(632) + 3.5, dur=4.4, z="B"); add("caught-once", 631, shade("left", .45, 52) + fact("1986", ["Caught, once."], 119, 300), cue(631, "1986") - .5, e(632) + 3.1); add("paid-and-got-out", 633, shade("left", .45, 52) + fact("1986", ["He paid a policeman Rs 1 lakh,", "he told a hostage, and got out."], 119, 300), e(633) + .6, e(634) + .6)
    add("what-the-officer-said", 771, label("WHAT THE OFFICER IN THE VAN SAID, A WEEK LATER"), e(771) - .05, e(774) - .05, z="B")
    for n, i in enumerate(MARK):
        if i in W: add("mark-%02d" % (n + 1), i, num(n + 1), line(i)[0] + .1, max(said(i) + .7, line(i)[0] + 2.6), z="R", fi=.3, fo=.3, run=True, kind="R")
page_quote = lambda ls, who, when, size=54: dark(.66) + quote(ls, who, when, sh=None, size=size)
OV = {124: dict(html=lambda: person("Trial court", "Gobichettipalayam, Tamil Nadu")), 220: dict(html=lambda: person("Special court (TADA)", "Mysuru")), 18: dict(blur=11, html=lambda: page_quote(["…Veerappan’s major demands have", "been money and amnesty."], "A police officer he’d once held", "7 August 2000")), 19: dict(blur=11, html=lambda: page_quote(["The demands have certainly not", "been drafted by Veerappan."], "A police officer he’d once held", "7 August 2000")),
    23: dict(html=lambda: shade("low", .7, 46) + stmt("Veerappan, to Gopal, August 2000", ["4 days on foot."], 150, 830, 60)), 16: dict(html=lambda: date2("5 AUGUST", "2000", "DAY 7 / 108")), 24: dict(html=lambda: date2("LATE AUGUST", "2000").replace("left:44px;", "left:40px;font-size:42px;")), 141: dict(html=lambda: shade("top", .84, 34) + date("MAY 2000", None)),
    93: dict(html=lambda: shade("left", .9, 76) + stmt("R. R. Gopal, September 1997", ["A cold-blooded killer."], 150, 348, 58)), 100: dict(html=lambda: shade("top", .84, 56) + stmt("Veerappan, to Gopal, August 2000", ["I’m fighting for 6 crore people."], 150, 190, 56)), 122: dict(html=lambda: shade("low", .84, 52) + quote(["We have given him that word and it is our duty", "to carry on with the work from now on."], "Pazha Nedumaran", "17 November 2000", top=690, sh=None, size=44)),
    138: dict(html=lambda: quote(["I asked him right then…", "whether he was after money.", "He said a flat no."], "Rajkumar", "30 July 2001", a=.84, size=48)),
    151: dict(html=lambda: shade("left", .9, 74) + stmt("Veerappan’s cassette. He gives no proof", ["He blames Nagappa for his", "brother’s death."], 150, 316, 56)), 167: dict(html=lambda: qright(["My family didn’t", "have an option,", "we were forced into it."], "Veerappan’s wife", "Open magazine, June 2011", x=1130, a=.8, w=80)),
    2: dict(html=lambda: shade("left", .55, 60) + stmt("Veerappan", ["Ayya, polaam.", "“Sir, let’s go.”"], 150, 330)), 6: dict(html=lambda: three("TAKEN WITH HIM", (("Govindaraj", "his son-in-law"), ("Nagesh", "a relative"), ("Nagappa Maradagi", "assistant director"))), dur=6.5),
    31: dict(html=lambda: shade("left", .5, 50) + big("11", ["women told the panel", "they’d been raped"], 120, 330)), 32: dict(html=lambda: shade("left", .5, 50) + big("1", ["case proven,", "the panel found"], 120, 330)), 33: dict(html=lambda: shade("top", .72, 46) + big("66", ["people killed in shoot-outs with the task force"], 120, 52, 150)), 34: dict(html=lambda: shade("top", .72, 46) + big("36", ["of these deaths are suspicious, the panel found"], 120, 52, 150)),
    60: dict(x=(1290, 470, 1290, 530), tr="car", html=lambda: namebox("The chief’s car", "6 people", 1290, 470)), 61: dict(x=(150, 200, 560, 262), tr="lorry", html=lambda: namebox("The lorry", "22 policemen in plain clothes", 150, 200)), 63: None,
    77: dict(html=lambda: shade("left", .5, 55) + big("15 hours", ["through the forest"], 120, 380, 120), at=-.1, dur=3.4), 76: dict(cue="farm"), 85: dict(x=(1330, 190, 1330, 250), tr="officer", html=lambda: namebox("A police officer", "Taken hostage", 1330, 190)), 86: None, 87: None, 97: None, 98: None,
    102: dict(html=lambda: shade("left", .62, 56) + huge("You go.", ["Rajkumar", "To his son-in-law,", "Govindaraj"])), 103: dict(html=lambda: shade("left", .62, 62) + stmt("Rajkumar’s message home, 17 October 2000", ["I’ll be back soon.", "Don’t worry."], 150, 380, 60)), 105: dict(html=lambda: qright(["To listen to Bhanu in", "chaste Kannada was", "music to my ears."], "Dr Rajkumar", "16 November 2000")), 106: dict(html=lambda: person("Bhanu", "Introduced as a doctor from Bengaluru", right=119)),
    119: dict(html=lambda: shade("left", .5, 52) + huge("Thaatha!", ["Grandfather"], 120, 400, 104), dur=3.2), 123: dict(html=lambda: shade("left", .80, 62) + huge("Rajkumar would be\nfreed on the 13th.", ["Kolathur Mani", "He was on that trip", "To Frontline, November 2000"], 120, 360, 54)),
    130: dict(add_date="2002"), 136: None, 149: dict(html=lambda: shade("left", .45, 52) + fact("25 AUGUST 2002", ["H. Nagappa, a former minister,", "is kidnapped"], 119, 250)), 150: None, 165: dict(x=(1180, 330, 1180, 392), tr="fire", html=lambda: namebox("Veerappan", "4 or 5 men left", 1180, 330, True)),
    181: dict(z="B", html=lambda: person("A police officer", "Getting ready to join the gang", right=119)), 185: dict(x=(1150, 110, 1190, 226), tr="driver", html=lambda: namebox("The driver", "A policeman", 1150, 110)), 186: dict(line=772, x=(150, 120, 330, 236), tr="officer", html=lambda: namebox("The officer", "2 guns, 3 grenades", 150, 120)), 187: dict(z="B", html=lambda: person("Veerappan", "With 3 of his men"), dur=3.6),
    189: dict(z="B", html=lambda: label("WHAT THE POLICE CHIEF SAID, THE NEXT DAY"), at=-.05, dur=5.5), 190: None, 191: None, 192: None, 197: dict(html=lambda: stmt("His wife, to the Madras High Court", ["Caught 3 days earlier.", "Something in", "his buttermilk."], 150, 190)), 160: dict(html=lambda: shade("left", .55, 50) + big("27", ["empty bullet shells"], 120, 400)),
    135: dict(html=lambda: dark(.74) + quote(["No money was paid to Veerappan", "for releasing Rajakumar"], "S. M. Krishna", "Chief Minister of Karnataka, September 2002", sh=None, size=56), blur=11), 203: dict(html=lambda: dark(.50) + shade("left", .80, 84) + quote(["Whatever anyone says needs to be", "substantiated with evidence."], "Shankar Bidari", "Former task force chief, December 2023", sh=None, size=50)),
    214: dict(html=lambda: shade("left", .5, 50) + film("2007", "Sandhanakaadu", ["A serial, in Tamil", "<b>Karate Raja</b> as Veerappan"], 119, 330), at=0., dur=2.9), 215: dict(html=lambda: shade("left", .5, 50) + film("2023", "The Hunt for Veerappan", ["Series, Netflix"], 119, 230, 46) + film("2023", "Koose Munisamy Veerappan", ["Series, ZEE5"], 119, 480, 46), at=3.0, dur=3.4), 216: dict(html=lambda: shade("left", .5, 60) + film("2013", "Attahasa", ["<b>Kishore</b> as Veerappan", "<b>Arjun Sarja</b> as the police chief", "<b>Nagappa Maradagi</b> as himself"], 119, 330)), 217: dict(html=lambda: shade("left", .5, 60) + film("2016", "Killing Veerappan", ["<b>Sandeep Bharadwaj</b> as Veerappan", "<b>Shiva Rajkumar</b> as the policeman"], 119, 330))}
def auto():
    for n, c in enumerate(C):
        o = OV.get(n, {})
        if n in DROP or o is None: continue
        i = o.get("line", c["i"]); k = c["k"]; w, s = c["w"], c["s"]; ls = [q.strip() for q in w.split(" / ")]; nm = f"{n:03d}"
        if i not in W: print("line is cut:", n, i, w); continue
        t0, t1 = line(i); tok = o.get("cue") or [q for q in re.split(r"[^\w,]+", w) if len(q) > 3 or q[:1].isdigit()] or [w]; at = o.get("at"); a = t0 + at if at is not None else {"D": t0 - .05, "Q": t0 + .1, "S": t0 + .1}.get(k) or (cue(i, tok) or t0) - .15; h = o.get("html"); nmz = o.get("z") or {"P": "B", "P3": "B", "L": "B", "D": "T", "X": "M"}.get(k, "M"); dur = o.get("dur") or {"P": 4.2, "L": 4.2, "P3": 6., "N": 3.9, "D": 7.}.get(k) or max(3.8, words_(w) / 2.7 + 1.3)
        if h: html = h()
        elif k == "P": html = person(w, s)
        elif k == "L": html = place(w, s)
        elif k == "D": html = date(w, s or None)
        elif k == "Q": html = quote(ls, w and s, c["x"], size=fit(ls), a=.88)
        elif k == "S": html = shade("left", .84, 70) + stmt(s + (", " + c["x"][0].lower() + c["x"][1:] if c["x"] and not c["x"][:1].isdigit() and len(s + c["x"]) < 48 else ""), ls, 150, 380 - 32 * len(ls), fit(ls, 56))
        elif k == "N": html = shade("left", .55, 52) + big(w, [s], 120, 400, 190 if len(w) < 6 else 130)
        else: print("no layout", n, k); continue
        tr = None
        if o.get("tr"): p0, p1, code, m = cuts(max(a, t0) + .2); js = json.load(open(f"{HERE}/track/{m[1]}.json"))[o["tr"]]; tr = dict(ax=o["x"][2], ay=o["x"][3], pts=js, clip=m[1], sec=m[0], sp=m[2], t=max(a, t0) + .2)
        add(nm + "_" + re.sub(r"[^a-z0-9]+", "-", (ls[0] + ("" if k != "D" else "")).lower()).strip("-")[:38], i, html, a, None, nmz, dur, o.get("blur", 0), track=tr, kind=k, run=k in "QS")
        if o.get("add_date"): add(nm + "_date", i, date(o["add_date"]), t0 - .05, None, "T", 7., kind="D")
def settle():
    R = sorted(J, key=lambda c: c["a"]); T = {k: (F.B.start(k), F.B.start(k) + F.TITLE[k][1] - .25) for k in F.TITLE}
    for c in R:
        p = cuts(c["a"] + .05)
        if p and p[2] == "K" and c["b"] is None and p[1] - c["a"] < 5: c["a"] = p[1] + .05      # no label on a black picture
        for k, (s0, s1) in T.items():
            if s0 - .2 <= c["a"] < s1 and c["z"] != "R" and c["kind"] != "first": c["a"] = s1; c["late"] = True
        p = cuts(c["a"] + .05); c["a"] = p[1] + .05 if p and p[1] - c["a"] < .6 and c["b"] is None else c["a"]; p = cuts(c["a"] + .05); c["a"] = max(c["a"], p[0] + .05) if p and c["a"] < p[0] + .05 else c["a"]
        if c["b"] is None:
            c["b"] = c["a"] + c["dur"]; p = cuts(c["a"] + .1)
            if p and p[1] < c["b"] and not (c["run"] and p[1] - c["a"] < 2.6): c["b"] = p[1] - .02 if p[1] - c["a"] >= 1.9 or not c["run"] else c["b"]
    for z in "TBM":
        Z = [c for c in R if c["z"] == z]
        for i, c in enumerate(Z):
            for d in Z[i + 1:]:
                if c["grp"] and c["grp"] == d["grp"]: continue
                if d["a"] < c["b"] + .05:
                    if d["a"] - c["a"] >= 2.0: c["b"] = d["a"] - .05
                    else: w = d["b"] - d["a"]; d["a"] = c["a"] + 2.6; c["b"] = d["a"] - .05; d["b"] = max(d["b"], d["a"] + min(w, 3.2)); d["moved"] = True
    for c in R:      # exact words need the whole left side: no name box under them
        if c["kind"] in ("Q",) or c["name"][:3] in ("097",):
            for d in R:
                if d["z"] == "B" and d["a"] < c["b"] and d["b"] > c["a"]:
                    if d["a"] <= c["a"] - 1.9: d["b"] = c["a"] - .05
                    elif d["b"] >= c["b"] + 1.9: d["a"] = c["b"] + .05
                    else: d["clash"] = c["name"]
    return R
def plan():
    sets(); auto(); R = settle(); f = lambda t: "%d:%04.1f" % (t // 60, t % 60); O = []
    old = [(F.B.start(k) + o.a, F.B.start(k) + o.b, w) for k in F.B.ORDER for o, (_, _, _, w) in zip(F.ov_old(k, F.segs(k)), F.N.OVER.get(k, []))]; zo = lambda w: "T" if w[:2] == "D:" else "B"
    for c in R:
        n = sum(len(re.sub(r"<[^>]+>", " ", c["html"]).split()) for _ in (0,)); bad = []
        if c["b"] - c["a"] < 1.7 and c["z"] != "R": bad.append("SHORT")
        if c.get("clash"): bad.append("UNDER " + c["clash"])
        for a, b, w in old:
            if zo(w) == c["z"] and a < c["b"] - .1 and b > c["a"] + .1: bad.append("OLD " + w)
        p = cuts((c["a"] + c["b"]) / 2); c["bad"] = bad
        if "-v" in ARG or bad: print(f(c["a"]), "%4.1f" % (c["b"] - c["a"]), c["z"], c["name"], "| line", c["i"], "|", p[2][:26] if p else "", "|", "; ".join(bad), "late" if c.get("late") else "", "moved" if c.get("moved") else "")
        e = dict(a=round(c["a"], 3), b=round(c["b"], 3), png=PNG + c["name"] + ".png", name=c["name"], i=c["i"], z=c["z"], kind=c["kind"], blur=c["blur"], out=c["fo"]); e["in"] = c["fi"]
        if c["track"]: e["track"] = c["track"]
        O.append(e)
    O.sort(key=lambda e: (e["z"] != "0", e["a"])); json.dump(O, open(F.HERE + "/v9_cards.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=0); print(len(O), "cards,", sum(bool(c["bad"]) for c in R), "with a warning"); return R
def png(names):
    R = plan(); D = {c["name"]: c["html"] for c in R if not names or any(c["name"].startswith(n) for n in names)}; K.render(D, PNG[:-1]); [os.remove(PNG + f) for f in os.listdir(PNG) if f.endswith(".html") or f == "list.json"]
KIND = {"P": "name", "P3": "name", "L": "place", "D": "date", "Q": "quote", "S": "statement", "N": "number", "X": "label", "B": "book", "R": "source-number", "first": "place"}
def file(c):
    """where a card's layer stands: 05 Videos/Graphics/Cards v1/CH06/CH06_line-0436_quote_karnataka-government-should-accept_v1.mov"""
    k = W[c["i"]][0]; h = {"Open": "OPENING", "End": "ENDING"}.get(k) or "CH%02d" % F.B.ORDER.index(k); n = re.sub(r"^\d{3}_", "", c["name"]); return f"{OUT}{h}/{h}_line-{c['i']:04d}_{KIND.get(c['kind'], 'statement')}_{n}_v1." + ("mov" if c.get("track") else "png")
def files(names=()):
    """the cards under their full names, in a folder for each chapter: stills (in Premiere they can be pulled to any length, a dissolve on both sides), the labels that follow somebody as clips"""
    import shutil; n = 0
    for c in json.load(open(F.HERE + "/v9_cards.json", encoding="utf8")):
        f = file(c)
        if f[-4:] == ".png" and (not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(c["png"])): os.makedirs(os.path.dirname(f), exist_ok=True); shutil.copy2(c["png"], f); n += 1
    print("cards named and copied:", n); mov([])
def mov(names):
    """every card as a see-through clip, exactly as long as it stands in the film"""
    import cv2, numpy as np, subprocess; from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1)
    C9 = [c for c in json.load(open(F.HERE + "/v9_cards.json", encoding="utf8")) if c.get("track") and (not names or any(c["name"].startswith(n) for n in names))]; ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1))
    def one(c):
        f = file(c); os.makedirs(os.path.dirname(f), exist_ok=True); n = round((c["b"] - c["a"]) * 24); tmp = f[:-4] + "_part.mov"
        if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(c["png"]), T0): return 0
        i = cv2.imread(c["png"], cv2.IMREAD_UNCHANGED).astype(np.float32); al = i[:, :, 3:] / 255; pm = i[:, :, :3] * al; old = None
        pr = subprocess.Popen([F.B.FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1920x1080", "-r", "24", "-i", "-", *"-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8 -qscale:v 9 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv".split(), tmp], stdin=subprocess.PIPE)
        for j in range(n):
            t = j / 24; q = ss((t + .018) / c["in"] + .04) if c["in"] else 1.; q = min(q, ss((n / 24 - t) / c["out"])) if c["out"] else q; dy = (1 - ss(t / c["in"])) * 9 if c["in"] else 0
            if old is not None and q >= .9999 and dy < .02 and not c.get("track"): pr.stdin.write(old); continue
            P, Q = (pm, al) if dy < .02 else [cv2.warpAffine(x, np.float32([[1, 0, 0], [0, 1, dy]]), (1920, 1080), flags=cv2.INTER_LINEAR) for x in (pm, al)]; Q = Q if Q.ndim == 3 else Q[..., None]; P, Q = P * q, Q * q
            if c.get("track"): X, Y = np.zeros_like(P), np.zeros_like(Q); F.line_to(X, Y, c["track"], c["a"] + t, 1920, q); P, Q = X * (1 - Q) + P, Y * (1 - Q) + Q
            o = np.concatenate([np.clip(P / np.maximum(Q, 1e-4), 0, 255), Q * 255], 2); o = np.where(Q > 1e-3, o, 0); o = (o + .5).astype(np.uint8).tobytes(); pr.stdin.write(o); old = o if q >= .9999 and dy < .02 else old
        pr.stdin.close(); assert pr.wait() == 0, f; os.replace(tmp, f); return os.path.getsize(f)
    T0 = 0
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex: r = list(ex.map(one, C9))
    print(len(C9), "layers,", sum(1 for x in r if x), "new,", round(sum(r) / 1e9, 2), "GB ->", OUT)
if __name__ == "__main__": {"plan": lambda a: plan(), "png": png, "files": files}[ARG[1]]([a for a in ARG[2:] if a != "-v"])
