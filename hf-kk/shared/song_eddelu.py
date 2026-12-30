"""Eddelu Bengaluru (Wake up, Bengaluru): one rooftop party, the city as a train map. Women and men from every area get their own station."""
import sys, os, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from line_kit import Line
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 207.8
B, B0 = .45795, .005
bar = lambda n: round(B0 + 4 * B * n, 3)
near = lambda t: 0 if t <= 0 else round(B0 + B * round((t - B0) / B), 3)
R39 = 71.44                                   # chorus 2 = chorus 1 + 39 bars


def L(s):
    """"word@time|word@time|/|word@time": a / makes the line step to its next level"""
    return [None if w == "/" else (w.rsplit("@", 1)[0], float(w.rsplit("@", 1)[1])) for w in s.split("|")]


# picture, start, how it comes in, camera (from, to, ox, oy), extras
SC = [
 ("a01_call", 0, "cut", (1.0, 1.06, 55, 30), dict(to2=(5.2, 1.3, 47, 22))),
 ("a05_whisper", bar(5), "doors", (1.0, 1.1, 58, 35), {}),
 ("c01_jump", 11.72, "cut", (1.12, 1.02, 50, 45), dict(kick=.012)),
 ("e01_dj", bar(9), "train", (1.0, 1.1, 50, 40), dict(kick=.012)),
 ("e02_metro", bar(11), "doors", (1.0, 1.1, 50, 45), {}),
 ("c02_spin", near(22.9), "cut", (1.02, 1.16, 50, 35), dict(kick=.01)),
 ("c04_tamate", bar(16), "cut", (1.1, 1.0, 52, 50), dict(kick=.03)),
 ("a06_drop", bar(18), "cut", (1.0, 1.1, 48, 35), dict(kick=.03)),
 ("e05_feet", bar(20), "cut", (1.12, 1.0, 50, 70), dict(kick=.035)),
 ("e11_stairs", bar(22) - 2 * B, "cut", (1.0, 1.08, 50, 40), dict(kick=.012)),
 ("b01_selfie", near(42.4), "train", (1.0, 1.1, 50, 35), {}),
 ("b02_bill", near(47.05), "doors", (1.0, 1.12, 45, 45), {}),
 ("b03_cab", near(50.6), "doors", (1.0, 1.1, 50, 40), {}),
 ("b04_early", near(53.75), "doors", (1.0, 1.14, 45, 78), {}),
 ("a02_left", near(57.8), "cut", (1.0, 1.1, 40, 25), {}),
 ("a04_mic", near(59.6), "cut", (1.0, 1.08, 45, 40), {}),
 ("d01_neigh", near(61.45), "doors", (1.0, 1.02, 50, 40), dict(to2=(63.2, 1.75, 98, 42))),
 ("c08_couple", near(65.3), "cut", (1.0, 1.12, 48, 32), dict(kick=.012)),
 ("c05_shoulders", bar(38), "train", (1.12, 1.0, 50, 25), dict(kick=.022)),
 ("c03_traffic", near(75.6), "doors", (1.0, 1.1, 58, 40), dict(kick=.022)),
 ("a07_pull", near(80.1), "cut", (1.0, 1.1, 55, 40), {}),
 ("c06_battle", bar(47), "cut", (1.08, 1.0, 50, 50), dict(kick=.03)),
 ("e04_faceoff", bar(49), "cut", (1.0, 1.1, 50, 45), dict(kick=.03)),
 ("e03_bouncers", bar(51), "doors", (1.0, 1.12, 50, 40), {}),
 ("e06_kitchen", bar(53), "doors", (1.0, 1.1, 50, 45), {}),
 ("e09_dupatta", bar(55), "cut", (1.1, 1.0, 50, 40), dict(kick=.03)),
 ("f1_limbo", bar(57), "train", (1.0, 1.1, 50, 50), dict(kick=.03)),
 ("c07_train", bar(59), "cut", (1.0, 1.1, 30, 45), dict(kick=.03)),
 ("b05_malle", near(114.9), "train", (1.0, 1.12, 50, 35), {}),
 ("b06_amma", near(118.55), "doors", (1.0, 1.12, 50, 50), {}),
 ("b07_pitch", near(122.2), "doors", (1.0, 1.06, 50, 8), {}),
 ("b08_gang", near(125.8), "doors", (1.14, 1.0, 50, 40), {}),
 ("d02_women", near(129.2), "cut", (1.0, 1.1, 50, 35), {}),
 ("d03_men", near(131.3), "cut", (1.0, 1.1, 50, 35), {}),
 ("a03_face", near(132.9), "cut", (1.0, 1.12, 50, 35), {}),
 ("e07_carry", near(137.2), "cut", (1.0, 1.1, 50, 45), dict(kick=.022)),
 ("e10_paper", bar(77) + 2 * B, "train", (1.12, 1.0, 50, 40), dict(kick=.022)),
 ("e08_street", near(147.0), "doors", (1.0, 1.1, 50, 45), dict(kick=.022)),
 ("f2_wake", near(151.6), "cut", (1.0, 1.1, 50, 40), {}),
 ("f3_ask", near(157.3), "doors", (1.0, 1.1, 50, 40), {}),
 ("d04_bana", near(159.15), "cut", (1.08, 1.0, 50, 45), dict(kick=.02)),
 ("d05_raja", near(160.95), "cut", (1.08, 1.0, 50, 40), dict(kick=.02)),
 ("d06_outside", near(162.45), "doors", (1.0, 1.08, 45, 40), {}),
 ("d07_hug", near(166.7), "cut", (1.0, 1.1, 50, 40), {}),
 ("d08_midnight", near(169.6), "cut", (1.12, 1.0, 55, 20), dict(kick=.022)),
 ("f4_roofs", near(174.9), "train", (1.0, 1.1, 50, 50), dict(kick=.03)),
 ("f5_bus", near(180.8), "doors", (1.0, 1.1, 50, 45), dict(kick=.022)),
 ("f6_windows", near(184.9), "cut", (1.16, 1.0, 50, 50), dict(kick=.022)),
 ("a08_sunrise", 191.75, "cut", (1.0, 1.14, 52, 25), {}),
 ("d09b_late", bar(109), "doors", (1.0, 1.1, 68, 45), dict(to2=(203.45, 1.45, 88, 42))),
]

