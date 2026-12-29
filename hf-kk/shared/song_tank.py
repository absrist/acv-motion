"""Full Tank: one unbroken sideways journey, Bengaluru to Malpe and back. Boards on a highway sign frame, fuel needle, milestone."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from side_kit import Side, gauge, T
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 212.2
H2 = .17143  # a quarter of a kick: the cut grid (175 BPM)
near = lambda t: 0 if t <= 0 else round(.915 + H2 * round((t - .915) / H2), 3)
FT = lambda a, b, s=128: (s, [[("FULL", a, "y"), ("TANK!", b, "y")]])


def chorus(o, last=("ಕಡಲು", "ಗಾಡಿ")):
    """the three scenes of a chorus; o = seconds after the first one"""
    t = lambda x: round(x + o, 2)
    return ([FT(t(59.16), t(59.5)), FT(t(60.57), t(60.89)), (100, [[("tension", t(61.93)), ("ಖಾಲಿ!", t(62.5), "r")]])],
            [FT(t(63.3), t(63.63)), (92, [[("ಹಾಡು", t(64.66), "b"), ("ಹಾಕು,", t(65.36), "b"), ("sound-u", t(66.05), "y"), ("ಇರ್ಲಿ", t(66.66), "b")]])],
            [(84, [[(last[0], t(67.4)), ("ಸಿಗೋವರ್ಗೂ", t(67.94)), (last[1], t(68.7)), ("ಓಡ್ಲಿ", t(69.35))]]), FT(t(70.15), t(70.46))])


C1, C2 = chorus(0), chorus(61.71)
# picture, start, options, groups of boards
SC = [
 ("start", 0, dict(cam=(1.2, 1.06), ox=30, pan=30), [(76, [[("ಮಲ್ಪೆ?", 1.6, "b"), ("432 km?", 2.3, "b"), ("ಈ ಕಾರಲ್ಲಾ?", 3.28, "r")]])]),
 ("key", 5.4, dict(zoom=1.1, pan=50), [(92, [[("ಕೀ", 5.89, "y"), ("ಹಾಕು!", 6.5, "y")]])]),
 ("push", 8.1, dict(jolt=4), [(112, [[("ತಳ್ಳು!", 8.44, "r")]])]),
 ("jump", 10.9, dict(jolt=7), [(92, [[("ಹತ್ತು", 11.14), ("ಹತ್ತು!", 11.42), ("ಹೇ!", 11.95, "y")]])]),
 ("market", 14.3, dict(jolt=3), [(176, [[("FULL", 14.75, "y"), ("TANK", 15.1, "y")]])]),
 ("fill", 19.3, dict(cam=(1.08, 1.2), ox=40, oy=60), []),
 ("cow", 25.9, dict(cam=(1.22, 1.08), ox=65, oy=55), []),
 ("door", 32.9, dict(), [(92, [[("ಅಪ್ಪನ", 33.12), ("ಹಳೇ", 34.83), ("ಕಾರು", 35.54, "y")]])]),
 ("loud", 37.1, dict(jolt=8), [(92, [[("ಹಾಡು", 37.36), ("ಮಾತ್ರ", 37.76), ("ಜೋರು", 38.12, "r")]])]),
 ("wind", 39.9, dict(jolt=6), [(84, [[("AC", 40.17, "b"), ("ಕೆಲ್ಸ", 40.67, "b"), ("ಮಾಡಲ್ಲ,", 41.2, "b")]]), (84, [[("ಗಾಳಿ", 42.7), ("free", 43.24, "y"), ("ಗುರು", 43.77)]])]),
 ("toll", 44.6, dict(), [(84, [[("ನೆಲಮಂಗಲ", 44.9, "b"), ("toll-u", 45.82, "y"), ("ದಾಟ್ತು", 46.54), ("ಗಾಡಿ", 47.12)]])]),
 ("mute", 47.72, dict(jolt=4), [(62, [[("office", 47.78, "b"), ("group-u", 48.74, "b"), ("mute-u", 49.38, "r"), ("ಮಾಡಿ", 49.84, "b")]])]),
 ("fog", 50.46, dict(), [(92, [[("ಶಿರಾಡಿ", 50.5, "b"), ("ಘಾಟು,", 51.6, "b"), ("ಮಂಜೇ", 52.12), ("ಮಂಜು", 52.62)]])]),
 ("lemon", 53.35, dict(jolt=5), [(84, [[("ಹಿಂದಿನ", 53.5), ("ಸೀಟಲ್ಲಿ", 54.05)]]), (84, [[("ವಾಂತಿ", 54.89, "r"), ("ಅಂತಾಳೆ", 55.6), ("ಅಂಜು!", 56.93, "y")]])]),
 ("falls", 58.1, dict(jolt=6), C1[0]), ("tea", 63.15, dict(), C1[1]), ("train", 67.26, dict(jolt=6), C1[2]),
 ("shelter", 72.2, dict(jolt=5), []), ("areca", 75.8, dict(jolt=5), []),
 ("kids", 79.3, dict(jolt=7), [(150, [[("ಹೇ!", 80.12, "y")]])]),
 ("bridge", 82.9, dict(), []), ("idli", 86.3, dict(), []), ("ferry", 89.7, dict(), []), ("goats", 93.2, dict(jolt=6), []),
 ("fish", 97.0, dict(), [(84, [[("ಮಂಗ್ಳೂರಲ್ಲಿ", 97.19, "b"), ("ಬಿಸಿ", 98.42), ("ಮೀನಿನ", 99.96), ("ಊಟ", 100.8, "y")]])]),
 ("bone", 101.6, dict(), [(84, [[("ಮುಳ್ಳು", 101.92, "r"), ("ಸಿಕ್ಕಾಕ್ಕೊಂಡು", 102.95)]]), (84, [[("ಕಿರಣನ", 104.6), ("ಗೋಳಾಟ", 106.1, "y")]])]),
 ("sand", 108.0, dict(), [(84, [[("ಮಲ್ಪೆ", 108.32, "b"), ("ಮರಳು,", 108.94, "b"), ("ಸಂಜೆ", 109.7), ("ಗಾಳಿ", 110.27)]])]),
 ("pocket", 111.05, dict(), [(88, [[("ಚಪ್ಪಲಿ", 111.28), ("ಕೈಲಿ,", 112.0), ("ಜೇಬು", 112.6), ("ಖಾಲಿ", 113.1, "r")]])]),
 ("photo", 113.89, dict(cam=(1.08, 1.16)), [(88, [[("photo", 114.07, "y"), ("ತೆಗ್ಯೋಕೆ", 114.5)]]), (88, [[("ಎಲ್ರೂ", 115.26), ("ರೆಡಿ", 115.9)]])]),
 ("wave", 116.46, dict(), [(88, [[("ಅಲೆ", 116.55, "b"), ("ಬಂತು", 116.8, "b"), ("ನೋಡು,", 117.14, "b"), ("ಓಡಿ", 118.14, "r"), ("ಓಡಿ!", 118.52, "r")]])]),
 ("banana", 120.5, dict(jolt=10), C2[0]), ("coco", 124.86, dict(), C2[1]), ("nets", 128.97, dict(jolt=5), C2[2]),
 ("harbour", 133.95, dict(), []), ("wheel", 139.4, dict(zoom=1.05, pan=40, oy=20), [(150, [[("ಹೇ!", 141.83, "y")]])]), ("fire", 145.6, dict(jolt=5), []),
 ("stop", 152.1, dict(pan=14), [(84, [[("ವಾಪಸ್", 152.43, "b"), ("ಬರ್ತಾ", 153.8, "b"), ("ರಾತ್ರಿ", 154.6, "b")]]), (92, [[("ಗಾಡಿ", 155.62), ("ನಿಂತೋಯ್ತು", 156.1, "r")]])]),
 ("empty", 158.6, dict(cam=(1.07, 1.17), pan=10), [(84, [[("full tank", 159.26, "y"), ("ಅಂದಿದ್ದು", 159.99)]]), (92, [[("ಖಾಲಿ", 160.62, "r"), ("ಆಗೋಯ್ತು", 161.38, "r")]])]),
 ("walk", 163.75, dict(pan=40), [(84, [[("ಎರಡು", 164.22), ("ಮೈಲಿ", 164.66), ("ತಳ್ಳಿದ್ವಿ", 165.25, "y"), ("ನಗ್ತಾ", 165.95), ("ನಗ್ತಾ", 166.55)]])]),
 ("sleep", 169.5, dict(pan=25), [(84, [[("ಅಂಜು", 169.89, "y"), ("ಮಾತ್ರ", 170.2), ("steering", 170.65, "b"), ("ಹಿಡ್ದು", 171.22)]]), (92, [[("ನಿದ್ದೆ", 171.75, "b"), ("ಮಾಡ್ತಾ", 172.2, "b")]])]),
 ("lorry", 175.0, dict(jolt=5), [(120, [[("ಖಾಲಿ", 175.76, "r"), ("TANK!", 176.12, "r")]]), (120, [[("ಖಾಲಿ", 177.08, "r"), ("TANK!", 177.5, "r")]])]),
 ("dogs", 178.2, dict(jolt=5), [(104, [[("ತಳ್ಳು", 178.5, "y"), ("ಮಗಾ!", 179.0, "y")]]), (120, [[("ಖಾಲಿ", 179.88, "r"), ("TANK!", 180.25, "r")]])]),
 ("rain", 181.0, dict(jolt=5), [(92, [[("ಹಾಡು", 181.23, "b"), ("ಹಾಕು,", 181.94, "b"), ("sound-u", 182.62, "y"), ("ಇರ್ಲಿ", 183.2, "b")]])]),
 ("bulls2", 183.83, dict(), [(84, [[("ಮನೆ", 183.99), ("ಸಿಗೋವರ್ಗೂ", 184.36), ("ಕಾಲು", 185.17, "y"), ("ಓಡ್ಲಿ", 185.8)]])]),
 ("pump", 186.45, dict(cam=(1.2, 1.06), oy=60), [FT(186.73, 187.08, 116)]),
 ("bench", 194.3, dict(pan=20), [(92, [[("ಮುಂದಿನ್", 194.75, "b"), ("ಸಲ...", 195.3, "b")]]), (100, [[("bus-ಅಲ್ಲಿ", 196.1, "r"), ("ಹೋಗೋಣ.", 197.25)]])]),
 ("bus", 200.35, dict(cam=(2.5, 1.0), ox=40, oy=64, pan=0), []),
]
HANG = {"photo": dict(right=1130), "wheel": dict(right=1150)}  # signs beside the heads
BY = dict(market="pillar", cow="banyan", loud="pillar", toll="lorry", fog="banyan", falls="lorry", train="banyan", areca="lorry", kids="palm", idli="palm", ferry="boat", fish="palm",
          pocket="boat", wave="palm", coco="palm", harbour="boat", fire="palm", lorry="lorry", rain="banyan", pump="lorry", bus="palm")  # what passes at the join, right for the place
WIPE = [("w_palm", 806), ("w_lorry", 1500), ("w_banyan", 900), ("w_boat", 1500), ("w_pillar", 700)]
have = lambda F, f: os.path.exists(os.path.join(F, f))


def full():
    p = Side("tank", 1920, 1080, D, bg="#0d1420", title="Full Tank | ಫುಲ್ ಟ್ಯಾಂಕ್", beat=.68572)
    F = os.path.join(K, "tank", "assets", "img"); miss = []; N = len(SC)
    cut = [near(s[1]) for s in SC] + [D]; hb = [k for k, *_ in SC].index("stop")
    q = lambda n: 1.5 if n == hb else T     # the brakes: the world runs out and stands still
    e = lambda n: "power3.out" if n == hb else "power2.inOut"
    d = lambda n: 1 if n <= hb else -1
    for n, (k, _, o, gr) in enumerate(SC):
        a, b = cut[n], cut[n + 1]
        im = k + ".jpg"
        if not have(F, im): miss.append(k); im = "push.jpg" if n < hb else "walk.jpg"
        p.scene(im, a, b, d(n), d(n + 1), q(n), q(n + 1), e(n), e(n + 1), first=n == 0, last=n == N - 1, inner=p.boards(gr, **HANG.get(k, {})) if gr else "", **o); p.flush()
        if k in BY:
            w = "w_" + BY[k]; ww = dict(WIPE)[w]
            if have(F, w + ".png"): p.wipe(w + ".png", a, ww, dr=d(n))
    at = {s[0]: c for s, c in zip(SC, cut)}
    gauge(p, 14.6, 152, [(14.6, .1), (20.2, .1), (24.6, 1), (58, .8), (97, .55), (133, .3), (151, .04)],
          [(14.6, 432), (37, 420), (47.6, 402), (52.5, 145), (72, 118), (97, 61), (108, 0), (152, 0)], 1452, 872, place=[(0, "ಮಲ್ಪೆ")])
    gauge(p, 152.4, D, [(152.4, .04), (155.6, 0), (D, 0)], [(152.4, 286), (164, 286), (186.4, 283), (200.4, 283), (211.4, 0)], 1452, 872, place=[(0, "ಬೆಂಗಳೂರು")])
    p.write(os.path.join(K, "tank")); print(N, "scenes; missing:", miss, "\ncuts", dict(zip([s[0] for s in SC], cut)))


def short():
    a0, b0 = near(50.3), near(86.0)
    p = Side("tank-short", 1080, 1920, round(b0 - a0, 3), t0=a0, bg="#0d1420", title="Full Tank | Short", beat=.68572)
    F = os.path.join(K, "tank-short", "assets", "img"); miss = []
    two = lambda g, s: [(s if len(r[0][1]) > 1 else z, [r[0][i:i + 2] for i in range(0, len(r[0]), 2)]) for z, r in g]
    tall = lambda g: [(130, [[w] for w in r[0]]) if r[0][0][0] == "FULL" else (90 if any(len(w[0]) > 8 for w in r[0]) else 112, [r[0][i:i + 2] for i in range(0, len(r[0]), 2)]) for z, r in g]
    by = {s[0]: s[3] for s in SC}
    S = [("v_fog", 50.3, dict(jolt=5, pan=40), tall(by["fog"]) + tall(by["lemon"])), ("v_falls", 58.1, dict(jolt=6, pan=40), tall(C1[0])), ("v_tea", 63.15, dict(pan=40), tall(C1[1])),
         ("v_shelter", 67.26, dict(jolt=5, pan=40), tall(C1[2])), ("v_road", 72.2, dict(jolt=6, pan=40), []), ("v_net", 76.8, dict(jolt=5, pan=40), [(190, [[("ಹೇ!", 80.12, "y")]])]),
         ("v_jump", 81.35, dict(pan=30), [(84, [[("Full story:", 82.0, "b")], [("Kannada Klub", 82.5, "y")]])])]
    cut = [near(s[1]) for s in S] + [b0]
    for n, (k, _, o, gr) in enumerate(S):
        im = k + ".jpg"
        if not have(F, im): miss.append(k); im = "push.jpg"
        p.scene(im, cut[n], cut[n + 1], first=n == 0, last=n == len(S) - 1, inner=p.boards(gr, h=46, top=240) if gr else "", **o); p.flush()
        w, ww = WIPE[(2, 1, 2, 0, 0, 3, 0)[n]]
        if n and have(F, w + ".png"): p.wipe(w + ".png", cut[n], ww, q=T)
    p.write(os.path.join(K, "tank-short")); print("short", p.dur, "missing", miss)


if __name__ == "__main__":
    full(); short()
