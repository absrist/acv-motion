"""Second Eddelu reel (verse 2 + shouting game + chorus 2): picture on top, the train map runs along the bottom, every guest gets a station."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from song_eddelu import *
A0, B1 = bar(62), near(157.3)
H1 = 1560
CSS = ".shot{bottom:%dpx!important}" % (1920 - H1)
# picture, start, where the people are (0 left .. 1 right), how it comes in, kick
S = [("c07_train", A0, .5, "cut", .02), ("b05_malle", near(114.9), .47, "train", 0), ("b06_amma", near(118.55), .4, "doors", 0), ("b07_pitch", near(122.2), .5, "doors", 0),
     ("b08_gang", near(125.8), .46, "doors", 0), ("d02_women", near(129.2), .5, "cut", .018), ("d03_men", near(131.3), .45, "cut", .018), ("a03_face", near(132.9), .5, "cut", .018),
     ("e07_carry", near(137.2), .45, "cut", .022), ("e10_paper", bar(77) + 2 * B, .4, "train", .022), ("e10_paper", near(144.4), .74, "cut", .022), ("e08_street", near(147.0), .48, "doors", .022), ("f2_wake", near(151.6), .48, "cut", .02)]


def build():
    p = Line("eddelu2-short", 1080, 1920, round(B1 - A0, 3), t0=A0, bg="#1a0f22", css=CSS, title="Eddelu Bengaluru | Reel 2")
    F = os.path.join(K, "eddelu2-short", "assets", "img"); miss = []
    w = H1 * 16 / 9
    for n, (k, a, fx, tin, kick) in enumerate(S):
        b = S[n + 1][1] if n + 1 < len(S) else B1
        if not os.path.exists(os.path.join(F, k + ".jpg")): miss.append(k)
        pos = min(max((fx * w - 540) / (w - 1080), 0), 1) * 100
        p.pic(k + ".jpg", a, b, tin, cam=(1.0, 1.09) if n % 2 == 0 else (1.09, 1.0), ox=50, oy=40, pos=f"{pos:.1f}% 50%", kick=kick)
    for s, e, c in V:
        t = float(s.split("@")[1].split("|")[0])
        if not (A0 < t < B1 - 1): continue
        q = L(s); m = q.index(None) if None in q else len(q); y = 1150
        for r in (q[:m], q[m + 1:]):
            if not r: continue
            z = round((.8 if len(r) > 3 else 1) * min(112, 890 / (1.05 + wide(" ".join(x[0] for x in r)) + .4 * (len(r) - 1))))
            p.route(r, r[0][1] - .3, min(e, B1), y if None in q else 1230, size=z, col=c, z=140); y += round(z * 1.52) - 7
    for kn, en, a, b, c, col in SG:
        if A0 < a < 128: p.sign(kn, en, a, b, 70, 1500, size=82, col=col, rot=0)
    for t, a, b, c in LED:
        if A0 < a < B1 - 1: p.led(t, a, min(b, B1), 70, 150, size=40, right=True)
    p.route([("ಎದ್ದೇಳು", A0 - .5)], A0 - .9, 115.75, 1090, size=176, col="p", z=130); p.route([("ಬೆಂಗಳೂರು!", A0 - .4)], A0 - .9, 115.75, 1090 + 262, size=150, col="k", z=131)
    p.equal(A0, B1, base=0, hh=330, z=80)
    p.write(os.path.join(K, "eddelu2-short")); print("reel 2", p.dur, "missing", miss)


if __name__ == "__main__": build()