CH = lambda o: [
 ("ಎದ್ದೇಳು@65.36|ಬೆಂಗಳೂರು!@66.6|/|ಮಲಗೋದು@67.66|ನಾಳೆ!@69.3", 69.95, "p"),
 ("ಎದ್ದೇಳು@70.45|ಬೆಂಗಳೂರು!@71.95|/|ಹೊಸ@73.2|ವರ್ಷದ@73.75|ವೇಳೆ!@74.55", 75.45, "g"),
 ("Traffic-u@75.72|ನಿಂತ್ರೂನೂ@77.65|/|ನಮ್@78.62|ಕಾಲು@78.94|ನಿಲ್ಲಲ್ಲ@79.45", 80.05, "y"),
 ("ಈ@80.2|ಊರು@80.5|ನಿದ್ದೆ@81.35|ಮಾಡಿದ್ರೆ@81.88|/|ಹೊಸ@83.5|ವರ್ಷ@84.05|ಬರಲ್ಲ!@84.75", 86.0, "k")]
sh = lambda s, o: "|".join(w if w == "/" else f'{w.rsplit("@", 1)[0]}@{float(w.rsplit("@", 1)[1]) + o:.2f}' for w in s.split("|"))
C1 = CH(0); C2 = [(sh(s, R39 + (.45 if n == 0 else 0)), e + R39, c) for n, (s, e, c) in enumerate(C1)]
C3 = [("ಎದ್ದೇಳು@169.68|ಬೆಂಗಳೂರು!@171.05|/|ಮಲಗೋದು@172.1|ನಾಳೆ!@173.4", 174.6, "p"),
      ("ಎದ್ದೇಳು@175.1|ಬೆಂಗಳೂರು!@176.45|/|ಹೊಸ@177.6|ವರ್ಷದ@178.1|ವೇಳೆ!@178.95", 180.4, "g"),
      ("Traffic-u@180.9|ನಿಂತ್ರೂನೂ@182.1|/|ನಮ್@182.86|ಕಾಲು@183.3|ನಿಲ್ಲಲ್ಲ@183.8", 184.75, "y"),
      ("ಈ@185.0|ಊರು@185.25|ನಿದ್ದೆ@186.05|ಮಾಡಿದ್ರೆ@186.5|/|ಹೊಸ@187.9|ವರ್ಷ@188.4|ಬರಲ್ಲ!@189.25", 190.4, "k")]
