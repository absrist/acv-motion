"""Tale Novu Guru (My head hurts, guru): the morning after New Year, everything seen through a glass of water."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from glass_kit import Glass, wide
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 228.1
B, B0 = 60 / 87.5, .366
near = lambda t: round(B0 + B * round((t - B0) / B), 3)
half = lambda t: round(B0 + B / 2 * round((t - B0) / (B / 2)), 3)
R = 68.571                                   # chorus 2 = chorus 1 + 25 bars


def L(s, o=0):
    """"word@time|word@time / word@time" -> rows of (word, time)"""
    return [[(w.rsplit("@", 1)[0].strip(), round(float(w.rsplit("@", 1)[1]) + o, 2)) for w in r.strip().split("|")] for r in s.split(" / ")]


# picture, start, how we get there, camera (from, to, ox, oy), extras
SC = [
 ("eye", 0, "cut", (1.0, 1.1, 75, 40), {}),
 ("room", half(4.5), "cut", (1.0, 1.1, 50, 55), {}),
 ("crow", half(8.1), "glass", (1.0, 1.1, 40, 40), dict(hit=[10.65])),
 ("tale", half(11.9), "cut", (1.0, 1.06, 50, 50), dict(kick=.012)),
 ("tap", near(19.6), "glassr", (1.0, 1.1, 50, 50), {}),
 ("sun", 24.85, "cut", (1.0, 1.12, 82, 25), {}),
 ("fan", half(30.25), "glass", (1.12, 1.24, 50, 45), dict(rot=7)),
 ("sock", half(35.35), "cut", (1.0, 1.1, 40, 70), {}),
 ("key", half(40.6), "glassr", (1.0, 1.1, 48, 25), {}),
 ("cooker", half(46.75), "cut", (1.0, 1.14, 75, 35), dict(hit=[48.1, 48.65, 49.05])),
 ("soul", half(52.1), "cut", (1.0, 1.08, 50, 40), dict(hit=[52.8])),
 ("heap", half(57.35), "glass", (1.0, 1.08, 50, 35), {}),
 ("curtain", half(62.85), "cut", (1.0, 1.1, 55, 35), {}),
 ("king", half(68.05), "glassr", (1.0, 1.08, 48, 30), dict(kick=.014)),
 ("mirror", half(70.95), "cut", (1.0, 1.12, 70, 40), {}),
 ("door1", half(73.7), "cut", (1.0, 1.05, 50, 40), dict(hit=[74.98])),
 ("ears", 76.3, "cut", (1.06, 1.14, 50, 40), dict(hit=[76.35])),
 ("papad", half(81.55), "glass", (1.0, 1.1, 50, 40), {}),
 ("clock", half(84.35), "cut", (1.0, 1.1, 50, 40), {}),
 ("spoon", half(87.1), "cut", (1.0, 1.1, 50, 55), {}),
 ("amma", half(92.85), "glassr", (1.0, 1.12, 68, 25), {}),
 ("mixie", half(98.9), "cut", (1.0, 1.1, 70, 40), dict(hit=[99.7])),
 ("phone", half(104.55), "glass", (1.0, 1.1, 50, 50), {}),
 ("lamp", half(109.7), "cut", (1.0, 1.08, 60, 40), dict(kick=.014)),
 ("boss", half(111.3), "cut", (1.0, 1.08, 50, 35), {}),
 ("lemon", half(115.2), "glassr", (1.0, 1.08, 50, 40), {}),
 ("coffee", half(117.9), "cut", (1.0, 1.08, 65, 40), {}),
 ("belly", half(120.4), "cut", (1.0, 1.1, 45, 45), {}),
 ("fridge", half(57.35 + R), "glass", (1.0, 1.08, 45, 50), {}),
 ("floor", half(62.85 + R), "cut", (1.04, 1.13, 50, 100), {}),
 ("king2", half(68.05 + R), "glassr", (1.0, 1.08, 50, 30), dict(kick=.014)),
 ("peas", half(70.95 + R), "cut", (1.0, 1.12, 50, 30), {}),
 ("plates", half(73.7 + R), "cut", (1.0, 1.06, 40, 45), dict(hit=[143.6])),
 ("hush", half(77.3 + R), "cut", (1.0, 1.08, 50, 45), {}),
 ("tiptoe", half(148.4), "glass", (1.0, 1.1, 50, 45), {}),
 ("cat", half(153.0), "cut", (1.0, 1.12, 50, 60), {}),
 ("lift", half(157.1), "glassr", (1.0, 1.08, 50, 45), {}),
 ("window5", half(161.5), "cut", (1.0, 1.08, 50, 35), {}),
 ("msg", half(166.9), "glass", (1.0, 1.07, 50, 100), {}),
 ("three", half(177.95), "cut", (1.0, 1.1, 50, 30), {}),
 ("jump", 180.85, "cut", (1.0, 1.08, 50, 40), dict(hit=[181.85])),
 ("stairs", half(183.6), "cut", (1.0, 1.14, 60, 40), dict(kick=.022)),
 ("door2", half(186.7), "cut", (1.0, 1.1, 50, 30), dict(kick=.022)),
 ("speaker", half(189.1), "cut", (1.0, 1.1, 75, 55), dict(kick=.022)),
 ("twist", half(192.15), "cut", (1.0, 1.1, 45, 40), dict(kick=.022)),
 ("jumpall", half(194.45), "cut", (1.0, 1.1, 50, 35), dict(kick=.022)),
 ("sax", half(197.2), "cut", (1.0, 1.1, 45, 40), dict(kick=.022)),
 ("uncle", half(199.85), "cut", (1.0, 1.1, 55, 40), dict(kick=.022)),
 ("bottle", 203.0, "cut", (1.0, 1.1, 50, 75), {}),
 ("friendsdawn", 205.9, "cut", (1.0, 1.05, 50, 40), {}),
 ("butter", 207.95, "glass", (1.0, 1.08, 50, 40), {}),
 ("appa", 210.6, "cut", (1.0, 1.1, 50, 40), {}),
 ("end", 214.7, "glassr", (1.0, 1.14, 50, 45), {}),
]
C1 = [("ತಲೆ@57.5|ನೋವು@57.85|ಗುರು,@58.32 / ಮೆಲ್ಲಗೆ@59.1|ಮಾತಾಡು@60.5", 62.7, "ice"), ("ತಲೆ@62.95|ನೋವು@63.35|ಗುರು,@63.8 / light-u@64.5|off@65.95|ಮಾಡು@66.4", 68.0, "ice"),
      ("ನಿನ್ನೆ@68.15|ರಾತ್ರಿ@68.78|king-u,@69.45", 70.9, "night"), ("ಇವತ್ತು@71.05|ನೋಡು@71.5|ಹೀಗೆ@72.05", 73.6, "day"), ("ಯಾರೋ@73.8|ಬಾಗ್ಲು@74.4|ಹಾಕಿದ್ದು?!@75.0", 77.3, "red"), ("ಮೆಲ್ಲಗೆ...@77.45|ಮೆಲ್ಲಗೆ@78.4", 80.2, "day")]
V = [
 ("ಶ್!...@4.55", 6.3, "ice"), ("ಮೆಲ್ಲಗೆ@6.8|ಗುರು,@7.3", 8.7, "ice"), ("ಮೆಲ್ಲಗೆ@10.65", 11.85, "ice"), ("ಮೆಲ್ಲಗೆ@22.0|ಗುರು,@22.6|ಮೆಲ್ಲಗೆ@23.5", 24.8, "ice"),
 ("ಕಣ್@24.96|ತೆಗ್ದೆ,@25.35|ಸೂರ್ಯ@26.2|ಬಂದು@26.7 / ಮುಖದ್@27.4|ಮೇಲೇ@28.0|ಕೂತಿತ್ತು@28.9", 30.2, "day"), ("Fan-u@30.4|ನಿಂತಿತ್ತು@30.84|ಗುರು,@31.72 / ಮನೆ@32.3|ಮಾತ್ರ@33.04|ತಿರುಗ್ತಿತ್ತು@33.6", 35.3, "day"),
 ("ಒಂದ್@35.46|ಕಾಲಲ್ಲಿ@35.95|socks-u,@36.6 / ಇನ್ನೊಂದ್@37.9|ಕಾಲು@38.6|ಖಾಲಿ@39.15", 40.5, "ice"), ("ಜೇಬಲ್ಲಿ@40.8|ಯಾರದೋ@41.4|ಬೀಗ,@42.02 / ತಲೇಲಿ@42.9|ತಮಟೆ@44.1|ಹಾವ್ಳಿ@44.6", 46.4, "day"),
 ("ಪಕ್ಕದ್ಮನೆ@46.95|cooker-u@47.6 / ಮೂರ್@48.1|ಸಲ@48.6|ಕೂಗ್ತು@49.0", 51.2, "day"), ("ಒಂದೊಂದ್@52.25|whistle-ಗೂ@52.8 / ಜೀವ@53.6|ಹೋಗಿ@54.0|ಬಂತು@54.4", 56.6, "day"),
 *C1,
 ("ಮೆಲ್ಲಗೆ...@81.75", 84.2, "ice"), ("ಮೆಲ್ಲಗೆ...@84.55", 87.0, "ice"), ("ಮೆಲ್ಲಗೆ...@87.3", 89.8, "ice"),
 ("ಅಮ್ಮಂಗೆ@93.0|ಎಲ್ಲಾ@94.16|ಗೊತ್ತು,@94.55 / ಒಂದ್@96.1|ಮಾತೂ@96.55|ಬೈಲಿಲ್ಲ@96.95", 98.8, "day"), ("ಬೇಕಂತ್ಲೇ@99.05|mixie@99.7|ಹಾಕಿದ್ರು,@100.12 / ಒಳ್ಗೆ@101.26|ಏನೂ@101.74|ಇರ್ಲಿಲ್ಲ@102.2", 104.4, "day"),
 ("ಮಚ್ಚಂಗೆ@104.7|phone@105.12|ಮಾಡ್ದೆ,@105.6 / “ನಿನ್ನೆ@106.5|ಏನಾಯ್ತೋ?”@106.9|ಅಂದೆ@107.85", 109.6, "sun"), ("“ನೀನ್@109.85|ಕುಣ್ದಿದ್@110.2|video-ಗೆ@110.7", 111.2, "night"), ("boss-u@111.35|heart-u@111.8|ಕೊಟ್ರು”@112.65|ಅಂದ@113.3", 115.1, "day"),
 ("ನಿಂಬೆಹಣ್ಣು@115.35|ಅಂದ್ರು@116.1|ಮಾಮ,@116.5", 117.85, "day"), ("coffee@118.1|ಅಂದ@118.4|ಶಿಷ್ಯ@118.76", 120.3, "day"), ("ಎಲ್ಲಾ@120.55|ಒಟ್ಟಿಗೆ@120.95|ಕುಡ್ದೆ,@121.45 / ಈಗ@122.5|ಹೊಟ್ಟೇದೂ@123.64|ವಿಷ್ಯ@124.25", 125.8, "day"),
]
V2 = [
 ("ಮೆಲ್ಲಗೆ...@153.15", 155.6, "day"), ("ಮೆಲ್ಲಗೆ...@155.9", 158.3, "day"), ("ಮೆಲ್ಲಗೆ...@158.65", 161.2, "ice"),
 ("ಸಂಜೆ@161.65|ಐದಾಯ್ತು,@162.1 / ತಲೆ@164.35|ಹಗುರ@164.7|ಆಯ್ತು@165.25", 166.8, "sun"), ("Phone-u@167.05|ಸದ್ದಾಯ್ತು,@167.6 / group-ಅಲ್ಲಿ@168.65|message-u@170.2|ಬಂತು@170.95", 172.7, "sun"),
 ("“ನಿನ್ನೇದ್@172.95|ಒಂದ್@173.35|bottle-u@173.8|ಉಳ್ದಿದೆ,@174.36 / ಎಲ್ಲಿದ್ದೀರಾ@175.15|ಮಚ್ಚಾ?”@176.4", 177.85, "sun"), ("ಮೂರ್@178.1|second-u@178.5|ಮೌನ...@179.0", 180.75, "ice"), ("ಎಷ್ಟ್@180.95|ಗಂಟೆಗೆ@181.3|ಮಚ್ಚಾ?!@181.85", 183.5, "hot"),
 ("ತಲೆ@183.75|ನೋವು@184.2|ಹೋಯ್ತು!@184.6 / ಜೋರಾಗ್@185.3|ಮಾತಾಡು!@186.85", 188.95, "hot"), ("ತಲೆ@189.24|ನೋವು@189.6|ಹೋಯ್ತು!@190.05 / Speaker-u@190.75|on@192.0|ಮಾಡು!@192.4", 194.3, "hot"),
 ("ಬೆಳಿಗ್ಗೆ@194.5|ಸತ್ತಿದ್ದೋನು@195.1 / ಎದ್ದು@196.95|ಬಂದ@197.7|ಹೀಗೆ!@198.2", 199.7, "hot"), ("ಯಾರೋ@199.95|ಬಾಗ್ಲು@200.65|ಹಾಕಿದ್ದು?@201.2", 202.95, "red"), ("ತೆಗೀರೋ@203.25|ಹಾಗೇ!@204.7", 205.85, "hot"),
 ("“ಮಜ್ಜಿಗೆ@208.05|ಕುಡಿ.@208.65", 210.4, "day"), ("ನಿಮ್ಮಪ್ಪಂಗೂ@210.7|ಅದೇ@211.5|ಕೊಟ್ಟಿದ್ದೀನಿ.”@213.25", 214.5, "day"), ("ಶ್!...@219.0", 221.4, "ice"), ("ಮೆಲ್ಲಗೆ!@224.5", 228.1, "ice"),
]
# English side remarks when nobody sings
E = [("JAN@.5|1.@.8 / TOO@1.5|BRIGHT.@1.9", 4.2, "ice"), ("QUIET@89.9|PLEASE.@90.5", 92.6, "ice"), ("HANDLE@149.3 / WITH@149.7|CARE.@150.1", 152.6, "day"), ("DAY@215.1|TWO.@215.7", 218.6, "ice")]
DROPS = [(183.7, 203.0)]
TITLE = (12.1, 19.4)
STAND = {"hush": (147.0, 148.3, 50, 1.5, False)}


def img(t, F):
    s = [x for x in SC if x[1] <= t + .12][-1][0]
    return (s if os.path.exists(os.path.join(F, s + ".jpg")) else "eye") + ".jpg"


def lines():
    c2 = [(" / ".join("|".join(f"{w}@{t:.2f}" for w, t in r) for r in L(s, R)), e + R, c) for s, e, c in C1]
    return sorted([(L(s), e, c, k) for k, G in (("v", V + c2 + V2), ("e", E)) for s, e, c in G], key=lambda q: q[0][0][0][1])


POS = {"eye": (1040, 620, 900), "lemon": (1045, 1180, 1250), "coffee": (1050, 1000, 1000), "fridge": (1060, None, 1000), "king": (1040, None, 1500), "belly": (1060, None, 1150), "speaker": (1060, 760, 1150), "floor": (1072, None, 1500, 86), "msg": (1070, None, 1700, 98)}                                     # picture -> (y bottom, x centre, max width), when the bottom is not free


def scenes(p, F, POSI=None, t1=D):
    miss = []; cut = [s[1] for s in SC] + [D]; POSI = POSI or {}
    for n, (k, t, tin, cam, o) in enumerate(SC):
        im = k + ".jpg"
        if not os.path.exists(os.path.join(F, im)): miss.append(k); im = "eye.jpg"
        nx = SC[n + 1][2] if n + 1 < len(SC) else "cut"
        p.pic(im, t, cut[n + 1] + (.4 if nx != "cut" else .02), tin, cam=cam[:2], ox=cam[2], oy=cam[3], pos=POSI.get(k, "50% 50%"), **o)
    for t in (183.72, 189.2, 194.6, 200.05): p.splash(t, flip=int(t) % 2 == 0)
    return miss


def full():
    p = Glass("tale", 1920, 1080, D, beat=B, b0=B0, bg="#0b1a22", title="Tale Novu Guru | ತಲೆ ನೋವು ಗುರು")
    F = os.path.join(K, "tale", "assets", "img"); miss = scenes(p, F)
    hit = [h for s in SC for h in s[4].get("hit", [])]
    for w, e, c, k in lines():
        a = w[0][0][1] - .12; im = img(a, F); y, x, m, sz = (POS.get(im[:-4], (None, None, None)) + (None,))[:4]; one = len(w) == 1
        p.line(w, a, e, im, c, size=sz or (190 if k == "e" else 210 if one else 158), y=y, x=x, maxw=m, en=k == "e", thump=DROPS, hit=hit)
    p.write(os.path.join(K, "tale")); print(len(SC), "scenes; missing:", miss)


# the Short: chorus 1 (57.28 to 79.22), then straight to "one bottle is left" (172.48 to 205.9): same beat, 34 bars later
A0, A1, B1, B2 = 57.28, 79.223, 172.48, 205.9
mp = lambda t: t - A0 if t < 100 else t - B1 + A1 - A0
PAN = {"heap": (42, 52), "curtain": (52, 56), "king": (44, 52), "mirror": (88, 76), "door1": (30, 78), "ears": (10, 90), "msg": (62, 50), "three": (8, 92), "jump": (20, 75), "stairs": (70, 62), "door2": (30, 62), "speaker": (30, 78), "twist": (34, 48), "jumpall": (35, 65), "sax": (36, 62), "uncle": (48, 62), "bottle": (50, 50)}


def short():
    dur = round(A1 - A0 + B2 - B1, 3); inn = lambda t: A0 - .05 <= t < A1 or B1 <= t < B2; Y = 1060
    p = Glass("tale-short", 1080, 1920, dur, beat=B, b0=0.0, bg="#0b1a22", title="Tale Novu Guru | Short")
    F = os.path.join(K, "tale", "assets", "img"); miss = []; cut = [s[1] for s in SC] + [D]; hits = []
    for n, (k, t, tin, cam, o) in enumerate(SC):
        a, b = t, cut[n + 1]
        if b <= A0 + .2 or a >= B2 or (a >= A1 and b <= B1): continue
        a = max(a, A0) if a < 100 and b < 100 else max(a, B1); b = min(b, A1) if a < 100 else min(b, B2); im = k + ".jpg"
        if not os.path.exists(os.path.join(F, im)): miss.append(k); im = "eye.jpg"
        h = [mp(x) for x in o.get("hit", [])]; hits += h
        p.tank(im, mp(a), mp(b) + (.05 if b < B2 else 0), Y, PAN.get(k, (50, 50)), kick=.03 if a > 183 else 0, hit=h)
    x = mp(183.7); p.water(0, x, Y, "#37c6f2", "#04507c", hits); p.water(x, dur, Y, "#ffcf33", "#b45200", [x], beat=(x, mp(203)))
    for w, e, c, k in lines():
        t = w[0][0][1]
        if not inn(t) or k == "e": continue
        rows = []; lim = 9.3                         # new rows for a narrow screen
        for r in w:
            rows.append([])
            for q in r:
                if rows[-1] and sum(wide(z[0]) + .24 for z in rows[-1]) + wide(q[0]) > lim: rows.append([])
                rows[-1].append(q)
        rows = [[(q[0], round(mp(q[1]), 2)) for q in r] for r in rows]; im = img(t, F); m = len(rows); size = {1: 250, 2: 230, 3: 185}.get(m, 150)
        e = min(e, A1 if t < 100 else B2); H = sum(min(size, 980 / (sum(wide(q[0]) * .8 for q in r) + .24 * (len(r) - 1))) * 1.3 for r in rows)
        p.line(rows, rows[0][0][1] - .1, mp(e), im, c if t < 183 else "hot" if c != "red" else "red", size=size, y=Y + 62 + H, maxw=980, nar=.8, thump=[(x, mp(203))], hit=hits)
    p.write(os.path.join(K, "tale-short")); print("short", dur, "missing", miss)


if __name__ == "__main__":
    full(); short()
