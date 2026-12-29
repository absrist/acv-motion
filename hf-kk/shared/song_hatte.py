"""Hatte Nimisha (Just Ten Minutes): Bengaluru as a handmade board game, the family's tin car, the dice that only knows 1."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from board_kit import Board
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 191.3
B, B0 = .508456, .1541                      # one beat (118 BPM), first beat
near = lambda t: 0 if t <= 0 else round(B0 + B / 2 * round((t - B0) / (B / 2)), 3)
L = lambda s: [tuple([*w.rsplit("@", 1)[:1], float(w.rsplit("@", 1)[1].rstrip("!")), *(["stay"] if w.endswith("!") else [])]) for w in s.split("|")]   # "word@time", a ! after the time: the car stays


def chorus(o, a, b):                        # the four lines both choruses share; o = seconds after the first one
    f = lambda s: "|".join(f'{w.split("@")[0]}@{float(w.split("@")[1].rstrip("!")) + o:.2f}{"!" if w.endswith("!") else ""}' for w in s.split("|"))
    return [f("ಹತ್ತೇ@59.62|ನಿಮಿಷ!@60.38|ಬಂದ್ಬಿಟ್ಟೆ@61.6|ಮಗಾ!@62.42"), f("Signal-u@63.55|green-u@64.45|ಗಾಡಿ@64.96|ಮಾತ್ರ@65.49!|ಅಲ್ಲೇ@65.96!|ಜಾಗ@66.49!"), f("ಹತ್ತೇ@67.74|ನಿಮಿಷ!@68.51|ಹತ್ರಾನೇ@70.02|ಇದೀನಿ!@70.57"), a, b]


C1 = chorus(0, "ಅದೇ@72.0|bus-u@72.36|ಹಿಂದೆ@72.75", "ಎರಡ್@73.11|ಗಂಟೆಯಿಂದ@73.73!|ಇದೀನಿ!@74.61!")
C2 = chorus(69.7, "ಅದೇ@141.19|bus-u@141.5|ಹಿಂದೆ@141.9", "ಮೂರ್@142.3|ಗಂಟೆಯಿಂದ@142.6!|ಇದೀನಿ!@143.5!")
SU = "ಸುಳ್ಳು!"
# picture, start, how it comes in, camera (from, to, ox, oy), extra, lines of words [text, gone at]
SC = [
 ("phone_call", 0, "first", (1.18, 1.04, 40, 60), dict(shake=5), []),
 ("board", 2.95, "fold", (1.02, 1.16, 62, 55), {}, []),
 ("cast", 5.45, "vfold", (1.02, 1.12, 50, 40), {}, [["ಎಲ್ಲಿದೀಯೋ?@5.6", 8.3]]),
 ("lie", 8.7, "cut", (1.0, 1.12, 50, 25), {}, [["ಬಂದ್ಬಿಟ್ಟೆ@8.9|ಮಗಾ...@9.98|ಹತ್ತೇ@10.55|ನಿಮಿಷ!@11.5", 12.25]]),
 ("lid", 12.36, "vfold", (1.0, 1.05, 50, 50), {}, []),
 ("roll", 16.42, "cut", (1.02, 1.14, 45, 45), {}, []),
 ("horns", 19.98, "turn", (1.02, 1.1, 50, 50), dict(shake=7), []),
 ("street", 23.55, "dice", (1.0, 1.16, 52, 45), {}, [["ಮೂವತ್ತೊಂದು@24.12|ರಾತ್ರಿ@25.34|ಒಂಬತ್ತು@26.1|ಗಂಟೆ@26.9", 27.95], ["Silk Board@28.0|signal-ಅಲ್ಲಿ@29.12|ದೊಡ್ಡ@30.3|ಸಂತೆ@30.91", 31.6]]),
 ("front", 31.68, "fold", (1.0, 1.08, 50, 40), {}, [["ಮುಂದೆ@31.72|ಅಪ್ಪ@32.44|steering@32.94|ಪಕ್ಕ@33.8|ಅಮ್ಮ@34.95", 35.5]]),
 ("back", 35.74, "fold", (1.0, 1.08, 50, 40), {}, [["ಹಿಂದೆ@35.78|ಅಜ್ಜಿ@36.3|ನಾನು@36.94|ತಂಗಿ@37.9|ರಮ್ಯಾ@38.79", 39.7]]),
 ("ruler", 39.81, "turn", (1.02, 1.12, 25, 60), {}, [["Party@40.05|ಇರೋದು@40.95|ಮೂರೇ@41.72|kilometre-u@42.3", 43.45]]),
 ("peanut", 43.6, "fold", (1.0, 1.1, 50, 50), {}, [["ಕಡ್ಲೆಕಾಯ್@43.8|ಮಾರೋನು@45.03|ನಮ್ಗಿಂತ@46.04|faster-u@46.96", 47.75]]),
 ("terrace1b", 47.95, "dice", (1.0, 1.12, 45, 45), {}, [["ರೋಹನ್@48.05|phone-ಅಲ್ಲಿ@48.98|ಅಳ್ತಾ@50.1|ಇದಾನೆ@50.87", 51.7]]),
 ("boot", 52.0, "fold", (1.0, 1.14, 50, 60), {}, [["ಎಣ್ಣೆ@52.05|ನಮ್@52.52|boot-ಅಲ್ಲಿ@52.95", 53.95], ["ಅವ್ನ್@54.0|soda@54.35|ಕುಡೀತಾನೆ!@54.97", 58.6]]),
 ("police", 59.12, "dice", (1.0, 1.1, 55, 45), {}, [[C1[0], 63.4]]),
 ("snail", 63.45, "vfold", (1.02, 1.14, 45, 60), {}, [[C1[1], 67.45]]),
 ("shout", 67.51, "cut", (1.02, 1.1, 50, 45), dict(shake=8), [[C1[2], 71.75]]),
 ("busback", 71.83, "fold", (1.0, 1.16, 50, 45), {}, [[C1[3], 73.0], [C1[4], 75.7]]),
 ("round", 75.9, "turn", (1.02, 1.12, 50, 50), {}, [["ಹತ್ತೇ!@76.41|ಹತ್ತೇ!@77.68|ಹತ್ತೇ@78.2|ನಿಮಿಷ!@78.7", 79.9]]),
 ("letters", 79.96, "dice", (1.0, 1.1, 55, 60), dict(shake=8), []),   # the title itself stands on the road, no squares needed
 ("wash", 84.03, "fold", (1.0, 1.14, 50, 50), {}, []),
 ("lunch", 88.6, "turn", (1.0, 1.16, 50, 62), {}, [["ಅಮ್ಮ@92.91|ತೆಗೆದ್ರು@93.71|ಚಿತ್ರಾನ್ನದ್@94.55|ಡಬ್ಬ@95.48", 96.35]]),
 ("pass", 96.49, "fold", (1.0, 1.08, 50, 50), {}, [["ಪಕ್ಕದ@96.6|ಕಾರಿಗೂ@97.42|ಕೊಟ್ರು@98.2|ಆಯ್ತು@98.9|ಹಬ್ಬ@99.56", 100.2]]),
 ("bajji", 100.3, "fold", (1.0, 1.12, 50, 50), {}, [["Auto@100.35|ಅಣ್ಣ@101.4|ಕೊಟ್ಟ@102.11|ಬಿಸಿ@102.6|ಬಜ್ಜಿ@103.13", 104.0]]),
 ("biker", 104.12, "vfold", (1.0, 1.12, 50, 40), {}, [["Bike@104.28|ಹುಡುಗನ್@105.32|ಜಾತಕ@106.17|ಕೇಳಿದ್ರು@106.79|ಅಜ್ಜಿ!@107.49", 108.4]]),
 ("bars", 108.69, "turn", (1.0, 1.1, 50, 50), {}, [["ಬಾಗ್ಲು@109.0|ಮುಚ್ಚಿದ್ವು@109.7|ಊರಿನ್@110.55|ಎಲ್ಲಾ@111.3|bar-u@111.8", 112.65]]),
 ("envy", 112.76, "fold", (1.0, 1.12, 50, 50), {}, [["ಈಗ@112.95|stock-u@113.66|ಇರೋದು@114.38|ನಮ್ದೊಂದೇ@114.93|car-u!@115.81", 116.7]]),
 ("terrace2", 116.83, "dice", (1.75, 1.0, 38, 42), {}, [["ರೋಹನ್@117.24|phone-ಅಲ್ಲಿ@118.1|ಮತ್ತೆ@119.1|ಅಳ್ತಾನೆ@120.37", 121.2], ["Soda-ನೂ@121.45|ಖಾಲಿ@122.13|ಈಗ@122.95|ನೀರ್@123.96|ಕುಡೀತಾನೆ!@124.45", 126.0]]),
 ("back2", 126.25, "dice", (1.0, 1.1, 50, 50), {}, [[C2[0], 133.0]]),
 ("cricket", 133.1, "vfold", (1.0, 1.1, 50, 50), {}, [[C2[1], 137.0]]),
 ("cat", 137.17, "fold", (1.0, 1.1, 50, 45), {}, [[C2[2], 140.95]]),
 ("clap", 141.0, "fold", (1.0, 1.1, 50, 45), {}, [[C2[3], 142.2], [C2[4], 145.2]]),
 ("shake", 145.3, "vfold", (1.0, 1.1, 40, 50), {}, [["ಕಾರಿಂದ@146.08|ಇಳಿದ್ರು@146.6|ಅಪ್ಪ@147.1|ಕೈ@147.5|ಕೊಟ್ರು@147.88", 148.4]]),
 ("hug", 148.45, "fold", (1.0, 1.08, 40, 50), {}, [["ಗೊತ್ತಿಲ್ದೋರೂ@148.55|ತಬ್ಕೊಂಡ್ಬಿಟ್ರು@149.66", 150.45]]),
 ("midnight", 150.5, "cut", (1.22, 1.0, 50, 75), {}, [["Happy@151.98|New@152.46|Year!@152.78", 154.0]]),
 ("green", 154.2, "cut", (1.0, 1.1, 50, 40), dict(shake=6), [["ಲೋ...@154.24|green@154.86|ಬಿತ್ತು!@155.66|ಗಾಡಿ@156.19|ತೆಗಿಯೋ!@156.72", 157.55]]),
 ("dance", 157.77, "turn", (1.0, 1.1, 50, 50), dict(shake=8), [["ಹತ್ತೇ@157.8|ನಿಮಿಷ!@158.42|ಬಂದ್ಬಿಟ್ಟೆ@159.55|ಮಗಾ!@160.44", 161.4]]),
 ("band", 161.58, "fold", (1.0, 1.1, 50, 45), dict(shake=6), [["Party@161.62|ಇಲ್ಲೇ@162.3|ಆಯ್ತು@162.86", 163.35], ["signal-ಏ@163.45|ನಮ್@164.11|ಜಾಗ@164.39", 165.3]]),
 ("leaf", 165.4, "vfold", (1.0, 1.08, 50, 50), {}, [["ಹತ್ತೇ@165.5|ನಿಮಿಷ!@166.15|ಹೊರಟೇಬಿಟ್ಟೆ!@167.5", 169.3]]),
 ("garland", 169.46, "turn", (1.0, 1.12, 50, 40), {}, [["ಅದೇ@169.68|bus-u@169.97|ಹಿಂದೆ@170.4", 170.7], ["ಹೊಸ@170.88|ವರ್ಷಾನೂ@171.3|ಕೊಟ್ಟೆ!@172.5", 173.9]]),
 ("dawn", 174.04, "cut", (1.0, 1.1, 45, 50), {}, [["ಎಲ್ಲಿದೀಯೋ?@175.05|ಎಣ್ಣೆ@176.08|ಎಲ್ಲಿ?@176.85", 177.28]]),
 ("family", 177.3, "cut", (1.0, 1.1, 60, 40), {}, [["ಮಗಾ...@177.36|ಐದೇ@177.9|ನಿಮಿಷ.@178.4", 180.0]]),
 ("one", 184.72, "dice", (1.0, 1.14, 45, 55), {}, []),
]
SH = [(60.93, 70, 60), (62.83, 960, 60), (69.07, 60, 70), (71.1, 1330, 110), (130.08, 90, 90), (131.97, 880, 60), (138.21, 760, 50), (140.48, 780, 50), (158.9, 1330, 110), (160.8, 90, 90), (166.7, 90, 90), (168.7, 1330, 110)]
CARDS = [("MISS<br>A TURN", "ಒಂದು ಸುತ್ತು<br>ಕಾಯಿರಿ", 60.0, 63.2, 1500, 110, 5), ("YOU ARE<br>HERE.<br>STILL.", "ಇನ್ನೂ<br>ಇಲ್ಲೇ", 77.1, 79.8, 70, 90, -5), ("LUNCH<br>FOR ALL", "ಎಲ್ರಿಗೂ<br>ಚಿತ್ರಾನ್ನ", 97.1, 100.0, 1530, 60, 6), ("STOCK 8<br>OPENED 0", "ಸ್ಟಾಕ್ ಇದೆ,<br>ಪಾರ್ಟಿ ಇಲ್ಲ", 113.4, 116.5, 1500, 90, 5),
         ("GO BACK<br>2 SQUARES", "ಎರಡು ಮನೆ<br>ಹಿಂದಕ್ಕೆ", 129.3, 132.8, 1500, 110, 6), ("CAT ON<br>FLYOVER", "ಎದ್ದೇಳೋವರ್ಗೂ<br>ಕಾಯಿರಿ", 137.8, 140.7, 60, 70, -5), ("EVERYBODY<br>WINS", "ಎಲ್ರೂ<br>ಗೆದ್ರು!", 162.4, 165.2, 1500, 90, 5)]
have = lambda F, f: os.path.exists(os.path.join(F, f))
OLD = {}


def lid(p, a, b, W, H, s=1.0, x=0, y=0):
    """what is painted on the lid of the box"""
    t = f'''<div style="position:absolute;left:0;right:0;top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:BR,NK;font-weight:800;color:#a3221a;line-height:1">
<div class="l1" style="font-size:{178 * s:.0f}px;line-height:1.12;text-shadow:0 5px 0 #e9a21c">ಹತ್ತೇ ನಿಮಿಷ</div><div class="l2" style="font-size:{60 * s:.0f}px;color:#17603a;letter-spacing:.02em;margin-top:{40 * s:.0f}px">HATTE NIMISHA</div>
<div class="l3" style="font-size:{34 * s:.0f}px;color:#1d120b;margin-top:{20 * s:.0f}px;line-height:1.35">A game for 5 players, 1 bus and 0 progress<br>9 PM to midnight. Silk Board, ಬೆಂಗಳೂರು</div></div>'''
    f = lambda y: dict(opacity=0, y=y)
    p.layer(t, a, b, (x, y, W, H), z=70, track=12, anim=[(".l1", dict(opacity=0, scale=1.5), dict(opacity=1, scale=1), a + .12, .26, "back.out(1.6)"), (".l2", f(26), f(0) | dict(opacity=1), a + 1.05, .3, "power3.out"), (".l3", f(20), f(0) | dict(opacity=1), a + 2.05, .35, "power3.out")])


def full():
    p = Board("hatte", 1920, 1080, D, bg="#120d0a", title="Hatte Nimisha | ಹತ್ತೇ ನಿಮಿಷ")
    F = os.path.join(K, "hatte", "assets", "img"); miss = []; cut = [s[1] if s[2] in ("first", "cut") else near(s[1]) for s in SC] + [D]
    for n, (k, _, tin, cam, o, ln) in enumerate(SC):
        a, b = cut[n], cut[n + 1]; im = k + ".jpg"
        if not have(F, im): miss.append(k); im = OLD.get(k, "board") + ".jpg"
        p.pic(im, a, b, tin, cam=cam[:2], ox=cam[2], oy=cam[3], **o)
        g = a
        for s, e in ln:
            w = L(s); st = max(g + (.12 if g == a else .0), w[0][1] - .5) if w[0][1] - g > .3 else w[0][1] - .24
            p.road([w], st, min(e, b - .02), size=78 if sum(len(q[0]) for q in w) < 34 else 70, y=900); g = e
    for t, x, y in SH: p.shout(SU, t, x, y, rot=-8 if x < 900 else 7)
    for en, kn, a, b, x, y, r in CARDS: p.card(en, kn, a, b, x, y, rot=r, es=50 if len(max(en.split("<br>"), key=len)) < 9 else 41, ks=38 if len(max(kn.split("<br>"), key=len)) < 11 else 31)
    lid(p, 12.5, near(16.42), 1230, 580, .98, 290, 235)
    for t, w, x in ((150.62, "ಮೂರು!", 110), (151.0, "ಎರಡು!", 700), (151.48, "ಒಂದು!", 1270)): p.shout(w, t, x, 90, size=130, rot=-4, hold=153.9 - t, col="y")
    p.write(os.path.join(K, "hatte")); print(len(SC), "scenes; missing:", miss)


def short():
    a0, b0 = near(128.2), 157.75
    p = Board("hatte-short", 1080, 1920, round(b0 - a0, 3), t0=a0, bg="#120d0a", title="Hatte Nimisha | Short")
    F = os.path.join(K, "hatte-short", "assets", "img"); miss = []; by = {s[0]: s for s in SC}
    # picture, words from, start, how, words: top edge, size, words a row (0 = all in one)
    S = [("s_back2", "back2", a0, "first", 1170, 74, 2), ("s_shout", "cricket", 133.1, "vfold", 1140, 74, 3), ("s_cat", "cat", 137.17, "fold", 1395, 56, 0), ("s_clap", "clap", 141.0, "vfold", 1330, 66, 0),
         ("s_shake", "shake", 145.3, "fold", 1185, 74, 3), ("s_midnight", "midnight", 150.5, "cut", 850, 74, 0), ("s_green", "green", 154.2, "cut", 470, 74, 3)]
    cut = [near(s[2]) if s[3] not in ("first", "cut") else s[2] for s in S] + [b0]
    for n, (k, o, _, tin, y, z, per) in enumerate(S):
        a, b = cut[n], cut[n + 1]; im = k + ".jpg"; wide = k in ("s_midnight", "s_green")
        if not have(F, im): miss.append(k); im = "s_back2.jpg"
        i = p.pic(im, a, b, tin, cam=(1.0, 1.0) if wide else (1.0, 1.08), oy=40, shake=5 if k == "s_green" else 0)
        if k == "s_midnight": p.js.append(f'tl.fromTo("#{i} .cam img",{{objectPosition:"0% 50%"}},{{objectPosition:"100% 50%",duration:{b - a:.3f},ease:"sine.inOut"}},{a - a0:.3f});')
        if k == "s_green": p.js.append(f'tl.fromTo("#{i} .cam img",{{objectPosition:"97% 50%"}},{{objectPosition:"9% 50%",duration:.75,ease:"power3.inOut"}},{156.0 - a0:.3f});')
        ln = by[o][5] + (by["hug"][5] if o == "shake" else [])
        for s, e in ln:
            w = L(s); r = [w[m:m + per] for m in range(0, len(w), per)] if per else [w]
            if len(w) == 2 and per: r = [w[:1], w[1:]]
            p.road(r, max(w[0][1] - .3, a), min(e, b - .02), size=z, y=y, cw=round(z * 2.45), xl=40, xr=130)
    for t, x, y in SH:
        if a0 < t < b0: p.shout(SU, t, 90 if t < 137 else 440, 300 if t < 137 else 260, size=120, rot=-8 if t < 137 else 7)
    for en, kn, a, b, x, y, r in CARDS:
        if a0 < a < b0: p.card(en, kn, a, b, 590 if r > 0 else 80, 290, w=320, rot=r, es=44, ks=33)
    for t, w, x in ((150.62, "ಮೂರು!", 90), (151.0, "ಎರಡು!", 265), (151.48, "ಒಂದು!", 440)): p.shout(w, t, x, 300 + (x - 90), size=105, rot=-4, hold=153.9 - t, col="y")
    p.write(os.path.join(K, "hatte-short")); print("short", p.dur, "missing", miss)


if __name__ == "__main__":
    full(); short()