V = [
 ("ಹುಡ್ಗೀರು,@44.7|ಒಂದ್@45.35|ಹಾಡಿಗೆ@45.55|/|ನೂರು@46.05|selfie@46.55", 47.0, "p"),
 ("ಹುಡುಗ್ರು,@48.3|bill-u@48.75|ಬಂದ್ರೆ@49.15|/|“ಎಲ್ಲಿ@49.5|UPI?”@49.8", 50.6, "g"),
 ("ಹೊರಟೋರು@51.65|/|ಇನ್ನೂ@52.55|ದಾರೀಲಿದ್ದಾರೆ@52.95", 53.75, "y"),
 ("ಜನ@55.6|/|ನಿನ್ನೇನೇ@55.98|ಬಂದಿದ್ದಾರೆ!@56.4", 57.7, "b"),
 ("ಎಡಗಡೆ@58.0|ಕೂಗಿ!@58.6", 59.5, "k"), ("ಬಲಗಡೆ@59.7|ಕೂಗಿ!@60.75", 61.4, "k"),
 ("ಪಕ್ಕದ್@61.58|ಊರಿಗೂ@62.35|ಕೇಳ್ಬೇಕು,@62.9|/|ಜೋರಾಗಿ@63.95|ಕೂಗಿ!@64.65", 65.25, "o"),
 *C1,
 ("ಹುಡ್ಗಿ@116.12|ಬಂದ್ಲು,@116.65|/|ಮಲ್ಗೆ@117.12|ಮುಡ್ದು@117.56|rave-ಗೆ@118.0", 118.5, "g"),
 ("ಹುಡ್ಗ@119.55|ಅಮ್ಮಂಗ್@120.0|ಹೇಳ್ದ@120.4|/|“ಒಂಬತ್ತಕ್ಕೇ@120.78|ಮನೆಗೆ”@121.55", 122.2, "p"),
 ("startup-u,@123.4|/|floor-ಅಲ್ಲೂ@124.38|ಅದೇ@124.95|pitch-u@125.35", 125.8, "o"),
 ("gang-u@126.62|ಬಂತು,@127.15|/|ಈಗ್@127.66|ನೋಡು@128.0|full@128.4|switch-u!@128.7", 129.2, "y"),
 ("ಹುಡ್ಗೀರ್@129.5|ಮಾತ್ರ@130.42|ಕೂಗಿ!@130.8", 131.3, "k"), ("ಹುಡುಗ್ರ್@131.5|ಮಾತ್ರ@132.0|ಕೂಗಿ!@132.4", 132.9, "b"),
 ("ಯಾರ್@133.0|ಜೋರು@133.75|ಅಂತ@134.25|ನೋಡೋಣ,@134.5|/|ಎಲ್ರೂ@135.2|ಸೇರಿ@135.85|ಕೂಗಿ!@136.35", 137.2, "o"),
 *C2,
 ("ನೀವ್@157.4|ಎಲ್ಲಿಂದ?@157.9", 159.1, "p"), ("ನೀವ್@160.0|ಎಲ್ಲಿಂದ?@160.4", 160.97, "p"),
 ("ಹೊರಗಿಂದ@162.52|ಬಂದೋರು?@163.4|/|ನಾವೂ@164.42|ಇದ್ದೀವಿ...@165.1", 166.6, "y"),
 ("ನೀವೂ@166.95|ನಮ್ಮೋರೇ!@167.8", 169.4, "p"),
 *C3,
 ("Whitefield-ಅವ್ರು@192.1|ಬಂದ್ರಾ?@194.0", 195.35, "y"),
 ("ಇಲ್ಲ...@195.46|/|ಮುಂದಿನ್@196.34|ವರ್ಷಕ್ಕೆ@197.2|ಬರ್ತಾರೆ!@197.8", 199.55, "k"),
]
# enamel station signs: Kannada, English, in, out, corner, line colour
SG = [("ಇಂದಿರಾನಗರ", "INDIRANAGAR", 43.3, 46.9, (1240, 30, 88), "p"), ("ಕೋರಮಂಗಲ", "KORAMANGALA", 47.15, 50.5, (330, 28, 88), "g"), ("ವೈಟ್‌ಫೀಲ್ಡ್", "WHITEFIELD", 50.72, 53.7, "l", "y"), ("ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ", "ELECTRONIC CITY", 53.95, 57.7, "l", "b"),
      ("ಮಲ್ಲೇಶ್ವರಂ", "MALLESHWARAM", 115.0, 118.4, "l", "g"), ("ಜಯನಗರ", "JAYANAGAR", 118.75, 122.1, "r", "p"), ("ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್", "HSR LAYOUT", 122.3, 125.7, (56, 34, 70), "o"), ("ಯಲಹಂಕ", "YELAHANKA", 125.9, 129.1, (28, 22, 62), "y"),
      ("ಬನಶಂಕರಿ!", "BANASHANKARI", 159.2, 160.9, "c", "g"), ("ರಾಜಾಜಿನಗರ!", "RAJAJINAGAR", 161.0, 162.4, "c", "b")]
