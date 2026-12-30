"""Maga Ellidya? (Dude, where are you?): two farmhouses, one compound wall. Left of it our dry gang waits, right of it he dances with our drinks."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from wall_kit import Wall, wide
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 227.95
B, B0 = .6, .05
bar = lambda n: round(B0 + 4 * B * n, 3)
near = lambda t: round(B0 + B * round((t - B0) / B), 3)
R36 = 86.4                                   # chorus 2 = chorus 1 + 36 bars


def L(s, o=0):
    """"word@time|word@time" -> [(word, time)]"""
    return [(w.rsplit("@", 1)[0], round(float(w.rsplit("@", 1)[1]) + o, 2)) for w in s.split("|")]


# picture, start, how we get there, camera (from, to, ox, oy), extras
SC = [
 ("m01_gates", 0, "cut", (1.0, 1.16, 62, 45), {}),
 ("m00_five", near(4.7), "left", (1.0, 1.12, 38, 35), {}),
 ("m02_shout", 8.85, "left", (1.0, 1.1, 30, 40), {}),
 ("m03_crate", bar(6), "cut", (1.0, 1.08, 30, 42), {}),
 ("m04_surf", bar(9), "over", (1.0, 1.1, 50, 40), dict(kick=.014)),
 ("m11_which", bar(11), "left", (1.0, 1.1, 50, 30), dict(kick=.018)),
 ("m19_couple", bar(13), "right", (1.0, 1.1, 50, 35), dict(kick=.018)),
 ("m05_jeep", near(35.95), "left", (1.0, 1.1, 50, 45), {}),
 ("m06_lights", near(39.8), "cut", (1.0, 1.08, 50, 35), {}),
 ("m07_grill", near(44.5), "cut", (1.08, 1.0, 50, 45), {}),
 ("m08_empty", near(49.5), "over", (1.0, 1.14, 50, 38), {}),
 ("m09_push", near(54.5), "cut", (1.0, 1.08, 50, 40), {}),
 ("m10_tata", near(59.7), "cut", (1.0, 1.1, 50, 40), {}),
 ("m12_welcome", near(63.6), "right", (1.0, 1.04, 50, 45), dict(to2=(66.05, 1.45, 76, 42))),
 ("m16_midnight", near(68.4), "over", (1.0, 1.1, 60, 30), {}),
 ("m20_ear", near(73.2), "left", (1.0, 1.1, 50, 42), {}),
 ("m13_king", near(78.2), "cut", (1.0, 1.1, 50, 42), dict(kick=.012)),
 ("m31_boot", near(82.7), "left", (1.0, 1.08, 50, 45), dict(kick=.014)),
 ("m14_sofa", near(87.7), "cut", (1.1, 1.2, 45, 160), dict(kick=.012)),
 ("m15_pocket", near(91.9), "right", (1.0, 1.1, 50, 38), dict(kick=.02)),
 ("x2_binoc", bar(40), "left", (1.0, 1.08, 40, 40), dict(kick=.02)),
 ("x1_drums", bar(42), "right", (1.0, 1.1, 50, 42), dict(kick=.024)),
 ("x4_water", bar(44), "left", (1.0, 1.1, 50, 42), dict(kick=.014)),
 ("x3_truck", bar(46), "right", (1.0, 1.1, 50, 38), dict(kick=.024)),
 ("x5_same", bar(48), "over", (1.0, 1.06, 50, 42), dict(kick=.024)),
 ("m18_alone", bar(49) + 1.2, "left", (1.0, 1.1, 50, 42), dict(kick=.012)),
 ("m17_step", near(122.1), "right", (1.0, 1.1, 50, 40), {}),
 ("m21_stock", near(126.0), "cut", (1.0, 1.1, 60, 42), {}),
 ("m22_coconut", near(130.7), "left", (1.0, 1.1, 50, 42), {}),
 ("m23_breakup", near(135.8), "cut", (1.0, 1.12, 26, 42), {}),
 ("m24_run", near(140.7), "cut", (1.0, 1.14, 50, 42), {}),
 ("m25_cow", near(145.3), "cut", (1.0, 1.05, 50, 42), dict(to2=(146.75, 1.35, 60, 40))),
 ("m26_wish", near(147.45), "cut", (1.0, 1.08, 50, 40), {}),
 ("m30_vote", near(150.1), "left", (1.0, 1.1, 35, 42), {}),
 ("m28_cock", near(155.0), "over", (1.0, 1.14, 50, 35), {}),
 ("m29_search", near(159.6), "left", (1.0, 1.1, 50, 35), {}),
 ("m27_plate", near(164.6), "cut", (1.0, 1.08, 50, 38), dict(kick=.012)),
 ("y1_dosa", near(170.4), "left", (1.0, 1.08, 50, 40), dict(kick=.02)),
 ("y2_pile", near(175.2), "over", (1.0, 1.1, 50, 40), dict(kick=.014)),
 ("m44_key", 0, "cut", (1, 1, 50, 50), {}),            # placed at the very end, see below
 ("m32_climb", near(180.0), "left", (1.0, 1.12, 50, 25), {}),
 ("m33_peek", near(182.6), "over", (1.0, 1.14, 50, 40), {}),
 ("m34_sleep", near(184.05), "cut", (1.0, 1.1, 50, 40), {}),
 ("m35_heads", 185.95, "cut", (1.06, 1.12, 50, 35), {}),
 ("m36_eye", 186.92, "cut", (1.0, 1.12, 50, 40), {}),
 ("m37_wall", near(189.6), "over", (1.0, 1.1, 50, 38), dict(kick=.02)),
 ("m38_petals", near(194.4), "cut", (1.1, 1.0, 50, 42), dict(kick=.02)),
 ("m40_cowdance", near(199.2), "cut", (1.0, 1.1, 50, 42), dict(kick=.022)),
 ("m39_dj", near(204.0), "cut", (1.0, 1.1, 50, 38), dict(kick=.022)),
 ("m41_bill", near(208.2), "over", (1.0, 1.08, 50, 42), {}),
 ("m42_hand", near(212.8), "cut", (1.0, 1.1, 50, 35), {}),
 ("m43_hold", near(215.1), "cut", (1.0, 1.08, 50, 40), dict(kick=.016)),
 ("x6_gates", near(219.7), "over", (1.0, 1.1, 50, 42), dict(kick=.024)),
]
SC = [s for s in SC if s[0] != "m44_key"] + [("m44_key", near(224.2), "cut", (1.0, 1.08, 55, 45), {})]
C1 = [("ಮಗಾ@73.6|ಎಲ್ಲಿದ್ಯಾ?@74.35|ಮಚ್ಚಾ@75.8|ಎಲ್ಲಿದ್ಯಾ?@76.7", 78.2, "us"), ("ಖಾಲಿ@78.45|glass-u@78.95|ಹಿಡ್ಕೊಂಡ್@79.7|ಕೂತಿದೀವಿ,@80.4|ಬರ್ತಿದ್ಯಾ?@81.35", 82.7, "us"),
      ("ಗುರು@82.9|ಎಲ್ಲಿದ್ಯಾ?@83.9|ಶಿಷ್ಯಾ@85.45|ಎಲ್ಲಿದ್ಯಾ?@86.45", 87.7, "blue"), ("ನಿನ್@87.9|phone-u@88.55|sofa@89.24|ಕೆಳಗಿದೆ,@89.75|ನೀನೂ@90.5|ಅಲ್ಲಿದ್ಯಾ?@91.02", 92.3, "red")]
# words, end, paint
V = [
 ("“ಈಗ@4.75|ಹೋಗಿ@5.05|ಈಗ@5.4|ಬಂದೆ@6.3|ಮಚ್ಚಾ”@6.8|ಅಂದ...@7.3", 8.5, "us"), ("ಮಗಾ@8.95|ಎಲ್ಲಿದ್ಯಾ?@9.8", 12.0, "red"),
 ("ಮಗಾ@15.8|ಎಲ್ಲಿದ್ಯಾ?@16.6", 18.3, "blue"), ("ಮಗಾ@22.05|ಎಲ್ಲಿದ್ಯಾ?@23.45", 25.0, "them"),
 ("ಕನಕಪುರ@36.0|road-ಅಲ್ಲಿ@36.64|farmhouse-u@37.72|book-u@39.0", 39.85, "green"), ("ಎಂಟು@40.1|ಜನ@41.05|gang-u,@41.46|speaker-u,@42.04|light-u,@42.9|check-u@43.72", 44.5, "them"),
 ("Chicken-u@44.7|ಇತ್ತು,@46.0|chips-u@46.34|ಇತ್ತು,@47.1|ice-u@47.44|ಇತ್ತು@48.0|ಗುರು@49.0", 49.5, "org"), ("ಹತ್ತ್@49.64|ಗಂಟೆಗೆ@50.14|ಎಣ್ಣೆ@50.92|ಖಾಲಿ,@51.35|ಈಗ@51.9|tension-u@52.34|ಶುರು!@53.4", 54.4, "red"),
 ("ಕುಡೀದೇ@54.6|ಇದ್ದೋನ್@55.64|ಒಬ್ನೇ,@56.34|“ಶಿಷ್ಯಾ,@56.78|ನೀನ್@57.36|ಹೋಗೋ”@57.8|ಅಂದ್ವಿ@58.18", 59.7, "us"), ("ದುಡ್ಡು@59.94|ಕೊಟ್ವಿ,@60.42|list-u@60.98|ಕೊಟ್ವಿ,@61.45|tata-ನೂ@61.86|ಮಾಡಿದ್ವಿ@62.85", 63.65, "blue"),
 ("ಹನ್ನೊಂದಾಯ್ತು...@63.85|ಬರ್ತಾನೆ@65.0|ಬಿಡೋ!@65.65", 66.05, "us"), ("ಹನ್ನೆರಡಾಯ್ತು...@66.2|ಬರ್ತಾನೆ@67.4|ಬಿಡೋ!@67.9", 68.4, "us"),
 ("ಹೊಸ@68.54|ವರ್ಷಾನೇ@69.15|ಬಂತು@69.85|ಮಚ್ಚಾ,@70.4|ಇವ್ನ್@71.3|ಎಲ್ಲೋದ?@71.98", 73.3, "red"),
 *C1,
 ("ಪಕ್ಕದ್@122.28|farmhouse-ಅಲ್ಲಿ@122.82|party@123.94|ಜೋರಾಗ್@124.36|ನಡೀತಿದೆ@125.22", 126.0, "hot"), ("ಅವ್ರ್@126.15|ಹತ್ರ@127.0|ಎಷ್ಟ್@127.5|stock-u@128.02|ಮಾಮ,@128.84|ಹೊಟ್ಟೆ@129.4|ಉರೀತಿದೆ@129.95", 130.7, "them"),
 ("ಒಂದ್@130.9|ಗಂಟೆಗೆ@131.3|ಎಳನೀರ್@132.0|cheers-u,@132.5|ಎರಡಕ್ಕೆ@133.24|ಪಾನಕ@134.84", 135.8, "green"), ("ಮೂರಕ್ಕೆ@136.0|ಶುರು@137.05|ಆಯ್ತು@137.66|ದೋಸ್ತನ್@138.45|breakup@139.12|ಕಥಾನಕ@139.55", 140.7, "blue"),
 ("Gate-u@140.9|ಸದ್ದಾಯ್ತು,@141.8|“ಬಂದ@142.5|ಮಗಾ!”@142.9|ಅಂತ@143.45|ಓಡಿದ್ವಿ@144.3", 145.3, "us"), ("ಬಂದಿದ್ದು@145.4|ಹಸು!@146.84", 147.45, "red"), ("ಅದಕ್ಕೇ@147.55|Happy@148.04|New@148.52|Year@148.85|ಅಂದ್ವಿ@149.3", 150.1, "them"),
 ("ನಾಲ್ಕಾಯ್ತು...@150.3|ಬರ್ತಾನೆ@151.3|ಬಿಡೋ!@152.12", 152.5, "us"), ("ಐದಾಯ್ತು...@152.62|ಎಲ್@153.85|ಬರ್ತಾನೆ@154.1|ಬಿಡೋ!@154.6", 155.0, "us"), ("ಕೋಳೀನೇ@155.1|ಕೂಗ್ತು@155.9|ಗುರು,@156.44|ಇವ್ನ್@157.2|ಎಲ್ಲೋದ?@158.3", 159.7, "red"),
]
V2 = [("ಬೆಳಕಾಯ್ತು,@180.5|compound@181.1|ಹತ್ತಿ@182.4|ಪಕ್ಕಕ್ಕೆ@182.65|ನೋಡಿದ್ವಿ@183.12", 183.75, "us"), ("ಅಲ್ಲಿ@183.85|ಕುರ್ಚಿ@184.15|ಮೇಲೆ@184.5|ಮಲ್ಗಿದ್ದೋನ್@184.78|ಯಾರು?@185.3", 185.68, "them"),
 ("ಲೋ@186.0|ಲೌ***!@186.28", 187.1, "red"), ("“ಮಚ್ಚಾ...@187.16|ಎಲ್ಲಾ@187.64|gate-u@188.12|ಒಂದೇ@188.54|ತರ@188.84|ಇತ್ತು!”@189.08", 189.75, "us"),
 ("ಮಗಾ@189.95|ಇಲ್ಲಿದ್ಯಾ!@190.65|ಮಚ್ಚಾ@191.9|ಇಲ್ಲಿದ್ಯಾ!@193.05", 194.4, "hot"), ("ರಾತ್ರಿಯೆಲ್ಲಾ@194.55|ಪಕ್ಕದ್@195.9|ಮನೇಲೇ@196.55|ಕುಣೀತಿದ್ಯಾ!@197.44", 199.2, "them"),
 ("ಗುರು@199.44|ಇಲ್ಲಿದ್ಯಾ!@200.3|ಶಿಷ್ಯಾ@201.66|ಇಲ್ಲಿದ್ಯಾ!@202.5", 204.0, "green"), ("ನಮ್@204.2|ದುಡ್ಡಲ್ಲಿ@204.85|ಅವ್ರ್@205.68|party-ಗೆ@206.14|DJ@206.96|ಆಗಿದ್ಯಾ!@207.42", 208.6, "org"),
 ("ಬಿಡು@210.62|ಮಗಾ...@210.9|breakfast@211.3|ತರೋಕೆ@212.25|ಯಾರ್@212.95|ಹೋಗ್ತೀರಾ?@213.28", 213.7, "us"), ("“ನಾನ್@213.8|ಹೋಗ್ತೀನಿ@214.2|ಮಚ್ಚಾ.”@214.66", 215.12, "them"), ("ಬೇಡ!@215.22", 217.4, "red"), ("ಬೇಡ!!!@225.5", 228.0, "red")]
# the shouts in the drops: painted big
SH = [("ಮಗಾ@94.6|ಎಲ್ಲಿದ್ಯಾ?@95.2", 98.4, "hot"), ("ಮಚ್ಚಾ@98.8|ಎಲ್ಲಿದ್ಯಾ?@99.4", 101.4, "blue"), ("ಗುರು@101.8|ಎಲ್ಲಿದ್ಯಾ?@102.5", 104.2, "them"), ("ಮಗಾ@106.8|ಎಲ್ಲಿದ್ಯಾ?@107.3", 109.7, "red"), ("ಶಿಷ್ಯಾ@110.5|ಎಲ್ಲಿದ್ಯಾ?@111.9", 114.0, "green"), ("ಮಗಾ@120.1|ಎಲ್ಲಿದ್ಯಾ?@121.4", 122.1, "us")]
SH[1] = ("ಮಗಾ@98.8|ಎಲ್ಲಿದ್ಯಾ?@99.4", 101.4, "blue"); SH[2] = ("ಮಗಾ@101.8|ಎಲ್ಲಿದ್ಯಾ?@102.5", 104.2, "them"); SH[4] = ("ಮಗಾ@110.5|ಎಲ್ಲಿದ್ಯಾ?@111.9", 114.0, "green")
# what is painted when nobody sings: the wall has its own opinion
W0 = [("STICK@.5|NO@.75|BILLS@1.0", 4.3, "blk"), ("BACK@12.4|IN@12.65|5@12.9|MINUTES@13.1", 15.3, "blk"), ("5@18.7|MINUTES@18.95|=@19.4|8@19.65|HOURS@19.9", 21.6, "blk"), ("FREE@31.6|DRINKS@32.2|→@32.8", 35.6, "blk"),
      ("OUR@104.4|ICE,@104.7|THEIR@105.0|PARTY@105.3", 106.5, "blk"), ("LEFT:@114.5|DRY@115.1|RIGHT:@116.3|WET@116.9", 119.7, "blk"), ("LOST:@178.5|1@178.8|FRIEND@178.95", 180.15, "blk"), ("HAPPY@217.8|NEW@218.4|YEAR@219.0", 221.6, "them"), ("SAME@221.9|GATE,@222.2|WRONG@222.6|PARTY@223.0", 224.9, "blk")]
DROPS = [(bar(11), bar(15)), (bar(35), bar(43)), (bar(47), bar(51) - .6), (170.4, 179.5), (189.65, 209.4), (216.05, 224.4)]
TITLE = (26.4, 31.2)


def lines():
    c2 = [("|".join(f"{w}@{t}" for w, t in L(s, R36)), e + R36, c) for s, e, c in C1]
    c2[-1] = (c2[-1][0], 178.2, c2[-1][2])
    return sorted([(L(s), e, c, k) for k, G in (("v", V + c2 + V2), ("s", SH), ("w", W0)) for s, e, c in G], key=lambda q: q[0][0][1])


def plan():
    """every line gets its piece of wall from just before its first word until the next one arrives"""
    Q = lines(); T = ([("ಮಗಾ", 26.6), ("ಎಲ್ಲಿದ್ಯಾ?", 27.25)], 31.2, "us", "t"); Q.append(T); Q.sort(key=lambda q: q[0][0][1]); out = []
    for n, (w, e, c, k) in enumerate(Q):
        a = round(w[0][1] - .34, 2); nx = Q[n + 1][0][0][1] - .34 if n + 1 < len(Q) else D; out.append([w, a, round(nx, 2), c, k])
    return out


def full():
    p = Wall("maga", 1920, 1080, D, bg="#0b0a0c", title="Maga Ellidya? | ಮಗಾ ಎಲ್ಲಿದ್ಯಾ?")
    F = os.path.join(K, "maga", "assets", "img"); miss = []; cut = [s[1] for s in SC] + [D]
    for n, (k, _, tin, cam, o) in enumerate(SC):
        im = k + ".jpg"
        if not os.path.exists(os.path.join(F, im)): miss.append(k); im = "m02_shout.jpg"
        p.pic(im, cut[n], cut[n + 1] + .25, tin, cam=cam[:2], ox=cam[2], oy=cam[3], **o)
    G = plan(); lift = [(TITLE[0], TITLE[1], 185)]
    p.strip([g[1] for g in G[1:]], lifts=lift, thump=DROPS)
    for n, (w, a, b, c, k) in enumerate(G):
        z = 250 if k == "t" else 136 if k == "s" else 96 if k == "w" else 124
        p.line([w], a, b, c, size=z, first=n == 0, last=n == len(G) - 1, thump=DROPS, **(dict(top=112) if k == "t" else {}))
    face = ("face.jpg", 400, -32, -14)
    p.poster("MISSING", "yellow shirt, our money,<br>our drinks. Last seen 10:05 PM", 96.4, 100.7, 70, 60, w=370, face=face, rot=-4)
    p.poster("REWARD", "1 coconut<br>(half full)", 133.3, 135.75, 80, 70, w=330, rot=4, right=True, hs=48, ss=30)
    p.poster("MISSING", "yellow shirt, our money,<br>our drinks. Last seen 10:05 PM", 187.25, 189.5, 70, 50, w=350, face=face, rot=4, right=True, stamp=("FOUND", 188.4))
    p.write(os.path.join(K, "maga")); print(len(SC), "scenes; missing:", miss)


# the Short: our side on top, their side below, the wall with the words between them
TOP = [("m09_push", 54.45, "50% 40%"), ("m10_tata", 59.7, "50% 40%"), ("m12_welcome", 63.65, "0% 50%"), ("m16_midnight", 68.45, "0% 50%"), ("m20_ear", 73.25, "50% 40%"), ("m13_king", 78.05, "0% 50%"), ("m31_boot", 82.85, "50% 45%"), ("m14_sofa", 87.65, "45% 60%"), ("x5_same", 92.45, "0% 50%"), ("m18_alone", 96.05, "50% 45%")]
BOT = [("m04_surf", 54.45, "50% 45%"), ("m12_welcome", 63.65, "100% 50%"), ("m16_midnight", 68.45, "100% 50%"), ("m19_couple", 73.25, "50% 40%"), ("m13_king", 78.05, "100% 50%"), ("m17_step", 82.85, "50% 45%"), ("m15_pocket", 87.65, "50% 42%"), ("x5_same", 92.45, "100% 50%"), ("x1_drums", 96.05, "50% 45%")]


# split pictures in the Short: zoom and height of the half we show
SPL = {("m13_king", "0"): (1.45, 30), ("m13_king", "100"): (1.4, 12), ("m12_welcome", "0"): (1.5, 62), ("m12_welcome", "100"): (1.5, 45)}


def short():
    a0, b0 = 54.45, 100.85
    p = Wall("maga-short", 1080, 1920, round(b0 - a0, 3), t0=a0, bg="#0b0a0c", title="Maga Ellidya? | Short", base=400)
    F = os.path.join(K, "maga", "assets", "img"); miss = []; yt, yb = 0, 1130; HT, HB = 800, 790
    for S, y, h in ((TOP, yt, HT), (BOT, yb, HB)):
        cu = [s[1] for s in S] + [b0]
        for n, (k, t, pos) in enumerate(S):
            im = k + ".jpg"
            if not os.path.exists(os.path.join(F, im)): miss.append(k); im = "m02_shout.jpg"
            sp = pos.split("%")[0]; one = sp in ("0", "100"); g = SPL.get((k, sp), (1.5, 45)) if one else (1, 45); cam = (g[0], g[0] * 1.07) if n % 2 else (g[0] * 1.07, g[0])
            p.pic(im, t, cu[n + 1] + (0 if cu[n + 1] == b0 else .25), "cut" if n == 0 else ("right" if y else "left"), cam=cam, ox=int(sp), oy=g[1], pos=pos, kick=.02 if t > 83 else 0, box=(0, y, 1080, h))
    G = [g for g in plan() if a0 - .5 <= g[1] < b0 - 1]
    p.strip([g[1] for g in G[1:]], thump=[(84.05, b0)], y=690, h=480)
    for n, (w, a, b, c, k) in enumerate(G):
        ww = [wide(q[0]) + .26 for q in w]; m = min(range(1, len(w)), key=lambda q: max(sum(ww[:q]), sum(ww[q:]))) if len(w) > 2 and sum(ww) > 5.4 else len(w)
        rows = [w[:m], w[m:]] if w[m:] else [w]
        p.line(rows, a, b, c, size=128 if len(rows) > 1 else 180, top=None, first=n == 0, last=n == len(G) - 1, maxw=960, thump=[(84.05, b0)])
    p.write(os.path.join(K, "maga-short")); print("short", p.dur, "missing", miss)


if __name__ == "__main__":
    full(); short()