# amber display: the running joke, where is Whitefield?
LED = [("NEXT TRAIN: <b>FULL</b>", 20.6, 22.9, "r"), ("WHITEFIELD: <b>LATE 3 H</b>", 51.5, 53.7, "r"), ("ARRIVED: <b>YESTERDAY</b>", 55.9, 57.7, "r"), ("BILL SPLIT: <b>5 MEN, 0 UPI</b>", 48.6, 50.5, (1010, 48)), ("SELFIES: <b>100 / 1 SONG</b>", 45.6, 46.9, (1250, 226)),
       ("TRAFFIC: <b>DANCING</b>", 77.3, 80.0, "r"), ("SECURITY: <b>1 OF 2 LEFT</b>", 94.2, 97.0, (690, 36)), ("KITCHEN: <b>CLOSED FOR DANCE</b>", 97.8, 100.6, "l"), ("MOM: <b>14 MISSED CALLS</b>", 120.6, 122.1, "l"), ("FUNDS RAISED: <b>₹0</b>", 124.2, 125.7, (56, 205)),
       ("WHITEFIELD: <b>LATE 5 H</b>", 149.4, 152.2, "r"), ("WHITEFIELD: <b>ARRIVED</b>", 200.1, 202.9, (400, 70)), ("PARTY: <b>OVER</b>", 203.1, 206.6, "r")]
BIG = [("ಬೆಂಗಳೂರು!", 5.2, 6.9, 150), ("ಹೇ!", 6.95, 9.1, 250), ("ಮಲಗಿದ್ದೀರಾ?", 10.16, 11.7, 130), ("ಇಲ್ಲಾ!", 11.8, 14.6, 270)]
DROPS = [(bar(16), bar(23)), (bar(47), bar(51)), (bar(55), bar(62))]
SHOUT = [("ಎದ್ದೇಳು!", 86.1, 87.4), ("ಹೇ!", 87.45, 88.9), ("ಎದ್ದೇಳು!", 89.75, 91.0), ("ಹೇ! ಹೇ!", 91.1, 92.6), ("ಎದ್ದೇಳು!", 100.76, 102.0), ("ಹೇ!", 102.96, 104.3), ("ಎದ್ದೇಳು!", 106.36, 107.8), ("ಹೇ! ಹೇ!", 108.1, 109.8)]
OLD = "c01_jump.jpg"


def title(p, a, b, W, H, s=.74, t=(23.0, 24.4, 25.3)):
    """the title is the map itself: both words on the route, the English name as the end station"""
    p.route([("ಎದ್ದೇಳು", t[0]), None, ("ಬೆಂಗಳೂರು", t[1])], a, b, round(H * .6) if W > H else round(H * .56), size=round(200 * s), col="p", z=130, step=round(150 * s))


def full():
    p = Line("eddelu", 1920, 1080, D, bg="#0d0a10", title="Eddelu Bengaluru | ಎದ್ದೇಳು ಬೆಂಗಳೂರು")
    F = os.path.join(K, "eddelu", "assets", "img"); miss = []; cut = [s[1] for s in SC] + [D]
    for n, (k, _, tin, cam, o) in enumerate(SC):
        im = k + ".jpg"
        if not os.path.exists(os.path.join(F, im)): miss.append(k); im = OLD
        p.pic(im, cut[n], cut[n + 1], tin, cam=cam[:2], ox=cam[2], oy=cam[3], **{a: tuple(b) if isinstance(b, list) else b for a, b in o.items()})
    for s, e, c in V:
        w = L(s); n = sum(len(q[0]) for q in w if q); two = None in w
        p.route(w, w[0][1] - .32, e, 800 if two else 860, size=(104 if n < 19 else 92 if n < 25 else 80) if two else 118, col=c)
    for kn, en, a, b, c, col in SG:
        z = 92 if len(en) > 13 else 108
        if c == "c": p.sign(kn, en, a, b, 600, 620 if "BANA" in en else 760, size=106 if "BANA" in en else 150, col=col)
        elif isinstance(c, tuple): p.sign(kn, en, a, b, c[0], c[1], size=c[2], col=col, rot=-1)
        else: p.sign(kn, en, a, b, 70, 60, size=z, col=col, rot=-2 if c == "l" else 2, right=c == "r")
    for t, a, b, c in LED: p.led(t, a, b, *(c if isinstance(c, tuple) else (70, 70)), right=c == "r")
    for t, a, b, z in BIG: p.big(t, a, b, 0, 1000 - z, z, center=True, css="text-shadow:0 8px 0 #8b2f97,0 18px 30px #000c;")
    for t, a, b in SHOUT: p.big(t, a, b, 0, 640, 200, center=True, css="text-shadow:0 8px 0 #ee2f7b,0 18px 30px #000c;")
    title(p, 22.6, bar(16), 1920, 1080)
    for a, b in DROPS + [(199.72, 203.2)]: p.equal(a, b, hh=250)
    p.write(os.path.join(K, "eddelu")); print(len(SC), "scenes; missing:", miss)


def wide(t):
    """rough width of a Kannada or English word group in em"""
    n = 0; vir = False
    for ch in t:
        c = unicodedata.category(ch)
        if ch == "\u0ccd": vir = True; continue
        if c[0] == "M": continue
        if vir and "\u0c80" <= ch <= "\u0cff": n += .12; vir = False; continue
        vir = False; n += .9 if "\u0c80" <= ch <= "\u0cff" else .32 if ch in " ,.!?“”-" else .62
    return n


def short():
    """verse 1 (every area gets a joke), the shouting game and the whole first chorus, up to the drop"""
    a0, b0 = near(42.4), near(89.75)
    p = Line("eddelu-short", 1080, 1920, round(b0 - a0, 3), t0=a0, bg="#0d0a10", title="Eddelu Bengaluru | Short")
    F = os.path.join(K, "eddelu-short", "assets", "img"); miss = []; cut = {s[0]: s for s in SC}
    names = ["b01_selfie", "b02_bill", "b03_cab", "b04_early", "a02_left", "a04_mic", "d01_neigh", "c08_couple", "c05_shoulders", "c03_traffic", "a07_pull", "c01_jump"]
    ts = [a0] + [cut[n][1] for n in names[1:-1]] + [bar(47), b0]
    for n, k in enumerate(names):
        o = cut.get(k); tin = o[2] if k != "c01_jump" else "cut"; im = f"s_{k}.jpg"; cam = (1.0, 1.09) if n % 2 == 0 else (1.09, 1.0)
        if not os.path.exists(os.path.join(F, im)): miss.append(k); im = "../../../eddelu/assets/img/" + k + ".jpg"
        p.pic(im, ts[n], ts[n + 1], tin, cam=cam, ox=50, oy=40, kick=0 if n < 7 else .03 if n == 11 else .018)
    for s, e, c in V:
        if not (43 < float(s.split("@")[1].split("|")[0]) < 85.5): continue
        w = L(s); m = w.index(None) if None in w else len(w); y = 1300 if 70 < w[0][1] < 75.4 or 55 < w[0][1] < 57.9 or w[0][1] > 80 else 1250 if 61.5 < w[0][1] < 65 else 1180
        for r, sz in ((w[:m], 0), (w[m + 1:], 1)):
            if not r: continue
            z = round(min(112, 890 / (1.05 + wide(" ".join(q[0] for q in r)) + .4 * (len(r) - 1))))
            p.route(r, r[0][1] - .3, e, y if None in w else 1270, size=z, col=c); y += round(z * 1.52) - 7
    for kn, en, a, b, c, col in SG:
        if a > 58: break
        p.sign(kn, en, max(a, 44.35), b, 34 if len(en) > 13 else 70, 215, size=86 if len(en) > 13 else 124, col=col, rot=-2)
    for t, a, b, c in LED:
        if 47 < a < 86: p.led(t, a, b, 70, 500 if a < 58 else 215, size=40, right=a > 58)
    tcss = "text-shadow:0 8px 0 #ee2f7b,0 18px 30px #000c;"
    for t, a, b in SHOUT[:3]: p.big(t, a, min(b, b0), 0, 330, 230, center=True, css=tcss)
    p.route([("ಎದ್ದೇಳು", 41.2)], a0 - .9, 44.25, 1090, size=190, col="p", z=130); p.route([("ಬೆಂಗಳೂರು!", 41.5)], a0 - .9, 44.25, 1090 + 282, size=158, col="k", z=131)
    p.equal(bar(47), b0 + .3, base=170, hh=300)
    p.write(os.path.join(K, "eddelu-short")); print("short", p.dur, "missing", miss)


if __name__ == "__main__":
    full(); short()
